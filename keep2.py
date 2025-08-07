import flet as ft
from utils.supabase_client import supabase


def student_term_remarks_screen(page: ft.Page, user_email: str):
    user = page.session.get("user")
    teacher_class_id = page.session.get("class_id")
    academic_year = page.session.get("academic_year") or ""
    term = page.session.get("term") or ""

    students_list = []
    current_student_index = 0

    # Refs
    student_dropdown = ft.Ref[ft.Dropdown]()
    prev_button = ft.Ref[ft.ElevatedButton]()
    next_button = ft.Ref[ft.ElevatedButton]()

    final_grade_letter_field = ft.TextField(label="Final Grade Letter", read_only=True, width=400)
    final_remark_field = ft.TextField(label="Final Remark", read_only=True, width=400)
    raw_value_field = ft.TextField(label="Score", read_only=True, width=400)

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

    def update_raw_value_label(report_format):
        if report_format == "kg":
            raw_value_field.label = "Total Exam Score"
        elif report_format == "standard":
            raw_value_field.label = "Total Score"
        elif report_format == "jhs":
            raw_value_field.label = "Aggregate"
        else:
            raw_value_field.label = "Score"

    def update_selected_student():
        if 0 <= current_student_index < len(students_list):
            student = students_list[current_student_index]
            student_dropdown.current.value = student["id"]
            student_dropdown.current.update()
            load_student_remark(student["id"])

            prev_button.current.disabled = current_student_index == 0
            next_button.current.disabled = current_student_index == len(students_list) - 1
            page.update()

    def on_next_student(e):
        nonlocal current_student_index
        if current_student_index < len(students_list) - 1:
            current_student_index += 1
            update_selected_student()

    def on_previous_student(e):
        nonlocal current_student_index
        if current_student_index > 0:
            current_student_index -= 1
            update_selected_student()

    def on_student_dropdown_change(e):
        nonlocal current_student_index
        selected_id = e.control.value
        for idx, student in enumerate(students_list):
            if student["id"] == selected_id:
                current_student_index = idx
                break
        load_student_remark(selected_id)

    nav_buttons = ft.Row([
        ft.ElevatedButton("⬅️ Previous", ref=prev_button, on_click=on_previous_student),
        ft.ElevatedButton("Next ➡️", ref=next_button, on_click=on_next_student)
    ])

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
            nonlocal students_list
            students_list = students
            student_dropdown.current.options = [
                ft.dropdown.Option(key=st["id"], text=st["full_name"]) for st in students
            ]
            if students_list:
                update_selected_student()
            page.update()
        except Exception as err:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Error loading students: {err}"), open=True)
            page.update()

    def get_student_report_format(student_id):
        try:
            profile = (
                supabase.table("profiles")
                .select("current_class_id")
                .eq("id", student_id)
                .maybe_single()
                .execute()
                .data
            )
            if not profile:
                return None, None

            class_id = profile["current_class_id"]
            class_info = (
                supabase.table("classes")
                .select("academic_level_id")
                .eq("id", class_id)
                .maybe_single()
                .execute()
                .data
            )
            if not class_info:
                return None, None

            academic_level_id = class_info["academic_level_id"]
            level_info = (
                supabase.table("academic_levels")
                .select("report_format")
                .eq("id", academic_level_id)
                .maybe_single()
                .execute()
                .data
            )
            return level_info["report_format"], academic_level_id
        except Exception as e:
            print("Error getting report format:", e)
            return None, None

    def load_student_remark(student_id):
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
            raw_value_field.value = str(remarks.get("raw_score_value", ""))

            report_format, _ = get_student_report_format(student_id)
            update_raw_value_label(report_format)
            page.update()
        except Exception as err:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Error fetching remarks: {err}"), open=True)
            page.update()

    def auto_generate_final_grade(student_id):
        try:
            report_format, academic_level_id = get_student_report_format(student_id)
            if not report_format:
                return "", "", ""

            scores = (
                supabase.table("scores")
                .select("subject_id, total_score, grade, grade_weight")
                .eq("student_id", student_id)
                .eq("academic_year", academic_year)
                .eq("term", term)
                .execute()
                .data
            )

            if not scores:
                return "", "", ""

            if report_format == "kg":
                value = sum(score.get("total_score", 0) or 0 for score in scores)

            elif report_format == "standard":
                value = sum(score.get("total_score", 0) or 0 for score in scores)

            elif report_format == "jhs":
                subject_info = (
                    supabase.table("subjects")
                    .select("id, subject_type")
                    .execute()
                    .data
                )
                subject_type_map = {s["id"]: s["subject_type"] for s in subject_info}

                graded = [
                    {"grade": int(score.get("grade")), "type": subject_type_map.get(score["subject_id"], "")}
                    for score in scores if score.get("grade")
                ]

                core_grades = sorted([s["grade"] for s in graded if s["type"] == "core"])[0:4]
                other_grades = sorted([s["grade"] for s in graded if s["type"] != "core"])[0:2]

                value = sum(core_grades + other_grades)

            else:
                return "", "", ""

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
                return "", "", value

            return grade_row["final_grade_letter"], grade_row["final_remark"], value

        except Exception as err:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Error generating final grade: {err}"), open=True)
            page.update()
            return "", "", ""

    def generate_grade_and_remark(e):
        student_id = student_dropdown.current.value
        if not student_id:
            page.snack_bar = ft.SnackBar(ft.Text("⚠️ Please select a student first."), open=True)
            page.update()
            return

        final_letter, final_remark, raw_val = auto_generate_final_grade(student_id)
        final_grade_letter_field.value = final_letter
        final_remark_field.value = final_remark
        raw_value_field.value = str(raw_val)

        report_format, _ = get_student_report_format(student_id)
        update_raw_value_label(report_format)

        page.update()

    def save_remarks(e):
        student_id = student_dropdown.current.value
        if not student_id:
            page.snack_bar = ft.SnackBar(ft.Text("⚠️ Please select a student"), open=True)
            page.update()
            return

        record = {
            "student_id": student_id,
            "class_id": teacher_class_id,
            "academic_year": academic_year,
            "term": term,
            "conduct": conduct_field.value,
            "interest": interest_field.value,
            "final_grade_letter": final_grade_letter_field.value,
            "final_remark": final_remark_field.value,
            "raw_score_value": raw_value_field.value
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

    student_dropdown_control = ft.Dropdown(
        ref=student_dropdown,
        label="Select Student",
        width=400,
        on_change=on_student_dropdown_change
    )

    # Layout container
    layout = ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Text("📝 Student Term Remarks", size=24, weight=ft.FontWeight.BOLD),
                student_dropdown_control,
                nav_buttons,
                conduct_field,
                interest_field,
                final_grade_letter_field,
                final_remark_field,
                raw_value_field,
                ft.ElevatedButton("🔧 Generate Final Grade & Remark", on_click=generate_grade_and_remark),
                ft.ElevatedButton("📏 Save Remarks", on_click=save_remarks),
            ]
        )
    )

    # Trigger student loading after layout is initialized
    page.add(layout)
    load_students()

    return layout
