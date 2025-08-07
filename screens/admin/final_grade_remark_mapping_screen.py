import flet as ft
from utils.supabase_client import supabase


def final_grade_remark_mapping_screen(page: ft.Page):
    academic_level_dropdown = ft.Dropdown(label="Academic Level", width=300)
    min_value = ft.TextField(label="Min Grade/Aggregate", width=120)
    max_value = ft.TextField(label="Max Grade/Aggregate", width=120)
    final_grade_letter = ft.TextField(label="Final Grade Letter", width=100)
    final_remark = ft.TextField(label="Final Remark", width=300)

    mapping_type_dropdown = ft.Dropdown(
        label="Mapping Type",
        width=300,
        options=[
            ft.dropdown.Option("aggregate"),
            ft.dropdown.Option("grand_total"),
            ft.dropdown.Option("grand_exam"),
        ],
    )

    entries_column = ft.Column(scroll=ft.ScrollMode.ALWAYS, expand=True)

    def load_levels():
        try:
            result = supabase.table("academic_levels").select("id, level_name").execute()
            if result.data:
                academic_level_dropdown.options = [
                    ft.dropdown.Option(key=row["id"], text=row["level_name"]) for row in result.data
                ]
                page.update()
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to load academic levels: {e}"), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
            page.update()

    def load_mappings(e=None):
        entries_column.controls.clear()
        if not academic_level_dropdown.value:
            return

        try:
            result = (
                supabase.table("final_grade_remark_mappings")
                .select("*")
                .eq("academic_level_id", academic_level_dropdown.value)
                .order("min_value")
                .execute()
            )
            if result.data:
                for row in result.data:
                    entries_column.controls.append(
                        ft.Row([
                            ft.Text(f"{row['min_value']} - {row['max_value']}", width=120),
                            ft.Text(row.get("final_grade_letter", ""), width=100),
                            ft.Text(row.get("mapping_type", ""), width=140),
                            ft.Text(row["final_remark"], width=300),
                            ft.IconButton(
                                icon=ft.Icons.DELETE,
                                tooltip="Delete",
                                on_click=lambda _, row_id=row["id"]: delete_mapping(row_id)
                            )
                        ])
                    )
                page.update()
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to load mappings: {e}"), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
            page.update()

    def delete_mapping(row_id):
        try:
            supabase.table("final_grade_remark_mappings").delete().eq("id", row_id).execute()
            page.snack_bar = ft.SnackBar(ft.Text("✅ Mapping deleted successfully."), bgcolor=ft.Colors.GREEN)
            page.snack_bar.open = True
            load_mappings()
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Delete failed: {e}"), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
            page.update()

    def save_mapping(e):
        if not academic_level_dropdown.value:
            page.snack_bar = ft.SnackBar(ft.Text("❌ Please select an academic level."), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
            return

        if not mapping_type_dropdown.value:
            page.snack_bar = ft.SnackBar(ft.Text("❌ Please select mapping type."), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
            return

        try:
            data = {
                "academic_level_id": academic_level_dropdown.value,
                "min_value": float(min_value.value),
                "max_value": float(max_value.value),
                "final_remark": final_remark.value.strip(),
                "final_grade_letter": final_grade_letter.value.strip(),
                "mapping_type": mapping_type_dropdown.value,
            }
        except ValueError:
            page.snack_bar = ft.SnackBar(ft.Text("❌ Min and Max must be numbers."), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
            return

        try:
            supabase.table("final_grade_remark_mappings").insert(data).execute()
            page.snack_bar = ft.SnackBar(ft.Text("✅ Mapping saved successfully."), bgcolor=ft.Colors.GREEN)
            page.snack_bar.open = True

            # Clear form
            min_value.value = ""
            max_value.value = ""
            final_remark.value = ""
            final_grade_letter.value = ""
            mapping_type_dropdown.value = None

            load_mappings()
            page.update()
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Save failed: {e}"), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
            page.update()

    load_levels()

    return ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            spacing=20,
            controls=[
                ft.Text("🏅 Final Grade → Final Remark Mapping", size=20, weight="bold"),
                academic_level_dropdown,
                ft.Row([min_value, max_value]),
                mapping_type_dropdown,
                ft.Row([final_grade_letter, final_remark]),
                ft.ElevatedButton("💾 Save Mapping", on_click=save_mapping),
                ft.Divider(),
                ft.Text("📜 Existing Mappings", weight="bold"),
                entries_column,
            ],
        )
    )
