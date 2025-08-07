import flet as ft

def create_sidebar(page, on_change, destinations, leading):
    def on_resize(e):
        is_mobile = page.window_width < 600
        nav_rail.visible = not is_mobile
        nav_bar.visible = is_mobile
        page.update()

    nav_rail = ft.NavigationRail(
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        destinations=destinations,
        on_change=on_change,
        leading=leading,
        visible=False,  # Initially hidden
        expand=True
    )

    nav_bar = ft.NavigationBar(
        selected_index=0,
        destinations=destinations,
        on_change=on_change,
        visible=False  # Initially hidden
    )

    page.on_resize = on_resize
    # Initial check
    on_resize(None)

    return ft.Column(
        [
            ft.Container(content=nav_rail, expand=True),
            nav_bar
        ],
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )