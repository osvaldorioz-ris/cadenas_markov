import requests
import time
import json
from datetime import datetime
from typing import Dict, List
import random

BASE_URL = "http://localhost:8000"

class MarkovScifiGenerator:
    def __init__(self):
        self.session_stats = []
        
    def reset_model(self):
        """Reinicia el modelo entrenado"""
        print("🔄 Reiniciando modelo...")
        requests.post(f"{BASE_URL}/train", json={"text": "reset init", "append": False})
        
    def train_corpus(self, name: str, text: str, append: bool = True) -> Dict:
        """Entrena con un corpus específico"""
        print(f"📚 Entrenando con corpus: {name} ({len(text.split())} palabras)...")
        r = requests.post(f"{BASE_URL}/train", 
                         json={"text": text, "append": append})
        data = r.json()
        stats = requests.get(f"{BASE_URL}/stats").json()
        print(f"   ✅ Nodos: {stats['chain_size']} | Inicios: {stats['starters_count']}")
        return {
            "corpus": name,
            "words": len(text.split()),
            "nodes": stats['chain_size'],
            "timestamp": datetime.now().isoformat()
        }
    
    def generate_story(self, genre: str, start_word: str = "", 
                      length: int = 30, variations: int = 3, temperature: float = 1.0) -> List[Dict]:
        """Genera múltiples variaciones de una historia"""
        stories = []
        
        for i in range(variations):
            payload = {
                "start_word": start_word if start_word else random.choice(["La", "El", "En", "Los", "Las"]),
                "length": length,
                "random_start": not start_word,
                "temperature": temperature
            }
            
            try:
                r = requests.post(f"{BASE_URL}/generate", json=payload, timeout=10)
                result = r.json()
                
                if 'texto_generado' not in result:
                    print(f"   ⚠️  Error en generación: {result.get('detail', 'Respuesta inválida')}")
                    continue
                
                stories.append({
                    "genre": genre,
                    "variation": i + 1,
                    "text": result['texto_generado'],
                    "length": result['longitud'],
                    "seed": result['inicio_usado'],
                    "temperature": temperature
                })
            except Exception as e:
                print(f"   ⚠️  Excepción en petición: {e}")
                
            time.sleep(0.3)
            
        return stories
    
    def analyze_diversity(self, texts: List[str]) -> Dict:
        """Analiza la diversidad léxica de las generaciones"""
        if not texts:
            return {"total_words": 0, "unique_words": 0, "diversity_ratio": 0.0, "repetition_score": 1.0}
            
        all_words = " ".join(texts).lower().split()
        unique_words = set(all_words)
        
        if not all_words:
            return {"total_words": 0, "unique_words": 0, "diversity_ratio": 0.0, "repetition_score": 1.0}
            
        diversity = len(unique_words) / len(all_words)
        return {
            "total_words": len(all_words),
            "unique_words": len(unique_words),
            "diversity_ratio": round(diversity, 3),
            "repetition_score": round(1 - diversity, 3)
        }
    
    def compare_temperatures(self, seed: str = "Los", length: int = 30):
        """Compara el mismo inicio con diferentes niveles de temperatura"""
        print("\n🌡️  COMPARACIÓN DE TEMPERATURAS (Creatividad)")
        print("-" * 70)
        
        temperatures = [0.0, 0.5, 1.0, 1.5, 2.0]
        descriptions = {
            0.0: "Determinista (siempre igual)",
            0.5: "Conservador (predecible)",
            1.0: "Normal (Markov puro)",
            1.5: "Creativo (saltos aleatorios)",
            2.0: "Caótico (máxima innovación)"
        }
        
        results = []
        
        for temp in temperatures:
            print(f"\n🔥 Temperatura {temp} - {descriptions[temp]}")
            
            variants = []
            for i in range(3):
                try:
                    r = requests.post(f"{BASE_URL}/generate", json={
                        "start_word": seed,
                        "length": length,
                        "temperature": temp,
                        "random_start": False
                    }, timeout=10)
                    data = r.json()
                    
                    if 'texto_generado' in data:
                        variants.append(data['texto_generado'])
                        print(f"   V{i+1}: {data['texto_generado'][:100]}...")
                    else:
                        print(f"   V{i+1}: [Error: {data.get('detail', 'sin texto')}]")
                        
                except Exception as e:
                    print(f"   V{i+1}: [Error: {e}]")
                time.sleep(0.2)
            
            if variants:
                results.append({
                    "temp": temp,
                    "variants": variants,
                    "diversity": self.analyze_diversity(variants)
                })
        
        # Análisis de diversidad vs temperatura
        if results:
            print(f"\n📊 Análisis: Diversidad vs Temperatura")
            print("-" * 70)
            for r in results:
                div = r['diversity']['diversity_ratio']
                print(f"   T={r['temp']:.1f} | Diversidad: {div:.3f} | "
                      f"Palabras únicas: {r['diversity']['unique_words']}/{r['diversity']['total_words']}")
            
            best = max(results, key=lambda x: x['diversity']['diversity_ratio'] 
                       if x['temp'] <= 1.5 else 0)
            print(f"\n🏆 Temperatura recomendada: {best['temp']} (diversidad: {best['diversity']['diversity_ratio']:.3f})")

    
    def run_multiverse_experiment(self):
        """Experimento principal: Mezclar 3 subgéneros de Sci-Fi"""
        
        print("=" * 70)
        print("🚀 CASO DE USO ELABORADO: GENERADOR MULTIVERSO SCI-FI")
        print("=" * 70)
        
        # 1. CORPUS ESPECIALIZADOS
        space_opera = """
        La nave interestelar despertó sus motores de plasma en la órbita de Kepler-442b. 
        El capitán Zara Von Braun observó la nebulosa coral a través del puente de cristal cuántico. 
        Las flotas del Imperio Galáctico se congregaban en el cinturón de asteroides, preparando 
        la invasión del sistema solar. Los androides de servicio cantaban himnos antiguos mientras 
        los motores de curvatura alcanzaban la velocidad luz. La federación de planetas envió 
        sus mejores pilotos de caza estelar para defender la frontera exterior.
        """
        
        cyberpunk = """
        Los implantes neuronales brillaban con luz azulada en la noche lluviosa de Neo-Tokyo. 
        El hacker conocido como Phantom descargó terabytes de datos corporativos directamente 
        a su cortex cerebral. Los androides de servicio en los clubs de realidad virtual 
        servían cócteles sintéticos mientras la lluvia ácida corroía las calles inferiores. 
        Mega-corporaciones controlaban cada aspecto de la vida urbana mediante algoritmos 
        predictivos y drones vigilantes. La red sombría pulsaba con información ilegal.
        """
        
        distopia = """
        El Gran Hermano observaba desde las pantallas telescrópicas instaladas en cada hogar. 
        Los proles marchaban en formación perfecta hacia los campos de trabajo obligatorio. 
        La policía del pensamiento arrestaba a cualquiera que mostrara desviación ideológica. 
        Los niños eran entrenados desde la cuna para denunciar a sus padres si hablaban mal 
        del régimen. La comida sintética llegaba en raciones calculadas por IA centralizadas. 
        La guerra es paz, la libertad es esclavitud, la ignorancia es fuerza.
        """
        
        # 2. FASE DE ENTRENAMIENTO INCREMENTAL
        print("\n📖 FASE 1: ENTRENAMIENTO POR CAPAS (Incremental)")
        print("-" * 70)
        
        self.reset_model()
        stats = []
        
        stats.append(self.train_corpus("Space Opera", space_opera, append=False))
        stats.append(self.train_corpus("Cyberpunk", cyberpunk, append=True))
        stats.append(self.train_corpus("Distopía Orwelliana", distopia, append=True))
        
        # 3. GENERACIÓN COMPARATIVA POR GÉNERO
        print("\n🎭 FASE 2: GENERACIÓN COMPARATIVA POR ESTILO")
        print("-" * 70)

        experiments = [
            ("Space Opera Pura", "nave", 25),
            ("Cyberpunk Noir", "implantes", 25), 
            ("Distopía Totalitaria", "Gran", 25),
            ("Híbrido Aleatorio", "", 30)
        ]
        
        all_stories = []
        results = []
        
        for genre, seed, length in experiments:
            print(f"\n🎬 Generando estilo: {genre}")
            stories = self.generate_story(genre, seed, length, variations=2, temperature=1.0)
            
            if not stories:
                print(f"   ⚠️  No se generaron historias para este género")
                continue
                
            all_stories.extend([s['text'] for s in stories])
            
            for story in stories:
                print(f"   Variante {story['variation']}: {story['text'][:80]}...")
                
            diversity = self.analyze_diversity([s['text'] for s in stories])
            results.append({
                "genre": genre,
                "avg_length": sum(s['length'] for s in stories) / len(stories),
                "diversity": diversity
            })
        
        # 4. ANÁLISIS ESTADÍSTICO AVANZADO
        print("\n📊 FASE 3: ANÁLISIS ESTADÍSTICO DEL MULTIVERSO")
        print("-" * 70)
        
        global_diversity = self.analyze_diversity(all_stories)
        
        print(f"\n📈 Métricas Globales:")
        print(f"   • Palabras totales generadas: {global_diversity['total_words']}")
        print(f"   • Vocabulario único: {global_diversity['unique_words']}")
        print(f"   • Índice de diversidad: {global_diversity['diversity_ratio']}")
        print(f"   • Score de repetición: {global_diversity['repetition_score']}")
        
        print(f"\n📉 Métricas por Género:")
        for r in results:
            print(f"   • {r['genre']}: Longitud avg={r['avg_length']:.1f}, "
                  f"Diversidad={r['diversity']['diversity_ratio']}")
        
        # 5. GENERACIÓN DE "HÍBRIDO CREATIVO"
        print("\n🧬 FASE 4: NARRATIVA HÍBRIDA (Fusión de los 3 universos)")
        print("-" * 70)
        
        try:
            hybrid = requests.post(f"{BASE_URL}/generate", json={
                "start_word": "Los",
                "length": 50,
                "temperature": 1.0,
                "random_start": False
            }).json()
            
            if 'texto_generado' in hybrid:
                print(f"Texto híbrido (50 palabras):")
                print(f"\"{hybrid['texto_generado']}\"")
            else:
                print(f"Error generando híbrido: {hybrid.get('detail', 'Error desconocido')}")
        except Exception as e:
            print(f"Error de conexión en fase 4: {e}")
        
        # 6. EXPORTACIÓN
        print("\n💾 FASE 5: EXPORTACIÓN DE ESTADÍSTICAS")
        print("-" * 70)
        
        final_stats = requests.get(f"{BASE_URL}/stats").json()
        export_data = {
            "timestamp": datetime.now().isoformat(),
            "training_history": stats,
            "final_state": final_stats,
            "generated_content": {
                "total_stories": len(all_stories),
                "diversity_metrics": global_diversity,
                "genre_analysis": results
            }
        }
        
        filename = f"markov_multiverse_{int(time.time())}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, ensure_ascii=False, indent=2)
        
        print(f"💾 Datos exportados a: {filename}")
        print(f"📊 Estado final: {final_stats.get('chain_size', 0)} nodos, "
              f"{final_stats.get('starters_count', 0)} puntos de inicio")
        
        print("\n" + "=" * 70)
        print("✅ Experimento completado")
        print("=" * 70)

        self.compare_temperatures("Los", 25)
        
if __name__ == "__main__":
    try:
        r = requests.get(f"{BASE_URL}/health", timeout=5)
        if r.status_code == 200:
            print(f"✅ Conectado al servidor: {r.json()}")
            generator = MarkovScifiGenerator()
            generator.run_multiverse_experiment()
        else:
            print("❌ Servidor no responde correctamente")
    except requests.exceptions.ConnectionError:
        print("❌ Error: No se puede conectar al servidor.")
        print("   Ejecuta primero: python3.12 main.py")