import requests
import xml.etree.ElementTree as ET
from app.core.config import PRESTA_CONFIG
from app.db.connection import conectar_db
from app.services.log_service import guardar_log

AUTH = (PRESTA_CONFIG["api_key"], "")
HEADERS = {"User-Agent": "PrestaSync"}


def obtener_ids():
    response = requests.get(PRESTA_CONFIG["base_url"], auth=AUTH, headers=HEADERS, timeout=30)
    root = ET.fromstring(response.text)
    return [p.attrib["id"] for p in root.find("products")]


def obtener_todo_stock():
    url = f"{PRESTA_CONFIG['stock_url']}?display=full"
    response = requests.get(url, auth=AUTH, headers=HEADERS, timeout=30)

    root = ET.fromstring(response.text)

    stock_dict = {}
    for stock in root.find("stock_availables"):
        product_id = stock.find("id_product").text
        quantity = int(stock.find("quantity").text)
        stock_dict[product_id] = quantity

    return stock_dict


def obtener_producto(product_id, stock_dict):
    url = f"{PRESTA_CONFIG['base_url']}/{product_id}"
    response = requests.get(url, auth=AUTH, headers=HEADERS, timeout=30)

    if response.status_code != 200:
        return None

    root = ET.fromstring(response.text)
    product = root.find("product")

    return {
        "id": product_id,
        "name": product.find("name").find("language").text,
        "price": float(product.find("price").text),
        "active": bool(int(product.find("active").text)),
        "stock": stock_dict.get(product_id, 0)
    }


def guardar_producto(cursor, producto):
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


def ejecutar_sync():
    conn = conectar_db()
    cursor = conn.cursor()

    total = 0
    actualizados = 0
    agotados = 0

    try:
        ids = obtener_ids()
        stock_dict = obtener_todo_stock()

        for product_id in ids:
            data = obtener_producto(product_id, stock_dict)

            if data:
                guardar_producto(cursor, data)

                total += 1
                actualizados += 1

                if data["stock"] == 0:
                    agotados += 1

        conn.commit()

        resultado = {
            "status": "ok",
            "productos_procesados": total,
            "productos_actualizados": actualizados,
            "agotados": agotados,
            "error": None
        }

        guardar_log(conn, resultado)

        return resultado

    except Exception as e:
        conn.rollback()

        error_result = {
            "status": "error",
            "productos_procesados": total,
            "productos_actualizados": actualizados,
            "agotados": agotados,
            "error": str(e)
        }

        guardar_log(conn, error_result)
        
        return error_result

    finally:
        cursor.close()
        conn.close()