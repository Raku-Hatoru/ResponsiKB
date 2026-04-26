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
