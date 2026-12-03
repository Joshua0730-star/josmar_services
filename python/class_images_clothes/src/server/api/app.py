
import asyncio
from starlette.concurrency import run_in_threadpool

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel ### <-- un tipo de dato solo para empezar (tipado debil, luego podemos usar algo mas robusto)
from contextlib import asynccontextmanager
# asynccontextmanager: Un gestor de contexto es la estructura responsable de preparar un recurso antes de usarlo y garantizar su limpieza al terminar (como cuando usas with open("archivo.txt") as f:).

from pathlib import Path
import sys
import logging as log


ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))



from main import load_model
from src.server.api.inference import preprocess_image, forward

## contenedor para mantener modelos en memoria
ml_models = {}

### funcion "ciclo de vida" que sirve para almacenar logica inicializadora antes de que la api empiece a recibir peticiones http/ funciona como cierre para liberar los recursos que estamos descargando

### Aqui vamos a descargar el modelo una sola vez en RAM para no consumir muchos recursos 
# yield: suspende la ejecución de la función y pausa su estado (como await en js), convirtiéndola en un generador.


pred_slots = asyncio.Semaphore(2)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Todo lo que esté ANTES del yield se ejecuta al arrancar la API
    print("Cargando modelo...")
    model = load_model()

    ml_models["fashion_model"] = model

    yield  # <-- AQUÍ LA API SE QUEDA 'CONGELADA' ATENDIENDO PETICIONES HTTP, DESPUES DE CARGAR EL MODELO EN LA RAM

    # 2. Todo lo que esté DESPUÉS del yield se ejecuta al apagar la API
    print("Liberando recursos...")

    ml_models.clear()
    print("------ Modelo Liberado de la memoria ------")



app = FastAPI(
    title="Clasificador de Imagenes de prendas V1",
    version="1.0.0",
    lifespan=lifespan,
)

### configuracion de cors

ORIGINS = [
    "http://localhost:8080",
    "https://api-gateway-portfolio-910205070827.us-central1.run.app"
]

app.add_middleware(CORSMiddleware,
    allow_origins=ORIGINS,            # Permite peticiones desde cualquier origen
    allow_credentials=True,
    allow_methods=["*"],            # Permite todos los métodos HTTP (POST, GET, OPTIONS, etc.)
    allow_headers=["*"],            # Permite cualquier encabezado (Content-Type, Authorization, etc.)
)


#### Schema Input
class InputReq(BaseModel):
    Image: UploadFile


#### Schema Output req

class OutputReq(BaseModel):
    class_name: str
    status: str = "Exito"


### endpoint de predicciones

@app.post("/api/v1/class_images_clothes/predict", response_model=OutputReq)
async def predict(file: UploadFile):
    try:
        async with pred_slots:
            
            model, device = ml_models["fashion_model"]

            image = await preprocess_image(file, device)

            pred: str = await run_in_threadpool(forward, model, image)


        return OutputReq(class_name=pred, status="Exito")
    except Exception as e:
        log.error(f"Error durante la predicción: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Ocurrio un error interno al procesar la imagen")
    
    


