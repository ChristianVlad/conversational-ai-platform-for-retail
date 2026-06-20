# Conversational AI Platform for Retail & Customer Service

A multi-agent conversational commerce platform: a mobile-first AI assistant that handles product discovery, personalized recommendations, and order-taking for a retail business — built on a guarded, intent-routed agent architecture rather than a single chatbot prompt.

Originally built end-to-end for a coffee-shop use case, but the architecture is domain-agnostic: the agent coordinator, retrieval layer, and recommendation engine generalize to any retail or service business with a product catalog and a conversational front end.

---

## Why this isn't "just a chatbot wrapper"

A single LLM call with a system prompt breaks down fast in a real product: it can't reliably stay in scope, it can't separate "recommend me something" from "what's in this drink" from "add this to my order," and it can't be evaluated or improved piece by piece.

This platform is built around four design principles instead:

1. **Guard before you generate.** Every request passes a scope/safety gate *before* it reaches any specialist agent. Off-topic or unsafe input (e.g. asking for directions to another country) is rejected deterministically — it never reaches the LLM, the recommendation engine, or the vector store.
2. **Classify intent, then route.** A single conversational surface, but requests are classified and routed to the specialist agent built for that task — not answered by one generalist prompt trying to do everything.
3. **Specialists over generalists.** Order-taking, recommendations, and product detail lookup are separate agents with separate data sources, so each can be tuned, tested, and scaled independently.
4. **Choose infrastructure on evidence, not on the diagram.** The architecture was originally designed around a self-hosted Llama 3.1 model on serverless GPU infrastructure. In testing, response quality and reliability with the OpenAI API was meaningfully better for this use case — so the platform runs on OpenAI in its current form. The self-hosted path remains a documented option for cost-sensitive or data-residency-constrained deployments (see [Architecture Decisions](#architecture-decisions) below).

---

## Architecture

![Agent Architecture](docs/architecture/chatbot_agent_architecture.jpg)

The client experience — product catalog and chat interface:

![Mobile App](docs/screenshots/mobile_app.png)

For the full breakdown of every component, routing logic, and design rationale, see **[System Design →](docs/system-design.md)**.

```
User (React Native app)
    │
    ▼
API Endpoint
    │
    ▼
┌─────────────────────── Agent Coordinator ────────────────────────┐
│                                                                  │
│   Guard Agent ──▶ [Safe question?] ──NO──▶ Response (rejected)  │
│                          │                                       │
│                         YES                                      │
│                          ▼                                       │
│                 Input Classifier Agent                           │
│                          │                                       │
│            ┌─────────────┼─────────────┐                         │
│            ▼             ▼             ▼                         │
│      Order Agent   Recommendation   Details Agent                │
│            │          Agent              │                       │
└────────────┼─────────────┼───────────────┼───────────────────────┘
             │             │               │
             ▼             ▼               ▼
        OpenAI API   Trained Rec. Model  Pinecone
                      + OpenAI API      (vector DB / RAG)
                          │
                          ▼
                      Response ──▶ User
```

### Components

| Component | Role | Backing service |
|---|---|---|
| **Guard Agent** | Scope and safety gate — only allows requests relevant to the catalog/business domain through to the rest of the pipeline | OpenAI API |
| **Input Classifier Agent** | Determines intent and routes the request to the correct specialist agent | OpenAI API |
| **Order Agent** | Handles order creation and modification ("add this to my order") | OpenAI API |
| **Recommendation Agent** | Suggests products based on a trained recommendation model plus conversational context | Custom-trained recommendation model + OpenAI API |
| **Details Agent** | Answers product-specific questions (ingredients, price, description) via semantic retrieval | Pinecone (vector search / RAG) |
| **Mobile client** | Customer-facing chat + catalog browsing interface | React Native (Expo) |
| **Authentication** | User sign-up / sign-in — validated with Google Sign-In as the fastest path to test the auth flow end-to-end | Firebase Authentication |
| **Live data sync** | Real-time order status and conversation state sync to the client | Firebase Realtime Database |
| **Media & catalog storage** | Always-available source of truth for product images, descriptions, prices, and ratings — served live to the mobile client | Firebase Storage |

---

## Repository structure

```
.
├── ai-platform/                   # Backend: agent system, training, and data
│   ├── api/
│   │   ├── agents/                # Guard, Classifier, Order, Recommendation, Details agents
│   │   ├── agent_controller.py    # Orchestration layer — routes between agents
│   │   ├── main.py                # FastAPI application entrypoint
│   │   └── Dockerfile
│   ├── dataset/                   # Real transactional data: sales receipts, customers,
│   │                              #   inventory, sales targets — used to train the
│   │                              #   recommendation engine on actual purchase patterns
│   ├── experiments/               # Notebooks: vector DB build, recommendation training,
│   │                              #   Firebase sync, prompt engineering
│   ├── products/
│   │   └── images/                 # Product catalog: descriptions, copy, images
│   └── tests/                      # pytest suite for the agent pipeline
├── mobile-app/                     # React Native (Expo) customer-facing application
├── docs/
│   ├── system-design.md            # Full architecture write-up
│   ├── architecture/               # Architecture diagram
│   ├── screenshots/                # Mobile app UI
│   ├── deployment/                 # Firebase + RunPod deployment evidence
│   └── vector-search/              # Pinecone evidence
└── README.md
```

---

## Architecture decisions

This section exists because an architecture diagram should explain *why*, not just *what*.

**LLM: OpenAI API over self-hosted Llama 3.1.**
The platform was originally architected around a self-hosted Llama 3.1 model served on RunPod (serverless GPU infrastructure) — chosen to avoid per-token costs and keep inference infrastructure fully owned. In practice, the self-hosted model produced noticeably less reliable responses for intent classification and order handling than the OpenAI API. Given that reliability is the higher-priority constraint for a customer-facing assistant, the platform was moved to the OpenAI API. The RunPod/Llama path is still a validated, working option for scenarios where cost-per-request or data residency matter more than peak response quality — see `docs/deployment/runpod_serverless.png` for the deployed endpoint.

**Firebase for auth, real-time sync, and storage — not a single general-purpose database.**
Rather than using one database for everything, each Firebase product is used for what it's actually built for. Firebase Storage holds the live catalog — product images, descriptions, prices, and ratings — and is treated as the always-available source of truth the mobile client reads from, so catalog updates don't require a redeploy. Firebase Realtime Database handles order/conversation state that the client needs to reflect instantly. Firebase Authentication handles user identity, validated end-to-end with Google Sign-In as the fastest path to confirm the auth flow worked before investing in additional providers. This keeps each concern on infrastructure designed for it instead of forcing one general-purpose store to do all three jobs.

**Vector search: Pinecone over a local/in-memory index.**
The product catalog is small today but the retrieval layer is built on managed, persistent vector infrastructure (Pinecone) rather than an in-memory index, so catalog growth doesn't require an architecture change — only a re-index.

**Guardrails as a separate agent, not a prompt instruction.**
Scope enforcement ("only answer questions about this business") is handled as its own gated step in the pipeline, before classification or generation, rather than as an instruction inside a larger system prompt. This keeps off-topic and adversarial inputs from ever reaching the agents that have access to order-modification or recommendation logic.

**Recommendation engine as a trained model, not prompt-based suggestions.**
Product recommendations come from a model trained on catalog and interaction data (`experiments/recommendation_engine_training.ipynb`), combined with conversational context — not from asking the LLM to "suggest a product" with no grounding. The model is trained on real transactional data (`ai-platform/dataset/`: sales receipts, customer records, inventory, and sales targets), so recommendations reflect actual purchase patterns rather than synthetic preferences — the same category of data a retail recommendation system would use in production.

---

## Current state

Built and validated as an end-to-end system, with the following honest status per layer:

- ✅ **Backend / agent pipeline** — deployed and functional: Pinecone (vector search), Firebase (catalog data), RunPod (serverless inference endpoint, validated working).
- ✅ **LLM integration** — functional on OpenAI API, with a documented and tested self-hosted alternative path.
- ✅ **Recommendation engine** — trained and integrated into the Recommendation Agent.
- ✅ **Test coverage** — pytest suite (`ai-platform/tests/`) covering the agent pipeline.
- ⚠️ **Mobile client** — fully functional over local network / development build; not published to an app store or deployed to a public hosting environment.

---

## Evidence

Screenshots confirming the infrastructure described above was actually deployed and configured, not just coded:

| File | Confirms |
|---|---|
| `docs/vector-search/pinecone_indexes.png` | The product catalog indexed as vectors in Pinecone — same as any production vector database, queryable by the Details Agent |
| `docs/deployment/runpod_serverless.png` | Deployed RunPod serverless endpoint (the Llama 3.1 inference path referenced above) |
| `docs/deployment/firebase_authentication.png` | Firebase Authentication configured and active, validated with Google Sign-In |
| `docs/deployment/firebase_real_time.png` | Firebase Realtime Database in use |
| `docs/deployment/firebase_storage_images.png` | Firebase Storage serving live catalog images, descriptions, prices, and ratings |

---

## What I'd build next

- Rate limiting and abuse protection at the API gateway layer, ahead of any public deployment
- Automated evaluation set for the Guard Agent (precision/recall on in-scope vs. out-of-scope queries) rather than manual testing
- CI pipeline to retrain and redeploy the recommendation model on a schedule as catalog/interaction data grows
- App store deployment for the mobile client (Expo EAS build)

---

## Stack

**Frontend:** React Native (Expo)
**Backend:** Python, FastAPI-style agent services
**AI/ML:** OpenAI API, custom-trained recommendation model, RAG over Pinecone
**Infrastructure:** RunPod (serverless GPU, validated alternate inference path), Firebase (Authentication, Realtime Database, Storage)

---

## Contact

Christian Peña — [LinkedIn](https://www.linkedin.com/in/christian-vp/) · [christian.valldaresp@gmail.com](mailto:christian.valldaresp@gmail.com)