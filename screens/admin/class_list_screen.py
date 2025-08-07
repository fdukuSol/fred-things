import flet as ft
from utils.supabase_client import supabase

def class_list_screen(page: ft.Page):
    class_dropdown = ft.Dropdown(label="Select Class", expand=True)
    view_students_btn = ft.ElevatedButton("👥 View Students", icon=ft.Icons.GROUP)
    view_subjects_btn = ft.ElevatedButton("📚 View Subjects", icon=ft.Icons.BOOK)

    display_area = ft.Column(scroll=ft.ScrollMode.ALWAYS, expand=True)
    count_text = ft.Text()

    selected_class = {"id": None, "class_name": None}

    def fetch_classes():
        try:
            res = supabase.table("classes").select("id, class_name").order("class_name").execute()
            if res.data:
                class_dropdown.options = [
                    ft.dropdown.Option(key=str(cls["id"]), text=cls["class_name"])
                    for cls in res.data
                ]
                page.update()
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to fetch classes: {e}"))
            page.snack_bar.open = True
            page.update()

    def fetch_students(class_id):
        try:
            res = (
                supabase.table("profiles")
                .select("full_name")
                .eq("current_class_id", class_id)
                .eq("role", "student")
                .order("full_name")
                .execute()
            )
            return res.data if res and res.data else []
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to fetch students: {e}"))
            page.snack_bar.open = True
            page.update()
            return []

    def fetch_subjects(class_id):
        try:
            res = (
                supabase.table("class_subjects")
                .select("subject:subjects(subject_name)")
                .eq("class_id", class_id)
                .execute()
            )
            return [item["subject"]["subject_name"] for item in res.data if item.get("subject")]
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to fetch subjects: {e}"))
            page.snack_bar.open = True
            page.update()
            return []

    def update_selected_class(e):
        selected_class["id"] = class_dropdown.value
        selected_class["class_name"] = next(
            (opt.text for opt in class_dropdown.options if opt.key == class_dropdown.value),
            None
        )
        count_text.value = ""
        display_area.controls.clear()
        page.update()

    def show_students(e):
        if not selected_class["id"]:
            return
        students = fetch_students(selected_class["id"])
        if students:
            display_area.controls = [ft.Text(f"• {s['full_name']}") for s in students]
            count_text.value = f"👥 Total Students: {len(students)}"
        else:
            display_area.controls = [ft.Text("⚠️ No students found for selected class.")]
            count_text.value = ""
        page.update()

    def show_subjects(e):
        if not selected_class["id"]:
            return
        subjects = fetch_subjects(selected_class["id"])
        if subjects:
            display_area.controls = [ft.Text(f"• {subj}") for subj in subjects]
            count_text.value = f"📚 Total Subjects: {len(subjects)}"
        else:
            display_area.controls = [ft.Text("⚠️ No subjects found or class not linked.")]
            count_text.value = ""
        page.update()

    # Set event handlers
    class_dropdown.on_change = update_selected_class
    view_students_btn.on_click = show_students
    view_subjects_btn.on_click = show_subjects

    # Load classes initially
    fetch_classes()

    return ft.Container(
        padding=20,
        expand=True,
        content=ft.Column(
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Text("📋 Class Viewer", size=24, weight=ft.FontWeight.BOLD),
                ft.Row([class_dropdown], alignment=ft.MainAxisAlignment.START),
                ft.Row([view_students_btn, view_subjects_btn], spacing=15),
                count_text,
                ft.Container(
                    content=display_area,
                    expand=True,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                    border_radius=10,
                    padding=10,
                    height=400,
                ),
            ],
        ),
    )
