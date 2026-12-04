
from models.medicine import Medicine
from models.validation import MedicineValidator
from storage.json_handler import JSONHandler


class MedicationManager:

    def __init__(self):
        self.storage = JSONHandler("storage/data/medicines.json")

    def add_medicine(self, name, description, start_date, end_date):

        # Validate input
        validated_data = MedicineValidator(
            name=name,
            description=description,
            start_date=start_date,
            end_date=end_date
        )

        # Create medicine object
        medicine = Medicine(
            name=validated_data.name,
            description=validated_data.description,
            start_date=validated_data.start_date,
            end_date=validated_data.end_date
        )

        # Save medicine
        self.storage.append_data(medicine.to_dict())

        return medicine

    def get_all_medicines(self):
        return self.storage.load_data()

    def search_medicine(self, medicine_id):

        medicines = self.get_all_medicines()

        for medicine in medicines:
            if medicine["medicine_id"] == medicine_id:
                return medicine

        return None

    def delete_medicine(self, medicine_id):

        medicines = self.get_all_medicines()

        updated_medicines = [
            medicine for medicine in medicines
            if medicine["medicine_id"] != medicine_id
        ]

        if len(medicines) == len(updated_medicines):
            return False

        self.storage.save_data(updated_medicines)

        return True
