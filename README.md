# AI Car Evolution

Simulasi mobil 2D yang belajar mengikuti sirkuit menggunakan neural network kecil dan genetic algorithm. Dibangun dengan Python, Pygame, dan NumPy.

## Instalasi

Gunakan Python 3.10 atau lebih baru. Dari folder proyek:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Jika PowerShell memblokir aktivasi, jalankan perintah Python dan pip melalui `.venv\Scripts\python.exe` tanpa aktivasi.

## Kontrol

- `1` / `2` / `3` / `4`: kecepatan simulasi 1x / 5x / 10x / 50x.
- `T`: pindah sirkuit.
- `S`: simpan otak mobil dengan fitness tertinggi ke `best_brain.json`.
- `L`: muat otak tersimpan ke seluruh populasi. Berkas tidak valid ditolak tanpa mengganti bobot.
- Tutup jendela: keluar.

## Cara kerja

Setiap mobil punya 7 sensor jarak dan neural network 7–12–12–1, dengan bobot awal berskala dan bias nol agar jaringan lebih stabil saat awal latihan. Output jaringan mengatur sudut kemudi. Mobil mati saat sensor mendeteksi dinding atau keluar dari area simulasi. Fitness bertambah selama mobil bertahan, mendapat bonus kecil untuk ruang di depan, dan penalti untuk kemudi berlebihan. Setiap generasi mempertahankan 10% otak teratas dan mengisi sisanya melalui seleksi berbobot fitness, crossover, dan mutasi.

Model tersimpan kompatibel dengan bobot lama yang punya keenam matriks jaringan yang bentuknya sesuai. Metadata generasi lama tetap didukung.

## Berkas

- `main.py`: loop simulasi dan kontrol.
- `car.py`: sensor, tabrakan, gerak, dan fitness.
- `nn.py`: neural network dan penyimpanan/pemuatan bobot.
- `genetic.py`: seleksi, elitism, crossover, dan mutasi.
- `tracks.py`, `track*.png`: konfigurasi dan gambar sirkuit.
- `best_brain.json`: checkpoint model contoh.

## Catatan

- Jalankan program dari folder repo agar gambar track dan mobil ditemukan.
- Penanda warna dinding harus cocok dengan gambar track; aturan saat ini masih berbasis ambang warna.
- `HEADLESS` di `main.py` disetel `False` secara default. Mode headless belum menjadi runner pelatihan mandiri.
- Evaluasi dan angka fitness bersifat heuristik, bukan bukti bahwa mobil berhasil menyelesaikan satu putaran.
