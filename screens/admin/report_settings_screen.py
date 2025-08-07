import flet as ft
from db.supabase_client import supabase

def report_settings_screen(page: ft.Page):
    header_text = ft.TextField(
        label="Report Header Text", multiline=True, min_lines=2, max_lines=3, width=500
    )
    footer_text = ft.TextField(
        label="Report Footer Text", multiline=True, min_lines=2, max_lines=3, width=500
    )
    show_logo = ft.Switch(label="Show School Logo", value=True)

    record_id = None  # Stores UUID of existing settings row

    def load_data():
        nonlocal record_id
        try:
            result = supabase.table("report_settings").select("*").limit(1).execute()
            if result.data:
                info = result.data[0]
                record_id = info.get("id")
                header_text.value = info.get("header_text", "")
                footer_text.value = info.get("footer_text", "")
                show_logo.value = info.get("show_logo", True)
        except Exception as e:
            page.snack_bar = ft.SnackBar(
                content=ft.Text(f"⚠️ Failed to load settings: {e}", color=ft.Colors.WHITE),
                bgcolor=ft.Colors.RED,
            )
            page.snack_bar.open = True
        page.update()

    def save_data(e):
        data = {
            "header_text": header_text.value.strip(),
            "footer_text": footer_text.value.strip(),
            "show_logo": show_logo.value,
        }

        try:
            if record_id:
                result = supabase.table("report_settings").update(data).eq("id", record_id).execute()
            else:
                result = supabase.table("report_settings").insert(data).execute()

            page.snack_bar = ft.SnackBar(
                content=ft.Text("✅ Report settings saved", color=ft.Colors.WHITE),
                bgcolor=ft.Colors.GREEN,
            )
        except Exception as e:
            page.snack_bar = ft.SnackBar(
                content=ft.Text(f"⚠️ Failed to save settings: {e}", color=ft.Colors.WHITE),
                bgcolor=ft.Colors.RED,
            )
        page.snack_bar.open = True
        page.update()

    # Load on screen entry
    load_data()

    return ft.Container(
        content=ft.Column(
            [
                ft.Text("🖋️ Report Template Settings", size=24, weight=ft.FontWeight.BOLD),
                header_text,
                footer_text,
                show_logo,
                ft.ElevatedButton("💾 Save Settings", on_click=save_data),
            ],
            spacing=20,
            scroll=ft.ScrollMode.AUTO
        ),
        padding=20,
        expand=True,
        alignment=ft.alignment.top_left
    )
