from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
import hashlib
import os
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = 'visioncare_secret_key_2024'

DB_PATH = 'vision_care.db'

# ─── DB INIT ────────────────────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name     TEXT NOT NULL,
            email    TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            phone    TEXT
        );
        CREATE TABLE IF NOT EXISTS appointments (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id          INTEGER,
            name             TEXT NOT NULL,
            email            TEXT NOT NULL,
            phone            TEXT NOT NULL,
            doctor_name      TEXT NOT NULL,
            appointment_date TEXT NOT NULL,
            appointment_time TEXT NOT NULL,
            message          TEXT,
            status           TEXT DEFAULT 'Pending',
            created_at       TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS admin (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        );
    ''')
    # Seed default admin (admin / admin123)
    hashed = hashlib.sha256('admin123'.encode()).hexdigest()
    c.execute("INSERT OR IGNORE INTO admin (username, password) VALUES (?, ?)", ('admin', hashed))
    conn.commit()
    conn.close()

# ─── HELPERS ────────────────────────────────────────────────────────────────

def hash_pw(pw): return hashlib.sha256(pw.encode()).hexdigest()

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Admin access required.', 'danger')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated

# ─── PUBLIC ROUTES ──────────────────────────────────────────────────────────

@app.route('/')
def index(): return render_template('index.html')

@app.route('/about')
def about(): return render_template('about.html')

@app.route('/services')
def services(): return render_template('services.html')

@app.route('/contact')
def contact(): return render_template('contact.html')

# ─── AUTH ───────────────────────────────────────────────────────────────────

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name  = request.form['name'].strip()
        email = request.form['email'].strip()
        phone = request.form['phone'].strip()
        pw    = request.form['password']
        conn  = get_db()
        try:
            conn.execute("INSERT INTO users (name,email,password,phone) VALUES (?,?,?,?)",
                         (name, email, hash_pw(pw), phone))
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already registered.', 'danger')
        finally:
            conn.close()
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip()
        pw    = request.form['password']
        conn  = get_db()
        user  = conn.execute("SELECT * FROM users WHERE email=? AND password=?",
                              (email, hash_pw(pw))).fetchone()
        conn.close()
        if user:
            session['user_id']   = user['id']
            session['user_name'] = user['name']
            flash(f'Welcome back, {user["name"]}!', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid credentials.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('index'))

# ─── CLIENT ─────────────────────────────────────────────────────────────────

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db()
    apts = conn.execute("SELECT * FROM appointments WHERE user_id=? ORDER BY created_at DESC",
                        (session['user_id'],)).fetchall()
    stats = {
        'total':    len(apts),
        'pending':  sum(1 for a in apts if a['status']=='Pending'),
        'accepted': sum(1 for a in apts if a['status']=='Accepted'),
        'rejected': sum(1 for a in apts if a['status']=='Rejected'),
    }
    conn.close()
    return render_template('dashboard.html', appointments=apts, stats=stats)

@app.route('/appointment', methods=['GET','POST'])
@login_required
def appointment():
    if request.method == 'POST':
        data = {k: request.form[k].strip() for k in
                ['name','email','phone','doctor_name','appointment_date','appointment_time','message']}
        conn = get_db()
        conn.execute("""INSERT INTO appointments
            (user_id,name,email,phone,doctor_name,appointment_date,appointment_time,message)
            VALUES (?,?,?,?,?,?,?,?)""",
            (session['user_id'], data['name'], data['email'], data['phone'],
             data['doctor_name'], data['appointment_date'], data['appointment_time'], data['message']))
        conn.commit()
        conn.close()
        flash('Appointment booked successfully!', 'success')
        return redirect(url_for('status'))
    return render_template('appointment.html')

@app.route('/status')
@login_required
def status():
    conn = get_db()
    apts = conn.execute("SELECT * FROM appointments WHERE user_id=? ORDER BY created_at DESC",
                        (session['user_id'],)).fetchall()
    conn.close()
    return render_template('status.html', appointments=apts)

# ─── ADMIN ──────────────────────────────────────────────────────────────────

@app.route('/admin', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        pw       = request.form['password']
        conn     = get_db()
        admin    = conn.execute("SELECT * FROM admin WHERE username=? AND password=?",
                                 (username, hash_pw(pw))).fetchone()
        conn.close()
        if admin:
            session['admin_id']   = admin['id']
            session['admin_name'] = admin['username']
            return redirect(url_for('admin_dashboard'))
        flash('Invalid admin credentials.', 'danger')
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_id', None)
    session.pop('admin_name', None)
    return redirect(url_for('admin_login'))

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    conn = get_db()
    apts = conn.execute("SELECT * FROM appointments ORDER BY created_at DESC").fetchall()
    stats = {
        'total':    len(apts),
        'pending':  sum(1 for a in apts if a['status']=='Pending'),
        'accepted': sum(1 for a in apts if a['status']=='Accepted'),
        'rejected': sum(1 for a in apts if a['status']=='Rejected'),
    }
    conn.close()
    return render_template('admin_dashboard.html', appointments=apts, stats=stats)

@app.route('/admin/appointments')
@admin_required
def manage_appointments():
    q    = request.args.get('q','')
    conn = get_db()
    if q:
        apts = conn.execute("""SELECT * FROM appointments
            WHERE email LIKE ? OR phone LIKE ? OR name LIKE ?
            ORDER BY created_at DESC""", (f'%{q}%',f'%{q}%',f'%{q}%')).fetchall()
    else:
        apts = conn.execute("SELECT * FROM appointments ORDER BY created_at DESC").fetchall()
    conn.close()
    return render_template('manage_appointments.html', appointments=apts, query=q)

@app.route('/admin/appointment/<int:apt_id>/<action>')
@admin_required
def update_appointment(apt_id, action):
    status_map = {'accept':'Accepted','reject':'Rejected'}
    if action in status_map:
        conn = get_db()
        conn.execute("UPDATE appointments SET status=? WHERE id=?", (status_map[action], apt_id))
        conn.commit()
        conn.close()
        flash(f'Appointment {status_map[action]}.', 'success')
    elif action == 'delete':
        conn = get_db()
        conn.execute("DELETE FROM appointments WHERE id=?", (apt_id,))
        conn.commit()
        conn.close()
        flash('Appointment deleted.', 'info')
    return redirect(url_for('manage_appointments'))

# ─── API ────────────────────────────────────────────────────────────────────

@app.route('/api/stats')
@admin_required
def api_stats():
    conn  = get_db()
    total = conn.execute("SELECT COUNT(*) FROM appointments").fetchone()[0]
    pend  = conn.execute("SELECT COUNT(*) FROM appointments WHERE status='Pending'").fetchone()[0]
    acc   = conn.execute("SELECT COUNT(*) FROM appointments WHERE status='Accepted'").fetchone()[0]
    rej   = conn.execute("SELECT COUNT(*) FROM appointments WHERE status='Rejected'").fetchone()[0]
    conn.close()
    return jsonify(total=total, pending=pend, accepted=acc, rejected=rej)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
