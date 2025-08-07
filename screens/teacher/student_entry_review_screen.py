import flet as ft
from utils.supabase_client import supabase


def student_entry_review_screen(page: ft.Page):
    user = page.session.get("user")
    class_id = page.session.get("class_id")
    default_year = page.session.get("academic_year")
    default_term = page.session.get("term")

    # UI controls
    academic_year_input = ft.TextField(label="Academic Year", width=200, value=default_year)
    term_input = ft.Dropdown(
        label="Term", width=200, value=default_term,
        options=[ft.dropdown.Option(str(i)) for i in range(1, 4)]
    )
    student_dropdown = ft.Dropdown(label="Select Student", width=400, options=[])
    save_button = ft.ElevatedButton("💾 Save Changes", disabled=True)
    status_text = ft.Text("")

    attendance_field = ft.TextField(label="Days Present", width=100, keyboard_type=ft.KeyboardType.NUMBER)

    # Layout sections
    score_section = ft.Column(spacing=10, scroll=ft.ScrollMode.ALWAYS)
    remark_section = ft.Column(spacing=10, visible=False)
    attendance_section = ft.Row([attendance_field], visible=False)

    # Internal state
    score_controls = {}
    remark_controls = {}

    def display_status(message, color=ft.Colors.GREEN):
        status_text.value = message
        status_text.color = color
        page.update()

    def fetch_students():
        try:
            response = (
                supabase.table("profiles")
                .select("id, full_name")
                .eq("role", "student")
                .eq("current_class_id", class_id)
                .order("full_name")
                .execute()
            )
            student_dropdown.options = [
                ft.dropdown.Option(str(stu["id"]), stu["full_name"]) for stu in response.data or []
            ]
        except Exception as e:
            display_status(f"❌ Failed to load students: {e}", ft.Colors.RED)
        page.update()

    def reset_sections():
        score_section.controls = [
            ft.Row([
                ft.Text("Subject", width=200, weight=ft.FontWeight.BOLD),
                ft.Text("Class", width=100, weight=ft.FontWeight.BOLD),
                ft.Text("Exam", width=100, weight=ft.FontWeight.BOLD),
                ft.Text("Total", width=100, weight=ft.FontWeight.BOLD),
                ft.Text("Grade", width=60),
                ft.Text("Remark", width=100)
            ])
        ]
        remark_section.visible = False
        attendance_section.visible = False
        save_button.disabled = True
        status_text.value = ""
        score_controls.clear()
        remark_controls.clear()
        page.update()

    def load_entries(_=None):
        reset_sections()

        student_id = student_dropdown.value
        year = academic_year_input.value.strip()
        term = term_input.value

        if not all([student_id, year, term]):
            return

        try:
            # --- Scores ---
            score_response = (
                supabase.table("scores")
                .select("id, subject_id, total_score, class_score, exam_score, grade, remark, subjects(subject_name)")
                .eq("student_id", student_id)
                .eq("academic_year", year)
                .eq("term", term)
                .order("subjects(subject_name)")
                .execute()
            )

            for score in score_response.data or []:
                sid = score["subject_id"]
                subject = score["subjects"]["subject_name"]

                class_score = ft.TextField(value=str(score.get("class_score", "")), width=100)
                exam_score = ft.TextField(value=str(score.get("exam_score", "")), width=100)
                total = ft.Text(str(score.get("total_score", "")), width=100)
                grade = ft.Text(score.get("grade", "-"), width=60)
                remark = ft.Text(score.get("remark", "-"), width=100)

                score_controls[sid] = {
                    "id": score["id"],
                    "class_score": class_score,
                    "exam_score": exam_score
                }

                score_section.controls.append(ft.Row([
                    ft.Text(subject, width=200),
                    class_score, exam_score, total, grade, remark
                ]))

            # --- Remarks ---
            remarks_data = (
                supabase.table("student_term_remarks")
                .select("*")
                .eq("student_id", student_id)
                .eq("academic_year", year)
                .eq("term", term)
                .maybe_single()
                .execute()
            ).data or {}

            remark_controls["conduct"] = ft.TextField(label="Conduct", value=remarks_data.get("conduct", ""))
            remark_controls["interest"] = ft.TextField(label="Interest", value=remarks_data.get("interest", ""))
            remark_controls["summary_remark"] = ft.TextField(label="Summary", value=remarks_data.get("summary_remark", ""))
            remark_controls["final_grade"] = ft.TextField(label="Final Grade", value=remarks_data.get("final_grade", ""))

            remark_section.controls = list(remark_controls.values())
            remark_section.visible = True

            # --- Attendance ---
            att_data = (
                supabase.table("attendance")
                .select("*")
                .eq("student_id", student_id)
                .eq("academic_year", year)
                .eq("term", term)
                .maybe_single()
                .execute()
            ).data or {}

            attendance_field.value = str(att_data.get("days_present", ""))
            attendance_section.visible = True
            save_button.disabled = False

        except Exception as e:
            display_status(f"❌ Failed to load entries: {e}", ft.Colors.RED)

        page.update()

    def save_all_changes(e):
        student_id = student_dropdown.value
        year = academic_year_input.value.strip()
        term = term_input.value

        try:
            # Save scores
            for sid, controls in score_controls.items():
                update_data = {
                    "class_score": float(controls["class_score"].value or 0),
                    "exam_score": float(controls["exam_score"].value or 0)
                }
                supabase.table("scores").update(update_data).eq("id", controls["id"]).execute()

            # Save remarks
            remarks_record = {
                "student_id": student_id,
                "academic_year": year,
                "term": term,
                "conduct": remark_controls["conduct"].value,
                "interest": remark_controls["interest"].value,
                "summary_remark": remark_controls["summary_remark"].value,
                "final_grade": remark_controls["final_grade"].value,
            }
            supabase.table("student_term_remarks").upsert(
                remarks_record, on_conflict=["student_id", "academic_year", "term"]
            ).execute()

            # Save attendance
            if attendance_field.value:
                att_record = {
                    "student_id": student_id,
                    "academic_year": year,
                    "term": term,
                    "days_present": int(attendance_field.value)
                }
                supabase.table("attendance").upsert(
                    att_record, on_conflict=["student_id", "academic_year", "term"]
                ).execute()

            display_status("✅ Entries updated successfully.")
        except Exception as e:
            display_status(f"❌ Save failed: {e}", ft.Colors.RED)

    # Bind UI events
    for control in [student_dropdown, academic_year_input, term_input]:
        control.on_change = load_entries
    save_button.on_click = save_all_changes

    fetch_students()

    return ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            spacing=20,
            controls=[
                ft.Text("📝 Entry Review & Edit", size=24, weight=ft.FontWeight.BOLD),
                ft.Row([academic_year_input, term_input, student_dropdown], spacing=10),
                ft.Divider(),
                ft.Text("📚 Subject Scores", weight=ft.FontWeight.BOLD),
                score_section,
                ft.Divider(),
                ft.Text("🗣️ Remarks", weight=ft.FontWeight.BOLD),
                remark_section,
                ft.Divider(),
                ft.Text("📆 Attendance", weight=ft.FontWeight.BOLD),
                attendance_section,
                save_button,
                status_text
            ]
        )
    )
