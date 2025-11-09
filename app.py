from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file
from werkzeug.security import generate_password_hash, check_password_hash
import psycopg
from psycopg.rows import dict_row
from datetime import datetime
import os
from functools import wraps
import io
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')

# Database connection
def get_db_connection():
    conn = psycopg.connect(
        os.environ.get('DATABASE_URL', 'postgresql://postgres.ioohoaddeunnsyekbzrp:[Your Password]@aws-1-ap-southeast-1.pooler.supabase.com:6543/postgres'),
        row_factory=dict_row
    )
    return conn


# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Initialize database tables
def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Create tables
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            created_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS tenants (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            phone VARCHAR(20),
            email VARCHAR(100),
            joined_on DATE DEFAULT CURRENT_DATE,
            active BOOLEAN DEFAULT TRUE
        )
    ''')
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS units (
            id SERIAL PRIMARY KEY,
            unit_number VARCHAR(50) NOT NULL,
            tenant_id INTEGER REFERENCES tenants(id) ON DELETE SET NULL,
            rent_amount DECIMAL(10, 2) NOT NULL,
            active BOOLEAN DEFAULT TRUE
        )
    ''')
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS meter_readings (
            id SERIAL PRIMARY KEY,
            unit_id INTEGER REFERENCES units(id) ON DELETE CASCADE,
            reading_date DATE NOT NULL,
            reading_value DECIMAL(10, 2) NOT NULL,
            reading_type VARCHAR(50) DEFAULT 'electricity'
        )
    ''')
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS payments (
            id SERIAL PRIMARY KEY,
            tenant_id INTEGER REFERENCES tenants(id) ON DELETE CASCADE,
            unit_id INTEGER REFERENCES units(id) ON DELETE CASCADE,
            amount_paid DECIMAL(10, 2) NOT NULL,
            elec_reading DECIMAL(10, 2),
            elec_consumption DECIMAL(10, 2),
            elec_cost DECIMAL(10, 2),
            billing_month VARCHAR(7),
            billing_date DATE,
            paid_on DATE DEFAULT CURRENT_DATE,
            notes TEXT
        )
    ''')
    
    conn.commit()
    cur.close()
    conn.close()

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT * FROM users WHERE email = %s', (email,))
        user = cur.fetchone()
        cur.close()
        conn.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        try:
            password_hash = generate_password_hash(password)
            cur.execute('INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)',
                       (name, email, password_hash))
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except psycopg.IntegrityError:
            conn.rollback()
            flash('Email already exists', 'error')
        finally:
            cur.close()
            conn.close()
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Get statistics
    cur.execute('SELECT COUNT(*) as count FROM tenants WHERE active = TRUE')
    total_tenants = cur.fetchone()['count']
    
    cur.execute('SELECT COUNT(*) as count FROM units WHERE active = TRUE')
    total_units = cur.fetchone()['count']
    
    cur.execute('SELECT COALESCE(SUM(amount_paid), 0) as total FROM payments WHERE EXTRACT(MONTH FROM paid_on) = EXTRACT(MONTH FROM CURRENT_DATE)')
    monthly_revenue = cur.fetchone()['total']
    
    # Get recent payments
    cur.execute('''
        SELECT p.*, t.name as tenant_name, u.unit_number 
        FROM payments p
        JOIN tenants t ON p.tenant_id = t.id
        JOIN units u ON p.unit_id = u.id
        ORDER BY p.paid_on DESC
        LIMIT 5
    ''')
    recent_payments = cur.fetchall()
    
    cur.close()
    conn.close()
    
    return render_template('dashboard.html', 
                         total_tenants=total_tenants,
                         total_units=total_units,
                         monthly_revenue=monthly_revenue,
                         recent_payments=recent_payments)

@app.route('/tenants')
@login_required
def tenants():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM tenants WHERE active = TRUE ORDER BY name')
    tenants = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('tenants.html', tenants=tenants)

@app.route('/tenants/add', methods=['GET', 'POST'])
@login_required
def add_tenant():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        email = request.form['email']
        joined_on = request.form['joined_on']
        
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('INSERT INTO tenants (name, phone, email, joined_on) VALUES (%s, %s, %s, %s)',
                   (name, phone, email, joined_on))
        conn.commit()
        cur.close()
        conn.close()
        
        flash('Tenant added successfully!', 'success')
        return redirect(url_for('tenants'))
    
    return render_template('add_tenant.html')

@app.route('/tenants/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_tenant(id):
    conn = get_db_connection()
    cur = conn.cursor()
    
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        email = request.form['email']
        joined_on = request.form['joined_on']
        
        cur.execute('UPDATE tenants SET name=%s, phone=%s, email=%s, joined_on=%s WHERE id=%s',
                   (name, phone, email, joined_on, id))
        conn.commit()
        cur.close()
        conn.close()
        
        flash('Tenant updated successfully!', 'success')
        return redirect(url_for('tenants'))
    
    cur.execute('SELECT * FROM tenants WHERE id = %s', (id,))
    tenant = cur.fetchone()
    cur.close()
    conn.close()
    
    return render_template('edit_tenant.html', tenant=tenant)

@app.route('/tenants/delete/<int:id>')
@login_required
def delete_tenant(id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('UPDATE tenants SET active = FALSE WHERE id = %s', (id,))
    conn.commit()
    cur.close()
    conn.close()
    
    flash('Tenant deleted successfully!', 'success')
    return redirect(url_for('tenants'))

@app.route('/units')
@login_required
def units():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        SELECT u.*, t.name as tenant_name 
        FROM units u
        LEFT JOIN tenants t ON u.tenant_id = t.id
        WHERE u.active = TRUE
        ORDER BY u.unit_number
    ''')
    units = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('units.html', units=units)

@app.route('/units/add', methods=['GET', 'POST'])
@login_required
def add_unit():
    conn = get_db_connection()
    cur = conn.cursor()
    
    if request.method == 'POST':
        unit_number = request.form['unit_number']
        tenant_id = request.form.get('tenant_id') or None
        rent_amount = request.form['rent_amount']
        
        cur.execute('INSERT INTO units (unit_number, tenant_id, rent_amount) VALUES (%s, %s, %s)',
                   (unit_number, tenant_id, rent_amount))
        conn.commit()
        cur.close()
        conn.close()
        
        flash('Unit added successfully!', 'success')
        return redirect(url_for('units'))
    
    cur.execute('SELECT * FROM tenants WHERE active = TRUE ORDER BY name')
    tenants = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template('add_unit.html', tenants=tenants)

@app.route('/units/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_unit(id):
    conn = get_db_connection()
    cur = conn.cursor()
    
    if request.method == 'POST':
        unit_number = request.form['unit_number']
        tenant_id = request.form.get('tenant_id') or None
        rent_amount = request.form['rent_amount']
        
        cur.execute('UPDATE units SET unit_number=%s, tenant_id=%s, rent_amount=%s WHERE id=%s',
                   (unit_number, tenant_id, rent_amount, id))
        conn.commit()
        cur.close()
        conn.close()
        
        flash('Unit updated successfully!', 'success')
        return redirect(url_for('units'))
    
    cur.execute('SELECT * FROM units WHERE id = %s', (id,))
    unit = cur.fetchone()
    cur.execute('SELECT * FROM tenants WHERE active = TRUE ORDER BY name')
    tenants = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template('edit_unit.html', unit=unit, tenants=tenants)

@app.route('/units/delete/<int:id>')
@login_required
def delete_unit(id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('UPDATE units SET active = FALSE WHERE id = %s', (id,))
    conn.commit()
    cur.close()
    conn.close()
    
    flash('Unit deleted successfully!', 'success')
    return redirect(url_for('units'))

@app.route('/meter-readings/add', methods=['GET', 'POST'])
@login_required
def add_meter_reading():
    conn = get_db_connection()
    cur = conn.cursor()
    
    if request.method == 'POST':
        unit_id = request.form['unit_id']
        reading_date = request.form['reading_date']
        reading_value = request.form['reading_value']
        
        cur.execute('INSERT INTO meter_readings (unit_id, reading_date, reading_value) VALUES (%s, %s, %s)',
                   (unit_id, reading_date, reading_value))
        conn.commit()
        cur.close()
        conn.close()
        
        flash('Meter reading added successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    cur.execute('SELECT * FROM units WHERE active = TRUE ORDER BY unit_number')
    units = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template('add_meter_reading.html', units=units)

@app.route('/payments/add', methods=['GET', 'POST'])
@login_required
def add_payment():
    conn = get_db_connection()
    cur = conn.cursor()
    
    if request.method == 'POST':
        tenant_id = request.form['tenant_id']
        unit_id = request.form['unit_id']
        billing_month = request.form['billing_month']
        amount_paid = request.form['amount_paid']
        elec_reading = request.form.get('elec_reading')
        elec_rate = request.form.get('elec_rate', 0)
        paid_on = request.form['paid_on']
        notes = request.form.get('notes', '')
        
        elec_consumption = 0
        elec_cost = 0
        
        if elec_reading:
            # Get last meter reading for this unit
            cur.execute('''
                SELECT reading_value FROM meter_readings 
                WHERE unit_id = %s 
                ORDER BY reading_date DESC 
                LIMIT 1
            ''', (unit_id,))
            last_reading = cur.fetchone()
            
            if last_reading:
                elec_consumption = float(elec_reading) - float(last_reading['reading_value'])
                elec_cost = elec_consumption * float(elec_rate)
            
            # Insert new meter reading
            cur.execute('INSERT INTO meter_readings (unit_id, reading_date, reading_value) VALUES (%s, %s, %s)',
                       (unit_id, paid_on, elec_reading))
        
        cur.execute('''
            INSERT INTO payments (tenant_id, unit_id, amount_paid, elec_reading, elec_consumption, 
                                elec_cost, billing_month, paid_on, notes)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', (tenant_id, unit_id, amount_paid, elec_reading, elec_consumption, elec_cost, 
              billing_month, paid_on, notes))
        
        conn.commit()
        cur.close()
        conn.close()
        
        flash('Payment recorded successfully!', 'success')
        return redirect(url_for('payments'))
    
    cur.execute('SELECT * FROM tenants WHERE active = TRUE ORDER BY name')
    tenants = cur.fetchall()
    cur.execute('SELECT * FROM units WHERE active = TRUE ORDER BY unit_number')
    units = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template('add_payment.html', tenants=tenants, units=units)

@app.route('/payments')
@login_required
def payments():
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute('''
        SELECT p.*, t.name as tenant_name, u.unit_number 
        FROM payments p
        JOIN tenants t ON p.tenant_id = t.id
        JOIN units u ON p.unit_id = u.id
        ORDER BY p.paid_on DESC
    ''')
    payments = cur.fetchall()
    
    cur.execute('SELECT * FROM tenants WHERE active = TRUE ORDER BY name')
    tenants = cur.fetchall()
    
    cur.close()
    conn.close()
    
    return render_template('payments.html', payments=payments, tenants=tenants)

@app.route('/payments/delete/<int:id>')
@login_required
def delete_payment(id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('DELETE FROM payments WHERE id = %s', (id,))
    conn.commit()
    cur.close()
    conn.close()
    
    flash('Payment deleted successfully!', 'success')
    return redirect(url_for('payments'))

@app.route('/payments/download/<int:tenant_id>')
@login_required
def download_payments(tenant_id):
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute('SELECT name FROM tenants WHERE id = %s', (tenant_id,))
    tenant = cur.fetchone()
    
    cur.execute('''
        SELECT p.*, u.unit_number 
        FROM payments p
        JOIN units u ON p.unit_id = u.id
        WHERE p.tenant_id = %s
        ORDER BY p.paid_on DESC
    ''', (tenant_id,))
    payments = cur.fetchall()
    
    cur.close()
    conn.close()
    
    # Create Excel file
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Payments"
    
    # Header styling
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    
    headers = ['Date Paid', 'Billing Month', 'Unit', 'Amount Paid', 'Elec Reading', 
               'Elec Consumption', 'Elec Cost', 'Notes']
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center')
    
    # Data rows
    for row, payment in enumerate(payments, 2):
        ws.cell(row=row, column=1, value=payment['paid_on'].strftime('%Y-%m-%d') if payment['paid_on'] else '')
        ws.cell(row=row, column=2, value=payment['billing_month'])
        ws.cell(row=row, column=3, value=payment['unit_number'])
        ws.cell(row=row, column=4, value=float(payment['amount_paid']) if payment['amount_paid'] else 0)
        ws.cell(row=row, column=5, value=float(payment['elec_reading']) if payment['elec_reading'] else '')
        ws.cell(row=row, column=6, value=float(payment['elec_consumption']) if payment['elec_consumption'] else '')
        ws.cell(row=row, column=7, value=float(payment['elec_cost']) if payment['elec_cost'] else '')
        ws.cell(row=row, column=8, value=payment['notes'])
    
    # Adjust column widths
    for col in ws.columns:
        max_length = 0
        column = col[0].column_letter
        for cell in col:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(cell.value)
            except:
                pass
        adjusted_width = (max_length + 2)
        ws.column_dimensions[column].width = adjusted_width
    
    # Save to BytesIO
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    filename = f"{tenant['name']}_payments_{datetime.now().strftime('%Y%m%d')}.xlsx"
    
    return send_file(output, 
                    mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    as_attachment=True,
                    download_name=filename)

@app.route('/get-last-reading/<int:unit_id>')
@login_required
def get_last_reading(unit_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        SELECT reading_value FROM meter_readings 
        WHERE unit_id = %s 
        ORDER BY reading_date DESC 
        LIMIT 1
    ''', (unit_id,))
    result = cur.fetchone()
    cur.close()
    conn.close()
    
    if result:
        return {'last_reading': float(result['reading_value'])}
    return {'last_reading': 0}

if __name__ == '__main__':
    init_db()
    app.run(debug=True)