import flet as ft 
from flet import Icons, Colors
from utils.supabase_client import supabase

def nursery_skills_admin_screen(page: ft.Page):
    category_name_field = ft.TextField(label="Category Name", width=300)
    skill_name_field = ft.TextField(label="Skill Name", width=300)
    category_dropdown = ft.Dropdown(label="Select Category", width=300)
    category_list = ft.Column()

    # Load academic levels and create mapping
    try:
        academic_levels_resp = supabase.table("academic_levels").select("id, level_name").execute()
        academic_levels = academic_levels_resp.data or []
    except Exception as e:
        academic_levels = []
        page.snack_bar = ft.SnackBar(ft.Text(f"Failed to load academic levels: {e}"), bgcolor=Colors.RED)
        page.snack_bar.open = True
        page.update()

    level_map = {l["level_name"]: l["id"] for l in academic_levels}
    academic_level_dropdown = ft.Dropdown(
        label="Academic Level",
        width=300,
        options=[ft.dropdown.Option(l["level_name"]) for l in academic_levels]
    )

    # --- Load Categories and Skills ---
    def load_categories_and_skills():
        try:
            category_resp = supabase.table("nursery_skill_categories").select("*").execute()
            categories = category_resp.data or []

            category_dropdown.options.clear()
            category_list.controls.clear()

            for cat in categories:
                cat_id = cat["id"]
                cat_name = cat["name"]
                category_dropdown.options.append(ft.dropdown.Option(cat_name))

                skill_resp = supabase.table("nursery_skills").select("*").eq("category_id", cat_id).execute()
                skills = skill_resp.data or []

                skill_controls = [
                    ft.Row([
                        ft.Text(f"• {skill['name']}", expand=True),
                        ft.IconButton(
                            icon=Icons.DELETE,
                            icon_color=Colors.RED_600,
                            tooltip="Delete skill",
                            on_click=lambda e, sid=skill["id"]: delete_skill(sid)
                        )
                    ])
                    for skill in skills
                ]

                category_list.controls.append(
                    ft.Column([
                        ft.Text(f"📂 {cat_name}", weight="bold"),
                        *skill_controls,
                        ft.Divider()
                    ])
                )
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"Error loading categories: {e}"), bgcolor=Colors.RED)
            page.snack_bar.open = True

        page.update()

    # --- Handlers ---
    def create_category(e):
        name = category_name_field.value.strip()
        selected_level_name = academic_level_dropdown.value
        level_id = level_map.get(selected_level_name)

        if not name or not level_id:
            page.snack_bar = ft.SnackBar(ft.Text("⚠️ Please enter category name and select academic level."), bgcolor=Colors.RED)
            page.snack_bar.open = True
            page.update()
            return

        try:
            supabase.table("nursery_skill_categories").insert({
                "name": name,
                "academic_level_id": level_id
            }).execute()

            page.snack_bar = ft.SnackBar(ft.Text(f"✅ Category '{name}' created successfully"), bgcolor=Colors.GREEN)
            page.snack_bar.open = True

            category_name_field.value = ""
            academic_level_dropdown.value = None
            load_categories_and_skills()
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to create category: {e}"), bgcolor=Colors.RED)
            page.snack_bar.open = True

        page.update()

    def create_skill(e):
        name = skill_name_field.value.strip()
        selected_cat_name = category_dropdown.value

        if not name or not selected_cat_name:
            page.snack_bar = ft.SnackBar(ft.Text("⚠️ Please enter skill name and select a category."), bgcolor=Colors.RED)
            page.snack_bar.open = True
            page.update()
            return

        try:
            category_resp = supabase.table("nursery_skill_categories").select("id").eq("name", selected_cat_name).execute()
            if not category_resp.data:
                raise Exception("Invalid category selected.")

            cat_id = category_resp.data[0]["id"]

            supabase.table("nursery_skills").insert({
                "name": name,
                "category_id": cat_id
            }).execute()

            page.snack_bar = ft.SnackBar(ft.Text(f"✅ Skill '{name}' added under '{selected_cat_name}'"), bgcolor=Colors.GREEN)
            page.snack_bar.open = True

            skill_name_field.value = ""
            category_dropdown.value = None
            load_categories_and_skills()
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to create skill: {e}"), bgcolor=Colors.RED)
            page.snack_bar.open = True

        page.update()

    def delete_skill(skill_id):
        try:
            supabase.table("nursery_skills").delete().eq("id", skill_id).execute()
            page.snack_bar = ft.SnackBar(ft.Text("✅ Skill deleted"), bgcolor=Colors.GREEN)
            page.snack_bar.open = True
            load_categories_and_skills()
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to delete skill: {e}"), bgcolor=Colors.RED)
            page.snack_bar.open = True
            page.update()

    # Initial load
    load_categories_and_skills()

    return ft.Container(
        padding=20,
        expand=True,
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Text("Nursery Skill Setup", size=24, weight="bold"),
                ft.Divider(),

                ft.Text("➕ Create New Category", weight="bold"),
                ft.Row([category_name_field, academic_level_dropdown]),
                ft.ElevatedButton("Create Category", on_click=create_category),

                ft.Divider(),

                ft.Text("➕ Create New Skill", weight="bold"),
                ft.Row([category_dropdown, skill_name_field]),
                ft.ElevatedButton("Create Skill", on_click=create_skill),

                ft.Divider(),

                ft.Text("📄 Existing Categories & Skills", weight="bold"),
                ft.Container(
                    height=400,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                    border_radius=10,
                    padding=10,
                    content=ft.Column(
                        controls=[category_list],
                        scroll=ft.ScrollMode.ALWAYS
                    )
                )
            ]
        )
    )
