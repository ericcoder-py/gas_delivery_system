# GasConnect

## 1) Description

GasConnect is a modern gas delivery and cylinder management website built for customers and administrators. Customers can order cooking gas refills, buy new cylinders, sell empty cylinders, purchase gas burners and grillers, track orders, and receive delivery notifications. The admin dashboard supports order management, rider assignment, product inventory, customer records, editable business schedules, and sales analytics.

## 2) Technologies Used

- HTML
- CSS
- JavaScript
- Bootstrap 5
- Python Flask
- Flask-SQLAlchemy
- Flask-Login
- PostgreSQL
- SQLite fallback for local testing
- Chart.js for admin analytics
- Google Maps embed and browser geolocation support

## 3) Few Key Features

- Customer registration, email/password login, profile updates, order history, and reorder.
- Gas refill, new cylinder, empty cylinder buyback, burner, and griller ordering.
- Automatic distance estimation, delivery fee calculation, product cost calculation, and itemized invoice.
- Order tracking with generated order numbers, progress bar, status timeline, and rider details.
- Website notification popups for order confirmation, rider assignment, rider arrival, and delivery completion.
- Secure admin dashboard for managing orders, products, customers, inventory, schedules, and analytics.

## 4) A Short Paragraph On The Process

The project was built by first defining the database models and business logic for users, products, orders, order items, notifications, and business schedules. After that, the customer routes, authentication flow, order pricing system, and tracking pages were implemented. The admin dashboard was then added for operational control, followed by responsive Bootstrap templates, custom CSS, JavaScript for live invoice updates, notification polling, and tests to confirm the main workflows load correctly.

## 5) How To Run The Project

Open the project folder in VS Code, then run these commands in PowerShell:

```powershell
cd "C:\Users\Administrator\Desktop\Gas project"

python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
flask --app app.py init-db
flask --app app.py run
```

Open the website in your browser:

```text
http://127.0.0.1:5000
```

Default admin login:

```text
Email: admin@gasconnect.local
Password: Admin@12345
```

For PostgreSQL, copy `.env.example` to `.env`, update `DATABASE_URL`, create the PostgreSQL database, then run:

```powershell
flask --app app.py init-db
```

You can also run the test suite with:

```powershell
pytest
```

## 6) A Small Video Preview

Add a short demo video at `docs/gasconnect-preview.mp4`, then GitHub or VS Code Markdown preview can show it here:

```html
<video src="docs/gasconnect-preview.mp4" controls width="640"></video>
```

If the video does not render in your Markdown viewer, open `docs/gasconnect-preview.mp4` directly from the project folder.
