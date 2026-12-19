
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def read_json(filename):
    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def write_json(filename, data):
    file_path = DATA_DIR / filename

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def search_doctors(specialization):
    doctors = read_json("doctors.json")

    results = [
        doctor for doctor in doctors
        if doctor["specialization"].lower() == specialization.lower()
        and doctor["available"]
    ]

    return results


def get_available_slots(doctor_id):
    slots = read_json("slots.json")

    return [
        slot for slot in slots
        if slot["doctor_id"] == doctor_id and not slot["booked"]
    ]


def book_appointment(doctor_id, slot_id, patient_name, patient_phone):
    slots = read_json("slots.json")
    appointments = read_json("appointments.json")
    doctors = read_json("doctors.json")

    # Check doctor
    doctor = next(
        (d for d in doctors if d["id"] == doctor_id),
        None
    )

    if not doctor:
        return {"success": False, "message": "Doctor not found."}

    # Find appointment slot
    slot = next(
        (s for s in slots if s["id"] == slot_id),
        None
    )

    if not slot:
        return {"success": False, "message": "Slot not found."}

    if slot["doctor_id"] != doctor_id:
        return {"success": False, "message": "This slot does not belong to this doctor."}

    if slot["booked"]:
        return {"success": False, "message": "This slot is already booked."}

    # Create appointment
    appointment = {
        "id": len(appointments) + 1,
        "doctor_id": doctor_id,
        "slot_id": slot_id,
        "patient_name": patient_name,
        "patient_phone": patient_phone,
        "date": slot["date"],
        "time": slot["time"],
        "status": "confirmed"
    }

    # Update slot
    slot["booked"] = True

    appointments.append(appointment)

    # Save JSON files
    write_json("slots.json", slots)
    write_json("appointments.json", appointments)

    return {
        "success": True,
        "message": "Appointment booked successfully.",
        "appointment": appointment
    }

def get_clinic_information(clinic_id):

    clinics = read_json("clinics.json")

    clinic = next(
        (c for c in clinics if c["id"] == clinic_id),
        None
    )

    if not clinic:
        return {
            "success": False,
            "message": "Clinic not found."
        }

    return {
        "success": True,
        "clinic": clinic
    }


def get_doctor_clinic(doctor_id):

    doctors = read_json("doctors.json")

    doctor = next(
        (d for d in doctors if d["id"] == doctor_id),
        None
    )

    if not doctor:
        return {
            "success": False,
            "message": "Doctor not found."
        }

    clinic_id = doctor["clinic_id"]

    return get_clinic_information(clinic_id)

def get_patient_appointments(patient_phone):

    appointments = read_json("appointments.json")

    return [
        appointment for appointment in appointments
        if appointment["patient_phone"] == patient_phone
        and appointment["status"] == "confirmed"
    ]

def cancel_appointment(appointment_id, patient_phone):

    appointments = read_json("appointments.json")
    slots = read_json("slots.json")

    appointment = next(
        (
            a for a in appointments
            if a["id"] == appointment_id
            and a["patient_phone"] == patient_phone
        ),
        None
    )

    if not appointment:
        return {
            "success": False,
            "message": "Appointment not found."
        }

    if appointment["status"] != "confirmed":
        return {
            "success": False,
            "message": "Appointment is already cancelled."
        }

    # Update appointment status
    appointment["status"] = "cancelled"

    # Make the slot available again
    slot = next(
        (s for s in slots if s["id"] == appointment["slot_id"]),
        None
    )

    if slot:
        slot["booked"] = False

    write_json("appointments.json", appointments)
    write_json("slots.json", slots)

    return {
        "success": True,
        "message": "Appointment cancelled successfully."
    }
