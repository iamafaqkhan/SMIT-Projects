
from app.ai.doctor_search import find_doctors_semantically

query = "I need someone who treats heart problems."

results = find_doctors_semantically(query)

for result in results:

    doctor = result["doctor"]

    print("\nDoctor:", doctor["name"])
    print("Specialization:", doctor["specialization"])
    print("Similarity:", round(result["similarity"], 4))
