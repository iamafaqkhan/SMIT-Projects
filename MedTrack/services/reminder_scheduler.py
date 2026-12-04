from datetime import datetime, time

from services.reminder_manager import ReminderManager
from services.medication_manager import MedicationManager


class ReminderScheduler:

    def __init__(self):
        self.reminder_manager = ReminderManager()
        self.medication_manager = MedicationManager()

    async def check_reminders(self, notified_reminders):

        current_time = datetime.now()
        due_reminders = []

        reminders = self.reminder_manager.get_all_reminders()

        for reminder in reminders:

            if not reminder["is_active"]:
                continue

            reminder_time = time.fromisoformat(reminder["reminder_time"])

            medicine = self.medication_manager.search_medicine(reminder["medicine_id"])

            if not medicine:
                continue

            start_date = datetime.fromisoformat(medicine["start_date"]).date()

            end_date = datetime.fromisoformat(medicine["end_date"]).date()

            if not start_date <= current_time.date() <= end_date:
                continue

            if (
                current_time.hour == reminder_time.hour
                and current_time.minute == reminder_time.minute
            ):

                reminder_key = (
                    reminder["reminder_id"],
                    current_time.date().isoformat(),
                )

                if reminder_key not in notified_reminders:

                    due_reminders.append(
                        {
                            "medicine_name": medicine["name"],
                            "reminder_time": reminder["reminder_time"],
                        }
                    )

                    notified_reminders.add(reminder_key)

        return due_reminders
