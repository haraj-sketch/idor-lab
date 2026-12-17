"""Route lab IDOR yang sengaja rentan (Level 1 - Level 6)."""
from flask import Blueprint, abort, jsonify, request, session

from config import SHOW_LAB_HINTS
from db import get_db
from ui import ADDR_TPL, EDIT_TPL, ORDER_TPL, PROFILE_TPL, VOUCHER_TPL, render
from utils import dec, invoice_response, login_required

vuln_bp = Blueprint("vuln", __name__)


# ---- Level 1: lihat profil
@vuln_bp.route("/profile")
def profile():
    login_required()
    uid = request.args.get("id", type=int)
    # RENTAN: id dari URL dipakai langsung, tidak dicek milik siapa
    u = get_db().execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not u:
        abort(404)
    return render(PROFILE_TPL, "Profil", u=u)


# ---- Level 2: lihat pesanan (API JSON)
@vuln_bp.route("/orders/<int:oid>")
def order_page(oid):
    login_required()
    return render(ORDER_TPL, "Detail pesanan", oid=oid, api="/api/orders", inv="/invoice", lab=SHOW_LAB_HINTS)


@vuln_bp.route("/api/orders/<int:oid>")
def api_order(oid):
    login_required()
    # RENTAN: tidak ada pengecekan orders.user_id == session uid
    o = get_db().execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
    if not o:
        return jsonify(error="not found"), 404
    return jsonify(dict(o))


# ---- Level 3: ubah profil (hidden field)
@vuln_bp.route("/profile/edit", methods=["GET", "POST"])
def profile_edit():
    login_required()
    db = get_db()
    msg = ""
    if request.method == "POST":
        # RENTAN: user_id diambil dari hidden field, bukan dari session
        target = request.form.get("user_id", type=int)
        db.execute(
            "UPDATE users SET phone=?, address=? WHERE id=?",
            (request.form.get("phone"), request.form.get("address"), target),
        )
        db.commit()
        msg = f"Data user #{target} berhasil diperbarui."
    me = db.execute("SELECT * FROM users WHERE id=?", (session["uid"],)).fetchone()
    return render(EDIT_TPL, "Edit profil", me=me, msg=msg, hidden=True)


# ---- Level 4: voucher dengan ID Base64
@vuln_bp.route("/voucher/<token>")
def voucher(token):
    login_required()
    vid = dec(token)
    # RENTAN: ID disamarkan Base64, tapi tidak ada cek kepemilikan
    v = get_db().execute("SELECT * FROM vouchers WHERE id=?", (vid,)).fetchone()
    if not v:
        abort(404)
    return render(VOUCHER_TPL, "Voucher", v=v)


# ---- Level 5: download invoice
@vuln_bp.route("/invoice/<int:oid>/download")
def invoice(oid):
    login_required()
    # RENTAN: invoice siapa pun bisa diunduh asal tahu nomor pesanan
    o = get_db().execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
    return invoice_response(o)


# ---- Level 6: hapus alamat (API DELETE)
@vuln_bp.route("/addresses")
def addresses():
    login_required()
    rows = get_db().execute("SELECT * FROM addresses WHERE user_id=?", (session["uid"],)).fetchall()
    return render(ADDR_TPL, "Alamat", rows=rows, api="/api/address")


@vuln_bp.route("/api/address/<int:aid>", methods=["DELETE"])
def api_address_delete(aid):
    login_required()
    # RENTAN: alamat dihapus tanpa cek apakah milik user yang login
    db = get_db()
    cur = db.execute("DELETE FROM addresses WHERE id=?", (aid,))
    db.commit()
    if cur.rowcount == 0:
        return jsonify(error="not found"), 404
    return jsonify(ok=True, deleted=aid)
