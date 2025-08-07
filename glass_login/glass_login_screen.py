import flet as ft

def glass_login_screen(page: ft.Page):
    return ft.Container(
        width=380,
        padding=30,
        border_radius=30,
        gradient=ft.LinearGradient(
            begin=ft.alignment.top_left,
            end=ft.alignment.bottom_right,
            colors=["#ffffff10", "#ffffff05"],
        ),
        shadow=ft.BoxShadow(
            spread_radius=2,
            blur_radius=30,
            color="rgba(0, 0, 0, 0.3)",  # Fixed opacity usage
            offset=ft.Offset(0, 8),
        ),
        border=ft.border.all(1, "rgba(255, 255, 255, 0.2)"),  # Fixed opacity usage
        content=ft.Column(
            horizontal_alignment="center",
            spacing=25,
            controls=[
                ft.Text("🔐 Login", size=28, weight="bold", color="white"),
                ft.Text("Welcome to the Glass App", color=ft.Colors.GREY_300, size=14),
                ft.TextField(
                    label="Email",
                    prefix_icon=ft.Icons.EMAIL_OUTLINED,
                    bgcolor="rgba(255, 255, 255, 0.08)",  # Fixed opacity usage
                    color="white",
                    border_radius=10,
                ),
                ft.TextField(
                    label="Password",
                    prefix_icon=ft.Icons.LOCK_OUTLINE,
                    password=True,
                    can_reveal_password=True,
                    bgcolor="rgba(255, 255, 255, 0.08)",  # Fixed opacity usage
                    color="white",
                    border_radius=10,
                ),
                ft.FilledTonalButton(
                    "Log In",
                    width=200,
                    icon=ft.Icons.LOGIN,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=12),
                        padding=20,
                        bgcolor="#ffffff22",
                        overlay_color="#ffffff33"
                    )
                ),
                ft.Text("Forgot password?", size=12, color=ft.Colors.GREY_400),
            ]
        )
    )
