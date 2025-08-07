import flet as ft
from datetime import datetime
from db.supabase_client import supabase

def school_calendar_screen(page: ft.Page, route_change):
    year_input = ft.TextField(label="Academic Year (e.g., 2024/2025)", width=200)
    term_input = ft.Dropdown(
        label="Term",
        options=[
            ft.dropdown.Option("Term 1"),
            ft.dropdown.Option("Term 2"),
            ft.dropdown.Option("Term 3"),
        ],
        width=150,
    )
    start_date_input = ft.TextField(label="Start Date (YYYY-MM-DD)", width=170)
    end_date_input = ft.TextField(label="End Date (YYYY-MM-DD)", width=170)
    total_days_input = ft.TextField(
        label="Total Days School Opened",
        width=150,
        keyboard_type=ft.KeyboardType.NUMBER
    )

    calendar_list = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)

    def load_calendar():
        calendar_list.controls.clear()
        result = supabase.table("school_calendar").select("*").order("created_at", desc=True).execute()
        for item in result.data:
            row = ft.Container(
                ft.Row([
                    ft.Text(f"{item['academic_year']} - {item['term']}", size=16, weight=ft.FontWeight.W500),
                    ft.Text(f"{item['start_date']} ➜ {item['end_date']}", size=14),
                    ft.Text(f"Days: {item['total_school_days_opened']}", size=14),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                padding=10,
                bgcolor=ft.Colors.GREY_100,
                border_radius=10
            )
            calendar_list.controls.append(row)
        page.update()

    def add_calendar(e):
        try:
            year = year_input.value.strip()
            term = term_input.value
            start_date = datetime.strptime(start_date_input.value.strip(), "%Y-%m-%d").date()
            end_date = datetime.strptime(end_date_input.value.strip(), "%Y-%m-%d").date()
            total_days = int(total_days_input.value.strip())

            if not year or not term:
                raise ValueError("All fields are required.")

            res = supabase.table("school_calendar").insert({
                "academic_year": year,
                "term": term,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "total_school_days_opened": total_days,
            }).execute()

            if res.error:
                if "duplicate key value violates" in str(res.error):
                    page.snack_bar = ft.SnackBar(ft.Text("That Academic Year + Term already exists"), bgcolor=ft.Colors.RED)
                else:
                    page.snack_bar = ft.SnackBar(ft.Text(f"Error: {res.error.message}"), bgcolor=ft.Colors.RED)
                page.snack_bar.open = True
                return

            year_input.value = ""
            term_input.value = None
            start_date_input.value = ""
            end_date_input.value = ""
            total_days_input.value = ""

            page.snack_bar = ft.SnackBar(ft.Text("Calendar added successfully!"), bgcolor=ft.Colors.GREEN)
            page.snack_bar.open = True
            load_calendar()

        except Exception as err:
            page.snack_bar = ft.SnackBar(ft.Text(f"Error: {err}"), bgcolor=ft.Colors.RED)
            page.snack_bar.open = True
            page.update()

    load_calendar()

    return ft.Column([
        ft.Text("📅 Academic Calendar Settings", size=24, weight=ft.FontWeight.BOLD),
        ft.Row([year_input, term_input, total_days_input], wrap=True, spacing=10),
        ft.Row([start_date_input, end_date_input, ft.ElevatedButton("➕ Add", on_click=add_calendar)], wrap=True, spacing=10),
        ft.Divider(),
        calendar_list
    ], spacing=20, expand=True)
