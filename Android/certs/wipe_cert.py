# certs/wipe_cert.py
from fpdf import FPDF
import os
import json
from datetime import datetime
import hashlib
import hmac

# Secret signing key (in real system, store securely!)
SECRET_KEY = b"SIH2K25_SUPER_SECRET_KEY"

def sign_data(data: dict) -> str:
    """Generate SHA256 HMAC signature from dict."""
    message = json.dumps(data, sort_keys=True).encode()
    return hmac.new(SECRET_KEY, message, hashlib.sha256).hexdigest()

def verify_signature(data: dict, signature: str) -> bool:
    """Verify digital signature."""
    expected = sign_data(data)
    return hmac.compare_digest(expected, signature)

def generate_certificate(device_info):
    """
    Generate JSON log and PDF certificate for wiped device/folder.
    Includes digital signature.
    """
    certs_folder = os.path.join(os.path.dirname(__file__))
    os.makedirs(certs_folder, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    json_path = os.path.join(certs_folder, f"wipe_cert_{timestamp}.json")
    pdf_path = os.path.join(certs_folder, f"wipe_cert_{timestamp}.pdf")

    if "passes" not in device_info:
        device_info["passes"] = 1

    # Create digital signature
    signature = sign_data(device_info)

    # Save JSON log with signature
    with open(json_path, "w") as jf:
        json.dump({"log_data": device_info, "digital_signature": signature}, jf, indent=4)

    # Map folder/disk type
    drive_type_raw = str(device_info.get("disk_type", "Unknown"))
    if drive_type_raw.lower() == "folder":
        display_drive_type = "Folder"
    elif drive_type_raw.lower() in ["hdd", "ssd", "disk"]:
        display_drive_type = "Disk"
    else:
        display_drive_type = "Unknown"

    # Generate PDF certificate
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "SIH2K25 Secure Wipe Certificate", ln=True, align="C")
    pdf.ln(10)
    pdf.set_font("Arial", "", 12)

    pdf.cell(0, 10, f"Device: {device_info.get('device_path', 'N/A')}", ln=True)
    pdf.cell(0, 10, f"Method: {device_info.get('wipe_method', 'N/A')}", ln=True)
    pdf.cell(0, 10, f"Status: {device_info.get('status', 'N/A')}", ln=True)
    pdf.cell(0, 10, f"Operating System: {device_info.get('os', 'N/A')}", ln=True)
    pdf.cell(0, 10, f"Tool Version: {device_info.get('tool_version', 'N/A')}", ln=True)
    pdf.cell(0, 10, f"SSD Vendor: {device_info.get('ssd_vendor', 'N/A')}", ln=True)
    pdf.cell(0, 10, f"Drive Type: {display_drive_type}", ln=True)
    pdf.cell(0, 10, f"Number of Passes: {device_info.get('passes', 1)}", ln=True)
    pdf.cell(0, 10, f"Timestamp: {timestamp}", ln=True)
    pdf.ln(10)

    # Embed signature
    pdf.set_font("Arial", "I", 10)
    pdf.multi_cell(0, 8, f"Digital Signature: {signature}")

    pdf.output(pdf_path)

    print(f"Certificate generated successfully!\nJSON log: {json_path}\nPDF certificate: {pdf_path}")
