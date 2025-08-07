import flet as ft
from utils.supabase_client import supabase


def view_score_entry_status_screen(page: ft.Page):
    academic_year_dd = ft.Dropdown(label="Academic Year", width=200)
    term_dd = ft.Dropdown(label="Term", width=150)
    class_dd = ft.Dropdown(label="Class", width=300)
    subject_dd = ft.Dropdown(label="Subject", width=300)
    component_dd = ft.Dropdown(label="Component", width=300)

    status_output = ft.Column(scroll=ft.ScrollMode.ALWAYS, expand=True)

    def show_error(message):
        page.snack_bar = ft.SnackBar(ft.Text(message), bgcolor=ft.Colors.ERROR)
        page.snack_bar.open = True
        page.update()

    def load_dropdowns():
        try:
            cal = supabase.table("school_calendar").select("academic_year, term").execute()
            if cal.data:
                years = sorted({row["academic_year"] for row in cal.data})
                terms = sorted({row["term"] for row in cal.data})
                academic_year_dd.options = [ft.dropdown.Option(y) for y in years]
                term_dd.options = [ft.dropdown.Option(t) for t in terms]
        except Exception as e:
            show_error("Failed to load calendar")

        try:
            cls = supabase.table("classes").select("id, class_name").order("class_name").execute()
            if cls.data:
                class_dd.options = [ft.dropdown.Option(row["id"], row["class_name"]) for row in cls.data]
        except Exception:
            show_error("Failed to load classes")

        try:
            subs = supabase.table("subjects").select("id, subject_name").order("subject_name").execute()
            if subs.data:
                subject_dd.options = [ft.dropdown.Option(row["id"], row["subject_name"]) for row in subs.data]
        except Exception:
            show_error("Failed to load subjects")

        try:
            comps = supabase.table("assessment_components").select("id, component_name").order("component_name").execute()
            if comps.data:
                component_dd.options = [ft.dropdown.Option(row["id"], row["component_name"]) for row in comps.data]
        except Exception:
            show_error("Failed to load components")

        page.update()

    def view_status(e):
        if not all([academic_year_dd.value, term_dd.value, class_dd.value, subject_dd.value, component_dd.value]):
            show_error("Please select all filters.")
            return

        try:
            students = supabase.table("profiles").select("id").eq("current_class_id", class_dd.value).execute()
            student_ids = [s["id"] for s in students.data]
            total_students = len(student_ids)
        except Exception:
            show_error("Failed to load students")
            return

        try:
            score_filter = {
                "academic_year": academic_year_dd.value,
                "term": term_dd.value,
                "subject_id": subject_dd.value,
                "assessment_component_id": component_dd.value,
            }

            scores = supabase.table("scores") \
                .select("student_id") \
                .match(score_filter) \
                .in_("student_id", student_ids) \
                .execute()

            submitted_count = len(set(row["student_id"] for row in scores.data))
        except Exception:
            show_error("Failed to load scores")
            return

        status_output.controls = [
            ft.Text(f"📋 Total students in class: {total_students}", color=ft.Colors.ON_SURFACE),
            ft.Text(f"✅ Scores submitted: {submitted_count}", color=ft.Colors.GREEN),
            ft.Text(f"❌ Scores pending: {total_students - submitted_count}", color=ft.Colors.RED),
        ]
        page.update()

    load_dropdowns()

    return ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            spacing=20,
            controls=[
                ft.Text("📊 View Score Entry Status", size=20, weight=ft.FontWeight.BOLD),
                ft.Row([academic_year_dd, term_dd]),
                ft.Row([class_dd, subject_dd]),
                component_dd,
                ft.ElevatedButton("🔍 View Status", on_click=view_status),
                ft.Divider(),
                status_output
            ]
        )
    )
