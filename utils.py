"""Helper autentikasi, encoding token, format Rupiah, dan response invoice."""
import base64

from flask import Response, abort, session

from config import APP_NAME
from db import get_db


def rp(n):
    """Memformat angka menjadi string mata uang Rupiah."""
    return "Rp" + f"{n:,}".replace(",", ".")


def login_required():
    """Memastikan user sudah login; jika belum, abort 401."""
    if not session.get("uid"):
        abort(401)


def is_admin():
    """Mengecek apakah user yang login memiliki role admin."""
    r = get_db().execute("SELECT role FROM users WHERE id=?", (session["uid"],)).fetchone()
    return bool(r and r["role"] == "admin")


def enc(n):
    """Encode integer ID ke Base64 string."""
    return base64.b64encode(str(n).encode()).decode()


def dec(token):
    """Decode Base64 string ke integer ID; abort 404 jika tidak valid."""
    try:
        return int(base64.b64decode(token).decode())
    except Exception:
        abort(404)


def invoice_text(o, u):
    """Menyusun isi teks invoice pesanan."""
    return (
        f"=== INVOICE {APP_NAME} ===\nNo. Pesanan : #{o['id']}\nPelanggan   : {u['full_name']}\n"
        f"Email       : {u['email']}\nAlamat      : {u['address']}\n"
        f"Barang      : {o['item']}\nTotal       : {rp(o['price'])}\nStatus      : {o['status']}\n"
    )


def invoice_response(o):
    """Membuat Flask Response unduhan file teks invoice."""
    if not o:
        abort(404)
    u = get_db().execute("SELECT * FROM users WHERE id=?", (o["user_id"],)).fetchone()
    return Response(
        invoice_text(o, u),
        mimetype="text/plain",
        headers={"Content-Disposition": f"attachment; filename=INV-{o['id']}.txt"},
    )
