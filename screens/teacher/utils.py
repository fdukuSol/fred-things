# screens/teacher/utils.py

from utils.supabase_client import supabase

def get_core_subjects(level_id):
    """Fetch core subjects for a given academic level."""
    response = supabase.table("subjects").select("*").eq("level_id", level_id).eq("subject_type", "core").execute()
    return response.data or []

def get_student_subject_scores(student_id, term, year):
    """Fetch all scores (with subject info) for a student in a given term and year."""
    response = supabase.table("scores").select("*, subject_id(*, subject_type)").match({
        "student_id": student_id,
        "term": term,
        "academic_year": year
    }).execute()
    return response.data or []

def compute_final_grade(core_subjects_scores, other_subjects_scores):
    """
    Compute final grade from 4 core and 2 best other subjects.
    Each item in the list should have a 'grade_point' field or similar numeric ranking.
    """
    # Sort core and other scores by grade_point (assuming lower point = better grade)
    core_sorted = sorted(core_subjects_scores, key=lambda s: s.get("grade_point", 10))[:4]
    other_sorted = sorted(other_subjects_scores, key=lambda s: s.get("grade_point", 10))[:2]

    selected = core_sorted + other_sorted
    if not selected:
        return None  # Or default value

    total_points = sum(s.get("grade_point", 0) for s in selected)
    average_point = total_points / len(selected)

    # Convert back to grade based on a scale
    if average_point <= 1:
        return "A"
    elif average_point <= 2:
        return "B"
    elif average_point <= 3:
        return "C"
    elif average_point <= 4:
        return "D"
    elif average_point <= 5:
        return "E"
    else:
        return "F"
