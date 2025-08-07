# utils/term_selection_popup.py
import flet as ft
from db.supabase_client import supabase  # Adjust import as needed

def show_term_year_popup(page: ft.Page, on_done):
    dropdown = ft.Dropdown(label="Select Academic Term", options=[])
    status_text = ft.Text("")

    def confirm_selection(e):
        selected = dropdown.value
        if selected:
            year, term = selected.split(" || ")
            page.session.set("academic_year", year)
            page.session.set("term", term)
            dialog.open = False
            page.update()
            on_done()
        else:
            status_text.value = "❗ Please select a term."
            page.update()

    try:
        response = supabase.table("school_calendar") \
            .select("academic_year, term") \
            .eq("is_locked", False) \
            .order("academic_year", desc=True) \
            .execute()

        dropdown.options = [
            ft.dropdown.Option(f"{row['academic_year']} || {row['term']}")
            for row in response.data
        ]
    except Exception as ex:
        status_text.value = f"❌ Error loading terms: {ex}"

    dialog = ft.AlertDialog(
        modal=True,
        title=ft.Text("Select Term & Academic Year"),
        content=ft.Column([
            dropdown,
            status_text,
        ], spacing=10, tight=True),
        actions=[
            ft.TextButton("Continue", on_click=confirm_selection)
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )

    page.dialog = dialog
    dialog.open = True
    page.update()
