import flet as ft
from utils.supabase_client import supabase

def academic_levels_screen(page: ft.Page):
    level_name_field = ft.TextField(label="Level Name", width=300)
    report_format_dropdown = ft.Dropdown(
        label="Report Format",
        width=300,
        options=[
            ft.dropdown.Option("nursery"),
            ft.dropdown.Option("kg"),
            ft.dropdown.Option("standard"),
            ft.dropdown.Option("jhs"),
        ],
    )
    result_text = ft.Text()
    levels_column = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO)

    editing = {"status": False, "id": None}

    def clear_form():
        level_name_field.value = ""
        report_format_dropdown.value = None
        result_text.value = ""
        editing["status"] = False
        editing["id"] = None
        submit_button.text = "Add Level"
        page.update()

    def load_levels():
        levels_column.controls.clear()
        try:
            response = supabase.table("academic_levels").select("*").order("level_name").execute()
            if response.data:
                for level in response.data:
                    levels_column.controls.append(
                        ft.Row(
                            controls=[
                                ft.Text(level["level_name"], width=200),
                                ft.Text(level["report_format"], width=120),
                                ft.IconButton(icon=ft.Icons.EDIT, tooltip="Edit", on_click=lambda e, level=level: start_edit(level)),
                                ft.IconButton(icon=ft.Icons.DELETE, tooltip="Delete", icon_color=ft.Colors.RED, on_click=lambda e, id=level["id"]: delete_level(id)),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        )
                    )
        except Exception as e:
            result_text.value = f"❌ Failed to load levels: {e}"
            result_text.color = ft.Colors.ERROR
        page.update()

    def start_edit(level):
        level_name_field.value = level["level_name"]
        report_format_dropdown.value = level["report_format"]
        editing["status"] = True
        editing["id"] = level["id"]
        submit_button.text = "Update Level"
        page.update()

    def delete_level(level_id):
        try:
            supabase.table("academic_levels").delete().eq("id", level_id).execute()
            result_text.value = "✅ Level deleted successfully"
            result_text.color = ft.Colors.GREEN
            load_levels()
        except Exception as e:
            result_text.value = f"❌ Failed to delete level: {e}"
            result_text.color = ft.Colors.ERROR
        page.update()

    def add_or_update_level(e):
        level_name = level_name_field.value.strip()
        report_format = report_format_dropdown.value

        if not level_name or not report_format:
            result_text.value = "❗ Fill all fields."
            result_text.color = ft.Colors.ERROR
            page.update()
            return

        data = {
            "level_name": level_name,
            "report_format": report_format,
        }

        try:
            if editing["status"]:
                # Update mode
                supabase.table("academic_levels").update(data).eq("id", editing["id"]).execute()
                result_text.value = f"✅ {level_name} updated successfully"
            else:
                # Add new
                supabase.table("academic_levels").insert(data).execute()
                result_text.value = f"✅ {level_name} saved successfully"

            result_text.color = ft.Colors.GREEN
            clear_form()
            load_levels()
        except Exception as e:
            result_text.value = f"❌ Failed to save level: {e}"
            result_text.color = ft.Colors.ERROR

        page.update()

    submit_button = ft.ElevatedButton("Add Level", on_click=add_or_update_level)
    clear_button = ft.OutlinedButton("Clear", on_click=lambda _: clear_form())

    load_levels()

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text("🎓 Academic Levels", size=24, weight=ft.FontWeight.BOLD),
                ft.Row([level_name_field, report_format_dropdown], spacing=10),
                ft.Row([submit_button, clear_button]),
                result_text,
                ft.Divider(),
                ft.Text("📋 Existing Levels", size=18, weight=ft.FontWeight.BOLD),
                levels_column
            ],
            scroll=ft.ScrollMode.AUTO,
            spacing=20
        ),
        padding=20,
        expand=True
    )
