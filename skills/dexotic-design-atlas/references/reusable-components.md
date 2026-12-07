# Komponen reusable dan sistem implementasi

Mulai dari codebase. Baca stack, dependency, komponen yang sudah ada, token, pola form, dan aturan proyek. Pakai serta perbaiki komponen yang sesuai sebelum menambah library baru. Jangan mengganti stack karena satu referensi visual menggunakan teknologi lain.

## Pisahkan tanggung jawab

| Lapisan | Isi | Aturan pemakaian |
|---|---|---|
| Foundation | Warna semantik, tipografi, spacing, ukuran, radius, border, elevation, motion, icon | Pilih token sesuai arah visual; gunakan nama berdasarkan peran |
| Primitive | Button, Link, Input, Textarea, Select, Checkbox, Badge, IconButton, Surface | Simpan state, aksesibilitas, ukuran, dan variasi yang konsisten |
| Composite | FormField, SearchField, Dialog, FilterBar, DataTable, EmptyState, Pagination | Gabungkan primitive untuk pola yang memiliki satu tanggung jawab |
| Domain | ProductCard, OrderSummary, PaymentMethod, CourseCard, AttendanceStatus | Masukkan bahasa dan aturan produk tanpa membebani primitive umum |
| Screen | Halaman kasir, katalog, kelas, dashboard | Rangkai komponen; simpan orkestrasi halaman pada level yang sesuai |

Nama contoh adalah pilihan proyek, bukan kewajiban membuat semua komponen. Jangan membangun lapisan abstraksi yang tidak punya pemakaian nyata. Jangan membuat satu komponen raksasa dengan banyak boolean yang menghasilkan kombinasi tidak masuk akal.

## Kontrak komponen

Tentukan peran, props/input, event/callback, slot/children, keadaan, dan batasnya. Untuk Button, pisahkan `variant`, `size`, `loading`, `disabled`, dan isi; gunakan elemen link untuk navigasi. Untuk FormField, hubungkan label, bantuan, pesan error, serta ID input. Untuk icon-only button, sediakan accessible name pada kontrol.

Pisahkan presentasi dari pengambilan data bila memudahkan pemakaian ulang. Pertahankan identitas data stabil dalam daftar. Gunakan varian semantik yang jelas, seperti primary, secondary, destructive, dan quiet bila memang diperlukan; jangan membakukan warna tertentu pada nama varian.

Untuk perubahan gaya, ubah token dan komponen bersama. Jangan menyalin markup lalu mengubah class per halaman. Hindari prop yang menempel pada satu halaman di primitive umum. Jangan meratakan semua pola domain menjadi kartu generik sehingga informasi bisnis hilang.

## Pilih dasar yang sesuai stack

Rekomendasi berikut adalah routing editorial; periksa versi dan API aktual proyek sebelum pemasangan.

| Konteks | Pilihan yang diperiksa | Alasan pemilihan |
|---|---|---|
| React dengan kebutuhan membentuk library sendiri | [shadcn/ui](https://ui.shadcn.com/docs) | Distribusi kode komponen yang dapat disesuaikan dan dimiliki proyek |
| React, interaksi aksesibel dengan visual khusus | [Radix Primitives](https://www.radix-ui.com/primitives/docs/overview/introduction) | Primitive tanpa gaya dengan mekanisme interaksi dan fokus |
| React, kontrol kompleks dan kebutuhan internasionalisasi | [React Aria](https://react-aria.adobe.com/) | Perilaku komponen dan state yang dapat diberi gaya sendiri |
| Vue | [Reka UI](https://reka-ui.com/docs/overview/introduction) | Primitive Vue yang bisa menjadi dasar sistem komponen |
| Flutter | [Flutter widget catalog](https://docs.flutter.dev/ui/widgets) | Pilih widget serta sistem Material/Cupertino yang sesuai versi dan platform proyek |
| Stack lain atau komponen yang sudah matang | Sistem yang telah dipakai proyek | Pertahankan konsistensi, biaya integrasi, dan keahlian tim |

Library membantu perilaku; hasil akhir tetap membutuhkan pemeriksaan. Jangan menambahkan beberapa library yang menangani dialog, select, atau tooltip yang sama tanpa kebutuhan jelas. Rujuk [WAI-ARIA APG](https://www.w3.org/WAI/ARIA/apg/) untuk pola web yang memang memerlukan perilaku kompleks; gunakan elemen native jika cukup.

## Periksa pemakaian ulang secara nyata

Gunakan komponen pada lebih dari satu konteks yang benar-benar dibutuhkan. Periksa keadaan normal, fokus, disabled, loading, selected, error, dan kosong sesuai peran. Coba teks panjang, input keyboard, angka/currency proyek, layar sempit, dan perubahan tema jika didukung. Jika proyek sudah memiliki Storybook atau halaman komponen, gunakan untuk meninjau varian; jangan menambah infrastruktur berat hanya untuk tugas kecil.

Hasil implementasi harus menjelaskan komponen mana yang dipakai ulang, perubahan token, dan perilaku penting yang diperiksa. Jangan menambahkan detail teknis ini ke UI produk kecuali membantu penggunanya.

Sumber resmi diperiksa 7 Desember 2026. Periksa ulang dokumentasi jika versi, API, atau pilihan dependensi menjadi bagian pekerjaan berikutnya.
