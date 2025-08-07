import flet as ft
from utils.supabase_client import supabase

def primary_score_entry_screen(page: ft.Page, user_email: str):
    user = page.session.get("user")
    class_id = page.session.get("class_id")
    academic_year = page.session.get("academic_year")
    term = page.session.get("term")

    students_list = []
    current_student_index = 0
    grading_scale = []
    assessment_params = {}
    subject_score_fields = {}
    subject_info = {}

    selected_student = ft.Ref[ft.Dropdown]()
    prev_button = ft.Ref[ft.ElevatedButton]()
    next_button = ft.Ref[ft.ElevatedButton]()

    student_dropdown = ft.Dropdown(label="Select Student", ref=selected_student, width=400)
    number_on_roll_text = ft.Text("", size=16, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500)
    message = ft.Text("")
    subject_controls = ft.Column(spacing=10, height=400, scroll=ft.ScrollMode.ALWAYS)

    def show_error(msg):
        message.value = f"❌ {msg}"
        message.color = ft.Colors.RED
        page.update()

    def show_success(msg):
        message.value = f"✅ {msg}"
        message.color = ft.Colors.GREEN
        page.update()

    def update_selected_student():
        if 0 <= current_student_index < len(students_list):
            student = students_list[current_student_index]
            selected_student.current.value = student["id"]
            clear_all_fields()
            load_existing_scores(student["id"])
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

    nav_buttons = ft.Row([
        ft.ElevatedButton("⬅️ Previous", ref=prev_button, on_click=on_previous_student),
        ft.ElevatedButton("Next ➡️", ref=next_button, on_click=on_next_student)
    ])

    def clear_all_fields():
        for sid, fields in subject_score_fields.items():
            fields["class"].value = ""
            fields["exam"].value = ""
            fields["class"].border_color = ft.Colors.BLACK12
            fields["exam"].border_color = ft.Colors.BLACK12
            fields["class"].suffix = None
            fields["exam"].suffix = None
        page.update()

    async def load_students():
        nonlocal students_list, current_student_index, class_id

        try:
            if not class_id:
                profile_response = (
                    supabase.table("profiles")
                    .select("id, current_class_id")
                    .eq("user_id", user["id"])
                    .eq("role", "teacher")
                    .single()
                    .execute()
                )
                profile_data = profile_response.data
                class_id = profile_data.get("current_class_id")
                if not class_id:
                    message.value = "❌ Class ID not found in teacher profile."
                    page.update()
                    return
                page.session.set("class_id", class_id)

            students_response = (
                supabase.table("profiles")
                .select("id, full_name")
                .eq("current_class_id", class_id)
                .eq("role", "student")
                .order("full_name")
                .execute()
            )
            students_list = students_response.data or []

            number_on_roll_text.value = f"Number on Roll: {len(students_list)}"

            if students_list:
                student_dropdown.options = [
                    ft.dropdown.Option(st["id"], st["full_name"]) for st in students_list
                ]
                current_student_index = 0
                update_selected_student()
            else:
                message.value = "⚠️ No students found in class."
            page.update()

        except Exception as e:
            print("❌ Exception loading students:", e)
            message.value = "❌ Error loading students."
            page.update()

    async def load_class_subjects():
        try:
            response = (
                supabase.table("class_subjects")
                .select("subject_id, subjects(subject_name)")
                .eq("class_id", class_id)
                .order("subjects(subject_name)")
                .execute()
            )
            rows = response.data or []
        except Exception as e:
            message.value = f"❌ Failed to load subjects: {e}"
            page.update()
            return

        subject_score_fields.clear()
        subject_info.clear()
        subject_controls.controls.clear()

        for row in rows:
            subject_id = row["subject_id"]
            subject_name = row["subjects"]["subject_name"]
            subject_info[subject_id] = subject_name

            def make_input(label, sid, field_type):
                tf = ft.TextField(
                    label=label,
                    width=100,
                    keyboard_type=ft.KeyboardType.NUMBER,
                    border_color=ft.Colors.BLACK12
                )

                def on_change(e):
                    tf.border_color = ft.Colors.ORANGE
                    tf.suffix = "✏️"
                    page.update()

                tf.on_change = on_change
                return tf

            class_input = make_input("Class", subject_id, "class")
            exam_input = make_input("Exam", subject_id, "exam")

            subject_score_fields[subject_id] = {
                "class": class_input,
                "exam": exam_input
            }

            subject_controls.controls.append(
                ft.Row([
                    ft.Text(subject_name, width=200),
                    class_input,
                    exam_input,
                ])
            )
        page.update()

    def load_grading_scale(level_id):
        nonlocal grading_scale
        try:
            response = (
                supabase.table("grading_scales")
                .select("grade, remark, lower_bound, upper_bound")
                .eq("academic_level_id", level_id)
                .order("lower_bound")
                .execute()
            )
            grading_scale = response.data or []
        except Exception as e:
            show_error(f"Error loading grading scale: {e}")

    def load_assessment_params(level_id):
        nonlocal assessment_params
        try:
            result = (
                supabase.table("assessment_parameters")
                .select("max_exam_score, max_class_score, exam_score_weight_percentage, class_score_weight_percentage")
                .eq("academic_level_id", level_id)
                .maybe_single()
                .execute()
            )
            assessment_params = result.data or {}
        except Exception as e:
            show_error(f"Error loading assessment parameters: {e}")
            assessment_params = {}

    def calculate_weighted_total_score(class_val, exam_val):
        if not assessment_params:
            return 0
        max_class = assessment_params.get("max_class_score", 0)
        max_exam = assessment_params.get("max_exam_score", 0)
        weight_class = assessment_params.get("class_score_weight_percentage", 0)
        weight_exam = assessment_params.get("exam_score_weight_percentage", 0)

        class_val = min(class_val, max_class)
        exam_val = min(exam_val, max_exam)

        w_class = (class_val / max_class) * weight_class if max_class else 0
        w_exam = (exam_val / max_exam) * weight_exam if max_exam else 0

        return round(w_class + w_exam)

    def get_grade_and_remark(score):
        for row in grading_scale:
            if row["lower_bound"] <= score <= row["upper_bound"]:
                return row["grade"], row["remark"]
        return "N/A", "No Remark"

    def load_existing_scores(student_id):
        try:
            response = (
                supabase.table("scores")
                .select("subject_id, exam_score, class_score")
                .eq("student_id", student_id)
                .eq("academic_year", academic_year)
                .eq("term", term)
                .execute()
            )
            scores = response.data or []
            for s in scores:
                sid = s["subject_id"]
                class_val = s.get("class_score")
                exam_val = s.get("exam_score")
                if sid in subject_score_fields:
                    subject_score_fields[sid]["class"].value = str(class_val or "")
                    subject_score_fields[sid]["exam"].value = str(exam_val or "")
                    subject_score_fields[sid]["class"].border_color = ft.Colors.BLACK12
                    subject_score_fields[sid]["exam"].border_color = ft.Colors.BLACK12
                    subject_score_fields[sid]["class"].suffix = None
                    subject_score_fields[sid]["exam"].suffix = None
            page.update()
        except Exception as e:
            show_error(f"Error loading scores: {e}")

    academic_level_id = None

    def save_scores(e):
        print("Save button clicked")
        student_id = selected_student.current.value
        print(f"Selected student_id: {student_id}")
        print(f"Academic Level ID: {academic_level_id}")

        if not student_id:
            show_error("Please select a student")
            return

        if not academic_level_id:
            show_error("Academic Level ID not set.")
            return

        rows_to_save = []
        for sid, fields in subject_score_fields.items():
            print(f"Processing subject_id: {sid}")
            try:
                class_val = int(fields["class"].value or "0")
                exam_val = int(fields["exam"].value or "0")
                print(f"Class Score: {class_val}, Exam Score: {exam_val}")
            except ValueError:
                error_msg = f"Invalid input for subject: {subject_info.get(sid)}"
                print(error_msg)
                show_error(error_msg)
                return

            total = calculate_weighted_total_score(class_val, exam_val)
            grade, remark = get_grade_and_remark(total)
            print(f"Total: {total}, Grade: {grade}, Remark: {remark}")

            row = {
                "student_id": student_id,
                "subject_id": sid,
                "academic_year": academic_year,
                "term": term,
                "academic_level_id": academic_level_id,
                "class_score": class_val,
                "exam_score": exam_val,
                "total_score": total,
                "grade": grade,
                "remark": remark,
            }

            print("Row prepared:", row)
            rows_to_save.append(row)

        try:
            print("Inserting rows into scores table...")
            for row in rows_to_save:
                print(f"Inserting row: {row}")
                supabase.table("scores").insert(row).execute()
            print("All rows inserted successfully.")
            show_success("Scores saved successfully.")
        except Exception as e:
            print(f"Error during insertion: {e}")
            show_error(f"Error saving scores: {e}")

    async def load_all():
        nonlocal academic_level_id  # ✅ This line is critical
        await load_students()
        if not class_id:
            show_error("Class ID not available.")
            return

        try:
            class_data = (
                supabase.table("classes")
                .select("academic_level_id")
                .eq("id", class_id)
                .maybe_single()
                .execute()
            )
            if not class_data.data:
                show_error("Class data not found.")
                return

            academic_level_id = class_data.data["academic_level_id"]
            print(f"✅ Loaded Academic Level ID: {academic_level_id}")
            load_assessment_params(academic_level_id)
            load_grading_scale(academic_level_id)

        except Exception as e:
            show_error(f"Error loading class level: {e}")
            return

        await load_class_subjects()

    page.run_task(load_all)

    save_button = ft.ElevatedButton("📅 Save Scores", on_click=save_scores)

    return ft.Container(
        padding=20,
        expand=True,
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            spacing=20,
            controls=[
                ft.Text("📘 Primary Score Entry", size=22, weight=ft.FontWeight.BOLD),
                ft.Row([student_dropdown, number_on_roll_text]),
                nav_buttons,
                ft.Row([
                    ft.Text("Subject", width=200, weight=ft.FontWeight.BOLD),
                    ft.Text("Class", width=100, weight=ft.FontWeight.BOLD),
                    ft.Text("Exam", width=100, weight=ft.FontWeight.BOLD),
                ]),
                subject_controls,
                save_button,
                message,
            ]
        )
    )
