from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import rust_markov
import uvicorn

app = FastAPI(
    title="Markov Chain Service",
    description="API de Cadenas de Markov implementada en Rust con temperatura",
    version="2.0.0"
)

# Variable global del modelo - IMPORTANTE: inicializada aquí
_markov_model = rust_markov.MarkovChain()

class TrainRequest(BaseModel):
    text: str
    append: bool = False

class GenerateRequest(BaseModel):
    start_word: str = ""
    length: int = 20
    random_start: bool = False
    temperature: float = 1.0

class StatsResponse(BaseModel):
    chain_size: int
    starters_count: int
    vocabulary_size: int

@app.post("/train", response_model=dict)
async def train_model(request: TrainRequest):
    """Entrenamiento del modelo con texto nuevo. Si append=False, reinicia."""
    global _markov_model
    
    if not request.append:
        _markov_model = rust_markov.MarkovChain()
    
    if len(request.text.strip()) < 3:  # Permitir textos cortos para reinicio
        raise HTTPException(status_code=400, detail="Texto demasiado corto")
    
    _markov_model.train(request.text)
    stats = _markov_model.get_stats()
    
    return {
        "status": "entrenado",
        "palabras_unicas": stats[0],
        "inicios_registrados": stats[1],
        "vocabulario_total": stats[2] if len(stats) > 2 else 0
    }

@app.post("/generate", response_model=dict)
async def generate_text(request: GenerateRequest):
    """Genera texto usando la cadena entrenada con control de temperatura."""
    global _markov_model
    
    if request.length > 200:
        raise HTTPException(status_code=400, detail="Longitud máxima: 200")
    
    if not (0.0 <= request.temperature <= 2.0):
        raise HTTPException(status_code=400, detail="Temperatura debe estar entre 0.0 y 2.0")
    
    start = None if request.random_start or not request.start_word else request.start_word
    
    try:
        generated = _markov_model.generate(
            start=start, 
            length=request.length, 
            temperature=request.temperature
        )
        return {
            "texto_generado": generated,
            "longitud": len(generated.split()),
            "inicio_usado": start or "aleatorio",
            "temperatura": request.temperature,
            "creatividad": "alta" if request.temperature > 1.2 else "media" if request.temperature > 0.8 else "baja"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats", response_model=StatsResponse)
async def get_stats():
    """Estadísticas del modelo actual"""
    global _markov_model
    stats = _markov_model.get_stats()
    return StatsResponse(
        chain_size=stats[0], 
        starters_count=stats[1], 
        vocabulary_size=stats[2] if len(stats) > 2 else 0
    )

@app.get("/health")
async def health_check():
    return {"status": "ok", "engine": "rust_markov", "version": "2.0"}

if __name__ == "__main__":
    print("🚀 Iniciando servidor Markov Chain v2.0 (con temperatura)")
    print("📊 Modelo inicializado:", _markov_model.get_stats())
    uvicorn.run(app, host="0.0.0.0", port=8000)