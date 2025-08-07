import flet as ft
from utils.supabase_client import supabase

def subject_management_screen(page: ft.Page, route_change=None):
    name_input = ft.TextField(label="Subject Name", width=300)
    type_dropdown = ft.Dropdown(
        label="Subject Type",
        options=[
            ft.dropdown.Option("Core"),
            ft.dropdown.Option("Elective"),
            ft.dropdown.Option("Others"),
        ],
        width=300,
    )

    subject_list_column = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO)

    def load_subjects():
        try:
            result = supabase.table("subjects").select("*").order("subject_name").execute()
            if result.data:
                subject_list_column.controls.clear()
                for subject in result.data:
                    subject_row = ft.Row(
                        controls=[
                            ft.Text(subject["subject_name"], expand=True),
                            ft.Text(subject["subject_type"], width=100),
                            ft.IconButton(
                                icon=ft.Icons.DELETE,
                                icon_color=ft.Colors.RED_600,
                                tooltip="Delete",
                                on_click=lambda e, id=subject["id"]: delete_subject(id),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    )
                    subject_list_column.controls.append(subject_row)
                page.update()
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to load subjects: {e}"), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
            page.update()

    def add_subject(e):
        name = name_input.value.strip()
        subject_type = type_dropdown.value

        if not name or not subject_type:
            page.snack_bar = ft.SnackBar(ft.Text("❗ Please fill in both fields."), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
            page.update()
            return

        try:
            result = supabase.table("subjects").insert({
                "subject_name": name,
                "subject_type": subject_type,
            }).execute()
            page.snack_bar = ft.SnackBar(ft.Text(f"✅ {name} added successfully!"), bgcolor=ft.Colors.GREEN)
            page.snack_bar.open = True
            name_input.value = ""
            type_dropdown.value = None
            load_subjects()
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to add subject: {e}"), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
        page.update()

    def delete_subject(subject_id):
        try:
            supabase.table("subjects").delete().eq("id", subject_id).execute()
            page.snack_bar = ft.SnackBar(ft.Text("✅ Subject deleted."), bgcolor=ft.Colors.GREEN)
            page.snack_bar.open = True
            load_subjects()
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to delete subject: {e}"), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
        page.update()

    load_subjects()

    return ft.Container(
        content=ft.Column(
            [
                ft.Text("📚 Subject Management", size=24, weight=ft.FontWeight.BOLD),
                ft.Row(
                    controls=[
                        name_input,
                        type_dropdown,
                        ft.ElevatedButton("➕ Add", on_click=add_subject),
                    ],
                    spacing=10,
                ),
                ft.Divider(),
                ft.Text("📋 Existing Subjects", size=18, weight=ft.FontWeight.BOLD),
                subject_list_column,
            ],
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
        ),
        padding=20,
        expand=True,
        alignment=ft.alignment.top_left
    )
