# Rent Management Application

A Flask-based web application for managing rental properties, tenants, and payments with electricity meter tracking.

## Features

- ✅ User authentication (login/register)
- 👥 Tenant management (add, edit, delete)
- 🏢 Unit management with rent amounts
- ⚡ Electricity meter readings
- 💰 Payment tracking with automatic electricity cost calculation
- 📊 Dashboard with statistics
- 📥 Excel export of tenant payment history

## Setup Instructions

### 1. Clone/Download the Project

Create the following folder structure:
```
rent-manager/
├── app.py
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── tenants.html
│   ├── add_tenant.html
│   ├── edit_tenant.html
│   ├── units.html
│   ├── add_unit.html
│   ├── edit_unit.html
│   ├── add_meter_reading.html
│   ├── add_payment.html
│   └── payments.html
└── README.md
```

### 2. Setup Supabase Database

1. Go to [Supabase](https://supabase.com/) and create a free account
2. Create a new project
3. Go to Project Settings > Database
4. Copy your connection string (it will look like):
   ```
   postgresql://postgres:[YOUR_PASSWORD]@db.xxxxx.supabase.co:5432/postgres
   ```
5. The database tables will be created automatically when you first run the app

### 3. Local Testing

1. Install Python 3.8+ if not already installed
2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```
3. Activate virtual environment:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Set environment variable for database (replace with your actual connection string):
   - Windows: `set DATABASE_URL=postgresql://postgres:[YOUR_PASSWORD]@db.xxxxx.supabase.co:5432/postgres`
   - Mac/Linux: `export DATABASE_URL=postgresql://postgres.ioohoaddeunnsyekbzrp:[YOUR-PASSWORD]@aws-1-ap-southeast-1.pooler.supabase.com:6543/postgres`

6. Run the app:
   ```bash
   python app.py
   ```
7. Open browser and go to `http://localhost:5000`
8. Register a new account and start using the app

### 4. Deploy to Render (Free)

1. Create a [Render account](https://render.com/)
2. Push your code to GitHub (create a new repository)
3. In Render dashboard, click "New +" and select "Web Service"
4. Connect your GitHub repository
5. Configure the service:
   - **Name**: rent-manager (or any name you prefer)
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
6. Add Environment Variables:
   - Key: `DATABASE_URL`
   - Value: Your Supabase connection string
   - Key: `SECRET_KEY`
   - Value: Any random string (e.g., `your-secret-key-12345`)
7. Click "Create Web Service"
8. Wait for deployment (takes 2-5 minutes)
9. Once deployed, you'll get a URL like `https://rent-manager-xxxx.onrender.com`

**Note**: Free tier on Render will sleep after 15 minutes of inactivity. First request after sleep takes 30-60 seconds to wake up.

## Usage Guide

### First Time Setup

1. **Register**: Create your admin account
2. **Add Tenants**: Go to Tenants → Add Tenant
3. **Add Units**: Go to Units → Add Unit (assign tenants to units)
4. **Add Initial Meter Readings**: If using electricity tracking, add initial meter readings

### Recording a Payment

1. Go to Dashboard → Record Payment
2. Select tenant and unit
3. Enter billing month and amount paid
4. (Optional) Enter new electricity meter reading
   - The system will automatically calculate consumption and cost
   - Based on the last reading for that unit
5. Click "Record Payment"

### Downloading Payment History

1. Go to "View All Payments" from dashboard
2. Select a tenant from the dropdown
3. Click "Download Excel"
4. Opens an Excel file with all payments for that tenant

## Database Schema

- **Users**: Admin accounts
- **Tenants**: Tenant information
- **Units**: Property units with rent amounts
- **MeterReadings**: Electricity meter history
- **Payments**: Payment records with electricity costs

## Tips

- Record meter readings separately if you want to track them independently
- When recording a payment, you can also add a new meter reading simultaneously
- Electricity cost is auto-calculated when you enter a new meter reading
- Use the notes field in payments for any additional information
- Excel exports include all payment history for easy record-keeping

## Security Notes

- Change the SECRET_KEY in production
- Use strong passwords for your admin account
- Your Supabase password should be strong and kept private
- The app is designed for single-user use 

## Troubleshooting

**Database Connection Error**: Make sure your DATABASE_URL is correct and includes the password

**Tables Not Created**: The app creates tables automatically on first run. If there's an error, check your database permissions.

**Render App Sleeping**: Free tier sleeps after inactivity. First request wakes it up (takes ~30-60 seconds).

## Support

For issues or questions, check:
- Supabase logs in your Supabase dashboard
- Render logs in your Render dashboard
- Browser console for JavaScript errors

Enjoy managing your rental properties! 🏠