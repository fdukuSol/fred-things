from datetime import datetime
from utils.supabase_client import supabase

# --- Grading ---
def calculate_grade(score, grading_scale):
    for scale in grading_scale:
        lower = scale["lower_bound"]
        upper = scale["upper_bound"]
        grade = scale["grade"]
        remark = scale["remark"]

        if (score >= lower and score < upper) or (score == 100 and upper == 100):
            return grade, remark
    return "F", "Fail"

def get_final_grade(core_subject_grades, other_subject_grades):
    best_two_others = sorted(other_subject_grades, reverse=True)[:2]
    all_grades = core_subject_grades + best_two_others
    return round(sum(all_grades) / len(all_grades), 2) if all_grades else 0


# --- Calendar / Date ---
def get_current_academic_year_and_term():
    # TODO: Replace with dynamic lookup from `school_calendar` if needed
    return "2024/2025", "Term 3"

def format_date(date_obj):
    if isinstance(date_obj, str):
        try:
            date_obj = datetime.fromisoformat(date_obj)
        except:
            return date_obj
    return date_obj.strftime("%d %b %Y")


# --- Display Helpers ---
def format_name(name):
    return " ".join(word.capitalize() for word in name.split())

def sort_students_by_name(students):
    return sorted(students, key=lambda s: (s["last_name"].lower(), s["first_name"].lower()))

def group_scores_by_subject(scores):
    grouped = {}
    for s in scores:
        key = s.get("subject_id") or s.get("subject_name")
        if key not in grouped:
            grouped[key] = []
        grouped[key].append(s)
    return grouped


# --- Validation ---
def is_valid_score(score):
    try:
        val = float(score)
        return 0 <= val <= 100
    except:
        return False


# --- Misc ---
def safe_int(val, default=0):
    try:
        return int(val)
    except:
        return default


# --- Auth & User Info ---
def get_current_user(supabase_client):
    user = supabase_client.auth.get_user()
    return user.user if user and user.user else None

def get_teacher_class(user_id):
    response = (
        supabase.table("profiles")
        .select("assigned_class_id")
        .eq("id", user_id)
        .single()
        .execute()
    )
    if response.data:
        return response.data.get("assigned_class_id")
    return None

def get_class_level(class_id):
    response = (
        supabase.table("classes")
        .select("academic_level_id")
        .eq("id", class_id)
        .single()
        .execute()
    )
    if response.data:
        return response.data.get("academic_level_id")
    return None


# --- Data Fetching ---
def fetch_teacher_class_subjects(assigned_class_id):
    response = (
        supabase.table("class_subjects")
        .select("subject_id, subjects(name, subject_type)")
        .eq("class_id", assigned_class_id)
        .execute()
    )
    if response.data:
        return [
            {
                "subject_id": item["subject_id"],
                "subject_name": item["subjects"]["name"],
                "subject_type": item["subjects"]["subject_type"],
            }
            for item in response.data
        ]
    return []

def fetch_students_in_class(class_id):
    response = (
        supabase.table("students")
        .select("id, first_name, last_name, other_names")
        .eq("class_id", class_id)
        .order("last_name")
        .execute()
    )
    return response.data or []

def fetch_student_report_data(student_id, academic_year, term):
    response = (
        supabase.table("scores")
        .select("subject_id, subjects(name, subject_type), class_score, exam_score")
        .eq("student_id", student_id)
        .eq("academic_year", academic_year)
        .eq("term", term)
        .execute()
    )
    return response.data or []


# --- Account Settings Helpers ---
def update_auth_email(supabase_client, new_email):
    user = supabase_client.auth.get_user()
    if user and user.user:
        return supabase_client.auth.update_user(email=new_email)
    return None

def update_auth_password(supabase_client, new_password):
    user = supabase_client.auth.get_user()
    if user and user.user:
        return supabase_client.auth.update_user(password=new_password)
    return None

def update_profile_email(user_id, new_email):
    return (
        supabase.table("profiles")
        .update({"email": new_email})
        .eq("id", user_id)
        .execute()
    )


# --- Roles ---
ROLES = {
    "admin": "Admin",
    "teacher": "Teacher",
    "student": "Student",
}

def get_role_display_name(role_key):
    if role_key is None:
        return "Unknown"
    return ROLES.get(role_key, str(role_key).capitalize())

