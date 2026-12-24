"""Create printable planetarium tickets from a CSV file."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import TypedDict

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "tickets_data.csv"
PDF_PATH = BASE_DIR / "tickets.pdf"
TICKETS_PER_PAGE = 4
PAGE_SIZE = A4
MARGIN = 28
GAP = 10


class Ticket(TypedDict):
    code: str
    event: str
    row: int
    seat: int
    event_date: str


def register_font() -> str:
    """Register a font with Cyrillic support, or use a built-in fallback."""
    candidates = [
        BASE_DIR / "DejaVuSans.ttf",
        Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
        Path("/Library/Fonts/Arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for font_path in candidates:
        if font_path.is_file():
            pdfmetrics.registerFont(TTFont("TicketFont", str(font_path)))
            return "TicketFont"
    print("Предупреждение: шрифт с кириллицей не найден; используется Helvetica.")
    return "Helvetica"


def load_tickets(csv_path: Path = CSV_PATH) -> list[Ticket]:
    """Read and validate ticket records from a UTF-8 CSV file."""
    required = {"code", "event", "row", "seat", "event_date"}
    tickets: list[Ticket] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("В CSV должны быть столбцы: code,event,row,seat,event_date")
        for line_number, item in enumerate(reader, start=2):
            code = (item.get("code") or "").strip()
            event = (item.get("event") or "").strip()
            if not code or not event:
                raise ValueError(f"Строка {line_number}: код и название мероприятия обязательны")
            try:
                row = int(item["row"])
                seat = int(item["seat"])
            except (TypeError, ValueError) as error:
                raise ValueError(f"Строка {line_number}: ряд и место должны быть числами") from error
            if row < 1 or seat < 1:
                raise ValueError(f"Строка {line_number}: ряд и место должны быть положительными")
            tickets.append({
                "code": code,
                "event": event,
                "row": row,
                "seat": seat,
                "event_date": (item.get("event_date") or "").strip(),
            })
    if not tickets:
        raise ValueError("CSV-файл не содержит билетов")
    codes = [ticket["code"] for ticket in tickets]
    if len(codes) != len(set(codes)):
        raise ValueError("Коды билетов должны быть уникальными")
    return tickets


def draw_ticket(pdf: canvas.Canvas, ticket: Ticket, x: float, y: float,
                width: float, height: float, font_name: str) -> None:
    """Draw one horizontal ticket inside the supplied rectangle."""
    tear_width = 62
    pdf.setStrokeColor(colors.HexColor("#263B59"))
    pdf.setLineWidth(1.2)
    pdf.roundRect(x, y, width, height, 9, stroke=1, fill=0)

    pdf.setFillColor(colors.HexColor("#EAF1F8"))
    pdf.roundRect(x + 1, y + 1, width - tear_width - 1, height - 2, 8, stroke=0, fill=1)

    tear_x = x + width - tear_width
    pdf.saveState()
    pdf.setStrokeColor(colors.HexColor("#8292A8"))
    pdf.setDash(3, 3)
    pdf.line(tear_x, y + 8, tear_x, y + height - 8)
    pdf.restoreState()

    pdf.setFillColor(colors.HexColor("#172B4D"))
    pdf.setFont(font_name, 10)
    pdf.drawString(x + 16, y + height - 23, "ПЛАНЕТАРИЙ · ВХОДНОЙ БИЛЕТ")
    pdf.setFont(font_name, 19)
    pdf.drawString(x + 16, y + height - 49, ticket["event"][:32])
    pdf.setFont(font_name, 11)
    pdf.drawString(x + 16, y + 22,
                   f"Ряд: {ticket['row']}     Место: {ticket['seat']}     Дата: {ticket['event_date']}")

    pdf.setFont(font_name, 17)
    pdf.drawCentredString(tear_x + tear_width / 2, y + height / 2 + 3, ticket["code"])
    pdf.setFont(font_name, 7)
    pdf.drawCentredString(tear_x + tear_width / 2, y + 15, "КОНТРОЛЬ")


def build_pdf(tickets: list[Ticket], output_path: Path = PDF_PATH) -> None:
    """Create an A4 PDF, placing up to four tickets on each page."""
    page_width, page_height = PAGE_SIZE
    ticket_height = (page_height - 2 * MARGIN - (TICKETS_PER_PAGE - 1) * GAP) / TICKETS_PER_PAGE
    ticket_width = page_width - 2 * MARGIN
    font_name = register_font()
    pdf = canvas.Canvas(str(output_path), pagesize=PAGE_SIZE)
    pdf.setTitle("Билеты в планетарий")
    pdf.setAuthor("Учебный проект ReportLab")

    for index, ticket in enumerate(tickets):
        position = index % TICKETS_PER_PAGE
        if index > 0 and position == 0:
            pdf.showPage()
        y = page_height - MARGIN - ticket_height - position * (ticket_height + GAP)
        draw_ticket(pdf, ticket, MARGIN, y, ticket_width, ticket_height, font_name)

    pdf.showPage()
    pdf.save()


def main() -> None:
    tickets = load_tickets()
    build_pdf(tickets)
    page_count = (len(tickets) + TICKETS_PER_PAGE - 1) // TICKETS_PER_PAGE
    print(f"Загружено билетов: {len(tickets)}")
    print(f"Страниц создано: {page_count}")
    print(f"Готово: {PDF_PATH}")


if __name__ == "__main__":
    main()
