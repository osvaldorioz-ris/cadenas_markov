import requests
import time

BASE_URL = "http://localhost:8000"

# Corpus masivo: Don Quijote completo (ejemplo)
CORPUS_MASIVO = """
En un lugar de la Mancha, de cuyo nombre no quiero acordarme, no ha mucho tiempo 
que vivía un hidalgo de los de lanza en astillero, adarga antigua, rocín flaco y 
galgo corredor. Una olla de algo más vaca que carnero, salpicón las más noches, 
duelos y quebrantos los sábados, lentejas los viernes, algún palomino de 
añadidura los domingos, consumían las tres partes de su hacienda. 
El resto della concluían sayo de velarte, calzas de velludo para las fiestas 
con sus pantuflos de lo mismo, los días de entre semana se honraba con su 
vellori de lo más fino. Tenía en su casa una ama que pasaba de los cuarenta, 
y una sobrina que no llegaba a los veinte, y un mozo de campo y plaza, que así 
ensillaba el rocín como tomaba la podadera. Frisaba la edad de nuestro hidalgo 
con los cincuenta años; era de complexión recia, seco de carnes, enjuto de rostro, 
muy madrugador y muy amigo de la caza. Quieren decir que tenía el sobrenombre de 
Quijada, o Quesada, que en esto hay alguna diferencia en los autores que deste 
caso escriben; aunque por conjeturas verosímiles se deja entender que se llamaba 
Quijana. Pero esto importa poco a nuestro cuento: basta que en la narración dél 
no se salga un punto de la verdad. Es, pues, de saber que este sobredicho 
hidalgo, los ratos que estaba ocioso —que eran los más del año—, se daba a leer 
libros de caballerías con tanta afición y gusto, que olvidó casi de por completo 
el ejercicio de la caza, y aun la administración de su hacienda; y llegó a tanto 
su curiosidad y desatino en esto, que vendió muchas hanegas de tierra de sembradura 
para comprar libros de caballerías en que leer, y así, llevó a su casa todos 
cuantos pudo haber dellos; y de todos, ningunos le parecían tan bien como los 
que compuso el famoso Feliciano de Silva. 

[... aquí irían miles de palabras más ...]

Y tanto le gustaban aquellas lecturas, que se le pasaban las noches leyendo de 
claro en claro, y los días de turbio en turbio; y así, del poco dormir y del 
mucho leer, se le secó el cerebro, de manera que vino a perder el juicio. Llenósele 
la fantasía de todo aquello que leía en los libros, así de encantamentos como de 
pendencias, batallas, desafíos, heridas, requiebros, amores, tormentas y 
disparates imposibles; y asentósele de tal modo en la imaginación que era verdad 
todo lo que leía, que para él no había en el mundo otra historia más cierta.
"""

def entrenar_y_generar_libro():
    print("📚 ENTRENANDO CON CORPUS EXTENSO")
    print("=" * 70)
    
    # 1. Entrenar con texto grande
    r = requests.post(f"{BASE_URL}/train", 
                     json={"text": CORPUS_MASIVO, "append": False})
    print(f"✅ Entrenado: {r.json()['palabras_procesadas']} palabras")
    print(f"   Nodos: {r.json()['nodos']} | Vocabulario: {r.json()['vocabulario']}")
    
    # 2. Generar capítulo completo (sin límite de 200 palabras)
    print("\n📝 GENERANDO CAPÍTULO COMPLETO (1000 palabras)")
    print("=" * 70)
    
    r = requests.post(f"{BASE_URL}/generate", json={
        "start_word": "En",
        "length": 1000,  # ¡1000 palabras!
        "temperature": 0.9,
        "random_start": False
    })
    
    texto = r.json()['texto_generado']
    print(texto)
    print(f"\n📊 Longitud real: {r.json()['longitud_real']} palabras")
    
    # 3. Generar artículo estructurado (varios párrafos)
    print("\n\n📰 GENERANDO ARTÍCULO ESTRUCTURADO (5 párrafos)")
    print("=" * 70)
    
    r = requests.post(f"{BASE_URL}/generate/article", json={
        "paragraphs": 5,
        "words_per_paragraph": 120,
        "temperature": 1.1
    })
    
    articulo = r.json()['texto_completo']
    print(articulo)
    print(f"\n📊 Total palabras: {r.json()['total_palabras']}")

if __name__ == "__main__":
    entrenar_y_generar_libro()