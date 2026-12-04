from datetime import time

from models.reminder import Reminder
from models.validation import ReminderValidator
from storage.json_handler import JSONHandler
from services.medication_manager import MedicationManager


class ReminderManager:

    def __init__(self):
        self.storage = JSONHandler("storage/data/reminders.json")
        self.medication_manager = MedicationManager()

    def add_reminder(self, medicine_id, reminder_time, frequency):

        # Check whether the medicine exists
        medicine = self.medication_manager.search_medicine(medicine_id)

        if medicine is None:
            raise ValueError("Medicine does not exist.")

        # Validate reminder data
        validated_data = ReminderValidator(
            medicine_id=medicine_id,
            reminder_time=reminder_time,
            frequency=frequency
        )

        # Create reminder object
        reminder = Reminder(
            medicine_id=validated_data.medicine_id,
            reminder_time=validated_data.reminder_time,
            frequency=validated_data.frequency
        )

        # Save reminder
        self.storage.append_data(reminder.to_dict())

        return reminder

    def get_all_reminders(self):
        return self.storage.load_data()

    def get_reminders_by_medicine(self, medicine_id):

        reminders = self.get_all_reminders()

        return [
            reminder for reminder in reminders
            if reminder["medicine_id"] == medicine_id
        ]

    def update_reminder_status(self, reminder_id, is_active):

        reminders = self.get_all_reminders()

        for reminder in reminders:
            if reminder["reminder_id"] == reminder_id:
                reminder["is_active"] = is_active
                self.storage.save_data(reminders)
                return True

        return False

    def activate_reminder(self, reminder_id):
        return self.update_reminder_status(reminder_id, True)

    def deactivate_reminder(self, reminder_id):
        return self.update_reminder_status(reminder_id, False)