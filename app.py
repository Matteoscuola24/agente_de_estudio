import streamlit as st
import pandas as pd
import os
from datetime import datetime
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
import genanki

# --- CONFIGURACIÓN DEL MODELO LOCAL ---
MODEL_PATH = "models/mistral-7b"  # Coloca tu modelo local aquí
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForCausalLM.from_pretrained(MODEL_PATH)
generator = pipeline("text-generation", model=model, tokenizer=tokenizer)

# --- MEMORIA DEL AGENTE ---
HISTORIAL_FILE = "historial_estudio.csv"
if not os.path.exists(HISTORIAL_FILE):
    df = pd.DataFrame(columns=["tema", "fecha", "nota", "dificultad"])
    df.to_csv(HISTORIAL_FILE, index=False)
else:
    df = pd.read_csv(HISTORIAL_FILE)

# --- FUNCIONES PRINCIPALES ---
def llamar_ia(prompt, max_length=300):
    return generator(prompt, max_length=max_length, do_sample=True)[0]['generated_text']

def explicar(tema):
    return llamar_ia(f"Explícame el tema '{tema}' de manera clara y sencilla.")

def resumir(texto):
    return llamar_ia(f"Resume este texto en esquema de puntos:\n{texto}")

def generar_examen(tema, num_preguntas=5):
    return llamar_ia(f"Genera {num_preguntas} preguntas tipo examen sobre '{tema}', y da las respuestas al final.")

def agregar_historial(tema, nota, dificultad):
    global df
    fecha = datetime.now().strftime("%Y-%m-%d")
    df = df.append({"tema": tema, "fecha": fecha, "nota": nota, "dificultad": dificultad}, ignore_index=True)
    df.to_csv(HISTORIAL_FILE, index=False)

def plan_diario(temas, dias_hasta_examen):
    plan = {}
    for i, tema in enumerate(temas):
        dia = i % dias_hasta_examen
        plan.setdefault(dia, []).append(tema)
    return plan

def generar_flashcards(texto, tema):
    mazo_id = int(datetime.now().timestamp())
    mazo = genanki.Deck(mazo_id, f"Mazo de {tema}")
    modelo = genanki.Model(
        1607392319,
        'Modelo Básico',
        fields=[{'name': 'Pregunta'}, {'name': 'Respuesta'}],
        templates=[{
            'name': 'Tarjeta 1',
            'qfmt': '{{Pregunta}}',
            'afmt': '{{FrontSide}}<hr id="answer">{{Respuesta}}',
        }]
    )
    for linea in texto.split("\n"):
        if "-" in linea:
            partes = linea.split("-", 1)
            pregunta = partes[0].strip()
            respuesta = partes[1].strip()
            tarjeta = genanki.Note(model=modelo, fields=[pregunta, respuesta])
            mazo.add_note(tarjeta)
    archivo_salida = f"{tema.replace(' ','_')}_flashcards.apkg"
    genanki.Package(mazo).write_to_file(archivo_salida)
    return archivo_salida

# --- INTERFAZ STREAMLIT ---
st.title("📚 Agente de Estudio Avanzado Offline")

menu = ["Explicación", "Resumen", "Examen", "Historial", "Plan de estudio", "Flashcards"]
choice = st.sidebar.selectbox("Selecciona una opción", menu)

if choice == "Explicación":
    tema = st.text_input("Tema a explicar:")
    if st.button("Explicar"):
        resultado = explicar(tema)
        st.text_area("Resultado:", resultado, height=250)

elif choice == "Resumen":
    texto = st.text_area("Pega el texto a resumir:")
    if st.button("Resumir"):
        resultado = resumir(texto)
        st.text_area("Resumen:", resultado, height=250)

elif choice == "Examen":
    tema = st.text_input("Tema para examen:")
    num = st.slider("Número de preguntas", 1, 10, 5)
    if st.button("Generar examen"):
        resultado = generar_examen(tema, num)
        st.text_area("Examen:", resultado, height=250)
        nota = st.number_input("¿Qué nota crees que sacarías?", 0, 10, 0)
        dificultad = st.selectbox("Dificultad percibida", ["fácil", "medio", "difícil"])
        if st.button("Guardar en historial"):
            agregar_historial(tema, nota, dificultad)
            st.success("Guardado correctamente!")

elif choice == "Historial":
    st.subheader("Historial de estudio")
    st.dataframe(df)

elif choice == "Plan de estudio":
    temas = st.text_area("Escribe los temas separados por coma:")
    dias = st.number_input("Días hasta el examen", 1, 30, 7)
    if st.button("Generar plan"):
        lista_temas = [t.strip() for t in temas.split(",") if t.strip()]
        plan = plan_diario(lista_temas, dias)
        for dia, lista in plan.items():
            st.write(f"Día {dia+1}: {', '.join(lista)}")

elif choice == "Flashcards":
    tema = st.text_input("Tema para flashcards:")
    texto = st.text_area("Introduce el texto o resumen para generar flashcards:")
    if st.button("Generar mazo Anki"):
        archivo = generar_flashcards(texto, tema)
        st.success(f"Mazo creado: {archivo}")
        st.download_button("Descargar mazo", archivo)
