"""Ilustrasi SVG produk dan helper gambar produk."""
import os

from flask import current_app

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
    return _svg(
        f'<defs><linearGradient id="kg"><stop offset="0" stop-color="{F}"/><stop offset=".5" stop-color="{PB}"/>'
        f'<stop offset="1" stop-color="{W}"/></linearGradient></defs>'
        f'<rect x="14" y="36" width="172" height="62" rx="9" fill="{V}"/>{keys}'
        f'<rect x="20" y="103" width="160" height="4" rx="2" fill="url(#kg)"/>'
    )


def _svg_mouse():
    return _svg(
        f'<path d="M100 18C130 18 144 46 144 78C144 108 126 120 100 120C74 120 56 108 56 78C56 46 70 18 100 18Z" fill="{V}"/>'
        f'<path d="M60 62Q100 72 140 62" stroke="{PB}" stroke-width="2.5" fill="none"/>'
        f'<path d="M100 20V64" stroke="{PB}" stroke-width="2.5"/>'
        f'<rect x="95.5" y="34" width="9" height="20" rx="4.5" fill="{W}"/>'
        f'<path d="M72 104Q100 116 128 104" stroke="{F}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    )


def _svg_headset():
    return _svg(
        f'<path d="M50 74C50 18 150 18 150 74" stroke="{V}" stroke-width="11" fill="none" stroke-linecap="round"/>'
        f'<path d="M57 70C57 30 143 30 143 70" stroke="{F}" stroke-width="4" fill="none"/>'
        f'<rect x="32" y="62" width="34" height="50" rx="15" fill="{F}"/>'
        f'<rect x="134" y="62" width="34" height="50" rx="15" fill="{F}"/>'
        f'<rect x="52" y="70" width="14" height="34" rx="7" fill="{W}"/>'
        f'<rect x="134" y="70" width="14" height="34" rx="7" fill="{W}"/>'
        f'<path d="M42 108C42 124 62 124 80 118" stroke="{V}" stroke-width="4" fill="none" stroke-linecap="round"/>'
        f'<circle cx="82" cy="118" r="6" fill="{W}" stroke="{V}" stroke-width="2"/>'
    )


def _svg_monitor():
    return _svg(
        f'<defs><linearGradient id="mg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{F}"/>'
        f'<stop offset="1" stop-color="{PB}"/></linearGradient></defs>'
        f'<rect x="26" y="14" width="148" height="82" rx="8" fill="{V}"/>'
        f'<rect x="32" y="20" width="136" height="70" rx="4" fill="url(#mg)"/>'
        f'<path d="M44 80L70 58L92 70L120 40L152 54" stroke="{W}" stroke-width="3.5" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
        f'<circle cx="120" cy="40" r="4.5" fill="{S}"/><circle cx="70" cy="58" r="3.5" fill="{S}"/>'
        f'<rect x="93" y="96" width="14" height="14" fill="{V}"/><rect x="68" y="108" width="64" height="8" rx="4" fill="{V}"/>'
    )


def _svg_chair():
    return _svg(
        f'<rect x="68" y="6" width="64" height="66" rx="20" fill="{F}"/>'
        f'<rect x="80" y="12" width="40" height="15" rx="7.5" fill="{W}"/>'
        f'<rect x="95" y="32" width="10" height="34" rx="5" fill="{PB}"/>'
        f'<rect x="60" y="76" width="80" height="18" rx="9" fill="{V}"/>'
        f'<rect x="96" y="94" width="8" height="16" fill="{V}"/>'
        f'<path d="M100 110L56 120M100 110L144 120M100 110V123" stroke="{V}" stroke-width="5" stroke-linecap="round"/>'
        f'<circle cx="54" cy="123" r="5" fill="{PB}"/><circle cx="146" cy="123" r="5" fill="{PB}"/>'
        f'<circle cx="100" cy="125" r="4" fill="{PB}"/>'
    )


def _svg_controller():
    return _svg(
        f'<path d="M48 48C48 36 60 32 76 32H124C140 32 152 36 152 48C160 70 166 100 154 108C144 114 136 104 128 92H72C64 104 56 114 46 108C34 100 40 70 48 48Z" fill="{V}"/>'
        f'<circle cx="74" cy="58" r="11" fill="{PB}"/><circle cx="74" cy="58" r="6" fill="{F}"/>'
        f'<rect x="97" y="72" width="20" height="7" rx="2" fill="{PB}" transform="translate(-7 4)"/>'
        f'<rect x="103.5" y="65.5" width="7" height="20" rx="2" fill="{PB}" transform="translate(-7 4)"/>'
        f'<circle cx="124" cy="76" r="9" fill="{PB}"/><circle cx="124" cy="76" r="5" fill="{F}"/>'
        f'<circle cx="132" cy="46" r="4.2" fill="{W}"/><circle cx="141" cy="55" r="4.2" fill="{PB}"/>'
        f'<circle cx="123" cy="55" r="4.2" fill="{F}"/><circle cx="132" cy="64" r="4.2" fill="{S}"/>'
        f'<rect x="88" y="44" width="24" height="7" rx="3.5" fill="{F}"/>'
    )


def _svg_mousepad():
    return _svg(
        f'<rect x="14" y="28" width="172" height="78" rx="14" fill="{F}"/>'
        f'<rect x="21" y="35" width="158" height="64" rx="9" fill="none" stroke="{W}" stroke-width="2" stroke-dasharray="5 4"/>'
        f'<path d="M52 52L66 67L52 82L38 67Z" fill="{W}"/>'
        f'<ellipse cx="128" cy="68" rx="15" ry="22" fill="{V}"/>'
        f'<path d="M113 62Q128 68 143 62M128 46V63" stroke="{PB}" stroke-width="2" fill="none"/>'
        f'<rect x="125" y="53" width="6" height="10" rx="3" fill="{W}"/>'
    )


def _svg_webcam():
    return _svg(
        f'<path d="M66 118H134L118 96H82Z" fill="{V}"/><rect x="93" y="84" width="14" height="16" fill="{V}"/>'
        f'<circle cx="100" cy="52" r="42" fill="{V}"/><circle cx="100" cy="52" r="31" fill="{F}"/>'
        f'<circle cx="100" cy="52" r="21" fill="#240a1d"/><circle cx="100" cy="52" r="11" fill="{PB}" opacity=".75"/>'
        f'<circle cx="94" cy="46" r="4" fill="{S}"/><circle cx="100" cy="15" r="3" fill="{W}"/>'
    )


SVGS = {
    1: _svg_keyboard(),
    2: _svg_mouse(),
    3: _svg_headset(),
    4: _svg_monitor(),
    5: _svg_chair(),
    6: _svg_controller(),
    7: _svg_mousepad(),
    8: _svg_webcam(),
}


def product_img(pid):
    """Pakai foto sendiri kalau ada di static/img/product-<id>.jpg|png|webp, kalau tidak pakai ilustrasi SVG."""
    for ext in ("jpg", "jpeg", "png", "webp"):
        if os.path.exists(os.path.join(current_app.static_folder, "img", f"product-{pid}.{ext}")):
            return f'<img src="/static/img/product-{pid}.{ext}" alt="">'
    return SVGS.get(pid, "")
