# MVP Generator Permohonan Itsbat Nikah PA Rangkasbitung

Aplikasi awal berbasis **FastAPI** untuk:
- form publik permohonan Itsbat Nikah,
- simpan data ke database,
- enkripsi data sensitif,
- login admin sederhana,
- generate dan download file Word `.docx`.

> Catatan: versi ini dibuat untuk uji coba lokal/internal. Untuk produksi di `itsbat.pa-rangkasbitung.go.id`, gunakan HTTPS, WAF, PostgreSQL, firewall, backup terenkripsi, dan ganti semua secret.

## 1. Install

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

Linux/Mac:

```bash
source venv/bin/activate
```

Install dependency:

```bash
pip install -r requirements.txt
```

## 2. Buat file `.env`

Salin:

```bash
cp .env.example .env
```

Di Windows bisa salin manual `.env.example` menjadi `.env`.

Penting:
- Ganti `ADMIN_PASSWORD`
- Ganti `SECRET_KEY`
- Ganti `ENCRYPTION_KEY`

Untuk membuat encryption key:

```bash
python tools/generate_key.py
```

## 3. Jalankan aplikasi

```bash
uvicorn app.main:app --reload
```

Buka:

```text
http://127.0.0.1:8000
```

Admin:

```text
http://127.0.0.1:8000/admin
```

Default admin mengikuti `.env`.

## 4. Struktur

```text
app/
  main.py
  database.py
  models.py
  schemas.py
  security.py
  crypto.py
  docx_service.py
  templates/
    form.html
    admin_list.html
    admin_detail.html
word_templates/
  template_itsbat_nikah.docx
output/
tools/
```

## 5. Produksi

Untuk produksi:
- pakai PostgreSQL, bukan SQLite;
- pakai subdomain `itsbat.pa-rangkasbitung.go.id`;
- jalankan di VPS Ubuntu;
- gunakan Nginx reverse proxy;
- aktifkan HTTPS;
- aktifkan Cloudflare/WAF;
- matikan akses database dari internet;
- jangan simpan file output Word permanen di folder publik;
- audit keamanan sebelum online.
# isbat
