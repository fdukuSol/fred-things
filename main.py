import flet as ft
from screens.login_screen import login_screen
from screens.admin.admin_dashboard_screen import admin_dashboard_screen
from screens.teacher.teacher_dashboard_screen import teacher_dashboard_screen
from screens.account_settings_screen import account_settings_screen
from utils.supabase_client import supabase

def main(page: ft.Page):
    page.title = "School Management System"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.window_width = 1000
    page.window_height = 700
    page.window_min_width = 400
    page.window_min_height = 600

    def route_change(e: ft.RouteChangeEvent):
        current_route = e.route.rstrip("/") or "/"
        print("ROUTE CHANGED TO:", current_route)
        page.views.clear()

        if current_route == "/":
            page.views.append(ft.View("/", controls=[login_screen(page)]))
        elif current_route == "/admin_dashboard":
            page.views.append(ft.View("/admin_dashboard", controls=[admin_dashboard_screen(page)]))
        elif current_route == "/teacher_dashboard":
            page.views.append(ft.View("/teacher_dashboard", controls=[teacher_dashboard_screen(page)]))
        elif current_route == "/account_settings":
            page.views.append(ft.View("/account_settings", controls=[account_settings_screen(page)]))
        else:
            page.views.append(ft.View("/", controls=[ft.Text("404 - Page not found", size=30)]))

        page.update()

    def view_pop(e: ft.ViewPopEvent):
        page.views.pop()
        top_view = page.views[-1] if page.views else None
        if top_view:
            page.go(top_view.route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop

    page.go(page.route or "/")

ft.app(target=main, view=ft.WEB_BROWSER)
