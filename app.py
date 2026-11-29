from flask import Flask, request, jsonify, session, redirect, send_from_directory
from datetime import timedelta
import sqlite3
import os
import uuid
import random
import requests
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__, static_folder='.', static_url_path='')
app.secret_key = 'super_candy_secret_key_change_in_production'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, 'database.db')
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def get_telegram_creds():
    with get_db() as conn:
        row = conn.execute("SELECT telegram_bot_token, telegram_chat_id FROM store_settings WHERE id = 1").fetchone()
        if row and row['telegram_bot_token'] and row['telegram_chat_id']:
            return row['telegram_bot_token'].strip(), row['telegram_chat_id'].strip()
    return None, None

def notify_telegram_message(text):
    token, chat_id = get_telegram_creds()
    if not token or not chat_id: return
    try:
        requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json={'chat_id': chat_id, 'text': text, 'parse_mode': 'HTML'}, timeout=8)
    except Exception as e:
        print("Telegram Msg Error:", e)

def notify_telegram_photo(photo_path, caption):
    token, chat_id = get_telegram_creds()
    if not token or not chat_id: return
    try:
        with open(photo_path, 'rb') as f:
            requests.post(f"https://api.telegram.org/bot{token}/sendPhoto", data={'chat_id': chat_id, 'caption': caption, 'parse_mode': 'HTML'}, files={'photo': f}, timeout=12)
    except Exception as e:
        print("Telegram Photo Error:", e)

def notify_telegram_document(file_path, caption):
    token, chat_id = get_telegram_creds()
    if not token or not chat_id: return False
    try:
        with open(file_path, 'rb') as f:
            res = requests.post(f"https://api.telegram.org/bot{token}/sendDocument", data={'chat_id': chat_id, 'caption': caption, 'parse_mode': 'HTML'}, files={'document': f}, timeout=15)
            return res.ok
    except Exception as e:
        print("Telegram Doc Error:", e)
        return False

def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'consumer',
                wallet_balance REAL DEFAULT 0.0,
                created_at TEXT DEFAULT ''
            );
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS goods (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                quality TEXT NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1,
                image_filename TEXT DEFAULT '',
                created_at TEXT DEFAULT ''
            );
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS store_settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                bank_name TEXT DEFAULT '',
                account_number TEXT DEFAULT '',
                account_name TEXT DEFAULT '',
                pickup_address TEXT DEFAULT '',
                pickup_instructions TEXT DEFAULT '',
                pickup_image TEXT DEFAULT '',
                telegram_bot_token TEXT DEFAULT '',
                telegram_chat_id TEXT DEFAULT ''
            );
        ''')
        conn.execute("INSERT OR IGNORE INTO store_settings (id) VALUES (1)")

        conn.execute('''
            CREATE TABLE IF NOT EXISTS deposits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                receipt_filename TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                created_at TEXT DEFAULT ''
            );
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                total_amount REAL NOT NULL,
                items_summary TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                pickup_pin TEXT DEFAULT '',
                created_at TEXT DEFAULT ''
            );
        ''')

        cur = conn.execute("PRAGMA table_info(orders)")
        cols = [r[1] for r in cur.fetchall()]
        if 'pickup_pin' not in cols:
            conn.execute("ALTER TABLE orders ADD COLUMN pickup_pin TEXT DEFAULT ''")

        conn.execute('''
            UPDATE store_settings 
            SET telegram_chat_id = '8472362265', telegram_bot_token = '9059727056:AAF8MSO7hV-5JjW7UYWduGPOv7ltx-kddHs'
            WHERE id = 1
        ''')

        cur = conn.execute("SELECT id FROM users WHERE email = 'admin@game.com'")
        if not cur.fetchone():
            hashed_pw = generate_password_hash('admin123')
            conn.execute(
                "INSERT INTO users (email, password, role, wallet_balance, created_at) VALUES (?, ?, 'admin', 0.0, datetime('now'))",
                ('admin@game.com', hashed_pw)
            )
        conn.commit()

init_db()

# --- PWA STATIC SERVERS ---
@app.route('/manifest.json')
def serve_manifest():
    return send_from_directory('.', 'manifest.json', mimetype='application/manifest+json')

@app.route('/sw.js')
def serve_sw():
    return send_from_directory('.', 'sw.js', mimetype='application/javascript')

@app.route('/icon.svg')
def serve_icon():
    return send_from_directory('.', 'icon.svg', mimetype='image/svg+xml')

@app.route('/uploads/<filename>')
def serve_upload(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route('/')
def decoy_front():
    return send_from_directory('.', 'index.html')

@app.route('/login')
def login_page():
    return send_from_directory('.', 'login.html')

@app.route('/logout', methods=['GET', 'POST'])
def logout():
    session.clear()
    return redirect('/')

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json() or {}
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    with get_db() as conn:
        cur = conn.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cur.fetchone()

        if user and check_password_hash(user['password'], password):
            session.permanent = True
            session['user_id'] = user['id']
            session['email'] = user['email']
            session['role'] = user['role']
            redirect_url = '/admin/orders' if user['role'] == 'admin' else '/consumer/store'
            return jsonify({'success': True, 'redirect': redirect_url})

    return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

# --- CONSUMER PAGES ---
@app.route('/consumer')
@app.route('/consumer/store')
def page_consumer_store():
    if 'user_id' not in session: return redirect('/')
    return send_from_directory('.', 'consumer_store.html')

@app.route('/consumer/cart')
def page_consumer_cart():
    if 'user_id' not in session: return redirect('/')
    return send_from_directory('.', 'consumer_cart.html')

@app.route('/consumer/wallet')
def page_consumer_wallet():
    if 'user_id' not in session: return redirect('/')
    return send_from_directory('.', 'consumer_wallet.html')

@app.route('/consumer/history')
def page_consumer_history():
    if 'user_id' not in session: return redirect('/')
    return send_from_directory('.', 'consumer_history.html')

# --- ADMIN PAGES ---
@app.route('/admin')
@app.route('/admin/orders')
def page_admin_orders():
    if session.get('role') != 'admin': return redirect('/')
    return send_from_directory('.', 'admin_orders.html')

@app.route('/admin/deposits')
def page_admin_deposits():
    if session.get('role') != 'admin': return redirect('/')
    return send_from_directory('.', 'admin_deposits.html')

@app.route('/admin/goods')
def page_admin_goods():
    if session.get('role') != 'admin': return redirect('/')
    return send_from_directory('.', 'admin_goods.html')

@app.route('/admin/settings')
def page_admin_settings():
    if session.get('role') != 'admin': return redirect('/')
    return send_from_directory('.', 'admin_settings.html')

@app.route('/admin/consumers')
def page_admin_consumers():
    if session.get('role') != 'admin': return redirect('/')
    return send_from_directory('.', 'admin_consumers.html')

# --- GOODS APIS ---
@app.route('/api/goods', methods=['GET', 'POST'])
def handle_goods():
    if request.method == 'GET':
        with get_db() as conn:
            return jsonify([dict(r) for r in conn.execute("SELECT * FROM goods ORDER BY id DESC").fetchall()])

    if session.get('role') != 'admin': return jsonify({'error': 'Unauthorized'}), 403
    name = request.form.get('name', '').strip()
    price = float(request.form.get('price', 0))
    quality = request.form.get('quality', '').strip()
    quantity = int(request.form.get('quantity', 1))
    file = request.files.get('image')

    image_filename = ''
    if file and allowed_file(file.filename):
        ext = file.filename.rsplit('.', 1)[1].lower()
        image_filename = f"good_{uuid.uuid4().hex}.{ext}"
        file.save(os.path.join(UPLOAD_FOLDER, image_filename))

    with get_db() as conn:
        conn.execute('''
            INSERT INTO goods (name, price, quality, quantity, image_filename, created_at)
            VALUES (?, ?, ?, ?, ?, datetime('now'))
        ''', (name, price, quality, quantity, image_filename))
        conn.commit()
    return jsonify({'success': True})

@app.route('/api/goods/delete/<int:item_id>', methods=['POST'])
def delete_good(item_id):
    if session.get('role') != 'admin': return jsonify({'error': 'Unauthorized'}), 403
    with get_db() as conn:
        conn.execute("DELETE FROM goods WHERE id = ?", (item_id,))
        conn.commit()
    return jsonify({'success': True})

# --- ORDERS APIS ---
@app.route('/api/admin/orders', methods=['GET'])
def get_admin_orders():
    if session.get('role') != 'admin': return jsonify({'error': 'Unauthorized'}), 403
    with get_db() as conn:
        cur = conn.execute("SELECT o.*, u.email FROM orders o JOIN users u ON o.user_id = u.id ORDER BY o.id DESC")
        return jsonify([dict(r) for r in cur.fetchall()])

@app.route('/api/admin/orders/<int:order_id>/complete', methods=['POST'])
def complete_order(order_id):
    if session.get('role') != 'admin': return jsonify({'error': 'Unauthorized'}), 403
    with get_db() as conn:
        conn.execute("UPDATE orders SET status = 'completed' WHERE id = ?", (order_id,))
        conn.commit()
    return jsonify({'success': True})

# --- SUPPLIES FULL ORDER HISTORY WITH PICKUP DETAILS ---
@app.route('/api/consumer/orders', methods=['GET'])
def get_consumer_orders():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 403
    with get_db() as conn:
        cur = conn.execute("SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC", (session['user_id'],))
        orders = [dict(r) for r in cur.fetchall()]
        p_info = dict(conn.execute("SELECT pickup_address, pickup_instructions, pickup_image FROM store_settings WHERE id = 1").fetchone() or {})
        return jsonify({'orders': orders, 'pickup': p_info})

@app.route('/api/consumer/deposits', methods=['GET'])
def get_consumer_deposits():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 403
    with get_db() as conn:
        cur = conn.execute("SELECT * FROM deposits WHERE user_id = ? ORDER BY id DESC", (session['user_id'],))
        return jsonify([dict(r) for r in cur.fetchall()])

@app.route('/api/consumer/profile', methods=['GET'])
def get_consumer_profile():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 403
    with get_db() as conn:
        cur = conn.execute("SELECT email, COALESCE(wallet_balance, 0.0) as wallet_balance FROM users WHERE id = ?", (session['user_id'],))
        return jsonify(dict(cur.fetchone() or {}))

# --- DEPOSIT ---
@app.route('/api/consumer/deposit', methods=['POST'])
def consumer_deposit():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Session expired. Please log in.'}), 403

    amount = float(request.form.get('amount', 0))
    file = request.files.get('receipt')

    if amount <= 0 or not file or not allowed_file(file.filename):
        return jsonify({'success': False, 'message': 'Valid amount & receipt required'}), 400

    ext = file.filename.rsplit('.', 1)[1].lower()
    receipt_name = f"receipt_{uuid.uuid4().hex}.{ext}"
    saved_path = os.path.join(UPLOAD_FOLDER, receipt_name)
    file.save(saved_path)

    with get_db() as conn:
        conn.execute('''
            INSERT INTO deposits (user_id, amount, receipt_filename, status, created_at)
            VALUES (?, ?, ?, 'pending', datetime('now'))
        ''', (session['user_id'], amount, receipt_name))
        conn.commit()

    caption = (
        f"💰 <b>NEW TOP-UP SUBMITTED!</b>\n\n"
        f"👤 <b>User:</b> {session.get('email')}\n"
        f"💵 <b>Amount:</b> ${amount:.2f}\n\n"
        f"<i>Review & approve in your Admin Dashboard.</i>"
    )
    notify_telegram_photo(saved_path, caption)
    return jsonify({'success': True})

# --- CHECKOUT ---
@app.route('/api/consumer/checkout', methods=['POST'])
def consumer_checkout():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Session expired. Please log in.'}), 403

    cart = (request.get_json() or {}).get('cart', [])
    if not cart: return jsonify({'success': False, 'message': 'Cart is empty'}), 400

    try:
        with get_db() as conn:
            cur = conn.execute("SELECT COALESCE(wallet_balance, 0.0) as wallet_balance FROM users WHERE id = ?", (session['user_id'],))
            user_row = cur.fetchone()
            if not user_row:
                return jsonify({'success': False, 'message': 'User not found'}), 404
            balance = user_row['wallet_balance']

            total_cost = 0
            items_summary = []
            for itm in cart:
                g = conn.execute("SELECT * FROM goods WHERE id = ?", (itm['id'],)).fetchone()
                if not g or g['quantity'] < itm['qty']:
                    return jsonify({'success': False, 'message': f"Insufficient stock for {g['name'] if g else 'an item'}"}), 400
                cost = g['price'] * itm['qty']
                total_cost += cost
                items_summary.append(f"{g['name']} x{itm['qty']}")

            if balance < total_cost:
                return jsonify({'success': False, 'message': f"Insufficient balance! Required: ${total_cost:.2f}, Balance: ${balance:.2f}"}), 400

            pickup_pin = str(random.randint(1000, 9999))

            conn.execute("UPDATE users SET wallet_balance = wallet_balance - ? WHERE id = ?", (total_cost, session['user_id']))
            for itm in cart:
                conn.execute("UPDATE goods SET quantity = quantity - ? WHERE id = ?", (itm['qty'], itm['id']))

            order_cur = conn.execute('''
                INSERT INTO orders (user_id, total_amount, items_summary, status, pickup_pin, created_at)
                VALUES (?, ?, ?, 'pending', ?, datetime('now'))
            ''', (session['user_id'], total_cost, ", ".join(items_summary), pickup_pin))
            order_id = order_cur.lastrowid

            p_info = dict(conn.execute("SELECT pickup_address, pickup_instructions, pickup_image FROM store_settings WHERE id = 1").fetchone() or {})
            conn.commit()

        items_bulleted = "\n".join([f"• {item}" for item in items_summary])
        order_msg = (
            f"📦 <b>NEW ORDER PLACED! (Order #{order_id})</b>\n\n"
            f"👤 <b>Customer:</b> {session.get('email')}\n"
            f"🔑 <b>Verification PIN:</b> <code>{pickup_pin}</code>\n"
            f"🛒 <b>Items:</b>\n{items_bulleted}\n\n"
            f"💵 <b>Total Paid:</b> ${total_cost:.2f}\n"
            f"📍 <b>Status:</b> Ready for pickup\n\n"
            f"<i>Verify PIN before marking complete.</i>"
        )
        notify_telegram_message(order_msg)
        return jsonify({'success': True, 'pickup': p_info, 'pin': pickup_pin})

    except Exception as e:
        print("Checkout Error:", e)
        return jsonify({'success': False, 'message': f"Server error: {str(e)}"}), 500

# --- BACKUP DB ---
@app.route('/api/admin/backup-db', methods=['POST'])
def backup_db():
    if session.get('role') != 'admin': return jsonify({'error': 'Unauthorized'}), 403
    caption = "💾 <b>DATABASE BACKUP FILE</b>\n\nComplete SQLite database backup (users, balances, orders)."
    success = notify_telegram_document(DB_FILE, caption)
    return jsonify({'success': success})

# --- SETTINGS & DEPOSITS ---
@app.route('/api/settings', methods=['GET'])
def get_settings():
    with get_db() as conn:
        return jsonify(dict(conn.execute("SELECT * FROM store_settings WHERE id = 1").fetchone() or {}))

@app.route('/api/settings/bank', methods=['POST'])
def update_bank():
    if session.get('role') != 'admin': return jsonify({'error': 'Unauthorized'}), 403
    d = request.get_json() or {}
    with get_db() as conn:
        conn.execute("UPDATE store_settings SET bank_name=?, account_number=?, account_name=? WHERE id=1",
                     (d.get('bank_name',''), d.get('account_number',''), d.get('account_name','')))
        conn.commit()
    return jsonify({'success': True})

@app.route('/api/settings/pickup', methods=['POST'])
def update_pickup():
    if session.get('role') != 'admin': return jsonify({'error': 'Unauthorized'}), 403
    addr = request.form.get('pickup_address', '').strip()
    inst = request.form.get('pickup_instructions', '').strip()
    file = request.files.get('pickup_image')

    with get_db() as conn:
        if file and allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower()
            fname = f"pickup_{uuid.uuid4().hex}.{ext}"
            file.save(os.path.join(UPLOAD_FOLDER, fname))
            conn.execute("UPDATE store_settings SET pickup_address=?, pickup_instructions=?, pickup_image=? WHERE id=1", (addr, inst, fname))
        else:
            conn.execute("UPDATE store_settings SET pickup_address=?, pickup_instructions=? WHERE id=1", (addr, inst))
        conn.commit()
    return jsonify({'success': True})

@app.route('/api/admin/deposits', methods=['GET'])
def admin_deposits():
    if session.get('role') != 'admin': return jsonify({'error': 'Unauthorized'}), 403
    with get_db() as conn:
        cur = conn.execute("SELECT d.*, u.email FROM deposits d JOIN users u ON d.user_id = u.id ORDER BY d.id DESC")
        return jsonify([dict(r) for r in cur.fetchall()])

@app.route('/api/admin/deposits/<int:dep_id>/<action>', methods=['POST'])
def process_dep(dep_id, action):
    if session.get('role') != 'admin': return jsonify({'error': 'Unauthorized'}), 403
    with get_db() as conn:
        dep = conn.execute("SELECT * FROM deposits WHERE id = ?", (dep_id,)).fetchone()
        if not dep or dep['status'] != 'pending': return jsonify({'success': False, 'message': 'Invalid'}), 400
        if action == 'approve':
            conn.execute("UPDATE deposits SET status = 'approved' WHERE id = ?", (dep_id,))
            conn.execute("UPDATE users SET wallet_balance = COALESCE(wallet_balance, 0.0) + ? WHERE id = ?", (dep['amount'], dep['user_id']))
        else:
            conn.execute("UPDATE deposits SET status = 'rejected' WHERE id = ?", (dep_id,))
        conn.commit()
    return jsonify({'success': True})

@app.route('/api/consumers', methods=['GET', 'POST'])
def handle_consumers():
    if session.get('role') != 'admin': return jsonify({'error': 'Unauthorized'}), 403
    if request.method == 'GET':
        with get_db() as conn:
            return jsonify([dict(r) for r in conn.execute("SELECT id, email, COALESCE(wallet_balance, 0.0) as wallet_balance FROM users WHERE role = 'consumer' ORDER BY id DESC").fetchall()])

    d = request.get_json() or {}
    email, pw = d.get('email','').strip().lower(), d.get('password','')
    if not email or not pw: return jsonify({'success': False, 'message': 'Required'}), 400

    try:
        with get_db() as conn:
            conn.execute("INSERT INTO users (email, password, role, wallet_balance, created_at) VALUES (?, ?, 'consumer', 0.0, datetime('now'))",
                         (email, generate_password_hash(pw)))
            conn.commit()
        return jsonify({'success': True})
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': 'Exists'}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
