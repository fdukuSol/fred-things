# utils/settings_loader.py

from utils.supabase_client import supabase

def load_result_settings():
    keys = [
        "primary_final_grade_basis",
        "jhs_final_remark_basis",
        "allow_final_grade_override",
    ]
    result = supabase.table("settings").select("*").in_("key", keys).execute()
    return {row["key"]: row["value"] for row in result.data or []}
