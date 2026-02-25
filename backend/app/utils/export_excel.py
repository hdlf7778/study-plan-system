from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from io import BytesIO
from datetime import datetime


def export_plan_to_excel(plan: dict, student: dict, courses: list = None) -> BytesIO:
    """Export study plan to Excel format"""
    wb = Workbook()
    ws = wb.active
    ws.title = "学习计划"

    # Define styles
    header_font = Font(name="微软雅黑", size=12, bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    title_font = Font(name="微软雅黑", size=16, bold=True, color="333333")
    cell_font = Font(name="微软雅黑", size=11, color="333333")
    center_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin")
    )

    # Title
    ws.merge_cells("A1:E1")
    title_cell = ws["A1"]
    title_cell.value = f"{student['name']}的学习计划表"
    title_cell.font = title_font
    title_cell.alignment = center_alignment

    # Student info
    ws["A2"] = "学生姓名"
    ws["B2"] = student["name"]
    ws["A3"] = "年级"
    ws["B3"] = student.get("grade", "")
    ws["A4"] = "周次"
    ws["B4"] = f"{plan['week_start'].strftime('%Y-%m-%d')} 至 {plan['week_end'].strftime('%Y-%m-%d')}"

    # Headers
    headers = ["星期", "时间段", "学习内容", "类型", "描述"]
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=6, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_alignment
        cell.border = thin_border

    # Week day names
    week_days = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

    # Data
    row = 7
    for day_index in range(7):
        day_items = [item for item in plan["items"] if item["day_of_week"] == day_index]
        day_items.sort(key=lambda x: x["start_time"])

        if not day_items:
            cell = ws.cell(row=row, column=1, value=week_days[day_index])
            cell.font = cell_font
            cell.alignment = center_alignment
            cell.border = thin_border
            for col in range(2, 6):
                cell = ws.cell(row=row, column=col, value="")
                cell.border = thin_border
            row += 1
        else:
            for idx, item in enumerate(day_items):
                ws.cell(row=row, column=1, value=week_days[day_index] if idx == 0 else "").font = cell_font
                ws.cell(row=row, column=1).alignment = center_alignment
                ws.cell(row=row, column=1).border = thin_border

                ws.cell(row=row, column=2, value=f"{item['start_time']}-{item['end_time']}").font = cell_font
                ws.cell(row=row, column=2).alignment = center_alignment
                ws.cell(row=row, column=2).border = thin_border

                ws.cell(row=row, column=3, value=item["title"]).font = cell_font
                ws.cell(row=row, column=3).alignment = center_alignment
                ws.cell(row=row, column=3).border = thin_border

                course_type = "直播课" if item.get("is_fixed") else "学习"
                ws.cell(row=row, column=4, value=course_type).font = cell_font
                ws.cell(row=row, column=4).alignment = center_alignment
                ws.cell(row=row, column=4).border = thin_border

                ws.cell(row=row, column=5, value=item.get("description", "")).font = cell_font
                ws.cell(row=row, column=5).alignment = center_alignment
                ws.cell(row=row, column=5).border = thin_border
                row += 1

    # Adjust column widths
    ws.column_dimensions["A"].width = 10
    ws.column_dimensions["B"].width = 15
    ws.column_dimensions["C"].width = 30
    ws.column_dimensions["D"].width = 10
    ws.column_dimensions["E"].width = 40

    # Save to BytesIO
    output = BytesIO()
    wb.save(output)
    output.seek(0)

    return output
