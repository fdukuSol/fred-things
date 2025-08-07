import flet as ft
from utils.supabase_client import supabase

def nursery_score_entry_screen(page: ft.Page, user_email: str):
    user = page.session.get("user")
    class_id = page.session.get("class_id")
    academic_year = page.session.get("academic_year")
    term = page.session.get("term")

    selected_student_id = ft.Ref[ft.Dropdown]()
    selected_category_id = ft.Ref[ft.Dropdown]()
    selected_skill_id = ft.Ref[ft.Dropdown]()
    score_field = ft.Ref[ft.TextField]()
    prev_button = ft.Ref[ft.ElevatedButton]()
    next_button = ft.Ref[ft.ElevatedButton]()

    student_profiles = []
    current_student_index = 0

    student_dropdown = ft.Dropdown(label="Select Student", ref=selected_student_id, width=400)
    category_dropdown = ft.Dropdown(label="Select Category", ref=selected_category_id, width=400)
    skill_dropdown = ft.Dropdown(label="Select Skill", ref=selected_skill_id, width=400)
    score_input = ft.TextField(label="Score (1-5)", ref=score_field, width=200)

    message = ft.Text("")

    def update_selected_student():
        if 0 <= current_student_index < len(student_profiles):
            student_id = student_profiles[current_student_index]["id"]
            selected_student_id.current.value = student_id

            # Disable buttons accordingly
            prev_button.current.disabled = current_student_index == 0
            next_button.current.disabled = current_student_index == len(student_profiles) - 1
            page.update()

    def on_next_student(e):
        nonlocal current_student_index
        if current_student_index < len(student_profiles) - 1:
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
        nonlocal student_profiles, current_student_index
        try:
            profile_response = (
                supabase.table("profiles")
                .select("id, current_class_id")
                .eq("user_id", user["id"])
                .eq("role", "teacher")
                .single()
                .execute()
            )

            profile_data = profile_response.data
            if not profile_data:
                message.value = "⚠️ Could not load teacher profile."
                page.update()
                return

            teacher_class_id = profile_data.get("current_class_id") or class_id
            if not teacher_class_id:
                message.value = "⚠️ No assigned class found for teacher."
                page.update()
                return

            students_response = (
                supabase.table("profiles")
                .select("id, full_name")
                .eq("current_class_id", teacher_class_id)
                .eq("role", "student")
                .order("full_name")
                .execute()
            )

            student_profiles = students_response.data or []

            if student_profiles:
                student_dropdown.options = [
                    ft.dropdown.Option(st["id"], st["full_name"]) for st in student_profiles
                ]
                current_student_index = 0
                update_selected_student()
            else:
                message.value = "⚠️ No students found in assigned class."

            page.update()

        except Exception as e:
            print("❌ Exception during load_students:", e)
            message.value = "❌ Error loading students."
            page.update()

    async def load_categories_and_skills():
        try:
            categories_response = (
                supabase.table("nursery_skill_categories")
                .select("id, name")
                .order("name")
                .execute()
            )
            if categories_response.data:
                category_dropdown.options = [
                    ft.dropdown.Option(cat["id"], cat["name"]) for cat in categories_response.data
                ]

            skills_response = (
                supabase.table("nursery_skills")
                .select("id, name")
                .order("name")
                .execute()
            )
            if skills_response.data:
                skill_dropdown.options = [
                    ft.dropdown.Option(sk["id"], sk["name"]) for sk in skills_response.data
                ]

            page.update()

        except Exception as e:
            print("❌ Exception during load_categories_and_skills:", e)
            message.value = f"❌ Error loading categories or skills."
            page.update()

    async def save_score(e):
        student_id = selected_student_id.current.value
        category_id = selected_category_id.current.value
        skill_id = selected_skill_id.current.value
        try:
            score = int(score_field.current.value)
        except:
            message.value = "❌ Invalid score. Enter a number between 1 and 5."
            page.update()
            return

        if not all([student_id, category_id, skill_id, score]):
            message.value = "❌ All fields are required."
            page.update()
            return

        try:
            existing = (
                supabase.table("nursery_skill_scores")
                .select("id")
                .match({
                    "student_id": student_id,
                    "category_id": category_id,
                    "skill_id": skill_id,
                    "academic_year": academic_year,
                    "term": term
                })
                .execute()
            )

            if existing.data:
                score_id = existing.data[0]["id"]
                supabase.table("nursery_skill_scores").update({
                    "score": score
                }).eq("id", score_id).execute()
                message.value = "✅ Score updated."
            else:
                supabase.table("nursery_skill_scores").insert({
                    "student_id": student_id,
                    "category_id": category_id,
                    "skill_id": skill_id,
                    "score": score,
                    "academic_year": academic_year,
                    "term": term
                }).execute()
                message.value = "✅ Score saved."

            page.update()

        except Exception as e:
            print("❌ Error saving score:", e)
            message.value = "❌ Error saving score."
            page.update()

    page.run_task(load_students)
    page.run_task(load_categories_and_skills)

    return ft.Container(
        padding=20,
        content=ft.Column(
            [
                ft.Text("📝 Nursery Score Entry", size=24, weight="bold"),
                ft.Row([student_dropdown]),
                nav_buttons,
                ft.Row([category_dropdown, skill_dropdown]),
                ft.Row([score_input]),
                ft.ElevatedButton("💾 Save Score", on_click=save_score),
                message
            ],
            scroll=ft.ScrollMode.AUTO
        )
    )  