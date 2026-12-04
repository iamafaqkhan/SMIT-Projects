import json
from pathlib import Path

class JSONHandler:

    def __init__(self, file_path: str):
        self.__file_path = Path(file_path)

    def save_data(self, data):
        try:
            with self.__file_path.open("w", encoding="utf-8") as file:
                json.dump(data, file, indent=4)

        except (OSError, TypeError) as error:
            print(f"Error saving data: {error}")

    def load_data(self):
        try:
            with self.__file_path.open("r", encoding="utf-8") as file:
                return json.load(file)

        except FileNotFoundError:
            return []

        except json.JSONDecodeError:
            print("Invalid JSON file.")
            return []

        except OSError as error:
            print(f"Error loading data: {error}")
            return []

        
    def append_data(self, new_data):
        existing_data = self.load_data()
        existing_data.append(new_data)
        self.save_data(existing_data)

