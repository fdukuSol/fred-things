# components/top_bar.py

import flet as ft
from components.account_info_row import get_account_info

def top_bar(on_logout, page: ft.Page, title="Dashboard"):
    account = get_account_info(page)

    def handle_account_settings(e):
        page.go("/account_settings")

    def handle_logout(e):
        on_logout(e)

    return ft.Container(
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        padding=ft.padding.symmetric(vertical=10, horizontal=16),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                # Left: Page Title
                ft.Text(title, size=20, weight="bold"),

                # Right: Avatar + Info + Menu
                ft.Row(
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        # Avatar with initials
                        ft.CircleAvatar(
                            content=ft.Text(account["initials"], color=ft.Colors.ON_PRIMARY),
                            color=ft.Colors.PRIMARY,
                            radius=18
                        ),
                        # Name + Email
                        ft.Column(
                            spacing=2,
                            alignment=ft.MainAxisAlignment.CENTER,
                            controls=[
                                ft.Text(account["name"], size=14, weight="bold"),
                                ft.Text(account["email"], size=12, color=ft.Colors.GREY),
                            ]
                        ),
                        # Menu button
                        ft.PopupMenuButton(
                            icon=ft.Icons.MORE_VERT,
                            items=[
                                ft.PopupMenuItem(
                                    text="Account Settings",
                                    on_click=handle_account_settings
                                ),
                                ft.PopupMenuItem(
                                    text="Logout",
                                    on_click=handle_logout
                                ),
                            ]
                        )
                    ]
                )
            ]
        )
    )
