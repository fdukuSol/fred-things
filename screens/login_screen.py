import flet as ft
from utils.supabase_client import supabase  # ✅ Use correct client
from flet import Page
from typing import Optional


def get_current_academic_year_and_term() -> tuple[Optional[str], Optional[str]]:
    try:
        response = (
            supabase
            .from_("school_calendar")
            .select("academic_year, term")
            .eq("is_current", True)
            .single()
            .execute()
        )
        if response.data:
            return response.data["academic_year"], response.data["term"]
    except Exception as e:
        print("Error fetching academic year and term:", e)
    return None, None


def login_screen(page: Page):
    def try_login(e):
        email = email_input.value.strip()
        password = password_input.value.strip()

        if not email or not password:
            status_text.value = "Please enter both email and password"
            page.update()
            return

        try:
            auth_response = supabase.auth.sign_in_with_password({
                "email": email,
                "password": password
            })

            if auth_response.user:
                user = auth_response.user
                session_user = {
                    "email": user.email,
                    "id": user.id
                }
                page.session.set("user", session_user)

                # Get user profile
                response = (
                    supabase
                    .from_("profiles")
                    .select("*")
                    .eq("user_id", user.id)
                    .single()
                    .execute()
                )
                profile = response.data

                if profile:
                    role = profile.get("role")
                    page.session.set("role", role)
                    page.session.set("class_id", profile.get("class_id"))

                    # ✅ Get academic year and term from calendar
                    academic_year, term = get_current_academic_year_and_term()
                    if academic_year and term:
                        page.session.set("academic_year", academic_year)
                        page.session.set("term", term)
                    else:
                        status_text.value = "No active academic year/term set."
                        page.update()
                        return

                    # ✅ Route user
                    if role == "admin":
                        page.go("/admin_dashboard")
                    elif role == "teacher":
                        page.go("/teacher_dashboard")
                    else:
                        status_text.value = "Unauthorized role"
                else:
                    status_text.value = "Profile not found"
            else:
                status_text.value = "Invalid credentials"

        except Exception as ex:
            status_text.value = f"Login failed: {str(ex)}"

        page.update()

    email_input = ft.TextField(
        label="Email",
        width=320,
        border_radius=12,
        filled=True,
        bgcolor=ft.Colors.WHITE,
    )

    password_input = ft.TextField(
        label="Password",
        password=True,
        can_reveal_password=True,
        width=320,
        border_radius=12,
        filled=True,
        bgcolor=ft.Colors.WHITE,
    )

    login_button = ft.ElevatedButton(
        "LOGIN",
        on_click=try_login,
        width=320,
        height=50,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=12),
            bgcolor=ft.Colors.BLUE_700,
            color=ft.Colors.WHITE,
            padding=ft.Padding(10, 15, 10, 15),
        )
    )

    status_text = ft.Text("", size=12, color=ft.Colors.RED_600)

    login_card = ft.Container(
        content=ft.Column(
            [
                ft.Text("Welcome Back", size=26, weight=ft.FontWeight.W_700, color=ft.Colors.BLUE_900),
                ft.Text("Login to your account", size=14, color=ft.Colors.GREY_600),
                email_input,
                password_input,
                login_button,
                status_text,
            ],
            spacing=18,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=40,
        width=400,
        bgcolor=ft.Colors.WHITE,
        border_radius=20,
        shadow=ft.BoxShadow(
            blur_radius=30,
            spread_radius=4,
            color=ft.Colors.with_opacity(0.15, ft.Colors.BLACK),
            offset=ft.Offset(0, 12),
        ),
    )

    footer = ft.Text("© Duke Systems", size=12, color=ft.Colors.GREY_400)

    return ft.Container(
        content=ft.Column(
            [
                login_card,
                ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
                footer
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=20,
        ),
        alignment=ft.alignment.center,
        expand=True,
        gradient=ft.LinearGradient(
            begin=ft.alignment.top_center,
            end=ft.alignment.bottom_center,
            colors=[ft.Colors.BLUE_100, ft.Colors.BLUE_300]
        ),
    )
