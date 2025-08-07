import flet as ft


# final admin trial 
from screens.admin.manage_users_screen import manage_users_screen
from screens.admin.subject_management_screen import subject_management_screen
from screens.admin.school_calendar_screen import school_calendar_screen
from screens.admin.academic_levels_screen import academic_levels_screen
from screens.admin.assessment_parameters_screen import assessment_parameters_screen
from screens.admin.auto_finalize_control_screen import auto_finalize_control_screen
from screens.admin.bulk_user_upload_screen import bulk_user_upload_screen
from screens.admin.class_list_screen import class_list_screen
from screens.admin.class_management_screen import class_management_screen
from screens.admin.class_subject_assignment_screen import class_subject_assignment_screen
from screens.admin.custom_remarks_screen import custom_remarks_screen
from screens.admin.final_grade_remark_mapping_screen import final_grade_remark_mapping_screen
from screens.admin.final_result_settings_screen import final_result_settings_screen
from screens.admin.grading_scale_screen import grading_scale_screen
from screens.admin.header_logo_upload_screen import header_logo_upload_screen
from screens.admin.individual_student_report_screen import individual_student_report_screen
from screens.admin.nursery_skills_admin_screen import nursery_skills_admin_screen
from screens.admin.report_configuration_screen import report_configuration_screen
from screens.admin.report_settings_screen import report_settings_screen
from screens.admin.school_info_screen import school_info_screen
from screens.admin.score_deadline_screen import score_deadline_screen
from screens.admin.student_report_preview_screen import student_report_preview_screen
from screens.admin.user_list_screen import user_list_screen
from screens.admin.view_score_entry_status_screen import view_score_entry_status_screen
from screens.admin.class_master_sheet_screen import class_master_sheet_screen


from screens.teacher.attendance_screen import attendance_screen
from screens.account_settings_screen import account_settings_screen


def main(page: ft.Page):
    page.title = "Admin + Teacher Screen Test"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = ft.Colors.SURFACE_CONTAINER_HIGHEST
    page.padding = 0
    page.window_maximized = True

    selected = ft.Ref[ft.Text]()
    main_column = ft.Column(expand=True)

    user_email = "teacher.john@example.com"

    def route_change(screen: str):
        main_column.controls.clear()

        # Admin screen routes
        if screen == "Users":
            main_column.controls.append(manage_users_screen(page))
        elif screen == "Subjects":
            main_column.controls.append(subject_management_screen(page))
        elif screen == "Calendar":
            main_column.controls.append(school_calendar_screen(page))
        elif screen == "Levels":
            main_column.controls.append(academic_levels_screen(page))
        elif screen == "Assessment":
            main_column.controls.append(assessment_parameters_screen(page))
        elif screen == "Finalize":
            main_column.controls.append(auto_finalize_control_screen(page))
        elif screen == "Bulk User":
            main_column.controls.append(bulk_user_upload_screen(page))
        elif screen == "Class List":
            main_column.controls.append(class_list_screen(page))
        elif screen == "Manage Class":
            main_column.controls.append(class_management_screen(page))
        elif screen == "Class Subject":
            main_column.controls.append(class_subject_assignment_screen(page))
        elif screen == "Custom Remarks":
            main_column.controls.append(custom_remarks_screen(page))
        elif screen == "Final Grade":
            main_column.controls.append(final_grade_remark_mapping_screen(page))
        elif screen == "Final Results":
            main_column.controls.append(final_result_settings_screen(page))
        elif screen == "Grading Scale":
            main_column.controls.append(grading_scale_screen(page))
        elif screen == "Logo":
            main_column.controls.append(header_logo_upload_screen(page))
        elif screen == "Report":
            main_column.controls.append(individual_student_report_screen(page))
        elif screen == "Nursery":
            main_column.controls.append(nursery_skills_admin_screen(page))
        elif screen == "Report Config":
            main_column.controls.append(report_configuration_screen(page))
        elif screen == "Report Settings":
            main_column.controls.append(report_settings_screen(page))
        elif screen == "School Info":
            main_column.controls.append(school_info_screen(page))
        elif screen == "Deadline":
            main_column.controls.append(score_deadline_screen(page))
        elif screen == "Preview":
            main_column.controls.append(student_report_preview_screen(page))
        elif screen == "User List":
            main_column.controls.append(user_list_screen(page))
        elif screen == "View Score":
            main_column.controls.append(view_score_entry_status_screen(page))
        elif screen == "Class Master Sheet":
            main_column.controls.append(class_master_sheet_screen(page))

        # Teacher screen routes (for testing)
       
        elif screen == "Attendance":
            main_column.controls.append(attendance_screen(page, user_email))
       
        elif screen == "Account Settings":
            main_column.controls.append(account_settings_screen(page, user_email))
        else:
            main_column.controls.append(ft.Text(f"You selected: {screen}", ref=selected, size=20))

        page.update()

    def nav_button(label, icon, screen):
        return ft.Container(
            margin=ft.margin.only(bottom=8),
            content=ft.FilledButton(
                text=label,
                icon=icon,
                icon_color=ft.Colors.ON_SECONDARY_CONTAINER,
                style=ft.ButtonStyle(
                    bgcolor=ft.Colors.SECONDARY_CONTAINER,
                    color=ft.Colors.ON_SECONDARY_CONTAINER,
                    padding=ft.padding.symmetric(vertical=12, horizontal=16),
                    shape=ft.RoundedRectangleBorder(radius=10),
                ),
                on_click=lambda _: route_change(screen),
            )
        )

    # Top Bar
    top_bar = ft.Container(
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        padding=ft.padding.symmetric(vertical=12, horizontal=20),
        content=ft.Row(
            controls=[
                ft.IconButton(icon=ft.Icons.MENU, tooltip="Menu"),
                ft.Text("Admin + Teacher Dashboard", size=22, weight="bold", expand=True),
                ft.IconButton(icon=ft.Icons.LOGOUT, tooltip="Logout", on_click=lambda _: route_change("Logout")),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )
    )

    # Sidebar
    sidebar = ft.Container(
        bgcolor=ft.Colors.SECONDARY_CONTAINER,
        width=240,
        padding=20,
        content=ft.Column(
            controls=[
                ft.Text("📋 Menu", size=20, weight="bold", color=ft.Colors.ON_SECONDARY_CONTAINER),
                ft.Divider(color=ft.Colors.ON_SECONDARY_CONTAINER),

                # Admin Nav
                nav_button("Dashboard", ft.Icons.HOME, "Dashboard"),
                nav_button("Users", ft.Icons.PEOPLE, "Users"),
                nav_button("Subjects", ft.Icons.BOOK, "Subjects"),
                nav_button("Calendar", ft.Icons.CALENDAR_MONTH, "Calendar"),
                nav_button("Levels", ft.Icons.SCHOOL, "Levels"),
                nav_button("Assessment", ft.Icons.ASSESSMENT, "Assessment"),
                nav_button("Finalize", ft.Icons.OUTPUT, "Finalize"),

                ft.Divider(),

                # Teacher Nav (for testing)
                nav_button("Bulk User", ft.Icons.UPLOAD, "Bulk User"),
                nav_button("Class List", ft.Icons.LIST, "Class List"),
                nav_button("Manage Class", ft.Icons.MANAGE_ACCOUNTS_ROUNDED, "Manage Class"),
                nav_button("Class Subject", ft.Icons.CHECK_CIRCLE, "Class Subject"),
                nav_button("Class Master Sheet", ft.Icons.DESCRIPTION, "Class Master Sheet"),
                nav_button("Custom Remarks", ft.Icons.REVIEWS, "Custom Remarks"),
                nav_button("Final Grade", ft.Icons.GRADE, "Final Grade"),
                nav_button("Final Results", ft.Icons.SCORE, "Final Results"),
                nav_button("Grading Scale", ft.Icons.GRADE_OUTLINED, "Grading Scale"),
                nav_button("Logo", ft.Icons.BRANDING_WATERMARK_OUTLINED, "Logo"),
                nav_button("Report", ft.Icons.REPORT, "Report"),
                nav_button("Nursery", ft.Icons.CHILD_CARE, "Nursery"),
                nav_button("Report Config", ft.Icons.SETTINGS_ACCESSIBILITY, "Report Config"),
                nav_button("Report Settings", ft.Icons.SETTINGS, "Report Settings"),
                nav_button("School Info", ft.Icons.INFO, "School Info"),
                nav_button("Deadline", ft.Icons.CLOSE, "Deadline"),
                nav_button("Preview", ft.Icons.PREVIEW, "Preview"),
                nav_button("User List", ft.Icons.LIST_OUTLINED, "User List"),
                nav_button("View Score", ft.Icons.VIEW_AGENDA_OUTLINED, "View Score"),
                nav_button("Account Settings", ft.Icons.SETTINGS, "Account Settings"),

                ft.Divider(),
                nav_button("Logout", ft.Icons.LOGOUT, "Logout"),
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
        content=main_column,
    )

    # Default screen
    main_column.controls.append(ft.Text(ref=selected, value="You selected: Dashboard", size=20))

    # Final layout
    page.add(
        ft.Column(
            controls=[
                top_bar,
                ft.Row(controls=[sidebar, main_content], expand=True),
            ],
            expand=True
        )
    )

ft.app(target=main)
