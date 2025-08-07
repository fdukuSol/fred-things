import flet as ft
from flet import Icons, Colors

# Import screen functions
from screens.admin.subject_management_screen import subject_management_screen
from screens.admin.manage_users_screen import manage_users_screen
from screens.admin.school_calendar_screen import school_calendar_screen
from screens.admin.bulk_user_upload_screen import bulk_user_upload_screen
from screens.admin.grading_scale_screen import grading_scale_screen
from screens.admin.class_list_screen import class_list_screen
from screens.admin.class_master_sheet_screen import class_master_sheet_screen
from screens.admin.custom_remarks_screen import custom_remarks_screen
from screens.admin.header_logo_upload_screen import header_logo_upload_screen
from screens.admin.individual_student_report_screen import individual_student_report_screen
from screens.admin.report_configuration_screen import report_configuration_screen
from screens.admin.report_settings_screen import report_settings_screen
from screens.admin.school_info_screen import school_info_screen
from screens.admin.score_deadline_screen import score_deadline_screen
from screens.account_settings_screen import account_settings_screen
from screens.admin.academic_levels_screen import academic_levels_screen
from screens.admin.class_management_screen import class_management_screen
from screens.admin.class_subject_assignment_screen import class_subject_assignment_screen

# Phase 2 Screens
from screens.admin.final_result_settings_screen import final_result_settings_screen
from screens.admin.final_grade_remark_mapping_screen import final_grade_remark_mapping_screen
from screens.admin.view_score_entry_status_screen import view_score_entry_status_screen
from screens.admin.auto_finalize_control_screen import auto_finalize_control_screen
from screens.admin.student_report_preview_screen import student_report_preview_screen

# Newly added screens
from screens.admin.nursery_skills_admin_screen import nursery_skills_admin_screen
from screens.admin.assessment_parameters_screen import assessment_parameters_screen


def admin_dashboard_screen(page: ft.Page):
    page.title = "Admin Dashboard"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = Colors.SURFACE_CONTAINER_HIGHEST
    page.padding = 0
    page.window_maximized = True

    main_column = ft.Column(expand=True)

    def logout():
        page.session.clear()
        page.go("/")

    def load_screen(name: str):
        screen_map = {
            "Dashboard": lambda: ft.Text("Welcome to the Admin Dashboard", size=20),
            "Users": lambda: manage_users_screen(page),
            "Subjects": lambda: subject_management_screen(page),
            "Calendar": lambda: school_calendar_screen(page),
            "Upload Users": lambda: bulk_user_upload_screen(page),
            "Grading": lambda: grading_scale_screen(page),
            "Class List": lambda: class_list_screen(page),
            "Master Sheet": lambda: class_master_sheet_screen(page),
            "Remarks": lambda: custom_remarks_screen(page),
            "Logo Upload": lambda: header_logo_upload_screen(page),
            "Student Report": lambda: individual_student_report_screen(page),
            "Report Config": lambda: report_configuration_screen(page),
            "Report Settings": lambda: report_settings_screen(page),
            "School Info": lambda: school_info_screen(page),
            "Deadlines": lambda: score_deadline_screen(page),
            "Settings": lambda: account_settings_screen(page),
            "Academic Levels": lambda: academic_levels_screen(page),
            "Manage Classes": lambda: class_management_screen(page),
            "Assign Subjects": lambda: class_subject_assignment_screen(page),
            "Final Settings": lambda: final_result_settings_screen(page),
            "Final Remarks": lambda: final_grade_remark_mapping_screen(page),
            "Entry Status": lambda: view_score_entry_status_screen(page),
            "Result Locking": lambda: auto_finalize_control_screen(page),
            "Student Report Preview": lambda: student_report_preview_screen(page),
            "Nursery Skill Setup": lambda: nursery_skills_admin_screen(page),
            "Assessment Parameters": lambda: assessment_parameters_screen(page),
        }

        try:
            view_fn = screen_map.get(name)
            if view_fn is None:
                return ft.Text(f"Screen '{name}' not found", color=Colors.ERROR)

            content = view_fn()
            if content is None:
                return ft.Text(f"Screen '{name}' returned no content", color=Colors.ERROR)

            return content
        except Exception as e:
            return ft.Text(f"Error loading '{name}': {e}", color=Colors.ERROR)

    def route_change(screen: str):
        main_column.controls.clear()
        content = load_screen(screen)
        main_column.controls.append(content)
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

    # Top Bar
    top_bar = ft.Container(
        bgcolor=Colors.SURFACE_CONTAINER_HIGHEST,
        padding=ft.padding.symmetric(vertical=12, horizontal=20),
        content=ft.Row(
            controls=[
                ft.IconButton(icon=Icons.MENU, tooltip="Menu"),
                ft.Text("Admin Dashboard", size=22, weight="bold", expand=True),
                ft.IconButton(icon=Icons.LOGOUT, tooltip="Logout", on_click=lambda _: logout()),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )
    )

    # Sidebar
    sidebar = ft.Container(
        bgcolor=Colors.SECONDARY_CONTAINER,
        width=240,
        padding=20,
        content=ft.Column(
            controls=[
                ft.Text("📋 Menu", size=20, weight="bold", color=Colors.ON_SECONDARY_CONTAINER),
                ft.Divider(color=Colors.ON_SECONDARY_CONTAINER),
                nav_button("Dashboard", Icons.HOME, "Dashboard"),
                nav_button("Users", Icons.PEOPLE, "Users"),
                nav_button("Subjects", Icons.BOOK, "Subjects"),
                nav_button("Calendar", Icons.CALENDAR_MONTH, "Calendar"),
                nav_button("Upload Users", Icons.UPLOAD, "Upload Users"),
                nav_button("Grading", Icons.SCORE, "Grading"),
                nav_button("Class List", Icons.LIST, "Class List"),
                nav_button("Master Sheet", Icons.TABLE_CHART, "Master Sheet"),
                nav_button("Remarks", Icons.COMMENT, "Remarks"),
                nav_button("Logo Upload", Icons.IMAGE, "Logo Upload"),
                nav_button("Student Report", Icons.DESCRIPTION, "Student Report"),
                nav_button("Report Config", Icons.SETTINGS_APPLICATIONS, "Report Config"),
                nav_button("Report Settings", Icons.TUNE, "Report Settings"),
                nav_button("School Info", Icons.SCHOOL, "School Info"),
                nav_button("Deadlines", Icons.EVENT, "Deadlines"),
                nav_button("Settings", Icons.SETTINGS, "Settings"),
                nav_button("Academic Levels", Icons.SCHOOL, "Academic Levels"),
                nav_button("Manage Classes", Icons.CLASS_OUTLINED, "Manage Classes"),
                nav_button("Assign Subjects", Icons.LINK, "Assign Subjects"),
                nav_button("Final Settings", Icons.RULE, "Final Settings"),
                nav_button("Final Remarks", Icons.STAR, "Final Remarks"),
                nav_button("Entry Status", Icons.BAR_CHART, "Entry Status"),
                nav_button("Result Locking", Icons.LOCK, "Result Locking"),
                nav_button("Student Report Preview", Icons.PREVIEW, "Student Report Preview"),
                nav_button("Nursery Skill Setup", Icons.CHILD_CARE, "Nursery Skill Setup"),
                nav_button("Assessment Parameters", Icons.TUNE, "Assessment Parameters"),
                ft.Container(height=20),
            ],
            spacing=10,
            scroll=ft.ScrollMode.ALWAYS,
            expand=True,
        )
    )

    # Main content container
    main_content = ft.Container(
        expand=True,
        padding=ft.padding.all(20),
        content=main_column
    )

    # Load default screen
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
