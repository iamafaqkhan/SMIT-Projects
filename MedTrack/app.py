import streamlit as st
import asyncio
from datetime import date, time as datetime_time, datetime


from services.medication_manager import MedicationManager
from services.reminder_manager import ReminderManager
from services.dose_manager import DoseManager
from services.reminder_scheduler import ReminderScheduler
from services.report_manager import ReportManager


# Initialize managers
medication_manager = MedicationManager()
reminder_manager = ReminderManager()
dose_manager = DoseManager()
scheduler = ReminderScheduler()
report_manager = ReportManager()

@st.fragment(run_every=30)
def reminder_monitor():

    if "notified_reminders" not in st.session_state:
        st.session_state.notified_reminders = set()

    due_reminders = asyncio.run(
        scheduler.check_reminders(
            st.session_state.notified_reminders
        )
    )

    for reminder in due_reminders:

        st.warning(
            f"MEDICINE REMINDER: "
            f"{reminder['medicine_name']} "
            f"at {reminder['reminder_time']}"
        )


reminder_monitor()


# Page configuration
st.set_page_config(
    page_title="MediTrack",
    page_icon="",
    layout="wide"
)


# Application title
st.title("MediTrack")
st.write("Medicine Reminder and Medication Tracking System")


# Sidebar navigation
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Section",
    [
        "Dashboard",
        "Manage Medicines",
        "Manage Reminders",
        "Dose History",
        "Reports"
    ]
)


# Dashboard
if page == "Dashboard":

    st.header("MediTrack Dashboard")

    medicines = medication_manager.get_all_medicines()
    reminders = reminder_manager.get_all_reminders()
    records = dose_manager.get_all_records()

    # Calculate statistics
    total_medicines = len(medicines)

    active_reminders = sum(
        1 for reminder in reminders
        if reminder["is_active"]
    )

    total_doses = len(records)

    taken_doses = sum(
        1 for record in records
        if record["status"] == "Taken"
    )

    skipped_doses = sum(
        1 for record in records
        if record["status"] == "Skipped"
    )

    pending_doses = sum(
        1 for record in records
        if record["status"] == "Pending"
    )

    # Display statistics
    col1, col2, col3 = st.columns(3)

    col1.metric("Total Medicines", total_medicines)
    col2.metric("Active Reminders", active_reminders)
    col3.metric("Total Dose Records", total_doses)

    st.divider()

    st.subheader("Dose Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Taken", taken_doses)
    col2.metric("Skipped", skipped_doses)
    col3.metric("Pending", pending_doses)

    st.divider()

    st.subheader("Registered Medicines")

    if medicines:
        st.dataframe(medicines, width="stretch")
    else:
        st.info("No medicines registered yet.")

    st.subheader("Recent Dose History")

    if records:

        recent_records = sorted(
            records,
            key=lambda record: record["scheduled_time"],
            reverse=True
        )[:5]

        for record in recent_records:

            medicine = medication_manager.search_medicine(
                record["medicine_id"]
            )

            if medicine:

                st.write(
                    f"**{medicine['name']}** | "
                    f"{record['scheduled_time']} | "
                    f"{record['status']}"
                )

    else:
        st.info("No dose history available.")


# Manage Medicines
elif page == "Manage Medicines":

    st.header("Manage Medicines")

    st.subheader("Add New Medicine")

    with st.form("medicine_form"):

        name = st.text_input("Medicine Name")

        description = st.text_area("Description")

        start_date = st.date_input(
            "Start Date",
            value=date.today()
        )

        end_date = st.date_input(
            "End Date",
            value=date.today()
        )

        submitted = st.form_submit_button("Add Medicine")

        if submitted:

            try:

                medicine = medication_manager.add_medicine(
                    name=name,
                    description=description,
                    start_date=start_date,
                    end_date=end_date
                )

                st.success("Medicine added successfully!")

            except Exception as error:

                st.error(str(error))

    st.divider()

    st.subheader("Existing Medicines")

    medicines = medication_manager.get_all_medicines()

    if medicines:
        st.dataframe(medicines, use_container_width=True)
    else:
        st.info("No medicines available.")


# Manage Reminders
elif page == "Manage Reminders":

    st.header("Manage Reminders")

    medicines = medication_manager.get_all_medicines()

    if not medicines:
        st.warning("Add a medicine before creating a reminder.")

    else:

        st.subheader("Create Reminder")

        medicine_options = {
            medicine["name"]: medicine["medicine_id"]
            for medicine in medicines
        }

        with st.form("reminder_form"):

            selected_medicine = st.selectbox(
                "Select Medicine",
                options=list(medicine_options.keys())
            )

            reminder_time = st.time_input(
                "Reminder Time",
                value=datetime_time(8, 0)
            )

            frequency = st.selectbox(
                "Frequency",
                ["Daily"]
            )

            submitted = st.form_submit_button("Create Reminder")

            if submitted:

                try:

                    reminder_manager.add_reminder(
                        medicine_id=medicine_options[selected_medicine],
                        reminder_time=reminder_time,
                        frequency=frequency
                    )

                    st.success("Reminder created successfully!")

                except Exception as error:
                    st.error(str(error))

    st.divider()

    st.subheader("Existing Reminders")

    reminders = reminder_manager.get_all_reminders()

    if reminders:

        for reminder in reminders:

            medicine = medication_manager.search_medicine(
                reminder["medicine_id"]
            )

            if medicine:

                st.write(f"**Medicine:** {medicine['name']}")
                st.write(f"**Time:** {reminder['reminder_time']}")
                st.write(f"**Frequency:** {reminder['frequency']}")
                st.write(
                    f"**Status:** {'Active' if reminder['is_active'] else 'Inactive'}"
                )

                if reminder["is_active"]:

                    if st.button(
                        "Deactivate",
                        key=f"deactivate_{reminder['reminder_id']}"
                    ):

                        reminder_manager.deactivate_reminder(
                            reminder["reminder_id"]
                        )

                        st.rerun()

                else:

                    if st.button(
                        "Activate",
                        key=f"activate_{reminder['reminder_id']}"
                    ):

                        reminder_manager.activate_reminder(
                            reminder["reminder_id"]
                        )

                        st.rerun()

                st.divider()

    else:
        st.info("No reminders created yet.")


# Dose History
elif page == "Dose History":

    st.header("Dose History")

    medicines = medication_manager.get_all_medicines()

    if not medicines:
        st.warning("No medicines registered.")

    else:

        st.subheader("Record a Scheduled Dose")

        medicine_options = {
            medicine["name"]: medicine["medicine_id"]
            for medicine in medicines
        }

        with st.form("dose_form"):

            selected_medicine = st.selectbox(
                "Select Medicine",
                options=list(medicine_options.keys())
            )

            scheduled_date = st.date_input(
                "Scheduled Date",
                value=date.today()
            )

            scheduled_time = st.time_input(
                "Scheduled Time",
                value=datetime_time(8, 0)
            )

            submitted = st.form_submit_button("Create Dose Record")

            if submitted:

                try:

                    scheduled_datetime = datetime.combine(
                        scheduled_date,
                        scheduled_time
                    )

                    dose_manager.add_dose_record(
                        medicine_id=medicine_options[selected_medicine],
                        scheduled_time=scheduled_datetime
                    )

                    st.success("Dose record created successfully!")

                except Exception as error:
                    st.error(str(error))

    st.divider()

    st.subheader("Dose Records")

    records = dose_manager.get_all_records()

    if records:

        for record in records:

            medicine = medication_manager.search_medicine(
                record["medicine_id"]
            )

            if medicine:

                st.write(f"**Medicine:** {medicine['name']}")
                st.write(f"**Scheduled:** {record['scheduled_time']}")
                st.write(f"**Status:** {record['status']}")

                if record["status"] == "Pending":

                    col1, col2 = st.columns(2)

                    with col1:
                        if st.button(
                            "Mark as Taken",
                            key=f"taken_{record['record_id']}"
                        ):

                            dose_manager.mark_as_taken(
                                record["record_id"]
                            )

                            st.rerun()

                    with col2:
                        if st.button(
                            "Mark as Skipped",
                            key=f"skipped_{record['record_id']}"
                        ):

                            dose_manager.mark_as_skipped(
                                record["record_id"]
                            )

                            st.rerun()

                st.divider()

    else:
        st.info("No dose records available.")

elif page == "Reports":

    st.header("Medication Reports")

    report_type = st.selectbox(
        "Select Report Type",
        ["Daily Report", "Weekly Report"]
    )

    selected_date = st.date_input(
        "Select Report Date",
        value=date.today()
    )

    if report_type == "Daily Report":

        report = report_manager.generate_daily_report(
            selected_date
        )

        st.subheader(
            f"Daily Report: {selected_date}"
        )

    else:

        report = report_manager.generate_weekly_report(
            selected_date
        )

        st.subheader(
            f"Weekly Report ending: {selected_date}"
        )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Doses", report["total"])
    col2.metric("Taken", report["taken"])
    col3.metric("Skipped", report["skipped"])

    col1, col2 = st.columns(2)

    col1.metric("Pending", report["pending"])

    col2.metric(
        "Completion",
        f"{report['completion_percentage']}%"
    )

    st.divider()

    st.subheader("Report Details")

    if report["total"] > 0:

        st.write(f"Total scheduled doses: {report['total']}")
        st.write(f"Taken doses: {report['taken']}")
        st.write(f"Skipped doses: {report['skipped']}")
        st.write(f"Pending doses: {report['pending']}")

    else:

        st.info("No dose records found for this period.")