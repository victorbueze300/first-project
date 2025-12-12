import os
import sqlite3
from flask import Flask, request, jsonify, send_from_directory, render_template
from flask_cors import CORS
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'data.db')

load_dotenv()

app = Flask(__name__, static_folder=os.path.join(BASE_DIR, 'static'), template_folder=os.path.join(BASE_DIR, 'templates'))
CORS(app)

ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'admin123')
PORT = int(os.getenv('PORT', '5000'))


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.executescript(
        '''
        CREATE TABLE IF NOT EXISTS faqs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        '''
    )
    # Seed settings
    cur.execute('INSERT OR IGNORE INTO settings(key, value) VALUES (?, ?)', ('backgroundColor', '#f5f7fb'))
    cur.execute('INSERT OR IGNORE INTO settings(key, value) VALUES (?, ?)', ('funds', '0'))

    # Seed FAQs if empty
    count = cur.execute('SELECT COUNT(*) as c FROM faqs').fetchone()[0]
    if count == 0:
        defaults = [
            ('What are the office hours?', 'Our office is open Monday to Friday, 9 AM to 6 PM.'),
            ('How do I schedule a property viewing?', 'You can schedule a viewing by contacting our agents via the contact form or by phone.'),
            ('What is the process to buy a home?', 'Get pre-approved, find a home, make an offer, inspect, finalize financing, and close. Our agents guide you throughout.'),
            ('Do you offer rental properties?', 'Yes, we have a wide selection of rental properties. Use our listings page to filter by your requirements.'),
            ('How much is the security deposit?', 'Security deposits typically equal one month’s rent, but may vary by property.'),
            ('Are pets allowed?', 'Pet policies vary by property. Check the listing details or ask your agent.'),
            ('Do you provide property management?', 'Yes, we offer comprehensive property management for landlords, including tenant screening and maintenance.'),
            ('What fees should I expect when buying?', 'Expect closing costs such as appraisal, title, escrow, and loan origination fees. Your lender/agent will provide estimates.'),
            ('Can I list my property with you?', 'Absolutely. Contact our listing specialists to schedule a free valuation and discuss marketing strategies.'),
            ('How do I apply for a rental?', 'Submit an online application with ID, proof of income, and references. Processing typically takes 1-3 business days.')
        ]
        cur.executemany('INSERT INTO faqs (question, answer) VALUES (?, ?)', defaults)
    conn.commit()
    conn.close()




def admin_required(req):
    token = req.headers.get('X-Admin-Auth')
    return token == ADMIN_PASSWORD


# Chat endpoint
@app.post('/api/chat')
def chat():
    data = request.get_json(silent=True) or {}
    msg = (data.get('message') or '').strip()
    if not msg:
        return jsonify({ 'reply': 'Please provide a valid message.' }), 400

    conn = get_db()
    faqs = conn.execute('SELECT id, question, answer FROM faqs').fetchall()
    conn.close()

    text = msg.lower()
    best = None
    best_score = 0.0
    for f in faqs:
        q = (f['question'] or '').lower()
        if q == text:
            return jsonify({ 'reply': f['answer'] })
        q_words = set([w for w in ''.join([c if c.isalnum() else ' ' for c in q]).split() if w])
        m_words = set([w for w in ''.join([c if c.isalnum() else ' ' for c in text]).split() if w])
        overlap = len(q_words.intersection(m_words))
        score = overlap / max(1, len(q_words))
        if score > best_score:
            best_score = score
            best = f
    if best and best_score >= 0.3:
        return jsonify({ 'reply': best['answer'] })
    return jsonify({ 'reply': 'I could not find an exact answer. An agent will follow up shortly. You can also browse our FAQs below.' })


# Public endpoints
@app.get('/api/faqs')
def get_faqs():
    conn = get_db()
    rows = conn.execute('SELECT id, question, answer FROM faqs ORDER BY id').fetchall()
    conn.close()
    return jsonify([ dict(r) for r in rows ])


@app.get('/api/settings')
def get_settings():
    conn = get_db()
    rows = conn.execute('SELECT key, value FROM settings').fetchall()
    conn.close()
    out = { r['key']: r['value'] for r in rows }
    return jsonify(out)


# Admin endpoints
@app.post('/api/admin/faqs')
def create_faq():
    if not admin_required(request):
        return jsonify({ 'message': 'Unauthorized' }), 401
    data = request.get_json(silent=True) or {}
    q = (data.get('question') or '').strip()
    a = (data.get('answer') or '').strip()
    if not q or not a:
        return jsonify({ 'message': 'Question and answer are required' }), 400
    conn = get_db()
    cur = conn.cursor()
    cur.execute('INSERT INTO faqs(question, answer) VALUES (?, ?)', (q, a))
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return jsonify({ 'id': new_id })


@app.put('/api/admin/faqs/<int:faq_id>')
def update_faq(faq_id):
    if not admin_required(request):
        return jsonify({ 'message': 'Unauthorized' }), 401
    data = request.get_json(silent=True) or {}
    q = (data.get('question') or '').strip()
    a = (data.get('answer') or '').strip()
    if not q or not a:
        return jsonify({ 'message': 'Invalid data' }), 400
    conn = get_db()
    cur = conn.cursor()
    cur.execute('UPDATE faqs SET question = ?, answer = ? WHERE id = ?', (q, a, faq_id))
    conn.commit()
    updated = cur.rowcount > 0
    conn.close()
    return jsonify({ 'updated': updated })


@app.delete('/api/admin/faqs/<int:faq_id>')
def delete_faq(faq_id):
    if not admin_required(request):
        return jsonify({ 'message': 'Unauthorized' }), 401
    conn = get_db()
    cur = conn.cursor()
    cur.execute('DELETE FROM faqs WHERE id = ?', (faq_id,))
    conn.commit()
    deleted = cur.rowcount > 0
    conn.close()
    return jsonify({ 'deleted': deleted })


@app.put('/api/admin/settings')
def update_settings():
    if not admin_required(request):
        return jsonify({ 'message': 'Unauthorized' }), 401
    data = request.get_json(silent=True) or {}
    bg = data.get('backgroundColor')
    funds = data.get('funds')

    conn = get_db()
    cur = conn.cursor()
    if bg is not None:
        cur.execute('INSERT INTO settings(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value', ('backgroundColor', str(bg)))
    if funds is not None:
        cur.execute('INSERT INTO settings(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value', ('funds', str(funds)))
    conn.commit()
    rows = conn.execute('SELECT key, value FROM settings').fetchall()
    conn.close()
    return jsonify({ r['key']: r['value'] for r in rows })


# Routes for pages
@app.get('/')
def serve_index():
    return render_template('index.html')


@app.get('/admin')
def serve_admin():
    return render_template('admin.html')


# Static files (JS/CSS)
@app.get('/static/<path:filename>')
def static_files(filename):
    return send_from_directory(app.static_folder, filename)


if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=PORT, debug=True)
