from app.tools import read_json, write_json
from app.ai.embeddings import (
    embed_query,
    embed_doctor,
    doctor_to_text
)
from app.ai.vector_search import search_similar_doctors


def get_doctor_embeddings(doctors):

    try:
        cached_embeddings = read_json("doctor_embeddings.json")
    except FileNotFoundError:
        cached_embeddings = []

    updated_cache = []

    for doctor in doctors:

        profile = doctor_to_text(doctor)

        cached = next(
            (
                item for item in cached_embeddings
                if item["doctor_id"] == doctor["id"]
                and item["profile"] == profile
            ),
            None
        )

        if cached:
            embedding = cached["embedding"]
        else:
            embedding = embed_doctor(doctor)

        updated_cache.append({
            "doctor_id": doctor["id"],
            "profile": profile,
            "embedding": embedding
        })

    write_json("doctor_embeddings.json", updated_cache)

    return [
        item["embedding"] for item in updated_cache
    ]


def find_doctors_semantically(query):

    doctors = read_json("doctors.json")

    available_doctors = [
        doctor for doctor in doctors
        if doctor["available"]
    ]

    doctor_vectors = get_doctor_embeddings(
        available_doctors
    )

    query_vector = embed_query(query)

    return search_similar_doctors(
        query_vector,
        available_doctors,
        doctor_vectors
    )
