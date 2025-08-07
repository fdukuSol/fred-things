import flet as ft
import uuid
import os
from utils.supabase_client import supabase

BUCKET_NAME = "logos"

def header_logo_upload_screen(page: ft.Page):
    uploaded_url = ft.Text()
    file_picker = ft.FilePicker()
    page.overlay.append(file_picker)

    def show_snack_bar(message, success=True):
        page.snack_bar = ft.SnackBar(
            ft.Text(message, color=ft.Colors.WHITE),
            bgcolor=ft.Colors.GREEN if success else ft.Colors.RED,
        )
        page.snack_bar.open = True
        page.update()

    def handle_upload_result(e: ft.FilePickerResultEvent):
        if not e.files:
            return

        file = e.files[0]
        file_path = file.path
        file_ext = os.path.splitext(file_path)[1]
        file_name = f"header-logo-{uuid.uuid4()}{file_ext}"

        try:
            with open(file_path, "rb") as f:
                file_bytes = f.read()

            # Attempt upload
            supabase.storage.from_(BUCKET_NAME).upload(
                path=file_name,
                file=file_bytes,
                file_options={"content-type": file.mime_type},
                upsert=True
            )

            public_url = supabase.storage.from_(BUCKET_NAME).get_public_url(file_name)
            uploaded_url.value = f"✅ Uploaded Successfully!\nURL: {public_url}"
            show_snack_bar("Header logo uploaded successfully.")

        except Exception as ex:
            uploaded_url.value = ""
            show_snack_bar(f"❌ Upload failed: {ex}", success=False)

        page.update()

    file_picker.on_result = handle_upload_result

    return ft.Container(
        content=ft.Column(
            [
                ft.Text("🖼️ Upload Header Logo", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("This image will appear on top of all student reports."),
                ft.ElevatedButton(
                    text="Choose Image",
                    icon=ft.Icons.UPLOAD,
                    on_click=lambda _: file_picker.pick_files(
                        allow_multiple=False,
                        allowed_extensions=["png", "jpg", "jpeg", "webp"],
                    ),
                ),
                ft.Divider(),
                uploaded_url,
            ],
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
        ),
        padding=20,
        expand=True,
    )
