# Anti-slop UI: keputusan yang dapat dijelaskan

Gunakan panduan ini saat membuat atau memoles antarmuka. Nilai kecocokan terhadap isi dan pekerjaan pengguna. Gaya tertentu tidak otomatis buruk; efek yang tidak punya peran dan keputusan yang tidak konsisten perlu diperbaiki.

## Tetapkan identitas sebelum menghias

Tuliskan satu tujuan layar, prioritas informasi, karakter brand, dan alasan arah visual. Pilih sedikit referensi dengan peran berbeda: struktur, tipografi, gambar, atau keadaan komponen. Ubah pengamatan menjadi aturan proyek yang dapat diterapkan berulang. Jangan menyimpulkan "premium" hanya dari warna gelap, serif, atau ruang kosong.

## Gejala, pemeriksaan, dan perbaikan

| Gejala | Yang diperiksa | Perbaikan |
|---|---|---|
| Setiap bagian berupa tiga kartu identik | Apakah isi memang sebanding dan perlu dipindai berdampingan? | Pilih tabel, daftar, timeline, pasangan teks-foto, atau area kerja sesuai hubungan isi |
| Hero besar tidak menjelaskan produk | Apakah orang dapat mengetahui produk, manfaat, dan langkah berikutnya? | Gunakan headline spesifik, bukti nyata, dan contoh produk yang relevan |
| Gradient, glow, blur, atau objek 3D tersebar | Apakah efek memandu fokus atau membangun karakter yang dipilih? | Pertahankan elemen yang punya peran; sederhanakan sisanya |
| Semua sudut bulat dan semua bidang berbayang | Apakah permukaan berbeda membutuhkan pemisahan? | Tetapkan token radius dan elevation berdasarkan jenis komponen |
| Semua judul sama besar atau semuanya display | Apakah tingkat kepentingan jelas? | Buat hierarki isi, lalu pilih skala dan peran tipografi |
| Eyebrow, badge, divider, ikon, dan panah menumpuk | Apakah setiap unsur menambah informasi? | Hapus elemen yang mengulang label atau hanya mengisi ruang |
| Logo pelanggan, statistik, rating, testimoni dibuat-buat | Apakah ada sumber atau data dari pengguna? | Pakai materi nyata atau placeholder yang jelas; jangan menyajikan bukti palsu |
| Foto stok tidak terkait produk | Apakah gambar menjelaskan atau memperkuat pesan? | Gunakan materi produk, ilustrasi yang relevan, atau komposisi tipografi yang cukup kuat |
| Emoji menjadi ikon kontrol | Apakah bentuk dan maknanya konsisten lintas perangkat? | Gunakan satu keluarga ikon UI dan label tindakan yang tepat |
| Tombol ada tetapi tidak melakukan apa pun | Apakah perilaku sesuai keluaran yang dijanjikan? | Implementasikan aksi/keadaan, atau tandai batas prototype dengan jelas |
| Desktop hanya ditumpuk pada mobile | Apakah urutan dan tindakan tetap masuk akal? | Susun kembali navigasi, kepadatan, dan prioritas pada ukuran sempit |
| Animasi muncul pada semua unsur | Apakah gerak menjelaskan perubahan atau hubungan? | Prioritaskan feedback dan transisi yang membantu; hormati pengurangan gerak |
| Setiap layar memakai gaya tombol berbeda | Apakah komponen bersama digunakan? | Perbaiki satu primitive dan variannya, lalu gunakan pada seluruh layar |
| Dashboard cantik tetapi data tidak masuk akal | Apakah unit, format, skala, dan hubungan angka valid? | Gunakan data proyek atau contoh yang ditandai; pilih chart sesuai pesan |
| Input hanya terlihat rapi saat kosong | Apakah label, validasi, panjang isi, dan keyboard bekerja? | Periksa isi nyata, error, disabled, loading, dan penyelesaian tugas |

## Aturan karakter yang fleksibel

- Jangan otomatis memilih warna ungu/biru, bento grid, glass blur, font yang sama, atau headline generik pada setiap proyek.
- Jangan otomatis melarang pilihan tersebut. Tunjukkan alasan bila dipakai dan lihat hasilnya pada konten nyata.
- Beri satu keputusan dominan ruang untuk bekerja. Untuk maximalist, tentukan aturan pengulangan, kontras, dan jalur baca agar kepadatan tetap disengaja.
- Gunakan spacing sebagai hubungan antarisi. Jangan menambah whitespace untuk menyembunyikan isi yang belum disusun.
- Jangan menyalin layar referensi secara utuh. Gunakan susunan dan aset yang sesuai dengan produk pengguna.
- Perlakukan perubahan gaya sebagai bagian sistem: typography, radius, shadow, warna, foto, serta ikon harus mendukung arah yang sama.

## Pemeriksaan sebelum menyerahkan UI

Periksa hasil yang dirender, bukan hanya kode atau deskripsi. Periksa satu layar utama dan keadaan yang paling berisiko: isi panjang, data kosong, error, dialog, menu, checkout, atau form. Pastikan aksi utama, teks, fokus, dan urutan baca tetap jelas pada ukuran yang dituju.

Laporkan masalah konkret dengan lokasi dan perubahan yang dilakukan. Jangan menyatakan "bebas slop" sebagai hasil objektif atau memberi skor estetika seolah-olah hasil ukur. Sebutkan keputusan yang membuat desain spesifik bagi proyek dan batas pengujian yang tersisa.
