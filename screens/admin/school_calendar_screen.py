import flet as ft
from datetime import datetime
from db.supabase_client import supabase

def school_calendar_screen(page: ft.Page):
    year_input = ft.TextField(label="Academic Year", width=200)
    term_input = ft.Dropdown(
        label="Term",
        width=200,
        options=[
            ft.dropdown.Option("Term 1"),
            ft.dropdown.Option("Term 2"),
            ft.dropdown.Option("Term 3"),
        ],
    )
    start_date_input = ft.TextField(label="Start Date (YYYY-MM-DD)", width=200)
    end_date_input = ft.TextField(label="End Date (YYYY-MM-DD)", width=200)
    actual_times_input = ft.TextField(label="Actual Times Opened (Editable)", width=200)

    expected_times_output = ft.Text(value="", size=16)
    feedback = ft.Text("", color=ft.Colors.GREEN)
    calendar_list = ft.Column(spacing=10)
    current_edit_id = None

    def show_snackbar(message, color):
        page.snack_bar = ft.SnackBar(
            content=ft.Text(message, color=ft.Colors.WHITE),
            bgcolor=color,
        )
        page.snack_bar.open = True
        page.update()

    def calculate_expected_days():
        try:
            start = datetime.strptime(start_date_input.value, "%Y-%m-%d")
            end = datetime.strptime(end_date_input.value, "%Y-%m-%d")
            duration = (end - start).days + 1
            expected_times_output.value = f"Expected Times Opened: {duration} days"
            return duration
        except:
            expected_times_output.value = ""
            return 0

    def clear_inputs():
        nonlocal current_edit_id
        current_edit_id = None
        year_input.value = ""
        term_input.value = None
        start_date_input.value = ""
        end_date_input.value = ""
        actual_times_input.value = ""
        expected_times_output.value = ""
        feedback.value = ""
        page.update()

    def edit_entry(e, row):
        nonlocal current_edit_id
        current_edit_id = row["id"]
        year_input.value = row["academic_year"]
        term_input.value = row["term"]
        start_date_input.value = row["start_date"]
        end_date_input.value = row["end_date"]
        actual_times_input.value = str(row["actual_times_opened"] or "")
        expected_times_output.value = f"Expected Times Opened: {row['expected_times_opened']} days"
        feedback.value = "✏️ Editing entry..."
        page.update()

    def delete_entry(e, row_id):
        try:
            supabase.table("school_calendar").delete().eq("id", row_id).execute()
            show_snackbar("🗑 Entry deleted", ft.Colors.RED)
            load_calendar()
        except Exception as ex:
            show_snackbar(f"❌ Delete failed: {ex}", ft.Colors.RED)

    def save_term(e):
        nonlocal current_edit_id
        try:
            expected_days = calculate_expected_days()
            actual_days = int(actual_times_input.value) if actual_times_input.value else None

            payload = {
                "academic_year": year_input.value,
                "term": term_input.value,
                "start_date": start_date_input.value,
                "end_date": end_date_input.value,
                "expected_times_opened": expected_days,
                "actual_times_opened": actual_days,
            }

            if current_edit_id:
                supabase.table("school_calendar").update(payload).eq("id", current_edit_id).execute()
            else:
                supabase.table("school_calendar").insert(payload).execute()

            show_snackbar("✅ Saved successfully", ft.Colors.GREEN)
            clear_inputs()
            load_calendar()
        except Exception as ex:
            show_snackbar(f"❌ Error: {ex}", ft.Colors.RED)

    def format_date(date_str):
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").strftime("%b %d, %Y")
        except:
            return date_str

    def load_calendar():
        calendar_list.controls.clear()
        try:
            response = supabase.table("school_calendar").select("*") \
                .order("academic_year", desc=False).order("term").order("start_date").execute()

            if not response.data:
                calendar_list.controls.append(ft.Text("No calendar entries found."))
                page.update()
                return

            grouped = {}
            for row in response.data:
                key = f"{row['academic_year']} - {row['term']}"
                grouped.setdefault(key, []).append(row)

            for group, entries in grouped.items():
                group_column = ft.Column(spacing=5)
                group_column.controls.append(ft.Text(group, size=18, weight="bold"))

                for row in entries:
                    display_text = f"{format_date(row['start_date'])} to {format_date(row['end_date'])} • Expected: {row['expected_times_opened']} days • Actual: {row['actual_times_opened'] or '—'}"
                    group_column.controls.append(
                        ft.Card(
                            content=ft.Container(
                                content=ft.Row([
                                    ft.Icon(name=ft.Icons.CALENDAR_MONTH, color=ft.Colors.BLUE),
                                    ft.Text(display_text, size=16, expand=True),
                                    ft.IconButton(icon=ft.Icons.EDIT, tooltip="Edit", on_click=lambda e, r=row: edit_entry(e, r)),
                                    ft.IconButton(icon=ft.Icons.DELETE, tooltip="Delete", icon_color=ft.Colors.RED, on_click=lambda e, r=row['id']: delete_entry(e, r)),
                                ]),
                                padding=10,
                            ),
                            elevation=2,
                        )
                    )
                calendar_list.controls.append(group_column)
            page.update()
        except Exception as ex:
            show_snackbar(f"❌ Load failed: {ex}", ft.Colors.RED)

    # Triggers
    start_date_input.on_blur = lambda _: calculate_expected_days()
    end_date_input.on_blur = lambda _: calculate_expected_days()

    load_calendar()

    return ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            scroll=ft.ScrollMode.ALWAYS,
            spacing=20,
            controls=[
                ft.Text("📅 School Calendar", size=24, weight="bold"),
                ft.Divider(),
                ft.Card(
                    elevation=3,
                    content=ft.Container(
                        padding=20,
                        content=ft.Column([
                            ft.ResponsiveRow([
                                ft.Container(content=year_input, col={"xs": 6, "md": 3}),
                                ft.Container(content=term_input, col={"xs": 6, "md": 3}),
                                ft.Container(content=start_date_input, col={"xs": 6, "md": 3}),
                                ft.Container(content=end_date_input, col={"xs": 6, "md": 3}),
                                ft.Container(content=actual_times_input, col={"xs": 6, "md": 3}),
                            ]),
                            expected_times_output,
                            ft.Row([
                                ft.ElevatedButton("💾 Save Entry", on_click=save_term),
                                ft.ElevatedButton("🧹 Clear", on_click=lambda _: clear_inputs()),
                                feedback
                            ], spacing=20)
                        ])
                    )
                ),
                ft.Divider(),
                ft.Text("📖 Calendar Entries", size=20, weight="w600"),
                ft.Container(
                    expand=True,
                    content=ft.Row(
                        controls=[calendar_list],
                        scroll=ft.ScrollMode.ALWAYS
                    )
                )
            ]
        )
    )
