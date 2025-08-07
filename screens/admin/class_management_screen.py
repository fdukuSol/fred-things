import flet as ft
from utils.supabase_client import supabase

def class_management_screen(page: ft.Page):
    class_name_field = ft.TextField(label="Class Name", width=250)
    level_dropdown = ft.Dropdown(label="Academic Level", width=250)
    year_field = ft.TextField(label="Year in Level (e.g., 1)", width=150, keyboard_type=ft.KeyboardType.NUMBER)
    result_text = ft.Text()
    class_column = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO)

    editing = {"status": False, "class_id": None}

    def load_levels():
        level_dropdown.options.clear()
        try:
            result = supabase.table("academic_levels").select("id, level_name").order("level_name").execute()
            for level in result.data:
                level_dropdown.options.append(
                    ft.dropdown.Option(key=level["id"], text=level["level_name"])
                )
        except Exception as err:
            result_text.value = f"❌ Failed to load levels: {err}"
            result_text.color = ft.Colors.RED
        page.update()

    def load_classes():
        class_column.controls.clear()
        try:
            class_result = supabase.table("classes").select("*").order("class_name").execute()
            level_result = supabase.table("academic_levels").select("id, level_name").execute()

            level_map = {lvl["id"]: lvl["level_name"] for lvl in level_result.data}

            for c in class_result.data:
                class_row = ft.Row(
                    controls=[
                        ft.Text(c["class_name"], width=160),
                        ft.Text(level_map.get(c["academic_level_id"], "Unknown"), width=140),
                        ft.Text(str(c.get("year_in_level") or ""), width=100),
                        ft.IconButton(icon=ft.Icons.EDIT, tooltip="Edit", on_click=lambda e, c=c: start_edit(c)),
                        ft.IconButton(icon=ft.Icons.DELETE, icon_color=ft.Colors.RED, tooltip="Delete", on_click=lambda e, id=c["id"]: delete_class(id))
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                )
                class_column.controls.append(class_row)

        except Exception as err:
            result_text.value = f"❌ Failed to load classes: {err}"
            result_text.color = ft.Colors.RED
        page.update()

    def start_edit(c):
        class_name_field.value = c["class_name"]
        level_dropdown.value = c["academic_level_id"]
        year_field.value = str(c.get("year_in_level") or "")
        editing["status"] = True
        editing["class_id"] = c["id"]
        submit_button.text = "Update Class"
        page.update()

    def delete_class(class_id):
        try:
            supabase.table("classes").delete().eq("id", class_id).execute()
            result_text.value = "✅ Class deleted successfully."
            result_text.color = ft.Colors.GREEN
            load_classes()
        except Exception as err:
            result_text.value = f"❌ Failed to delete class: {err}"
            result_text.color = ft.Colors.RED
        page.update()

    def clear_form():
        class_name_field.value = ""
        level_dropdown.value = None
        year_field.value = ""
        editing["status"] = False
        editing["class_id"] = None
        submit_button.text = "Add Class"
        result_text.value = ""
        page.update()

    def submit_class(e):
        name = class_name_field.value.strip()
        level_id = level_dropdown.value
        year_in_level = year_field.value.strip()

        if not name or not level_id or not year_in_level:
            result_text.value = "❗ All fields are required."
            result_text.color = ft.Colors.RED
            page.update()
            return

        try:
            year_value = int(year_in_level)
        except ValueError:
            result_text.value = "❌ Year in Level must be a number."
            result_text.color = ft.Colors.RED
            page.update()
            return

        data = {
            "class_name": name,
            "academic_level_id": level_id,
            "year_in_level": year_value
        }

        try:
            if editing["status"]:
                supabase.table("classes").update(data).eq("id", editing["class_id"]).execute()
                result_text.value = f"✅ {name} updated successfully."
            else:
                supabase.table("classes").insert(data).execute()
                result_text.value = f"✅ {name} added successfully."

            result_text.color = ft.Colors.GREEN
            clear_form()
            load_classes()

        except Exception as err:
            result_text.value = f"❌ Failed to save class: {err}"
            result_text.color = ft.Colors.RED

        page.update()

    submit_button = ft.ElevatedButton("Add Class", on_click=submit_class)
    clear_button = ft.OutlinedButton("Clear", on_click=lambda _: clear_form())

    # Initial load
    load_levels()
    load_classes()

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text("🏫 Class Management", size=24, weight=ft.FontWeight.BOLD),
                ft.Row([class_name_field, level_dropdown, year_field], spacing=10),
                ft.Row([submit_button, clear_button]),
                result_text,
                ft.Divider(),
                ft.Text("📋 Existing Classes", size=18, weight=ft.FontWeight.BOLD),
                class_column
            ],
            spacing=20,
            scroll=ft.ScrollMode.AUTO
        ),
        padding=20,
        expand=True
    )
