import flet as ft
import openpyxl
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter
import io

from utils.supabase_client import supabase


def generate_class_master_sheet_excel(students: list):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Class Master Sheet"

    all_subjects = set()
    all_kg_nursery_areas = set()

    for student in students:
        if student["academic_level"] in ["Nursery", "KG"]:
            all_kg_nursery_areas.update(student.get("assessment_areas", {}).keys())
        else:
            all_subjects.update(student.get("scores", {}).keys())

    subjects = sorted(all_subjects)
    kg_nursery_areas = sorted(all_kg_nursery_areas)

    headers = ["Full Name", "Class", "Gender"]
    primary_suffixes = ["_Class", "_Exam", "_Total", "_Grade", "_Remark"]
    jhs_suffixes = ["_Exam", "_Grade", "_Remark"]

    for subject in subjects:
        headers += [subject + suffix for suffix in primary_suffixes]

    for area in kg_nursery_areas:
        headers.append(area + " (Grade)")
        headers.append(area + " (Remark)")

    headers += [
        "Conduct", "Interest", "Teacher Remark", "Final Grade",
        "Total Exam Score / Raw Score", "Days Present"
    ]

    ws.append(headers)

    for student in students:
        level = student["academic_level"]
        is_jhs = "JHS" in level
        is_kg_or_nursery = level in ["Nursery", "KG"]

        row = [student["full_name"], student["class"], student["gender"]]

        if not is_kg_or_nursery:
            for subject in subjects:
                score = student.get("scores", {}).get(subject, {})
                if is_jhs:
                    row += [
                        score.get("exam_score", ""),
                        score.get("grade", ""),
                        score.get("remark", ""),
                        "",  # padding for Class
                        "",  # padding for Total
                    ]
                else:
                    row += [
                        score.get("class_score", ""),
                        score.get("exam_score", ""),
                        score.get("total", ""),
                        score.get("grade", ""),
                        score.get("remark", "")
                    ]
        else:
            for area in kg_nursery_areas:
                area_data = student.get("assessment_areas", {}).get(area, {})
                row += [
                    area_data.get("grade", ""),
                    area_data.get("remark", "")
                ]

        row += [
            student.get("conduct", ""),
            student.get("interest", ""),
            student.get("teacher_remark", ""),
            student.get("final_grade", ""),
            student.get("total_raw_score", "") or student.get("total_exam_score", ""),
            student.get("days_present", "")
        ]

        ws.append(row)

    # Style headers
    bold_font = Font(bold=True)
    for col in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col)
        cell.font = bold_font
        cell.alignment = Alignment(horizontal="center")
        ws.column_dimensions[get_column_letter(col)].width = 15

    excel_stream = io.BytesIO()
    wb.save(excel_stream)
    excel_stream.seek(0)
    return excel_stream


def class_master_sheet_screen(page: ft.Page):
    file_picker = ft.FilePicker()
    page.overlay.append(file_picker)

    def fetch_students():
        try:
            result = supabase.table("students").select("*").execute()
            return result.data if result and result.data else []
        except Exception as err:
            page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to fetch students: {err}"))
            page.snack_bar.open = True
            page.update()
            return []

    def export_to_excel(e: ft.FilePickerResultEvent):
        if e.path:
            students_data = fetch_students()
            if not students_data:
                page.snack_bar = ft.SnackBar(ft.Text("⚠️ No student data found or failed to fetch."))
                page.snack_bar.open = True
                page.update()
                return

            stream = generate_class_master_sheet_excel(students_data)

            try:
                with open(e.path, "wb") as f:
                    f.write(stream.read())
                page.dialog = ft.AlertDialog(title=ft.Text("✅ Excel export successful"))
                page.dialog.open = True
            except Exception as ex:
                page.snack_bar = ft.SnackBar(ft.Text(f"❌ Failed to write file: {ex}"))
                page.snack_bar.open = True

            page.update()

    file_picker.on_result = export_to_excel

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text("📊 Class Master Sheet", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("Click below to export an Excel file for all students."),
                ft.ElevatedButton(
                    "📤 Export to Excel",
                    icon=ft.Icons.DOWNLOAD,
                    on_click=lambda _: file_picker.save_file(
                        file_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        allowed_extensions=["xlsx"],
                        dialog_title="Save Excel File"
                    )
                )
            ],
            spacing=20
        ),
        padding=20
    )
