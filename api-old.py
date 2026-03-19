from fastapi import FastAPI
from prestasync import obtener_ids, obtener_producto, obtener_todo_stock, ejecutar_sync, guardar_producto
import psycopg2
from fastapi import BackgroundTasks
from fastapi import Header, HTTPException

API_KEY = "supersecreta123"

app = FastAPI()

sync_status = {
    "estado": "idle",
    "ultimo_resultado": None
}

# 🔐 Verificar API Key
def verificar_api_key(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="No autorizado")

# 🗄️ Conexión a DB
def conectar_db():
    return psycopg2.connect(
        host="localhost",
        database="prestasync",
        user="postgres",
        password="1234",
        port="5432"
    )


# 📦 Obtener todos los productos
@app.get("/productos")
def obtener_productos():
    conn = conectar_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM productos;")
    rows = cursor.fetchall()

    columnas = [desc[0] for desc in cursor.description]

    resultado = []
    for row in rows:
        resultado.append(dict(zip(columnas, row)))

    cursor.close()
    conn.close()

    return resultado


# ✅ Productos activos con stock
@app.get("/productos/activos")
def productos_activos():
    conn = conectar_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM productos
        WHERE active = true AND stock > 0;
    """)

    rows = cursor.fetchall()

    columnas = [desc[0] for desc in cursor.description]

    resultado = []
    for row in rows:
        resultado.append(dict(zip(columnas, row)))

    cursor.close()
    conn.close()

    return resultado


# ❌ Productos agotados
@app.get("/productos/agotados")
def productos_agotados():
    conn = conectar_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM productos
        WHERE stock = 0;
    """)

    rows = cursor.fetchall()

    columnas = [desc[0] for desc in cursor.description]

    resultado = []
    for row in rows:
        resultado.append(dict(zip(columnas, row)))

    cursor.close()
    conn.close()

    return resultado


# 💰 Valor total inventario
@app.get("/inventario/valor")
def valor_inventario():
    conn = conectar_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT SUM(price * stock) FROM productos;
    """)

    total = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    return {"valor_total": total}

# 🔄 Sincronizar datos
def sincronizar():
    global sync_status

    sync_status["estado"] = "procesando"

    conn = conectar_db()

    total = 0
    actualizados = 0
    agotados = 0

    try:
        ids = obtener_ids()
        stock_dict = obtener_todo_stock()

        for product_id in ids:
            data = obtener_producto(product_id, stock_dict)

            if data:
                guardar_producto(conn, data)

                total += 1
                actualizados += 1

                if data["stock"] == 0:
                    agotados += 1

        resultado = {
            "status": "ok",
            "productos_procesados": total,
            "productos_actualizados": actualizados,
            "agotados": agotados,
            "error": None
        }

        # 🔥 Guardar log
        guardar_log(conn, resultado)

        sync_status["estado"] = "completado"
        sync_status["ultimo_resultado"] = resultado

        return resultado

    except Exception as e:
        error_result = {
            "status": "error",
            "productos_procesados": total,
            "productos_actualizados": actualizados,
            "agotados": agotados,
            "error": str(e)
        }

        # 🔥 Guardar log incluso si falla
        guardar_log(conn, error_result)

        sync_status["estado"] = "error"
        sync_status["ultimo_resultado"] = error_result

        return error_result

    finally:
        conn.close()


# 🔄 Endpoint para sincronizar
@app.post("/sync")
def sync(background_tasks: BackgroundTasks, x_api_key: str = Header(...)):
    verificar_api_key(x_api_key)

    background_tasks.add_task(sincronizar)

    return {
        "status": "sync en proceso"
    }

# Endpoint para verificar estado de sincronización
@app.get("/sync/status")
def estado_sync():
    return sync_status

# Guardar logs de sincronización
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


# Endpoint para obtener logs de sincronización
@app.get("/sync/logs")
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