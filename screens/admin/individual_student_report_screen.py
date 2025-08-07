import flet as ft
from utils.supabase_client import supabase

def individual_student_report_screen(page: ft.Page):
    result_text = ft.Text("", color=ft.Colors.GREEN)
    report_column = ft.Column(scroll=ft.ScrollMode.AUTO)

    # Dropdowns to select student, academic year, and term
    student_dropdown = ft.Dropdown(label="Select Student", width=300)
    academic_year_field = ft.TextField(label="Academic Year (e.g. 2024/2025)", width=300)
    term_field = ft.TextField(label="Term (e.g. Term 1)", width=300)

    def load_students():
        try:
            response = (
                supabase
                .table("profiles")
                .select("id, full_name")
                .eq("role", "Student")
                .order("full_name")
                .execute()
            )

            students = response.data
            if students:
                student_dropdown.options = [
                    ft.dropdown.Option(key=s["id"], text=s["full_name"]) for s in students
                ]
                page.update()
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to load students: {e}"), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
            page.update()

    def generate_report(e):
        report_column.controls.clear()

        if not student_dropdown.value or not academic_year_field.value or not term_field.value:
            page.snack_bar = ft.SnackBar(ft.Text("⚠️ Please complete all selections."), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
            page.update()
            return

        student_name = next((opt.text for opt in student_dropdown.options if opt.key == student_dropdown.value), "")
        academic_year = academic_year_field.value
        term = term_field.value

        report_column.controls.extend([
            ft.Text(f"📄 Report for {student_name}", size=20, weight=ft.FontWeight.BOLD),
            ft.Text(f"Academic Year: {academic_year} | Term: {term}", italic=True),
            ft.Divider(),
            ft.Text("👤 Student Biodata", size=16, weight=ft.FontWeight.BOLD),
            ft.Text("(Name, Class, Gender, DOB...)"),
            ft.Divider(),
            ft.Text("📊 Subject Scores", size=16, weight=ft.FontWeight.BOLD),
            ft.Text("Subject | Class Score | Exam Score | Total | Grade"),
            ft.Text("...sample rows..."),
            ft.Divider(),
            ft.Text("🧑‍🏫 Teacher Remarks", size=16, weight=ft.FontWeight.BOLD),
            ft.Text("Conduct: ..."),
            ft.Text("Interest: ..."),
            ft.Text("Class Teacher's Remark: ..."),
            ft.Text("Final Grade: ..."),
            ft.Divider(),
            ft.Text("📅 Attendance", size=16, weight=ft.FontWeight.BOLD),
            ft.Text("Days Present: ... | Days Absent: ..."),
            ft.ElevatedButton(
                "⬇️ Export Report (PDF/Excel)",
                on_click=lambda e: print("Export feature to be implemented.")
            )
        ])

        page.snack_bar = ft.SnackBar(ft.Text("✅ Report generated successfully"), bgcolor=ft.Colors.GREEN)
        page.snack_bar.open = True
        page.update()

    generate_btn = ft.ElevatedButton("Generate Report", on_click=generate_report)

    load_students()

    return ft.Container(
        content=ft.Column(
            [
                ft.Text("🧾 Individual Student Report", size=22, weight=ft.FontWeight.BOLD),
                ft.Row([student_dropdown, academic_year_field, term_field], spacing=15),
                generate_btn,
                result_text,
                ft.Divider(),
                report_column,
            ],
            scroll=ft.ScrollMode.AUTO
        ),
        padding=20
    )
