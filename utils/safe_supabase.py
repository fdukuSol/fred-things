# utils/safe_supabase.py
import flet as ft

def safe_execute(query_func, page=None, success_message=None, error_prefix="❌ Error: "):
    try:
        result = query_func()
        if success_message and page:
            page.snack_bar = ft.SnackBar(ft.Text(success_message), bgcolor=ft.Colors.GREEN)
            page.snack_bar.open = True
        return result
    except Exception as ex:
        if page:
            page.snack_bar = ft.SnackBar(ft.Text(f"{error_prefix}{ex}"), bgcolor=ft.Colors.ERROR)
            page.snack_bar.open = True
            page.update()
        return None
