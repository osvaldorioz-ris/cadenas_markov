use pyo3::prelude::*;
use std::collections::HashMap;
use rand::seq::SliceRandom;
use rand::Rng;

#[pyclass]
struct MarkovChain {
    chain: HashMap<String, Vec<String>>,
    starters: Vec<String>,
    vocabulary: Vec<String>, // Nuevo: todas las palabras conocidas
}

#[pymethods]
impl MarkovChain {
    #[new]
    fn new() -> Self {
        MarkovChain {
            chain: HashMap::new(),
            starters: Vec::new(),
            vocabulary: Vec::new(),
        }
    }

    fn train(&mut self, text: String) {
        let words: Vec<&str> = text.split_whitespace().collect();
        if words.len() < 2 {
            return;
        }
        
        // Guardar palabras iniciales
        if let Some(first) = words.first() {
            self.starters.push(first.to_string());
        }
        
        // Construir cadena y vocabulario
        for window in words.windows(2) {
            let current = window[0].to_string();
            let next = window[1].to_string();
            
            self.chain.entry(current.clone()).or_default().push(next.clone());
            
            // Agregar al vocabulario global si no existe
            if !self.vocabulary.contains(&current) {
                self.vocabulary.push(current);
            }
            if !self.vocabulary.contains(&next) {
                self.vocabulary.push(next);
            }
        }
    }

    // NUEVO: Parámetro temperature agregado
    #[pyo3(signature = (start=None, length=20, temperature=1.0))]
    fn generate(&self, start: Option<String>, length: usize, temperature: f64) -> PyResult<String> {
        let mut rng = rand::thread_rng();
        
        let mut current = match start {
            Some(s) => s,
            None => {
                self.starters.choose(&mut rng)
                    .cloned()
                    .unwrap_or_else(|| "el".to_string())
            }
        };
        
        let mut result = vec![current.clone()];
        
        for _ in 0..length {
            // DECISIÓN DE TEMPERATURA:
            // temperature = 0.0 -> Siempre determinista (primera opción)
            // temperature = 1.0 -> Comportamiento normal de Markov
            // temperature > 1.0 -> Más creativo (salta a palabras aleatorias)
            
            let next_word = if temperature <= 0.0 {
                // Modo determinista: siempre la primera opción disponible
                self.chain.get(&current)
                    .and_then(|opts| opts.first())
                    .cloned()
                    .unwrap_or_else(|| ".".to_string())
            } else {
                // Calcular probabilidad de "salto creativo"
                // A mayor temperatura, más probable saltar a cualquier palabra del vocabulario
                let chaos_probability = (temperature - 1.0).max(0.0) * 0.3; // 30% max de caos
                
                if rng.gen::<f64>() < chaos_probability && !self.vocabulary.is_empty() {
                    // SALTO CREATIVO: elegir palabra aleatoria del vocabulario global
                    self.vocabulary.choose(&mut rng).unwrap().clone()
                } else {
                    // COMPORTAMIENTO NORMAL: seguir la cadena
                    match self.chain.get(&current) {
                        Some(options) => {
                            if temperature < 1.0 && !options.is_empty() {
                                // Temperatura baja: favorecer opciones comunes (primeras en lista)
                                let idx = (rng.gen::<f64>().powf(1.0 / temperature) * options.len() as f64) as usize;
                                options.get(idx.min(options.len() - 1)).cloned().unwrap()
                            } else {
                                // Temperatura normal/aleatoria
                                options.choose(&mut rng).cloned().unwrap_or_else(|| ".".to_string())
                            }
                        }
                        None => break,
                    }
                }
            };
            
            current = next_word;
            result.push(current.clone());
        }
        
        Ok(result.join(" "))
    }

    fn get_stats(&self) -> PyResult<(usize, usize, usize)> {
        // Retorna: (nodos_chain, starters, vocabulario_total)
        Ok((self.chain.len(), self.starters.len(), self.vocabulary.len()))
    }
}

#[pymodule]
fn rust_markov(_py: Python, m: &PyModule) -> PyResult<()> {
    m.add_class::<MarkovChain>()?;
    Ok(())
}