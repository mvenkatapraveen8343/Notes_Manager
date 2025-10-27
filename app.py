import re
import os
import io
import csv
import random
import smtplib
import pandas as pd
from email.message import EmailMessage
from reportlab.lib.pagesizes import letter
from itsdangerous import URLSafeTimedSerializer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from flask import Flask, render_template, url_for, request, redirect, session, send_file
from database import (db_check_mail, db_delete_file, db_delete_note, db_get_file, db_get_files, 
                      db_get_notes, db_init, db_insert, db_insert_files, db_insert_notes, 
                      db_insert_users, db_login, db_search, db_update_note, db_update_password, 
                      db_verify_otp, db_view_note)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok = True)

db_init()
app.secret_key = 'Praveen'
serializer = URLSafeTimedSerializer(secret_key = app.secret_key)

admin_email = 'mvenkatapraveen8343@gmail.com'
admin_password = 'nvap gqra joea cepa'

def send_mail(to_email, body):

    msg = EmailMessage()
    msg.set_content(body)
    msg["To"] = to_email
    msg["From"] = admin_email
    msg["subject"] = "OTP Verification for Notes Manager."

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
        smtp.login(admin_email, admin_password)
        smtp.send_message(msg)

@app.route('/')
def home():

    return render_template('home.html')

@app.route('/register', methods = ["GET", "POST"])
def register():

    if request.method == "POST":
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
            return render_template('register.html', message = "Invalid Email. Please enter a valid Email", message_type = 'error')            
        if db_check_mail(email):
            return render_template('register.html', message = "Email already exists.", message_type = 'error')
        if len(password) < 8:
            return render_template('register.html', message = "Password must be 8 characters long.", message_type = 'error')
        if not any(ch.isupper() for ch in password):
            return render_template('register.html', message = "Password must contain atleast one uppercase letter.", message_type = 'error')
        if not any(ch.islower() for ch in password):
            return render_template('register.html', message = "Password must contain atleast one lowercase letter.", message_type = 'error')
        if not any(ch.isdigit() for ch in password):
            return render_template('register.html', message = "Password must contain atleast one digit.", message_type = 'error')
        if not any(not ch.isalnum() for ch in password):
            return render_template('register.html', message = "Password must contain atleast one special character.", message_type = 'error')

        otp = str(random.randint(100000, 999999))
        body = f"Your OTP for Verification is {otp}. It is valid for 5 mins only. Please enter the OTP."
        send_mail(email, body)
        db_insert(username, email, password, otp)
        
        return redirect(url_for("verify_otp", email = email))
        
    return render_template('register.html')

@app.route('/verify_otp/<email>', methods = ["GET", "POST"])
def verify_otp(email):

    if request.method == 'POST':
        otp = request.form.get("otp")
        status = db_verify_otp(email, otp)

        if status:
            db_insert_users(email)
            return redirect(url_for('login'))
        else:
            return render_template("verify_otp.html", email = email, message = "Invalid OTP", message_type = 'error')

    return render_template('verify_otp.html', email = email, message = "OTP sent to your Email", message_type = 'success')

@app.route('/login', methods = ["GET", "POST"])
def login():

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = db_login(username, password)

        if user:
            session['user_id'] = user['User_ID']
            session['username'] = user["Username"]

            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', message = "Invalid Credentials", message_type = "error")

    return render_template('login.html')

@app.route('/forgot_password', methods = ["GET", "POST"])
def forgot_password():
        if request.method == "POST":
            email = request.form.get('email')
            if db_check_mail(email):
                token = serializer.dumps(email, salt = 'password-reset')
                reset_url = url_for('reset_password', token = token, _external = True)
                body  = f"Please click on this link to reset: {reset_url}"
                send_mail(email, body)
                
                return redirect(url_for('login'))
            else:
                return render_template('login.html', message = "Email doesn't exist !!! Please register.", message_type = 'error')

        return render_template('forgot_password.html')

@app.route('/reset_password/<token>', methods = ["GET", "POST"])
def reset_password(token):
    
    email = serializer.loads(token, salt = 'password-reset')
    if request.method == 'POST':
        new_password = request.form.get('password')
        db_update_password(new_password, email)

        return render_template('login.html', message = "Password updated successfully.", message_type = 'success')

    return render_template('reset_password.html', token = token)

@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    if 'user_id' in session:
        return render_template('dashboard.html')

    return redirect(url_for('login'))

@app.route('/add_note', methods = ["GET", "POST"])
def add_note():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        user_id = session.get('user_id')
        username = session.get('username')
        db_insert_notes(user_id, username, title, content)

        return redirect(url_for('view_notes'))

    return render_template('add_note.html')

@app.route('/view_notes')
def view_notes():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    notes = db_get_notes(user_id)

    return render_template('view_notes.html', notes = notes)

@app.route('/view_note/<notes_id>')
def view_note(notes_id):

    note = db_view_note(notes_id)

    return render_template('view_note.html', note = note)

@app.route('/update_note/<notes_id>', methods = ["GET", "POST"])
def update_note(notes_id):

    note = db_view_note(notes_id)

    if request.method == 'POST':    

        title = request.form.get('title')
        content = request.form.get('content')
        user_id = session['user_id']
        db_update_note(title, content, user_id, notes_id)

        return redirect(url_for('view_notes'))

    return render_template('update_note.html', note = note)

@app.route('/delete_note/<notes_id>')
def delete_note(notes_id):

    note = db_delete_note(notes_id)

    return redirect(url_for('view_notes', note = note))

@app.route('/upload_file', methods = ['GET', 'POST'])
def upload_file():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        file = request.files.get('file')
        filename = file.filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        user_id = session['user_id']
        db_insert_files(user_id, filename, filepath)
        
        return redirect(url_for('view_files'))

    return render_template('upload_file.html')

@app.route('/view_files')
def view_files():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    files = db_get_files(user_id)

    return render_template('view_files.html', files = files)

@app.route('/view_file/<file_id>')
def view_file(file_id):

    file = db_get_file(file_id)

    return send_file(file['Filepath'], as_attachment = False)

@app.route('/download_file/<file_id>')
def download_file(file_id):

    file = db_get_file(file_id)

    return send_file(file['Filepath'], as_attachment = True)

@app.route('/delete_file/<file_id>')
def delete_file(file_id):

    file = db_get_file(file_id)
    os.remove(file['Filepath'])
    db_delete_file(file_id)

    return redirect(url_for('view_files'))

@app.route('/search', methods = ['GET', 'POST'])
def search():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        query = request.form.get('query')
        user_id = session['user_id']
        notes = db_search(query, user_id)
        return render_template('search.html', notes = notes)

    return render_template('search.html')

@app.route('/export_notes', methods=['GET'])
def export_notes():

    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    notes = db_get_notes(user_id)

    return render_template('export_notes.html', notes=notes)

@app.route('/do_export_notes', methods=['POST'])
def do_export_notes():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    username = session.get('username', 'user')
    selected_ids = request.form.getlist("note_ids")
    export_format = request.form.get("format")

    if not selected_ids:
        return render_template('export_notes.html', message="Please select at least one note.", message_type='error')

    notes = [db_view_note(note_id) for note_id in selected_ids]

    # TXT export
    if export_format == "txt":
        output = io.StringIO()
        for note in notes:
            output.write(f"Title: {note['Title']}\n")
            output.write(f"Content: {note['Content']}\n\n")
        output.seek(0)
        return send_file(
            io.BytesIO(output.getvalue().encode()),
            as_attachment=True,
            download_name=f"{username}_notes.txt",
            mimetype="text/plain"
        )

    # CSV export
    elif export_format == "csv":
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Title", "Content"])
        for note in notes:
            writer.writerow([note['Title'], note['Content']])
        output.seek(0)
        return send_file(
            io.BytesIO(output.getvalue().encode()),
            as_attachment=True,
            download_name=f"{username}_notes.csv",
            mimetype="text/csv"
        )

    # Excel export
    elif export_format == "excel":
        df = pd.DataFrame(notes)
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Notes")
        output.seek(0)
        return send_file(
            output,
            as_attachment=True,
            download_name=f"{username}_notes.xlsx",
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    # PDF export
    elif export_format == "pdf":
        output = io.BytesIO()
        doc = SimpleDocTemplate(output, pagesize=letter,
                                rightMargin=40, leftMargin=40,
                                topMargin=50, bottomMargin=40)

        styles = getSampleStyleSheet()
        story = []

        for note in notes:
            story.append(Paragraph(f"<b>Title:</b> {note['Title']}", styles["Heading3"]))
            story.append(Spacer(1, 10))
            story.append(Paragraph(note['Content'].replace("\n", "<br/>"), styles["Normal"]))
            story.append(Spacer(1, 20))

        doc.build(story)
        output.seek(0)
        return send_file(
            output,
            as_attachment=True,
            download_name=f"{username}_notes.pdf",
            mimetype="application/pdf"
        )

    else:
        return "Unsupported format", 400

@app.route('/logout')
def logout():
    if "user_id" in session:
        session.clear()

    return redirect(url_for('login'))

if __name__ == "__main__":
    app.run(debug=True)