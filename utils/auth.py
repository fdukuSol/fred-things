import json
from utils.supabase_client import supabase

def save_logged_in_user(user_data):
    with open("logged_in_user.json", "w") as f:
        json.dump(user_data, f)

def get_logged_in_user():
    try:
        with open("logged_in_user.json", "r") as f:
            return json.load(f)
    except:
        return None

def clear_logged_in_user():
    with open("logged_in_user.json", "w") as f:
        f.write("")

def get_user_profile(user_id):
    response = supabase.table("profiles").select("*").eq("id", user_id).single().execute()
    return response.data if response.data else None


def logout(page):
    supabase.auth.sign_out()
    page.go("/")