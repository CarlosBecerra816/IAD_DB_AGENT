from fastapi import FastAPI, Depends, HTTPException, APIRouter
from sqlalchemy.orm import Session
from typing import Type, Any, List

from database import get_db
import models
import schemas
from fastapi import FastAPI, Depends, HTTPException, APIRouter
from sqlalchemy.orm import Session
from typing import Type, Any, List
from contextlib import asynccontextmanager

from database import get_db
import models
import schemas
from mqtt_client import connect_mqtt, publish_mqtt_message

app = FastAPI(title="Agent Management API")

# Función fábrica para generar CRUD completo para cualquier tabla
def create_crud_router(model: Type[Any], schema_create: Type[Any], schema_out: Type[Any], prefix: str):
    router = APIRouter(prefix=prefix, tags=[prefix.strip("/").capitalize()])

    @router.post("/", response_model=schema_out)
    def create_item(item: schema_create, db: Session = Depends(get_db)):
        db_item = model(**item.model_dump())
        db.add(db_item)
        db.commit()
        db.refresh(db_item)
        return db_item

    @router.get("/", response_model=List[schema_out])
    def read_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
        return db.query(model).offset(skip).limit(limit).all()

    @router.get("/{item_id}", response_model=schema_out)
    def read_item(item_id: int, db: Session = Depends(get_db)):
        item = db.query(model).filter(model.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="Item no encontrado")
        return item

    @router.delete("/{item_id}")
    def delete_item(item_id: int, db: Session = Depends(get_db)):
        item = db.query(model).filter(model.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="Item no encontrado")
        db.delete(item)
        db.commit()
        return {"mensaje": "Eliminado correctamente"}

    return router

# Registramos las 8 tablas dinámicamente
app.include_router(create_crud_router(models.User, schemas.UserCreate, schemas.UserOut, "/users"))
app.include_router(create_crud_router(models.Role, schemas.RoleCreate, schemas.RoleOut, "/roles"))
app.include_router(create_crud_router(models.Classroom, schemas.ClassroomCreate, schemas.ClassroomOut, "/classrooms"))
app.include_router(create_crud_router(models.Agent, schemas.AgentCreate, schemas.AgentOut, "/agents"))
app.include_router(create_crud_router(models.AgentUpdate, schemas.AgentUpdateCreate, schemas.AgentUpdateOut, "/agent-updates"))
app.include_router(create_crud_router(models.AccessLog, schemas.AccessLogCreate, schemas.AccessLogOut, "/access-logs"))
app.include_router(create_crud_router(models.RoleUser, schemas.RoleUserCreate, schemas.RoleUserOut, "/role-users"))

access_permission_router = APIRouter(prefix="/access-permissions", tags=["Access-permissions"])

@access_permission_router.post("/", response_model=schemas.AccessPermissionOut)
def create_access_permission(item: schemas.AccessPermissionCreate, db: Session = Depends(get_db)):
    connect_mqtt()
    # Guardar en BD
    db_item = models.AccessPermission(**item.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)

    # Buscar información del usuario para el JSON de MQTT
    user = db.query(models.User).filter(models.User.id == item.user_id).first()
    if user:
        # Extraer el rol (tomamos el primero si tiene varios, o "SIN ROL" si no tiene)
        role_name = "SIN ROL"
        if user.roles:
            # user.roles es una lista de la tabla puente RoleUser. Accedemos al modelo Role relacionado.
            role_name = user.roles[0].role.code 

        # Construir y enviar Payload (Respetando tus errores ortográficos intencionales 'mesagge')
        payload = {
            "sender": "agent_database",
            "message_type": "Request",
            "message": {
                "operation": "NEW_USER",
                "id": user.id,
                "name": user.name,
                "role": "admin",
                "code": user.code,
                "access": True,
            },
            "expecting_response": "No",
        }
        publish_mqtt_message(payload)

    return db_item

@access_permission_router.delete("/{item_id}")
def delete_access_permission(item_id: int, db: Session = Depends(get_db)):
    # Buscar el permiso
    item = db.query(models.AccessPermission).filter(models.AccessPermission.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item no encontrado")

    # Obtener el usuario ANTES de borrar el registro
    user = db.query(models.User).filter(models.User.id == item.user_id).first()

    # Borrar de BD
    db.delete(item)
    db.commit()

    # Construir y enviar Payload de borrado
    if user:
        payload = {
            "sender": "agent_database",
            "message_type": "Request",
            "message": {
                "operation": "RM_USER",
                "id": user.id,
                "code": user.code,
                "access": False,
            },
            "expecting_response": "No",
        }
        publish_mqtt_message(payload)

    return {"mensaje": "Eliminado correctamente"}

@access_permission_router.get("/", response_model=List[schemas.AccessPermissionOut])
def read_access_permissions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.AccessPermission).offset(skip).limit(limit).all()

@access_permission_router.get("/{item_id}", response_model=schemas.AccessPermissionOut)
def read_access_permission(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.AccessPermission).filter(models.AccessPermission.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item no encontrado")
    return item

# Incluimos el router personalizado a la app
app.include_router(access_permission_router)

@app.get("/")
def root():
    return {"mensaje": "API funcionando con integración MQTT"}