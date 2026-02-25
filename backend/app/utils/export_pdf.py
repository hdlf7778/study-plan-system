from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from io import BytesIO
import os


def export_plan_to_pdf(plan: dict, student: dict, courses: list = None) -> BytesIO:
    """Export study plan to PDF format"""
    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm,
                           topMargin=2*cm, bottomMargin=2*cm)

    elements = []

    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Title'],
        fontName='Helvetica-Bold',
        fontSize=18,
        alignment=TA_CENTER,
        spaceAfter=20
    )
    heading_style = ParagraphStyle(
        'Heading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        spaceBefore=10,
        spaceAfter=5
    )
    normal_style = ParagraphStyle(
        'Normal',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        spaceAfter=5
    )

    # Title
    elements.append(Paragraph(f"{student['name']}的学习计划表", title_style))
    elements.append(Spacer(1, 0.5*cm))

    # Student info
    info_data = [
        ["学生姓名", student["name"]],
        ["年级", student.get("grade", "")],
        ["周次", f"{plan['week_start'].strftime('%Y-%m-%d')} 至 {plan['week_end'].strftime('%Y-%m-%d')}"]
    ]
    info_table = Table(info_data, colWidths=[4*cm, 6*cm])
    info_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 1*cm))

    # Week day names
    week_days = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

    # Table data
    table_data = [["星期", "时间段", "学习内容", "类型", "描述"]]

    for day_index in range(7):
        day_items = [item for item in plan["items"] if item["day_of_week"] == day_index]
        day_items.sort(key=lambda x: x["start_time"])

        if not day_items:
            table_data.append([week_days[day_index], "", "", "", ""])
        else:
            for idx, item in enumerate(day_items):
                day_cell = week_days[day_index] if idx == 0 else ""
                time_cell = f"{item['start_time']}-{item['end_time']}"
                title_cell = item["title"]
                type_cell = "直播课" if item.get("is_fixed") else "学习"
                desc_cell = item.get("description", "")
                table_data.append([day_cell, time_cell, title_cell, type_cell, desc_cell])

    # Create table
    schedule_table = Table(table_data, colWidths=[3*cm, 4*cm, 5*cm, 2.5*cm, 5*cm], repeatRows=1)
    schedule_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'CENTER'),
        ('ALIGN', (3, 0), (3, -1), 'CENTER'),
    ]))

    elements.append(schedule_table)

    # Build PDF
    doc.build(elements)
    output.seek(0)

    return output
