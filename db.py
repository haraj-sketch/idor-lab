"""Manajemen koneksi dan inisialisasi database SQLite."""
import os
import sqlite3

from flask import g

from config import DB_PATH


def get_db():
    """Mengambil koneksi database per-request."""
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_=None):
    """Menutup koneksi database saat request selesai."""
    db = g.pop("db", None)
    if db:
        db.close()


def init_db():
    """Membuat ulang database SQLite dengan data dummy lab."""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    db = sqlite3.connect(DB_PATH)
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
