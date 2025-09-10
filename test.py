from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
import qrcode
from pathlib import Path
import json

# -----------------------------
# Participant details
# -----------------------------
participants = [
    {
        "regd": "22B91A05A0",
        "name": "Nani Example",
        "event": "AIML Arena 2025",
        "date": "03 September 2025",
        "issued_by": "Spectrum AIML Club"
    },
    {
        "regd": "22B91A05B2",
        "name": "Bob Kumar",
        "event": "AIML Arena 2025",
        "date": "03 September 2025",
        "issued_by": "Spectrum AIML Club"
    }
]

# -----------------------------
# Config
# -----------------------------
GITHUB_BASE_URL = "http://127.0.0.1:5600/test_cert_verification.html"   # <-- replace with your repo URL

OUTPUT_DIR = Path("output")
CERT_DIR = OUTPUT_DIR / "certs"
CERT_DIR.mkdir(parents=True, exist_ok=True)
data_json_path = OUTPUT_DIR / "data.json"

data_dict = {}

# -----------------------------
# Generate certificates
# -----------------------------
for p in participants:
    regd = p["regd"]
    uid = regd
    pdf_path = CERT_DIR / f"{uid}.pdf"
    qr_img_path = OUTPUT_DIR / f"qr_{uid}.png"

    # Generate QR → points to verify.html?id=UID
    verify_url = f"{GITHUB_BASE_URL}/verify.html?id={uid}"
    qrcode.make(verify_url).save(qr_img_path)

    # Create PDF
    c = canvas.Canvas(str(pdf_path), pagesize=landscape(A4))
    width, height = landscape(A4)

    # Border
    c.setLineWidth(8)
    c.setStrokeColorRGB(0.1, 0.2, 0.3)
    c.rect(30, 30, width - 60, height - 60)

    # Title
    c.setFont("Helvetica-Bold", 36)
    c.drawCentredString(width/2, height-120, "Certificate of Participation")

    # Name
    c.setFont("Helvetica-Bold", 28)
    c.drawCentredString(width/2, height-200, p["name"])

    # Event & Date
    c.setFont("Helvetica", 18)
    c.drawCentredString(width/2, height-260, f"for participating in {p['event']}")
    c.drawCentredString(width/2, height-290, f"Date: {p['date']}")

    # Issuer (bottom left)
    c.setFont("Helvetica-Oblique", 14)
    c.drawString(50, 50, f"Issued by {p['issued_by']}")

    # QR (bottom right)
    c.drawImage(str(qr_img_path), width-180, 40, width=120, height=120)

    c.showPage()
    c.save()

    print(f"✅ Certificate generated: {pdf_path}")

    # Add entry to JSON
    data_dict[regd] = {
        "name": p["name"],
        "event": p["event"],
        "date": p["date"],
        "issued_by": p["issued_by"],
        "certificate": f"certs/{uid}.pdf"
    }

# -----------------------------
# Save data.json
# -----------------------------
with open(data_json_path, "w", encoding="utf-8") as f:
    json.dump(data_dict, f, indent=2, ensure_ascii=False)

print(f"✅ JSON file created: {data_json_path}")
