from fastapi import APIRouter, Depends, BackgroundTasks
from app.core.security import verificar_api_key
from app.services.sync_service import ejecutar_sync
from app.db.connection import conectar_db
from app.services.product_service import (
    obtener_productos,
    productos_activos,
    productos_agotados,
    valor_inventario
)

from app.services.log_service import obtener_logs

router = APIRouter()

sync_status = {"estado": "idle", "ultimo_resultado": None}


@router.post("/sync")
def sync(background_tasks: BackgroundTasks, api_key: str = Depends(verificar_api_key)):
    background_tasks.add_task(run_sync)
    return {"status": "sync en proceso"}


def run_sync():
    global sync_status

    sync_status["estado"] = "procesando"

    resultado = ejecutar_sync()

    sync_status["estado"] = "completado"
    sync_status["ultimo_resultado"] = resultado


@router.get("/sync/status")
def estado_sync():
    return sync_status


@router.get("/productos")
def get_productos():
    return obtener_productos()


@router.get("/productos/activos")
def get_activos():
    return productos_activos()


@router.get("/productos/agotados")
def get_agotados():
    return productos_agotados()


@router.get("/inventario/valor")
def get_valor():
    return valor_inventario()


@router.get("/sync/logs")
def get_logs():
    return obtener_logs()