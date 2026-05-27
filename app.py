from flask import (
    Flask,
    render_template,
    request,
    session,
    redirect,
    url_for
)
from flask import send_file
from utils.report_generator import generate_pdf_report

import sqlite3
from datetime import datetime
import os

from utils.email_analyzer import analyze_message
from utils.ocr_scanner import extract_text
from utils.pdf_scanner import extract_pdf_text

app = Flask(__name__)

# -----------------------------------
# SECRET KEY
# -----------------------------------
app.secret_key = "cybersecurity_secret_key"

# -----------------------------------
# UPLOAD FOLDERS
# -----------------------------------
UPLOAD_FOLDER = 'uploads/screenshots'
PDF_FOLDER = 'uploads/pdfs'

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['PDF_FOLDER'] = PDF_FOLDER


# -----------------------------------
# DATABASE INITIALIZATION
# -----------------------------------
def init_db():

    conn = sqlite3.connect('database/scam_reports.db')

    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS scans (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            message TEXT,

            result TEXT,

            risk_score INTEGER,

            threat_level TEXT,

            scan_time TEXT
        )
    ''')

    conn.commit()
    conn.close()

    print("Database initialized successfully.")


# -----------------------------------
# LOGIN PAGE
# -----------------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():

    error = None

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        if username == 'admin' and password == 'admin123':

            session['user'] = username

            return redirect(url_for('dashboard'))

        else:

            error = "Invalid Username or Password"

    return render_template(
        'login.html',
        error=error
    )


# -----------------------------------
# LOGOUT
# -----------------------------------
@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect(url_for('login'))


# -----------------------------------
# HOME PAGE
# -----------------------------------
@app.route('/')
def home():

    return render_template('index.html')


# -----------------------------------
# SCAN MESSAGE
# -----------------------------------
@app.route('/scan', methods=['POST'])
def scan():

    # Get message
    message = request.form.get('message', '')

    # -----------------------------------
    # OCR IMAGE PROCESSING
    # -----------------------------------
    uploaded_image = request.files.get('image')

    if uploaded_image and uploaded_image.filename != '':

        image_path = os.path.join(
            app.config['UPLOAD_FOLDER'],
            uploaded_image.filename
        )

        uploaded_image.save(image_path)

        extracted_text = extract_text(image_path)

        message += "\n" + extracted_text

    # -----------------------------------
    # PDF PROCESSING
    # -----------------------------------
    uploaded_pdf = request.files.get('pdf')

    if uploaded_pdf and uploaded_pdf.filename != '':

        pdf_path = os.path.join(
            app.config['PDF_FOLDER'],
            uploaded_pdf.filename
        )

        uploaded_pdf.save(pdf_path)

        extracted_pdf_text = extract_pdf_text(pdf_path)

        message += "\n" + extracted_pdf_text

    # -----------------------------------
    # AI ANALYSIS
    # -----------------------------------
    analysis = analyze_message(message)

    # -----------------------------------
    # SAVE TO DATABASE
    # -----------------------------------
    conn = sqlite3.connect('database/scam_reports.db')

    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO scans (

            message,
            result,
            risk_score,
            threat_level,
            scan_time

        )

        VALUES (?, ?, ?, ?, ?)

    ''', (

        message,
        analysis['result'],
        analysis['risk_score'],
        analysis['threat_level'],
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    ))

    conn.commit()

    conn.close()

    print("Scan saved successfully.")

    # -----------------------------------
    # SHOW RESULT PAGE
    # -----------------------------------
    return render_template(

        'result.html',

        result=analysis['result'],

        risk_score=analysis['risk_score'],

        threat_level=analysis['threat_level'],

        reasons=analysis['reasons'],

        message=message
    )


# -----------------------------------
# HISTORY PAGE
# -----------------------------------
@app.route('/history')
def history():

    if 'user' not in session:

        return redirect(url_for('login'))

    conn = sqlite3.connect('database/scam_reports.db')

    cursor = conn.cursor()

    cursor.execute('''
        SELECT
            message,
            result,
            risk_score,
            threat_level,
            scan_time

        FROM scans

        ORDER BY id DESC
    ''')

    scans = cursor.fetchall()

    conn.close()

    return render_template(
        'history.html',
        scans=scans
    )


# -----------------------------------
# DASHBOARD PAGE
# -----------------------------------
@app.route('/dashboard')
def dashboard():

    if 'user' not in session:

        return redirect(url_for('login'))

    conn = sqlite3.connect('database/scam_reports.db')

    cursor = conn.cursor()

    # Total scans
    cursor.execute('SELECT COUNT(*) FROM scans')
    total_scans = cursor.fetchone()[0]

    # Scam count
    cursor.execute("""
        SELECT COUNT(*)
        FROM scans
        WHERE result LIKE '%SCAM%'
    """)
    total_scams = cursor.fetchone()[0]

    # Safe count
    cursor.execute("""
        SELECT COUNT(*)
        FROM scans
        WHERE result LIKE '%SAFE%'
    """)
    total_safe = cursor.fetchone()[0]

    # Suspicious count
    cursor.execute("""
        SELECT COUNT(*)
        FROM scans
        WHERE result LIKE '%SUSPICIOUS%'
    """)
    total_suspicious = cursor.fetchone()[0]

    conn.close()

    return render_template(

        'dashboard.html',

        total_scans=total_scans,

        total_scams=total_scams,

        total_safe=total_safe,

        total_suspicious=total_suspicious
    )


# -----------------------------------
# MAIN
# -----------------------------------
# -----------------------------------
# GENERATE PDF REPORT
# -----------------------------------
@app.route('/generate-report')
def generate_report():

    # Example temporary data
    result = "SCAM ALERT ⚠️"

    risk_score = 92

    threat_level = "HIGH RISK"

    message = "Suspicious internship scam detected."

    reasons = [
        "Phishing URL detected",
        "Fake HR impersonation",
        "Scam keywords identified"
    ]

    output_path = "report.pdf"

    generate_pdf_report(
        result,
        risk_score,
        threat_level,
        message,
        reasons,
        output_path
    )

    return send_file(
        output_path,
        as_attachment=True
    )

if __name__ == '__main__':

    init_db()

    app.run(debug=True)