# Agente de Estudio Avanzado Offline

Este proyecto es un **agente de estudio avanzado** que funciona como **app interactiva** usando **Streamlit**. Permite:
- Explicaciones de temas
- Resúmenes de textos
- Generación de exámenes
- Historial de estudio
- Plan diario de estudio
- Generación de flashcards para Anki

---

## Requisitos

- Python 3.10+
- Modelos locales de LLM (por ejemplo: Mistral 7B o LLaMA 3 small)
- Librerías en `requirements.txt`:
  ```txt
  streamlit
  transformers
  torch
  pandas
  sentencepiece
  genanki
