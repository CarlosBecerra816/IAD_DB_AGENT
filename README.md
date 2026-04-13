# Proyecto ASI
Clasificacion de datos de audio de animales por
medio de algoritmos de aprendizaje automatico
## Requisitos

* Python 3.10+
* Docker

## Instalación

```bash
git clone https://github.com/CarlosBecerra816/IAD_DB_AGENT.git
cd proyecto
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

## Base de datos

```bash
docker compose up -d
alembic upgrade head
```

## Ejecución

```bash
uvicorn main:app --reload
python .\mqtt_worker.py 
```