from datetime import date, datetime, timedelta

from storage.json_handler import JSONHandler


class ReportManager:

    def __init__(self):
        self.storage = JSONHandler("storage/data/history.json")

    def get_records_by_date_range(self, start_date, end_date):

        records = self.storage.load_data()
        filtered_records = []

        for record in records:

            scheduled_date = datetime.fromisoformat(
                record["scheduled_time"]
            ).date()

            if start_date <= scheduled_date <= end_date:
                filtered_records.append(record)

        return filtered_records

    def generate_summary(self, records):

        total = len(records)

        taken = sum(
            1 for record in records
            if record["status"] == "Taken"
        )

        skipped = sum(
            1 for record in records
            if record["status"] == "Skipped"
        )

        pending = sum(
            1 for record in records
            if record["status"] == "Pending"
        )

        completion_percentage = (
            (taken / total) * 100 if total > 0 else 0
        )

        return {
            "total": total,
            "taken": taken,
            "skipped": skipped,
            "pending": pending,
            "completion_percentage": round(
                completion_percentage, 2
            )
        }

    def generate_daily_report(self, selected_date):

        records = self.get_records_by_date_range(
            selected_date,
            selected_date
        )

        return self.generate_summary(records)

    def generate_weekly_report(self, selected_date):

        start_date = selected_date - timedelta(days=6)

        records = self.get_records_by_date_range(
            start_date,
            selected_date
        )

        return self.generate_summary(records)