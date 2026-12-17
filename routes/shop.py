"""Route toko utama: dashboard, shop, buy, dan orders."""
from flask import Blueprint, abort, redirect, session

from config import PRODUCTS, SHOW_LAB_HINTS
from db import get_db
from illustrations import product_img
from ui import render
from utils import enc, login_required

shop_bp = Blueprint("shop", __name__)


@shop_bp.route("/dashboard")
def dashboard():
    login_required()
    db = get_db()
    uid = session["uid"]
    orders = db.execute("SELECT * FROM orders WHERE user_id=? ORDER BY id", (uid,)).fetchall()
    vch = db.execute("SELECT id FROM vouchers WHERE user_id=?", (uid,)).fetchone()
    oid = orders[0]["id"] if orders else 101
    return render(
        """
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
    """,
        "Beranda",
        uid=uid,
        orders=orders,
        total=sum(o["price"] for o in orders),
        venc=enc(vch["id"] if vch else 2),
        oid=oid,
        lab=SHOW_LAB_HINTS,
    )


@shop_bp.route("/shop")
def shop():
    login_required()
    return render(
        """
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
    </div>""",
        "Toko",
        products=PRODUCTS,
        img=product_img,
    )


@shop_bp.route("/buy/<int:pid>", methods=["POST"])
def buy(pid):
    login_required()
    p = next((x for x in PRODUCTS if x[0] == pid), None)
    if not p:
        abort(404)
    db = get_db()
    db.execute(
        "INSERT INTO orders(user_id,item,price,status) VALUES (?,?,?,?)",
        (session["uid"], p[1], p[3], "Diproses"),
    )
    db.commit()
    return redirect("/shop?ok=1")


@shop_bp.route("/orders")
def orders_list():
    login_required()
    rows = get_db().execute("SELECT * FROM orders WHERE user_id=? ORDER BY id", (session["uid"],)).fetchall()
    return render(
        """
    <h1>Pesanan saya</h1><p class="sub">Riwayat belanja kamu di {{ app_name }}.</p>
    <div class="card"><table>
      <tr><th>No.</th><th>Barang</th><th>Harga</th><th>Status</th><th></th></tr>
      {% for o in rows %}
      <tr><td>#{{ o['id'] }}</td><td>{{ o['item'] }}</td><td>{{ o['price']|rp }}</td>
        <td><span class="badge b-{{ o['status'] }}">{{ o['status'] }}</span></td>
        <td><a href="/orders/{{ o['id'] }}">Detail</a> · <a href="/invoice/{{ o['id'] }}/download">Invoice ⬇</a></td></tr>
      {% else %}<tr><td colspan="5">Belum ada pesanan. <a href="/shop">Belanja dulu</a>.</td></tr>{% endfor %}
    </table></div>""",
        "Pesanan",
        rows=rows,
    )
