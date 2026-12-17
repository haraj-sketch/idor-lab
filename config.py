"""Konfigurasi dan data katalog statis PixelForge IDOR Mini Lab."""
import os

APP_NAME = "PixelForge"  # ganti nama toko di sini
SHOW_LAB_HINTS = False  # True = tampilkan Panel Lab di dashboard + tombol "Lihat respons API"
SECRET_KEY = "lab-only-secret"
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab.db")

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
