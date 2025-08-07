import flet as ft
from utils.supabase_client import supabase
from collections import defaultdict


def student_report_preview_screen(page: ft.Page):
    year_dd = ft.Dropdown(label="Academic Year", width=200)
    term_dd = ft.Dropdown(label="Term", width=150)
    student_dd = ft.Dropdown(label="Student", width=400, autofocus=True)
    preview_column = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)

    def show_error(msg):
        page.snack_bar = ft.SnackBar(ft.Text(f"❌ {msg}"), bgcolor=ft.Colors.ERROR)
        page.snack_bar.open = True
        page.update()

    def load_dropdowns():
        try:
            res = supabase.table("school_calendar").select("academic_year", "term").execute()
            years = sorted({row["academic_year"] for row in res.data})
            terms = sorted({row["term"] for row in res.data})
            year_dd.options = [ft.dropdown.Option(y) for y in years]
            term_dd.options = [ft.dropdown.Option(t) for t in terms]
        except Exception as e:
            show_error("Failed to load academic years and terms")

        try:
            res = supabase.table("profiles").select("id, full_name").order("full_name").execute()
            student_dd.options = [ft.dropdown.Option(row["id"], row["full_name"]) for row in res.data]
        except Exception as e:
            show_error("Failed to load students")

        page.update()

    def view_report(e):
        if not all([year_dd.value, term_dd.value, student_dd.value]):
            preview_column.controls = [
                ft.Text("❗ Please select year, term, and student.", color=ft.Colors.ERROR)
            ]
            page.update()
            return

        year, term, student_id = year_dd.value, term_dd.value, student_dd.value
        final_grade = conduct = interest = teacher_remark = attendance = "-"
        scores_by_subject = defaultdict(lambda: {"components": [], "grade": "-", "remark": "-"})

        try:
            res = supabase.table("student_term_remarks").select("*") \
                .match({"academic_year": year, "term": term, "student_id": student_id}) \
                .maybe_single().execute()
            data = res.data or {}
            final_grade = data.get("final_grade", "-")
            conduct = data.get("conduct_remark", "-")
            interest = data.get("interest_remark", "-")
            teacher_remark = data.get("class_teacher_remarks", "-")
        except Exception:
            pass

        try:
            res = supabase.table("attendance_records").select("days_present") \
                .match({"academic_year": year, "term": term, "student_id": student_id}) \
                .maybe_single().execute()
            attendance = res.data.get("days_present", "-") if res.data else "-"
        except Exception:
            pass

        try:
            score_res = supabase.table("scores").select(
                "subject_id, score, grade, remark, assessment_component_id"
            ).match({
                "academic_year": year,
                "term": term,
                "student_id": student_id
            }).execute()
        except Exception:
            preview_column.controls = [ft.Text("❌ Failed to load scores.", color=ft.Colors.ERROR)]
            page.update()
            return

        try:
            res = supabase.table("subjects").select("id, subject_name").execute()
            subjects_map = {s["id"]: s["subject_name"] for s in res.data}
        except Exception:
            subjects_map = {}

        try:
            res = supabase.table("assessment_components").select("id, component_name").execute()
            comp_map = {c["id"]: c["component_name"] for c in res.data}
        except Exception:
            comp_map = {}

        for row in score_res.data:
            subject = subjects_map.get(row["subject_id"], "Unknown Subject")
            component = comp_map.get(row["assessment_component_id"], "Component")
            scores_by_subject[subject]["components"].append(f"{component}: {row['score']}")
            scores_by_subject[subject]["grade"] = row.get("grade", "-")
            scores_by_subject[subject]["remark"] = row.get("remark", "-")

        report_controls = [
            ft.Text("📄 Term Report Preview", size=20, weight="bold"),
            ft.Divider(),
            ft.Text(f"🧒 Student: {student_dd.options_dict[student_id].label}", size=16),
            ft.Text(f"📆 {term}, {year}"),
            ft.Text(f"📈 Final Grade: {final_grade}"),
            ft.Text(f"🎯 Conduct: {conduct}"),
            ft.Text(f"📚 Interest: {interest}"),
            ft.Text(f"🗣 Teacher Remark: {teacher_remark}"),
            ft.Text(f"📅 Days Present: {attendance}"),
            ft.Divider(),
            ft.Text("📝 Subject Scores", size=18, weight="bold")
        ]

        for subject, info in scores_by_subject.items():
            comps = ", ".join(info["components"])
            report_controls.append(
                ft.Container(
                    padding=10,
                    bgcolor=ft.Colors.SURFACE_VARIANT,
                    border_radius=10,
                    content=ft.Column([
                        ft.Text(f"📘 {subject}", size=16, weight="bold"),
                        ft.Text(comps),
                        ft.Text(f"Grade: {info['grade']}  |  Remark: {info['remark']}")
                    ])
                )
            )

        preview_column.controls = report_controls
        page.update()

    load_dropdowns()

    return ft.Container(
        expand=True,
        padding=20,
        content=ft.Column([
            ft.Text("👀 Preview Student Report", size=20, weight="bold"),
            ft.Row([year_dd, term_dd, student_dd]),
            ft.ElevatedButton("🔍 View Report", on_click=view_report),
            ft.Divider(),
            preview_column
        ])
    )
