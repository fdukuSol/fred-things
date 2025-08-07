import flet as ft
import pandas as pd
import asyncio
from utils.supabase_client import supabase

def bulk_user_upload_screen(page: ft.Page):
    status_text = ft.Text()
    pick_file_dialog = ft.FilePicker()
    page.overlay.append(pick_file_dialog)

    async def upload_users(file_path: str):
        try:
            df = pd.read_excel(file_path)

            required_columns = {"fullname", "email", "password", "role_name", "class_name"}
            if not required_columns.issubset(df.columns):
                status_text.value = f"❌ Missing columns in Excel. Required: {', '.join(required_columns)}"
                page.update()
                return

            roles = supabase.table("roles").select("id, role_name").execute().data
            classes = supabase.table("classes").select("id, class_name").execute().data
            role_map = {r["role_name"].lower(): r["id"] for r in roles}
            class_map = {c["class_name"].lower(): c["id"] for c in classes}

            success_count = 0
            fail_count = 0
            failed_entries = []
            profile_inserts = []

            for _, row in df.iterrows():
                try:
                    fullname = str(row["fullname"]).strip()
                    email = str(row["email"]).strip().lower()
                    password = str(row["password"]).strip()
                    role_name = str(row["role_name"]).strip().lower()
                    class_name = str(row["class_name"]).strip().lower()

                    role_id = role_map.get(role_name)
                    class_id = class_map.get(class_name)

                    if not role_id:
                        raise Exception(f"Role '{role_name}' not found")
                    if not class_id:
                        raise Exception(f"Class '{class_name}' not found")

                    # Signup user with delay to avoid rate limiting
                    try:
                        auth_response = supabase.auth.sign_up({"email": email, "password": password})
                        await asyncio.sleep(1.5)  # <-- Delay added here
                        user = auth_response.user
                        user_id = user.id if user else None
                    except Exception as auth_err:
                        raise Exception(f"Sign-up failed: {str(auth_err)}")

                    if user_id:
                        profile_inserts.append({
                            "user_id": user_id,
                            "full_name": fullname,
                            "email": email,
                            "role": role_name,
                            "role_id": role_id,
                            "current_class_id": class_id
                        })
                        success_count += 1
                    else:
                        raise Exception("Sign-up failed (no user returned)")

                except Exception as e:
                    fail_count += 1
                    failed_entries.append(f"{email if 'email' in locals() else '[Unknown Email]'} - {str(e)}")

            # Bulk insert profiles (in chunks)
            chunk_size = 10
            for i in range(0, len(profile_inserts), chunk_size):
                chunk = profile_inserts[i:i + chunk_size]
                try:
                    supabase.table("profiles").insert(chunk).execute()
                except Exception as insert_err:
                    for entry in chunk:
                        fail_count += 1
                        failed_entries.append(f"{entry['email']} - Insert error: {str(insert_err)}")

            result_message = f"✅ Uploaded: {success_count}, ❌ Failed: {fail_count}"
            if failed_entries:
                result_message += "\n\nFailures:\n" + "\n".join(failed_entries)
            status_text.value = result_message
            page.update()

        except Exception as e:
            status_text.value = f"❌ Error reading file: {str(e)}"
            page.update()

    def on_file_picked(e: ft.FilePickerResultEvent):
        if e.files and len(e.files) > 0:
            page.run_task(lambda: upload_users(e.files[0].path))

    pick_file_dialog.on_result = on_file_picked

    return ft.Container(
        content=ft.Column(
            [
                ft.Text("📤 Bulk User Upload (Desktop Only)", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("Excel must contain: fullname, email, password, role_name, class_name", size=16),
                ft.ElevatedButton("📁 Choose Excel File", on_click=lambda _: pick_file_dialog.pick_files(allow_multiple=False)),
                ft.Text(""),  # Spacer
                status_text,
            ],
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
        ),
        padding=20,
        expand=True,
    )
