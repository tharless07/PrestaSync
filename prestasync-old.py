import psycopg2
import requests
import xml.etree.ElementTree as ET
import json
from concurrent.futures import ThreadPoolExecutor, as_completed

# 🔐 Configuración
API_KEY = "LVER9UCBIXSVK35WYVSHI58Y1M2HDZZ6"
BASE_URL = "https://distri-kb.com/api/products"
STOCK_URL = "https://distri-kb.com/api/stock_availables"

AUTH = (API_KEY, "")
HEADERS = {"User-Agent": "PrestaSync"}

# 🗄️ Conexión a DB
def conectar_db():
    return psycopg2.connect(
        host="localhost",
        database="prestasync",
        user="postgres",
        password="1234",
        port="5432"
    )

# 📦 Obtener IDs
def obtener_ids():
    try:
        response = requests.get(BASE_URL, auth=AUTH, headers=HEADERS, timeout=30)
        root = ET.fromstring(response.text)

        return [p.attrib["id"] for p in root.find("products")]

    except Exception as e:
        print(f"Error obteniendo IDs: {e}")
        return []


# 📊 Obtener todo el stock
def obtener_todo_stock():
    url = f"{STOCK_URL}?display=full"

    try:
        response = requests.get(url, auth=AUTH, headers=HEADERS, timeout=30)
        root = ET.fromstring(response.text)

        stock_dict = {}
        for stock in root.find("stock_availables"):
            product_id = stock.find("id_product").text
            quantity = int(stock.find("quantity").text)
            stock_dict[product_id] = quantity

        return stock_dict

    except Exception as e:
        print(f"Error obteniendo stock: {e}")
        return {}


# 🧠 Obtener producto
def obtener_producto(product_id, stock_dict):
    url = f"{BASE_URL}/{product_id}"

    try:
        response = requests.get(url, auth=AUTH, headers=HEADERS, timeout=30)

        if response.status_code != 200:
            return None

        root = ET.fromstring(response.text)
        product = root.find("product")

        name = product.find("name").find("language").text
        price = float(product.find("price").text)
        active = bool(int(product.find("active").text))

        stock = stock_dict.get(product_id, 0)

        return {
            "id": product_id,
            "name": name,
            "price": price,
            "stock": stock,
            "active": active
        }

    except Exception as e:
        print(f"Error producto {product_id}: {e}")
        return None

# 💾 Guardar producto en DB
def guardar_producto(conn, producto):
    cursor = conn.cursor()

    query = """
    INSERT INTO productos (id, name, price, stock, active)
    VALUES (%s, %s, %s, %s, %s)
    ON CONFLICT (id) DO UPDATE SET
        name = EXCLUDED.name,
        price = EXCLUDED.price,
        stock = EXCLUDED.stock,
        active = EXCLUDED.active,
        updated_at = CURRENT_TIMESTAMP;
    """

    cursor.execute(query, (
        producto["id"],
        producto["name"],
        producto["price"],
        producto["stock"],
        producto["active"]
    ))

    conn.commit()
    cursor.close()

# 🔄 Sincronizar datos
def ejecutar_sync(conn):
    ids = obtener_ids()
    stock_dict = obtener_todo_stock()

    resultados = []

    for product_id in ids:
        data = obtener_producto(product_id, stock_dict)
        if data:
            guardar_producto(conn, data)
            resultados.append(data)

    return resultados


# 🚀 MAIN con multithreading
def main():
    ids = obtener_ids()
    stock_dict = obtener_todo_stock()

    productos = []

    agotado = 0
    unidades_disponibles = 0
    productos_activos = 0
    total_unidades_activas = 0
    valor_inventario = 0
    valor_inventario_activo = 0

    # 🔥 THREAD POOL
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [
            executor.submit(obtener_producto, product_id, stock_dict)
            for product_id in ids
        ]

        conn = conectar_db()

        for future in as_completed(futures):
            data = future.result()

            if data:
                guardar_producto(conn, data)
                productos.append(data)

                if data["stock"] == 0:
                    agotado += 1

                unidades_disponibles += data["stock"]

                if data["active"]:
                    productos_activos += 1
                    total_unidades_activas += data["stock"]
                    valor_inventario_activo += data["stock"] * data["price"]

                valor_inventario += data["stock"] * data["price"]

    # 🔎 Filtrar
    productos_filtrados = [
        p for p in productos if p["active"] and p["stock"] > 0
    ]

    # 💾 Guardar JSON
    with open("productos.json", "w", encoding="utf-8") as f:
        json.dump(productos_filtrados, f, indent=4, ensure_ascii=False)

    print("\nArchivo productos.json creado ✅")

    # 📊 Reporte
    print("--------------------------------")
    print("\nEstadísticas:")
    print(f"Total productos: {len(ids)}")
    print(f"Total productos activos: {productos_activos}")
    print(f"Total unidades disponibles: {unidades_disponibles}")
    print(f"Total unidades en productos activos: {total_unidades_activas}")
    print(f"Total productos agotados: {agotado}")
    print(f"Valor total del inventario: {valor_inventario}")
    print(f"Valor total del inventario activo: {valor_inventario_activo}")
    conn.close()

if __name__ == "__main__":
    main()