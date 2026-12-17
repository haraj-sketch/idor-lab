"""Route autentikasi: index, login, dan logout."""
from flask import Blueprint, redirect, request, session, url_for

from db import get_db
from ui import render

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/")
def index():
    return redirect(url_for("shop.dashboard" if session.get("uid") else "auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        row = get_db().execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (request.form.get("username", ""), request.form.get("password", "")),
        ).fetchone()
        if row:
            session["uid"] = row["id"]
            session["username"] = row["username"]
            return redirect(url_for("shop.dashboard"))
        msg = "Username atau password salah."
    return render(
        """
    <div class="login-wrap"><div class="login-card">
      <div class="logo"><i>✦</i>{{ app_name }}</div>
      <p class="sub">Masuk untuk belanja perlengkapan game favoritmu.</p>
      {% if msg %}<div class="alert a-bad">{{ msg }}</div>{% endif %}
      <form method="post">
        <label>Username</label><input type="text" name="username" autofocus>
        <label>Password</label><input type="password" name="password">
        <button class="btn full">Masuk</button>
      </form>
    </div></div>""",
        "Masuk",
        bare=True,
        msg=msg,
    )


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
