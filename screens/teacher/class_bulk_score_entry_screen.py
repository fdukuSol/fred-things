import flet as ft
from utils.supabase_client import supabase

def class_bulk_score_entry_screen(page: ft.Page):
    user = page.session.get("user")
    class_id = page.session.get("class_id")
    academic_year = page.session.get("academic_year")
    term = page.session.get("term")

    academic_year_dd = ft.Dropdown(
        label="Academic Year",
        width=200,
        options=[ft.dropdown.Option(academic_year)] if academic_year else [],
        value=academic_year,
    )

    term_dd = ft.Dropdown(
        label="Term",
        width=150,
        options=[ft.dropdown.Option("1"), ft.dropdown.Option("2"), ft.dropdown.Option("3")],
        value=term,
    )

    table_rows = []
    data_table = ft.DataTable(
        columns=[
            ft.DataColumn(label=ft.Text("Student")),
            ft.DataColumn(label=ft.Text("Subject")),
            ft.DataColumn(label=ft.Text("Class")),
            ft.DataColumn(label=ft.Text("Exam")),
            ft.DataColumn(label=ft.Text("Total")),
            ft.DataColumn(label=ft.Text("Grade")),
            ft.DataColumn(label=ft.Text("Remark / Save")),
        ],
        rows=[]
    )

    def load_master_sheet(e):
        year = academic_year_dd.value
        selected_term = term_dd.value

        if not year or not selected_term:
            page.snack_bar = ft.SnackBar(ft.Text("Please select academic year and term."), open=True)
            page.update()
            return

        try:
            students_res = (
                supabase.table("students")
                .select("id, full_name")
                .eq("class_id", class_id)
                .order("full_name")
                .execute()
            )
            students = students_res.data or []
        except Exception as err:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Error fetching students: {err}"), open=True)
            page.update()
            return

        try:
            subject_res = (
                supabase.table("class_subjects")
                .select("subject_id, subjects(name)")
                .eq("class_id", class_id)
                .execute()
            )
            subjects = subject_res.data or []
        except Exception as err:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Error fetching subjects: {err}"), open=True)
            page.update()
            return

        table_rows.clear()

        for student in students:
            for subj in subjects:
                subject_id = subj["subject_id"]
                subject_name = subj["subjects"]["name"]

                try:
                    score_res = (
                        supabase.table("scores")
                        .select("*")
                        .match({
                            "student_id": student["id"],
                            "subject_id": subject_id,
                            "academic_year": year,
                            "term": selected_term
                        })
                        .maybe_single()
                        .execute()
                    )
                    score = score_res.data or {}
                except Exception as err:
                    score = {}
                    page.snack_bar = ft.SnackBar(ft.Text(f"⚠️ Couldn't load score for {student['full_name']} - {subject_name}"), open=True)
                    page.update()

                class_score = score.get("class_score", 0)
                exam_score = score.get("exam_score", 0)
                total_score = class_score + exam_score
                grade = score.get("grade", "-")
                remark = score.get("remark", "")

                class_input = ft.TextField(value=str(class_score), width=80)
                exam_input = ft.TextField(value=str(exam_score), width=80)
                remark_input = ft.TextField(value=remark, width=120)

                def make_save_handler(student_id=student["id"], subject_id=subject_id, ci=class_input, ei=exam_input, ri=remark_input):
                    def save(e):
                        try:
                            cs = float(ci.value or 0)
                            es = float(ei.value or 0)
                            total = cs + es

                            supabase.table("scores").upsert({
                                "student_id": student_id,
                                "subject_id": subject_id,
                                "academic_year": year,
                                "term": selected_term,
                                "class_score": cs,
                                "exam_score": es,
                                "total_score": total,
                                "remark": ri.value
                            }).execute()

                            page.snack_bar = ft.SnackBar(ft.Text("✅ Saved"), open=True)
                            page.update()
                        except Exception as err:
                            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Error saving score: {err}"), open=True)
                            page.update()
                    return save

                save_btn = ft.IconButton(icon=ft.Icons.SAVE, on_click=make_save_handler())

                row = ft.DataRow(cells=[
                    ft.DataCell(ft.Text(student["full_name"])),
                    ft.DataCell(ft.Text(subject_name)),
                    ft.DataCell(class_input),
                    ft.DataCell(exam_input),
                    ft.DataCell(ft.Text(str(total_score))),
                    ft.DataCell(ft.Text(grade)),
                    ft.DataCell(ft.Row([remark_input, save_btn]))
                ])

                table_rows.append(row)

        data_table.rows = table_rows
        page.update()

    load_button = ft.ElevatedButton("Load Sheet", icon=ft.Icons.SEARCH, on_click=load_master_sheet)

    return ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            scroll=ft.ScrollMode.ALWAYS,
            spacing=20,
            controls=[
                ft.Text("📋 Bulk Score Entry", size=24, weight=ft.FontWeight.BOLD),
                ft.Row([academic_year_dd, term_dd, load_button], spacing=20),
                ft.Divider(height=1),
                data_table
            ],
        )
    )
