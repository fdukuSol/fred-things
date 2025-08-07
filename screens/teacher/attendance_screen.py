import flet as ft
from utils.supabase_client import supabase


def attendance_screen(page: ft.Page):
    user = page.session.get("user")
    teacher_class_id = page.session.get("class_id")
    academic_year = page.session.get("academic_year")
    term = page.session.get("term")

    if not teacher_class_id:
        return ft.Text("Class not assigned to teacher.", color=ft.Colors.ERROR)

    actual_times_opened = 0
    attendance_records = []

    school_days_display = ft.Text(size=16, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE)
    attendance_list = ft.Column(scroll=ft.ScrollMode.AUTO)

    def fetch_school_days():
        nonlocal actual_times_opened
        try:
            response = (
                supabase.table("school_calendar")
                .select("actual_times_opened")
                .eq("academic_year", academic_year)
                .eq("term", term)
                .maybe_single()
                .execute()
            )

            data = response.data
            if not data or data.get("actual_times_opened") is None:
                school_days_display.value = "⚠️ School calendar entry incomplete or not found."
                actual_times_opened = 0
            else:
                actual_times_opened = data["actual_times_opened"]
                school_days_display.value = f"📅 Actual Times Opened: {actual_times_opened} days"

        except Exception as e:
            school_days_display.value = f"❌ Error fetching school calendar: {str(e)}"

    def load_students():
        try:
            response = (
                supabase.table("profiles")
                .select("id, full_name")
                .eq("role", "student")
                .eq("current_class_id", teacher_class_id)
                .order("full_name")
                .execute()
            )

            students = response.data or []
            attendance_records.clear()

            for student in students:
                attendance_records.append({
                    "student_id": student["id"],
                    "full_name": student["full_name"],
                    "present_days_field": ft.TextField(
                        label="Days Present",
                        width=150,
                        keyboard_type=ft.KeyboardType.NUMBER,
                        value="0"
                    ),
                })

            attendance_list.controls = [
                ft.Row([
                    ft.Text("Student", weight=ft.FontWeight.BOLD, width=300),
                    ft.Text("Days Present", weight=ft.FontWeight.BOLD),
                ])
            ] + [
                ft.Row([
                    ft.Text(record["full_name"], width=300),
                    record["present_days_field"]
                ])
                for record in attendance_records
            ]
            page.update()
        except Exception as e:
            attendance_list.controls = [ft.Text(f"❌ Error loading students: {str(e)}", color=ft.Colors.RED)]
            page.update()

    def submit_attendance(e):
        if actual_times_opened == 0:
            page.snack_bar = ft.SnackBar(ft.Text("⚠️ Cannot submit. School calendar not configured properly."))
            page.snack_bar.open = True
            page.update()
            return

        attendance_data = []
        for record in attendance_records:
            try:
                days_present = int(record["present_days_field"].value)
            except ValueError:
                days_present = 0

            attendance_data.append({
                "student_id": record["student_id"],
                "class_id": teacher_class_id,
                "academic_year": academic_year,
                "term": term,
                "days_present": days_present,
                "total_days_opened": actual_times_opened,
            })

        try:
            for record in attendance_data:
                supabase.table("attendance").upsert(
                    record,
                    on_conflict=["student_id", "academic_year", "term"]
                ).execute()

            page.snack_bar = ft.SnackBar(ft.Text("✅ Term attendance saved successfully!"))
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Error saving attendance: {str(e)}"))

        page.snack_bar.open = True
        page.update()

    # Initialize screen
    fetch_school_days()
    load_students()

    return ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            expand=True,
            spacing=20,
            controls=[
                ft.Text("📋 Term Attendance Entry", size=24, weight=ft.FontWeight.BOLD),
                school_days_display,
                ft.ElevatedButton("💾 Save Attendance", on_click=submit_attendance),
                ft.Divider(),
                attendance_list
            ]
        )
    )
