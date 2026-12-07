# Menggunakan dan memperbarui koleksi

## Telusuri sebelum menambah

Jalankan perintah dari direktori skill yang telah ditemukan. Nama folder dapat berubah setelah pemasangan; jangan menyimpan path mesin sebagai aturan tetap.

```bash
python3 scripts/catalog.py stats
python3 scripts/catalog.py search "kasir mobile" --category mobile-ecommerce --limit 6
python3 scripts/catalog.py search "typography" --reviewed
python3 scripts/catalog.py show ID_YANG_DITEMUKAN
python3 scripts/catalog.py contact-sheet --ids ID_1,ID_2 --output /path/to/review.jpg
```

Ganti placeholder dengan ID yang benar dan lokasi output sementara. Contact sheet membantu memilih; buka file gambar lokal individual sebelum membuat klaim detail. Pencarian tanpa hasil berarti tidak ada kecocokan, bukan izin mengarang referensi. Perluas istilah atau jelaskan keterbatasan koleksi.

## Tambahkan hanya sesuai permintaan

Perbarui koleksi ketika pengguna meminta penambahan atau penyegaran. Penggunaan referensi untuk desain biasa tidak otomatis memperbarui katalog. Jangan membuat jadwal pengumpulan. Temukan pin publik melalui pencarian, lalu simpan URL yang benar-benar teramati; jangan menebak ID pin atau merekonstruksi path gambar beresolusi tinggi.

Siapkan JSON berbentuk daftar objek dengan field berikut:

| Field | Isi |
|---|---|
| `id` | ID stabil, huruf kecil, angka, dan tanda hubung; unik dalam katalog |
| `category_slug` | Salah satu slug taksonomi |
| `title` | Judul sumber atau judul editorial yang ditandai |
| `pinterest_url` | URL HTTPS pin yang ditemukan |
| `image_url` | URL `i.pinimg.com` teramati; boleh kosong bila belum ada |
| `linked_source_url` | Tautan keluar yang diamati pada Pin; belum tentu sumber asli |
| `original_source_url`, `creator` | Sumber asli dan pembuat yang telah diverifikasi; `null` bila belum diketahui |
| `search_query`, `evidence`, `tags`, `notes` | Cara penemuan, jenis bukti, topik, serta keterbatasan |

Pertahankan ID saat memperbarui item yang sama. Catat halaman penemuan dan asal metadata; jangan mengganti pinner menjadi kreator. Tautan keluar hanya petunjuk sumber sampai halaman terkait diperiksa.

```bash
python3 scripts/collect.py --input /path/to/candidates.json --workers 4
python3 scripts/catalog.py check
```

Collector menambahkan ID baru; ID yang sudah ada dilewati. Gunakan `--refresh` hanya untuk penyegaran yang diminta. `--skip-pin-metadata` memakai URL gambar yang sudah diketahui; jangan gunakan untuk melewati penolakan akses. Hormati halaman masuk, CAPTCHA, atau pembatasan; jangan mengganti akun, proxy, atau endpoint untuk menghindarinya.

Collector mencatat hasil unduh, path lokal, dimensi, hash, dan kegagalan. Berhasil mengunduh tidak berarti sudah meninjau. HTTP 200 pun tidak cukup membuktikan metadata pin tersedia. Tinjau kesesuaian gambar dengan pin dan sumber; catat perbedaan thumbnail lama. Periksa `duplicate_of` dan hash sebelum menghitung gambar unik; jangan menghapus asal yang masih berguna.

Collector serta pembuat contact sheet membutuhkan Python 3 dan Pillow. Pencarian, statistik, dan pemeriksaan format umum memakai standard library. Jika Python utama tidak memiliki Pillow, periksa runtime Python yang disediakan lingkungan sebelum mengubah dependensi. Jangan menyimpan path runtime mesin tertentu di katalog.

## Catat hasil inspeksi

Setelah benar-benar membuka gambar, isi `visual_review` dengan `status: reviewed`, `observations`, dan `transfer_principle`. Tambahkan waktu serta cara inspeksi bila berguna. Nyatakan cakupan: komposisi, detail, atau media bergerak. Biarkan item yang belum dibuka berstatus `not_reviewed`. Simpan `license_status: unknown` dan `usage: visual_reference_only` selama izin belum terbukti; kreator tetap `null` bila tidak diketahui.

Simpan anotasi sebagai JSON berisi pemetaan ID ke visual_review, visual_tags, style_tags, serta koreksi judul/kategori bila perlu. Terapkan dengan `python3 scripts/annotate.py /path/to/reviews.json` setelah pengunduhan selesai. Script memeriksa ID, kategori, gaya, serta bentuk catatan; ia tidak membuktikan bahwa gambar telah dilihat. Jangan memberi status reviewed sebelum inspeksi nyata.

Bedakan reference_scope atau reference_kind untuk mockup layar, moodboard, poster, konsep ilustratif, thumbnail video, dan frame transisi. Referensi konsep/thumbnail dapat membantu karakter visual, tetapi jangan menjadikannya bukti struktur UI yang berfungsi. Set `curation_status: rejected` untuk kandidat yang tidak layak digunakan; script rekomendasi melewatinya.

Gunakan `catalog.py check` untuk integritas berkas dan `stats` untuk angka terakhir. Keduanya tidak menilai mutu desain, atribusi, atau kebenaran klaim visual. Untuk penelusuran offline, `catalog.py gallery --output /path/to/gallery.html` menghasilkan galeri dengan gambar tertanam; buat hanya ketika hasil tersebut dibutuhkan.

Distribusikan galeri dengan `gallery --image-mode remote --output assets/gallery.html`. Mode remote memakai URL gambar; mode relative dan embedded membutuhkan cache lokal. Jangan commit folder cache; jalankan pemeriksaan metadata, lalu `check --require-local` hanya untuk snapshot offline lengkap. Galeri mendukung filter kategori dan gaya yang telah ditinjau, serta menampilkan batas inspeksi.

Catat gaya teramati pada `style_tags` memakai profil yang tersedia di style-profiles.json. Biarkan style_candidate sebagai niat pencarian. `source_ref` dari pencarian lama hanya jejak penemuan; gunakan URL sumber dan buka kembali melalui alat yang tersedia jika memerlukan kutipan dalam percakapan baru.
