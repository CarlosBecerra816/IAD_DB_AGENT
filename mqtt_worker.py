import json
import ssl
import paho.mqtt.client as mqtt
from database import SessionLocal
import models
import schemas
from datetime import datetime,timezone

BROKER_HOST = "bbf91f19.ala.us-east-1.emqxsl.com"
BROKER_PORT = 8883
USERNAME = "western_test"
PASSWORD = "123456789"
SUBSCRIBE_TOPIC = "database_agent"
CLIENT_ID = "database_agent"

ENTITY_MAP = {
    "users": {"model": models.User, "out": schemas.UserOut, "create": schemas.UserCreate},
    "roles": {"model": models.Role, "out": schemas.RoleOut, "create": schemas.RoleCreate},
    "classrooms": {"model": models.Classroom, "out": schemas.ClassroomOut, "create": schemas.ClassroomCreate},
    "agents": {"model": models.Agent, "out": schemas.AgentOut, "create": schemas.AgentCreate},
    "agent_updates": {"model": models.AgentUpdate, "out": schemas.AgentUpdateOut, "create": schemas.AgentUpdateCreate},
    "access_logs": {"model": models.AccessLog, "out": schemas.AccessLogOut, "create": schemas.AccessLogCreate},
    "role_users": {"model": models.RoleUser, "out": schemas.RoleUserOut, "create": schemas.RoleUserCreate},
    "access_permissions": {"model": models.AccessPermission, "out": schemas.AccessPermissionOut, "create": schemas.AccessPermissionCreate},
}

def process_request(payload: dict, db) -> dict:
    """Procesa el mensaje MQTT y ejecuta la acción en la BD."""
    msg_type = payload.get("message_type", "").lower()
    entity_name = payload.get("entity", "").lower()
    message_data = payload.get("message", {})
    
    if entity_name not in ENTITY_MAP:
        return {"error": f"Entidad '{entity_name}' no soportada."}
    
    mapping = ENTITY_MAP[entity_name]
    ModelObj = mapping["model"]
    OutSchema = mapping["out"]
    
    try:
        if msg_type == "get":
            item_id = message_data.get("id")
            if item_id: # Obtener uno
                item = db.query(ModelObj).filter(ModelObj.id == item_id).first()
                if not item: return {"error": "No encontrado"}
                return OutSchema.model_validate(item).model_dump(mode='json')
            else: # Obtener todos
                items = db.query(ModelObj).all()
                return [OutSchema.model_validate(i).model_dump(mode='json') for i in items]
                
        elif msg_type == "post":
            # Validamos con Pydantic antes de crear
            create_data = mapping["create"](**message_data)
            new_item = ModelObj(**create_data.model_dump())
            db.add(new_item)
            db.commit()
            db.refresh(new_item)
            return OutSchema.model_validate(new_item).model_dump(mode='json')
            
        elif msg_type == "update":
            item_id = message_data.get("id")
            if not item_id: return {"error": "Se requiere un 'id' para actualizar"}
            
            item = db.query(ModelObj).filter(ModelObj.id == item_id).first()
            if not item: return {"error": "No encontrado"}
            
            for key, value in message_data.items():
                if key != "id" and hasattr(item, key):
                    setattr(item, key, value)
                    
            db.commit()
            db.refresh(item)
            return OutSchema.model_validate(item).model_dump(mode='json')
        elif msg_type == "delete":
            item_id = message_data.get("id")
            if not item_id: return {"error": "Se requiere un 'id' para eliminar"}
            
            item = db.query(ModelObj).filter(ModelObj.id == item_id).first()
            if not item: return {"error": "No encontrado"}
            
            db.delete(item)
            db.commit()
            return {"status": "Eliminado exitosamente", "id": item_id}
            
        else:
            return {"error": f"message_type '{msg_type}' no reconocido."}
            
    except Exception as e:
        db.rollback()
        return {"error": str(e)}

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"✅ Worker conectado a MQTT. Suscribiendo a '{SUBSCRIBE_TOPIC}'...")
        client.subscribe(SUBSCRIBE_TOPIC)
    else:
        print(f"❌ Error de conexión. Código: {rc}")

def on_message(client, userdata, msg):
    print(f"\n📥 Mensaje recibido en {msg.topic}")
    db = SessionLocal()
    try:
        # Decodificar JSON
        #payload = json.loads(msg.payload.decode('utf-8'))
        raw_payload = json.loads(msg.payload.decode('utf-8'))
        payload = raw_payload.get("data", raw_payload)
        
        sender_topic = payload.get("sender")
        expecting_response = payload.get("expecting_response", "No")
        
        # Procesar CRUD en la base de datos
        response_data = process_request(payload, db)
        # Enviar respuesta si se solicitó
        if str(expecting_response).lower() in ["yes", "si"] and sender_topic:
            reply_payload = {
                "client_id": CLIENT_ID,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "data":{
                    "response_to": payload.get("message_type"),
                    "entity": payload.get("entity"),
                    "status": "success" if "error" not in response_data else "error",
                    "data": response_data
                }
            }
            client.publish(sender_topic, json.dumps(reply_payload))
            print(f"📤 Respuesta enviada a '{sender_topic}'")
            
    except json.JSONDecodeError:
        print("❌ Error: El mensaje recibido no es un JSON válido.")
    except Exception as e:
        print(f"❌ Error procesando el mensaje: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    client = mqtt.Client(client_id=CLIENT_ID)
    client.tls_set(cert_reqs=ssl.CERT_REQUIRED)
    client.username_pw_set(USERNAME, PASSWORD)
    
    client.on_connect = on_connect
    client.on_message = on_message
    
    try:
        client.connect(BROKER_HOST, BROKER_PORT, 60)
        print("Arrancando el Database Agent Worker... (Presiona Ctrl+C para salir)")
        client.loop_forever() # Mantiene el script corriendo permanentemente
    except KeyboardInterrupt:
        print("\nDesconectando...")
        client.disconnect()