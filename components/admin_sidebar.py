import flet as ft

def admin_sidebar(route_change: callable):
    nav_items = [
        "Dashboard",
        "Users",
        "Subjects",
        "Calendar",
        "Upload Users",
        "Grading",
        "Class List",
        "Master Sheet",
        "Remarks",
        "Logo Upload",
        "Student Report",
        "Report Config",
        "Report Settings",
        "School Info",
        "Deadlines",
        "Settings"
    ]

    selected_item = ft.Ref[ft.TextButton]()

    def on_nav_click(e):
        if selected_item.current:
            selected_item.current.style = ft.ButtonStyle(bgcolor=None)
        selected_item.current = e.control
        selected_item.current.style = ft.ButtonStyle(bgcolor=ft.Colors.BLUE_100)
        route_change(e.control.text)

    return ft.Container(
        width=220,
        bgcolor=ft.Colors.BLUE_50,
        padding=10,
        content=ft.Column(
            controls=[
                ft.Text("Admin Menu", weight=ft.FontWeight.BOLD, size=16),
                *[
                    ft.TextButton(
                        text=item,
                        on_click=on_nav_click,
                        ref=selected_item if item == "Dashboard" else None
                    )
                    for item in nav_items
                ]
            ],
            spacing=5,
            scroll=ft.ScrollMode.AUTO,
        )
    )
