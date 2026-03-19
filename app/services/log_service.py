from app.db.connection import conectar_db

def guardar_log(conn, datos):
    cursor = conn.cursor()

    query = """
    INSERT INTO sync_logs (
        productos_procesados,
        productos_actualizados,
        productos_agotados,
        status,
        error
    )
    VALUES (%s, %s, %s, %s, %s);
    """

    cursor.execute(query, (
        datos.get("productos_procesados"),
        datos.get("productos_actualizados"),
        datos.get("agotados"),
        datos.get("status"),
        datos.get("error")
    ))

    conn.commit()
    cursor.close()


def obtener_logs():
    conn = conectar_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM sync_logs
        ORDER BY id DESC
        LIMIT 50;
    """)

    rows = cursor.fetchall()
    columnas = [desc[0] for desc in cursor.description]

    resultado = [
        dict(zip(columnas, row))
        for row in rows
    ]

    cursor.close()
    conn.close()

    return resultado