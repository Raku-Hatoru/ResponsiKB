# NadiKecil

Aplikasi Flask untuk responsi Sistem Cerdas yang berisi dua modul:

1. Sistem pakar identifikasi awal kemungkinan penyakit pada bayi.
2. Sistem fuzzy untuk menilai tingkat keparahan demam anak kecil.

## Fitur

- UI modern minimalis dengan animasi transisi halaman, reveal saat scroll, dan animasi hasil.
- Sistem pakar berbasis aturan gejala dengan beberapa kemungkinan kondisi, red flag, dan saran awal.
- Sistem fuzzy Mamdani sederhana dengan output skor 0-100 dan label tingkat demam.
- Struktur project rapi dan bisa dijalankan lokal dengan Flask.

## Menjalankan aplikasi

```bash
pip install -r requirements.txt
python app.py
```

Lalu buka `http://127.0.0.1:5000`.

Jika environment Anda masih memakai Flask lama, jalankan ulang `pip install -r requirements.txt` agar versi Flask selaras dengan Python modern.

## Basis pengetahuan dan catatan

Aturan gejala dan red flag dirancang untuk kebutuhan edukatif dengan merujuk pola umum dari sumber pediatri resmi seperti:

- CDC: common cold, RSV, ear infection, measles, rotavirus
- HealthyChildren.org: fever pada bayi dan tanda dehidrasi
- NHS: tanda dehidrasi pada bayi dan anak

Sistem ini **bukan** alat diagnosis medis final dan tidak menggantikan pemeriksaan dokter.

## Deploy ke Netlify Functions

Project ini juga sudah disiapkan untuk opsi deploy Flask lewat Netlify Functions.

File penting:

- `netlify/functions/app.py`: wrapper WSGI Flask ke handler Netlify
- `netlify.toml`: konfigurasi functions, bundling file, dan rewrite route

Alurnya:

1. Netlify menjalankan `handler` pada `netlify/functions/app.py`
2. Wrapper memuat object `app` dari `app.py`
3. Semua route selain asset statis diarahkan ke function
4. Asset pada `/static/*` tetap bisa disajikan langsung

Catatan:

- `app.run()` tidak dipakai saat deploy Netlify
- Template, asset statis, dan modul `systems` ikut dibundle lewat `included_files`
- Deploy function tetap bisa mengalami cold start pada request pertama
