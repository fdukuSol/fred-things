import flet as ft
from utils.supabase_client import supabase

def class_subject_assignment_screen(page: ft.Page):
    class_dropdown = ft.Dropdown(label="Select Class", width=300)
    subject_checkboxes = ft.Column(scroll=ft.ScrollMode.AUTO)

    def show_snackbar(message, color):
        page.snack_bar = ft.SnackBar(ft.Text(message), bgcolor=color)
        page.snack_bar.open = True
        page.update()

    def load_data():
        try:
            # Load Classes
            class_resp = supabase.table("classes").select("id, class_name").order("class_name").execute()
            class_dropdown.options = [
                ft.dropdown.Option(key=c["id"], text=c["class_name"])
                for c in class_resp.data
            ]
        except Exception as e:
            show_snackbar(f"❌ Failed to load classes: {e}", ft.Colors.RED)
            return

        try:
            # Load Subjects
            subject_resp = supabase.table("subjects").select("id, subject_name").order("subject_name").execute()
            subject_checkboxes.controls = [
                ft.Checkbox(label=s["subject_name"], data=s["id"])
                for s in subject_resp.data
            ]
        except Exception as e:
            show_snackbar(f"❌ Failed to load subjects: {e}", ft.Colors.RED)
            return

        page.update()

    def assign_subjects(e):
        class_id = class_dropdown.value
        selected_subject_ids = [cb.data for cb in subject_checkboxes.controls if cb.value]

        if not class_id or not selected_subject_ids:
            show_snackbar("⚠️ Please select a class and at least one subject.", ft.Colors.AMBER)
            return

        class_name = next((opt.text for opt in class_dropdown.options if opt.key == class_id), "Class")

        try:
            # Clear previous assignments
            supabase.table("class_subjects").delete().eq("class_id", class_id).execute()
        except Exception as e:
            show_snackbar(f"❌ Failed to clear previous subjects: {e}", ft.Colors.RED)
            return

        try:
            # Insert new assignments
            inserts = [{"class_id": class_id, "subject_id": sid} for sid in selected_subject_ids]
            supabase.table("class_subjects").insert(inserts).execute()
            show_snackbar(f"✅ {class_name} subjects assigned successfully!", ft.Colors.GREEN)
        except Exception as e:
            show_snackbar(f"❌ Failed to assign subjects: {e}", ft.Colors.RED)

    # Load data on screen init
    load_data()

    return ft.Column(
        controls=[
            ft.Text("📘 Class Subject Assignment", size=24, weight=ft.FontWeight.BOLD),
            ft.Row([class_dropdown], spacing=15),
            ft.Text("Select Subjects:"),
            ft.Container(
                content=subject_checkboxes,
                height=300,
                bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                padding=10,
                border_radius=10,
            ),
            ft.ElevatedButton(
                "💾 Assign Subjects", icon=ft.Icons.CHECK_CIRCLE, on_click=assign_subjects
            ),
        ],
        spacing=20,
        scroll=ft.ScrollMode.AUTO,
    )
