from flask import Flask, render_template, request, redirect, flash, session, jsonify, send_file, url_for, Response
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from database import get_connection
from datetime import datetime, timedelta
import os
import random
import uuid
import io
import math
import smtplib
import zipfile
import requests
from email.mime.text import MIMEText
import json
from xml.sax.saxutils import escape

try:
    import cv2
    import mediapipe as mp
    COMPUTER_VISION_AVAILABLE = True
except Exception:
    cv2 = None
    mp = None
    COMPUTER_VISION_AVAILABLE = False
try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.utils import ImageReader
    REPORTLAB_AVAILABLE = True
except Exception:
    REPORTLAB_AVAILABLE = False

app = Flask(__name__)
app.secret_key = "ravi_jewellery_secret"

EMAIL_HOST = os.environ.get("EMAIL_HOST", "smtp.gmail.com")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", 587))
EMAIL_ADDRESS = os.environ.get("EMAIL_ADDRESS", "uttamthakur1411@gmail.com").strip()
EMAIL_PASSWORD = os.environ.get("EMAIL_PASSWORD", "Uttam thakur1411@#").strip()
EMAIL_USE_TLS = os.environ.get("EMAIL_USE_TLS", "True").lower() in ["true", "1", "yes"]
EMAIL_USE_SSL = os.environ.get("EMAIL_USE_SSL", "False").lower() in ["true", "1", "yes"]
GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET", "").strip()
GOOGLE_REDIRECT_URI = os.environ.get("GOOGLE_REDIRECT_URI", "").strip()
GITHUB_CLIENT_ID = os.environ.get("GITHUB_CLIENT_ID", "").strip()
GITHUB_CLIENT_SECRET = os.environ.get("GITHUB_CLIENT_SECRET", "").strip()
GITHUB_REDIRECT_URI = os.environ.get("GITHUB_REDIRECT_URI", "").strip()


def is_email_configured():
    return bool(EMAIL_ADDRESS and EMAIL_PASSWORD and "your-email" not in EMAIL_ADDRESS and "your-gmail-app-password" not in EMAIL_PASSWORD)


def calculate_totals(subtotal, coupon_code=None):
    subtotal = round(float(subtotal or 0), 2)
    discount = 0.0
    code = (coupon_code or "").strip().upper()
    if code == "ROYAL10":
        discount = round(subtotal * 0.10, 2)
    elif code == "GOLD15":
        discount = round(subtotal * 0.15, 2)

    discounted_subtotal = round(max(subtotal - discount, 0.0), 2)
    gst = round(subtotal * 0.03, 2)
    grand_total = round(discounted_subtotal + gst, 2)
    return subtotal, gst, discount, grand_total


def calculate_making_charge(gold_weight, gold_rate, making_charge, gst_percent=3):
    gold_value = float(gold_weight or 0) * float(gold_rate or 0)
    making_value = float(making_charge or 0)
    gst_value = (gold_value + making_value) * (float(gst_percent or 0) / 100)
    return round(gold_value + making_value + gst_value, 2)


def calculate_investment_value(initial_amount, years, annual_rate):
    principal = float(initial_amount or 0)
    duration = float(years or 0)
    rate = float(annual_rate or 0) / 100
    return round(principal * math.pow(1 + rate, duration), 2)


def get_pickup_status_display(status):
    normalized = (status or "requested").strip().lower().replace(" ", "_")
    mapping = {
        "requested": ("Requested", "warning"),
        "pickup_scheduled": ("Pickup Scheduled", "warning"),
        "picked_up": ("Picked Up", "info"),
        "in_transit": ("In Transit", "primary"),
        "completed": ("Completed", "success"),
        "rejected": ("Rejected", "danger"),
        "cancelled": ("Cancelled", "danger"),
        "pending": ("Pending", "warning"),
    }
    return mapping.get(normalized, ("Requested", "warning"))


def get_login_activity_records(cursor):
    try:
        cursor.execute("""
            SELECT user_id, full_name, email, mobile, password_hash, login_at, login_method, device_name, ip_address
            FROM user_login_activity
            ORDER BY login_at DESC
        """)
        return cursor.fetchall()
    except Exception:
        return []


def get_order_badge_class(status):
    value = (status or "").lower()
    if ("cancel" in value or "reject" in value) and "completed" not in value:
        return "bg-danger text-white"
    if "delivered" in value or "completed" in value or "pickup collected" in value:
        return "bg-success text-white"
    if any(term in value for term in ["pending", "requested"]):
        return "bg-warning text-dark"
    if any(term in value for term in ["confirmed", "packed", "shipped", "pickup", "in transit", "return", "refund", "exchange"]):
        return "bg-primary text-white"
    return "bg-secondary text-white"


def get_order_progress_steps(status):
    steps = [
        {"label": "Pending", "description": "Order received and awaiting confirmation."},
        {"label": "Confirmed", "description": "Order confirmed and now being prepared."},
        {"label": "Packed", "description": "Your jewellery is lovingly packed."},
        {"label": "Shipped", "description": "Shipment is on the way to your address."},
        {"label": "Delivered", "description": "Delivered safely to your doorstep."},
    ]
    value = (status or "").lower()
    current = 0
    if "delivered" in value or "completed" in value:
        current = 4
    elif "shipped" in value:
        current = 3
    elif "packed" in value:
        current = 2
    elif "confirmed" in value:
        current = 1
    elif "pending" in value:
        current = 0

    for index, step in enumerate(steps):
        if index < current:
            step["state"] = "completed"
        elif index == current:
            step["state"] = "active"
        else:
            step["state"] = "pending"
    return steps

app.jinja_env.globals["order_badge_class"] = get_order_badge_class


def mask_secret(value):
    if not value:
        return "—"
    text = str(value).strip()
    if len(text) <= 6:
        return "●●●●●●"
    if len(text) <= 12:
        return f"{text[:2]}●●●{text[-2:]}"
    return f"{text[:4]}●●●●{text[-4:]}"


app.jinja_env.globals["mask_secret"] = mask_secret


def get_admin_report_data(cursor):
    low_stock_products = []
    top_selling_products = []

    try:
        cursor.execute("""
            SELECT product_id, product_name, stock, price
            FROM products
            WHERE COALESCE(stock, 0) <= 5
            ORDER BY COALESCE(stock, 0) ASC, product_name ASC
        """)
        low_stock_products = cursor.fetchall()
    except Exception:
        low_stock_products = []

    try:
        cursor.execute("""
            SELECT p.product_name, COALESCE(SUM(oi.quantity), 0) AS sold
            FROM order_items oi
            JOIN products p ON p.product_id = oi.product_id
            GROUP BY p.product_id, p.product_name
            ORDER BY sold DESC, p.product_name ASC
            LIMIT 5
        """)
        top_selling_products = cursor.fetchall()
    except Exception:
        top_selling_products = []

    return low_stock_products, top_selling_products


def build_excel_report_bytes(rows):
    sheet_rows = []
    headers = ["Report", "Product", "Stock", "Units Sold", "Price"]
    sheet_rows.append(headers)
    for row in rows:
        sheet_rows.append([
            row.get("report_type", "Inventory"),
            row.get("product_name", ""),
            row.get("stock", ""),
            row.get("sold", ""),
            row.get("price", ""),
        ])

    rows_xml = []
    for row_index, row in enumerate(sheet_rows, start=1):
        cell_xml = []
        for col_index, value in enumerate(row, start=1):
            cell_type = "inlineStr" if isinstance(value, str) else "n"
            if isinstance(value, str):
                cell_value = f"<is><t>{escape(value)}</t></is>"
            else:
                cell_value = f"<v>{value}</v>"
            cell_xml.append(f'<c r="{chr(64 + col_index)}{row_index}" t="{cell_type}">{cell_value}</c>')
        rows_xml.append(f"<row r=\"{row_index}\">{' '.join(cell_xml)}</row>")

    worksheet = f"""<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>
    <worksheet xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\" xmlns:r=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships\">
      <sheetData>{''.join(rows_xml)}</sheetData>
    </worksheet>"""

    content_types = """<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>
    <Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\">
      <Default Extension=\"rels\" ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/>
      <Default Extension=\"xml\" ContentType=\"application/xml\"/>
      <Override PartName=\"/xl/workbook.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml\"/>
      <Override PartName=\"/xl/worksheets/sheet1.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml\"/>
      <Override PartName=\"/xl/styles.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml\"/>
    </Types>"""

    rels = """<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>
    <Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\">
      <Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument\" Target=\"xl/workbook.xml\"/>
    </Relationships>"""

    workbook = """<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>
    <workbook xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\" xmlns:r=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships\">
      <sheets>
        <sheet name=\"Admin Report\" sheetId=\"1\" r:id=\"rId1\"/>
      </sheets>
    </workbook>"""

    workbook_rels = """<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>
    <Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\">
      <Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet\" Target=\"worksheets/sheet1.xml\"/>
      <Relationship Id=\"rId2\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles\" Target=\"styles.xml\"/>
    </Relationships>"""

    styles = """<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>
    <styleSheet xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\">
      <fonts count=\"1\"><font><sz val=\"11\"/><name val=\"Calibri\"/></font></fonts>
      <fills count=\"1\"><fill><patternFill patternType=\"none\"/></fill></fills>
      <borders count=\"1\"><border/></borders>
      <cellStyleXfs count=\"1\"><xf numFmtId=\"0\" fontId=\"0\" fillId=\"0\" borderId=\"0\"/></cellStyleXfs>
      <cellXfs count=\"1\"><xf numFmtId=\"0\" fontId=\"0\" fillId=\"0\" borderId=\"0\"/></cellXfs>
      <cellStyles count=\"1\"><cellStyle name=\"Normal\" xfId=\"0\" builtinId=\"0\"/></cellStyles>
    </styleSheet>"""

    xlsx_buffer = io.BytesIO()
    with zipfile.ZipFile(xlsx_buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", rels)
        archive.writestr("xl/workbook.xml", workbook)
        archive.writestr("xl/_rels/workbook.xml.rels", workbook_rels)
        archive.writestr("xl/worksheets/sheet1.xml", worksheet)
        archive.writestr("xl/styles.xml", styles)
    return xlsx_buffer.getvalue()


def build_pdf_report_bytes(low_stock_products, top_selling_products):
    if REPORTLAB_AVAILABLE:
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = [Paragraph("Ravi Jewellery Admin Report", styles['Title']), Spacer(1, 12)]
        story.append(Paragraph("Low Stock Alerts", styles['Heading2']))
        if low_stock_products:
            data = [["Product", "Stock", "Price"]]
            for item in low_stock_products:
                data.append([item.get("product_name", ""), item.get("stock", ""), f"₹{item.get('price', 0)}"])
            story.append(Table(data, repeatRows=1))
        else:
            story.append(Paragraph("No low-stock products at the moment.", styles['BodyText']))
        story.append(Spacer(1, 12))
        story.append(Paragraph("Top Selling Products", styles['Heading2']))
        if top_selling_products:
            data = [["Product", "Units Sold"]]
            for item in top_selling_products:
                data.append([item.get("product_name", ""), item.get("sold", 0)])
            story.append(Table(data, repeatRows=1))
        else:
            story.append(Paragraph("No sales data available yet.", styles['BodyText']))
        doc.build(story)
        return buffer.getvalue()
        
    return b"%PDF-1.4\n%EOF"
def send_email_message(to_email, subject, body):
    message = MIMEText(body, "plain")
    message["Subject"] = subject
    message["From"] = EMAIL_ADDRESS
    message["To"] = to_email

    if not is_email_configured():
        print(f"[EMAIL CONFIG] Using local preview mode for {to_email}")
        print(f"[EMAIL PREVIEW] Subject: {subject}")
        print(f"[EMAIL PREVIEW] Body: {body}")
        return True

    try:
        if EMAIL_USE_SSL:
            with smtplib.SMTP_SSL(EMAIL_HOST, EMAIL_PORT) as server:
                server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
                server.sendmail(EMAIL_ADDRESS, to_email, message.as_string())
        else:
            with smtplib.SMTP(EMAIL_HOST, EMAIL_PORT) as server:
                server.ehlo()
                if EMAIL_USE_TLS:
                    server.starttls()
                    server.ehlo()
                server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
                server.sendmail(EMAIL_ADDRESS, to_email, message.as_string())
        return True
    except Exception as e:
        print(f"[EMAIL ERROR] Could not send to {to_email}: {e}")
        print(f"[EMAIL PREVIEW] Subject: {subject}")
        print(f"[EMAIL PREVIEW] Body: {body}")
        return True


def send_otp_message(to_email, otp_code, purpose="login"):
    subject = f"Ravi Jewellery {purpose}"
    body = (
        f"Your OTP is {otp_code}. Use this code to complete your request. "
        "The same code is valid for email/SMS/WhatsApp verification."
    )
    sent = send_email_message(to_email, subject, body)
    print(f"[SMS/WhatsApp simulation] To: {to_email}\nOTP: {otp_code}")
    return sent


def is_admin_access():
    if session.get("is_admin"):
        return True

    user_id = session.get("user_id")
    if not user_id:
        return False

    try:
        ensure_users_columns()
        conn = get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        cursor.execute("SELECT id, full_name, email, is_admin FROM users WHERE id=%s", (user_id,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        if user and (bool(user.get("is_admin")) or user.get("email") == "uttamsingh1411@gmail.com"):
            session["is_admin"] = True
            session["admin_name"] = user.get("full_name") or "Admin"
            return True
    except Exception:
        return False

    return False


def get_product_image_url(image_name):
    if not image_name:
        return url_for("static", filename="images/placeholder.jpg")

    candidates = []
    normalized = image_name.strip().replace("\\", "/")
    if normalized:
        # If the stored value already includes a folder path, try it directly.
        candidates.append(normalized)
        candidates.append(normalized.lstrip("/"))

        # Common fallback directories for product images.
        candidates.extend([
            f"images/{normalized}",
            f"images/products/{normalized}",
            f"uploads/{normalized}",
            f"css/images/product/{normalized}",
            f"css/images/{normalized}",
        ])

    for candidate in candidates:
        full_path = os.path.join(app.static_folder, candidate.replace("/", os.sep))
        if os.path.exists(full_path):
            return url_for("static", filename=candidate)

    fallback_paths = [
        "css/images/product/diamond_ring.jpg",
        "css/images/product/necklace.jpg",
        "css/images/product/ring.jpg",
        "css/images/product/bracelet.jpg",
    ]
    for fallback in fallback_paths:
        if os.path.exists(os.path.join(app.static_folder, fallback.replace("/", os.sep))):
            return url_for("static", filename=fallback)

    return url_for("static", filename="images/placeholder.jpg")


def get_custom_design_image_url(image_value):
    if not image_value:
        return ""

    normalized = str(image_value).strip().replace("\\", "/")
    if not normalized:
        return ""

    normalized = normalized.lstrip("/")
    if normalized.startswith("static/"):
        normalized = normalized[len("static/"):]
    if normalized.startswith("uploads/"):
        normalized = normalized[len("uploads/"):]

    candidates = []
    if normalized:
        candidates.append(normalized)
        candidates.append(f"uploads/{normalized}")
        candidates.append(f"uploads/custom_designs/{os.path.basename(normalized)}")
        candidates.append(os.path.basename(normalized))

    for candidate in candidates:
        full_path = os.path.join(app.static_folder, candidate.replace("/", os.sep))
        if os.path.exists(full_path):
            return url_for("static", filename=candidate)

    return ""


app.jinja_env.globals["product_image_url"] = lambda image_name: get_product_image_url(image_name)
app.jinja_env.globals["get_custom_design_image_url"] = lambda image_name: get_custom_design_image_url(image_name)


def ensure_users_columns():
    conn = get_connection()
    if conn is None:
        return False
    cursor = conn.cursor()
    cursor.execute("SHOW COLUMNS FROM users")
    columns = {col["Field"] for col in cursor.fetchall()}
    if "profile_photo" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN profile_photo VARCHAR(255) DEFAULT NULL")
    if "address" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN address TEXT")
    if "otp_code" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN otp_code VARCHAR(10) DEFAULT NULL")
    if "otp_expires_at" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN otp_expires_at DATETIME DEFAULT NULL")
    if "reset_code" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN reset_code VARCHAR(10) DEFAULT NULL")
    if "reset_expires_at" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN reset_expires_at DATETIME DEFAULT NULL")
    if "email_verified" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN email_verified TINYINT(1) DEFAULT 0")
    if "verification_token" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN verification_token VARCHAR(255) DEFAULT NULL")
    if "is_admin" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN is_admin TINYINT(1) DEFAULT 0")
    if "last_seen" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN last_seen DATETIME DEFAULT NULL")
    if "last_login_at" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN last_login_at DATETIME DEFAULT NULL")
    if "login_count" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN login_count INT DEFAULT 0")
    if "last_login_ip" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN last_login_ip VARCHAR(50) DEFAULT NULL")
    if "last_login_device" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN last_login_device VARCHAR(255) DEFAULT NULL")
    if "auth_provider" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN auth_provider VARCHAR(20) DEFAULT NULL")
    conn.commit()
    cursor.close()
    conn.close()
    return True


def ensure_login_activity_table():
    conn = get_connection()
    if conn is None:
        return False
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_login_activity (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            full_name VARCHAR(255),
            email VARCHAR(255),
            mobile VARCHAR(20),
            password_hash VARCHAR(255),
            login_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            login_method VARCHAR(30) DEFAULT 'email_password',
            device_name VARCHAR(255) DEFAULT NULL,
            ip_address VARCHAR(50) DEFAULT NULL,
            user_agent TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()
    return True


def record_user_login(user, password_hash, login_method="email_password"):
    try:
        ensure_users_columns()
        ensure_login_activity_table()
        conn = get_connection()
        if conn is None:
            return False
        cursor = conn.cursor()
        login_at = datetime.now()
        device_name = ""
        user_agent = request.headers.get("User-Agent", "") or ""
        if "Windows" in user_agent:
            device_name = "Windows Desktop"
        elif "Mac" in user_agent:
            device_name = "Mac Desktop"
        elif "Android" in user_agent:
            device_name = "Android Device"
        elif "iPhone" in user_agent or "iPad" in user_agent:
            device_name = "iPhone / iPad"
        elif user_agent:
            device_name = "Mobile / Other"
        else:
            device_name = "Unknown Device"

        cursor.execute("""
            UPDATE users
            SET last_seen=%s,
                last_login_at=%s,
                login_count=COALESCE(login_count, 0) + 1,
                last_login_ip=%s,
                last_login_device=%s
            WHERE id=%s
        """, (login_at, login_at, request.remote_addr or "unknown", device_name, user["id"]))
        cursor.execute("""
            INSERT INTO user_login_activity (
                user_id, full_name, email, mobile, password_hash, login_at, login_method, device_name, ip_address, user_agent
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            user["id"],
            user.get("full_name") or "",
            user.get("email") or "",
            user.get("mobile") or "",
            password_hash or user.get("password") or "",
            login_at,
            login_method,
            device_name,
            request.remote_addr or "unknown",
            user_agent,
        ))
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Exception as exc:
        print("[LOGIN ACTIVITY ERROR]", exc)
        return False


def ensure_wishlist_table():
    conn = get_connection()
    if conn is None:
        return False
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS wishlist (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            product_id INT NOT NULL
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()
    return True


def ensure_products_columns():
    conn = get_connection()
    if conn is None:
        return False
    cursor = conn.cursor()
    cursor.execute("SHOW COLUMNS FROM products")
    columns = {col["Field"] for col in cursor.fetchall()}
    if "description" not in columns:
        cursor.execute("ALTER TABLE products ADD COLUMN description TEXT")
    if "category" not in columns:
        cursor.execute("ALTER TABLE products ADD COLUMN category VARCHAR(100)")
    if "weight" not in columns:
        cursor.execute("ALTER TABLE products ADD COLUMN weight VARCHAR(50)")
    if "purity" not in columns:
        cursor.execute("ALTER TABLE products ADD COLUMN purity VARCHAR(50)")
    if "image" not in columns:
        cursor.execute("ALTER TABLE products ADD COLUMN image VARCHAR(255)")
    if "metal_type" not in columns:
        cursor.execute("ALTER TABLE products ADD COLUMN metal_type VARCHAR(50)")
    if "gemstone" not in columns:
        cursor.execute("ALTER TABLE products ADD COLUMN gemstone VARCHAR(50)")
    if "occasion" not in columns:
        cursor.execute("ALTER TABLE products ADD COLUMN occasion VARCHAR(50)")
    if "gender" not in columns:
        cursor.execute("ALTER TABLE products ADD COLUMN gender VARCHAR(20)")
    if "rating" not in columns:
        cursor.execute("ALTER TABLE products ADD COLUMN rating DECIMAL(3,1) DEFAULT 4.5")
    if "stock" not in columns:
        cursor.execute("ALTER TABLE products ADD COLUMN stock INT DEFAULT 10")
    conn.commit()
    cursor.close()
    conn.close()
    return True


def ensure_return_requests_table():
    conn = get_connection()
    if conn is None:
        return False

    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS return_requests (
            id INT AUTO_INCREMENT PRIMARY KEY,
            order_id INT NOT NULL,
            user_id INT NOT NULL,
            request_type VARCHAR(20) NOT NULL DEFAULT 'return',
            request_option VARCHAR(20) NOT NULL DEFAULT 'refund',
            reason TEXT,
            feedback TEXT,
            image_path VARCHAR(255),
            pickup_status VARCHAR(30) NOT NULL DEFAULT 'requested',
            admin_note TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("SHOW COLUMNS FROM return_requests")
    columns = {col["Field"] for col in cursor.fetchall()}

    if "request_option" not in columns:
        cursor.execute("ALTER TABLE return_requests ADD COLUMN request_option VARCHAR(20) NOT NULL DEFAULT 'refund'")
    if "reason" not in columns:
        cursor.execute("ALTER TABLE return_requests ADD COLUMN reason TEXT")
    if "feedback" not in columns:
        cursor.execute("ALTER TABLE return_requests ADD COLUMN feedback TEXT")
    if "image_path" not in columns:
        cursor.execute("ALTER TABLE return_requests ADD COLUMN image_path VARCHAR(255)")
    if "pickup_status" not in columns:
        cursor.execute("ALTER TABLE return_requests ADD COLUMN pickup_status VARCHAR(30) NOT NULL DEFAULT 'requested'")
    if "admin_note" not in columns:
        cursor.execute("ALTER TABLE return_requests ADD COLUMN admin_note TEXT")

    conn.commit()
    cursor.close()
    conn.close()
    return True


def ensure_reservations_table():
    conn = get_connection()
    if conn is None:
        return False

    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reservations (
            id INT AUTO_INCREMENT PRIMARY KEY,
            product_id INT NOT NULL,
            user_id INT NOT NULL,
            quantity INT NOT NULL DEFAULT 1,
            status VARCHAR(30) NOT NULL DEFAULT 'reserved',
            reserved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP NOT NULL,
            admin_note TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        ) ENGINE=InnoDB
    """)

    cursor.execute("SHOW COLUMNS FROM reservations")
    columns = {col["Field"] for col in cursor.fetchall()}

    if "quantity" not in columns:
        cursor.execute("ALTER TABLE reservations ADD COLUMN quantity INT NOT NULL DEFAULT 1")
    if "status" not in columns:
        cursor.execute("ALTER TABLE reservations ADD COLUMN status VARCHAR(30) NOT NULL DEFAULT 'reserved'")
    if "reserved_at" not in columns:
        cursor.execute("ALTER TABLE reservations ADD COLUMN reserved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    if "expires_at" not in columns:
        cursor.execute("ALTER TABLE reservations ADD COLUMN expires_at TIMESTAMP NOT NULL")
    if "admin_note" not in columns:
        cursor.execute("ALTER TABLE reservations ADD COLUMN admin_note TEXT")
    if "created_at" not in columns:
        cursor.execute("ALTER TABLE reservations ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    if "updated_at" not in columns:
        cursor.execute("ALTER TABLE reservations ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP")

    conn.commit()
    cursor.close()
    conn.close()
    return True


def cleanup_expired_reservations():
    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor()
    cursor.execute("UPDATE reservations SET status='expired' WHERE status='reserved' AND expires_at <= NOW()")
    conn.commit()
    cursor.close()
    conn.close()


def ensure_gold_rates_table():
    conn = get_connection()
    if conn is None:
        return False
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS gold_rates (
            id INT AUTO_INCREMENT PRIMARY KEY,
            metal VARCHAR(20) NOT NULL,
            label VARCHAR(50) NOT NULL,
            rate DECIMAL(10,2) NOT NULL DEFAULT 0.00,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        ) ENGINE=InnoDB
    """)
    cursor.execute("SELECT COUNT(*) AS count FROM gold_rates")
    count_row = cursor.fetchone()
    if count_row and count_row.get("count", 0) == 0:
        cursor.execute("INSERT INTO gold_rates (metal, label, rate) VALUES (%s, %s, %s)", ("22k", "22K Gold", 8950))
        cursor.execute("INSERT INTO gold_rates (metal, label, rate) VALUES (%s, %s, %s)", ("24k", "24K Gold", 9750))
        cursor.execute("INSERT INTO gold_rates (metal, label, rate) VALUES (%s, %s, %s)", ("18k", "18K Gold", 7200))
    conn.commit()
    cursor.close()
    conn.close()
    return True


def ensure_order_tables():
    conn = get_connection()
    if conn is None:
        return False

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            total_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00,
            status VARCHAR(30) NOT NULL DEFAULT 'Confirmed',
            payment_method VARCHAR(20) NOT NULL DEFAULT 'COD',
            shipping_name VARCHAR(100),
            phone VARCHAR(20),
            email VARCHAR(100),
            address TEXT,
            city VARCHAR(100),
            pincode VARCHAR(20),
            order_number VARCHAR(50) UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("SHOW COLUMNS FROM orders")
    order_columns = {col["Field"] for col in cursor.fetchall()}

    if "order_number" not in order_columns:
        cursor.execute("ALTER TABLE orders ADD COLUMN order_number VARCHAR(50) UNIQUE")
    if "payment_method" not in order_columns:
        cursor.execute("ALTER TABLE orders ADD COLUMN payment_method VARCHAR(20) NOT NULL DEFAULT 'COD'")
    if "shipping_name" not in order_columns:
        cursor.execute("ALTER TABLE orders ADD COLUMN shipping_name VARCHAR(100)")
    if "phone" not in order_columns:
        cursor.execute("ALTER TABLE orders ADD COLUMN phone VARCHAR(20)")
    if "email" not in order_columns:
        cursor.execute("ALTER TABLE orders ADD COLUMN email VARCHAR(100)")
    if "address" not in order_columns:
        cursor.execute("ALTER TABLE orders ADD COLUMN address TEXT")
    if "city" not in order_columns:
        cursor.execute("ALTER TABLE orders ADD COLUMN city VARCHAR(100)")
    if "pincode" not in order_columns:
        cursor.execute("ALTER TABLE orders ADD COLUMN pincode VARCHAR(20)")
    if "created_at" not in order_columns:
        cursor.execute("ALTER TABLE orders ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    if "total_amount" not in order_columns:
        cursor.execute("ALTER TABLE orders ADD COLUMN total_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00")
    if "coupon_code" not in order_columns:
        cursor.execute("ALTER TABLE orders ADD COLUMN coupon_code VARCHAR(50) DEFAULT NULL")
    if "discount_amount" not in order_columns:
        cursor.execute("ALTER TABLE orders ADD COLUMN discount_amount DECIMAL(10,2) DEFAULT 0.00")
    if "shipping_charge" not in order_columns:
        cursor.execute("ALTER TABLE orders ADD COLUMN shipping_charge DECIMAL(10,2) DEFAULT 0.00")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INT AUTO_INCREMENT PRIMARY KEY,
            order_id INT NOT NULL,
            product_id INT NOT NULL,
            quantity INT NOT NULL DEFAULT 1,
            price DECIMAL(10,2) NOT NULL DEFAULT 0.00
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()
    return True


def generate_order_number():
    today = datetime.now().strftime("%Y%m%d")
    suffix = uuid.uuid4().hex[:6].upper()
    return f"RJ-{today}-{suffix}"

UPLOAD_FOLDER = os.path.join(app.static_folder, "uploads")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "returns"), exist_ok=True)
os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "custom_designs"), exist_ok=True)


def ensure_reviews_table():
    conn = get_connection()
    if conn is None:
        return False
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INT AUTO_INCREMENT PRIMARY KEY,
            product_id INT NOT NULL,
            user_id INT,
            name VARCHAR(255),
            rating INT NOT NULL,
            comment TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB
    """)
    conn.commit()
    cursor.close()
    conn.close()
    return True


def ensure_password_change_requests_table():
    conn = get_connection()
    if conn is None:
        return False
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS password_change_requests (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT,
        email VARCHAR(255),
        new_password_hash VARCHAR(255),
        status VARCHAR(20) DEFAULT 'pending',
        admin_note TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
    ) ENGINE=InnoDB
    """)
    conn.commit()
    cur.close()
    conn.close()
    return True


def ensure_custom_design_requests_table():
    """Create or migrate the custom_design_requests table so the app can read and write requests reliably."""
    conn = get_connection()
    if conn is None:
        return False
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS custom_design_requests (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT DEFAULT NULL,
            sketch_image VARCHAR(255),
            reference_image VARCHAR(255),
            description TEXT,
            budget DECIMAL(10,2) DEFAULT 0.00,
            jewelry_type VARCHAR(255),
            status VARCHAR(50) DEFAULT 'Pending',
            admin_quote DECIMAL(10,2) DEFAULT NULL,
            admin_notes TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB
    """)

    try:
        cursor.execute("SHOW COLUMNS FROM custom_design_requests")
        cols = {row['Field'] for row in cursor.fetchall()}

        expected_columns = [
            ("user_id", "INT DEFAULT NULL"),
            ("sketch_image", "VARCHAR(255)"),
            ("reference_image", "VARCHAR(255)"),
            ("description", "TEXT"),
            ("budget", "DECIMAL(10,2) DEFAULT 0.00"),
            ("jewelry_type", "VARCHAR(255)"),
            ("status", "VARCHAR(50) DEFAULT 'Pending'"),
            ("admin_quote", "DECIMAL(10,2) DEFAULT NULL"),
            ("admin_notes", "TEXT"),
            ("created_at", "DATETIME DEFAULT CURRENT_TIMESTAMP"),
        ]

        for column_name, definition in expected_columns:
            if column_name not in cols:
                try:
                    cursor.execute(f"ALTER TABLE custom_design_requests ADD COLUMN {column_name} {definition}")
                except Exception:
                    pass

        conn.commit()
    except Exception:
        pass

    cursor.close()
    conn.close()
    return True


def ensure_appointment_bookings_table():
    """Create the appointment booking table for in-store consultation requests."""
    conn = get_connection()
    if conn is None:
        return False
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointment_bookings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            customer_name VARCHAR(255) NOT NULL,
            email VARCHAR(255) NOT NULL,
            phone VARCHAR(30) NOT NULL,
            preferred_date DATE NOT NULL,
            preferred_time VARCHAR(20) NOT NULL,
            notes TEXT,
            status VARCHAR(50) DEFAULT 'Pending',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB
    """)

    try:
        cursor.execute("SHOW COLUMNS FROM appointment_bookings")
        cols = {row['Field'] for row in cursor.fetchall()}
        expected_columns = [
            ("customer_name", "VARCHAR(255) NOT NULL"),
            ("email", "VARCHAR(255) NOT NULL"),
            ("phone", "VARCHAR(30) NOT NULL"),
            ("preferred_date", "DATE NOT NULL"),
            ("preferred_time", "VARCHAR(20) NOT NULL"),
            ("notes", "TEXT"),
            ("status", "VARCHAR(50) DEFAULT 'Pending'"),
            ("created_at", "DATETIME DEFAULT CURRENT_TIMESTAMP"),
        ]
        for column_name, definition in expected_columns:
            if column_name not in cols:
                try:
                    cursor.execute(f"ALTER TABLE appointment_bookings ADD COLUMN {column_name} {definition}")
                except Exception:
                    pass
        conn.commit()
    except Exception:
        pass

    cursor.close()
    conn.close()
    return True

# Helper function: Ensure requests table exists
def ensure_password_change_requests_table():
    conn = get_connection()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS password_change_requests (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    email VARCHAR(255) NOT NULL,
                    new_password_hash VARCHAR(255) NOT NULL,
                    status VARCHAR(50) DEFAULT 'pending',
                    admin_note TEXT DEFAULT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            cur.close()
        except Exception as e:
            print("[DB ERROR] Table creation failed:", e)
        finally:
            conn.close()


@app.route('/forgot_password', methods=['GET', 'POST'])
@app.route('/request_password_change', methods=['GET', 'POST'])
def request_password_change():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        new_password = request.form.get('new_password', '')
        confirm = request.form.get('confirm_password', '')

        if not email or not new_password or new_password != confirm:
            flash('Please provide matching password and confirmation.', 'danger')
            return redirect('/request_password_change')

        conn = get_connection()
        if conn is None:
            flash('Database connection failed.', 'danger')
            return redirect('/login')

        try:
            # Dictionary cursor safely retrieve karne ke liye
            cur = conn.cursor(dictionary=True) if hasattr(conn, 'cursor') else conn.cursor()
            cur.execute('SELECT id, email FROM users WHERE LOWER(email)=%s', (email,))
            user = cur.fetchone()

            if not user:
                flash('No account found for that email.', 'warning')
                cur.close()
                conn.close()
                return redirect('/request_password_change')

            # Extract user attributes safely
            user_id = user['id'] if isinstance(user, dict) else user[0]
            user_email = user['email'] if isinstance(user, dict) else user[1]

            ensure_password_change_requests_table()
            hashed = generate_password_hash(new_password)

            cur.execute(
                'INSERT INTO password_change_requests (user_id, email, new_password_hash, status) VALUES (%s, %s, %s, %s)',
                (user_id, user_email, hashed, 'pending')
            )
            conn.commit()
            cur.close()
            conn.close()

            flash('Password change request submitted. An admin will review it shortly.', 'success')
            return redirect('/login')

        except Exception as e:
            if conn:
                conn.close()
            print("[RESET REQ ERROR]", e)
            flash('Something went wrong. Please try again.', 'danger')
            return redirect('/request_password_change')

    return render_template('request_password_change.html')


@app.route('/admin/update_password_request/<int:req_id>', methods=['POST'])
def admin_update_password_request(req_id):
    if not is_admin_access():
        return redirect('/admin_login')

    action = request.form.get('action')
    admin_note = request.form.get('admin_note', '')

    ensure_password_change_requests_table()
    conn = get_connection()
    if conn is None:
        flash('Database connection failed.', 'danger')
        return redirect('/admin')

    try:
        cur = conn.cursor(dictionary=True) if hasattr(conn, 'cursor') else conn.cursor()
        cur.execute('SELECT * FROM password_change_requests WHERE id=%s', (req_id,))
        req = cur.fetchone()

        if not req:
            flash('Request not found', 'danger')
            cur.close()
            conn.close()
            return redirect('/admin')

        # Safely extract dictionary or tuple fields
        if isinstance(req, dict):
            req_user_id = req['user_id']
            req_email = req['email']
            req_hash = req['new_password_hash']
        else:
            # Table indexing: 0=id, 1=user_id, 2=email, 3=new_password_hash
            req_user_id = req[1]
            req_email = req[2]
            req_hash = req[3]

        if action == 'approve':
            try:
                # Password column aur password_hash dono me safety check
                try:
                    cur.execute('UPDATE users SET password=%s WHERE id=%s', (req_hash, req_user_id))
                except Exception:
                    cur.execute('UPDATE users SET password_hash=%s WHERE id=%s', (req_hash, req_user_id))

                cur.execute('UPDATE password_change_requests SET status=%s, admin_note=%s WHERE id=%s', ('approved', admin_note, req_id))
                conn.commit()

                # Email sending with safe fallbacks
                try:
                    send_email_message(req_email, 'Password Change Approved', 'Your password change request has been approved by admin. You can now login with your new password.')
                except Exception as e:
                    print('[EMAIL ERROR]', e)

                flash('Password change approved and user notified.', 'success')

            except Exception as e:
                conn.rollback()
                flash('Could not apply password change: ' + str(e), 'danger')

        elif action == 'reject':
            cur.execute('UPDATE password_change_requests SET status=%s, admin_note=%s WHERE id=%s', ('rejected', admin_note, req_id))
            conn.commit()

            try:
                send_email_message(req_email, 'Password Change Rejected', 'Your password change request was rejected by admin. Please contact support.')
            except Exception as e:
                print('[EMAIL ERROR]', e)

            flash('Password change request rejected.', 'info')

        else:
            flash('Unknown action', 'warning')

        cur.close()
        conn.close()

    except Exception as e:
        if conn:
            conn.close()
        print("[ADMIN ACTION ERROR]", e)
        flash('An error occurred while updating the request.', 'danger')

    return redirect('/admin')

@app.route('/certificate/<int:product_id>.pdf')
def certificate_pdf(product_id):
    if not REPORTLAB_AVAILABLE:
        return "PDF generation library not installed. Install reportlab via 'pip install reportlab'", 500

    conn = get_connection()
    if conn is None:
        return "Database connection failed", 500
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE product_id=%s", (product_id,))
    product = cursor.fetchone()
    cursor.close()
    conn.close()
    if not product:
        return "Product not found", 404

    # Shop details (customize as needed)
    shop_name = os.environ.get('SHOP_NAME', 'Ravi Jewellers')
    shop_phone = os.environ.get('SHOP_PHONE', '9026522219 / 8127883974')
    shop_address = os.environ.get('SHOP_ADDRESS', '91/60, Lok Colony, Chinhat, Lucknow')

    # Banner image path: place your provided banner at static/images/certificate_banner.jpg
    banner_path = os.path.join(app.static_folder, 'images', 'certificate_banner.jpg')
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Draw banner if available
    try:
        if os.path.exists(banner_path):
            img = ImageReader(banner_path)
            c.drawImage(img, 40, height - 160, width=width-80, height=120, preserveAspectRatio=True, mask='auto')
    except Exception as e:
        print('[CERT BANNER ERROR]', e)

    # Certificate title
    c.setFont('Helvetica-Bold', 18)
    c.drawCentredString(width/2, height - 200, f"Diamond Certificate")

    # Product details box
    c.setFont('Helvetica', 12)
    y = height - 240
    lines = [
        f"Product: {product.get('product_name')}",
        f"Weight: {product.get('weight') or 'N/A'}",
        f"Purity: {product.get('purity') or 'N/A'}",
        f"Hallmark: {product.get('hallmark') or 'Govt. Hallmark'}",
        f"Price: ₹{product.get('price')}",
    ]
    for line in lines:
        c.drawString(60, y, line)
        y -= 18

    y -= 8
    c.drawString(60, y, f"Certificate ID: CERT-{product_id}-{uuid.uuid4().hex[:6].upper()}")
    y -= 18
    c.drawString(60, y, f"Issued On: {datetime.utcnow().strftime('%d %b %Y')}")

    # Shop info
    y -= 40
    c.setFont('Helvetica-Bold', 13)
    c.drawString(60, y, shop_name)
    y -= 16
    c.setFont('Helvetica', 11)
    c.drawString(60, y, f"Contact: {shop_phone}")
    y -= 14
    c.drawString(60, y, f"Address: {shop_address}")

    # Optionally add product image
    try:
        prod_img = None
        if product.get('image'):
            candidate = os.path.join(app.static_folder, 'images', product.get('image'))
            if os.path.exists(candidate):
                prod_img = ImageReader(candidate)
        if prod_img:
            c.drawImage(prod_img, width - 200, 120, width=140, height=140, preserveAspectRatio=True, mask='auto')
    except Exception as e:
        print('[CERT PROD IMG ERROR]', e)

    c.showPage()
    c.save()
    buffer.seek(0)
    return send_file(buffer, mimetype='application/pdf', as_attachment=True, download_name=f'certificate_{product_id}.pdf')


@app.route('/add_review/<int:product_id>', methods=['POST'])
def add_review_disabled(product_id):
    # Review submission has been disabled by site admin.
    flash('Review submission is temporarily disabled.', 'warning')
    return redirect(url_for('product_detail', id=product_id))


@app.context_processor
def inject_common_data():
    cart_count = 0
    wishlist_count = 0
    user = None
    if "user_id" in session:
        ensure_users_columns()
        conn = get_connection()
        if conn is not None:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) AS total FROM cart WHERE user_id=%s", (session["user_id"],))
            result = cursor.fetchone()
            cart_count = result["total"] if result and result["total"] is not None else 0
            cursor.execute("SELECT COUNT(*) AS total FROM wishlist WHERE user_id=%s", (session["user_id"],))
            wishlist_result = cursor.fetchone()
            wishlist_count = wishlist_result["total"] if wishlist_result and wishlist_result["total"] is not None else 0

            cursor.execute("SHOW COLUMNS FROM users")
            columns = {col["Field"] for col in cursor.fetchall()}
            select_fields = ["id", "full_name", "email", "mobile"]
            if "address" in columns:
                select_fields.append("address")
            if "profile_photo" in columns:
                select_fields.append("profile_photo")

            cursor.execute(f"SELECT {', '.join(select_fields)} FROM users WHERE id=%s", (session["user_id"],))
            user = cursor.fetchone()
            cursor.close()
            conn.close()
    shop_name = os.environ.get('SHOP_NAME', 'Ravi Jewellers')
    shop_phone = os.environ.get('SHOP_PHONE', '9026522219 / 8127883974')
    shop_address = os.environ.get('SHOP_ADDRESS', '91/60, Lok Colony, Chinhat, Lucknow')
    return {"cart_count": cart_count, "wishlist_count": wishlist_count, "current_user": user, "applied_coupon": session.get("applied_coupon", ""), "shop_name": shop_name, "shop_phone": shop_phone, "shop_address": shop_address}


@app.before_request
def enforce_session_timeout():
    if request.endpoint in {"static"}:
        return None
    if request.path.startswith("/static"):
        return None
    allowed_paths = {
        "/login",
        "/register",
        "/request_otp",
        "/otp_login",
        "/admin_login",
        "/admin_login_submit",
        "/verify_email",
        "/search_suggestions",
    }
    if request.path in allowed_paths or request.path.startswith("/verify_email/"):
        return None

    if "user_id" in session:
        last_seen = session.get("last_seen")
        if last_seen and datetime.now() - datetime.fromtimestamp(last_seen) > timedelta(minutes=30):
            session.clear()
            flash("Your session expired. Please sign in again.", "warning")
            return redirect("/login")
        session["last_seen"] = int(datetime.now().timestamp())

    if request.path.startswith("/admin") and not is_admin_access():
        if request.path != "/admin_login" and request.path != "/admin_login_submit":
            return redirect("/admin_login")


# ==========================
# HOME PAGE
# ==========================
@app.route("/")
def home():
    try:
        ensure_products_columns()
        ensure_appointment_bookings_table()
        conn = get_connection()
        if conn is None:
            products = []
        else:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products ORDER BY product_id DESC LIMIT 8")
            products = cursor.fetchall()
            cursor.close()
            conn.close()
    except Exception as exc:
        print("Home route error:", exc)
        products = []

    today_date = datetime.now().date().strftime("%Y-%m-%d")
    return render_template("index.html", products=products, today_date=today_date)


@app.route("/custom_designer")
def custom_designer():
    return render_template("custom_designer.html")


@app.route("/ring_size_finder")
def ring_size_finder():
    return render_template("ring_size_finder.html")


@app.route("/ai_gift_finder")
def ai_gift_finder():
    return render_template("ai_gift_finder.html")


@app.route("/virtual_try_on")
def virtual_try_on():
    return render_template("virtual_try_on.html", camera_available=COMPUTER_VISION_AVAILABLE)


@app.route("/virtual_try_on_stream")
def virtual_try_on_stream():
    item = (request.args.get("item") or "earrings").lower()
    if not COMPUTER_VISION_AVAILABLE or cv2 is None or mp is None:
        return Response("Camera support is not available yet. Please install opencv-python and mediapipe.", mimetype="text/plain")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return Response("Unable to access the webcam. Please allow camera permissions and try again.", mimetype="text/plain")

    face_mesh = mp.solutions.face_mesh.FaceMesh(
        static_image_mode=False,
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    )

    def draw_overlay(frame, landmark, overlay_type):
        h, w, _ = frame.shape
        x = int(landmark.x * w)
        y = int(landmark.y * h)

        if overlay_type == "earrings":
            cv2.ellipse(frame, (x, y), (24, 16), 0, 0, 360, (229, 192, 123), 3)
            cv2.circle(frame, (x - 10, y - 2), 6, (255, 255, 255), -1)
            cv2.circle(frame, (x + 10, y - 2), 6, (255, 255, 255), -1)
        elif overlay_type == "necklace":
            cv2.line(frame, (x - 32, y + 6), (x + 32, y + 6), (255, 215, 0), 4)
            cv2.circle(frame, (x, y + 6), 10, (255, 255, 255), -1)
        elif overlay_type == "ring":
            cv2.circle(frame, (x, y), 18, (255, 215, 0), 3)
            cv2.circle(frame, (x, y), 8, (255, 255, 255), -1)

    def generate_frames():
        try:
            while True:
                success, frame = cap.read()
                if not success:
                    break

                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = face_mesh.process(rgb)

                if results.multi_face_landmarks:
                    for landmarks in results.multi_face_landmarks:
                        h, w, _ = frame.shape
                        if item == "earrings":
                            left_ear = landmarks.landmark[234]
                            right_ear = landmarks.landmark[454]
                            draw_overlay(frame, left_ear, "earrings")
                            draw_overlay(frame, right_ear, "earrings")
                        elif item == "necklace":
                            chin = landmarks.landmark[152]
                            draw_overlay(frame, chin, "necklace")
                        elif item == "ring":
                            nose = landmarks.landmark[1]
                            draw_overlay(frame, nose, "ring")

                ret, buffer = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
                if not ret:
                    continue
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        finally:
            cap.release()
            face_mesh.close()

    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

# ==========================
# REGISTER PAGE
# ==========================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        fullname = request.form.get("fullname")
        email = request.form.get("email")
        mobile = request.form.get("mobile")
        password = request.form.get("password")
        gender = request.form.get("gender")

        try:
            ensure_users_columns()
            conn = get_connection()
            if conn is None:
                flash("Database Connection Failed!", "danger")
                return redirect("/register")

            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
            user = cursor.fetchone()

            if user:
                flash("Email Already Registered!", "danger")
                cursor.close()
                conn.close()
                return redirect("/register")

            hashed_password = generate_password_hash(password)
            verification_token = uuid.uuid4().hex
            cursor.execute("""
                INSERT INTO users (full_name, email, mobile, password, gender, email_verified, verification_token, created_at, last_seen)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (fullname, email, mobile, hashed_password, gender, 0, verification_token, datetime.now(), datetime.now()))
            conn.commit()
            cursor.close()
            conn.close()

            verification_url = url_for("verify_email", token=verification_token, _external=True)
            send_email_message(email, "Verify your Ravi Jewellery account", f"Use this verification link: {verification_url}")
            flash("Registration successful. A verification link was prepared for your email.", "success")
            return redirect("/login")

        except Exception as e:
            print("ERROR :", e)
            flash(str(e), "danger")
            return redirect("/register")

    return render_template("register.html")

# ==========================
# LOGIN PAGE
# ==========================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        try:
            ensure_users_columns()
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
            user = cursor.fetchone()

            if user:
                if check_password_hash(user["password"], password):
                    session["user_id"] = user["id"]
                    session["user_name"] = user["full_name"]
                    session["last_seen"] = int(datetime.now().timestamp())
                    session.pop("applied_coupon", None)
                    cursor.execute("UPDATE users SET last_seen=%s WHERE id=%s", (datetime.now(), user["id"]))
                    conn.commit()
                    record_user_login(user, user["password"], "email_password")

                    flash("Login Successful!", "success")
                    cursor.close()
                    conn.close()
                    return redirect("/dashboard")
                else:
                    flash("Incorrect Password!", "danger")
            else:
                flash("Email not found!", "danger")

            cursor.close()
            conn.close()

        except Exception as e:
            print(e)
            flash(str(e), "danger")

    return render_template("login.html")


@app.route("/request_otp", methods=["POST"])
def request_otp():
    email = request.form.get("email", "").strip()
    try:
        ensure_users_columns()
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()
        if user:
            otp_code = f"{random.randint(100000, 999999)}"
            expiry = datetime.now() + timedelta(minutes=10)
            cursor.execute("UPDATE users SET otp_code=%s, otp_expires_at=%s WHERE id=%s", (otp_code, expiry, user["id"]))
            conn.commit()
            send_otp_message(email, otp_code, "OTP Login")
            session["otp_email"] = email
            flash("A secure OTP has been generated for your account.", "info")
        else:
            flash("Email not found!", "danger")
        cursor.close()
        conn.close()
    except Exception as e:
        flash(str(e), "danger")
    return redirect("/login")


@app.route("/otp_login", methods=["POST"])
def otp_login():
    email = request.form.get("email", "").strip()
    otp = request.form.get("otp", "").strip()
    try:
        ensure_users_columns()
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()
        if user and user["otp_code"] and user["otp_expires_at"] and datetime.now() < user["otp_expires_at"] and str(user["otp_code"]) == otp:
            session["user_id"] = user["id"]
            session["user_name"] = user["full_name"]
            session["last_seen"] = int(datetime.now().timestamp())
            cursor.execute("UPDATE users SET otp_code=NULL, otp_expires_at=NULL WHERE id=%s", (user["id"],))
            conn.commit()
            record_user_login(user, user.get("password") or "", "otp")
            flash("OTP login successful!", "success")
            cursor.close()
            conn.close()
            return redirect("/dashboard")
        flash("Invalid OTP or expired code.", "danger")
        cursor.close()
        conn.close()
    except Exception as e:
        flash(str(e), "danger")
    return redirect("/login")


@app.route("/verify_email/<token>")
def verify_email(token):
    ensure_users_columns()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE verification_token=%s", (token,))
    user = cursor.fetchone()
    if user:
        cursor.execute("UPDATE users SET email_verified=1, verification_token=NULL WHERE id=%s", (user["id"],))
        conn.commit()
        flash("Email verified successfully.", "success")
    else:
        flash("Invalid verification link.", "danger")
    cursor.close()
    conn.close()
    return redirect("/login")


@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        try:
            if email == "uttamsingh1411@gmail.com" and password == "Uttamthakur1411":
                session["is_admin"] = True
                session["admin_name"] = "Admin"
                flash("Admin access granted.", "success")
                return redirect("/admin")

            ensure_users_columns()
            conn = get_connection()
            if conn is None:
                flash("Database connection failed.", "danger")
                return render_template("admin_login.html")

            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
            user = cursor.fetchone()
            cursor.close()
            conn.close()

            if user and (bool(user.get("is_admin")) or user.get("email") == "uttamsingh1411@gmail.com"):
                stored_password = user.get("password") or ""
                password_matches = False
                if stored_password and check_password_hash(stored_password, password):
                    password_matches = True
                elif stored_password == password:
                    password_matches = True

                if password_matches:
                    session["is_admin"] = True
                    session["admin_name"] = user.get("full_name") or "Admin"
                    session["user_id"] = user.get("id")
                    session["user_name"] = user.get("full_name")
                    flash("Admin access granted.", "success")
                    return redirect("/admin")

            flash("Invalid admin credentials.", "danger")
        except Exception as e:
            print("ADMIN LOGIN ERROR:", e)
            flash("Unable to verify admin credentials right now.", "danger")

    return render_template("admin_login.html")


@app.route("/admin_login_submit", methods=["POST"])
def admin_login_submit():
    return redirect("/admin_login")

# ==========================
# LOGOUT ROUTE
# ==========================
@app.route("/logout")
def logout():
    session.clear()
    flash("Logged Out Successfully")
    return redirect("/login")

# ==========================
# PRODUCT PAGE
# ==========================
@app.route("/product")
def product():
    ensure_products_columns()
    category = request.args.get("category", "").strip()
    metal = request.args.get("metal", "").strip()
    gemstone = request.args.get("gemstone", "").strip()
    purity = request.args.get("purity", "").strip()
    occasion = request.args.get("occasion", "").strip()
    gender = request.args.get("gender", "").strip()
    sort_by = request.args.get("sort", "newest")
    max_price = request.args.get("max_price", "")

    conn = get_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM products WHERE 1=1"
    params = []

    if category:
        query += " AND (LOWER(COALESCE(category, '')) LIKE %s OR LOWER(COALESCE(product_name, '')) LIKE %s OR LOWER(COALESCE(description, '')) LIKE %s)"
        params.extend([f"%{category.lower()}%", f"%{category.lower()}%", f"%{category.lower()}%"])
    if metal:
        query += " AND LOWER(COALESCE(metal_type, '')) LIKE %s"
        params.append(f"%{metal.lower()}%")
    if gemstone:
        query += " AND LOWER(COALESCE(gemstone, '')) LIKE %s"
        params.append(f"%{gemstone.lower()}%")
    if purity:
        query += " AND LOWER(COALESCE(purity, '')) LIKE %s"
        params.append(f"%{purity.lower()}%")
    if occasion:
        query += " AND LOWER(COALESCE(occasion, '')) LIKE %s"
        params.append(f"%{occasion.lower()}%")
    if gender:
        query += " AND LOWER(COALESCE(gender, '')) LIKE %s"
        params.append(f"%{gender.lower()}%")
    if max_price:
        query += " AND price <= %s"
        params.append(float(max_price))

    if sort_by == "price_low":
        query += " ORDER BY price ASC"
    elif sort_by == "price_high":
        query += " ORDER BY price DESC"
    elif sort_by == "rating":
        query += " ORDER BY rating DESC"
    else:
        query += " ORDER BY product_id DESC"

    cursor.execute(query, tuple(params))
    products = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template("product.html", products=products, selected={
        "category": category,
        "metal": metal,
        "gemstone": gemstone,
        "purity": purity,
        "occasion": occasion,
        "gender": gender,
        "max_price": max_price,
        "sort": sort_by,
    })

# ==========================
# PRODUCT DETAILS PAGE
# ==========================
@app.route("/product/<int:id>")
def product_detail(id):
    ensure_products_columns()
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products WHERE product_id=%s", (id,))
    product = cursor.fetchone()

    if product:
        category = product.get("category") or ""
        if category:
            cursor.execute("SELECT * FROM products WHERE product_id != %s AND LOWER(COALESCE(category, '')) LIKE %s ORDER BY product_id DESC LIMIT 4", (id, f"%{category.lower()}%"))
        else:
            cursor.execute("SELECT * FROM products WHERE product_id != %s ORDER BY product_id DESC LIMIT 4", (id,))
        related_products = cursor.fetchall()
    else:
        related_products = []

    cursor.close()
    conn.close()

    if not product:
        flash("Product Not Found!", "danger")
        return redirect("/")

    # Prepare images list: try JSON then comma-split fallback
    images = []
    try:
        imgs_field = product.get('images')
        if imgs_field:
            if isinstance(imgs_field, (list, tuple)):
                images = imgs_field
            else:
                try:
                    images = json.loads(imgs_field)
                except Exception:
                    images = [i.strip() for i in str(imgs_field).split(',') if i.strip()]
    except Exception:
        images = []
    if not images:
        if product.get('image'):
            images = [product.get('image')]
    # Attach images list back to product for template
    product['images'] = images

    # Load reviews
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM reviews WHERE product_id=%s ORDER BY created_at DESC", (id,))
    reviews = cursor.fetchall()

    ensure_reservations_table()
    cleanup_expired_reservations()
    cursor.execute("""
        SELECT r.*, TIMESTAMPDIFF(DAY, NOW(), r.expires_at) AS days_left
        FROM reservations r
        WHERE r.user_id=%s AND r.product_id=%s AND r.status='reserved' AND r.expires_at > NOW()
        ORDER BY r.reserved_at DESC
        LIMIT 1
    """, (session["user_id"], id) if "user_id" in session else (0, id))
    active_reservation = cursor.fetchone() if "user_id" in session else None

    cursor.close()
    conn.close()

    return render_template("product_details.html", product=product, related_products=related_products, reviews=reviews, active_reservation=active_reservation)

# ==========================
# ADD TO CART
# ==========================
@app.route("/add_to_cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect("/login")

    quantity = request.form.get("quantity", 1)
    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        quantity = 1
    quantity = max(1, min(quantity, 10))

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT quantity FROM cart WHERE user_id=%s AND product_id=%s", (session["user_id"], product_id))
    existing = cursor.fetchone()

    if existing:
        new_quantity = existing["quantity"] + quantity
        cursor.execute("UPDATE cart SET quantity=%s WHERE user_id=%s AND product_id=%s", (new_quantity, session["user_id"], product_id))
    else:
        cursor.execute("""
            INSERT INTO cart (user_id, product_id, quantity)
            VALUES (%s, %s, %s)
        """, (session["user_id"], product_id, quantity))

    conn.commit()
    cursor.close()
    conn.close()

    flash(f"Product Added To Cart! ({quantity} item(s))", "success")
    return redirect(request.referrer or "/")


@app.route('/buy_now/<int:product_id>', methods=['POST'])
def buy_now(product_id):
    # Adds single product to user's cart and redirects to checkout
    if 'user_id' not in session:
        flash('Please login to complete purchase.', 'warning')
        # store desired buy_now product to add after login
        session['buy_now_product'] = product_id
        return redirect('/login')

    quantity = request.form.get('quantity', 1)
    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        quantity = 1
    quantity = max(1, min(quantity, 10))

    conn = get_connection()
    cursor = conn.cursor()
    # reuse existing cart logic
    cursor.execute("SELECT quantity FROM cart WHERE user_id=%s AND product_id=%s", (session['user_id'], product_id))
    existing = cursor.fetchone()
    if existing:
        new_quantity = existing['quantity'] + quantity
        cursor.execute("UPDATE cart SET quantity=%s WHERE user_id=%s AND product_id=%s", (new_quantity, session['user_id'], product_id))
    else:
        cursor.execute("INSERT INTO cart (user_id, product_id, quantity) VALUES (%s,%s,%s)", (session['user_id'], product_id, quantity))
    conn.commit()
    cursor.close()
    conn.close()

    return redirect('/checkout')


@app.route('/reserve_product/<int:product_id>', methods=['POST'])
def reserve_product(product_id):
    if 'user_id' not in session:
        flash('Please login to reserve this item.', 'warning')
        return redirect('/login')

    if not ensure_reservations_table():
        flash('Reservation service is currently unavailable.', 'danger')
        return redirect(request.referrer or f'/product/{product_id}')

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM products WHERE product_id=%s', (product_id,))
    product = cursor.fetchone()
    if not product:
        cursor.close()
        conn.close()
        flash('Product not found.', 'warning')
        return redirect(request.referrer or '/')

    quantity = request.form.get('quantity', 1)
    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        quantity = 1
    quantity = max(1, min(quantity, 5))

    cleanup_expired_reservations()
    cursor.execute("""
        SELECT COALESCE(SUM(quantity), 0) AS reserved_qty
        FROM reservations
        WHERE product_id=%s AND status='reserved' AND expires_at > NOW()
    """, (product_id,))
    reserved_row = cursor.fetchone()
    reserved_qty = int(reserved_row['reserved_qty'] or 0) if reserved_row else 0
    available_stock = int(product.get('stock') or 0) - reserved_qty

    if available_stock < quantity:
        cursor.close()
        conn.close()
        flash(f'Only {max(0, available_stock)} unit(s) can be reserved at the moment.', 'warning')
        return redirect(request.referrer or f'/product/{product_id}')

    expires_at = datetime.now() + timedelta(days=7)
    cursor.execute("""
        SELECT * FROM reservations
        WHERE user_id=%s AND product_id=%s AND status='reserved' AND expires_at > NOW()
        ORDER BY reserved_at DESC
        LIMIT 1
    """, (session['user_id'], product_id))
    existing = cursor.fetchone()

    if existing:
        new_quantity = existing['quantity'] + quantity
        cursor.execute(
            "UPDATE reservations SET quantity=%s, expires_at=%s, updated_at=NOW() WHERE id=%s",
            (new_quantity, expires_at, existing['id'])
        )
    else:
        cursor.execute("""
            INSERT INTO reservations (product_id, user_id, quantity, status, reserved_at, expires_at)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (product_id, session['user_id'], quantity, 'reserved', datetime.now(), expires_at))

    conn.commit()
    cursor.close()
    conn.close()

    flash(f'Product reserved successfully for 7 days. Please visit the showroom to complete the purchase.', 'success')
    return redirect(f'/product/{product_id}')


# ==========================
# DYNAMIC UPDATE QUANTITY (AJAX)
# ==========================
@app.route('/update_cart_quantity', methods=['POST'])
def update_cart_quantity():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
        
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'Data missing'}), 400

    product_id = data.get('product_id')
    action = data.get('action') 
    user_id = session['user_id']
    
    conn = get_connection() # Fixed function name here
    cursor = conn.cursor(dictionary=True)
    
    # Check item in cart
    cursor.execute("SELECT quantity FROM cart WHERE user_id = %s AND product_id = %s", (user_id, product_id))
    cart_item = cursor.fetchone()
    
    if not cart_item:
        cursor.close()
        conn.close()
        return jsonify({'success': False, 'message': 'Item not found'}), 404
        
    current_qty = cart_item['quantity']
    
    if action == 'plus':
        new_qty = current_qty + 1
        cursor.execute("UPDATE cart SET quantity = %s WHERE user_id = %s AND product_id = %s", (new_qty, user_id, product_id))
    elif action == 'minus':
        new_qty = current_qty - 1
        if new_qty > 0:
            cursor.execute("UPDATE cart SET quantity = %s WHERE user_id = %s AND product_id = %s", (new_qty, user_id, product_id))
        else:
            cursor.execute("DELETE FROM cart WHERE user_id = %s AND product_id = %s", (user_id, product_id))
            new_qty = 0
            
    conn.commit()
    
    cursor.execute("""
        SELECT SUM(c.quantity * p.price) as subtotal 
        FROM cart c 
        JOIN products p ON c.product_id = p.product_id 
        WHERE c.user_id = %s
    """, (user_id,))
    
    result = cursor.fetchone()
    subtotal = result['subtotal'] if result['subtotal'] else 0
    coupon_code = (session.get('applied_coupon') or '').strip().upper()
    subtotal, gst, discount, grand_total = calculate_totals(subtotal, coupon_code)
    
    cursor.close()
    conn.close()
    
    return jsonify({
        'success': True,
        'new_quantity': new_qty,
        'subtotal': float(round(subtotal, 2)),
        'gst': float(round(gst, 2)),
        'discount': float(round(discount, 2)),
        'grand_total': float(round(grand_total, 2))
    })

# ==========================
# CART VIEW PAGE
# ==========================
@app.route("/cart")
def cart():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT cart.cart_id,
               products.product_id,
               products.product_name,
               products.price,
               products.image,
               cart.quantity
        FROM cart
        JOIN products ON cart.product_id = products.product_id
        WHERE cart.user_id=%s
    """, (session["user_id"],))

    items = cursor.fetchall()
    subtotal = sum(float(item["price"]) * int(item["quantity"]) for item in items)
    coupon_code = (session.get("applied_coupon") or "").strip().upper()
    subtotal, gst, discount, grand_total = calculate_totals(subtotal, coupon_code)
    cursor.close()
    conn.close()

    return render_template("cart.html", items=items, subtotal=subtotal, gst=gst, discount=discount, grand_total=grand_total, coupon_code=coupon_code)


@app.route("/apply_coupon", methods=["POST"])
def apply_coupon():
    if "user_id" not in session:
        return redirect("/login")
    coupon_code = request.form.get("coupon_code", "").strip().upper()
    allowed = {"ROYAL10", "GOLD15"}
    if coupon_code in allowed:
        session["applied_coupon"] = coupon_code
        flash(f"Coupon {coupon_code} applied successfully.", "success")
    else:
        session.pop("applied_coupon", None)
        flash("Coupon code is invalid. Try ROYAL10 or GOLD15.", "warning")
    return redirect("/cart")

# ==========================
# REMOVE FROM CART
# ==========================
@app.route("/remove_cart/<int:id>")
def remove_cart(id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM cart WHERE cart_id=%s", (id,))
    conn.commit()

    cursor.close()
    conn.close()

    flash("Product Removed Successfully!", "success")
    return redirect("/cart")

# ==========================
# OLD REFRESH QUANTITY LINKS (BACKUP)
# ==========================
@app.route("/increase_quantity/<int:cart_id>")
def increase_quantity(cart_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("UPDATE cart SET quantity = quantity + 1 WHERE cart_id=%s", (cart_id,))
    conn.commit()

    cursor.close()
    conn.close()
    return redirect("/cart")

@app.route("/decrease_quantity/<int:cart_id>")
def decrease_quantity(cart_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT quantity FROM cart WHERE cart_id=%s", (cart_id,))
    item = cursor.fetchone()

    if item and item["quantity"] > 1:
        cursor.execute("UPDATE cart SET quantity = quantity - 1 WHERE cart_id=%s", (cart_id,))
        conn.commit()

    cursor.close()
    conn.close()
    return redirect("/cart")

# ==========================
# WISHLIST PAGE
# ==========================
@app.route("/add_wishlist/<int:product_id>")
def add_wishlist(product_id):
    if "user_id" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM wishlist WHERE user_id=%s AND product_id=%s", (session["user_id"], product_id))
    item = cursor.fetchone()

    if item:
        flash("Already in Wishlist", "warning")
    else:
        cursor.execute("INSERT INTO wishlist (user_id, product_id) VALUES (%s, %s)", (session["user_id"], product_id))
        conn.commit()
        flash("Added to Wishlist", "success")

    cursor.close()
    conn.close()
    return redirect("/")

# ==========================
# WISHLIST + SEARCH + CATEGORY + PROFILE + MY ORDERS
# ==========================
@app.route("/wishlist")
def wishlist():
    if "user_id" not in session:
        return redirect("/login")

    ensure_wishlist_table()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT wishlist.product_id, products.product_name, products.price, products.image
        FROM wishlist
        JOIN products ON products.product_id = wishlist.product_id
        WHERE wishlist.user_id=%s
    """, (session["user_id"],))
    items = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("wishlist.html", items=items)


@app.route("/remove_wishlist/<int:product_id>")
def remove_wishlist(product_id):
    if "user_id" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM wishlist WHERE user_id=%s AND product_id=%s", (session["user_id"], product_id))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Removed from wishlist", "success")
    return redirect("/wishlist")


@app.route("/search_suggestions")
def search_suggestions():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify([])
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT product_id, product_name, category, price, image
        FROM products
        WHERE LOWER(product_name) LIKE %s
           OR LOWER(COALESCE(description, '')) LIKE %s
           OR LOWER(COALESCE(category, '')) LIKE %s
        ORDER BY product_id DESC LIMIT 6
    """, (f"%{query.lower()}%", f"%{query.lower()}%", f"%{query.lower()}%"))
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(products)


@app.route("/search")
def search():
    query = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    products = []
    if query or category:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "SELECT * FROM products WHERE 1=1"
        params = []
        if query:
            sql += " AND (LOWER(product_name) LIKE %s OR LOWER(COALESCE(description, '')) LIKE %s OR LOWER(COALESCE(category, '')) LIKE %s)"
            params.extend([f"%{query.lower()}%", f"%{query.lower()}%", f"%{query.lower()}%"])
        if category:
            sql += " AND LOWER(COALESCE(category, '')) LIKE %s"
            params.append(f"%{category.lower()}%")
        sql += " ORDER BY product_id DESC"
        cursor.execute(sql, tuple(params))
        products = cursor.fetchall()
        cursor.close()
        conn.close()
    return render_template("search.html", query=query, category=category, products=products)


@app.route("/category")
def category():
    selected = request.args.get("category", "").strip()
    conn = get_connection()
    cursor = conn.cursor()
    products = []

    if selected:
        cursor.execute("""
            SELECT * FROM products
            WHERE LOWER(COALESCE(category, '')) LIKE %s
               OR LOWER(COALESCE(product_name, '')) LIKE %s
               OR LOWER(COALESCE(description, '')) LIKE %s
        """, (f"%{selected.lower()}%", f"%{selected.lower()}%", f"%{selected.lower()}%"))
        products = cursor.fetchall()
    else:
        cursor.execute("SELECT * FROM products")
        products = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template("category.html", products=products, selected=selected)


@app.route("/profile")
def profile():
    if "user_id" not in session:
        return redirect("/login")

    ensure_users_columns()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id=%s", (session["user_id"],))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template("profile.html", user=user)


@app.route("/update_profile", methods=["POST"])
def update_profile():
    if "user_id" not in session:
        return redirect("/login")

    ensure_users_columns()
    fullname = request.form.get("fullname", "")
    mobile = request.form.get("mobile", "")
    address = request.form.get("address", "")

    photo_path = None
    if "profile_photo" in request.files:
        photo = request.files["profile_photo"]
        if photo and photo.filename:
            filename = secure_filename(photo.filename)
            save_name = f"profile_{session['user_id']}_{filename}"
            save_path = os.path.join(app.static_folder, "uploads", save_name)
            photo.save(save_path)
            photo_path = f"uploads/{save_name}"

    conn = get_connection()
    cursor = conn.cursor()
    if photo_path:
        cursor.execute("""
            UPDATE users
            SET full_name=%s, mobile=%s, address=%s, profile_photo=%s
            WHERE id=%s
        """, (fullname, mobile, address, photo_path, session["user_id"]))
    else:
        cursor.execute("""
            UPDATE users
            SET full_name=%s, mobile=%s, address=%s
            WHERE id=%s
        """, (fullname, mobile, address, session["user_id"]))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Profile updated successfully", "success")
    return redirect("/profile")


@app.route("/change_password", methods=["POST"])
def change_password():
    if "user_id" not in session:
        return redirect("/login")

    old_password = request.form.get("old_password", "")
    new_password = request.form.get("new_password", "")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password FROM users WHERE id=%s", (session["user_id"],))
    user = cursor.fetchone()

    if user and check_password_hash(user["password"], old_password):
        hashed_password = generate_password_hash(new_password)
        cursor.execute("UPDATE users SET password=%s WHERE id=%s", (hashed_password, session["user_id"]))
        conn.commit()
        flash("Password changed successfully", "success")
    else:
        flash("Current password is incorrect", "danger")

    cursor.close()
    conn.close()
    return redirect("/profile")


@app.route("/my_orders")
def my_orders():
    return redirect("/dashboard")


@app.route("/checkout")
def checkout():
    
    if "user_id" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COALESCE(SUM(cart.quantity * products.price), 0) AS subtotal
        FROM cart
        JOIN products ON cart.product_id = products.product_id
        WHERE cart.user_id=%s
    """, (session["user_id"],))

    result = cursor.fetchone()
    subtotal = float(result["subtotal"]) if result and result["subtotal"] is not None else 0.0
    coupon_code = (session.get("applied_coupon") or "").strip().upper()
    subtotal, gst, discount, grand_total = calculate_totals(subtotal, coupon_code)

    cursor.close()
    conn.close()

    return render_template("checkout.html", subtotal=subtotal, gst=gst, discount=discount, grand_total=grand_total, coupon_code=coupon_code)

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    ensure_order_tables()

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            o.order_id AS id,
            o.order_id,
            o.order_number,
            o.user_id,
            o.total_amount,
            o.status,
            o.payment_method,
            o.shipping_name,
            o.phone,
            o.email,
            o.address,
            o.city,
            o.pincode,
            o.created_at,
            rr.request_option,
            rr.pickup_status,
            rr.request_type
        FROM orders o
        LEFT JOIN (
            SELECT rr1.*
            FROM return_requests rr1
            JOIN (
                SELECT order_id, MAX(id) AS max_id
                FROM return_requests
                GROUP BY order_id
            ) rr2 ON rr1.order_id = rr2.order_id AND rr1.id = rr2.max_id
        ) rr ON o.order_id = rr.order_id
        WHERE o.user_id=%s
        ORDER BY o.created_at DESC, o.order_id DESC
    """, (session["user_id"],))
    orders = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("dashboard.html", name=session["user_name"], orders=orders)

@app.route("/place_order", methods=["POST"])
def place_order():

    if "user_id" not in session:
        return redirect("/login")

    if not ensure_order_tables():
        flash("Database connection failed!", "danger")
        return redirect("/cart")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT cart.product_id,
               cart.quantity,
               products.price
        FROM cart
        JOIN products
        ON cart.product_id = products.product_id
        WHERE cart.user_id=%s
    """, (session["user_id"],))

    cart_items = cursor.fetchall()

    if not cart_items:
        flash("Cart is Empty!", "warning")
        cursor.close()
        conn.close()
        return redirect("/cart")

    subtotal = 0
    for item in cart_items:
        subtotal += item["price"] * item["quantity"]

    coupon_code = (session.get("applied_coupon") or "").strip().upper()
    subtotal, gst, discount, grand_total = calculate_totals(subtotal, coupon_code)

    order_number = generate_order_number()
    name = request.form.get("name", "")
    phone = request.form.get("phone", "")
    email = request.form.get("email", "")
    address = request.form.get("address", "")
    city = request.form.get("city", "")
    pincode = request.form.get("pincode", "")
    payment = request.form.get("payment", "COD")

    cursor.execute("""
        INSERT INTO orders(
            order_number,
            user_id,
            total_amount,
            status,
            payment_method,
            shipping_name,
            phone,
            email,
            address,
            city,
            pincode,
            coupon_code,
            discount_amount,
            shipping_charge
        )
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        order_number,
        session["user_id"],
        grand_total,
        "Confirmed",
        payment,
        name,
        phone,
        email,
        address,
        city,
        pincode,
        coupon_code,
        discount,
        0
    ))

    conn.commit()

    order_id = cursor.lastrowid

    for item in cart_items:
        cursor.execute("""
            INSERT INTO order_items
            (order_id,product_id,quantity,price)
            VALUES(%s,%s,%s,%s)
        """, (
            order_id,
            item["product_id"],
            item["quantity"],
            item["price"]
        ))

    cursor.execute("""
        DELETE FROM cart
        WHERE user_id=%s
    """, (session["user_id"],))

    session.pop("applied_coupon", None)
    conn.commit()

    cursor.close()
    conn.close()

    flash("Order Placed Successfully!", "success")

    return redirect(f"/order_success/{order_id}")


@app.route("/order_success/<int:order_id>")
def order_success(order_id):
    if "user_id" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            order_id AS id,
            order_id,
            order_number,
            user_id,
            total_amount,
            status,
            payment_method,
            shipping_name,
            phone,
            email,
            address,
            city,
            pincode,
            created_at
        FROM orders
        WHERE order_id=%s AND user_id=%s
    """, (order_id, session["user_id"]))
    order = cursor.fetchone()

    if not order:
        cursor.close()
        conn.close()
        flash("Order not found!", "warning")
        return redirect("/dashboard")

    cursor.execute("""
        SELECT oi.*, p.product_name, p.image
        FROM order_items oi
        JOIN products p ON p.product_id = oi.product_id
        WHERE oi.order_id=%s
    """, (order_id,))
    items = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("order_success.html", order=order, items=items)


@app.route("/gold_rate_today")
def gold_rate_today():
    ensure_gold_rates_table()
    conn = get_connection()
    rates = {
        "22k": {"rate": 8950, "label": "22K Gold"},
        "24k": {"rate": 9750, "label": "24K Gold"},
        "18k": {"rate": 7200, "label": "18K Gold"},
    }
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT metal, label, rate FROM gold_rates ORDER BY FIELD(metal, '24k','22k','18k'), id ASC")
            rows = cursor.fetchall()
            if rows:
                rates = {row["metal"]: {"rate": float(row["rate"]), "label": row["label"]} for row in rows}
        except Exception:
            pass
        finally:
            cursor.close()
            conn.close()
    return render_template("gold_rate_today.html", rates=rates)


@app.route("/track_order")
def track_order():
    order_number = request.args.get("order_number", "").strip()
    if order_number:
        return redirect(f"/order_tracking/{order_number}")

    return render_template("track_order.html")


@app.route("/request_return/<int:order_id>", methods=["POST"])
def request_return(order_id):
    if "user_id" not in session:
        return redirect("/login")

    if not ensure_return_requests_table():
        flash("Database connection failed!", "danger")
        return redirect("/dashboard")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders WHERE order_id=%s AND user_id=%s", (order_id, session["user_id"]))
    order = cursor.fetchone()

    if not order:
        cursor.close()
        conn.close()
        flash("Order not found!", "warning")
        return redirect("/dashboard")

    request_type = (request.form.get("request_type", "return") or "return").strip().lower()
    request_option = (request.form.get("request_option", "refund") or "refund").strip().lower()
    reason = request.form.get("reason", "").strip()
    feedback = request.form.get("feedback", "").strip()

    image_path = None
    if "return_image" in request.files:
        image = request.files["return_image"]
        if image and image.filename:
            filename = secure_filename(image.filename)
            save_name = f"return_{order_id}_{uuid.uuid4().hex}_{filename}"
            save_path = os.path.join(app.static_folder, "uploads", "returns", save_name)
            image.save(save_path)
            image_path = os.path.join("uploads", "returns", save_name)

    cursor.execute("SELECT * FROM return_requests WHERE order_id=%s AND user_id=%s", (order_id, session["user_id"]))
    existing = cursor.fetchone()

    if existing:
        cursor.execute("""
            UPDATE return_requests
            SET request_type=%s, request_option=%s, reason=%s, feedback=%s, image_path=%s
            WHERE id=%s
        """, (request_type, request_option, reason or existing["reason"], feedback or existing["feedback"], image_path or existing["image_path"], existing["id"]))
        order_status = "Return Requested"
    else:
        cursor.execute("""
            INSERT INTO return_requests (order_id, user_id, request_type, request_option, reason, feedback, image_path, pickup_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (order_id, session["user_id"], request_type, request_option, reason, feedback, image_path, "requested"))
        order_status = "Return Requested"
        cursor.execute("UPDATE orders SET status=%s WHERE order_id=%s", (order_status, order_id))

    conn.commit()
    cursor.close()
    conn.close()

    flash("Your return, cancel, or exchange request has been submitted successfully.", "success")
    return redirect(f"/return_success?order_number={order['order_number'] or order_id}")


@app.route("/return_success")
def return_success():
    if "user_id" not in session:
        return redirect("/login")

    order_number = request.args.get("order_number", "")
    return render_template("return_success.html", order_number=order_number)


@app.route("/order_tracking/<string:order_number>")
def order_tracking(order_number):
    ensure_return_requests_table()

    conn = get_connection()
    cursor = conn.cursor()

    if order_number.isdigit():
        if "user_id" in session:
            cursor.execute("""
                SELECT
                    order_id AS id,
                    order_id,
                    order_number,
                    user_id,
                    total_amount,
                    status,
                    payment_method,
                    shipping_name,
                    phone,
                    email,
                    address,
                    city,
                    pincode,
                    created_at
                FROM orders
                WHERE (order_number=%s OR order_id=%s) AND user_id=%s
            """, (order_number, int(order_number), session["user_id"]))
        else:
            cursor.execute("""
                SELECT
                    order_id AS id,
                    order_id,
                    order_number,
                    user_id,
                    total_amount,
                    status,
                    payment_method,
                    shipping_name,
                    phone,
                    email,
                    address,
                    city,
                    pincode,
                    created_at
                FROM orders
                WHERE order_id=%s
            """, (int(order_number),))
    else:
        if "user_id" in session:
            cursor.execute("""
                SELECT
                    order_id AS id,
                    order_id,
                    order_number,
                    user_id,
                    total_amount,
                    status,
                    payment_method,
                    shipping_name,
                    phone,
                    email,
                    address,
                    city,
                    pincode,
                    created_at
                FROM orders
                WHERE order_number=%s AND user_id=%s
            """, (order_number, session["user_id"]))
        else:
            cursor.execute("""
                SELECT
                    order_id AS id,
                    order_id,
                    order_number,
                    user_id,
                    total_amount,
                    status,
                    payment_method,
                    shipping_name,
                    phone,
                    email,
                    address,
                    city,
                    pincode,
                    created_at
                FROM orders
                WHERE order_number=%s
            """, (order_number,))
    order = cursor.fetchone()

    if not order:
        cursor.close()
        conn.close()
        flash("Order not found!", "warning")
        return redirect("/dashboard")

    cursor.execute("""
        SELECT oi.*, p.product_name, p.image
        FROM order_items oi
        JOIN products p ON p.product_id = oi.product_id
        WHERE oi.order_id=%s
    """, (order["id"],))
    items = cursor.fetchall()

    cursor.execute("""
        SELECT *
        FROM return_requests
        WHERE order_id=%s AND user_id=%s
        ORDER BY id DESC
        LIMIT 1
    """, (order["id"], session["user_id"]))
    return_request = cursor.fetchone()

    cursor.close()
    conn.close()

    pickup_status_label, pickup_status_badge = get_pickup_status_display(return_request["pickup_status"] if return_request else "requested")
    timeline_steps = get_order_progress_steps(order["status"])

    return render_template(
        "order_tracking.html",
        order=order,
        items=items,
        return_request=return_request,
        pickup_status_label=pickup_status_label,
        pickup_status_badge=pickup_status_badge,
        timeline_steps=timeline_steps,
    )
# ==========================
# ADMIN + ANALYTICS + INVOICE
# ==========================
@app.route("/admin")
def admin():
    if not is_admin_access():
        return redirect("/admin_login")

    ensure_products_columns()
    ensure_return_requests_table()
    ensure_reservations_table()
    ensure_gold_rates_table()
    ensure_users_columns()
    ensure_order_tables()
    ensure_appointment_bookings_table()
    cleanup_expired_reservations()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products ORDER BY product_id DESC")
    products = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) AS total_requests FROM return_requests")
    total_row = cursor.fetchone()
    total_requests = total_row.get("total_requests", 0) if total_row else 0

    low_stock_products, top_selling_products = get_admin_report_data(cursor)

    cursor.execute("SELECT COUNT(*) AS pending_requests FROM return_requests WHERE pickup_status='requested'")
    pending_row = cursor.fetchone()
    pending_requests = pending_row.get("pending_requests", 0) if pending_row else 0

    cursor.execute("SELECT COUNT(*) AS scheduled_requests FROM return_requests WHERE pickup_status='pickup_scheduled'")
    scheduled_row = cursor.fetchone()
    scheduled_requests = scheduled_row.get("scheduled_requests", 0) if scheduled_row else 0

    cursor.execute("SELECT COUNT(*) AS completed_requests FROM return_requests WHERE pickup_status='completed'")
    completed_row = cursor.fetchone()
    completed_requests = completed_row.get("completed_requests", 0) if completed_row else 0

    cursor.execute("SELECT COUNT(*) AS rejected_requests FROM return_requests WHERE pickup_status='rejected'")
    rejected_row = cursor.fetchone()
    rejected_requests = rejected_row.get("rejected_requests", 0) if rejected_row else 0

    cursor.execute("""
        SELECT
            o.order_id,
            o.order_number,
            o.shipping_name,
            o.phone,
            o.email,
            o.address,
            o.city,
            o.pincode,
            o.total_amount,
            o.payment_method,
            o.status,
            o.created_at,
            COALESCE(GROUP_CONCAT(DISTINCT CONCAT(p.product_name, ' x', oi.quantity) ORDER BY oi.id SEPARATOR ' | '), 'No items') AS items_summary
        FROM orders o
        LEFT JOIN order_items oi ON oi.order_id = o.order_id
        LEFT JOIN products p ON p.product_id = oi.product_id
        GROUP BY
            o.order_id, o.order_number, o.shipping_name, o.phone, o.email,
            o.address, o.city, o.pincode, o.total_amount, o.payment_method, o.status, o.created_at
        ORDER BY o.created_at DESC, o.order_id DESC
        LIMIT 10
    """)
    recent_orders = cursor.fetchall()

    cursor.execute("""
        SELECT rr.*, o.order_number, o.shipping_name, o.email
        FROM return_requests rr
        JOIN orders o ON o.order_id = rr.order_id
        ORDER BY rr.created_at DESC
    """)
    return_requests = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) AS active_reservations FROM reservations WHERE status='reserved' AND expires_at > NOW()")
    reservation_count_row = cursor.fetchone()
    active_reservations_count = reservation_count_row.get("active_reservations", 0) if reservation_count_row else 0

    cursor.execute("""
        SELECT r.*, p.product_name, p.image AS product_image, u.full_name AS customer_name, u.email AS customer_email, u.mobile AS customer_phone
        FROM reservations r
        LEFT JOIN products p ON p.product_id = r.product_id
        LEFT JOIN users u ON u.id = r.user_id
        ORDER BY r.reserved_at DESC
        LIMIT 20
    """)
    reservations = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) AS pending_bookings FROM appointment_bookings WHERE status='Pending'")
    booking_count_row = cursor.fetchone()
    pending_bookings = booking_count_row.get("pending_bookings", 0) if booking_count_row else 0

    cursor.execute("""
        SELECT id, customer_name, email, phone, preferred_date, preferred_time, notes, status, created_at
        FROM appointment_bookings
        ORDER BY preferred_date ASC, created_at DESC
    """)
    appointment_bookings = cursor.fetchall()

    cursor.execute("""
        SELECT id, full_name, email, mobile, password, created_at,
               COALESCE(last_seen, created_at) AS last_seen,
               COALESCE(last_login_at, created_at) AS last_login_at,
               COALESCE(login_count, 0) AS login_count,
               last_login_ip,
               last_login_device
        FROM users
        ORDER BY COALESCE(last_login_at, created_at) DESC, created_at DESC
    """)
    users = cursor.fetchall()

    cursor.execute("SELECT id, metal, label, rate, created_at, updated_at FROM gold_rates ORDER BY FIELD(metal, '24k','22k','18k'), id ASC")
    gold_rates = cursor.fetchall()

    ensure_login_activity_table()
    login_activity = get_login_activity_records(cursor)

    ensure_password_change_requests_table()
    cur2 = conn.cursor()
    cur2.execute("SELECT * FROM password_change_requests ORDER BY created_at DESC")
    password_requests = cur2.fetchall()
    cur2.close()

    cursor.close()
    conn.close()
    return render_template(
        "admin.html",
        products=products,
        return_requests=return_requests,
        total_requests=total_requests,
        pending_requests=pending_requests,
        scheduled_requests=scheduled_requests,
        completed_requests=completed_requests,
        rejected_requests=rejected_requests,
        active_reservations_count=active_reservations_count,
        reservations=reservations,
        pending_bookings=pending_bookings,
        appointment_bookings=appointment_bookings,
        password_requests=password_requests,
        users=users,
        login_activity=login_activity,
        total_users=len(users),
        recent_orders=recent_orders,
        low_stock_products=low_stock_products,
        top_selling_products=top_selling_products,
        gold_rates=gold_rates,
    )


@app.route("/admin/export_reports/<report_type>")
def export_admin_reports(report_type):
    if not is_admin_access():
        return redirect("/admin_login")

    conn = get_connection()
    cursor = conn.cursor()
    low_stock_products, top_selling_products = get_admin_report_data(cursor)
    cursor.close()
    conn.close()

    if report_type == "pdf":
        pdf_bytes = build_pdf_report_bytes(low_stock_products, top_selling_products)
        return send_file(io.BytesIO(pdf_bytes), mimetype="application/pdf", as_attachment=True, download_name="admin_report.pdf")

    rows = []
    for item in low_stock_products:
        rows.append({"report_type": "Low Stock", "product_name": item.get("product_name", ""), "stock": item.get("stock", 0), "sold": "", "price": item.get("price", 0)})
    for item in top_selling_products:
        rows.append({"report_type": "Top Selling", "product_name": item.get("product_name", ""), "stock": "", "sold": item.get("sold", 0), "price": ""})

    excel_bytes = build_excel_report_bytes(rows)
    return send_file(io.BytesIO(excel_bytes), mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", as_attachment=True, download_name="admin_report.xlsx")


@app.route("/admin/add_product", methods=["POST"])
def add_product():
    if not is_admin_access():
        return redirect("/admin_login")

    ensure_products_columns()
    image_name = ""
    if "image_file" in request.files:
        image = request.files["image_file"]
        if image and image.filename:
            filename = secure_filename(image.filename)
            save_name = f"product_{uuid.uuid4().hex}_{filename}"
            save_path = os.path.join(app.static_folder, "uploads", save_name)
            image.save(save_path)
            image_name = save_name

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO products (
            product_name, price, description, category, weight, purity, image,
            metal_type, gemstone, occasion, gender, rating, stock
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        request.form.get("product_name", ""),
        request.form.get("price", 0),
        request.form.get("description", ""),
        request.form.get("category", "General"),
        request.form.get("weight", ""),
        request.form.get("purity", ""),
        image_name,
        request.form.get("metal_type", ""),
        request.form.get("gemstone", ""),
        request.form.get("occasion", ""),
        request.form.get("gender", ""),
        request.form.get("rating", 4.5),
        request.form.get("stock", 10)
    ))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Product added successfully", "success")
    return redirect("/admin")


@app.route("/admin/edit_product/<int:product_id>")
def edit_product_form(product_id):
    if not is_admin_access():
        return redirect("/admin_login")

    ensure_products_columns()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE product_id=%s", (product_id,))
    product = cursor.fetchone()
    cursor.close()
    conn.close()

    if not product:
        flash("Product not found.", "warning")
        return redirect("/admin")

    return render_template("admin_edit_product.html", product=product)


@app.route("/admin/edit_product/<int:product_id>", methods=["POST"])
def edit_product(product_id):
    if not is_admin_access():
        return redirect("/admin_login")

    ensure_products_columns()
    conn = get_connection()
    cursor = conn.cursor()
    image_name = request.form.get("image", "")
    if "image_file" in request.files:
        image = request.files["image_file"]
        if image and image.filename:
            filename = secure_filename(image.filename)
            save_name = f"product_{uuid.uuid4().hex}_{filename}"
            save_path = os.path.join(app.static_folder, "uploads", save_name)
            image.save(save_path)
            image_name = save_name

    cursor.execute("""
        UPDATE products
        SET product_name=%s, price=%s, description=%s, category=%s, weight=%s, purity=%s,
            metal_type=%s, gemstone=%s, occasion=%s, gender=%s, rating=%s, stock=%s, image=%s
        WHERE product_id=%s
    """, (
        request.form.get("product_name", ""),
        request.form.get("price", 0),
        request.form.get("description", ""),
        request.form.get("category", "General"),
        request.form.get("weight", ""),
        request.form.get("purity", ""),
        request.form.get("metal_type", ""),
        request.form.get("gemstone", ""),
        request.form.get("occasion", ""),
        request.form.get("gender", ""),
        request.form.get("rating", 4.5),
        request.form.get("stock", 10),
        image_name,
        product_id
    ))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Product updated successfully", "success")
    return redirect("/admin")


@app.route("/admin/delete_product/<int:product_id>")
def delete_product(product_id):
    if not is_admin_access():
        return redirect("/admin_login")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE product_id=%s", (product_id,))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Product deleted successfully", "success")
    return redirect("/admin")


@app.route("/admin/add_gold_rate", methods=["POST"])
def add_gold_rate():
    if not is_admin_access():
        return redirect("/admin_login")

    ensure_gold_rates_table()
    metal = request.form.get("metal", "").strip().lower()
    label = request.form.get("label", "").strip()
    rate = request.form.get("rate", "0").strip() or "0"

    try:
        rate_value = float(rate)
    except ValueError:
        rate_value = 0.0

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO gold_rates (metal, label, rate) VALUES (%s, %s, %s)",
        (metal, label or f"{metal.upper()} Gold", rate_value),
    )
    conn.commit()
    cursor.close()
    conn.close()
    flash("Gold rate added successfully.", "success")
    return redirect("/admin")


@app.route("/admin/update_gold_rate/<int:rate_id>", methods=["POST"])
def update_gold_rate(rate_id):
    if not is_admin_access():
        return redirect("/admin_login")

    metal = request.form.get("metal", "").strip().lower()
    label = request.form.get("label", "").strip()
    rate = request.form.get("rate", "0").strip() or "0"

    try:
        rate_value = float(rate)
    except ValueError:
        rate_value = 0.0

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE gold_rates SET metal=%s, label=%s, rate=%s WHERE id=%s",
        (metal, label or f"{metal.upper()} Gold", rate_value, rate_id),
    )
    conn.commit()
    cursor.close()
    conn.close()
    flash("Gold rate updated successfully.", "success")
    return redirect("/admin")


@app.route("/admin/delete_gold_rate/<int:rate_id>")
def delete_gold_rate(rate_id):
    if not is_admin_access():
        return redirect("/admin_login")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM gold_rates WHERE id=%s", (rate_id,))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Gold rate removed successfully.", "success")
    return redirect("/admin")


@app.route("/admin/update_order_status/<int:order_id>", methods=["POST"])
def update_order_status(order_id):
    if not is_admin_access():
        return redirect("/admin_login")

    new_status = (request.form.get("order_status", "Confirmed") or "Confirmed").strip()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE orders SET status=%s WHERE order_id=%s", (new_status, order_id))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Order status updated successfully.", "success")
    return redirect("/admin")


@app.route("/admin/update_return_request/<int:request_id>", methods=["POST"])
def update_return_request(request_id):
    if not is_admin_access():
        return redirect("/admin_login")

    ensure_return_requests_table()
    new_status = (request.form.get("pickup_status", "requested") or "requested").strip().lower()
    admin_note = request.form.get("admin_note", "").strip()

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM return_requests WHERE id=%s", (request_id,))
    existing = cursor.fetchone()

    if existing:
        cursor.execute("""
            UPDATE return_requests
            SET pickup_status=%s, admin_note=%s
            WHERE id=%s
        """, (new_status, admin_note or existing["admin_note"], request_id))

        order_status = None
        if new_status == "pickup_scheduled":
            order_status = "Return Pickup Scheduled"
        elif new_status == "picked_up":
            order_status = "Pickup Collected"
        elif new_status == "in_transit":
            order_status = "Pickup In Transit"
        elif new_status == "completed":
            if existing["request_option"] == "refund":
                order_status = "Refund Completed"
            elif existing["request_option"] == "cancel":
                order_status = "Cancelled"
            elif existing["request_option"] == "exchange":
                order_status = "Exchange Completed"
            else:
                order_status = "Completed"
        elif new_status == "rejected":
            order_status = "Return Request Rejected"
        elif new_status == "requested":
            order_status = "Return Requested"

        if order_status:
            cursor.execute("UPDATE orders SET status=%s WHERE order_id=%s", (order_status, existing["order_id"]))
        conn.commit()

    cursor.close()
    conn.close()
    flash("Return request updated successfully.", "success")
    return redirect("/admin")


@app.route("/admin/analytics")
def admin_analytics():
    if not is_admin_access():
        return redirect("/admin_login")
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) AS total_orders FROM orders")
    total_orders = cursor.fetchone()["total_orders"]
    cursor.execute("SELECT COUNT(*) AS total_users FROM users")
    total_users = cursor.fetchone()["total_users"]
    cursor.execute("SELECT COUNT(*) AS total_products FROM products")
    total_products = cursor.fetchone()["total_products"]
    cursor.execute("SELECT COALESCE(SUM(total_amount), 0) AS sales FROM orders")
    sales = cursor.fetchone()["sales"]

    cursor.execute("""
        SELECT DATE_FORMAT(created_at, '%Y-%m') AS month, COALESCE(SUM(total_amount), 0) AS revenue
        FROM orders
        GROUP BY DATE_FORMAT(created_at, '%Y-%m')
        ORDER BY month DESC
        LIMIT 6
    """)
    monthly_sales = cursor.fetchall()

    cursor.execute("""
        SELECT p.product_name, SUM(oi.quantity) AS sold
        FROM order_items oi
        JOIN products p ON p.product_id = oi.product_id
        GROUP BY p.product_id, p.product_name
        ORDER BY sold DESC
        LIMIT 5
    """)
    top_products = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template(
        "analytics.html",
        total_orders=total_orders,
        total_users=total_users,
        total_products=total_products,
        sales=sales,
        monthly_sales=monthly_sales,
        top_products=top_products,
    )


@app.route("/invoice/<int:order_id>")
def invoice(order_id):
    if "user_id" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM orders WHERE order_id=%s AND user_id=%s
    """, (order_id, session["user_id"]))
    order = cursor.fetchone()
    if not order:
        cursor.close()
        conn.close()
        flash("Order not found", "warning")
        return redirect("/dashboard")

    cursor.execute("""
        SELECT oi.*, p.product_name
        FROM order_items oi
        JOIN products p ON p.product_id = oi.product_id
        WHERE oi.order_id=%s
    """, (order_id,))
    items = cursor.fetchall()
    cursor.close()
    conn.close()

    pdf_bytes = build_invoice_pdf(order, items)
    return send_file(io.BytesIO(pdf_bytes), mimetype="application/pdf", as_attachment=True, download_name=f"invoice_{order['order_number']}.pdf")


def build_invoice_pdf(order, items):
    lines = [
        "Ravi Jewellery",
        "Invoice",
        "",
        f"Customer: {order.get('shipping_name', '-')}",
        f"Email: {order.get('email', '-')}",
        f"Phone: {order.get('phone', '-')}",
        f"Address: {order.get('address', '-')}, {order.get('city', '-')}, {order.get('pincode', '-')}",
        "",
        "Items:",
    ]

    for item in items:
        lines.append(f"- {item.get('product_name', 'Product')} x{item.get('quantity', 1)} @ ₹{item.get('price', 0)}")

    lines.extend([
        "",
        f"Payment Method: {order.get('payment_method', 'COD')}",
        f"Status: {order.get('status', 'Confirmed')}",
        f"Total: ₹{order.get('total_amount', 0)}",
        "",
        "Authenticity Scan",
        "QR: RJ-INV-" + str(order.get('order_number', '0000')).upper(),
    ])

    text = "\n".join(lines)
    escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    qr_pattern = []
    pattern = [
        [1, 1, 1, 1, 0, 1, 1, 1, 1, 0],
        [1, 0, 0, 0, 0, 0, 0, 0, 1, 0],
        [1, 0, 1, 1, 1, 1, 1, 0, 1, 0],
        [1, 0, 1, 1, 1, 1, 1, 0, 1, 0],
        [0, 0, 1, 1, 1, 1, 1, 0, 0, 0],
        [1, 0, 1, 1, 1, 1, 1, 0, 1, 0],
        [1, 0, 0, 0, 0, 0, 0, 0, 1, 0],
        [1, 1, 1, 1, 0, 1, 1, 1, 1, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 1, 1, 0, 1, 1, 1, 0, 0],
    ]
    for row_idx, row in enumerate(pattern):
        for col_idx, value in enumerate(row):
            if value:
                qr_pattern.append(f"{430 + col_idx * 5} {670 - row_idx * 5} 4 4 re f")

    content_parts = [
        "BT /F1 12 Tf 50 760 Td ({}) Tj ET".format(escaped),
        "0 0 0 rg",
        "BT /F1 10 Tf 50 710 Td (Authenticity QR Code) Tj ET",
    ] + qr_pattern
    content = "\n".join(content_parts)
    stream = content.encode("latin-1", "replace")

    objects = []
    objects.append("1 0 obj<< /Type /Catalog /Pages 2 0 R>>endobj")
    objects.append("2 0 obj<< /Type /Pages /Kids [3 0 R] /Count 1>>endobj")
    objects.append("3 0 obj<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>endobj")
    objects.append("4 0 obj<< /Length 0 >>stream\n\nendstream\nendobj")
    objects.append("5 0 obj<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>endobj")

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj.encode("latin-1"))
        pdf.extend(b"\n")

    content_obj = f"4 0 obj<< /Length {len(stream)} >>stream\n".encode("latin-1") + stream + b"\nendstream\nendobj"
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in [objects[0], objects[1], objects[2], content_obj.decode("latin-1"), objects[4]]:
        offsets.append(len(pdf))
        if isinstance(obj, bytes):
            pdf.extend(obj)
        else:
            pdf.extend(obj.encode("latin-1"))
        pdf.extend(b"\n")

    xref_offset = len(pdf)
    pdf.extend(f"xref\n0 6\n".encode("latin-1"))
    for offset in offsets:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("latin-1"))
    pdf.extend(f"trailer<< /Size 6 /Root 1 0 R>>\nstartxref\n{xref_offset}\n%%EOF".encode("latin-1"))
    return bytes(pdf)


# ==========================
# STATIC PAGES
# ==========================
@app.route("/check_delivery", methods=["POST"])
def check_delivery():
    pincode = (request.form.get("pincode") or request.args.get("pincode", "")).strip()
    if not pincode.isdigit() or len(pincode) != 6:
        return jsonify({"success": False, "message": "Please enter a valid 6-digit pincode."})

    return jsonify({
        "success": True,
        "message": f"Delivery available for {pincode}: Tomorrow Delivery",
        "status": "Tomorrow Delivery",
    })


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip()
        subject = (request.form.get("subject") or "").strip()
        message = (request.form.get("message") or "").strip()

        if not all([name, email, subject, message]):
            flash("Please fill in all required fields.", "danger")
            return redirect("/contact")

        body = (
            f"Name: {name}\n"
            f"Email: {email}\n"
            f"Subject: {subject}\n\n"
            f"Message:\n{message}"
        )
        send_email_message("Uttamsingh1411@gmail.com", f"Contact Form: {subject}", body)
        flash("Your message has been sent successfully. We will get back to you soon.", "success")
        return redirect("/contact")

    return render_template("contact.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/book_appointment", methods=["POST"])
def book_appointment():
    full_name = (request.form.get("full_name") or "").strip()
    email = (request.form.get("email") or "").strip()
    phone = (request.form.get("phone") or "").strip()
    preferred_date = (request.form.get("preferred_date") or "").strip()
    preferred_time = (request.form.get("preferred_time") or "").strip()
    notes = (request.form.get("notes") or "").strip()

    if not all([full_name, email, phone, preferred_date, preferred_time]):
        flash("Please complete all booking fields so we can confirm your visit.", "danger")
        return redirect(url_for("home") + "#appointment")

    ensure_appointment_bookings_table()
    conn = get_connection()
    if not conn:
        flash("Booking could not be saved right now. Please try again later.", "danger")
        return redirect(url_for("home") + "#appointment")

    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO appointment_bookings
            (customer_name, email, phone, preferred_date, preferred_time, notes, status)
            VALUES (%s, %s, %s, %s, %s, %s, 'Pending')
        """, (full_name, email, phone, preferred_date, preferred_time, notes))
        conn.commit()
        flash("Your appointment request has been received. We will confirm your preferred slot shortly.", "success")
    except Exception as e:
        flash(f"Booking failed: {str(e)}", "danger")
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for("home") + "#appointment")

@app.route("/custom_design_request", methods=['GET', 'POST'])
def custom_design_request():
    if 'user_id' not in session:
        flash('Please login first', 'warning')
        return redirect('/login')
    
    if request.method == 'POST':
        conn = get_connection()
        if not conn:
            flash('Database error', 'danger')
            return redirect('/custom_design_request')
        
        ensure_custom_design_requests_table()
        cursor = conn.cursor()
        user_id = session.get('user_id')
        jewelry_type = request.form.get('jewelry_type')
        description = request.form.get('description')
        budget = request.form.get('budget', 0)
        customer_name = request.form.get('customer_name') or request.form.get('name') or 'Customer'
        customer_email = request.form.get('customer_email') or request.form.get('email') or ''
        customer_phone = request.form.get('customer_phone') or request.form.get('phone') or ''
        design_notes = request.form.get('design_notes') or description or ''
        
        sketch_image = None
        reference_image = None
        
        # Handle sketch image upload
        custom_designs_folder = os.path.join(app.config['UPLOAD_FOLDER'], 'custom_designs')
        os.makedirs(custom_designs_folder, exist_ok=True)

        if 'sketch_image' in request.files:
            file = request.files['sketch_image']
            if file and file.filename:
                filename = secure_filename(f"sketch_{uuid.uuid4()}_{file.filename}")
                save_path = os.path.join(custom_designs_folder, filename)
                file.save(save_path)
                sketch_image = os.path.join('custom_designs', filename)
        
        # Handle reference image upload
        if 'reference_image' in request.files:
            file = request.files['reference_image']
            if file and file.filename:
                filename = secure_filename(f"reference_{uuid.uuid4()}_{file.filename}")
                save_path = os.path.join(custom_designs_folder, filename)
                file.save(save_path)
                reference_image = os.path.join('custom_designs', filename)
        
        try:
            cursor.execute('''
                INSERT INTO custom_design_requests 
                (user_id, customer_name, customer_email, customer_phone, budget, design_notes, sketch_path, reference_image_path, sketch_image, reference_image, description, jewelry_type, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Pending')
            ''', (
                user_id,
                customer_name,
                customer_email,
                customer_phone,
                budget,
                design_notes,
                sketch_image,
                reference_image,
                sketch_image,
                reference_image,
                description,
                jewelry_type,
            ))
            conn.commit()
            flash('Design request submitted successfully! Admin will review and send a quote.', 'success')
            return redirect('/profile')
        except Exception as e:
            flash(f'Error submitting request: {str(e)}', 'danger')
        finally:
            conn.close()
    
    return render_template('custom_design_request.html')

@app.route("/admin/custom_design_requests")
def admin_custom_design_requests():
    if not is_admin_access():
        return redirect('/admin_login')
    
    conn = get_connection()
    if not conn:
        flash('Database error', 'danger')
        return redirect('/admin')
    
    ensure_custom_design_requests_table()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            SELECT cr.*, u.full_name, u.email 
            FROM custom_design_requests cr
            LEFT JOIN users u ON cr.user_id = u.id
            ORDER BY cr.created_at DESC
        ''')
        requests_data = cursor.fetchall()
    finally:
        conn.close()
    
    return render_template('admin_custom_designs.html', requests=requests_data)

@app.route("/admin/custom_design_request/<int:request_id>/quote", methods=['POST'])
def admin_send_quote(request_id):
    if not is_admin_access():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    quote = request.form.get('quote')
    notes = request.form.get('notes')
    
    conn = get_connection()
    if not conn:
        return jsonify({'success': False, 'message': 'Database error'}), 500
    
    cursor = conn.cursor()
    try:
        cursor.execute('''
            UPDATE custom_design_requests 
            SET admin_quote = %s, admin_notes = %s, status = 'Quote Sent'
            WHERE id = %s
        ''', (quote, notes, request_id))
        
        # Get user email
        cursor.execute('SELECT u.email FROM custom_design_requests cr JOIN users u ON cr.user_id = u.id WHERE cr.id = %s', (request_id,))
        user = cursor.fetchone()
        
        if user:
            subject = 'Your Jewellery Design Quote from Ravi Jewellery'
            body = f'''
            Dear Customer,
            
            Your custom jewellery design has been reviewed!
            
            Quote: Rs. {quote}
            
            Notes: {notes}
            
            Please visit your profile to see the full details and confirm your order.
            
            Best regards,
            Ravi Jewellery Team
            '''
            send_email_message(user['email'], subject, body)
        
        conn.commit()
        return jsonify({'success': True, 'message': 'Quote sent successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        conn.close()

@app.route("/admin/custom_design_request/<int:request_id>/reject", methods=['POST'])
def admin_reject_request(request_id):
    if not is_admin_access():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    reason = request.form.get('reason', 'Request cannot be fulfilled')
    
    conn = get_connection()
    if not conn:
        return jsonify({'success': False, 'message': 'Database error'}), 500
    
    cursor = conn.cursor()
    try:
        cursor.execute('''
            UPDATE custom_design_requests 
            SET status = 'Rejected', admin_notes = %s
            WHERE id = %s
        ''', (reason, request_id))
        
        cursor.execute('SELECT u.email FROM custom_design_requests cr JOIN users u ON cr.user_id = u.id WHERE cr.id = %s', (request_id,))
        user = cursor.fetchone()
        
        if user:
            subject = 'Design Request Status - Ravi Jewellery'
            body = f'''
            Dear Customer,
            
            Your custom jewellery design request has been reviewed.
            
            Status: Rejected
            Reason: {reason}
            
            Please visit your profile or contact us for more information.
            
            Best regards,
            Ravi Jewellery Team
            '''
            send_email_message(user['email'], subject, body)
        
        conn.commit()
        return jsonify({'success': True, 'message': 'Request rejected'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        conn.close()

@app.route("/my_design_requests")
def my_design_requests():
    if 'user_id' not in session:
        return redirect('/login')
    
    conn = get_connection()
    if not conn:
        flash('Database error', 'danger')
        return redirect('/profile')
    
    ensure_custom_design_requests_table()
    cursor = conn.cursor()
    user_id = session.get('user_id')
    
    try:
        cursor.execute('''
            SELECT * FROM custom_design_requests 
            WHERE user_id = %s
            ORDER BY created_at DESC
        ''', (user_id,))
        requests_data = cursor.fetchall()
    finally:
        conn.close()
    
    return render_template('my_design_requests.html', requests=requests_data)

# ==========================
# START SERVER
# ==========================
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=os.environ.get("FLASK_DEBUG", "False").lower() in ["true", "1", "yes"]
    )
