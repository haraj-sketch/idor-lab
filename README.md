# PixelForge - IDOR Mini Lab

Toko online perlengkapan game yang **sengaja dibuat rentan IDOR** (Insecure Direct Object Reference), untuk tugas/pembelajaran.
Jalankan hanya di komputer sendiri (`127.0.0.1`). Jangan di-deploy ke server publik.

Nama toko bisa diganti di `app.py` (variabel `APP_NAME`).

## Cara menjalankan (VS Code)

```bash
pip install flask
python app.py
```

Buka http://127.0.0.1:5000. Database `lab.db` dibuat otomatis dan **di-reset setiap app dijalankan ulang**
(berguna setelah demo yang mengubah/menghapus data).

## Akun demo

| Username | Password | User ID |
|----------|----------|---------|
| admin    | admin123 | 1 |
| dori     | dori123  | 2 |
| huru     | huru123  | 3 |
| dil     | dil123  | 4 |

## Apa itu IDOR?

Aplikasi memakai ID (user, pesanan, voucher, alamat) yang dikirim client untuk mengambil/mengubah data, tetapi
**tidak mengecek apakah user yang login berhak atas data itu**. Penyerang cukup mengganti ID.
Masuk kategori *Broken Access Control* (OWASP Top 10, A01).

## Peta lokasi celah

| Level | Fitur | Endpoint rentan | Jenis | Dampak |
|-------|-------|-----------------|-------|--------|
| 1 | Profil | `GET /profile?id=` | Lihat data | Data pribadi user lain bocor |
| 2 | Detail pesanan | `GET /api/orders/<id>` | Lihat data (API) | Riwayat belanja user lain bocor |
| 3 | Edit profil | `POST /profile/edit` (hidden `user_id`) | Ubah data | Data user lain bisa diubah |
| 4 | Voucher | `GET /voucher/<base64>` | Lihat data (ID di-encode) | Kode voucher user lain bocor |
| 5 | Invoice | `GET /invoice/<id>/download` | Download file | Invoice (nama, alamat, email) bocor |
| 6 | Buku alamat | `DELETE /api/address/<id>` | Hapus data | Alamat user lain terhapus |

## Cheat sheet (khusus tim, tidak ditampilkan di web)

Panel Lab dan tombol "Lihat respons API" **disembunyikan secara default** supaya web terlihat seperti toko biasa.
Untuk menampilkannya, ubah `SHOW_LAB_HINTS = True` di `app.py`.

Login sebagai `dori` (ID 2), lalu coba URL berikut. Target di sini adalah data **huru** (ID 3).

| Level | Rentan (serangan) | Aman (perbandingan) |
|-------|-------------------|---------------------|
| 1 | `/profile?id=3` | `/secure/profile?id=3` -> 403 |
| 2 | `/orders/103` atau `/api/orders/103` | `/secure/orders/103` -> 403 |
| 3 | `/profile/edit` -> ubah hidden `user_id` jadi 3 | `/secure/profile/edit` (user_id diabaikan) |
| 4 | `/voucher/Mw==` (Base64 dari 3) | `/secure/voucher/Mw==` -> 403 |
| 5 | `/invoice/103/download` | `/secure/invoice/103/download` -> 403 |
| 6 | Console: `fetch("/api/address/4",{method:"DELETE"})` | `/secure/addresses` + `DELETE /secure/api/address/4` -> 403 |

## Walkthrough (login sebagai `dori`, ID 2)

### Level 1 - ID di parameter URL
Buka `/profile?id=2`, lalu ganti jadi `id=3`, `id=1`, `id=4`. Profil user lain muncul.
Penyebab: `SELECT * FROM users WHERE id=?` memakai ID dari URL tanpa cek kepemilikan.

### Level 2 - IDOR pada API JSON
Dashboard -> Pesanan -> "Detail" (`/orders/101`). Halaman tampil sebagai kartu biasa, tapi datanya diambil dari `/api/orders/101`
(lihat di DevTools tab Network, atau nyalakan `SHOW_LAB_HINTS` untuk tombol "Lihat respons API").
Buka `/api/orders/103` dan data pesanan **huru** muncul. Bisa diotomasi dengan **Burp Intruder** (payload 101-110).

### Level 3 - Hidden field
Buka `/profile/edit`, lalu Inspect Element: ada `<input type="hidden" name="user_id" value="2">`.
Ubah nilainya jadi `3` (atau cegat dengan Burp), simpan. Telepon dan alamat **huru** berubah (cek `/profile?id=3`).
Penyebab: server memercayai `user_id` dari form, bukan dari session.

### Level 4 - ID disamarkan Base64
Voucher dori: `/voucher/Mg==` (Base64 dari `2`). Encode ID lain: `echo -n 3 | base64` -> `Mw==`.
Buka `/voucher/Mw==` dan dapat voucher huru. `/voucher/MQ==` untuk admin.
Pelajaran: **encoding/obfuscation bukan keamanan**.

### Level 5 - Download invoice
Dashboard -> Pesanan -> "Invoice". URL-nya `/invoice/101/download`. Ganti jadi `/invoice/103/download`:
file `INV-103.txt` berisi nama, email, dan alamat **huru** terunduh.

### Level 6 - Hapus data lewat API DELETE
Buka `/addresses`. Tombol Hapus memanggil `DELETE /api/address/<id>`. Alamat dori: id 2 dan 3.
Di DevTools -> Console, jalankan:
```js
fetch("/api/address/4", {method: "DELETE"}).then(r => r.json()).then(console.log)
```
Alamat **huru** (id 4) terhapus. Bisa juga lewat Burp Repeater atau `curl -X DELETE` dengan cookie session.

## Versi aman (perbandingan)

| Rentan | Aman | Perbaikan |
|--------|------|-----------|
| `/profile?id=` | `/secure/profile?id=` | Cek `id == session['uid']` (atau admin), kalau tidak -> 403 |
| `/orders/<id>`, `/api/orders/<id>` | `/secure/orders/<id>` | Query `WHERE id=? AND user_id=<session uid>` |
| `/profile/edit` | `/secure/profile/edit` | Target update selalu `session['uid']`, `user_id` dari form diabaikan |
| `/voucher/<token>` | `/secure/voucher/<token>` | Cek `vouchers.user_id == session['uid']` |
| `/invoice/<id>/download` | `/secure/invoice/<id>/download` | Query dibatasi pemilik pesanan |
| `/api/address/<id>` | `/secure/api/address/<id>` | `DELETE ... WHERE id=? AND user_id=?` |

Cara cepat memahami perbaikannya: bandingkan fungsi rentan dan fungsi `secure_...` di `app.py`.
Biasanya bedanya hanya satu kondisi `AND user_id = <session uid>`.

## Mitigasi umum

1. **Selalu cek otorisasi di server** pada setiap request yang mengakses objek.
2. Ambil identitas user dari **session/token**, jangan dari parameter yang bisa diubah client.
3. Batasi query dengan pemilik data (`WHERE ... AND user_id = :current_user`).
4. UUID acak mempersulit tebakan, tapi **bukan pengganti** cek otorisasi.
5. Tambahkan logging dan rate limiting untuk mendeteksi enumerasi ID.
6. Uji dengan dua akun berbeda (cara A mengakses data B) sebagai bagian dari testing.

## Foto produk

Secara default produk memakai ilustrasi SVG. Untuk memakai foto sendiri, taruh di `static/img/` dengan nama
`product-1.jpg` sampai `product-8.jpg` (boleh `.png` / `.webp`). Urutan: 1 Keyboard, 2 Mouse, 3 Headset, 4 Monitor,
5 Kursi, 6 Controller, 7 Mousepad, 8 Webcam.

## Tools untuk pengujian

Browser + DevTools, Burp Suite (Repeater/Intruder), OWASP ZAP, ekstensi Autorize, atau `curl`.

## Struktur file

```
idor-lab/
├── app.py       # seluruh aplikasi (Flask + SQLite)
├── static/img/  # tempat foto produk (opsional)
├── README.md    # panduan ini
└── lab.db       # dibuat otomatis
```
