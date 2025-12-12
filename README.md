Real Estate FAQ Chatbot (Flask)

Overview
- Flask app with SQLite database
- Chatbot answers from FAQ entries (basic keyword overlap matching)
- Admin panel: create/update/delete FAQs, change background color, set funds

Structure
- app.py: Flask server, routes, SQLite access
- templates/: index.html (chat UI), admin.html (admin panel)
- static/: styles.css, app.js (chat logic), admin.js (admin logic)
- requirements.txt: Python dependencies
- .env: ADMIN_PASSWORD and PORT

Run locally
1) Create and activate a virtual environment (Windows PowerShell)
   python -m venv .venv
   .venv\\Scripts\\Activate.ps1

2) Install dependencies
   pip install -r requirements.txt

3) Start the server (from the flask_app folder)
   python app.py

4) Open in browser
   http://localhost:5000/
   http://localhost:5000/admin

Admin auth
- Admin auth uses header X-Admin-Auth with the password from .env (default admin123).
- In the Admin Panel page, enter the password in the password field before performing actions.

Database
- SQLite file is stored at flask_app/data.db.
- The app seeds 10 default FAQs and default settings on first run.

Notes
- This is a minimal demo; do not use the simple header-based auth in production.
- You can enhance the chatbot matching logic as needed.
