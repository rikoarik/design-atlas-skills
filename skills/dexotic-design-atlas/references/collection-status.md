# Status koleksi

Snapshot pengumpulan dan peninjauan: **7 Desember 2026**.

Koleksi berisi **337 referensi gambar unik** (74,097,409 byte, sekitar 74.1 MB), **20 kategori**, **32 profil gaya**, dan **22 profil proyek**. Seluruh gambar sudah diunduh dan ditinjau secara visual. Tidak ada ID Pin atau hash SHA-256 gambar yang berulang; pemeriksaan kemiripan dHash pada koleksi ini juga tidak menemukan pasangan dekat dengan jarak ≤3 dan rasio gambar serupa.

Format sumber yang disimpan: 283 JPEG, 50 PNG, 3 WEBP, dan 1 GIF. Berkas gambar mempertahankan byte yang diunduh. Galeri dan contact sheet adalah indeks tampilan; bukan karya referensi tambahan.

## Cakupan kategori

| Kategori | Jumlah |
|---|---:|
| Render, arahan visual / 3D, CGI art direction | 20 |
| Arsitektur, lanskap / architecture, landscape | 10 |
| Identitas merek / branding, visual identity | 15 |
| Dasbor, panel operasi / dashboard, SaaS | 11 |
| Visualisasi data, infografis / data visualization | 2 |
| Komponen, kondisi kontrol / components, states | 22 |
| Buku, majalah, tata letak / editorial layout | 11 |
| Busana, tekstil, pola / fashion, textile, pattern | 18 |
| Ilustrasi, ikon / illustration, icons | 19 |
| Desain produk fisik / industrial product design | 17 |
| Interior, toko, pameran / interior, retail, exhibition | 21 |
| Alur aplikasi, pengenalan / mobile flows, onboarding | 15 |
| Belanja dan pemesanan / mobile shopping, ordering | 7 |
| Keuangan, perjalanan, utilitas / fintech, utility | 17 |
| Grafis bergerak, teks kinetik / motion, kinetic type | 13 |
| Kemasan, label / packaging, label design | 15 |
| Kampanye dan konten sosial / social campaign | 17 |
| Tipografi, poster / typography, posters | 42 |
| Toko web, katalog produk / ecommerce website | 5 |
| Situs, halaman utama, portofolio / website, landing, portfolio | 40 |

## Cakupan gaya yang telah ditinjau

Tag menunjukkan ciri visual yang terlihat dan penilaian editorial untuk pemilihan referensi. Tag bukan verifikasi sejarah karya, asal budaya, atau identitas kreator. Satu gambar dapat memiliki beberapa tag, sehingga jumlah di bawah tidak dijumlahkan menjadi 337.

| Profil gaya | Gambar bertag |
|---|---:|
| Minimal / restrained (`minimal`) | 88 |
| Editorial (`editorial`) | 39 |
| Swiss / grid (`swiss-grid`) | 8 |
| Typography-led (`typography-led`) | 71 |
| Brutalist (`brutalist`) | 6 |
| Neo-brutalist (`neo-brutalist`) | 2 |
| Luxury / refined (`luxury-refined`) | 21 |
| Playful (`playful`) | 74 |
| Maximalist (`maximalist`) | 15 |
| Retro / vintage (`retro-vintage`) | 29 |
| Y2K (`y2k`) | 11 |
| Futuristic / cyber (`futuristic-cyber`) | 7 |
| Glassmorphism (`glassmorphism`) | 3 |
| Neumorphism (`neumorphism`) | 6 |
| Skeuomorphic (`skeuomorphic`) | 3 |
| Organic / tactile (`organic-tactile`) | 29 |
| Flat illustration (`flat-illustration`) | 23 |
| Isometric (`isometric`) | 3 |
| 3D / clay (`3d-clay`) | 16 |
| Geometric / Bauhaus-inspired (`geometric-bauhaus`) | 32 |
| Collage / grunge (`collage-grunge`) | 12 |
| Monochrome (`monochrome`) | 36 |
| Gradient / mesh (`gradient-mesh`) | 9 |
| Art Deco-inspired (`art-deco`) | 5 |
| Art Nouveau-inspired (`art-nouveau`) | 8 |
| Japandi / restrained natural (`japandi`) | 4 |
| Industrial (`industrial`) | 2 |
| Dense / functional (`dense-functional`) | 22 |
| Dark UI (`dark-ui`) | 13 |
| Hand-drawn (`hand-drawn`) | 17 |
| Floral / botanical (`floral-botanical`) | 29 |
| Traditional-pattern cues (`traditional-pattern`) | 5 |

## Bukti dan batas pemakaian

- Semua 337 entri memiliki URL gambar dan metadata hash historis, URL Pin penemuan, catatan pengamatan, prinsip adaptasi, dan batas inspeksi. Pemeriksaan berkas mencakup keberadaan, format, ukuran, dimensi, dan hash.
- Peninjauan komposisi terutama memakai contact sheet; detail kecil harus dibuka pada ukuran memadai ketika dipakai dalam proyek. Catatan spesifik berada pada `visual_review` setiap entri.
- Fetch halaman Pin berhasil pada 96 entri; 11 entri mengalami kegagalan atau metadata tidak lengkap. Sebanyak 230 entri tambahan memakai pasangan URL Pin dan URL gambar yang diamati saat penemuan tanpa meminta ulang metadata halaman Pin. Ini bukan bukti bahwa seluruh halaman Pin masih dapat dibuka sekarang.
- Kreator, sumber asli, dan hak produksi belum terverifikasi pada koleksi ini. Tautan keluar Pin disimpan terpisah dan tidak dianggap otomatis sebagai atribusi. Gunakan karya sebagai referensi visual; tentukan hak aset yang akan dipakai dalam hasil akhir secara terpisah.
- Rujukan motion umumnya berupa gambar diam. GIF `ext-005` memiliki 25 frame, tetapi peninjauan visual hanya mencakup frame pertama. Durasi, easing, audio, kesinambungan loop, dan alur interaksi belum diuji.
- Beberapa entri berupa mockup, thumbnail video, frame transisi, kumpulan antarmuka, atau ilustrasi konsep. Penanda scope/kind/quality serta batas inspeksi mencegahnya dianggap sebagai bukti antarmuka produksi.
- Seluruh 32 profil gaya memiliki contoh, tetapi cakupan tidak merata dan tidak setiap kombinasi gaya × proyek tersedia. Visualisasi data, industrial, neo-brutalist, isometric, dan beberapa kategori gaya lain masih memiliki sedikit contoh. Tambahkan referensi terarah jika brief membutuhkannya.
- Koleksi ini merupakan snapshot kurasi yang dapat diperluas; bukan inventaris seluruh Pinterest atau seluruh gaya desain.

## Menggunakan koleksi

Mulai dari `scripts/recommend.py` dengan jenis proyek, brief, dan gaya eksplisit bila ada. Buka gambar terpilih, sesuaikan prinsipnya dengan isi proyek, lalu gunakan panduan anti-slop, komponen reusable, dan ikon. `assets/gallery.html` menyediakan filter kategori, gaya, dan kata kunci dengan gambar online lazy-loaded. Gambar tidak ikut instalasi; `assets/images/` hanya cache opsional.

Jumlah aktual setelah pembaruan berikutnya dapat diperiksa dengan `python3 scripts/catalog.py stats`. Jalankan `python3 scripts/catalog.py check` setelah perubahan berkas atau metadata.

## Online expansion

The separate `online-gallery.json` adds 33 design works and 45 motion resources, including 14 inspected source thumbnails. This is not a change to the 337 checksum-backed references or a claim of 78 additional downloaded images. See [online-gallery.md](online-gallery.md).
