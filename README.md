# Undangan Khawaritzmi & Mariani

Undangan publik: **https://kmweddinginvitation.site/**. Gunakan alamat ini pada editor tamu saat membuat tautan personal. Pengaturan FormSubmit menggunakan domain publik yang sama.

## Tautan khusus resepsi UNHAS

Gunakan **https://kmweddinginvitation.site/** sebagai alamat dasar di `tools/guests.html` untuk kedua versi.

- **Salin tautan** dan **Ekspor semua tautan** tetap menghasilkan undangan lengkap. Tautan lama tetap berlaku.
- Untuk tamu tertentu saja, klik **Salin khusus** di baris namanya. Tautan berbentuk `https://kmweddinginvitation.site/undangan/?guest=TOKEN`. Nama dan batas tamu memakai data yang sama. Tidak perlu mengubah CSV atau membangun ulang daftar untuk memilih versi.
- Pratinjau umum tersedia di **https://kmweddinginvitation.site/undangan/**. Versi ini hanya mengundang tamu ke resepsi UNHAS, tanpa Akad, Galeri, Hadiah, atau data rekening. Kalender dan konfirmasi kehadiran hanya memuat resepsi UNHAS. Navigasi tetap di versi yang sama. Alamat utama tetap publik dan bisa dibuka langsung oleh siapa pun.
- Pada undangan khusus, menu **Ucapan & Hadir** menampilkan nomor telepon dan formulir konfirmasi dalam satu halaman. Undangan lengkap tetap memiliki dua halaman terpisah.

Perbarui konten seperti biasa di `public/config.js` atau `public/index.html`. Pertahankan penanda `full:start` dan `full:end` di sekitar bagian yang hanya muncul di undangan lengkap. GitHub Actions, `BUKA-UNDANGAN.cmd`, dan `PERBARUI-TAMU.cmd` otomatis membuat versi kedua. Jika mengunggah folder secara manual, jalankan `python scripts/special.py` lebih dahulu. Folder hasil `public/undangan/` dibuat ulang secara otomatis.

Situs undangan berbahasa Indonesia, responsif, tanpa Node.js atau framework. Nama lengkap mempelai sudah dipasang:

- Khawaritzmi Abdallah Ahmad, S.Si., M.Eng.
- Mariani, S.Si., M.Si.

Tampilan menggunakan **dusty blue, biru muda, putih, dan emas**, dengan ilustrasi pasangan adat Bugis serta bingkai bunga asli dari pemilik. Nama panggilan mengikuti undangan cetak: **Khaiz & Ani**. Setiap bagian menampilkan bingkai dari empat arah, diikuti teks yang muncul bertahap. Animasi dinonaktifkan untuk pengunjung yang memilih reduced motion.

Detail resepsi mengikuti undangan cetak: **Minggu, 24 Januari 2027, pukul 11.00–14.00 WITA**, di **UNHAS Hotel & Convention**, Jl. Perintis Kemerdekaan Km 10, Kampus UNHAS Tamalanrea, Kota Makassar. Informasi orang tua, keluarga yang mengundang, dan Q.S. Ar-Rum: 21 sudah dimasukkan. Akad dan resepsi pertama berlangsung Sabtu, 23 Januari 2027 di Parang Labbua, Takalar. Acara dimulai pukul 10.30 WITA hingga selesai. Kalender Takalar hanya mencantumkan waktu mulai. Tamu memilih Takalar, UNHAS atau keduanya. Jika memilih keduanya, jumlah tamu berlaku untuk masing-masing acara.

## Coba sekarang

Di terminal pada folder proyek, jalankan:

```powershell
python scripts/preview.py
```

Browser membuka **http://localhost:8000/**. Jangan membuka `public/index.html` langsung sebagai `file://`: pemuatan undangan personal memerlukan server HTTP.

Gunakan **BUKA-UNDANGAN.cmd** atau `python scripts/preview.py` untuk menguji tombol Hadir secara lokal. Server preview ini meneruskan konfirmasi ke formulir publik yang sudah aktif, sehingga alamat localhost/port preview tidak memerlukan aktivasi tersendiri. Setelah memperbarui kode server preview, hentikan terminal lama dengan Ctrl+C, jalankan kembali, lalu muat ulang browser. Server HTTP statis generik tidak menyediakan penerusan ini. Untuk port lain, gunakan `python scripts/preview.py --port 8001`.

Untuk mengelola tamu, buka **tools/guests.html** dengan klik ganda, lalu pilih **data/guests.csv**. Ada tepat **800 tamu contoh**, masing-masing dengan token acak 128-bit yang berbeda. Editor dapat mencari, mengubah nama dan batas jumlah tamu, menambah tamu, menyalin tautan, dan mengekspor seluruh tautan.

## Fitur

- Nama penerima personal melalui `?guest=TOKEN`; tidak menampilkan daftar tamu lain.
- Nama lengkap mempelai dan orang tua, keluarga, resepsi, hitung mundur, peta, dan unduhan kalender `.ics`.
- Galeri opsional dengan tampilan foto besar dan dukungan keyboard. Disembunyikan saat daftar foto kosong.
- Wedding Gift menampilkan rekening BRI Mariani dan BNI Khawaritzmi Abdallah Ahmad dengan tombol salin.
- Nomor **082194905095** dengan tombol salin untuk mengirim ucapan dan konfirmasi melalui aplikasi pesan.
- Tombol **Hadir** mengirim konfirmasi di latar belakang melalui FormSubmit ke **abdallahkhawaritzmi@gmail.com**. Tamu tetap berada di undangan dan hanya melihat status konfirmasi.
- Tombol **Lihat lokasi acara** di masing-masing halaman membuka tautan Google Maps untuk Takalar atau UNHAS.
- Situs tetap statis di GitHub Pages tanpa database atau Supabase. Pengiriman notifikasi ditangani FormSubmit.
- Tema biru dan emas, font serta gambar lokal, bingkai animasi per bagian, navigasi aktif, dan dukungan reduced motion.
- Musik diputar berulang setelah tamu mengetuk **Buka undangan**. Tombol musik dapat menjeda dan melanjutkan pemutaran.
- Alur deployment GitHub Pages yang hanya mengunggah folder `public`.

## Ganti konten dan tema

Edit **public/config.js**. Tidak perlu mengubah HTML atau JavaScript aplikasi:

| Pengaturan | Fungsi |
| --- | --- |
| `theme` | `dusty-blue`; palet diatur melalui variabel dalam `styles.css` |
| `couple` | Nama pendek dan nama lengkap |
| `date`, `endDate` | Awal dan akhir resepsi: `2027-01-24T11:00:00+08:00` dan `2027-01-24T14:00:00+08:00` |
| `timeZone`, `timeZoneLabel` | Zona tampilan, misalnya `Asia/Jakarta`, `WIB` |
| `events` | Jam, nama tempat, alamat, dan URL Google Maps tiap acara |
| `heroPhoto`, `frameImage` | Ilustrasi pasangan dan bingkai bunga PNG transparan |
| `gallery` | Daftar foto sesuai urutan tampilan. Gunakan `wide: true` untuk foto mendatar atau `compact: true` untuk potret kecil di sisi foto tengah. Kosongkan daftar untuk menyembunyikan galeri |
| `families` | Keluarga yang mengundang dan turut mengundang |
| `photosAreSamples` | `false` sesudah memasukkan foto asli |
| `bankAccounts` | Nomor rekening BRI dan BNI disimpan sebagai teks agar nol di depan tetap ada |
| `attendance.email` | Alamat penerima notifikasi kehadiran melalui FormSubmit; perlu diaktifkan sebelum dibagikan |
| `attendance.formUrl` | Alamat publik undangan untuk mengidentifikasi satu formulir yang sama dari preview dan tautan tamu personal |
| akad | Tanggal akad, nama acara, alamat dan tautan peta Takalar |
| `music` | Simpan MP3 di `public/assets/music/` dan isi jalur relatif seperti `assets/music/lagu.mp3`. Kosongkan untuk menonaktifkan musik. |
| `sample` | `false` untuk detail acara asli |
| `contact.phone` | Nomor telepon tujuan ucapan, sebagai teks |

Taruh foto Anda di **public/assets/gallery2/** lalu isi `gallery` di `config.js` bila ingin mengaktifkan galeri. Aset utama saat ini adalah `couple-watercolor.png` dan `floral-frame-blue.png`, disalin dari gambar yang diberikan pemilik. Jangan memakai `/assets/...` dengan garis miring di awal, agar tetap berfungsi pada alamat proyek GitHub Pages seperti `/wedding/`.

Warna, ukuran, dan tata letak lebih lanjut ada di **public/styles.css**. Semua warna utama memakai variabel CSS di bagian atas.

Layout HP mengikuti lebar dan tinggi viewport, dengan acuan desain **9:19,5 (1080 × 2340)** dan **9:20 (1080 × 2400)**. Ukuran piksel tersebut bukan ukuran halaman yang dikunci: pada kepadatan layar 3×, ukurannya setara dengan viewport CSS 360 × 780 atau 360 × 800. Sampul, ilustrasi, dan jarak menyesuaikan ruang layar; bagian panjang tetap dapat digulir. Area aman untuk notch dan indikator Home ikut diperhitungkan.

Seluruh halaman isi juga menggunakan ukuran teks, jarak, dan ornamen yang menyesuaikan viewport. Dengan konten saat ini, setiap halaman muat dalam satu layar HP pada ukuran uji 360 × 780 hingga 430 × 932, di atas navigasi bawah. Daftar **Turut Mengundang** dan formulir **Konfirmasi Kehadiran** memiliki halaman serta tombol navigasi tersendiri; kartu rekening disusun vertikal pada HP. Jika daftar keluarga, galeri, atau teks ditambah, atau layar lebih pendek, halaman tetap dapat memanjang dan digulir tanpa memotong isi.

## Ganti Nama Tamu dan bagikan tautan

1. Buka `tools/guests.html`, impor `data/guests.csv`.
2. Ubah nama dan `max_party` (1–10). Token jangan diganti jika tautan sudah dibagikan. Daftar juga bisa diedit di spreadsheet; pertahankan format token sebagai teks.
3. Unduh daftar, lalu simpan sebagai `data/guests.csv` menggantikan berkas sebelumnya.
4. Klik dua kali **PERBARUI-TAMU.cmd** atau jalankan `python scripts/build.py` untuk memperbarui undangan. Setiap tamu akan mendapat berkas undangan sendiri di `public/invitations/`.
5. Unggah ulang `public/`, masukkan alamat situs pada editor tamu, dan ekspor atau salin tautannya.

Untuk menghapus tamu, hapus barisnya di CSV dan bangun ulang. Build mengganti JSON undangan yang dihasilkan sebelumnya. Jangan mengganti token setelah tautan dibagikan.

Mengedit **Nama tamu** saat mengisi formulir hanya mengubah nama pada konfirmasi. Untuk memperbarui nama di sampul, gunakan editor tamu dan pertahankan token yang sama agar tautan lama tetap berlaku.

`python scripts/build.py --generate` hanya untuk menghasilkan daftar contoh pertama kali dan menolak menimpa daftar yang sudah ada.

**Privasi:** nama dalam JSON undangan yang dipublikasikan bukan data rahasia. Berkas repositori publik dapat dilihat siapa saja, dan tautan personal dapat diteruskan. Jangan masukkan alamat rumah atau data sensitif dalam daftar tamu. CSV sumber tetap lokal; hanya JSON hasil build yang diperlukan situs.

## Ucapan dan konfirmasi

Jika FormSubmit meminta aktivasi, pemilik perlu membuka email **Activate Form** untuk domain undangan. Saat pengiriman gagal, tamu bisa memilih **Konfirmasi lewat WhatsApp**. Pesan berisi nama, jumlah tamu dan detail acara yang dipilih. Tamu tetap perlu menekan Kirim di WhatsApp. Membuka WhatsApp tidak menandai formulir sebagai berhasil.

Tamu dapat menyalin nomor **082194905095**, lalu mengirim pesan melalui aplikasi pesan mereka dengan menyertakan nama. Nomor yang sama tersedia di halaman Wedding Gift untuk konfirmasi transfer.

Tombol **Hadir** mengirim nama, jumlah tamu, status Hadir, detail acara, dan waktu konfirmasi melalui permintaan HTTPS ke FormSubmit. FormSubmit meneruskan notifikasi ke **abdallahkhawaritzmi@gmail.com**. Untuk undangan personal, nama otomatis terisi sesuai sampul dan bisa diedit tanpa mengubah sampul, dan pilihan jumlah tamu mengikuti batas undangannya. Untuk tautan umum, tamu mengisi nama terlebih dahulu. Tidak ada aplikasi email, draf, ataupun tautan email yang ditampilkan kepada tamu.

Selama mengirim, tombol dinonaktifkan untuk mencegah kiriman ganda. Pesan berhasil hanya muncul setelah layanan menerima permintaan dengan respons sukses; penolakan, respons aktivasi, gangguan jaringan, dan batas waktu menampilkan pesan gagal yang dapat dicoba kembali. Konfirmasi yang berhasil disimpan di browser agar memuat ulang undangan tidak mengirim ulang secara tidak sengaja. Penyimpanan browser bukan database tamu dan tidak mencegah kiriman ulang dari perangkat lain. Keberhasilan respons layanan tidak membuktikan email sudah masuk Inbox.

**Aktivasi pemilik sebelum dibagikan:** pengiriman pertama memicu pesan aktivasi dari FormSubmit. Buka Inbox/Spam **abdallahkhawaritzmi@gmail.com**, lalu klik **Activate Form**. Setelah itu, kirim konfirmasi uji dan pastikan notifikasinya masuk. Lihat [panduan FormSubmit](https://formsubmit.co/) dan [dokumentasi AJAX](https://formsubmit.co/ajax-documentation). `attendance.formUrl` mengidentifikasi formulir tanpa menyertakan token tamu dan mengikuti [rekomendasi `_url` FormSubmit](https://formsubmit.co/help).

GitHub Pages tetap tidak memerlukan database, server aplikasi, atau API key. Notifikasi memerlukan koneksi internet ke FormSubmit dan alamat penerima yang sudah aktif. Peta memerlukan akses internet ke Google Maps.

Di GitHub Pages, permintaan dikirim langsung ke FormSubmit dengan alamat halaman tanpa parameter tamu sebagai referrer; ini diperlukan oleh FormSubmit dan tidak menyertakan token personal. Di server preview bawaan, hanya halaman lokal yang mendapat endpoint `/api/attendance`. Endpoint itu dibatasi ke origin localhost yang sama dan meneruskan hanya field kehadiran yang diizinkan, ke penerima serta URL formulir dari `config.js`. Kode server preview tidak ikut dipublikasikan ke GitHub Pages.

Nomor dapat diubah pada `contact.phone` di `public/config.js`. `backend/schema.sql` dan `scripts/test_database.cjs` adalah berkas backend lama yang tidak digunakan dalam versi GitHub-only ini. Build tidak lagi menghasilkan SQL seed dan tidak memakai opsi `--live`.

## Hosting gratis di GitHub Pages

1. Buat repositori GitHub. Paket GitHub Free mendukung Pages untuk repositori publik.
2. Unggah folder **public/** serta berkas **scripts/special.py** dan **.github/workflows/pages.yml**, dengan struktur folder tetap sama. Jangan mengunggah `data`, `.tools`, atau hasil pengujian. Jika memakai Git, `.gitignore` sudah membantu mengecualikannya.
3. Gunakan branch **main**. Buka **Settings → Pages → Build and deployment → Source: GitHub Actions**.
4. Jalankan workflow **Deploy wedding invitation**, atau push perubahan ke `main`.
5. Setelah berhasil, alamatnya biasanya `https://USERNAME.github.io/REPOSITORY/`. Masukkan alamat itu ke editor tamu untuk mengekspor tautan yang benar.

Workflow hanya menerbitkan `public/`; tidak menjalankan build tamu. Selalu jalankan build lokal setelah perubahan CSV sebelum mengunggah.

## Pemeriksaan sebelum membagikan

- Periksa kembali tanggal, jam, lokasi, nama keluarga, dan tautan peta terhadap undangan cetak.
- Tambahkan foto milik Anda pada `gallery` jika diperlukan.
- Periksa nomor rekening dan nama pemiliknya.
- Ganti nama contoh, bangun ulang JSON, dan ekspor tautan personal dari editor.
- Uji satu undangan personal, satu tautan salah, tombol salin nomor telepon dan rekening, kalender, serta galeri pada ponsel.
- Nomor kontak dan semua detail acara harus benar sebelum tautan dibagikan.
- Aktifkan FormSubmit, uji tombol Hadir pada ponsel, dan pastikan notifikasi diterima. Pengujian browser lokal menggunakan respons layanan tiruan, menguji sukses/gagal dan kiriman ganda tanpa mengirim data tamu sungguhan.

## Pengujian pengembang

`scripts/test_site.py` menguji undangan personal, tombol salin, galeri, kalender, tampilan ponsel, path GitHub Pages, dan editor tamu memakai Python Playwright dan Chrome lokal. Dependensi pengujian tidak diperlukan oleh situs. Screenshot disimpan di `test-results/` dan tidak dipublikasikan.

```powershell
python -m pip install --target .tools -r scripts/requirements-test.txt
python scripts/test_site.py
python scripts/test_preview.py
```

Pengujian preview menggunakan layanan email tiruan untuk memverifikasi origin, validasi, penerima, URL formulir, serta penanganan kegagalan. Pengujian ini tidak mengirim email sungguhan.

## Referensi dan aset

- [GitHub Pages: hosting situs statis](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)
- Ilustrasi pasangan biru-emas dan bingkai bunga biru: gambar yang diberikan pemilik, disimpan lokal tanpa perubahan.
- Foto dekorasi lama, tidak ditampilkan pada undangan saat ini: [sumber gambar 1](https://images.unsplash.com/photo-1519741497674-611481863552), [sumber gambar 2](https://images.unsplash.com/photo-1519225421980-715cb0215aed), [sumber gambar 3](https://images.unsplash.com/photo-1523438885200-e635ba2c371e). Mengikuti [lisensi Unsplash](https://unsplash.com/license).
- Font: Cormorant Garamond dan DM Sans, disertakan lokal beserta lisensi OFL di `public/assets/fonts/`.
- Logo Bank BNI: [Wikimedia Commons, karya Bank Negara Indonesia](https://commons.wikimedia.org/wiki/File:Bank_Negara_Indonesia_logo_(2004).svg), disimpan lokal sebagai `assets/bni-logo.svg`.
- Ornamen botanical dan monogram berupa SVG lokal yang bisa diedit.
