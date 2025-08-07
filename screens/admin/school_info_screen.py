import flet as ft
from utils.supabase_client import supabase

def school_info_screen(page: ft.Page):
    fields = {
        "school_name": ft.TextField(label="School Name", width=500),
        "motto": ft.TextField(label="Motto", width=500),
        "address": ft.TextField(label="Address", width=500),
        "phone": ft.TextField(label="Phone", width=500),
        "email": ft.TextField(label="Email", width=500),
        "website": ft.TextField(label="Website", width=500),
        "head": ft.TextField(label="Head Teacher/Principal", width=500),
    }

    record_id = None

    def load_data():
        nonlocal record_id
        try:
            response = supabase.table("school_info").select("*").limit(1).execute()
            if response.data:
                info = response.data[0]
                record_id = info["id"]
                for key in fields:
                    fields[key].value = info.get(key, "")
                page.update()
        except Exception as e:
            page.snack_bar = ft.SnackBar(
                content=ft.Text(f"❌ Error loading data: {e}", color=ft.Colors.WHITE),
                bgcolor=ft.Colors.RED,
            )
            page.snack_bar.open = True
            page.update()

    def save_data(e):
        try:
            data = {k: v.value.strip() for k, v in fields.items()}
            if record_id:
                supabase.table("school_info").update(data).eq("id", record_id).execute()
            else:
                supabase.table("school_info").insert(data).execute()

            page.snack_bar = ft.SnackBar(
                content=ft.Text("✅ School info saved successfully.", color=ft.Colors.WHITE),
                bgcolor=ft.Colors.GREEN,
            )
        except Exception as e:
            page.snack_bar = ft.SnackBar(
                content=ft.Text(f"❌ Save failed: {e}", color=ft.Colors.WHITE),
                bgcolor=ft.Colors.RED,
            )
        page.snack_bar.open = True
        page.update()

    load_data()

    return ft.Container(
        content=ft.Column(
            [
                ft.Text("🏫 School Info Settings", size=24, weight=ft.FontWeight.BOLD),
                *fields.values(),
                ft.ElevatedButton("💾 Save Changes", on_click=save_data),
            ],
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
        ),
        padding=20,
        expand=True,
        alignment=ft.alignment.top_left
    )
