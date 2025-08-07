import flet as ft
from db.supabase_client import supabase

def report_configuration_screen(page: ft.Page):
    show_final_grade = ft.Switch(label="Show Final Grade", value=False)
    show_total_score = ft.Switch(label="Show Total Exam/Raw Score", value=False)
    show_attendance = ft.Switch(label="Show Attendance", value=False)
    show_remarks = ft.Switch(label="Show Remarks (Conduct/Interest/Summary)", value=False)

    def load_settings():
        try:
            response = supabase.table("report_settings").select("*").limit(1).execute()
            if response.data:
                settings = response.data[0]
                show_final_grade.value = settings.get("show_final_grade", False)
                show_total_score.value = settings.get("show_total_score", False)
                show_attendance.value = settings.get("show_attendance", False)
                show_remarks.value = settings.get("show_remarks", False)
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to load settings: {e}"), bgcolor=ft.Colors.RED)
        page.update()

    def save_settings(e):
        settings_data = {
            "show_final_grade": show_final_grade.value,
            "show_total_score": show_total_score.value,
            "show_attendance": show_attendance.value,
            "show_remarks": show_remarks.value,
        }

        try:
            existing = supabase.table("report_settings").select("id").limit(1).execute()
            if existing.data:
                row_id = existing.data[0]["id"]
                supabase.table("report_settings").update(settings_data).eq("id", row_id).execute()
            else:
                supabase.table("report_settings").insert(settings_data).execute()

            page.snack_bar = ft.SnackBar(ft.Text("✅ Report settings saved successfully."), bgcolor=ft.Colors.GREEN)
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to save settings: {e}"), bgcolor=ft.Colors.RED)
        page.update()

    load_settings()

    return ft.Container(
        content=ft.Column(
            [
                ft.Text("🛠 Report Configuration", size=24, weight=ft.FontWeight.BOLD),
                show_final_grade,
                show_total_score,
                show_attendance,
                show_remarks,
                ft.ElevatedButton("💾 Save Settings", on_click=save_settings),
            ],
            spacing=20
        ),
        padding=20,
        expand=True,
        alignment=ft.alignment.top_left
    )
