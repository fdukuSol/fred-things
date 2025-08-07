from utils.supabase_client import supabase

def load_grading_scale(academic_level_id):
    result = (
        supabase.table("grading_scales")
        .select("min_score, max_score, grade, remark")
        .eq("academic_level_id", academic_level_id)
        .order("min_score")
        .execute()
    )
    return result.data or []

def map_grade(score, scale):
    for row in scale:
        if row["min_score"] <= score < row["max_score"] or (score == 100 and row["max_score"] == 100):
            return row["grade"], row["remark"]
    return "N/A", "No remark"
