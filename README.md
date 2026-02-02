## 🎯 Propósito General
Es un **generador de textos con inteligencia artificial "clásica"** que usa **Cadenas de Markov** (estadística, no redes neuronales) para crear escritura creativa. Combina la velocidad de Rust con la facilidad de Python.

---

## ⚙️ `lib.rs` (El Motor - Rust)

**Librería de procesamiento de texto escrita en Rust y expuesta a Python via PyO3** 

**Función principal:** Almacena y navega el grafo de transiciones entre palabras.

**Características clave:**
- **Estructura de datos:** Usa `HashMap<String, Vec<String>>` donde cada palabra apunta a sus posibles sucesoras
- **Memoria:** Guarda palabras de inicio (`starters`) y vocabulario completo (`vocabulary`)
- **Generación:** Algoritmo que elige la siguiente palabra basada en probabilidades del corpus entrenado
- **Temperatura:** Parámetro `temperature` (0.0-2.0) que controla aleatoriedad:
  - 0.0 = Determinista (siempre la primera opción)
  - 1.0 = Markov puro (probabilidades originales)
  - 2.0 = Caótico (salta a cualquier palabra del vocabulario)
- **Optimización:** Pre-allocación de vectores para soportar corpus masivos (millones de palabras)

---

## 🌐 `main.py` (API - Python/FastAPI)

**Servidor web REST que expone la funcionalidad de Rust mediante HTTP** 

**Función principal:** Recibe peticiones web, valida datos, usa la librería Rust y devuelve JSON.

**Endpoints principales:**

| Endpoint | Función |
|----------|---------|
| `POST /train` | Recibe texto (hasta millones de palabras) y entrena el modelo. Soporta modo `append` para acumular múltiples corpus |
| `POST /generate` | Genera texto creativo (hasta 10,000 palabras) con control de temperatura |
| `POST /generate/article` | Crea artículos estructurados con múltiples párrafos |
| `GET /stats` | Devuelve métricas (nodos en la cadena, vocabulario, puntos de inicio) |
| `GET /health` | Verifica que el servicio está activo |

**Características:**
- **Validación:** Usa Pydantic para validar rangos (temperatura 0.0-2.0, longitudes máximas)
- **Procesamiento por chunks:** Si recibe un libro completo (>100k palabras), lo divide para no bloquear el servidor
- **Singleton:** Mantiene una única instancia del modelo en memoria compartida entre todas las peticiones

---

## 🔄 Flujo de Trabajo

```
1. Cliente (Python) → HTTP POST /train → FastAPI (main.py)
2. main.py valida → Llama a rust_markov.MarkovChain.train()
3. Rust procesa el texto, construye el HashMap de transiciones
4. Cliente pide → HTTP POST /generate (con temperatura)
5. main.py llama → rust_markov.generate(start, length, temp)
6. Rust navega el grafo aleatoriamente según la temperatura
7. Retorna texto generado → Cliente recibe JSON
```

## 🚀 Diferencia clave entre archivos

| Aspecto | `lib.rs` (Rust) | `main.py` (Python) |
|---------|----------------|-------------------|
| **Rol** | Cerebro/Motor | Interfaz/Servidor |
| **Velocidad** | Nativa (rápida) | Interpretada (I/O bound) |
| **Memoria** | Eficiente (sin GIL) | Gestiona requests HTTP |
| **Lógica** | Transiciones estadísticas | Validación y routing |
| **Persistencia** | Estadísticas en tiempo de ejecución | Estado global `_markov_model` |

**En resumen:** `lib.rs` es la "fábrica de texto" optimizada en Rust, y `main.py` es el microservicio web que permite usar la librería Rust (se incluyen 3 casos de uso).
