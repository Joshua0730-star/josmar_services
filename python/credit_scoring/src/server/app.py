"""
python/credit_scoring/src/server/app.py:  uses FastAPI to create the /predict endpoint that receives the data, passes it to the predictor_instance, and returns the result.
"""

import os
import sys
import logging as log
from uuid import uuid4




from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware ### <-- para manejar cors
import asyncio
from starlette.concurrency import run_in_threadpool


sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))) ### <--- añadimos la carpeta raiz al sistema de rutas.
from src.server.schemas import CreditRiskInput, CreditRiskOutput
from src.inference.predictor import predictor_instance

log.basicConfig(level=log.INFO, format="%(asctime)s - %(levelname)s - %(message)s")



#### Para manejar concurrencia en nuestra carga de inferencia

pred_slots = asyncio.Semaphore(2) ### <-- funciona como un semaforo para definir un maximo N de ejecuciones simultaneas

# init FastAPI
app = FastAPI(
    title="API de Inferencia para Scoring de Crédito",
    description="Un microservicio para predecir el riesgo crediticio usando un modelo MLP con PyTorch.",
    version="1.0.0"
)

origins = [
    "http://localhost:8080",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)



        

# ## añadiendo un middleware a todas las peticiones http.
# @app.middleware("http")
# async def add_request_id(req: Request, call_next):
#     ### 1. Creamos un ID unico para cada peticion (trazabilidad para errores)
#     request_id = str(uuid4())


#     ### 2. La introducimos en el objeto de la req
#     req.state.request_id = request_id

#     ### 3. Manejamos posibles errores y logs
#     try: 
#         response = await call_next(req) ### <-- seguimos con el bucle de eventos
#     except Exception:

#         ### registramos el tipo de error internamente
#         log.exception("Error Interno. Req ID=%s", request_id)


#         response = JSONResponse(status_code=500, content={
#             "error": {
#                 "code": "INTERNAL_ERROR",
#                 "message": "Error interno del servidor",
#                 "request_id": request_id
#                 }
#             })

#     ### añadimos a los headers la propiedad ID de la request
#     response.headers["X-Request-ID"] = request_id
#     return response

    


    


# EndPoint API
@app.get("/", include_in_schema=False)
async def root():
    """Redirige a la documentación de la API."""
    return RedirectResponse(url="/docs") ### <-- Forma de redirigir una peticion a otro endpoind


### Endpoints para revisar el estado de la Api

@app.get("/health")
async def health():
    """Comprueba el estado de la Api"""
    return {"status": "ok"}




@app.post("/api/v1/credit_scoring/predict", 
          response_model=CreditRiskOutput,
          tags=["Predicciones MLP"],
          summary="Realiza una predicción de riesgo crediticio"
          )

async def predict_credit_risk(request: CreditRiskInput) -> CreditRiskOutput:
    """
    Receives applicant data and returns a credit risk prediction.
    
    - Input: JSON with applicant attributes.
    - Output: JSON with the prediction (good or bad) and the associated probability.
    """
    try:
        log.info(f"Recibida solicitud para predicción: {request.model_dump(by_alias=True)}")
        async with pred_slots:
            
            prediction_result = await run_in_threadpool(predictor_instance.predict,request) ### <-- corremos en un hilo secundario el proceso de prediccion del modelo (ya que este es pesado y podria bloquear el hilo principal)
            
        return CreditRiskOutput(**prediction_result)
    except Exception as e:
        log.error(f"Error durante la predicción: {e}", exc_info=True)
        raise HTTPException(
            status_code=500, 
            detail=f"Ocurrió un error interno al procesar la solicitud"
        )


"""
local execute:
uvicorn src.server.app:app --reload
"""