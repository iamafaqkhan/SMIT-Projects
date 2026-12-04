
from datetime import date, time, datetime
from pydantic import BaseModel, Field, model_validator


class MedicineValidator(BaseModel):

    name: str = Field(min_length=2, max_length=100)
    description: str = Field(min_length=2, max_length=250)
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("End date cannot be earlier than start date")

        return self


class ReminderValidator(BaseModel):

    medicine_id: str = Field(min_length=1)
    reminder_time: time
    frequency: str = Field(min_length=1)



class DoseRecordValidator(BaseModel):

    medicine_id: str = Field(min_length=1)
    scheduled_time: datetime
    status: str = "Pending"

    @model_validator(mode="after")
    def validate_status(self):
        valid_statuses = ("Pending", "Taken", "Skipped")

        if self.status not in valid_statuses:
            raise ValueError("Invalid dose status")

        return self



