import flet as ft
from utils.supabase_client import supabase

ROLES = {
    1: "Admin",
    2: "Teacher",
    3: "Student",
    "admin": "Admin",
    "teacher": "Teacher",
    "student": "Student"
}

def get_role_display_name(role_key):
    try:
        if isinstance(role_key, int) or (isinstance(role_key, str) and role_key.isdigit()):
            return ROLES.get(int(role_key), str(role_key))
        return ROLES.get(role_key, str(role_key).capitalize())
    except Exception:
        return str(role_key)

def manage_users_screen(page: ft.Page):
    email_field = ft.TextField(label="Email", width=250)
    password_field = ft.TextField(label="Password", width=200, password=True, can_reveal_password=True)
    role_dropdown = ft.Dropdown(
        label="Role",
        options=[
            ft.dropdown.Option("admin"),
            ft.dropdown.Option("teacher"),
            ft.dropdown.Option("student"),
        ],
        width=150
    )
    class_dropdown = ft.Dropdown(label="Assign Class (optional)", width=200)
    class_map = {}

    user_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Full Name", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Email", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Role", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Actions", weight=ft.FontWeight.BOLD)),
        ],
        rows=[],
        column_spacing=30,
        horizontal_margin=10,
        data_row_min_height=40,
    )

    def load_class_dropdown():
        class_dropdown.options.clear()
        class_map.clear()

        try:
            response = supabase.table("classes").select("id, class_name").order("class_name").execute()
            for cls in response.data:
                name = cls["class_name"]
                class_dropdown.options.append(ft.dropdown.Option(name))
                class_map[name.lower()] = cls["id"]
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to load classes: {e}"), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True

        page.update()

    def load_users():
        user_table.rows.clear()
        try:
            response = supabase.table("profiles").select("*").execute()
            for user in response.data:
                role_display = get_role_display_name(user.get("role_id"))

                actions = ft.Row([
                    ft.IconButton(icon=ft.Icons.EDIT, tooltip="Edit", on_click=lambda e, u=user: print(f"Edit {u['id']}")),
                    ft.IconButton(icon=ft.Icons.DELETE, tooltip="Delete", on_click=lambda e, u=user: print(f"Delete {u['id']}")),
                ], spacing=5)

                row = ft.DataRow(cells=[
                    ft.DataCell(ft.Text(user.get("full_name") or "-")),
                    ft.DataCell(ft.Text(user.get("email") or "-")),
                    ft.DataCell(ft.Text(role_display)),
                    ft.DataCell(actions),
                ])
                user_table.rows.append(row)
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to load users: {e}"), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True

        page.update()

    def create_user(e):
        email = email_field.value.strip()
        password = password_field.value.strip()
        role = role_dropdown.value
        class_name = class_dropdown.value

        if not email or not password or not role:
            page.snack_bar = ft.SnackBar(
                ft.Text("⚠️ Email, password, and role are required."),
                bgcolor=ft.Colors.ERROR
            )
            page.snack_bar.open = True
            page.update()
            return

        try:
            auth_response = supabase.auth.sign_up({"email": email, "password": password})
            user_id = auth_response.user.id if auth_response.user else None
            if not user_id:
                raise Exception("User ID not returned from sign up.")

            class_id = class_map.get(class_name.strip().lower()) if class_name else None
            role_id = {"admin": 1, "teacher": 2, "student": 3}.get(role, 3)

            profile_data = {
                "id": user_id,
                "email": email,
                "role_id": role_id,
                "current_class_id": class_id if role != "admin" else None
            }

            supabase.table("profiles").insert(profile_data).execute()

            if role == "teacher" and class_id:
                supabase.table("classes").update({"class_teacher_id": user_id}).eq("id", class_id).execute()

            page.snack_bar = ft.SnackBar(
                ft.Text("✅ User created successfully."),
                bgcolor=ft.Colors.GREEN
            )
            page.snack_bar.open = True
            load_users()

        except Exception as ex:
            page.snack_bar = ft.SnackBar(
                ft.Text(f"❌ Unexpected error: {ex}"),
                bgcolor=ft.Colors.ERROR
            )
            page.snack_bar.open = True

        page.update()

    # Initial load
    load_class_dropdown()
    load_users()

    return ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            scroll=ft.ScrollMode.ALWAYS,
            expand=True,
            spacing=20,
            controls=[
                ft.Container(
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                    border_radius=10,
                    padding=20,
                    content=ft.Column([
                        ft.Text("Create New User", style=ft.TextThemeStyle.HEADLINE_MEDIUM),
                        ft.ResponsiveRow([
                            ft.Container(content=email_field, col={"xs": 12, "md": 4}),
                            ft.Container(content=password_field, col={"xs": 12, "md": 3}),
                            ft.Container(content=role_dropdown, col={"xs": 12, "md": 2}),
                            ft.Container(content=class_dropdown, col={"xs": 12, "md": 3}),
                        ]),
                        ft.ElevatedButton("Create User", icon=ft.Icons.ADD, on_click=create_user)
                    ])
                ),
                ft.Divider(height=20),
                ft.Text("User List", style=ft.TextThemeStyle.HEADLINE_SMALL),
                ft.Container(
                    expand=True,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                    border_radius=10,
                    padding=10,
                    content=ft.Column(
                        expand=True,
                        controls=[ft.Row(scroll=ft.ScrollMode.ALWAYS, controls=[user_table])]
                    )
                )
            ]
        )
    )
