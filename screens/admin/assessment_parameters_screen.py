import flet as ft
from utils.supabase_client import supabase


def assessment_parameters_screen(page: ft.Page):
    level_dropdown = ft.Dropdown(label="Academic Level", width=300)
    max_class_input = ft.TextField(label="Max Class Score", width=200)
    max_exam_input = ft.TextField(label="Max Exam Score", width=200)
    class_weight_input = ft.TextField(label="Class Score Weight (%)", width=200)
    exam_weight_input = ft.TextField(label="Exam Score Weight (%)", width=200)
    status_text = ft.Text()

    level_id_to_name = {}

    def load_levels():
        try:
            result = supabase.table("academic_levels").select("id, level_name").execute()
            if result.data:
                level_dropdown.options = [
                    ft.dropdown.Option(key=l["id"], text=l["level_name"]) for l in result.data
                ]
                level_id_to_name.update({l["id"]: l["level_name"] for l in result.data})
            else:
                status_text.value = "⚠️ No academic levels found."
                status_text.color = ft.Colors.AMBER
        except Exception as e:
            status_text.value = f"❌ Failed to load levels: {e}"
            status_text.color = ft.Colors.ERROR
        page.update()

    def load_existing_values(e):
        if not level_dropdown.value:
            return
        try:
            result = (
                supabase.table("assessment_parameters")
                .select("*")
                .eq("academic_level_id", level_dropdown.value)
                .maybe_single()
                .execute()
            )

            if result and result.data:
                data = result.data
                max_class_input.value = str(data.get("max_class_score", ""))
                max_exam_input.value = str(data.get("max_exam_score", ""))
                class_weight_input.value = str(data.get("class_score_weight_percentage", ""))
                exam_weight_input.value = str(data.get("exam_score_weight_percentage", ""))
                status_text.value = ""
            else:
                max_class_input.value = ""
                max_exam_input.value = ""
                class_weight_input.value = ""
                exam_weight_input.value = ""
                status_text.value = "ℹ️ No parameters found for this level."
                status_text.color = ft.Colors.AMBER

        except Exception as e:
            status_text.value = f"❌ Failed to load parameters: {e}"
            status_text.color = ft.Colors.ERROR
        page.update()

    def save(e):
        try:
            # Validate input values
            try:
                max_class = float(max_class_input.value)
                max_exam = float(max_exam_input.value)
                class_weight = float(class_weight_input.value)
                exam_weight = float(exam_weight_input.value)
            except ValueError:
                status_text.value = "❌ Please enter valid numeric values."
                status_text.color = ft.Colors.ERROR
                page.update()
                return

            if class_weight + exam_weight != 100:
                status_text.value = "❌ Total weight must be exactly 100%."
                status_text.color = ft.Colors.RED
                page.update()
                return

            data = {
                "academic_level_id": level_dropdown.value,
                "max_class_score": max_class,
                "max_exam_score": max_exam,
                "class_score_weight_percentage": class_weight,
                "exam_score_weight_percentage": exam_weight,
            }

            level_name = level_id_to_name.get(level_dropdown.value, "Level")

            # Try to check and upsert
            result = (
                supabase.table("assessment_parameters")
                .select("id")
                .eq("academic_level_id", level_dropdown.value)
                .maybe_single()
                .execute()
            )

            if result and result.data:
                supabase.table("assessment_parameters").update(data).eq("id", result.data["id"]).execute()
                status_text.value = f"✅ Parameters for {level_name} updated successfully."
            else:
                supabase.table("assessment_parameters").insert(data).execute()
                status_text.value = f"✅ Parameters for {level_name} saved successfully."
            status_text.color = ft.Colors.GREEN

        except Exception as ex:
            status_text.value = f"❌ Unexpected error: {ex}"
            status_text.color = ft.Colors.ERROR

        page.update()

    level_dropdown.on_change = load_existing_values
    load_levels()

    return ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            controls=[
                ft.Text("⚙️ Assessment Parameters (by Academic Level)", size=20, weight="bold"),
                level_dropdown,
                ft.Row([max_class_input, max_exam_input]),
                ft.Row([class_weight_input, exam_weight_input]),
                ft.ElevatedButton("💾 Save", on_click=save),
                status_text,
            ],
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
        ),
    )
