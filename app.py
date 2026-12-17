"""
PixelForge - Toko perlengkapan game (IDOR Mini Lab, SENGAJA RENTAN)
Hanya untuk belajar. Jalankan di lokal saja, jangan di-deploy ke server publik.

Jalankan:  python app.py   ->  http://127.0.0.1:5000
"""
from flask import Flask, redirect, url_for

from config import SECRET_KEY
from db import close_db, init_db
from routes.auth import auth_bp
from routes.secure import secure_bp
from routes.shop import shop_bp
from routes.vulnerable import vuln_bp
from ui import render
from utils import rp


def create_app():
    """Membuat dan mengonfigurasi instance aplikasi Flask."""
    app = Flask(__name__)
    app.secret_key = SECRET_KEY

    app.template_filter("rp")(rp)
    app.teardown_appcontext(close_db)

    @app.errorhandler(401)
    def e401(_):
        return redirect(url_for("auth.login"))

    @app.errorhandler(403)
    def e403(_):
        return render(
            '<div class="card"><h1>⛔ 403 - Akses ditolak</h1>'
            '<p class="sub">Kamu tidak berhak mengakses data ini.</p>'
            '<a class="btn" href="/dashboard">Kembali</a></div>',
            "403",
        ), 403

    @app.errorhandler(404)
    def e404(_):
        return render(
            '<div class="card"><h1>🔍 404 - Tidak ditemukan</h1>'
            '<p class="sub">Data yang kamu cari tidak ada.</p>'
            '<a class="btn" href="/dashboard">Kembali</a></div>',
            "404",
        ), 404

    app.register_blueprint(auth_bp)
    app.register_blueprint(shop_bp)
    app.register_blueprint(vuln_bp)
    app.register_blueprint(secure_bp)

    return app


app = create_app()


if __name__ == "__main__":
    init_db()
    # host 127.0.0.1 = hanya bisa diakses dari komputer sendiri
    app.run(host="127.0.0.1", port=5000, debug=False)
