# Memilih ikon yang cocok

Gunakan ikon untuk membantu mengenali aksi, objek, atau status. Tentukan keluarga ikon bersama arah visual dan stack proyek. Rekomendasi kecocokan berikut adalah penilaian editorial, bukan klaim bahwa satu library selalu terbaik.

| Keluarga | Arah yang disarankan | Dukungan yang diamati pada sumber resmi | Lisensi yang tercantum |
|---|---|---|---|
| [Lucide](https://lucide.dev/guide/) | Produk bersih, SaaS, kasir, utilitas, garis sederhana | SVG dan paket untuk beberapa framework; mendukung penyesuaian stroke/ukuran | ISC |
| [Phosphor](https://github.com/phosphor-icons/react) | Produk ramah, edukasi, aplikasi consumer, variasi duotone | Pilihan thin, light, regular, bold, fill, duotone; paket React dan port platform lain | MIT |
| [Tabler Icons](https://tabler.io/icons) | Dashboard, aplikasi operasional, katalog simbol yang luas | Outline/filled, grid 24, stroke yang dapat disesuaikan; SVG dan React | MIT untuk sumber ikon |
| [Heroicons](https://heroicons.com/) | Produk yang selaras dengan ekosistem Tailwind, kontrol sederhana | SVG, library React dan Vue | MIT |
| [Radix Icons](https://www.radix-ui.com/icons) | Toolbar dan kontrol web kecil/padat | Desain pada grid 15×15; komponen React individual | MIT |
| [Material Symbols](https://developers.google.com/fonts/docs/material_symbols) | Produk dengan bahasa Material dan kebutuhan state fill | Variabel fill, weight, grade, optical size; format web dan platform | Apache 2.0 |

Mulai dengan Lucide untuk UI garis yang netral jika proyek belum mempunyai keluarga ikon. Pilih Phosphor bila perubahan weight/duotone mendukung karakter. Pilih Tabler bila cakupan ikon domain lebih cocok. Pertahankan Heroicons, Material, Cupertino, atau keluarga lain yang sudah dipakai secara konsisten apabila memenuhi kebutuhan. Untuk Flutter, periksa paket dan widget yang kompatibel dengan versi proyek; jangan mengasumsikan paket web dapat langsung diimpor.

## Aturan sistem ikon

1. Pilih satu keluarga utama untuk kontrol UI. Pisahkan logo merek atau ilustrasi yang memang memiliki peran lain.
2. Tetapkan ukuran, weight/stroke, alignment optis, warna semantik, serta perlakuan selected dalam token atau konfigurasi bersama. Jangan menyamakan nilai stroke antar-library secara membabi buta.
3. Gunakan ukuran kanvas yang tepat dan periksa di ukuran tampilan sebenarnya. Hindari memperbesar ikon kecil tanpa menilai ketebalan visualnya.
4. Gunakan label untuk aksi yang ambigu. Ikon dekoratif tidak perlu membacakan informasi yang sama dua kali; kontrol tanpa teks harus punya accessible name.
5. Jangan memakai emoji sebagai pengganti ikon tombol, status, atau navigasi. Emoji tetap bisa menjadi isi atau unsur ekspresif jika brief memerlukannya.
6. Gunakan named import atau mekanisme paket yang memuat ikon yang dibutuhkan. Jangan memasukkan seluruh katalog hanya untuk beberapa ikon. Periksa petunjuk bundler dan SSR sesuai versi.
7. Jangan mengambil bentuk logo merek dari ikon generik. Gunakan aset resmi dan aturan brand ketika logo memang dibutuhkan.

## Registry yang dapat dipakai ulang

Jika proyek memerlukan pemetaan ikon berdasarkan data, gunakan registry kecil untuk makna seperti `search`, `cart`, `receipt`, `settings`, `warning`, dan `success`. Jadikan nama tersebut milik domain aplikasi; petakan ke komponen library yang benar-benar tersedia. Jangan mengarang export library. Tetapkan fallback yang tidak mengubah makna status penting.

Komponen IconButton bertanggung jawab atas label, area interaksi, fokus, disabled, loading, dan tooltip bila berguna. Komponen ikon mengurus bentuk. Jangan meletakkan handler klik pada SVG tanpa semantik kontrol yang benar.

Sumber resmi diperiksa 7 Desember 2026. Jumlah ikon, nama export, paket, dan API dapat berubah; periksa dokumentasi terkini ketika mengimplementasikan. Lisensi paket perlu diperiksa kembali untuk aset yang akhirnya dipakai; katalog Pinterest tidak memberikan lisensi atas bentuk yang ditampilkan.
