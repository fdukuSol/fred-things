from utils.supabase_client import supabase

def get_current_academic_year_and_term():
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
        print("Calendar fetch error:", e)
    return None, None
