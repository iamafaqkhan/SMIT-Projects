
import uuid
from datetime import time


class Reminder:

    def __init__(self,medicine_id: str, reminder_time: time, frequency: str):
        self.__reminder_id = str(uuid.uuid4())
        self.__medicine_id = medicine_id
        self.__reminder_time = reminder_time
        self.__frequency = frequency
        self.__is_active = True

    
    def to_dict(self):
        return {
        "reminder_id": self.__reminder_id,
        "medicine_id": self.__medicine_id,
        "reminder_time": self.__reminder_time.isoformat(),
        "frequency": self.__frequency,
        "is_active": self.__is_active
        }

    def display_info(self):
        print(f"Reminder ID: {self.__reminder_id}")
        print(f"Medicine ID: {self.__medicine_id}")
        print(f"Reminder Time: {self.__reminder_time}")
        print(f"Frequency: {self.__frequency}")
        print(f"Active: {self.__is_active}")

    def deactivate(self):
        self.__is_active = False

    def activate(self):
        self.__is_active = True
