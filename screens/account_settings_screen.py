import flet as ft
from utils.helpers import (
    update_auth_email,
    update_auth_password,
    update_profile_email
)

def account_settings_screen(page: ft.Page):
    # 🧪 MOCK USER for testing without login
    if not page.session.get("user"):
        page.session.set("user", {
            "email": "dummy@example.com",
            "id": "mock-user-id"
        })

    user = page.session.get("user")
    if not user:
        page.go("/login")
        return ft.Container()  # Prevents 'NoneType' layout crash

    user_email = user.get("email")
    user_id = user.get("id")

    email_field = ft.TextField(label="Email", value=user_email, width=400)
    password_field = ft.TextField(
        label="New Password", password=True, can_reveal_password=True, width=400
    )
    confirm_password_field = ft.TextField(
        label="Confirm Password", password=True, can_reveal_password=True, width=400
    )
    status_text = ft.Text("", color=ft.Colors.RED)

    def handle_save_changes(e):
        new_email = email_field.value.strip()
        new_password = password_field.value.strip()
        confirm_password = confirm_password_field.value.strip()

        if new_password and new_password != confirm_password:
            status_text.value = "Passwords do not match."
            status_text.color = ft.Colors.RED
        else:
            try:
                changed = False

                if new_email != user_email:
                    update_auth_email(user_id, new_email)
                    update_profile_email(user_id, new_email)
                    page.session["user"]["email"] = new_email
                    changed = True

                if new_password:
                    update_auth_password(user_id, new_password)
                    changed = True

                if changed:
                    status_text.value = "✅ Account updated successfully."
                    status_text.color = ft.Colors.GREEN
                else:
                    status_text.value = "No changes made."
                    status_text.color = ft.Colors.ORANGE

            except Exception as ex:
                status_text.value = f"❌ Error: {str(ex)}"
                status_text.color = ft.Colors.RED

        page.update()

    return ft.Container(
        expand=True,
        padding=20,
        alignment=ft.alignment.top_left,
        content=ft.Column(
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Text("👤 Account Settings", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("Update your email and password below.", size=16),
                ft.Divider(),
                email_field,
                password_field,
                confirm_password_field,
                ft.ElevatedButton("💾 Save Changes", icon=ft.Icons.SAVE, on_click=handle_save_changes),
                status_text
            ],
        )
    )
