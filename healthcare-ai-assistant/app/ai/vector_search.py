
import numpy as np

def cosine_similarity(vector_a, vector_b):

    vector_a = np.array(vector_a)
    vector_b = np.array(vector_b)

    similarity = np.dot(vector_a, vector_b) / (
        np.linalg.norm(vector_a) * np.linalg.norm(vector_b)
    )

    return float(similarity)


def search_similar_doctors(query_vector, doctors, doctor_vectors):

    results = []

    for doctor, doctor_vector in zip(doctors, doctor_vectors):

        score = cosine_similarity(
            query_vector,
            doctor_vector
        )

        results.append({
            "doctor": doctor,
            "similarity": score
        })

    results.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    return results
