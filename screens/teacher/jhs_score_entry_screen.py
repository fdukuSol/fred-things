import flet as ft
from utils.supabase_client import supabase

def jhs_score_entry_screen(page: ft.Page, user_email: str):
    user = page.session.get("user")
    class_id = page.session.get("class_id")
    academic_year = page.session.get("academic_year")
    term = page.session.get("term")

    message = ft.Text("")
    number_on_roll_text = ft.Text("", size=16, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500)

    students_list = []
    current_student_index = 0
    selected_student = ft.Ref[ft.Dropdown]()
    prev_button = ft.Ref[ft.ElevatedButton]()
    next_button = ft.Ref[ft.ElevatedButton]()
    subject_score_fields = {}
    subject_info = {}
    grading_scale = []
    initial_scores = {}

    # ✅ Declare a reusable SnackBar
    snackbar = ft.SnackBar(content=ft.Text(""), open=False)
    page.snack_bar = snackbar

    subject_controls = ft.Column(spacing=10, height=400, scroll=ft.ScrollMode.ALWAYS)
    student_dropdown = ft.Dropdown(label="Select Student", ref=selected_student, width=400)

    def update_selected_student():
        if 0 <= current_student_index < len(students_list):
            student = students_list[current_student_index]
            selected_student.current.value = student["id"]
            clear_score_fields()
            load_existing_scores(student["id"])
            prev_button.current.disabled = current_student_index == 0
            next_button.current.disabled = current_student_index == len(students_list) - 1
            page.update()

    def clear_score_fields():
        for subject_id in subject_score_fields:
            subject_score_fields[subject_id].value = ""
            subject_score_fields[subject_id].label = "Exam"
            subject_score_fields[subject_id].text_style = None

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

            exam_input = ft.TextField(
                label="Exam",
                width=100,
                keyboard_type=ft.KeyboardType.NUMBER,
                on_change=highlight_if_modified(subject_id)
            )
            subject_score_fields[subject_id] = exam_input

            subject_controls.controls.append(
                ft.Row([
                    ft.Text(subject_name, width=200),
                    exam_input
                ])
            )
        page.update()

    def highlight_if_modified(subject_id):
        def on_change(e):
            val = e.control.value.strip()
            original = initial_scores.get(subject_id, "")
            if val != str(original):
                e.control.label = "Exam ✏️"
                e.control.text_style = ft.TextStyle(color=ft.Colors.BLUE)
            else:
                e.control.label = "Exam"
                e.control.text_style = None
            page.update()
        return on_change

    def load_existing_scores(student_id):
        try:
            scores = (
                supabase.table("scores")
                .select("subject_id, exam_score")
                .eq("student_id", student_id)
                .eq("academic_year", academic_year)
                .eq("term", term)
                .execute()
                .data
            )
            initial_scores.clear()
            for s in scores:
                sid = s["subject_id"]
                exam_val = s.get("exam_score", "")
                if sid in subject_score_fields:
                    val = str(exam_val or "")
                    subject_score_fields[sid].value = val
                    subject_score_fields[sid].label = "Exam"
                    subject_score_fields[sid].text_style = None
                    initial_scores[sid] = val
            page.update()
        except Exception as e:
            print("❌ Error loading scores:", e)

    def get_student_level(student_id):
        result = (
            supabase.table("profiles")
            .select("current_class_id(academic_level_id)")
            .eq("id", student_id)
            .maybe_single()
            .execute()
        )
        return result.data["current_class_id"]["academic_level_id"] if result.data else None

    def load_grading_scale(level_id):
        nonlocal grading_scale
        result = (
            supabase.table("grading_scales")
            .select("lower_bound, upper_bound, grade, remark")
            .eq("academic_level_id", level_id)
            .order("lower_bound")
            .execute()
        )
        grading_scale = result.data or []

    def map_grade(score):
        for scale in grading_scale:
            if scale["lower_bound"] <= score < scale["upper_bound"] or (score == 100 and scale["upper_bound"] == 100):
                return scale["grade"], scale["remark"]
        return "N/A", "No remark"

    def save_scores(e):
        student_id = selected_student.current.value
        if not student_id:
            snackbar.content.value = "❗ Please select a student"
            snackbar.content.color = ft.Colors.RED
            snackbar.open = True
            page.update()
            return

        academic_level_id = get_student_level(student_id)
        if academic_level_id is None:
            snackbar.content.value = "❗ Academic level not found"
            snackbar.content.color = ft.Colors.RED
            snackbar.open = True
            page.update()
            return

        load_grading_scale(academic_level_id)

        records = []
        for subject_id in subject_info:
            try:
                exam_val = float(subject_score_fields[subject_id].value or 0)
            except ValueError:
                continue

            exam_val = min(exam_val, 100)
            grade, remark = map_grade(exam_val)

            records.append({
                "student_id": student_id,
                "subject_id": subject_id,
                "academic_year": academic_year,
                "term": term,
                "exam_score": exam_val,
                "grade": grade,
                "remark": remark,
                "academic_level_id": academic_level_id
            })

        if records:
            supabase.table("scores").upsert(records).execute()
            clear_score_fields()

            # ✅ Success message now works
            snackbar.content.value = "✅ Scores saved successfully"
            snackbar.content.color = ft.Colors.GREEN
        else:
            snackbar.content.value = "⚠️ No scores entered"
            snackbar.content.color = ft.Colors.ORANGE

        snackbar.open = True
        page.update()

    async def load_all():
        await load_students()
        if class_id:
            await load_class_subjects()

    page.run_task(load_all)

    return ft.Container(
        padding=20,
        expand=True,
        content=ft.Column(
            [
                
                ft.Text("📘 JHS Score Entry (Exam Only)", size=24, weight=ft.FontWeight.BOLD),
                ft.Row(
                    [
                        student_dropdown,
                        number_on_roll_text
                    ],
                    alignment=ft.MainAxisAlignment.START
                ),
                nav_buttons,
                ft.Row([
                    ft.Text("Subject", width=200, weight=ft.FontWeight.BOLD),
                    ft.Text("Exam Score", width=100, weight=ft.FontWeight.BOLD),
                ]),
                subject_controls,
                ft.ElevatedButton("📅 Save Scores", on_click=save_scores),
                message,
                snackbar
            ],
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
        )
    )
