import flet as ft
from flet import Icons, Colors

# Supabase client
from utils.supabase_client import supabase

# Teacher screen imports
from screens.teacher.nursery_score_entry_screen import nursery_score_entry_screen
from screens.teacher.kg_score_entry_screen import kg_score_entry_screen
from screens.teacher.primary_score_entry_screen import primary_score_entry_screen
from screens.teacher.jhs_score_entry_screen import jhs_score_entry_screen
from screens.teacher.class_bulk_score_entry_screen import class_bulk_score_entry_screen
from screens.teacher.student_entry_review_screen import student_entry_review_screen
from screens.teacher.student_report_preview_screen import student_report_preview_screen
from screens.teacher.student_term_remarks_screen import student_term_remarks_screen
from screens.teacher.attendance_screen import attendance_screen
from screens.account_settings_screen import account_settings_screen


def teacher_dashboard_screen(page: ft.Page):
    # ✅ Get academic calendar (safe fetch)
    try:
        if not page.session.get("academic_year") or not page.session.get("term"):
            response = supabase.table("school_calendar") \
                .select("academic_year, term") \
                .eq("is_active", True) \
                .limit(1) \
                .execute()
            if response.data:
                page.session.set("academic_year", response.data[0]["academic_year"])
                page.session.set("term", response.data[0]["term"])
            else:
                page.session.set("academic_year", None)
                page.session.set("term", None)
    except Exception as e:
        print("⚠️ Error fetching academic calendar:", e)
        page.session.set("academic_year", None)
        page.session.set("term", None)
    # End calendar fetch

    page.title = "Teacher Dashboard"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = Colors.SURFACE_CONTAINER_HIGHEST
    page.padding = 0
    page.window_maximized = True

    main_column = ft.Column(expand=True)

    # 🔁 Get authenticated user from session
    user = page.session.get("user")
    user_id = user["id"] if user else None
    academic_level = page.session.get("academic_level_id")

    if not academic_level and user_id:
        try:
            profile_data = (
                supabase.table("profiles")
                .select("current_class_id")
                .eq("user_id", user_id)
                .single()
                .execute()
                .data
            )
            class_id = profile_data["current_class_id"]
            page.session.set("current_class_id", class_id)

            class_data = (
                supabase.table("classes")
                .select("academic_level_id")
                .eq("id", class_id)
                .single()
                .execute()
                .data
            )
            academic_level_id = class_data["academic_level_id"]

            level_data = (
                supabase.table("academic_levels")
                .select("level_name")
                .eq("id", academic_level_id)
                .single()
                .execute()
                .data
            )
            level_name = level_data["level_name"]
            page.session.set("academic_level_id", level_name)
            academic_level = level_name

            print("✅ Loaded Academic Level:", academic_level)

        except Exception as e:
            academic_level = None
            print("⚠️ Failed to load academic level:", e)

    def load_screen(name: str):
        user_email = page.session.get("user_email")
        screen_map = {
            "Dashboard": lambda: ft.Text("Welcome to the Teacher Dashboard", size=20),
            "Nursery Entry": lambda: nursery_score_entry_screen(page, user_email=user_email),
            "KG Entry": lambda: kg_score_entry_screen(page, user_email=user_email),
            "Primary Entry": lambda: primary_score_entry_screen(page, user_email=user_email),
            "JHS Entry": lambda: jhs_score_entry_screen(page, user_email=user_email),
            "Bulk Score Entry": lambda: class_bulk_score_entry_screen(page),
            "Term Remarks": lambda: student_term_remarks_screen(page, user_email=user_email),
            "Attendance": lambda: attendance_screen(page),
            "Entry Review": lambda: student_entry_review_screen(page),
            "Report Preview": lambda: student_report_preview_screen(page),
            "Account Settings": lambda: account_settings_screen(page),
        }

        try:
            view_fn = screen_map.get(name)
            if view_fn is None:
                return ft.Text(f"❌ Screen '{name}' not found.", color=Colors.ERROR)
            content = view_fn()
            if content is None:
                return ft.Text(f"❗ Screen '{name}' returned no content.", color=Colors.ERROR)
            return content
        except Exception as e:
            return ft.Text(f"⚠️ Error loading '{name}': {e}", color=Colors.ERROR)

    def route_change(screen: str):
        main_column.controls.clear()
        main_column.controls.append(load_screen(screen))
        page.update()

    def nav_button(label, icon, screen):
        return ft.Container(
            margin=ft.margin.only(bottom=8),
            content=ft.FilledButton(
                text=label,
                icon=icon,
                icon_color=Colors.ON_SECONDARY_CONTAINER,
                style=ft.ButtonStyle(
                    bgcolor=Colors.SECONDARY_CONTAINER,
                    color=Colors.ON_SECONDARY_CONTAINER,
                    padding=ft.padding.symmetric(vertical=12, horizontal=16),
                    shape=ft.RoundedRectangleBorder(radius=10),
                ),
                on_click=lambda _: route_change(screen),
            )
        )

    def logout_handler(e):
        page.session.clear()
        page.go("/")

    # Top Bar
    top_bar = ft.Container(
        bgcolor=Colors.SURFACE_CONTAINER_HIGHEST,
        padding=ft.padding.symmetric(vertical=12, horizontal=20),
        content=ft.Row(
            controls=[
                ft.IconButton(icon=Icons.MENU, tooltip="Menu"),
                ft.Text("Teacher Dashboard", size=22, weight="bold", expand=True),
                ft.IconButton(icon=Icons.LOGOUT, tooltip="Logout", on_click=logout_handler),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )
    )

    # Sidebar Navigation
    sidebar_buttons = [
        nav_button("Dashboard", Icons.HOME, "Dashboard")
    ]

    # 🔁 Normalize level name to lowercase
    level = academic_level.strip().lower() if academic_level else ""

    if level in ["nursery"]:
        sidebar_buttons.append(nav_button("Nursery Entry", Icons.CHILD_CARE, "Nursery Entry"))
    elif level in ["kg", "kindergarten"]:
        sidebar_buttons.append(nav_button("KG Entry", Icons.CHILD_FRIENDLY, "KG Entry"))
    elif level in ["lower primary", "upper primary"]:
        sidebar_buttons.append(nav_button("Primary Entry", Icons.BOOK, "Primary Entry"))
    elif level in ["junior high"]:
        sidebar_buttons.append(nav_button("JHS Entry", Icons.SCHOOL, "JHS Entry"))

    # Common features
    sidebar_buttons.extend([
        nav_button("Bulk Score Entry", Icons.INPUT, "Bulk Score Entry"),
        nav_button("Term Remarks", Icons.COMMENT, "Term Remarks"),
        nav_button("Attendance", Icons.EVENT, "Attendance"),
        nav_button("Entry Review", Icons.EDIT, "Entry Review"),
        nav_button("Report Preview", Icons.PREVIEW, "Report Preview"),
        nav_button("Account Settings", Icons.SETTINGS, "Account Settings"),
    ])

    sidebar = ft.Container(
        bgcolor=Colors.SECONDARY_CONTAINER,
        width=240,
        padding=20,
        content=ft.Column(
            controls=[
                ft.Text("📋 Menu", size=20, weight="bold", color=Colors.ON_SECONDARY_CONTAINER),
                ft.Text(f"Level: {academic_level}", size=12, color=Colors.ON_SECONDARY_CONTAINER),
                ft.Divider(color=Colors.ON_SECONDARY_CONTAINER),
                *sidebar_buttons
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )
    )

    main_content = ft.Container(
        expand=True,
        padding=ft.padding.all(20),
        content=main_column
    )

    # Default screen
    main_column.controls.append(load_screen("Dashboard"))

    return ft.Container(
        expand=True,
        content=ft.Column(
            expand=True,
            controls=[
                top_bar,
                ft.Row(
                    expand=True,
                    controls=[sidebar, main_content]
                ),
            ]
        )
    )
