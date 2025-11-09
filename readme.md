Here's a more conversational, human-sounding version of your README file. It keeps all your excellent technical details but frames them in a more welcoming way.

-----

# 🏠 Rent Management Application

This is a simple but powerful Flask app designed to help you manage rental properties, keep track of tenants, and log payments. It even includes electricity meter tracking to automatically calculate costs.

Whether you're managing a few units or just want to digitize your records, this app has you covered.

## ✨ Features

  - ✅ User authentication (login/register)
  - 👥 Tenant management (add, edit, delete)
  - 🏢 Unit management with rent amounts
  - ⚡ Electricity meter readings
  - 💰 Payment tracking with automatic electricity cost calculation
  - 📊 A simple dashboard with key statistics
  - 📥 Excel export of tenant payment history

-----

## 🚀 How to Get Started

### 1\. Get the Code & Project Files

First, you'll need to get the project files. You can either clone this repository or download it as a ZIP. The project is structured like this:

```
rent-manager/
├── app.py                 # The main Flask application
├── requirements.txt       # All the Python packages needed
├── templates/             # All the HTML files
│   ├── base.html
│   ├── login.html
│   ├── ... (and all other HTML pages)
└── README.md              # This file!
```

### 2\. Set Up Your Database (with Supabase)

This project uses [Supabase](https://supabase.com/) for the database, which gives you a powerful Postgres database for free.

1.  **Create a free Supabase account** and make a new project.
2.  Once your project is ready, go to **Project Settings \> Database**.
3.  Find the **Connection string** (it starts with `postgresql://...`). Copy this—you'll need it in a moment.
4.  **That's it for the database\!** You don't need to create any tables; the app will do that for you the first time it runs.

### 3\. Run It On Your Local Machine

Let's get it running on your own computer for testing.

1.  **Make sure you have Python 3.8+** installed.
2.  **Create a virtual environment.** This is a best practice to keep project dependencies separate.
    ```bash
    python -m venv venv
    ```
3.  **Activate the environment:**
      * On Mac/Linux: `source venv/bin/activate`
      * On Windows: `venv\Scripts\activate`
4.  **Install the required packages:**
    ```bash
    pip install -r requirements.txt
    ```
5.  **Set the environment variable** so the app knows where to find your database. Replace the string with the one you copied from Supabase.
      * On Mac/Linux:
        ```bash
        export DATABASE_URL='postgresql://postgres:[YOUR_PASSWORD]@db.xxxxx.supabase.co:5432/postgres'
        ```
      * On Windows:
        ```bash
        set DATABASE_URL=postgresql://postgres:[YOUR_PASSWORD]@db.xxxxx.supabase.co:5432/postgres
        ```
6.  **Run the app\!**
    ```bash
    python app.py
    ```
7.  Open your browser and go to `http://localhost:5000`. You should see the registration page.

### 4\. Deploy to the Web (with Render)

Want to access your app from anywhere? You can deploy it for free on [Render](https://render.com/).

1.  **Push your code** to a new repository on GitHub.
2.  **Create a Render account** and link your GitHub.
3.  In the Render dashboard, click **"New +" \> "Web Service"**.
4.  Connect the GitHub repository you just created.
5.  **Use these settings:**
      * **Name**: `rent-manager` (or anything you like)
      * **Environment**: Python 3
      * **Build Command**: `pip install -r requirements.txt`
      * **Start Command**: `gunicorn app:app`
6.  **Add your Environment Variables:**
      * **Key**: `DATABASE_URL`
      * **Value**: Your Supabase connection string (the same one you used locally)
      * **Key**: `SECRET_KEY`
      * **Value**: A long, random string for security (e.g., `my-super-secret-key-98765`)
7.  Click **"Create Web Service"**. Render will build and deploy your app.
8.  Once it's live, you'll get a public URL (like `https://rent-manager-xxxx.onrender.com`).

> **Note**: Render's free tier will "sleep" after 15 minutes of inactivity. This means the first person to visit it after a break might have to wait 30-60 seconds for it to wake up.

-----

## 🧑‍🏫 How to Use the App

### Your First Steps

1.  **Register:** Create your admin account. This is the only account you'll need.
2.  **Add Tenants:** Go to the "Tenants" page and start adding your tenants' information.
3.  **Add Units:** Go to the "Units" page to create your property units (e.g., "Apartment 101") and assign tenants to them.
4.  **Add Initial Meter Readings:** If you're tracking electricity, add the starting meter reading for each unit.

### Recording a New Payment

This is the main workflow.

1.  Go to the Dashboard and click **"Record Payment"**.
2.  Select the tenant and their unit.
3.  Enter the billing month and the amount they paid.
4.  **(Optional) Enter the new electricity meter reading.** The app will automatically find the *previous* reading, calculate the units used, and add the cost to the payment record.
5.  Click **"Record Payment"**.

### Downloading Payment History

1.  From the dashboard, go to **"View All Payments"**.
2.  Select a tenant from the dropdown to filter their history.
3.  Click the **"Download Excel"** button to get a spreadsheet of all payments for that specific tenant.

-----

## 💡 Tips & Notes

  * You can record meter readings separately from payments if you want to log them at different times.
  * The system always looks for the *most recent* meter reading for a unit to calculate consumption, so your data stays accurate.
  * Use the "Notes" field in payments to add extra details (like "Partial payment" or "Late fee included").

## 🔒 A Quick Note on Security

  * **Change the `SECRET_KEY`** in production. Don't use a simple one\!
  * Use a strong password for your admin account and your Supabase database.
  * This app is designed for a **single admin user** (you\!). It doesn't currently support multiple admin accounts or roles.

## 🤔 Troubleshooting

  * **Database Connection Error?** Double-check your `DATABASE_URL`. Make sure you've included your password and that there are no extra spaces or special characters that need escaping.
  * **App Sleeping on Render?** This is normal for the free tier. Just give it a minute to wake up.
  * **Issues?** Check the logs\!
      * On Render, check the "Logs" tab for your service.
      * On Supabase, check the "Logs" section in your project dashboard.
