use pyo3::prelude::*;
use std::collections::HashMap;
use rand::seq::SliceRandom;
use rand::Rng;

#[pyclass]
struct MarkovChain {
    chain: HashMap<String, Vec<String>>,
    starters: Vec<String>,
    vocabulary: Vec<String>,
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
        // Soporta textos masivos (millones de palabras)
        let words: Vec<&str> = text.split_whitespace().collect();
        if words.len() < 2 {
            return;
        }
        
        if let Some(first) = words.first() {
            self.starters.push(first.to_string());
        }
        
        // Pre-allocar para mejor rendimiento con textos grandes
        self.vocabulary.reserve(words.len() / 2);
        
        for window in words.windows(2) {
            let current = window[0].to_string();
            let next = window[1].to_string();
            
            self.chain.entry(current.clone()).or_default().push(next.clone());
            
            if !self.vocabulary.contains(&current) {
                self.vocabulary.push(current);
            }
            if !self.vocabulary.contains(&next) {
                self.vocabulary.push(next);
            }
        }
    }

    // Sin límite de longitud - genera textos completos
    #[pyo3(signature = (start=None, length=20, temperature=1.0))]
    fn generate(&self, start: Option<String>, length: usize, temperature: f64) -> PyResult<String> {
        let mut rng = rand::thread_rng();
        
        let mut current = match start {
            Some(s) => s,
            None => {
                self.starters.choose(&mut rng)
                    .cloned()
                    .unwrap_or_else(|| "El".to_string())
            }
        };
        
        let mut result = Vec::with_capacity(length);
        result.push(current.clone());
        
        for _ in 0..length {
            let next_word = if temperature <= 0.0 {
                self.chain.get(&current)
                    .and_then(|opts| opts.first())
                    .cloned()
                    .unwrap_or_else(|| ".".to_string())
            } else {
                let chaos_probability = ((temperature - 1.0).max(0.0)) * 0.3;
                
                if rng.gen::<f64>() < chaos_probability && !self.vocabulary.is_empty() {
                    self.vocabulary.choose(&mut rng).unwrap().clone()
                } else {
                    match self.chain.get(&current) {
                        Some(options) => {
                            if temperature < 1.0 && !options.is_empty() {
                                let idx = (rng.gen::<f64>().powf(1.0 / temperature) * options.len() as f64) as usize;
                                options.get(idx.min(options.len() - 1)).cloned().unwrap()
                            } else {
                                options.choose(&mut rng).cloned().unwrap_or_else(|| ".".to_string())
                            }
                        }
                        None => break,
                    }
                }
            };
            
            current = next_word;
            result.push(current.clone());
            
            // Detener si generamos un punto final y llevamos al menos 100 palabras
            if current.ends_with('.') && result.len() > 100 && rng.gen_bool(0.3) {
                break;
            }
        }
        
        Ok(result.join(" "))
    }

    fn get_stats(&self) -> PyResult<(usize, usize, usize)> {
        Ok((self.chain.len(), self.starters.len(), self.vocabulary.len()))
    }
    
    // Nuevo: Generar múltiples párrafos
    #[pyo3(signature = (paragraphs=3, words_per_paragraph=100, temperature=1.0))]
    fn generate_article(&self, paragraphs: usize, words_per_paragraph: usize, temperature: f64) -> PyResult<String> {
        let mut full_text = Vec::new();
        
        for _ in 0..paragraphs {
            let paragraph = self.generate(None, words_per_paragraph, temperature)?;
            full_text.push(paragraph);
        }
        
        Ok(full_text.join("\n\n"))
    }
}

#[pymodule]
fn rust_markov(_py: Python, m: &PyModule) -> PyResult<()> {
    m.add_class::<MarkovChain>()?;
    Ok(())
}