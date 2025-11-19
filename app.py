
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Union
import joblib
import numpy as np
import uvicorn
from contextlib import asynccontextmanager




model = None
scaler = None




@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Carga los modelos al iniciar la aplicación.
    Los mantiene en memoria para optimizar las predicciones.
    """
    global model, scaler
    
    try:
        print("🔄 Cargando scaler.joblib...")
        scaler = joblib.load("scaler.joblib")
        
        print("🔄 Cargando modelo_final.joblib...")
        model = joblib.load("modelo_final.joblib")
        
        print("✅ Modelos cargados exitosamente")
        
        
        if hasattr(scaler, 'feature_names_in_'):
            expected_features = list(scaler.feature_names_in_)
            print(f"📊 Características esperadas: {expected_features}")
            print(f"📊 Total de características: {len(expected_features)}")
        else:
            print("⚠️ Scaler sin nombres de características explícitos")
        
    except FileNotFoundError as e:
        print(f"❌ Error: Archivo no encontrado - {e}")
        raise
    except Exception as e:
        print(f"❌ Error al cargar modelos: {e}")
        raise
    
    yield
    
    print("🔴 Cerrando aplicación...")




app = FastAPI(
    title="Sistema de Predicción APU MetroPT-3",
    description="API para predicción de fallas en compresor APU usando 12 sensores",
    version="2.0.0",
    lifespan=lifespan
)




app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)






EXPECTED_FEATURES = [
    'TP2',
    'TP3', 
    'H1',
    'DV_pressure',
    'Reservoirs',
    'Motor_current',
    'Oil_temperature',
    'COMP',
    'DV_eletric',      
    'Towers',
    'MPG',
    'LPS'
]

N_FEATURES = len(EXPECTED_FEATURES)  




class SensorData(BaseModel):
    """
    Schema de entrada para datos de sensores del compresor APU.
    SOLO 12 características (se eliminaron: Pressure_switch, Oil_level, Caudal_impulses)
    """
    TP2: Union[float, int] = Field(
        ..., 
        description="Presión TP2 (bar)",
        ge=-0.05, 
        le=10.0
    )
    TP3: Union[float, int] = Field(
        ..., 
        description="Presión TP3 (bar)",
        ge=-0.05, 
        le=10.0
    )
    H1: Union[float, int] = Field(
        ..., 
        description="Presión Hidráulica H1 (bar)",
        ge=-0.05, 
        le=1.0
    )
    DV_pressure: Union[float, int] = Field(
        ..., 
        description="Presión DV (bar)",
        ge=-0.05, 
        le=10.0
    )
    Reservoirs: Union[float, int] = Field(
        ..., 
        description="Nivel Reservorios",
        ge=0.0, 
        le=100.0
    )
    Motor_current: Union[float, int] = Field(
        ..., 
        description="Corriente Motor",
        ge=0.0, 
        le=1.0
    )
    Oil_temperature: Union[float, int] = Field(
        ..., 
        description="Temperatura Aceite",
        ge=0.0, 
        le=1.0
    )
    COMP: Union[float, int] = Field(
        ..., 
        description="Estado Compresor (0/1)",
        ge=0.0, 
        le=1.0
    )
    DV_eletric: Union[float, int] = Field(
        ..., 
        description="Estado Eléctrico DV (0/1) - NOTA: 'eletric' sin 'c'",
        ge=0.0, 
        le=1.0
    )
    Towers: Union[float, int] = Field(
        ..., 
        description="Torres Secadoras (0/1)",
        ge=0.0, 
        le=1.0
    )
    MPG: Union[float, int] = Field(
        ..., 
        description="Señal MPG (0/1)",
        ge=0.0, 
        le=1.0
    )
    LPS: Union[float, int] = Field(
        ..., 
        description="Presostato Baja Presión (0/1)",
        ge=0.0, 
        le=1.0
    )

    class Config:
        json_schema_extra = {
            "example": {
                "TP2": 9.358,
                "TP3": 9.340,
                "H1": -0.024,
                "DV_pressure": 9.358,
                "Reservoirs": 53.60,
                "Motor_current": 0.0,
                "Oil_temperature": 0.040,
                "COMP": 1.0,
                "DV_eletric": 1.0,  
                "Towers": 0.0,
                "MPG": 1.0,
                "LPS": 0.0
            }
        }





class PredictionResponse(BaseModel):
    """Schema de respuesta con el resultado de la predicción"""
    probabilidad_riesgo: float = Field(..., description="Probabilidad de falla (0-1)")
    prediccion: int = Field(..., description="Predicción: 0=Normal, 1=Riesgo")
    mensaje: str = Field(..., description="Mensaje interpretable")
    confianza: float = Field(..., description="Nivel de confianza (0-1)")





@app.get("/")
def root():
    """Endpoint raíz con información del sistema"""
    return {
        "status": "online",
        "service": "Sistema Predicción APU MetroPT-3",
        "version": "2.0.0",
        "n_features": N_FEATURES,
        "features": EXPECTED_FEATURES,
        "dropped_features": ["Pressure_switch", "Oil_level", "Caudal_impulses"],
        "note": "DV_eletric tiene error de escritura intencional (sin 'c' en electric)"
    }


@app.get("/health")
def health_check():
    """Verificar estado del servicio y modelos cargados"""
    return {
        "status": "healthy" if (model is not None and scaler is not None) else "unhealthy",
        "modelo_cargado": model is not None,
        "scaler_cargado": scaler is not None,
        "n_features": N_FEATURES,
        "expected_features": EXPECTED_FEATURES
    }


@app.post("/predict", response_model=PredictionResponse)
def predict_failure(data: SensorData):
    """
    Realizar predicción de falla en el compresor APU.
    
    Process:
    1. Recibe 12 características de sensores
    2. Convierte a numpy array en el orden correcto
    3. Escala los datos con StandardScaler
    4. Realiza predicción con el modelo KNN
    5. Retorna probabilidad, predicción y mensaje
    
    Returns:
        - probabilidad_riesgo: Probabilidad de falla (0-1)
        - prediccion: 0 (Normal) o 1 (Riesgo)
        - mensaje: Interpretación del resultado
        - confianza: Nivel de confianza de la predicción
    """
    
    
    if model is None or scaler is None:
        raise HTTPException(
            status_code=503,
            detail="Servicio no disponible: Modelo o scaler no cargados"
        )
    
    try:
        
        
        input_array = np.array([[
            data.TP2,
            data.TP3,
            data.H1,
            data.DV_pressure,
            data.Reservoirs,
            data.Motor_current,
            data.Oil_temperature,
            data.COMP,
            data.DV_eletric,      
            data.Towers,
            data.MPG,
            data.LPS
        ]], dtype=np.float64)
        
        
        if input_array.shape[1] != N_FEATURES:
            raise HTTPException(
                status_code=400,
                detail=f"Error de dimensiones: Se esperaban {N_FEATURES} características, "
                       f"se recibieron {input_array.shape[1]}"
            )
        
        
        input_scaled = scaler.transform(input_array)
        
        
        
        probabilidad_falla = float(model.predict_proba(input_scaled)[0][1])
        
        
        prediccion = 1 if probabilidad_falla >= 0.5 else 0
        
        
        confianza = max(probabilidad_falla, 1 - probabilidad_falla)
        
        
        if prediccion == 0:
            mensaje = f"✅ SISTEMA NORMAL - Probabilidad de falla: {probabilidad_falla*100:.1f}%"
        else:
            mensaje = f"⚠️ RIESGO DETECTADO - Probabilidad: {probabilidad_falla*100:.1f}% - Revisar APU"
        
        
        return PredictionResponse(
            probabilidad_riesgo=round(probabilidad_falla, 4),
            prediccion=prediccion,
            mensaje=mensaje,
            confianza=round(confianza, 4)
        )
    
    except HTTPException:
        
        raise
    
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error en el formato de datos: {str(e)}"
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error interno en predicción: {str(e)}"
        )


@app.get("/features")
def get_features():
    """
    Retorna la lista de características esperadas por el modelo.
    Útil para verificar el orden y nombres correctos.
    """
    return {
        "features": EXPECTED_FEATURES,
        "n_features": N_FEATURES,
        "dropped_features": [
            "Pressure_switch",
            "Oil_level", 
            "Caudal_impulses"
        ],
        "note": "DV_eletric tiene error de escritura intencional del dataset original"
    }





if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=5001,
        reload=True  
    )