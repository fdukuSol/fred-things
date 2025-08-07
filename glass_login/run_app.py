import flet as ft 

def run_app(ui_builder):
    def main(page: ft.Page):
        page.title = "Glassmorphism Login"
        page.bgcolor = ft.Colors.TRANSPARENT
        page.window_width = 500
        page.window_height = 600
        page.vertical_alignment = "center"
        page.horizontal_alignment = "center"
        page.theme_mode = ft.ThemeMode.DARK
        page.padding = 0

        # Set full background image
        page.overlay.append(
            ft.Image(
                src="background.jpg",
                fit=ft.ImageFit.COVER,
                width=page.window_width,
                height=page.window_height,
            )
        )

        # Add the login UI
        page.add(ui_builder(page))

    ft.app(target=main, assets_dir="assets")