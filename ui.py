"""CSS, layout, template bersama, dan fungsi render HTML."""
from flask import render_template_string

from config import APP_NAME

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


def render(body_tpl, title="", bare=False, **ctx):
    """Merender template konten ke dalam layout utama."""
    body = render_template_string(body_tpl, app_name=APP_NAME, **ctx)
    return render_template_string(LAYOUT, body=body, title=title, bare=bare, css=CSS, app_name=APP_NAME)
