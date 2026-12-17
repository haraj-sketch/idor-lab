"""
PixelForge - Toko perlengkapan game (IDOR Mini Lab, SENGAJA RENTAN)
Hanya untuk belajar. Jalankan di lokal saja, jangan di-deploy ke server publik.

Jalankan:  python app.py   ->  http://127.0.0.1:5000
"""
import base64
import os
import sqlite3

from flask import (Flask, Response, abort, g, jsonify, redirect,
                   render_template_string, request, session, url_for)

APP_NAME = "PixelForge"  # ganti nama toko di sini
SHOW_LAB_HINTS = False  # True = tampilkan Panel Lab di dashboard + tombol "Lihat respons API"

app = Flask(__name__)
app.secret_key = "lab-only-secret"
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab.db")

PRODUCTS = [
    (1, "Keyboard Mekanik RGB", "Keyboard", 450000, "⌨️", "Switch blue, backlight RGB, anti-ghosting."),
    (2, "Mouse Gaming 16000 DPI", "Mouse", 250000, "🖱️", "Ringan, 7 tombol, sensor presisi tinggi."),
    (3, "Headset 7.1 Surround", "Audio", 600000, "🎧", "Suara surround, mic noise-cancelling."),
    (4, "Monitor 144Hz 24 inch", "Monitor", 1800000, "🖥️", "Panel IPS, 1ms, mulus untuk FPS."),
    (5, "Kursi Gaming Ergonomis", "Furniture", 2200000, "🪑", "Sandaran 160°, bantal leher dan pinggang."),
    (6, "Controller Wireless", "Controller", 550000, "🎮", "Bluetooth, baterai 20 jam, getar HD."),
    (7, "Mousepad XXL", "Aksesori", 120000, "🟪", "Ukuran 90x40 cm, anti-slip."),
    (8, "Webcam Streaming 1080p", "Streaming", 700000, "📷", "Full HD 60fps, autofocus."),
]


# ================================================================ database
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_):
    db = g.pop("db", None)
    if db:
        db.close()


def init_db():
    if os.path.exists(DB):
        os.remove(DB)
    db = sqlite3.connect(DB)
    db.executescript("""
    CREATE TABLE users(
        id INTEGER PRIMARY KEY, username TEXT, password TEXT,
        full_name TEXT, email TEXT, phone TEXT, address TEXT, role TEXT);
    CREATE TABLE orders(
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, item TEXT, price INTEGER, status TEXT);
    CREATE TABLE addresses(
        id INTEGER PRIMARY KEY, user_id INTEGER, label TEXT, address TEXT);
    CREATE TABLE vouchers(
        id INTEGER PRIMARY KEY, user_id INTEGER, code TEXT, note TEXT);
    """)
    db.executemany("INSERT INTO users VALUES (?,?,?,?,?,?,?,?)", [
        (1, "admin", "admin123", "Administrator", "admin@pixelforge.local", "0811-0000-0001", "Kantor Pusat PixelForge, Jakarta", "admin"),
        (2, "dori", "dori123", "Dori", "dori@mail.local", "0812-1111-2222", "Jl. Mawar No. 5, Jakarta", "user"),
        (3, "huru", "huru123", "Huru", "huru@mail.local", "0813-3333-4444", "Jl. Melati No. 9, Bandung", "user"),
        (4, "dil", "dil123", "Dil", "dil@mail.local", "0814-5555-6666", "Jl. Kenanga No. 2, Surabaya", "user"),
    ])
    db.executemany("INSERT INTO orders(id,user_id,item,price,status) VALUES (?,?,?,?,?)", [
        (101, 2, "Keyboard Mekanik RGB", 450000, "Dikirim"),
        (102, 2, "Mouse Gaming 16000 DPI", 250000, "Selesai"),
        (103, 3, "Kursi Gaming Ergonomis", 2200000, "Diproses"),
        (104, 3, "Headset 7.1 Surround", 600000, "Selesai"),
        (105, 4, "Monitor 144Hz 24 inch", 1800000, "Dikirim"),
        (106, 1, "Webcam Streaming 1080p", 700000, "Selesai"),
    ])
    db.executemany("INSERT INTO addresses VALUES (?,?,?,?)", [
        (1, 1, "Kantor", "Kantor Pusat PixelForge, Jakarta"),
        (2, 2, "Rumah", "Jl. Mawar No. 5, Jakarta"),
        (3, 2, "Kantor", "Gedung Cyber Lt. 3, Jakarta"),
        (4, 3, "Rumah", "Jl. Melati No. 9, Bandung"),
        (5, 3, "Kos", "Jl. Dago No. 21, Bandung"),
        (6, 4, "Rumah", "Jl. Kenanga No. 2, Surabaya"),
    ])
    db.executemany("INSERT INTO vouchers VALUES (?,?,?,?)", [
        (1, 1, "PIXEL-ADMIN-100", "Voucher internal gratis 100%"),
        (2, 2, "PIXEL-DORI-10", "Diskon 10% untuk keyboard"),
        (3, 3, "PIXEL-HURU-50", "Diskon 50% kursi gaming"),
        (4, 4, "PIXEL-DIL-15", "Diskon 15% untuk monitor"),
    ])
    db.commit()
    db.close()



# ================================================================ gambar produk (ilustrasi SVG)
V, F, PB, W, S = "#3D1534", "#3E4B8E", "#A6BCC9", "#F6E0B6", "#FFF4EB"


def _svg(inner):
    return f'<svg viewBox="0 0 200 130" xmlns="http://www.w3.org/2000/svg" role="img">{inner}</svg>'


def _svg_keyboard():
    keys = ""
    for r in range(4):
        for c in range(12):
            if r == 3 and 3 <= c <= 8:
                continue
            x, y = 23 + c * 13.2, 46 + r * 11.4
            fill = F if (c + r) % 5 == 0 else PB
            keys += f'<rect x="{x:.1f}" y="{y:.1f}" width="11" height="9" rx="2" fill="{fill}"/>'
    keys += f'<rect x="62" y="80.2" width="76" height="9" rx="2" fill="{PB}"/>'
    return _svg(f'<defs><linearGradient id="kg"><stop offset="0" stop-color="{F}"/><stop offset=".5" stop-color="{PB}"/>'
                f'<stop offset="1" stop-color="{W}"/></linearGradient></defs>'
                f'<rect x="14" y="36" width="172" height="62" rx="9" fill="{V}"/>{keys}'
                f'<rect x="20" y="103" width="160" height="4" rx="2" fill="url(#kg)"/>')


def _svg_mouse():
    return _svg(f'<path d="M100 18C130 18 144 46 144 78C144 108 126 120 100 120C74 120 56 108 56 78C56 46 70 18 100 18Z" fill="{V}"/>'
                f'<path d="M60 62Q100 72 140 62" stroke="{PB}" stroke-width="2.5" fill="none"/>'
                f'<path d="M100 20V64" stroke="{PB}" stroke-width="2.5"/>'
                f'<rect x="95.5" y="34" width="9" height="20" rx="4.5" fill="{W}"/>'
                f'<path d="M72 104Q100 116 128 104" stroke="{F}" stroke-width="4" fill="none" stroke-linecap="round"/>')


def _svg_headset():
    return _svg(f'<path d="M50 74C50 18 150 18 150 74" stroke="{V}" stroke-width="11" fill="none" stroke-linecap="round"/>'
                f'<path d="M57 70C57 30 143 30 143 70" stroke="{F}" stroke-width="4" fill="none"/>'
                f'<rect x="32" y="62" width="34" height="50" rx="15" fill="{F}"/>'
                f'<rect x="134" y="62" width="34" height="50" rx="15" fill="{F}"/>'
                f'<rect x="52" y="70" width="14" height="34" rx="7" fill="{W}"/>'
                f'<rect x="134" y="70" width="14" height="34" rx="7" fill="{W}"/>'
                f'<path d="M42 108C42 124 62 124 80 118" stroke="{V}" stroke-width="4" fill="none" stroke-linecap="round"/>'
                f'<circle cx="82" cy="118" r="6" fill="{W}" stroke="{V}" stroke-width="2"/>')


def _svg_monitor():
    return _svg(f'<defs><linearGradient id="mg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{F}"/>'
                f'<stop offset="1" stop-color="{PB}"/></linearGradient></defs>'
                f'<rect x="26" y="14" width="148" height="82" rx="8" fill="{V}"/>'
                f'<rect x="32" y="20" width="136" height="70" rx="4" fill="url(#mg)"/>'
                f'<path d="M44 80L70 58L92 70L120 40L152 54" stroke="{W}" stroke-width="3.5" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
                f'<circle cx="120" cy="40" r="4.5" fill="{S}"/><circle cx="70" cy="58" r="3.5" fill="{S}"/>'
                f'<rect x="93" y="96" width="14" height="14" fill="{V}"/><rect x="68" y="108" width="64" height="8" rx="4" fill="{V}"/>')


def _svg_chair():
    return _svg(f'<rect x="68" y="6" width="64" height="66" rx="20" fill="{F}"/>'
                f'<rect x="80" y="12" width="40" height="15" rx="7.5" fill="{W}"/>'
                f'<rect x="95" y="32" width="10" height="34" rx="5" fill="{PB}"/>'
                f'<rect x="60" y="76" width="80" height="18" rx="9" fill="{V}"/>'
                f'<rect x="96" y="94" width="8" height="16" fill="{V}"/>'
                f'<path d="M100 110L56 120M100 110L144 120M100 110V123" stroke="{V}" stroke-width="5" stroke-linecap="round"/>'
                f'<circle cx="54" cy="123" r="5" fill="{PB}"/><circle cx="146" cy="123" r="5" fill="{PB}"/>'
                f'<circle cx="100" cy="125" r="4" fill="{PB}"/>')


def _svg_controller():
    return _svg(f'<path d="M48 48C48 36 60 32 76 32H124C140 32 152 36 152 48C160 70 166 100 154 108C144 114 136 104 128 92H72C64 104 56 114 46 108C34 100 40 70 48 48Z" fill="{V}"/>'
                f'<circle cx="74" cy="58" r="11" fill="{PB}"/><circle cx="74" cy="58" r="6" fill="{F}"/>'
                f'<rect x="97" y="72" width="20" height="7" rx="2" fill="{PB}" transform="translate(-7 4)"/>'
                f'<rect x="103.5" y="65.5" width="7" height="20" rx="2" fill="{PB}" transform="translate(-7 4)"/>'
                f'<circle cx="124" cy="76" r="9" fill="{PB}"/><circle cx="124" cy="76" r="5" fill="{F}"/>'
                f'<circle cx="132" cy="46" r="4.2" fill="{W}"/><circle cx="141" cy="55" r="4.2" fill="{PB}"/>'
                f'<circle cx="123" cy="55" r="4.2" fill="{F}"/><circle cx="132" cy="64" r="4.2" fill="{S}"/>'
                f'<rect x="88" y="44" width="24" height="7" rx="3.5" fill="{F}"/>')


def _svg_mousepad():
    return _svg(f'<rect x="14" y="28" width="172" height="78" rx="14" fill="{F}"/>'
                f'<rect x="21" y="35" width="158" height="64" rx="9" fill="none" stroke="{W}" stroke-width="2" stroke-dasharray="5 4"/>'
                f'<path d="M52 52L66 67L52 82L38 67Z" fill="{W}"/>'
                f'<ellipse cx="128" cy="68" rx="15" ry="22" fill="{V}"/>'
                f'<path d="M113 62Q128 68 143 62M128 46V63" stroke="{PB}" stroke-width="2" fill="none"/>'
                f'<rect x="125" y="53" width="6" height="10" rx="3" fill="{W}"/>')


def _svg_webcam():
    return _svg(f'<path d="M66 118H134L118 96H82Z" fill="{V}"/><rect x="93" y="84" width="14" height="16" fill="{V}"/>'
                f'<circle cx="100" cy="52" r="42" fill="{V}"/><circle cx="100" cy="52" r="31" fill="{F}"/>'
                f'<circle cx="100" cy="52" r="21" fill="#240a1d"/><circle cx="100" cy="52" r="11" fill="{PB}" opacity=".75"/>'
                f'<circle cx="94" cy="46" r="4" fill="{S}"/><circle cx="100" cy="15" r="3" fill="{W}"/>')


SVGS = {1: _svg_keyboard(), 2: _svg_mouse(), 3: _svg_headset(), 4: _svg_monitor(),
        5: _svg_chair(), 6: _svg_controller(), 7: _svg_mousepad(), 8: _svg_webcam()}


def product_img(pid):
    """Pakai foto sendiri kalau ada di static/img/product-<id>.jpg|png|webp, kalau tidak pakai ilustrasi SVG."""
    for ext in ("jpg", "jpeg", "png", "webp"):
        if os.path.exists(os.path.join(app.static_folder, "img", f"product-{pid}.{ext}")):
            return f'<img src="/static/img/product-{pid}.{ext}" alt="">'
    return SVGS.get(pid, "")


# ================================================================ tampilan
CSS = """
:root{--bg:#FFF4EB;--card:#FFFBF7;--card2:#FBEBD2;--border:#EBD6B8;--text:#3D1534;--muted:#7B6275;
      --v:#3D1534;--f:#3E4B8E;--pb:#A6BCC9;--w:#F6E0B6;--s:#FFF4EB;--bad:#A23B5B}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
     line-height:1.5;min-height:100vh}
h1,h2,.brand,.logo,.stat .n{font-family:Georgia,"Times New Roman",serif}
a{color:var(--f);text-decoration:none} a:hover{text-decoration:underline}
header.top{background:var(--v);color:var(--s);position:sticky;top:0;z-index:5;
           box-shadow:0 2px 14px rgba(61,21,52,.25)}
header.top .in{max-width:1040px;margin:auto;padding:12px 20px;display:flex;align-items:center;gap:20px}
.brand{font-weight:700;font-size:1.4rem;letter-spacing:.4px;color:var(--w)}
.brand:hover{text-decoration:none}
.brand i{font-style:normal;color:var(--pb);margin-right:6px}
header.top nav{display:flex;gap:4px;flex:1;flex-wrap:wrap}
header.top nav a{color:var(--pb);padding:6px 12px;border-radius:8px;font-size:.95rem}
header.top nav a:hover{background:rgba(255,244,235,.12);color:var(--s);text-decoration:none}
.pill{background:var(--f);color:var(--s);padding:6px 14px;border-radius:999px;font-size:.9rem}
.pill a{margin-left:10px;font-weight:700;color:var(--w)}
main{max-width:1040px;margin:26px auto;padding:0 20px 40px}
h1{font-size:1.75rem;margin:0 0 4px;color:var(--v)} h2{font-size:1.15rem;margin:0 0 10px;color:var(--v)}
.sub{color:var(--muted);margin:0 0 20px}
.grid{display:grid;gap:16px} .g3{grid-template-columns:repeat(auto-fit,minmax(210px,1fr))}
.g4{grid-template-columns:repeat(auto-fill,minmax(230px,1fr))}
.card{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:20px;display:block;
      color:var(--text);box-shadow:0 2px 10px rgba(61,21,52,.05)}
a.card:hover{border-color:var(--f);text-decoration:none;transform:translateY(-2px);transition:.15s;
             box-shadow:0 6px 18px rgba(62,75,142,.18)}
.stat{background:linear-gradient(135deg,var(--w),var(--card))}
.stat .n{font-size:1.75rem;font-weight:700;color:var(--f)} .stat .l{color:var(--muted);font-size:.9rem}
table{width:100%;border-collapse:collapse}
th{text-align:left;color:var(--muted);font-size:.78rem;text-transform:uppercase;letter-spacing:.6px}
th,td{padding:10px 8px;border-bottom:1px solid var(--border)} tr:last-child td{border-bottom:0}
.badge{padding:3px 11px;border-radius:999px;font-size:.8rem;font-weight:700}
.b-Dikirim{background:#dbe6ee;color:var(--f)} .b-Selesai{background:var(--w);color:var(--v)}
.b-Diproses{background:var(--f);color:var(--s)}
label{display:block;font-weight:600;margin:12px 0 4px;font-size:.9rem;color:var(--muted)}
input[type=text],input[type=password]{width:100%;padding:10px 12px;background:#fff;color:var(--text);
      border:1px solid var(--border);border-radius:10px;font-size:1rem}
input:focus{outline:2px solid var(--pb);border-color:var(--f)}
.btn{display:inline-block;background:var(--f);color:var(--s);border:0;padding:9px 18px;border-radius:10px;
     font-size:.95rem;font-weight:700;cursor:pointer}
.btn:hover{background:#333f7a;text-decoration:none}
.btn.full{width:100%;margin-top:18px;padding:11px}
.btn.sm{padding:6px 14px;font-size:.85rem} .btn.red{background:var(--bad)} .btn.red:hover{background:#8a2f4a}
.alert{padding:12px 14px;border-radius:10px;margin-bottom:14px;font-size:.95rem}
.a-bad{background:#F6D9DF;color:#7A1F3A;border:1px solid #E7B4C0}
.a-ok{background:#DCE7EE;color:var(--v);border:1px solid var(--pb)}
.avatar{width:64px;height:64px;border-radius:50%;background:linear-gradient(135deg,var(--f),var(--v));
        color:var(--w);display:flex;align-items:center;justify-content:center;font-size:1.6rem;font-weight:700;
        font-family:Georgia,serif}
.prof{display:flex;gap:18px;align-items:center;margin-bottom:14px}
dl{display:grid;grid-template-columns:120px 1fr;gap:10px 12px;margin:0}
dt{color:var(--muted)} dd{margin:0;font-weight:500}
.prod{text-align:center;padding:16px}
.prod .ic{height:130px;border-radius:12px;background:linear-gradient(135deg,var(--w),var(--pb));
          margin-bottom:12px;overflow:hidden}
.prod .ic svg{width:100%;height:100%;display:block} .prod .ic img{width:100%;height:100%;object-fit:cover}
.prod h3{font-size:1rem;margin:0 0 2px;color:var(--v)}
.prod .cat{color:var(--f);font-size:.75rem;text-transform:uppercase;letter-spacing:.8px;font-weight:700}
.prod .pr{font-weight:800;font-size:1.1rem;margin:8px 0;color:var(--f)}
.prod p{color:var(--muted);font-size:.88rem;margin:0 0 12px}
.lab{border:2px dashed var(--f);background:var(--card2);border-radius:16px;padding:6px 18px;margin-top:26px}
.lab summary{cursor:pointer;font-weight:700;padding:10px 0;color:var(--f)}
.lab h3{margin:16px 0 4px;font-size:1rem;color:var(--v)} .lab p{margin:2px 0;color:#5b3a52;font-size:.92rem}
code{background:#E9E1EE;color:var(--f);padding:2px 6px;border-radius:6px;font-size:.9em}
.tag{font-size:.7rem;padding:2px 8px;border-radius:6px;margin-left:6px;vertical-align:middle;color:#fff;font-family:system-ui}
.t-bad{background:var(--bad)} .t-ok{background:var(--f)}
.login-wrap{min-height:100vh;display:flex;align-items:center;justify-content:center;padding:20px;
  background:radial-gradient(900px 520px at 12% 18%,#3E4B8E 0,transparent 62%),
             radial-gradient(800px 500px at 92% 8%,#8d6a6e 0,transparent 60%),
             radial-gradient(1000px 600px at 55% 105%,#F6E0B6 0,transparent 62%),#3D1534}
.login-card{width:100%;max-width:400px;background:var(--s);border-radius:20px;padding:34px;
            box-shadow:0 20px 60px rgba(30,8,26,.45)}
.login-card .logo{font-size:2rem;font-weight:700;margin-bottom:2px;color:var(--f)}
.login-card .logo i{font-style:normal;color:var(--v);margin-right:6px}
pre.json{background:var(--v);color:var(--w);padding:14px;border-radius:12px;overflow:auto;font-size:.9rem;margin:0}
.note{background:var(--w);border-left:4px solid var(--f);padding:14px;border-radius:8px}
.row{display:flex;justify-content:space-between;align-items:center;gap:12px}
"""

LAYOUT = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{ title or app_name }} - {{ app_name }}</title><style>{{ css|safe }}</style></head><body>
{% if bare %}{{ body|safe }}{% else %}
<header class="top"><div class="in">
  <a class="brand" href="/"><i>✦</i>{{ app_name }}</a>
  <nav>
   {% if session.get('uid') %}
    <a href="/dashboard">Beranda</a><a href="/shop">Toko</a><a href="/orders">Pesanan</a>
    <a href="/addresses">Alamat</a><a href="/profile?id={{ session['uid'] }}">Profil</a>
   {% endif %}
  </nav>
  {% if session.get('uid') %}
   <span class="pill">👤 {{ session['username'] }} <a href="/logout">Keluar</a></span>
  {% endif %}
</div></header>
<main>{{ body|safe }}</main>{% endif %}
</body></html>"""


def render(body_tpl, title="", bare=False, **ctx):
    body = render_template_string(body_tpl, app_name=APP_NAME, **ctx)
    return render_template_string(LAYOUT, body=body, title=title, bare=bare, css=CSS, app_name=APP_NAME)


@app.template_filter("rp")
def rp(n):
    return "Rp" + f"{n:,}".replace(",", ".")


def login_required():
    if not session.get("uid"):
        abort(401)


def is_admin():
    r = get_db().execute("SELECT role FROM users WHERE id=?", (session["uid"],)).fetchone()
    return bool(r and r["role"] == "admin")


def enc(n):
    return base64.b64encode(str(n).encode()).decode()


def dec(token):
    try:
        return int(base64.b64decode(token).decode())
    except Exception:
        abort(404)


@app.errorhandler(401)
def e401(_):
    return redirect(url_for("login"))


@app.errorhandler(403)
def e403(_):
    return render('<div class="card"><h1>⛔ 403 - Akses ditolak</h1>'
                  '<p class="sub">Kamu tidak berhak mengakses data ini.</p>'
                  '<a class="btn" href="/dashboard">Kembali</a></div>', "403"), 403


@app.errorhandler(404)
def e404(_):
    return render('<div class="card"><h1>🔍 404 - Tidak ditemukan</h1>'
                  '<p class="sub">Data yang kamu cari tidak ada.</p>'
                  '<a class="btn" href="/dashboard">Kembali</a></div>', "404"), 404


# ================================================================ auth
@app.route("/")
def index():
    return redirect(url_for("dashboard" if session.get("uid") else "login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        row = get_db().execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (request.form.get("username", ""), request.form.get("password", ""))).fetchone()
        if row:
            session["uid"] = row["id"]
            session["username"] = row["username"]
            return redirect(url_for("dashboard"))
        msg = "Username atau password salah."
    return render("""
    <div class="login-wrap"><div class="login-card">
      <div class="logo"><i>✦</i>{{ app_name }}</div>
      <p class="sub">Masuk untuk belanja perlengkapan game favoritmu.</p>
      {% if msg %}<div class="alert a-bad">{{ msg }}</div>{% endif %}
      <form method="post">
        <label>Username</label><input type="text" name="username" autofocus>
        <label>Password</label><input type="password" name="password">
        <button class="btn full">Masuk</button>
      </form>
    </div></div>""", "Masuk", bare=True, msg=msg)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ================================================================ toko
@app.route("/dashboard")
def dashboard():
    login_required()
    db = get_db()
    uid = session["uid"]
    orders = db.execute("SELECT * FROM orders WHERE user_id=? ORDER BY id", (uid,)).fetchall()
    addr = db.execute("SELECT id FROM addresses WHERE user_id=? LIMIT 1", (uid,)).fetchone()
    vch = db.execute("SELECT id FROM vouchers WHERE user_id=?", (uid,)).fetchone()
    oid = orders[0]["id"] if orders else 101
    return render("""
    <h1>Halo, {{ session['username'] }} 👋</h1>
    <p class="sub">Siap upgrade setup gaming kamu hari ini?</p>

    <div class="grid g3">
      <div class="card stat"><div class="n">{{ orders|length }}</div><div class="l">Total pesanan</div></div>
      <div class="card stat"><div class="n">{{ total|rp }}</div><div class="l">Total belanja</div></div>
      <div class="card stat"><div class="n">#{{ uid }}</div><div class="l">User ID kamu</div></div>
    </div>

    <div class="grid g3" style="margin-top:16px">
      <a class="card" href="/shop"><h2>🛍️ Belanja</h2><span class="sub">Lihat katalog gear</span></a>
      <a class="card" href="/orders"><h2>📦 Pesanan saya</h2><span class="sub">Detail &amp; invoice</span></a>
      <a class="card" href="/addresses"><h2>📍 Buku alamat</h2><span class="sub">Kelola alamat kirim</span></a>
      <a class="card" href="/voucher/{{ venc }}"><h2>🎟️ Voucher saya</h2><span class="sub">Kode diskon pribadi</span></a>
      <a class="card" href="/profile?id={{ uid }}"><h2>👤 Profil</h2><span class="sub">Lihat data akun</span></a>
      <a class="card" href="/profile/edit"><h2>✏️ Edit profil</h2><span class="sub">Ubah telepon &amp; alamat</span></a>
    </div>

    {% if lab %}
    <details class="lab" open>
      <summary>🧪 Panel Lab IDOR (petunjuk, bukan bagian toko)</summary>
      <h3>Level 1 <span class="tag t-bad">rentan</span> Lihat profil (parameter URL)</h3>
      <p><a href="/profile?id={{ uid }}">/profile?id={{ uid }}</a> &rarr; ganti angka id.</p>
      <h3>Level 2 <span class="tag t-bad">rentan</span> Lihat pesanan (API JSON)</h3>
      <p><a href="/orders/{{ oid }}">/orders/{{ oid }}</a> memanggil <code>/api/orders/{{ oid }}</code> &rarr; ganti nomor pesanan.</p>
      <h3>Level 3 <span class="tag t-bad">rentan</span> Ubah data (hidden field)</h3>
      <p><a href="/profile/edit">/profile/edit</a> punya field tersembunyi <code>user_id</code> &rarr; ubah lewat Inspect/Burp.</p>
      <h3>Level 4 <span class="tag t-bad">rentan</span> Voucher dengan ID Base64</h3>
      <p>Token voucherku: <code>{{ venc }}</code> &rarr; decode, ganti angka, encode lagi.</p>
      <h3>Level 5 <span class="tag t-bad">rentan</span> Download invoice</h3>
      <p><code>/invoice/{{ oid }}/download</code> &rarr; ganti nomor pesanan (lihat di halaman <a href="/orders">Pesanan</a>).</p>
      <h3>Level 6 <span class="tag t-bad">rentan</span> Hapus alamat (API DELETE)</h3>
      <p>Di <a href="/addresses">Buku alamat</a> tombol Hapus memanggil <code>DELETE /api/address/&lt;id&gt;</code> &rarr; ganti id lewat DevTools/Burp/curl.</p>
      <h3>Versi aman <span class="tag t-ok">fixed</span></h3>
      <p><a href="/secure/profile?id={{ uid }}">profil</a> ·
         <a href="/secure/orders/{{ oid }}">pesanan</a> ·
         <a href="/secure/profile/edit">edit profil</a> ·
         <a href="/secure/voucher/{{ venc }}">voucher</a> ·
         <a href="/secure/invoice/{{ oid }}/download">invoice</a> ·
         <a href="/secure/addresses">alamat</a>. Coba ganti ID dan lihat hasilnya (403).</p>
    </details>
    {% endif %}
    """, "Beranda", uid=uid, orders=orders, total=sum(o["price"] for o in orders),
        venc=enc(vch["id"] if vch else 2), oid=oid, lab=SHOW_LAB_HINTS)


@app.route("/shop")
def shop():
    login_required()
    return render("""
    <h1>Katalog Gear</h1><p class="sub">Pilih perlengkapan untuk setup gaming impianmu.</p>
    {% if request.args.get('ok') %}<div class="alert a-ok">✅ Pesanan berhasil dibuat! <a href="/orders">Lihat pesanan</a></div>{% endif %}
    <div class="grid g4">
    {% for p in products %}
      <div class="card prod"><div class="ic">{{ img(p[0])|safe }}</div>
        <span class="cat">{{ p[2] }}</span><h3>{{ p[1] }}</h3>
        <div class="pr">{{ p[3]|rp }}</div><p>{{ p[5] }}</p>
        <form method="post" action="/buy/{{ p[0] }}"><button class="btn sm">Beli sekarang</button></form>
      </div>
    {% endfor %}
    </div>""", "Toko", products=PRODUCTS, img=product_img)


@app.route("/buy/<int:pid>", methods=["POST"])
def buy(pid):
    login_required()
    p = next((x for x in PRODUCTS if x[0] == pid), None)
    if not p:
        abort(404)
    db = get_db()
    db.execute("INSERT INTO orders(user_id,item,price,status) VALUES (?,?,?,?)",
               (session["uid"], p[1], p[3], "Diproses"))
    db.commit()
    return redirect("/shop?ok=1")


@app.route("/orders")
def orders_list():
    login_required()
    rows = get_db().execute("SELECT * FROM orders WHERE user_id=? ORDER BY id", (session["uid"],)).fetchall()
    return render("""
    <h1>Pesanan saya</h1><p class="sub">Riwayat belanja kamu di {{ app_name }}.</p>
    <div class="card"><table>
      <tr><th>No.</th><th>Barang</th><th>Harga</th><th>Status</th><th></th></tr>
      {% for o in rows %}
      <tr><td>#{{ o['id'] }}</td><td>{{ o['item'] }}</td><td>{{ o['price']|rp }}</td>
        <td><span class="badge b-{{ o['status'] }}">{{ o['status'] }}</span></td>
        <td><a href="/orders/{{ o['id'] }}">Detail</a> · <a href="/invoice/{{ o['id'] }}/download">Invoice ⬇</a></td></tr>
      {% else %}<tr><td colspan="5">Belum ada pesanan. <a href="/shop">Belanja dulu</a>.</td></tr>{% endfor %}
    </table></div>""", "Pesanan", rows=rows)


# ================================================================ templates bersama
PROFILE_TPL = """
<div class="card">
  <div class="prof"><div class="avatar">{{ u['full_name'][0] }}</div>
    <div><h1>{{ u['full_name'] }}</h1><span class="sub">@{{ u['username'] }} · {{ u['role'] }}</span></div></div>
  <dl>
    <dt>User ID</dt><dd>#{{ u['id'] }}</dd>
    <dt>Email</dt><dd>{{ u['email'] }}</dd>
    <dt>Telepon</dt><dd>{{ u['phone'] }}</dd>
    <dt>Alamat</dt><dd>{{ u['address'] }}</dd>
  </dl>
</div>"""

ORDER_TPL = """
<div class="card">
  <h1>Detail pesanan #{{ oid }}</h1>
  <p class="sub">Rincian pesanan kamu di {{ app_name }}.</p>
  <div id="out" class="alert a-ok">Memuat...</div>
  {% if lab %}<details id="raw" style="display:none;margin-top:14px">
    <summary style="cursor:pointer;color:var(--muted);font-size:.88rem">Lihat respons API (untuk demo lab)</summary>
    <p class="sub" style="margin:8px 0">Endpoint: <code>{{ api }}/{{ oid }}</code></p>
    <pre class="json" id="json"></pre>
  </details>{% endif %}
</div>
<script>
fetch("{{ api }}/{{ oid }}").then(async r => {
  const out = document.getElementById("out"); const j = await r.json();
  if(!r.ok){ out.className="alert a-bad"; out.textContent="⛔ Gagal: "+(j.error||r.status); return; }
  const rp = n => "Rp" + n.toLocaleString("id-ID");
  out.className = ""; out.style.padding = "0";
  out.innerHTML = '<dl>'
    + '<dt>No. pesanan</dt><dd>#'+j.id+'</dd>'
    + '<dt>Barang</dt><dd>'+j.item+'</dd>'
    + '<dt>Harga</dt><dd>'+rp(j.price)+'</dd>'
    + '<dt>Status</dt><dd><span class="badge b-'+j.status+'">'+j.status+'</span></dd>'
    + '<dt>Pemesan</dt><dd>User #'+j.user_id+'</dd></dl>'
    + '<p style="margin:16px 0 0"><a class="btn sm" href="'+"{{ inv }}"+'/'+j.id+'/download">Unduh invoice ⬇</a></p>';
  const raw = document.getElementById("raw");
  if (raw) { document.getElementById("json").textContent = JSON.stringify(j, null, 2); raw.style.display = "block"; }
});
</script>"""

EDIT_TPL = """
<div class="card">
  <h1>Edit profil</h1><p class="sub">Perbarui nomor telepon dan alamat pengirimanmu.</p>
  {% if msg %}<div class="alert a-ok">✅ {{ msg }}</div>{% endif %}
  <form method="post">
    {% if hidden %}<input type="hidden" name="user_id" value="{{ me['id'] }}">{% endif %}
    <label>Telepon</label><input type="text" name="phone" value="{{ me['phone'] }}">
    <label>Alamat</label><input type="text" name="address" value="{{ me['address'] }}">
    <button class="btn full">Simpan perubahan</button>
  </form>
</div>"""

VOUCHER_TPL = """<div class="card"><h1>🎟️ {{ v['code'] }}</h1>
<p class="sub">Voucher pribadi</p><div class="note">{{ v['note'] }}</div></div>"""

ADDR_TPL = """
<h1>Buku alamat</h1><p class="sub">Alamat pengiriman tersimpan.</p>
<div class="card"><table id="tb"><tr><th>Label</th><th>Alamat</th><th></th></tr>
{% for a in rows %}
  <tr id="r{{ a['id'] }}"><td>{{ a['label'] }}</td><td>{{ a['address'] }}</td>
  <td><button class="btn sm red" onclick="del({{ a['id'] }})">Hapus</button></td></tr>
{% else %}<tr><td colspan="3">Belum ada alamat.</td></tr>{% endfor %}
</table><p id="msg" class="sub" style="margin:12px 0 0"></p></div>
<script>
async function del(id){
  const r = await fetch("{{ api }}/"+id, {method:"DELETE"});
  const j = await r.json(); const m = document.getElementById("msg");
  if(r.ok){ document.getElementById("r"+id).remove(); m.textContent="✅ Alamat dihapus."; }
  else { m.textContent="⛔ Gagal: "+(j.error||r.status); }
}
</script>"""


def invoice_text(o, u):
    return (f"=== INVOICE {APP_NAME} ===\nNo. Pesanan : #{o['id']}\nPelanggan   : {u['full_name']}\n"
            f"Email       : {u['email']}\nAlamat      : {u['address']}\n"
            f"Barang      : {o['item']}\nTotal       : {rp(o['price'])}\nStatus      : {o['status']}\n")


def invoice_response(o):
    if not o:
        abort(404)
    u = get_db().execute("SELECT * FROM users WHERE id=?", (o["user_id"],)).fetchone()
    return Response(invoice_text(o, u), mimetype="text/plain",
                    headers={"Content-Disposition": f"attachment; filename=INV-{o['id']}.txt"})


# ================================================================ RENTAN
# ---- Level 1: lihat profil
@app.route("/profile")
def profile():
    login_required()
    uid = request.args.get("id", type=int)
    # RENTAN: id dari URL dipakai langsung, tidak dicek milik siapa
    u = get_db().execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not u:
        abort(404)
    return render(PROFILE_TPL, "Profil", u=u)


# ---- Level 2: lihat pesanan (API JSON)
@app.route("/orders/<int:oid>")
def order_page(oid):
    login_required()
    return render(ORDER_TPL, "Detail pesanan", oid=oid, api="/api/orders", inv="/invoice", lab=SHOW_LAB_HINTS)


@app.route("/api/orders/<int:oid>")
def api_order(oid):
    login_required()
    # RENTAN: tidak ada pengecekan orders.user_id == session uid
    o = get_db().execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
    if not o:
        return jsonify(error="not found"), 404
    return jsonify(dict(o))


# ---- Level 3: ubah profil (hidden field)
@app.route("/profile/edit", methods=["GET", "POST"])
def profile_edit():
    login_required()
    db = get_db()
    msg = ""
    if request.method == "POST":
        # RENTAN: user_id diambil dari hidden field, bukan dari session
        target = request.form.get("user_id", type=int)
        db.execute("UPDATE users SET phone=?, address=? WHERE id=?",
                   (request.form.get("phone"), request.form.get("address"), target))
        db.commit()
        msg = f"Data user #{target} berhasil diperbarui."
    me = db.execute("SELECT * FROM users WHERE id=?", (session["uid"],)).fetchone()
    return render(EDIT_TPL, "Edit profil", me=me, msg=msg, hidden=True)


# ---- Level 4: voucher dengan ID Base64
@app.route("/voucher/<token>")
def voucher(token):
    login_required()
    vid = dec(token)
    # RENTAN: ID disamarkan Base64, tapi tidak ada cek kepemilikan
    v = get_db().execute("SELECT * FROM vouchers WHERE id=?", (vid,)).fetchone()
    if not v:
        abort(404)
    return render(VOUCHER_TPL, "Voucher", v=v)


# ---- Level 5: download invoice
@app.route("/invoice/<int:oid>/download")
def invoice(oid):
    login_required()
    # RENTAN: invoice siapa pun bisa diunduh asal tahu nomor pesanan
    o = get_db().execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
    return invoice_response(o)


# ---- Level 6: hapus alamat (API DELETE)
@app.route("/addresses")
def addresses():
    login_required()
    rows = get_db().execute("SELECT * FROM addresses WHERE user_id=?", (session["uid"],)).fetchall()
    return render(ADDR_TPL, "Alamat", rows=rows, api="/api/address")


@app.route("/api/address/<int:aid>", methods=["DELETE"])
def api_address_delete(aid):
    login_required()
    # RENTAN: alamat dihapus tanpa cek apakah milik user yang login
    db = get_db()
    cur = db.execute("DELETE FROM addresses WHERE id=?", (aid,))
    db.commit()
    if cur.rowcount == 0:
        return jsonify(error="not found"), 404
    return jsonify(ok=True, deleted=aid)


# ================================================================ VERSI AMAN
@app.route("/secure/profile")
def secure_profile():
    login_required()
    uid = request.args.get("id", type=int)
    if uid != session["uid"] and not is_admin():  # AMAN: cek kepemilikan
        abort(403)
    u = get_db().execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not u:
        abort(404)
    return render(PROFILE_TPL, "Profil (aman)", u=u)


@app.route("/secure/orders/<int:oid>")
def secure_order_page(oid):
    login_required()
    return render(ORDER_TPL, "Detail pesanan (aman)", oid=oid, api="/secure/api/orders", inv="/secure/invoice", lab=SHOW_LAB_HINTS)


@app.route("/secure/api/orders/<int:oid>")
def secure_api_order(oid):
    login_required()
    # AMAN: query dibatasi ke user_id milik session
    o = get_db().execute("SELECT * FROM orders WHERE id=? AND user_id=?",
                         (oid, session["uid"])).fetchone()
    if not o:
        return jsonify(error="forbidden or not found"), 403
    return jsonify(dict(o))


@app.route("/secure/profile/edit", methods=["GET", "POST"])
def secure_profile_edit():
    login_required()
    db = get_db()
    msg = ""
    if request.method == "POST":
        # AMAN: target selalu user yang sedang login (user_id dari form diabaikan)
        db.execute("UPDATE users SET phone=?, address=? WHERE id=?",
                   (request.form.get("phone"), request.form.get("address"), session["uid"]))
        db.commit()
        msg = "Data kamu berhasil diperbarui."
    me = db.execute("SELECT * FROM users WHERE id=?", (session["uid"],)).fetchone()
    return render(EDIT_TPL, "Edit profil (aman)", me=me, msg=msg, hidden=False)


@app.route("/secure/voucher/<token>")
def secure_voucher(token):
    login_required()
    vid = dec(token)
    v = get_db().execute("SELECT * FROM vouchers WHERE id=? AND user_id=?",
                         (vid, session["uid"])).fetchone()  # AMAN
    if not v:
        abort(403)
    return render(VOUCHER_TPL, "Voucher (aman)", v=v)


@app.route("/secure/invoice/<int:oid>/download")
def secure_invoice(oid):
    login_required()
    o = get_db().execute("SELECT * FROM orders WHERE id=? AND user_id=?",
                         (oid, session["uid"])).fetchone()  # AMAN
    if not o:
        abort(403)
    return invoice_response(o)


@app.route("/secure/addresses")
def secure_addresses():
    login_required()
    rows = get_db().execute("SELECT * FROM addresses WHERE user_id=?", (session["uid"],)).fetchall()
    return render(ADDR_TPL, "Alamat (aman)", rows=rows, api="/secure/api/address")


@app.route("/secure/api/address/<int:aid>", methods=["DELETE"])
def secure_api_address_delete(aid):
    login_required()
    db = get_db()
    cur = db.execute("DELETE FROM addresses WHERE id=? AND user_id=?",
                     (aid, session["uid"]))  # AMAN
    db.commit()
    if cur.rowcount == 0:
        return jsonify(error="forbidden or not found"), 403
    return jsonify(ok=True, deleted=aid)


if __name__ == "__main__":
    init_db()
    # host 127.0.0.1 = hanya bisa diakses dari komputer sendiri
    app.run(host="127.0.0.1", port=5000, debug=False)
