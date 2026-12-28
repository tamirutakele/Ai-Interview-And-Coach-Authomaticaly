import io

import qrcode
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas

NAVY = HexColor("#202653")
PURPLE = HexColor("#5146e5")
TEAL = HexColor("#0f766e")
GOLD = HexColor("#e6b84b")
INK = HexColor("#27324a")
MUTED = HexColor("#667085")
PAPER = HexColor("#f8faff")


def build(name, field, score, code, url, photo=None, demo=False) -> bytes:
    plain, bold = "Helvetica", "Helvetica-Bold"
    buffer = io.BytesIO()
    w, h = landscape(A4)
    pdf = canvas.Canvas(buffer, pagesize=(w, h))

    # Background and header
    pdf.setFillColor(PAPER)
    pdf.rect(0, 0, w, h, stroke=0, fill=1)
    pdf.setFillColor(NAVY)
    pdf.rect(0, h - 155, w, 155, stroke=0, fill=1)
    pdf.setFillColor(TEAL)
    pdf.rect(0, h - 160, w, 5, stroke=0, fill=1)
    pdf.setFillColor(PURPLE)
    pdf.circle(w - 48, h - 34, 82, stroke=0, fill=1)
    pdf.setFillColor(NAVY)
    pdf.circle(w - 52, h - 30, 70, stroke=0, fill=1)

    def centered(text, font, size, y, color, max_width=w - 110):
        text = str(text)
        while pdfmetrics.stringWidth(text, font, size) > max_width and size > 10:
            size -= 1
        pdf.setFillColor(color)
        pdf.setFont(font, size)
        pdf.drawCentredString(w / 2, y, text)

    centered("AI INTERVIEW COACH", bold, 10, h - 48, GOLD)
    centered("CERTIFICATE OF ACHIEVEMENT", bold, 29, h - 91, white)
    centered("Recognizing your interview success", plain, 12, h - 119,
             HexColor("#d8def5"))

    centered("This certificate is proudly presented to", plain, 13, h - 202, MUTED)
    centered(name, bold, 32, h - 247, NAVY, w - 340)

    pdf.setStrokeColor(GOLD)
    pdf.setLineWidth(3)
    pdf.line(w / 2 - 34, h - 265, w / 2 + 34, h - 265)

    centered("for successfully passing the AI interview in", plain, 13, h - 294, INK)
    centered(field, bold, 20, h - 324, TEAL, w - 340)

    # Score badge
    badge_w, badge_h = 142, 40
    bx, by = (w - badge_w) / 2, h - 397
    pdf.setFillColor(HexColor("#ecebff"))
    pdf.roundRect(bx, by, badge_w, badge_h, 20, stroke=0, fill=1)
    centered(f"SCORE  {score}%", bold, 15, by + 14, PURPLE)

    if demo:
        centered("DEMO - NOT A VALID CERTIFICATE", bold, 10, h - 421,
                 HexColor("#b42332"))

    # Candidate photo in a circle
    px, py, radius = w - 118, h - 285, 48
    if photo:
        image = ImageReader(io.BytesIO(photo))
        iw, ih = image.getSize()
        scale = 2 * radius / min(iw, ih)
        pdf.saveState()
        clip = pdf.beginPath()
        clip.circle(px, py, radius)
        pdf.clipPath(clip, stroke=0, fill=0)
        pdf.drawImage(image, px - iw * scale / 2, py - ih * scale / 2,
                      iw * scale, ih * scale)
        pdf.restoreState()
    else:
        pdf.setFillColor(HexColor("#e8ecf6"))
        pdf.circle(px, py, radius, stroke=0, fill=1)
        pdf.setFillColor(MUTED)
        pdf.setFont(plain, 9)
        pdf.drawCentredString(px, py - 3, "CANDIDATE")
    pdf.setStrokeColor(white)
    pdf.setLineWidth(5)
    pdf.circle(px, py, radius + 3, stroke=1, fill=0)
    pdf.setStrokeColor(TEAL)
    pdf.setLineWidth(1.5)
    pdf.circle(px, py, radius + 6, stroke=1, fill=0)

    # Footer: QR code and certificate ID
    qr = io.BytesIO()
    qrcode.make(url).save(qr, format="PNG")
    qr.seek(0)
    pdf.drawImage(ImageReader(qr), w - 107, 40, 67, 67)
    pdf.setFillColor(MUTED)
    pdf.setFont(plain, 8)
    pdf.drawString(42, 62, "VERIFY CERTIFICATE")
    pdf.setFillColor(INK)
    pdf.setFont(bold, 9)
    pdf.drawString(42, 47, f"Certificate ID: {code}")

    pdf.setStrokeColor(HexColor("#dfe4ef"))
    pdf.setLineWidth(0.8)
    pdf.line(42, 122, w - 42, 122)
    centered("AI Interview Coach  ·  Learning achievement", plain, 9, 102, MUTED)

    pdf.save()
    return buffer.getvalue()

