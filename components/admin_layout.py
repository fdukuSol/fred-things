# components/admin_layout.py

import flet as ft
from components.admin_sidebar import admin_sidebar
from components.top_bar import top_bar  # Generic top bar

def admin_layout(page: ft.Page, body_content: ft.Control, route_change, title="Admin Dashboard"):
    def on_logout(_):
        page.go("/logout")

    return ft.Column(
        controls=[
            top_bar(on_logout, page, title),  # Top bar with dynamic title
            ft.Row(
                controls=[
                    admin_sidebar(route_change),  # Admin sidebar with navigation
                    ft.Container(
                        expand=True,
                        padding=ft.padding.all(20),
                        content=body_content,  # Main screen content
                    )
                ],
                expand=True
            ),
        ],
        expand=True
    )
