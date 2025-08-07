import flet as ft
from utils.supabase_client import supabase

def custom_remarks_screen(page: ft.Page):
    remark_types = ["Conduct", "Interest", "Subject Remark"]

    selected_type = ft.Dropdown(
        label="Remark Type",
        options=[ft.dropdown.Option(rt) for rt in remark_types],
        value="Conduct",
        width=300
    )

    remark_input = ft.TextField(
        label="New Remark Text",
        multiline=True,
        min_lines=2,
        max_lines=4,
        expand=True
    )

    remarks_list = ft.Column(spacing=5, scroll=ft.ScrollMode.AUTO)
    status_text = ft.Text()

    def show_snackbar(message, color=ft.Colors.GREEN):
        page.snack_bar = ft.SnackBar(
            content=ft.Text(message),
            bgcolor=color
        )
        page.snack_bar.open = True
        page.update()

    def load_remarks():
        remarks_list.controls.clear()
        status_text.value = ""

        try:
            result = (
                supabase.table("predefined_remark_options")
                .select("*")
                .eq("category", selected_type.value)
                .order("created_at", desc=False)
                .execute()
            )
            if result.data:
                for remark in result.data:
                    remark_id = remark["id"]

                    def delete_handler(e, remark_id=remark_id):
                        delete_remark(remark_id)

                    remarks_list.controls.append(
                        ft.Row(
                            controls=[
                                ft.Text(remark["option_text"], expand=True),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE,
                                    icon_color=ft.Colors.RED_600,
                                    tooltip="Delete Remark",
                                    on_click=delete_handler
                                )
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                        )
                    )
        except Exception:
            show_snackbar("Failed to load remarks.", ft.Colors.RED)

        page.update()

    def delete_remark(remark_id):
        try:
            supabase.table("predefined_remark_options").delete().eq("id", remark_id).execute()
            show_snackbar("Remark deleted successfully.")
            load_remarks()
        except Exception:
            show_snackbar("Failed to delete remark.", ft.Colors.RED)

    def add_remark(e):
        text = remark_input.value.strip()
        if not text:
            show_snackbar("Remark text cannot be empty.", ft.Colors.RED)
            return

        try:
            existing = (
                supabase.table("predefined_remark_options")
                .select("id")
                .eq("category", selected_type.value)
                .eq("option_text", text)
                .maybe_single()
                .execute()
                .data
            )

            if existing:
                show_snackbar("This remark already exists.", ft.Colors.ORANGE)
                return

            supabase.table("predefined_remark_options").insert({
                "category": selected_type.value,
                "option_text": text
            }).execute()

            show_snackbar(f"{selected_type.value} remark saved successfully.")
            remark_input.value = ""
            load_remarks()
        except Exception:
            show_snackbar("Failed to save remark.", ft.Colors.RED)

    # Set on_change after functions are defined
    selected_type.on_change = lambda e: load_remarks()

    # Load remarks initially
    load_remarks()

    return ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            expand=True,
            spacing=20,
            controls=[
                ft.Text("📝 Custom Remarks Templates", size=24, weight=ft.FontWeight.BOLD),
                selected_type,
                remark_input,
                ft.Row(
                    controls=[
                        ft.ElevatedButton("Add Remark", on_click=add_remark)
                    ],
                    alignment=ft.MainAxisAlignment.END
                ),
                ft.Divider(),
                ft.Text("Saved Remarks", size=16, weight=ft.FontWeight.W_600),
                ft.Container(content=remarks_list, padding=ft.padding.only(top=10), expand=True),
                status_text
            ]
        )
    )
