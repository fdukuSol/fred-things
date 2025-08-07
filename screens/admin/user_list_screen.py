import flet as ft
from utils.supabase_client import supabase

def user_list_screen(page: ft.Page):
    selected_user = {}

    name_input = ft.TextField(label="Full Name", expand=True)
    email_input = ft.TextField(label="Email", expand=True)
    role_dropdown = ft.Dropdown(label="Role", expand=True)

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

    def fetch_users():
        try:
            res = supabase.table("profiles") \
                .select("id, full_name, email, role_id") \
                .eq("is_deleted", False).execute()
            return res.data or []
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to load users: {e}"), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
            page.update()
            return []

    def fetch_roles():
        try:
            res = supabase.table("roles").select("id, role_name").execute()
            return {r['id']: r['role_name'] for r in res.data}
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to load roles: {e}"), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
            page.update()
            return {}

    def refresh_user_table():
        user_table.rows.clear()
        roles_map = fetch_roles()
        users = fetch_users()

        for user in users:
            role_name = roles_map.get(user['role_id'], "Unknown")

            actions = ft.Row(
                [
                    ft.IconButton(icon=ft.Icons.EDIT, tooltip="Edit", on_click=lambda e, u=user: open_edit_dialog(u)),
                    ft.IconButton(icon=ft.Icons.DELETE, tooltip="Delete", on_click=lambda e, uid=user['id']: delete_user(uid)),
                ]
            )

            row = ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(user['full_name'] or "-")),
                    ft.DataCell(ft.Text(user['email'] or "-")),
                    ft.DataCell(ft.Text(role_name)),
                    ft.DataCell(actions),
                ]
            )
            user_table.rows.append(row)

        page.update()

    def open_edit_dialog(user):
        roles_map = fetch_roles()
        role_dropdown.options = [ft.dropdown.Option(str(k), text=v) for k, v in roles_map.items()]

        name_input.value = user['full_name']
        email_input.value = user['email']
        selected_user['id'] = user['id']
        selected_user['email'] = user['email']
        role_dropdown.value = str(user['role_id']) if user['role_id'] else None

        edit_dialog.open = True
        page.dialog = edit_dialog
        page.update()

    def submit_edit(e):
        uid = selected_user.get('id')
        updated_email = email_input.value

        try:
            supabase.table("profiles").update({
                "full_name": name_input.value,
                "email": updated_email,
                "role_id": int(role_dropdown.value) if role_dropdown.value else None
            }).eq("id", uid).execute()

            if updated_email != selected_user.get('email'):
                try:
                    supabase.auth.admin.update_user_by_id(uid, {"email": updated_email})
                except Exception as update_err:
                    page.snack_bar = ft.SnackBar(ft.Text(f"⚠️ Profile updated, but failed to update email: {update_err}"), bgcolor=ft.Colors.ERROR)
                    page.snack_bar.open = True
            else:
                page.snack_bar = ft.SnackBar(ft.Text("✅ User updated successfully."), bgcolor=ft.Colors.GREEN)
                page.snack_bar.open = True
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Update failed: {e}"), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True

        edit_dialog.open = False
        page.update()
        refresh_user_table()

    def delete_user(uid):
        try:
            supabase.table("profiles").update({"is_deleted": True}).eq("id", uid).execute()
            page.snack_bar = ft.SnackBar(ft.Text("✅ User deleted."), bgcolor=ft.Colors.GREEN)
            page.snack_bar.open = True
            refresh_user_table()
        except Exception as e:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to delete user: {e}"), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
            page.update()

    edit_dialog = ft.AlertDialog(
        title=ft.Text("Edit User"),
        content=ft.Column([name_input, email_input, role_dropdown], tight=True),
        actions=[
            ft.TextButton("Cancel", on_click=lambda e: setattr(edit_dialog, 'open', False)),
            ft.ElevatedButton("Update", on_click=submit_edit)
        ]
    )

    refresh_user_table()

    return ft.Container(
        padding=20,
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        expand=True,
        content=ft.Column(
            expand=True,
            spacing=20,
            controls=[
                ft.Text("User List", size=24, weight=ft.FontWeight.BOLD),
                ft.Container(
                    expand=True,
                    bgcolor=ft.Colors.WHITE,
                    padding=10,
                    border_radius=10,
                    content=ft.Column(
                        expand=True,
                        controls=[
                            ft.Column(
                                expand=True,
                                scroll=ft.ScrollMode.ALWAYS,
                                controls=[
                                    ft.Row(
                                        scroll=ft.ScrollMode.ALWAYS,
                                        controls=[user_table]
                                    )
                                ]
                            )
                        ]
                    )
                )
            ]
        )
    )
