import flet as ft
from utils.supabase_client import supabase


def student_report_preview_screen(page: ft.Page):
    user = page.session.get("user")
    teacher_class = page.session.get("class_name")
    default_year = page.session.get("academic_year") or ""
    default_term = page.session.get("term") or ""

    year_input = ft.TextField(label="Academic Year", value=default_year, width=200)
    term_input = ft.Dropdown(
        label="Term",
        value=default_term,
        options=[
            ft.dropdown.Option("1"),
            ft.dropdown.Option("2"),
            ft.dropdown.Option("3")
        ],
        width=200
    )
    student_dropdown = ft.Dropdown(label="Select Student", options=[], expand=True)
    preview_text = ft.Text("", selectable=True)

    def load_students():
        if not teacher_class:
            return
        try:
            result = supabase.table("students").select("id, full_name") \
                .eq("class_name", teacher_class).order("full_name").execute()
            if hasattr(result, "error") and result.error:
                preview_text.value = f"❌ Error loading students: {result.error.message}"
                preview_text.color = ft.Colors.RED
                page.update()
                return

            student_dropdown.options = [
                ft.dropdown.Option(str(stu["id"]), stu["full_name"]) for stu in result.data or []
            ]
            page.update()
        except Exception as e:
            preview_text.value = f"❌ Exception loading students: {str(e)}"
            preview_text.color = ft.Colors.RED
            page.update()

    def fetch_report_data(e):
        student_id = student_dropdown.value
        year = year_input.value.strip()
        term = term_input.value

        if not all([student_id, year, term]):
            preview_text.value = "⚠️ Please fill all fields."
            preview_text.color = ft.Colors.RED
            page.update()
            return

        try:
            # Fetch scores
            score_result = supabase.table("scores").select("*, subjects(name)") \
                .eq("student_id", student_id) \
                .eq("academic_year", year) \
                .eq("term", term).execute()
            scores = score_result.data or []

            # Fetch remarks
            remarks_result = supabase.table("student_term_remarks").select("*") \
                .eq("student_id", student_id) \
                .eq("academic_year", year) \
                .eq("term", term).execute()
            remarks = remarks_result.data or []

            # Fetch attendance
            attendance_result = supabase.table("attendance").select("*") \
                .eq("student_id", student_id) \
                .eq("academic_year", year) \
                .eq("term", term).execute()
            attendance = attendance_result.data or []

        except Exception as err:
            preview_text.value = f"❌ Error fetching report: {str(err)}"
            preview_text.color = ft.Colors.RED
            page.update()
            return

        # Format output
        lines = []
        lines.append(f"📘 Report Preview for Academic Year {year}, Term {term}\n")
        lines.append("📚 Subjects and Scores:")
        if scores:
            for s in scores:
                subject_name = s.get("subjects", {}).get("name", "Unknown Subject")
                class_score = s.get("class_score", 0)
                exam_score = s.get("exam_score", 0)
                total = class_score + exam_score
                grade = s.get("grade", "-")
                lines.append(f"- {subject_name}: Class {class_score}, Exam {exam_score}, Total {total}, Grade {grade}")
        else:
            lines.append("- No subject scores found.")

        if remarks:
            rem = remarks[0]
            lines.append("\n🗣️ Remarks:")
            lines.append(f"- Conduct: {rem.get('conduct', '-')}")
            lines.append(f"- Interest: {rem.get('interest', '-')}")
            lines.append(f"- Summary: {rem.get('summary_remark', '-')}")
            lines.append(f"- Final Grade: {rem.get('final_grade', '-')}")
        else:
            lines.append("\n🗣️ Remarks: None recorded.")

        if attendance:
            att = attendance[0]
            lines.append("\n📆 Attendance:")
            lines.append(f"- Days Present: {att.get('days_present', '-')}")
        else:
            lines.append("\n📆 Attendance: Not recorded.")

        preview_text.value = "\n".join(lines)
        preview_text.color = ft.Colors.BLACK
        page.update()

    # Load student list initially
    load_students()

    return ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            spacing=20,
            controls=[
                ft.Text("📄 Report Preview", size=24, weight=ft.FontWeight.BOLD),
                ft.Row([year_input, term_input], spacing=10),
                ft.Row([student_dropdown], spacing=10),
                ft.ElevatedButton("Generate Report Preview", on_click=fetch_report_data),
                ft.Container(
                    content=preview_text,
                    padding=10,
                    border=ft.border.all(1),
                    bgcolor=ft.Colors.WHITE,
                    expand=True
                )
            ]
        )
    )
