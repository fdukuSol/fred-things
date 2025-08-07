import flet as ft
from utils.supabase_client import supabase

def score_deadline_screen(page: ft.Page):
    entries_column = ft.Column(scroll=ft.ScrollMode.AUTO)
    is_editing = {"status": False, "entry_id": None}

    academic_year_field = ft.TextField(label="Academic Year (e.g., 2024/2025)", width=300)
    term_field = ft.TextField(label="Term (e.g., Term 1)", width=300)
    deadline_date_field = ft.TextField(label="Deadline Date (YYYY-MM-DD)", width=300)

    def clear_form():
        academic_year_field.value = ""
        term_field.value = ""
        deadline_date_field.value = ""
        is_editing["status"] = False
        is_editing["entry_id"] = None
        submit_btn.text = "Submit"
        page.update()

    def show_error(message):
        page.snack_bar = ft.SnackBar(ft.Text(message), bgcolor=ft.Colors.RED)
        page.snack_bar.open = True
        page.update()

    def show_success(message):
        page.snack_bar = ft.SnackBar(ft.Text(message), bgcolor=ft.Colors.GREEN)
        page.snack_bar.open = True
        page.update()

    def load_deadlines():
        entries_column.controls.clear()
        try:
            result = supabase.table("score_deadlines").select("*").order("academic_year").execute()
            for entry in result.data:
                entry_row = ft.Row([
                    ft.Text(f"{entry['academic_year']} - {entry['term']} | Deadline: {entry['deadline_date']}"),
                    ft.IconButton(icon=ft.Icons.EDIT, tooltip="Edit", on_click=lambda e, entry=entry: start_edit(entry)),
                    ft.IconButton(icon=ft.Icons.DELETE, tooltip="Delete", on_click=lambda e, entry_id=entry["id"]: delete_entry(entry_id)),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                entries_column.controls.append(entry_row)
        except Exception as e:
            show_error(f"❌ Failed to load deadlines. {e}")
        page.update()

    def start_edit(entry):
        academic_year_field.value = entry["academic_year"]
        term_field.value = entry["term"]
        deadline_date_field.value = entry["deadline_date"]
        is_editing["status"] = True
        is_editing["entry_id"] = entry["id"]
        submit_btn.text = "Update"
        page.update()

    def delete_entry(entry_id):
        try:
            supabase.table("score_deadlines").delete().eq("id", entry_id).execute()
            show_success("✅ Deadline entry deleted.")
            load_deadlines()
        except Exception as e:
            show_error(f"❌ Failed to delete entry. {e}")

    def submit_or_update_entry(e):
        data = {
            "academic_year": academic_year_field.value.strip(),
            "term": term_field.value.strip(),
            "deadline_date": deadline_date_field.value.strip(),
        }

        if not all(data.values()):
            show_error("❌ All fields are required.")
            return

        try:
            if is_editing["status"]:
                supabase.table("score_deadlines").update(data).eq("id", is_editing["entry_id"]).execute()
                show_success("✅ Deadline updated successfully.")
            else:
                supabase.table("score_deadlines").insert(data).execute()
                show_success("✅ Deadline created successfully.")
            clear_form()
            load_deadlines()
        except Exception as e:
            show_error(f"❌ Failed to save deadline. {e}")

    submit_btn = ft.ElevatedButton("Submit", on_click=submit_or_update_entry)
    clear_btn = ft.OutlinedButton("Clear", on_click=lambda e: clear_form())

    load_deadlines()

    return ft.Container(
        content=ft.Column([
            ft.Text("🕒 Score Submission Deadlines", size=24, weight=ft.FontWeight.BOLD),
            ft.Row([academic_year_field, term_field], spacing=10),
            ft.Row([deadline_date_field], spacing=10),
            ft.Row([submit_btn, clear_btn], spacing=10),
            ft.Divider(),
            ft.Text("📘 Existing Deadline Entries", size=20, weight=ft.FontWeight.BOLD),
            entries_column
        ],
        spacing=20,
        scroll=ft.ScrollMode.AUTO),
        padding=20,
        expand=True,
        alignment=ft.alignment.top_left
    )
