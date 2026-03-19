from app.db.connection import conectar_db

def ejecutar_query(query, params=None):
    conn = conectar_db()
    cursor = conn.cursor()

    cursor.execute(query, params or ())
    rows = cursor.fetchall()

    columnas = [desc[0] for desc in cursor.description]

    resultado = [
        dict(zip(columnas, row))
        for row in rows
    ]

    cursor.close()
    conn.close()

    return resultado


def obtener_productos():
    return ejecutar_query("SELECT * FROM productos;")


def productos_activos():
    return ejecutar_query("""
        SELECT * FROM productos
        WHERE active = true AND stock > 0;
    """)


def productos_agotados():
    return ejecutar_query("""
        SELECT * FROM productos
        WHERE stock = 0;
    """)


def valor_inventario():
    conn = conectar_db()
    cursor = conn.cursor()

    cursor.execute("SELECT SUM(price * stock) FROM productos;")
    total = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    return {"valor_total": total}