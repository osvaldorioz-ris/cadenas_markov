from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
import rust_markov
import uvicorn

app = FastAPI(
    title="Markov Chain Service XL",
    description="API de Cadenas de Markov para textos extensos",
    version="3.0.0"
)

_markov_model = rust_markov.MarkovChain()

class TrainRequest(BaseModel):
    text: str
    append: bool = False

class GenerateRequest(BaseModel):
    start_word: str = ""
    length: int = 500  # Default más alto
    random_start: bool = False
    temperature: float = 1.0
    auto_stop: bool = True  # Detener en puntos finales naturales

class ArticleRequest(BaseModel):
    paragraphs: int = 5
    words_per_paragraph: int = 150
    temperature: float = 1.0

@app.post("/train")
async def train_model(request: TrainRequest):
    """Entrena con textos masivos (libros completos)"""
    global _markov_model
    
    if not request.append:
        _markov_model = rust_markov.MarkovChain()
    
    word_count = len(request.text.split())
    
    # Entrenar en chunks si es texto masivo (>100k palabras) para evitar bloqueos
    if word_count > 100_000:
        words = request.text.split()
        chunk_size = 50_000
        for i in range(0, len(words), chunk_size):
            chunk = " ".join(words[i:i+chunk_size])
            _markov_model.train(chunk)
    else:
        _markov_model.train(request.text)
    
    stats = _markov_model.get_stats()
    
    return {
        "status": "entrenado",
        "palabras_procesadas": word_count,
        "nodos": stats[0],
        "inicios": stats[1],
        "vocabulario": stats[2]
    }

@app.post("/generate")
async def generate_text(request: GenerateRequest):
    """Genera textos extensos (hasta 10,000 palabras)"""
    global _markov_model
    
    # Límite aumentado a 10,000 palabras (capítulo completo)
    if request.length > 10_000:
        raise HTTPException(status_code=400, detail="Máximo 10,000 palabras. Usar /generate/article para textos largos.")
    
    if not (0.0 <= request.temperature <= 2.0):
        raise HTTPException(status_code=400, detail="Temperatura entre 0.0 y 2.0")
    
    start = None if request.random_start or not request.start_word else request.start_word
    
    try:
        generated = _markov_model.generate(
            start=start, 
            length=request.length, 
            temperature=request.temperature
        )
        
        return {
            "texto_generado": generated,
            "longitud_real": len(generated.split()),
            "inicio_usado": start or "aleatorio",
            "temperatura": request.temperature
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate/article")
async def generate_article(request: ArticleRequest):
    """Genera artículos completos con múltiples párrafos"""
    global _markov_model
    
    if request.paragraphs > 50:
        raise HTTPException(status_code=400, detail="Máximo 50 párrafos")
    
    if request.words_per_paragraph > 500:
        raise HTTPException(status_code=400, detail="Máximo 500 palabras por párrafo")
    
    try:
        text = _markov_model.generate_article(
            request.paragraphs,
            request.words_per_paragraph,
            request.temperature
        )
        
        return {
            "texto_completo": text,
            "parrafos": request.paragraphs,
            "total_palabras": len(text.split()),
            "temperatura": request.temperature
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def get_stats():
    stats = _markov_model.get_stats()
    return {
        "nodos": stats[0],
        "puntos_inicio": stats[1],
        "vocabulario_total": stats[2]
    }

@app.get("/health")
async def health_check():
    return {"status": "ok", "version": "3.0-xl"}

if __name__ == "__main__":
    print("🚀 Markov Chain XL - Sin límites de longitud")
    uvicorn.run(app, host="0.0.0.0", port=8000)
