"""Route versi aman (/secure/*) dengan pengecekan kepemilikan."""
from flask import Blueprint, abort, jsonify, request, session

from config import SHOW_LAB_HINTS
from db import get_db
from ui import ADDR_TPL, EDIT_TPL, ORDER_TPL, PROFILE_TPL, VOUCHER_TPL, render
from utils import dec, invoice_response, is_admin, login_required

secure_bp = Blueprint("secure", __name__, url_prefix="/secure")


@secure_bp.route("/profile")
def secure_profile():
    login_required()
    uid = request.args.get("id", type=int)
    if uid != session["uid"] and not is_admin():  # AMAN: cek kepemilikan
        abort(403)
    u = get_db().execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not u:
        abort(404)
    return render(PROFILE_TPL, "Profil (aman)", u=u)


@secure_bp.route("/orders/<int:oid>")
def secure_order_page(oid):
    login_required()
    return render(
        ORDER_TPL,
        "Detail pesanan (aman)",
        oid=oid,
        api="/secure/api/orders",
        inv="/secure/invoice",
        lab=SHOW_LAB_HINTS,
    )


@secure_bp.route("/api/orders/<int:oid>")
def secure_api_order(oid):
    login_required()
    # AMAN: query dibatasi ke user_id milik session
    o = get_db().execute("SELECT * FROM orders WHERE id=? AND user_id=?", (oid, session["uid"])).fetchone()
    if not o:
        return jsonify(error="forbidden or not found"), 403
    return jsonify(dict(o))


@secure_bp.route("/profile/edit", methods=["GET", "POST"])
def secure_profile_edit():
    login_required()
    db = get_db()
    msg = ""
    if request.method == "POST":
        # AMAN: target selalu user yang sedang login (user_id dari form diabaikan)
        db.execute(
            "UPDATE users SET phone=?, address=? WHERE id=?",
            (request.form.get("phone"), request.form.get("address"), session["uid"]),
        )
        db.commit()
        msg = "Data kamu berhasil diperbarui."
    me = db.execute("SELECT * FROM users WHERE id=?", (session["uid"],)).fetchone()
    return render(EDIT_TPL, "Edit profil (aman)", me=me, msg=msg, hidden=False)


@secure_bp.route("/voucher/<token>")
def secure_voucher(token):
    login_required()
    vid = dec(token)
    v = get_db().execute(
        "SELECT * FROM vouchers WHERE id=? AND user_id=?", (vid, session["uid"])
    ).fetchone()  # AMAN
    if not v:
        abort(403)
    return render(VOUCHER_TPL, "Voucher (aman)", v=v)


@secure_bp.route("/invoice/<int:oid>/download")
def secure_invoice(oid):
    login_required()
    o = get_db().execute(
        "SELECT * FROM orders WHERE id=? AND user_id=?", (oid, session["uid"])
    ).fetchone()  # AMAN
    if not o:
        abort(403)
    return invoice_response(o)


@secure_bp.route("/addresses")
def secure_addresses():
    login_required()
    rows = get_db().execute("SELECT * FROM addresses WHERE user_id=?", (session["uid"],)).fetchall()
    return render(ADDR_TPL, "Alamat (aman)", rows=rows, api="/secure/api/address")


@secure_bp.route("/api/address/<int:aid>", methods=["DELETE"])
def secure_api_address_delete(aid):
    login_required()
    db = get_db()
    cur = db.execute("DELETE FROM addresses WHERE id=? AND user_id=?", (aid, session["uid"]))  # AMAN
    db.commit()
    if cur.rowcount == 0:
        return jsonify(error="forbidden or not found"), 403
    return jsonify(ok=True, deleted=aid)
