import flet as ft
from utils.supabase_client import supabase


def final_result_settings_screen(page: ft.Page):
    # Define setting keys and labels
    setting_keys = {
        "primary_final_grade_basis": "Primary Final Grade Basis",
        "jhs_final_remark_basis": "JHS Final Remark Basis",
        "allow_final_grade_override": "Allow Final Grade Override",
    }

    # Dropdown options
    primary_options = [
        ft.dropdown.Option("core_4_best_2"),
        ft.dropdown.Option("total_exam_score"),
    ]
    jhs_options = [
        ft.dropdown.Option("aggregate"),
        ft.dropdown.Option("raw_score"),
    ]
    override_options = [
        ft.dropdown.Option("true"),
        ft.dropdown.Option("false"),
    ]

    # Form fields
    primary_basis = ft.Dropdown(label=setting_keys["primary_final_grade_basis"], width=400, options=primary_options)
    jhs_basis = ft.Dropdown(label=setting_keys["jhs_final_remark_basis"], width=400, options=jhs_options)
    allow_override = ft.Dropdown(label=setting_keys["allow_final_grade_override"], width=400, options=override_options)
    result_text = ft.Text(value="", color=ft.Colors.GREEN_600)

    def clear_form():
        primary_basis.value = None
        jhs_basis.value = None
        allow_override.value = None

    # Load existing settings
    def load_settings():
        try:
            response = supabase.table("settings").select("*").in_("key", list(setting_keys.keys())).execute()
            if response.data:
                data = {row["key"]: row["value"] for row in response.data}
                primary_basis.value = data.get("primary_final_grade_basis")
                jhs_basis.value = data.get("jhs_final_remark_basis")
                allow_override.value = data.get("allow_final_grade_override")
                result_text.value = "Settings loaded successfully."
            else:
                result_text.value = "No settings found."
        except Exception as e:
            result_text.value = f"Error loading settings: {e}"
            result_text.color = ft.Colors.RED_600
        page.update()

    # Save settings
    def save_settings(e):
        updates = [
            {"key": "primary_final_grade_basis", "value": primary_basis.value},
            {"key": "jhs_final_remark_basis", "value": jhs_basis.value},
            {"key": "allow_final_grade_override", "value": allow_override.value},
        ]

        try:
            for row in updates:
                supabase.table("settings").upsert(row, on_conflict="key").execute()
            result_text.value = "✅ Final settings updated successfully."
            result_text.color = ft.Colors.GREEN_600
        except Exception as e:
            result_text.value = f"❌ Failed to update settings: {e}"
            result_text.color = ft.Colors.RED_600
        page.update()

    # Load on screen open
    load_settings()

    return ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Text("⚙️ Final Result Settings", size=20, weight="bold"),
                primary_basis,
                jhs_basis,
                allow_override,
                ft.ElevatedButton("💾 Save Settings", on_click=save_settings),
                result_text
            ],
        ),
    )
