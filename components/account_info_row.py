# components/account_info.py

import flet as ft

def get_account_info(page: ft.Page):
    user = page.session.get("user")
    if not user:
        return {
            "name": "User",
            "email": "",
            "initials": "U",
        }

    name = user.get("full_name", "User")
    email = user.get("email", "")
    initials = "".join([part[0].upper() for part in name.split()[:2]]) or "U"

    return {
        "name": name,
        "email": email,
        "initials": initials,
    }
