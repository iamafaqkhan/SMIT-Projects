from datetime import datetime

from models.dose_record import DoseRecord
from models.validation import DoseRecordValidator
from storage.json_handler import JSONHandler
from services.medication_manager import MedicationManager


class DoseManager:

    def __init__(self):
        self.storage = JSONHandler("storage/data/history.json")
        self.medication_manager = MedicationManager()

    def add_dose_record(self, medicine_id, scheduled_time):

        # Check whether medicine exists
        medicine = self.medication_manager.search_medicine(medicine_id)

        if medicine is None:
            raise ValueError("Medicine does not exist.")

        # Validate input
        validated_data = DoseRecordValidator(
            medicine_id=medicine_id,
            scheduled_time=scheduled_time,
            status="Pending"
        )

        # Create dose record
        dose_record = DoseRecord(
            medicine_id=validated_data.medicine_id,
            scheduled_time=validated_data.scheduled_time
        )

        # Save record
        self.storage.append_data(dose_record.to_dict())

        return dose_record

    def get_all_records(self):
        return self.storage.load_data()

    def get_records_by_medicine(self, medicine_id):

        records = self.get_all_records()

        return [
            record for record in records
            if record["medicine_id"] == medicine_id
        ]

    def update_dose_status(self, record_id, status):

        if status not in DoseRecord.VALID_STATUSES:
            raise ValueError("Invalid dose status.")

        records = self.get_all_records()

        for record in records:
            if record["record_id"] == record_id:

                record["status"] = status
                record["recorded_at"] = datetime.now().isoformat()

                self.storage.save_data(records)
                return True

        return False

    def mark_as_taken(self, record_id):
        return self.update_dose_status(record_id, "Taken")

    def mark_as_skipped(self, record_id):
        return self.update_dose_status(record_id, "Skipped")