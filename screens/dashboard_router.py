import flet as ft
from db.supabase_client import supabase
from screens.teacher_dashboard import teacher_dashboard_screen
# from screens.admin_dashboard import admin_dashboard_screen
# from screens.student_dashboard import student_dashboard_screen

def load_dashboard(page: ft.Page, user_email: str):
    page.controls.clear()
    page.controls.append(ft.ProgressRing())
    page.update()

    result = (
        supabase.table("profiles")
        .select("full_name, role")
        .eq("email", user_email)
        .single()
        .execute()
    )

    profile = result.data
    page.controls.clear()

    if not profile:
        page.controls.append(ft.Text("❌ User profile not found."))
        page.update()
        return

    role = profile["role"].strip().lower()

    if role == "teacher":
        teacher_dashboard_screen(page, profile)
    elif role == "administrator":
        # admin_dashboard_screen(page, profile)
        page.controls.append(ft.Text("🔧 Admin dashboard coming soon."))
    elif role == "student":
        # student_dashboard_screen(page, profile)
        page.controls.append(ft.Text("🎓 Student dashboard coming soon."))
    else:
        page.controls.append(ft.Text("❌ Unknown role."))

    page.update()
