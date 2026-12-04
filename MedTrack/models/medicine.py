
import uuid
from datetime import date


class Medicine:

    def __init__(self, name: str, description: str, start_date: date, end_date: date):
        self.__medicine_id = str(uuid.uuid4())
        self.__name = name
        self.__description = description
        self.__start_date = start_date
        self.__end_date = end_date

    
    def to_dict(self):
        return {
        "medicine_id": self.__medicine_id,
        "name": self.__name,
        "description": self.__description,
        "start_date": self.__start_date.isoformat(),
        "end_date": self.__end_date.isoformat()
        }
    
    @property
    def medicine_id(self):
        return self.__medicine_id

    def display_info(self):
        print(f"Medicine ID: {self.__medicine_id}")
        print(f"Medicine Name: {self.__name}")
        print(f"Description: {self.__description}")
        print(f"Start Date: {self.__start_date}")
        print(f"End Date: {self.__end_date}")
