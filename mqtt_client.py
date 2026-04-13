import json
import ssl
import paho.mqtt.client as mqtt
from datetime import datetime,timezone

BROKER_HOST = "bbf91f19.ala.us-east-1.emqxsl.com"
BROKER_PORT = 8883
USERNAME = "western_test"
PASSWORD = "123456789"
CLIENT_ID = "agent_database"
PUBLISH_TOPIC = "gatekeeper_agent"

client = mqtt.Client(client_id=CLIENT_ID)
client.tls_set(cert_reqs=ssl.CERT_REQUIRED)
client.username_pw_set(USERNAME, PASSWORD)

def connect_mqtt():
    try:
        client.connect(BROKER_HOST, BROKER_PORT, 60)
        client.loop_start()
        print("✅ Conectado al broker MQTT exitosamente")
    except Exception as e:
        print(f"❌ Error conectando a MQTT: {e}")

def publish_mqtt_message(payload: dict):
    try:
        mssg = {
            "client_id": CLIENT_ID,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "data": payload
        }
        mssg_we=(json.dumps(mssg))
        client.publish(PUBLISH_TOPIC, mssg_we)
        print(f"📤 Mensaje MQTT publicado: {mssg_we}")
    except Exception as e:
        print(f"❌ Error publicando en MQTT: {e}")