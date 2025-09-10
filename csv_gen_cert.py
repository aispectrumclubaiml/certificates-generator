import qrcode
from pathlib import Path
import json
import base64
from jinja2 import Template
import os
import sys
import csv

# Try to import weasyprint with fallback
try:
    from weasyprint import HTML
    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False
    print("WeasyPrint not available. Trying alternative approach...")

# -----------------------------
# File paths
# -----------------------------
INPUT_CSV = "participants.csv"   # CSV file containing participant details
GITHUB_BASE_URL = "https://spectrumaiml-rvrjc.github.io/club/cert_verify.html"

OUTPUT_DIR = Path("output")
CERT_DIR = OUTPUT_DIR / "certs"
CERT_DIR.mkdir(parents=True, exist_ok=True)
data_json_path = OUTPUT_DIR / "data.json"

data_dict = {}

# -----------------------------
# Load HTML template
# -----------------------------
def load_template(template_path):
    with open(template_path, 'r', encoding='utf-8') as file:
        return Template(file.read())

# -----------------------------
# Alternative PDF generation if weasyprint fails (using xhtml2pdf)
# -----------------------------
def generate_pdf_fallback(html_content, output_path):
    """Fallback PDF generation using xhtml2pdf"""
    try:
        from xhtml2pdf import pisa
        with open(output_path, "wb") as pdf_file:
            pisa_status = pisa.CreatePDF(html_content, dest=pdf_file)
        return not pisa_status.err
    except Exception as e:
        print(f"Fallback PDF generation also failed: {e}")
        return False

# -----------------------------
# Read participants from CSV
# -----------------------------
def load_participants_from_csv(csv_path):
    participants = []
    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            participants.append({
                "regd": row["regd"],
                "name": row["name"],
                "dept": row["dept"]
            })
    return participants

# -----------------------------
# Generate certificates
# -----------------------------
template = load_template("final_template.html")
participants = load_participants_from_csv(INPUT_CSV)

for p in participants:
    regd = p["regd"]
    uid = regd
    pdf_path = CERT_DIR / f"{uid}.pdf"
    qr_img_path = OUTPUT_DIR / f"qr_{uid}.png"

    # Generate QR → points to verify.html?id=UID
    verify_url = f"{GITHUB_BASE_URL}?id={uid}"
    qr_img = qrcode.make(verify_url)
    qr_img.save(qr_img_path)
    
    # Convert QR code to data URI for embedding in HTML
    with open(qr_img_path, "rb") as qr_file:
        qr_data = qr_file.read()
        qr_data_uri = f"data:image/png;base64,{base64.b64encode(qr_data).decode('utf-8')}"

    # Convert logo to data URI if it exists
    logo_path = "Spectrum Logo.jpg"
    logo_data_uri = None
    if os.path.exists(logo_path):
        with open(logo_path, "rb") as logo_file:
            logo_data = logo_file.read()
            logo_data_uri = f"data:image/jpeg;base64,{base64.b64encode(logo_data).decode('utf-8')}"

    # Render HTML with participant data
    html_content = template.render(
        name=p["name"],
        dept=p["dept"],
        regd=p["regd"],
        qr_image=qr_data_uri
    )
    
    # Replace logo references with data URIs if available
    if logo_data_uri:
        html_content = html_content.replace('src="Spectrum Logo.jpg"', f'src="{logo_data_uri}"')

    # Generate PDF
    success = False
    if WEASYPRINT_AVAILABLE:
        try:
            HTML(string=html_content, base_url=os.getcwd()).write_pdf(pdf_path)
            success = True
            print(f"✅ Certificate generated with WeasyPrint: {pdf_path}")
        except Exception as e:
            print(f"❌ WeasyPrint failed: {e}. Trying fallback...")
            success = generate_pdf_fallback(html_content, pdf_path)
    else:
        success = generate_pdf_fallback(html_content, pdf_path)
    
    if success:
        print(f"✅ Certificate generated: {pdf_path}")
    else:
        print(f"❌ Failed to generate certificate for {p['name']}")
        continue

    # Add entry to JSON
    data_dict[regd] = {
        "name": p["name"],
        "dept": p["dept"],
        "regd": p["regd"],
        "certificate": f"certs/{uid}.pdf"
    }

# -----------------------------
# Save data.json
# -----------------------------
with open(data_json_path, "w", encoding="utf-8") as f:
    json.dump(data_dict, f, indent=2, ensure_ascii=False)

print(f"✅ JSON file created: {data_json_path}")

