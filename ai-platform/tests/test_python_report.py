# test_realistic_massive2.py

import pytest
import random
import time
from datetime import datetime

# ----------------------------
# Funciones simuladas “realistas”
# ----------------------------

MENU = {
    "Café Americano":      {"price": 2.50, "available": True},
    "Latte":               {"price": 3.75, "available": True},
    "Cappuccino":          {"price": 3.50, "available": False},  # Sin stock
    "Pastel de Zanahoria": {"price": 1.25, "available": False},
    "Muffin":              {"price": 1.50, "available": True},
    "Té Verde":            {"price": 2.00, "available": True},
    "Chocolate Caliente":  {"price": 2.75, "available": True},
}

def get_menu_item(name):
    # Simula un retardo de red/basede datos
    time.sleep(random.uniform(0.01, 0.05))
    if name not in MENU:
        raise ValueError(f"Item '{name}' no existe en el menú.")
    return MENU[name]

def place_order(customer_id, items):
    # Simula procesamiento con retardo
    time.sleep(random.uniform(0.01, 0.05))
    if not isinstance(customer_id, int) or customer_id <= 0:
        raise ValueError("ID de cliente inválido.")
    if not items:
        raise ValueError("Lista de items vacía.")
    order_total = 0.0
    for item_name, qty in items.items():
        if item_name not in MENU:
            raise ValueError(f"Item '{item_name}' no existe.")
        if not MENU[item_name]["available"]:
            raise RuntimeError(f"Item '{item_name}' no disponible.")
        time.sleep(random.uniform(0.005, 0.02))  # retardo por ítem
        order_total += MENU[item_name]["price"] * qty
    return {
        "order_id": f"ORD{customer_id}{datetime.now().strftime('%H%M%S%f')}",
        "total": round(order_total, 2)
    }

def calculate_total(order_items):
    time.sleep(random.uniform(0.01, 0.04))
    if not isinstance(order_items, dict):
        raise TypeError("Formato de pedido inválido.")
    total = 0.0
    for name, qty in order_items.items():
        item = get_menu_item(name)
        total += item["price"] * qty
    return round(total, 2)

def generate_invoice_data(order_id):
    time.sleep(random.uniform(0.01, 0.03))
    if not isinstance(order_id, str) or not order_id.startswith("ORD"):
        raise ValueError("Order ID inválido para generar factura.")
    return {
        "invoice_number": f"INV-{order_id}",
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "amount": float(order_id.count("ORD") * 7.50)  # lógica ficticia
    }

def send_email(recipient, content):
    time.sleep(random.uniform(0.005, 0.02))
    if "@" not in recipient or "." not in recipient.split("@")[-1]:
        return False
    time.sleep(random.uniform(0.01, 0.03))
    return True

STORE_HOURS = {
    "Lunes":     "7:00-20:00",
    "Martes":    "7:00-20:00",
    "Miércoles": "7:00-20:00",
    "Jueves":    "7:00-20:00",
    "Viernes":   "7:00-22:00",
    "Sábado":    "8:00-22:00",
    "Domingo":   "Cerrado",
}

def get_store_hours(day):
    time.sleep(random.uniform(0.005, 0.02))
    if day not in STORE_HOURS:
        raise ValueError("Día inválido.")
    return STORE_HOURS[day]

STORES = [
    {"name": "Café Centro", "lat": 13.700, "lon": -89.200},
    {"name": "Café Norte",  "lat": 13.750, "lon": -89.180},
    {"name": "Café Sur",    "lat": 13.650, "lon": -89.210},
]

def find_nearest_store(lat, lon):
    time.sleep(random.uniform(0.01, 0.04))
    candidates = []
    for store in STORES:
        dist_lat = abs(store["lat"] - lat)
        dist_lon = abs(store["lon"] - lon)
        time.sleep(random.uniform(0.002, 0.01))  # retardo mínimo
        if dist_lat < 0.15 and dist_lon < 0.15:
            candidates.append((dist_lat + dist_lon, store["name"]))
    if not candidates:
        return None
    return sorted(candidates, key=lambda x: x[0])[0][1]

def apply_promotion(order_items):
    time.sleep(random.uniform(0.01, 0.03))
    total = calculate_total(order_items)
    if total >= 15.00:
        return round(total * 0.85, 2)  # 15% de descuento
    return total

USERS = {
    "user1": "password123",
    "admin": "adminpass",
    "juan":  "juan2025"
}

def validate_user_login(username, password):
    time.sleep(random.uniform(0.005, 0.02))
    return USERS.get(username) == password

USER_PREFS = {
    1: {"bebida": "Latte", "tamaño": "Grande"},
    2: {"bebida": "Cappuccino", "tamaño": "Mediano"},
    3: {"bebida": "Chocolate Caliente", "tamaño": "Pequeño"},
}

def get_user_preferences(user_id):
    time.sleep(random.uniform(0.005, 0.02))
    if user_id not in USER_PREFS:
        raise KeyError("Usuario no encontrado.")
    return USER_PREFS[user_id]

def generate_coupon(user_id):
    time.sleep(random.uniform(0.01, 0.03))
    if user_id <= 0:
        raise ValueError("ID de usuario inválido.")
    # 20% de probabilidad de fallo interno
    if random.random() < 0.2:
        raise RuntimeError("Error interno al generar cupón.")
    return f"CUPON-{user_id}-{random.randint(1000,9999)}"

# ---------------------------------------
# INICIAN LOS TESTS CON pytest
# ---------------------------------------

@pytest.mark.parametrize("item_name, expected_price", [
    ("Café Americano", 2.50),
    ("Latte", 3.75),
    ("Té Verde", 2.00),
])
def test_get_menu_item_success(item_name, expected_price):
    """Test A: Obtener item existente del menú (Debe pasar)"""
    item = get_menu_item(item_name)
    assert item["price"] == expected_price

@pytest.mark.parametrize("item_name", [
    "Espresso",
    "Batido",
    "Churro"
])
def test_get_menu_item_not_found(item_name):
    """Test B: Obtener item inexistente (Debe fallar)"""
    with pytest.raises(ValueError):
        get_menu_item(item_name)

def test_place_order_success_random():
    """Test C: Colocar orden válida con datos aleatorios (Debe pasar)"""
    productos = [k for k,v in MENU.items() if v["available"]]
    selec = random.sample(productos, k=random.randint(1,3))
    cantidades = {item: random.randint(1,3) for item in selec}
    order = place_order(random.randint(1, 10), cantidades)
    assert "order_id" in order
    assert order["total"] > 0

@pytest.mark.parametrize("cid, items", [
    (-1, {"Café Americano":1}),  # ID inválido
    (2, {}),                     # Lista vacía
])
def test_place_order_invalid_inputs(cid, items):
    """Test D: ID o lista inválida (Debe fallar)"""
    with pytest.raises((ValueError, RuntimeError)):
        place_order(cid, items)

def test_place_order_item_unavailable():
    """Test E: Item no disponible en pedido (Debe fallar)"""
    with pytest.raises(RuntimeError):
        place_order(3, {"Cappuccino": 1})

@pytest.mark.parametrize("order_items, expected", [
    ({"Latte": 2, "Muffin": 1}, 3.75*2 + 1.50*1),
    ({"Chocolate Caliente": 3}, 2.75*3),
])
def test_calculate_total_correct(order_items, expected):
    """Test F: calculate_total con datos válidos (Debe pasar)"""
    total = calculate_total(order_items)
    assert total == round(expected, 2)

def test_calculate_total_type_error():
    """Test G: calculate_total recibe tipo inválido (Debe fallar)"""
    with pytest.raises(TypeError):
        calculate_total(["Latte", "Muffin"])

@pytest.mark.parametrize("order_id", [
    "ORD12345",
    "ORD54321"
])
def test_generate_invoice_data_success(order_id):
    """Test H: Generar datos de factura (Debe pasar)"""
    data = generate_invoice_data(order_id)
    assert data["invoice_number"] == "INV-" + order_id

def test_generate_invoice_data_invalid():
    """Test I: Generar factura con ID inválido (Debe fallar)"""
    with pytest.raises(ValueError):
        generate_invoice_data("123XYZ")

@pytest.mark.parametrize("recipient, expected", [
    ("cliente@ejemplo.com", True),
    ("user@dominio", False),
    ("sin_arroba.com", False),
])
def test_send_email_varied(recipient, expected):
    """Test J: Envío de email válido e inválido (Mix)"""
    result = send_email(recipient, "Hola")
    assert result is expected

@pytest.mark.parametrize("day, expected", [
    ("Lunes", "7:00-20:00"),
    ("Domingo", "Cerrado"),
])
def test_get_store_hours_success(day, expected):
    """Test K: Obtener horario de tienda válido (Debe pasar)"""
    assert get_store_hours(day) == expected

def test_get_store_hours_invalid():
    """Test L: Obtener horario día inválido (Debe fallar)"""
    with pytest.raises(ValueError):
        get_store_hours("Funday")

@pytest.mark.parametrize("coords, expected_in", [
    ((13.705, -89.195), ["Café Centro", "Café Norte", "Café Sur"]),
    ((14.200, -89.500), [None]),
])
def test_find_nearest_store_varied(coords, expected_in):
    """Test M: Encontrar tienda cercana (Mix encontrado / no)"""
    name = find_nearest_store(coords[0], coords[1])
    assert name in expected_in

@pytest.mark.parametrize("order_items, threshold, expected", [
    ({"Latte": 4}, 15.00, True),   # 3.75*4 = 15.00 -> con descuento
    ({"Muffin": 1}, 15.00, False), # 1.50*1 < 15.00 -> sin descuento
])
def test_apply_promotion_threshold(order_items, threshold, expected):
    """Test N: apply_promotion con y sin descuento"""
    total_before = calculate_total(order_items)
    total_after = apply_promotion(order_items)
    if total_before >= threshold:
        assert total_after < total_before
    else:
        assert total_after == total_before

@pytest.mark.parametrize("username,password,expected", [
    ("user1", "password123", True),
    ("juan", "wrongpass", False),
    ("no_user", "nopass", False),
])
def test_validate_user_login_varied(username, password, expected):
    """Test O: Validar login de usuario (Mix correctos/incorrectos)"""
    assert validate_user_login(username, password) is expected

@pytest.mark.parametrize("user_id, expect_error", [
    (1, False),
    (3, False),
    (999, True),
])
def test_get_user_preferences_varied(user_id, expect_error):
    """Test P: Obtener pref usuario (Mix válido / no)"""
    if expect_error:
        with pytest.raises(KeyError):
            get_user_preferences(user_id)
    else:
        prefs = get_user_preferences(user_id)
        assert "bebida" in prefs and "tamaño" in prefs

@pytest.mark.parametrize("user_id", [1, 2, -1, 0])
def test_generate_coupon_varied(user_id):
    """Test Q: Generar cupón para usuario (Mix éxito/falla)"""
    if user_id <= 0:
        with pytest.raises(ValueError):
            generate_coupon(user_id)
    else:
        try:
            coupon = generate_coupon(user_id)
            assert coupon.startswith("CUPON-")
        except RuntimeError:
            pytest.skip("Error interno simulado al generar cupón")

def test_order_and_invoice_flow():
    """Test R: Flujo completo pedido + factura (Debe pasar)"""
    customer_id = random.randint(1,10)
    items = {"Café Americano": 1, "Muffin": 2}
    order = place_order(customer_id, items)
    assert "order_id" in order
    inv = generate_invoice_data(order["order_id"])
    assert inv["invoice_number"] == "INV-" + order["order_id"]

def test_bulk_calculation():
    """Test S: Cálculo de totales en lote (Debe pasar)"""
    for i in range(5):
        order_items = {"Latte": random.randint(1,3), "Té Verde": random.randint(1,2)}
        total = calculate_total(order_items)
        assert total >= 0

def test_read_sales_report_file(tmp_path):
    """Test T: Leer archivo de ventas simulado (Debe pasar)"""
    file = tmp_path / "sales.txt"
    content = "2025-05-01, Café Americano, 3\n2025-05-01, Latte, 2"
    file.write_text(content)
    data = file.read_text().splitlines()
    assert len(data) == 2
    assert "Café Americano" in data[0]

def test_invoice_date_format():
    """Test U: Verificar formato de fecha en invoice (Debe pasar)"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    assert len(now) == 19
    with pytest.raises(ValueError):
        datetime.strptime("2025/05/01", "%Y-%m-%d %H:%M:%S")

# ------------------------------------------------
# TESTS INTENCIONALMENTE FALLIDOS Y ALEATORIOS
# ------------------------------------------------

def test_forced_fail_1():
    """Test X: Prueba forzada que falla"""
    assert False, "Fallo simulado intencional"

def test_forced_fail_2():
    """Test Y: Otra prueba forzada"""
    x = 1 + 1
    assert x == 3, f"Se esperaba 3 pero fue {x}"

def test_flaky_random_fail():
    """Test Z: Prueba aleatoria que falla a veces"""
    val = random.random()
    time.sleep(random.uniform(0.01, 0.03))
    assert val > 0.9, f"Random val={val:.3f} no es >0.9"

@pytest.mark.skip(reason="Demostración de test skip")
def test_demo_skipped():
    """Test Skip: Este test se omite intencionalmente."""
    assert True

@pytest.mark.xfail(reason="Se espera fallo", strict=False)
def test_demo_expected_failure():
    """Test Xfail: Fallo esperado."""
    assert False

@pytest.mark.xfail(reason="Se esperaba fallo pero pasará (xpass)", strict=True)
def test_demo_unexpected_pass():
    """Test Xpass: Se esperaba fallo pero pasará."""
    assert True

def test_demo_error():
    """Test Error: Lanza excepción no controlada."""
    raise RuntimeError("Error simulado para test_demo_error")

# 1) Intentar obtener un ítem del menú pasando un tipo incorrecto
def test_get_menu_item_type_error():
    """Test Negativo: get_menu_item con tipo no-string debe fallar"""
    with pytest.raises(TypeError):
        _ = get_menu_item(12345)  # Esperamos TypeError porque name no es string

# 2) Colocar un pedido con cantidad negativa en items
def test_place_order_negative_quantity():
    """Test Negativo: place_order con cantidad negativa en items debe fallar"""
    with pytest.raises(ValueError):
        place_order(1, {"Café Americano": -2})

# 3) Calcular total donde uno de los keys del dict es None
def test_calculate_total_with_none_key():
    """Test Negativo: calculate_total recibe una llave None en el diccionario"""
    with pytest.raises(TypeError):
        calculate_total({None: 2, "Latte": 1})

# 4) Generar factura pero pasar un order_id con espacios y sin prefijo
def test_generate_invoice_data_invalid_format_spaces():
    """Test Negativo: generate_invoice_data con string extraño (espacios)"""
    with pytest.raises(ValueError):
        generate_invoice_data(" ORD  000")  # No empieza con 'ORD' concateneado

# 5) Envío de correo con un receptor demasiado corto
def test_send_email_too_short():
    """Test Negativo: send_email con 'a@b' (muy corto) debe fallar"""
    # Aunque técnicamente 'a@b' no tiene '.', el método solo chequea '.' tras '@'
    assert send_email("a@b", "Hola") is False

# 6) Obtener horario de tienda pasando un string en minúsculas
def test_get_store_hours_case_sensitive():
    """Test Negativo: get_store_hours con 'lunes' (minúsculas) debe fallar"""
    with pytest.raises(ValueError):
        get_store_hours("lunes")  # la clave es 'Lunes' con mayúscula

# 7) Encontrar tienda cercana con coordenadas fuera de rango numérico
def test_find_nearest_store_out_of_range():
    """Test Negativo: find_nearest_store con lat/lon inválidos (extremos)"""
    # Latitud > 90 o < -90, o longitud > 180 o < -180, se trata de datos absurdos
    # Aunque la función no valide rangos, acabaría devolviendo None
    # Pero para simular un error interno, introducimos un valor no numérico
    with pytest.raises(TypeError):
        find_nearest_store("13.700", None)  # números como string o None

# 8) Aplicar promoción pero pasar un valor no-diccionario
def test_apply_promotion_invalid_input():
    """Test Negativo: apply_promotion recibe un tipo no-dict debe fallar"""
    with pytest.raises(TypeError):
        apply_promotion(["Café Americano", 1])  # Lista en lugar de dict

# 9) Validar login con username None
def test_validate_user_login_none_username():
    """Test Negativo: validate_user_login con username None debe devolver False"""
    # Validación: no levanta excepción, pero retorna False
    assert validate_user_login(None, "password123") is False

# 10) Obtener preferencias de usuario con ID negativo
def test_get_user_preferences_negative_id():
    """Test Negativo: get_user_preferences con ID negativo debe fallar"""
    with pytest.raises(KeyError):
        get_user_preferences(-5)

# 11) Generar cupón con un ID muy grande (al borde de mantener la lógica interna)
def test_generate_coupon_large_id():
    """Test Negativo: generate_coupon con un ID extremadamente grande (errores internos posible)"""
    # Si el ID > 0, entra al try. Pero dado que random < 0.2 falla a veces, podemos forzar repeticiones:
    errored = False
    for _ in range(10):
        try:
            coupon = generate_coupon(999999999)
            assert coupon.startswith("CUPON-999999999-")
        except RuntimeError:
            errored = True
            break
    # Si nunca arroja RuntimeError, nos convencemos de que no hubo falla; 
    # pero esperamos al menos una iteración con error (caso realista de fallo interno)
    assert errored, "Se esperaba al menos un RuntimeError al generar cupón con ID muy grande."

# 12) Leer archivo de ventas pasando un tmp_path sin escribir contenido
def test_read_sales_report_file_empty(tmp_path):
    """Test Negativo: leer sales.txt si el archivo está vacío (debe retornar lista vacía o fallar)"""
    file = tmp_path / "sales.txt"
    file.write_text("")  # Creamos el archivo pero sin contenido
    data = file.read_text().splitlines()
    assert data == []

# 13) Verificar formato de fecha malformado con otro formato
def test_invoice_date_format_wrong_format():
    """Test Negativo: testear strptime con formato equivocado provoca ValueError"""
    with pytest.raises(ValueError):
        datetime.strptime("31-12-2025 25:61:00", "%Y-%m-%d %H:%M:%S")

# 14) Calcular total de un pedido que incluya un producto inexistente
def test_calculate_total_nonexistent_product():
    """Test Negativo: calculate_total con un producto que no existe en MENU"""
    with pytest.raises(ValueError):
        calculate_total({"Mocha": 1})  # 'Mocha' no figura en MENU

# 15) Colocar orden con customer_id como float
def test_place_order_customer_id_float():
    """Test Negativo: place_order pasando un ID float (debe fallar)"""
    with pytest.raises(ValueError):
        place_order(3.1415, {"Latte": 1})

# 16) Obtener menú pasando una cadena vacía
def test_get_menu_item_empty_string():
    """Test Negativo: get_menu_item con '' (string vacío) debe fallar"""
    with pytest.raises(ValueError):
        get_menu_item("")

# 17) Generar factura con order_id que contenga caracteres especiales
def test_generate_invoice_data_special_chars():
    """Test Negativo: generate_invoice_data con order_id conteniendo caracteres especiales"""
    with pytest.raises(ValueError):
        generate_invoice_data("ORD#$$!")

# 18) Enviar email con un dominio inexistente (sin punto)
def test_send_email_no_domain_dot():
    """Test Negativo: send_email con 'user@no_domain' (sin punto) debe retornar False"""
    assert send_email("user@no_domain", "Mensaje") is False

# 19) Obtener horario de tienda pasando un entero
def test_get_store_hours_int():
    """Test Negativo: get_store_hours con tipo incorrecto (int) debería fallar"""
    with pytest.raises(ValueError):
        get_store_hours(202505)

# 20) Encontrar tienda cercana con lat y lon fuera del rango plausible
def test_find_nearest_store_edge_coordinates():
    """Test Negativo: find_nearest_store con coordenadas extremas no numéricas"""
    with pytest.raises(TypeError):
        find_nearest_store(None, "nan")

# 21) Verificar que apply_promotion arroje error si el cálculo interno falla
def test_apply_promotion_internal_failure(monkeypatch):
    """Test Negativo: if calculate_total arroja TypeError, apply_promotion también falla"""
    # Forzamos calculate_total para que lance TypeError
    monkeypatch.setattr(__name__, "calculate_total", lambda x: (_ for _ in ()).throw(TypeError("Falló internamente")))
    with pytest.raises(TypeError):
        apply_promotion({"Latte": 1})