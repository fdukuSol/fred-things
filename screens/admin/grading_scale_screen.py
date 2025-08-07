import flet as ft
from utils.supabase_client import supabase


def grading_scale_screen(page: ft.Page):
    academic_level_dropdown = ft.Dropdown(
        label="Select Academic Level",
        width=300,
        options=[],
    )

    grading_entries = ft.Column(spacing=10)

    min_score_field = ft.TextField(label="lower_bound", width=150)
    max_score_field = ft.TextField(label="upper_bound", width=150)
    grade_field = ft.TextField(label="Grade", width=150)
    remark_field = ft.TextField(label="Remark", width=150)

    def load_academic_levels():
        try:
            response = supabase.table("academic_levels").select("id, level_name").execute()
            levels = response.data
            academic_level_dropdown.options = [
                ft.dropdown.Option(str(level["id"]), level["level_name"]) for level in levels
            ]
            page.update()
        except Exception as e:
            print("Error loading academic levels:", e)
            page.snack_bar = ft.SnackBar(ft.Text(f"Failed to load academic levels: {e}"))
            page.snack_bar.open = True
            page.update()

    def load_grading_data(e=None):
        grading_entries.controls.clear()
        selected_level_id = academic_level_dropdown.value
        if selected_level_id:
            try:
                response = (
                    supabase.table("grading_scales")
                    .select("*")
                    .eq("academic_level_id", selected_level_id)
                    .order("lower_bound", desc=False)
                    .execute()
                )
                grades = response.data
                for grade in grades:
                    grading_entries.controls.append(
                        ft.Row(
                            controls=[
                                ft.TextField(value=str(grade["lower_bound"]), width=100),
                                ft.TextField(value=str(grade["upper_bound"]), width=100),
                                ft.TextField(value=grade["grade"], width=100),
                                ft.TextField(value=grade["remark"], width=150),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE,
                                    icon_color=ft.Colors.RED,
                                    on_click=lambda e, id=grade["id"]: delete_grade(id),
                                ),
                            ],
                            spacing=10,
                        )
                    )
                page.update()
            except Exception as e:
                print("Error loading grading data:", e)
                page.snack_bar = ft.SnackBar(ft.Text(f"Failed to load grading data: {e}"))
                page.snack_bar.open = True
                page.update()

    def delete_grade(grade_id):
        try:
            supabase.table("grading_scales").delete().eq("id", grade_id).execute()
            load_grading_data()
        except Exception as e:
            print("Error deleting grade:", e)
            page.snack_bar = ft.SnackBar(ft.Text(f"Failed to delete grade: {e}"))
            page.snack_bar.open = True
            page.update()

    def add_grading_entry(e):
        min_score = min_score_field.value
        max_score = max_score_field.value
        grade = grade_field.value
        remark = remark_field.value
        academic_level_id = academic_level_dropdown.value

        if not (min_score and max_score and grade and remark and academic_level_id):
            page.snack_bar = ft.SnackBar(ft.Text("Please fill all fields."))
            page.snack_bar.open = True
            page.update()
            return

        try:
            data = {
                "lower_bound": int(min_score),
                "upper_bound": int(max_score),
                "grade": grade,
                "remark": remark,
                "academic_level_id": academic_level_id,
            }
            supabase.table("grading_scales").insert(data).execute()

            min_score_field.value = ""
            max_score_field.value = ""
            grade_field.value = ""
            remark_field.value = ""

            load_grading_data()
            page.update()
        except Exception as e:
            print("Error adding grade:", e)
            page.snack_bar = ft.SnackBar(ft.Text(f"Failed to add grade: {e}"))
            page.snack_bar.open = True
            page.update()

    academic_level_dropdown.on_change = load_grading_data

    # ✅ Call data loader immediately so dropdown is populated before UI renders
    load_academic_levels()

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text("📊 Grading Scale Setup", size=24, weight=ft.FontWeight.BOLD),
                academic_level_dropdown,
                ft.Divider(),
                ft.Text("➕ Add New Grade Entry", size=18),
                ft.Row(
                    controls=[min_score_field, max_score_field, grade_field, remark_field],
                    spacing=10,
                ),
                ft.ElevatedButton("Add Grade", on_click=add_grading_entry),
                ft.Divider(),
                ft.Text("📋 Existing Grading Scale", size=18),
                grading_entries,
            ],
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
        ),
        padding=20,
        expand=True,
    )
