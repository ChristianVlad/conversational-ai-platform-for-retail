# System Design

## High-Level Architecture

This platform is a multi-agent conversational system: a single chat interface backed by a coordinator that routes every message through a safety gate, an intent classifier, and one or more specialist agents — each with its own data source and responsibility.

![Agent Architecture](architecture/chatbot_agent_architecture.jpg)

```
User (React Native app)
        │
        ▼
   API Endpoint (FastAPI)
        │
        ▼
┌──────────────────── Agent Controller ──────────────────────────┐
│                                                                │
│   Guard Agent ──▶ [Safe question?] ──NO──▶ Response           │
│        │                                    (rejected,         │
│       YES                                   no LLM call        │
│        ▼                                    downstream)        │
│  Classification Agent                                          │
│        │                                                       │
│   (Controller routes based on classified intent)               │
│        │                                                       │
│   ┌────┼─────────────────┬─────────────────┐                   │
│   ▼    ▼                 ▼                 ▼                   │
│  Order Agent      Recommendation Agent   Details Agent         │
│   │                      │                  │                  │
└───┼──────────────────────┼──────────────────┼──────────────────┘
    │                      │                  │
    ▼                      ▼                  ▼
 OpenAI API        Apriori model /        Pinecone
                    popularity fallback   (vector search / RAG)
                    + OpenAI API
                           │
                           ▼
                       Response ──▶ User
```

Every agent implements the same structural contract (`AgentProtocol`, defined via Python's `typing.Protocol`):

```python
from typing import Protocol, List, Dict, Any

class AgentProtocol(Protocol):
    def get_response(self, messages: List[Dict[str, Any]]) -> Dict[str, Any]:
        ...
```

This is a deliberate design choice: the `agent_controller.py` orchestration layer doesn't need to know *how* any individual agent works internally — only that it accepts a message history and returns a structured response. Adding a new agent (e.g. a future "Loyalty Agent" or "Feedback Agent") means implementing this one interface; it doesn't require changing the controller's routing logic.

---

## Agent Routing

Routing is **controller-driven, not classifier-driven**. The Classification Agent's only job is to classify intent — it does not call other agents directly. The `agent_controller.py` layer owns the decision of which specialist agent(s) to invoke based on that classification.

This separation matters for one concrete reason: routing logic (which agent handles which intent) can change — new intents added, agents merged or split — without touching the classification model or prompt at all. The two concerns are decoupled.

Conversational memory is intentionally short: the system retains roughly the last 3 messages of context per conversation, with no persistent memory once a session ends. This was a deliberate scope decision for a v1 system — enough context to handle a natural back-and-forth ("add one more of those" referring to the previous message) without the cost and complexity of long-term memory storage per user. Persistent, cross-session memory is listed under [Future Improvements](#future-improvements).

---

## Classification Agent

The Classification Agent receives the user's message (plus the short conversational window) and outputs an intent label that the Agent Controller uses to route the request — to the Order Agent, Recommendation Agent, Details Agent, or a combination, since a single message can carry more than one intent (e.g. *"What's in the caramel latte, and can you add one to my order?"* touches both Details and Order).

Classification runs on the OpenAI API rather than a fine-tuned classifier — the right trade-off at this stage, since intent categories are well-defined enough for a capable general-purpose model to classify reliably without the overhead of training and maintaining a dedicated classification model.

---

## Recommendation Agent

This is the part of the system that isn't "just an LLM call" — it's a trained recommendation pipeline with an LLM layer on top to make the output conversational.

**How it works:**

1. **Offline analysis** — Historical sales data (`ai-platform/dataset/`: sales receipts, customer records, product and inventory data) was analyzed to surface purchase patterns: which products are frequently bought together, and which products sell best overall regardless of context.
2. **Apriori (market basket analysis)** — An Apriori algorithm was trained on transaction data to generate association rules: given a product a customer already has in mind (the *antecedent*), which products are statistically likely to be bought alongside it (the *consequents*), ranked by confidence. The output is pre-computed and stored as `apriori_recommendations.json`, keyed by product combination, so inference at request time is a lookup rather than a live model call:

   ```python
   recommendations_json = {}
   antecedents = rules_basket['antecedents'].unique()
   for antecedent in antecedents:
       df_rec = rules_basket[rules_basket['antecedents'] == antecedent]
       df_rec = df_rec.sort_values('confidence', ascending=False)
       key = "_".join(antecedent)
       recommendations_json[key] = []
       for _, row in df_rec.iterrows():
           # dedupe consequents, attach product category + confidence score
           ...
   ```

3. **Popularity fallback** — For a new user with no conversational history to anchor an Apriori lookup against, the agent falls back to `popularity_recommendation.csv` — the highest-selling products overall. This avoids the cold-start problem common to basket-analysis recommenders: a system with zero signal about what the user wants defaults to "what sells well" instead of guessing or refusing to answer.
4. **LLM layer** — The OpenAI API takes the ranked candidates from step 2 or 3 and turns them into a natural recommendation in conversation, rather than the agent returning a raw ranked list.

**Why this matters architecturally:** recommendations are grounded in real transaction data and a real (if classic) recommender-systems technique, with the LLM used for what LLMs are actually good at — natural language generation — not for the statistical reasoning itself.

---

## Ordering Agent

The Order Agent handles order creation and modification within the conversation — adding items, adjusting quantities, and confirming what's in the current order — using the OpenAI API to interpret order-related language in context (e.g. resolving "one more of those" against the short conversational window described above).

It is intentionally scoped to order *mechanics*, not product knowledge or recommendations — those live in the Details and Recommendation agents respectively. A message that mixes intents (ordering something while asking about it) is split by the Classification Agent and the Controller invokes both agents, rather than the Order Agent trying to also be a product-knowledge agent.

---

## Guard Agent

The Guard Agent is the first thing every message hits, before classification, recommendation logic, retrieval, or order modification — and it uses the OpenAI API (not static keyword rules) to judge whether a message is in scope for the business domain.

**Why an LLM-based gate instead of a keyword filter:** keyword/regex filtering is brittle against the open-ended phrasing real users produce — there's no fixed list of "off-topic" phrases. Using the LLM as a classifier here generalizes: "how do I get a taxi to Guatemala" and "can you help me with my homework" are both rejected as out-of-scope without either phrase needing to be hardcoded.

When the Guard Agent rejects a message, the pipeline short-circuits immediately — the request never reaches the Classification Agent, the recommendation model, or Pinecone. This isn't just a UX nicety; it means the agents with access to order-modification logic and the vector store are never exposed to adversarial or off-topic input in the first place.

One real iteration worth noting: the Guard Agent's classification originally ran on the same self-hosted Llama 3.1 model used elsewhere in early development, but its judgments were inconsistent enough in testing that it was moved to the OpenAI API — the same reliability trade-off described in [Deployment Architecture](#deployment-architecture) below.

---

## Retrieval-Augmented Generation (RAG)

The Details Agent answers product-specific questions (ingredients, price, description, allergens) using retrieval-augmented generation rather than relying on the LLM's parametric knowledge of the catalog.

**Flow:**
1. The product catalog (`products/menu_items_text.txt`, `products.jsonl`, and per-product copy) is embedded and indexed into Pinecone (`experiments/build_vector_database.ipynb`).
2. At query time, the Details Agent embeds the user's question and retrieves the most relevant product entries by semantic similarity.
3. Retrieved context is passed to the OpenAI API to generate a grounded answer — the model is constructed to answer from the retrieved product data, not from general knowledge about coffee or retail products.

This is the same RAG pattern used in the standalone [Product-Query RAG Pipeline](https://github.com/ChristianVlad/Product-Query-Bot-via-RAG-Pipeline) project, applied here as one specialist agent inside a larger multi-agent system rather than as the entire system.

---

## Pinecone Vector Database

Pinecone was chosen over a local/in-memory vector index (e.g. FAISS) for one reason: persistence and managed scaling. The product catalog here is small, but the retrieval layer is built on infrastructure that doesn't require an architecture change as the catalog grows — only a re-index. See `docs/vector-search/pinecone_indexes.png` for the live, indexed product catalog.

---

## Firebase Integration

Firebase is used for three distinct concerns, each on the product actually built for it — not as one general-purpose database doing all three jobs:

| Firebase product | What it's used for |
|---|---|
| **Firebase Storage** | The always-available source of truth for the live product catalog — images, descriptions, prices, and ratings — served directly to the mobile client so catalog updates don't require a redeploy. |
| **Firebase Realtime Database** | Order and conversation state that the mobile client needs to reflect instantly. |
| **Firebase Authentication** | User identity. Validated end-to-end with Google Sign-In as the fastest path to confirm the full auth flow worked before investing in additional providers. |

Evidence: `docs/deployment/firebase_storage_images.png`, `firebase_real_time.png`, `firebase_authentication.png`.

---

## Mobile Application

The customer-facing client is a React Native (Expo) application: chat interface, product catalog browsing, and order status, backed by Firebase Realtime Database for live updates.

![Mobile App](screenshots/mobile_app.png)

**Current state:** fully functional over local network and Expo development builds. Not yet published to an app store or deployed to public hosting — see [Future Improvements](#future-improvements).

---

## Deployment Architecture

**LLM serving — OpenAI API over self-hosted Llama 3.1.**
The system was originally architected around a self-hosted Llama 3.1 model served on RunPod (serverless GPU infrastructure), chosen to avoid per-token costs and own the inference layer outright. In testing, response quality and consistency — for intent classification, guard decisions, and order handling alike — were meaningfully better on the OpenAI API. Since reliability is the higher-priority constraint for a customer-facing assistant, the platform runs on OpenAI in its current form. The RunPod/Llama path remains validated and working (`docs/deployment/runpod_serverless.png`), and is the better choice for a deployment where cost-per-request or data residency outweigh peak response quality.

**Backend** — FastAPI application (`ai-platform/api/main.py`), containerized (`Dockerfile`), with the agent layer behind `agent_controller.py`.

**Testing** — pytest suite (`ai-platform/tests/`) covering the agent pipeline.

---

## Future Improvements

- **Persistent, cross-session conversational memory.** Current memory is a ~3-message rolling window with no storage once a session ends; a returning customer isn't recognized from a prior conversation.
- **Automated evaluation set for the Guard Agent** — precision/recall on in-scope vs. out-of-scope queries, rather than manual testing of edge cases.
- **Re-ranking on top of Pinecone retrieval** (cross-encoder) to improve precision on ambiguous product questions.
- **Scheduled retraining pipeline** for the Apriori/popularity recommendation models as transaction data grows, instead of a one-time offline training pass.
- **App store deployment** for the mobile client (Expo EAS build) and public hosting for the backend.
- **Rate limiting and abuse protection** at the API gateway layer ahead of any public deployment.