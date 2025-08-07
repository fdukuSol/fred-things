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

    # Dynamic dropdowns
    def load_remark_dropdown(category):
        try:
            response = supabase.table("predefined_remark_options")\
                .select("option_text")\
                .eq("category", category)\
                .order("created_at", desc=False)\
                .execute()
            options = response.data or []
            return ft.Dropdown(
                label=category,
                options=[ft.dropdown.Option(opt["option_text"]) for opt in options],
                width=400
            ) if options else ft.TextField(label=category, width=400)
        except Exception as err:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Error loading {category} options: {err}"), open=True)
            page.update()
            return ft.TextField(label=category, width=400)

    # Input fields
    conduct_field = load_remark_dropdown("Conduct")
    interest_field = load_remark_dropdown("Interest")
    attendance_field = ft.TextField(label="End-of-Term Attendance", width=400)

    # Load a single student's remark
    def load_student_remark(student_id):
        try:
            response = supabase.table("student_term_remarks")\
                .select("*")\
                .eq("student_id", student_id)\
                .eq("academic_year", academic_year)\
                .eq("term", term)\
                .maybe_single()\
                .execute()

            remark = response.data or {}
            conduct_field.value = remark.get("conduct", "")
            interest_field.value = remark.get("interest", "")
            attendance_field.value = remark.get("attendance", "")
            page.update()
        except Exception as err:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Error fetching remarks: {err}"), open=True)
            page.update()

    # Save remarks
    def save_remarks(e):
        print("✅ Save button clicked")  # Debug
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
            "attendance": attendance_field.value,
        }

        print("🔄 Saving record:", record)  # Debug

        try:
            supabase.table("student_term_remarks")\
                .upsert(record)\
                .execute()
            page.snack_bar = ft.SnackBar(ft.Text("✅ Remarks saved successfully"), open=True)
        except Exception as err:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Error saving remarks: {err}"), open=True)
        page.update()

    # Navigation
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

    def update_selected_student():
        if 0 <= current_student_index < len(students_list):
            student = students_list[current_student_index]
            student_dropdown.current.value = student["id"]
            student_dropdown.current.update()
            load_student_remark(student["id"])
            prev_button.current.disabled = current_student_index == 0
            next_button.current.disabled = current_student_index == len(students_list) - 1
            page.update()

    def load_students():
        try:
            response = supabase.table("profiles")\
                .select("id, full_name")\
                .eq("role", "student")\
                .eq("current_class_id", teacher_class_id)\
                .order("full_name")\
                .execute()

            nonlocal students_list
            students_list = response.data or []
            student_dropdown.current.options = [
                ft.dropdown.Option(key=s["id"], text=s["full_name"]) for s in students_list
            ]
            if students_list:
                update_selected_student()
            page.update()
        except Exception as err:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Error loading students: {err}"), open=True)
            page.update()

    # Layout
    layout = ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Text("📝 Student Term Remarks", size=24, weight=ft.FontWeight.BOLD),
                ft.Dropdown(ref=student_dropdown, label="Select Student", width=400, on_change=on_student_dropdown_change),
                ft.Row([
                    ft.ElevatedButton("⬅️ Previous", ref=prev_button, on_click=on_previous_student),
                    ft.ElevatedButton("Next ➡️", ref=next_button, on_click=on_next_student)
                ]),
                conduct_field,
                interest_field,
                attendance_field,
                ft.ElevatedButton(
                    "💾 Save Remarks",
                    on_click=save_remarks
                ),
            ]
        )
    )

    page.add(layout)
    load_students()
    return layout
