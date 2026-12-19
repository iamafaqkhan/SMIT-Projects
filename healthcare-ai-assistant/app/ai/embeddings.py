import os

from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

EMBEDDING_MODEL = "gemini-embedding-001"

def generate_embedding(text, task_type):
    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config={
            "task_type": task_type
        }
    )

    return response.embeddings[0].values


def embed_doctor(doctor):
    doctor_text = (
        f"Doctor: {doctor['name']}. "
        f"Specialization: {doctor['specialization']}. "
        f"Consultation fee: {doctor['consultation_fee']}."
    )

    return generate_embedding(
        doctor_text,
        "RETRIEVAL_DOCUMENT"
    )


def embed_query(query):
    return generate_embedding(
        query,
        "RETRIEVAL_QUERY"
    )

def doctor_to_text(doctor):
    return (
        f"Doctor: {doctor['name']}. "
        f"Specialization: {doctor['specialization']}. "
        f"Consultation fee: {doctor['consultation_fee']}."
    )

def embed_doctor(doctor):
    return generate_embedding(
        doctor_to_text(doctor),
        "RETRIEVAL_DOCUMENT"
    )
