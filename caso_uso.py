import requests
import time

BASE_URL = "http://localhost:8000"

def ejemplo_quijote():
    # Corpus de entrenamiento (fragmento del Quijote)
    corpus = """
    En un lugar de la Mancha, de cuyo nombre no quiero acordarme, 
    no ha mucho tiempo que vivía un hidalgo de los de lanza en astillero, 
    adarga antigua, rocín flaco y galgo corredor. Una olla de algo más vaca 
    que carnero, salpicón las más noches, duelos y quebrantos los sábados, 
    lentejas los viernes, algún palomino de añadidura los domingos, 
    consumían las tres partes de su hacienda. El resto della concluían 
    sayo de velarte, calzas de velludo para las fiestas con sus pantuflos 
    de lo mismo, los días de entre semana se honraba con su vellori de lo más fino.
    """
    
    print("🚀 Iniciando caso de uso: Generador de texto estilo Cervantes")
    print("=" * 60)
    
    # 1. Verificar salud
    print("\n1. Verificando servicio...")
    r = requests.get(f"{BASE_URL}/health")
    print(f"   ✅ Servicio: {r.json()}")
    
    # 2. Entrenar modelo
    print("\n2. Entrenando modelo con texto del Quijote...")
    r = requests.post(f"{BASE_URL}/train", json={"text": corpus, "append": False})
    data = r.json()
    print(f"   📊 Palabras únicas: {data['palabras_unicas']}")
    print(f"   📝 Inicios registrados: {data['inicios_registrados']}")
    
    # 3. Generar textos
    print("\n3. Generando textos creativos:")
    print("-" * 60)
    
    prompts = ["En", "El", "un", "días"]
    
    for prompt in prompts:
        r = requests.post(f"{BASE_URL}/generate", json={
            "start_word": prompt,
            "length": 15
        })
        texto = r.json()["texto_generado"]
        print(f"   🖊️  '{prompt}...' → {texto}")
        time.sleep(0.5)
    
    # 4. Generación aleatoria
    print("\n4. Generación con inicio aleatorio:")
    r = requests.post(f"{BASE_URL}/generate", json={
        "random_start": True,
        "length": 20
    })
    print(f"   🎲 {r.json()['texto_generado']}")
    
    # 5. Estadísticas finales
    print("\n5. Estadísticas del modelo:")
    r = requests.get(f"{BASE_URL}/stats")
    stats = r.json()
    print(f"   📈 Nodos en cadena: {stats['chain_size']}")
    print(f"   🚀 Palabras inicio: {stats['starters_count']}")

if __name__ == "__main__":
    ejemplo_quijote()