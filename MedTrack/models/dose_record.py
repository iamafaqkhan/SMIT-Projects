
import uuid
from datetime import datetime


class DoseRecord:

    VALID_STATUSES = ("Pending", "Taken", "Skipped")

    def __init__(self, medicine_id: str, scheduled_time: datetime):
        self.__record_id = str(uuid.uuid4())
        self.__medicine_id = medicine_id
        self.__scheduled_time = scheduled_time
        self.__status = "Pending"
        self.__recorded_at = None

    def mark_as_taken(self):
        self.__status = "Taken"
        self.__recorded_at = datetime.now()

    def mark_as_skipped(self):
        self.__status = "Skipped"
        self.__recorded_at = datetime.now()

    def to_dict(self):
        return {
        "record_id": self.__record_id,
        "medicine_id": self.__medicine_id,
        "scheduled_time": self.__scheduled_time.isoformat(),
        "status": self.__status,
        "recorded_at": (
            self.__recorded_at.isoformat()
            if self.__recorded_at else None
            )
        }

    def display_info(self):
        print(f"Record ID: {self.__record_id}")
        print(f"Medicine ID: {self.__medicine_id}")
        print(f"Scheduled Time: {self.__scheduled_time}")
        print(f"Status: {self.__status}")
        print(f"Recorded At: {self.__recorded_at}")
