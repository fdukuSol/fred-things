import flet as ft
from utils.supabase_client import supabase


def student_term_remarks_screen(page: ft.Page, user_email: str):
    user = page.session.get("user")
    teacher_class_id = page.session.get("class_id")
    academic_year = page.session.get("academic_year") or ""
    term = page.session.get("term") or ""

    selected_student = ft.Dropdown(label="Select Student", width=400)
    final_grade_letter_field = ft.TextField(label="Final Grade Letter", read_only=True, width=400)
    final_remark_field = ft.TextField(label="Final Remark", read_only=True, width=400)

    def load_remark_dropdown(category):
        try:
            response = (
                supabase.table("predefined_remark_options")
                .select("option_text")
                .eq("category", category)
                .order("created_at", desc=False)
                .execute()
            )
            options = response.data or []
            return ft.Dropdown(
                label=category,
                options=[ft.dropdown.Option(opt["option_text"]) for opt in options],
                width=400
            ) if options else ft.TextField(label=category)
        except Exception as err:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Error loading {category} options: {err}"), open=True)
            page.update()
            return ft.TextField(label=category)

    conduct_field = load_remark_dropdown("Conduct")
    interest_field = load_remark_dropdown("Interest")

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
            selected_student.options = [
                ft.dropdown.Option(key=st["id"], text=st["full_name"]) for st in students
            ]
            page.update()
        except Exception as err:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Error loading students: {err}"), open=True)
            page.update()

    def on_student_change(e):
        student_id = selected_student.value
        if not student_id:
            return
        try:
            response = (
                supabase.table("student_term_remarks")
                .select("*")
                .eq("student_id", student_id)
                .eq("academic_year", academic_year)
                .eq("term", term)
                .maybe_single()
                .execute()
            )
            remarks = response.data or {}

            conduct_field.value = remarks.get("conduct", "")
            interest_field.value = remarks.get("interest", "")
            final_grade_letter_field.value = remarks.get("final_grade_letter", "")
            final_remark_field.value = remarks.get("final_remark", "")
            page.update()
        except Exception as err:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Error fetching remarks: {err}"), open=True)
            page.update()

    def auto_generate_final_grade(student_id):
        try:
            student_profile = (
                supabase.table("profiles")
                .select("current_class_id")
                .eq("id", student_id)
                .maybe_single()
                .execute()
                .data
            )
            class_id = student_profile["current_class_id"]

            class_info = (
                supabase.table("classes")
                .select("academic_level_id")
                .eq("id", class_id)
                .maybe_single()
                .execute()
                .data
            )
            academic_level_id = class_info["academic_level_id"]

            report_format = (
                supabase.table("academic_levels")
                .select("report_format")
                .eq("id", academic_level_id)
                .maybe_single()
                .execute()
                .data["report_format"]
            )

            scores = (
                supabase.table("scores")
                .select("subject_id, class_score, exam_score, grade_weight")
                .eq("student_id", student_id)
                .eq("academic_year", academic_year)
                .eq("term", term)
                .execute()
                .data
            )

            if report_format == "kg":
                value = sum(score.get("exam_score", 0) or 0 for score in scores)

            elif report_format == "standard":
                value = sum((score.get("class_score", 0) or 0) + (score.get("exam_score", 0) or 0) for score in scores)

            elif report_format == "jhs":
                subject_info = (
                    supabase.table("subjects")
                    .select("id, subject_type")
                    .execute()
                    .data
                )
                subject_type_map = {sub["id"]: sub["subject_type"] for sub in subject_info}

                core_weights = [s["grade_weight"] for s in scores if subject_type_map.get(s["subject_id"]) == "core"]
                other_weights = [s["grade_weight"] for s in scores if subject_type_map.get(s["subject_id"]) != "core"]

                core_weights = sorted(core_weights)[:4]
                other_weights = sorted(other_weights)[:2]

                value = sum(core_weights + other_weights)

            else:
                return "", ""

            # Get final grade mapping
            grade_row = (
                supabase.table("final_grade_remark_mappings")
                .select("final_grade_letter, final_remark")
                .eq("academic_level_id", academic_level_id)
                .eq("mapping_type", report_format)
                .lte("min_value", value)
                .gte("max_value", value)
                .maybe_single()
                .execute()
                .data
            )

            if not grade_row:
                return "", ""

            return grade_row["final_grade_letter"], grade_row["final_remark"]

        except Exception as err:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Error generating final grade: {err}"), open=True)
            page.update()
            return "", ""

    def save_remarks(e):
        student_id = selected_student.value
        if not student_id:
            page.snack_bar = ft.SnackBar(ft.Text("⚠️ Please select a student"), open=True)
            page.update()
            return

        final_letter, final_remark = auto_generate_final_grade(student_id)
        final_grade_letter_field.value = final_letter
        final_remark_field.value = final_remark

        record = {
            "student_id": student_id,
            "class_id": teacher_class_id,
            "academic_year": academic_year,
            "term": term,
            "conduct": conduct_field.value,
            "interest": interest_field.value,
            "final_grade_letter": final_letter,
            "final_remark": final_remark
        }

        try:
            supabase.table("student_term_remarks").upsert(
                record,
                on_conflict=["student_id", "academic_year", "term"]
            ).execute()
            page.snack_bar = ft.SnackBar(ft.Text("✅ Remarks saved successfully"), open=True)
        except Exception as err:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Error saving remarks: {err}"), open=True)

        page.update()

    selected_student.on_change = on_student_change
    load_students()

    return ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Text("📝 Student Term Remarks", size=24, weight=ft.FontWeight.BOLD),
                selected_student,
                conduct_field,
                interest_field,
                final_grade_letter_field,
                final_remark_field,
                ft.ElevatedButton("💾 Save Remarks", on_click=save_remarks),
            ]
        )
    )
