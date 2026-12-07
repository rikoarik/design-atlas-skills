# Peta gaya visual

Gunakan gaya sebagai pilihan kontekstual. Setiap label di bawah merupakan klasifikasi editorial berdasarkan ciri visual, bukan bukti asal sejarah, lokasi, material, atau pembuat. Gaya eksplisit pengguna harus dihormati sambil menjaga fungsi produk.

Jalankan `python3 scripts/recommend.py --list-styles` dari root skill untuk melihat jumlah referensi yang sudah ditinjau per gaya. Profil yang ada tidak menjamin semua kategori memiliki contoh gaya tersebut. Jangan menyamakan style_candidate pada query dengan style_tags yang telah diperiksa.

| Profil | Ciri yang dicari | Batas penerapan |
|---|---|---|
| `minimal` — Minimal / restrained | Sedikit elemen dengan hierarki dan jarak yang jelas. | Jangan mengurangi informasi penting demi tampilan kosong. |
| `editorial` — Editorial | Ritme tipografi, foto, dan urutan isi. | Perlu materi yang mendukung ritme; satu spread belum membuktikan seluruh sistem. |
| `swiss-grid` — Swiss / grid | Penyelarasan dan grid kuat, tipografi membentuk struktur. | Jangan menyatakan pengaruh historis hanya dari layout rapi. |
| `typography-led` — Typography-led | Huruf dan skala teks menjadi unsur dominan. | Tetap periksa urutan baca dan panjang isi nyata. |
| `brutalist` — Brutalist | Struktur tegas, karakter mentah atau massa yang kuat sesuai medium. | Brutalism web dan arsitektur memiliki konteks berbeda. |
| `neo-brutalist` — Neo-brutalist | Kontras tegas, batas tampak, bentuk sederhana, sering memakai shadow keras. | Jaga hierarki dan kontrol saat banyak unsur keras. |
| `luxury-refined` — Luxury / refined | Proporsi, detail tipografi, material atau foto yang tertahan. | Kesan mewah tidak membuktikan harga atau kualitas produk. |
| `playful` — Playful | Bentuk, warna, atau ilustrasi dengan karakter ringan. | Sesuaikan dengan audiens dan seriusnya tugas. |
| `maximalist` — Maximalist | Kepadatan motif, warna, atau tipe dengan aturan ritme. | Bedakan kepadatan sengaja dari hierarki yang hilang. |
| `retro-vintage` — Retro / vintage | Ciri cetak, bentuk, tipe, atau warna yang merujuk masa lalu. | Jangan memastikan tahun atau era asal karya dari penampilan. |
| `y2k` — Y2K | Eksplorasi digital, chrome, bentuk dan tipe yang mengingatkan estetika Y2K. | Chrome saja tidak cukup untuk atribusi sejarah. |
| `futuristic-cyber` — Futuristic / cyber | Kontras digital, metal, cahaya, data, atau bentuk teknis. | Hindari detail dekoratif yang menghambat pembacaan. |
| `glassmorphism` — Glassmorphism | Lapisan transparan atau blur yang menampakkan kedalaman. | Uji kontras di atas semua latar yang benar-benar digunakan. |
| `neumorphism` — Neumorphism | Bayangan dan highlight menyatu dengan permukaan dasar. | Cek batas kontrol, fokus, disabled, dan kontras. |
| `skeuomorphic` — Skeuomorphic | Kontrol atau objek digital meniru sifat material/objek fisik. | Metafora visual harus tetap mendukung perilaku sebenarnya. |
| `organic-tactile` — Organic / tactile | Kontur organik, tekstur, atau material yang terasa taktil. | Bedakan kesan material dari spesifikasi bahan. |
| `flat-illustration` — Flat illustration | Bidang warna dan bentuk dua dimensi yang sederhana. | Periksa konsistensi karakter dan skala detail. |
| `isometric` — Isometric | Objek disusun dengan proyeksi miring yang konsisten. | Jangan mengklaim ketepatan sudut atau skala tanpa pengukuran. |
| `3d-clay` — 3D / clay | Volume, material, atau bentuk 3D yang bulat atau lunak. | Tinjau kamera dan pencahayaan; jangan gunakan bentuk sebagai bukti teknik. |
| `geometric-bauhaus` — Geometric / Bauhaus-inspired | Bentuk dasar, susunan modul, dan hubungan warna yang kuat. | Label menjelaskan ciri visual, bukan membuktikan asal gerakan. |
| `collage-grunge` — Collage / grunge | Potongan, lapisan, tekstur kasar, atau intervensi grafis. | Pertahankan pusat perhatian dan keterbacaan. |
| `monochrome` — Monochrome | Warna terbatas dengan kontras value dan bentuk. | Status penting memerlukan penanda selain warna. |
| `gradient-mesh` — Gradient / mesh | Transisi warna luas sebagai bidang, cahaya, atau fokus. | Jaga kualitas teks dan konsistensi warna semantik. |
| `art-deco` — Art Deco-inspired | Simetri, geometri dekoratif, atau ritme garis yang elegan. | Jangan menetapkan periode atau asal karya tanpa sumber. |
| `art-nouveau` — Art Nouveau-inspired | Garis organik dekoratif, bentuk botani, atau kontur mengalir. | Atribusi gerakan belum tentu terverifikasi. |
| `japandi` — Japandi / restrained natural | Ruang atau objek tertahan dengan proporsi tenang dan material alami yang tampak. | Istilah gaya tidak membuktikan lokasi, asal, atau material. |
| `industrial` — Industrial | Material, struktur, sambungan, atau karakter utilitarian tampak. | Desain produk industri tidak otomatis bergaya industrial. |
| `dense-functional` — Dense / functional | Kepadatan informasi ditata lewat alignment, kelompok, dan peran kontrol. | Screenshot tidak membuktikan efisiensi atau kemudahan pakai. |
| `dark-ui` — Dark UI | Permukaan gelap dengan hierarki value dan aksen. | Periksa kontras dan keadaan nyata; tema gelap bukan otomatis premium. |
| `hand-drawn` — Hand-drawn | Garis, lettering, atau tekstur dengan karakter tangan. | Penampilan tidak membuktikan metode pembuatannya. |
| `floral-botanical` — Floral / botanical | Motif atau ilustrasi bunga, daun, dan tumbuhan. | Periksa repeat dan skala pada medium tujuan. |
| `traditional-pattern` — Traditional-pattern cues | Motif berulang yang menampilkan ciri pola tradisional. | Jangan mengarang asal budaya, makna, atau identitas pembuat. |

## Gabungkan dengan peran yang jelas

Pilih satu arah dominan dan unsur pendukung yang punya tugas. Contohnya struktur editorial dengan fotografi taktil, atau dashboard padat dengan aksen brand yang ekspresif. Jelaskan pembagian peran; jangan menumpuk label gaya yang berlawanan tanpa keputusan.

Pilih berdasarkan tujuan, audiens, isi, format, dan kondisi penggunaan. Warna gelap, bentuk bulat, atau efek 3D tidak menjamin kualitas. Bila arah baru belum terwakili, cari dan tinjau contoh nyata sebelum menambahkan profil serta label baru.

Baca project-routing.md untuk memilih berdasarkan produk; baca anti-slop-ui.md untuk memeriksa penerapannya.
