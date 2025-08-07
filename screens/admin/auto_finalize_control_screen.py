import flet as ft
from utils.supabase_client import supabase

def auto_finalize_control_screen(page: ft.Page):
    auto_grade_toggle = ft.Switch(label="Auto-calculate Final Grades", value=False)
    lock_after_deadline_toggle = ft.Switch(label="Lock Entry After Deadline", value=False)

    def load_settings():
        try:
            keys = ["auto_final_grade_enabled", "lock_entry_after_deadline"]
            response = supabase.table("settings").select("*").in_("key", keys).execute()

            if response.data:
                for row in response.data:
                    if row["key"] == "auto_final_grade_enabled":
                        auto_grade_toggle.value = row["value"] == "true"
                    elif row["key"] == "lock_entry_after_deadline":
                        lock_after_deadline_toggle.value = row["value"] == "true"
        except Exception as e:
            page.snack_bar = ft.SnackBar(
                content=ft.Text(f"❌ Failed to load settings: {e}"),
                bgcolor=ft.Colors.RED
            )
            page.snack_bar.open = True
        page.update()

    def save_settings(e):
        try:
            updates = [
                {"key": "auto_final_grade_enabled", "value": str(auto_grade_toggle.value).lower()},
                {"key": "lock_entry_after_deadline", "value": str(lock_after_deadline_toggle.value).lower()},
            ]

            for setting in updates:
                supabase.table("settings").upsert(setting, on_conflict="key").execute()

            page.snack_bar = ft.SnackBar(
                content=ft.Text("✅ Settings updated successfully"),
                bgcolor=ft.Colors.GREEN
            )
        except Exception as e:
            page.snack_bar = ft.SnackBar(
                content=ft.Text(f"❌ Failed to save settings: {e}"),
                bgcolor=ft.Colors.RED
            )
        page.snack_bar.open = True
        page.update()

    load_settings()

    return ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            spacing=20,
            controls=[
                ft.Text("⚙️ Finalization & Lock Settings", size=20, weight="bold"),
                auto_grade_toggle,
                lock_after_deadline_toggle,
                ft.ElevatedButton("💾 Save Settings", on_click=save_settings),
            ],
        )
    )
