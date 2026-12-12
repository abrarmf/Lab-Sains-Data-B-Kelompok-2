# Keputusan dan pertanyaan analitik

Penanggung jawab: Muhammad Dezra Aria · 6 Des 2026 (proses pembuatan di `LOG-AI.md`) · direview: Abrar, Dezra, Samuel

## Keputusan
**Siapa:** tim perencana penanggulangan kemiskinan di tingkat provinsi Jawa Tengah (perencana pembangunan atau dinas sosial).
**Kapan:** setiap tahun, setelah BPS Jawa Tengah memperbarui tabel kemiskinan kabupaten/kota. Tabel 2026 tercatat "Terakhir Diperbarui: 21 Oktober 2026" (tangkapan layar `bukti/2026-12-06_bps-jateng-tabel-kemiskinan-2026.jpg`).
**Apa yang diputuskan:** 10 kabupaten/kota mana yang didahulukan untuk perhatian dan anggaran tahun berikutnya, dan arah program apa yang ditekankan di tiap wilayah (perlindungan sosial, pendidikan & keterampilan, pelatihan kerja, atau pemberdayaan ekonomi).

Dasbor ini **membantu diskusi**, bukan menggantikan keputusan. Efektivitas program dan data penerima bantuan tidak termasuk dalam data kami.

## Empat pertanyaan

| Lapis | Pertanyaan | Data | Jawaban di dasbor | Mengubah keputusan? |
|---|---|---|---|---|
| 1. Deskriptif | Bagaimana P0 provinsi dan 35 kab/kota berubah 2010–2026, dan wilayah mana yang tertinggi sekarang? | Kemiskinan kab/kota 2010–2026 | P0 turun 16,11% → 9,21%; Brebes tertinggi 2026 (13,89%); rata-rata kabupaten 9,65% vs kota 5,54% | Ya: menentukan daftar awal wilayah berisiko |
| 2. Diagnostik | Indikator apa yang bergerak bersama P0 antarwilayah (lama sekolah, pengangguran, garis kemiskinan), dan apakah peta kemiskinan bertahan dari tahun ke tahun? | + TPT, RLS | RLS r = −0,68 (p < 0,001); TPT r = 0,16 (p = 0,36); ρ peringkat 2010–2026 = 0,94 | Ya: menentukan arah program (pendidikan lebih relevan daripada program pengangguran terbuka) |
| 3. Prediktif | Berapa P0 tiap kab/kota pada Maret 2027, dan apakah model lebih baik daripada tebakan naif? | Seri P0 per wilayah | TK3, latih 2017–2022: tidak ada model yang mengalahkan naif (MAE 0,679) → naif dipilih. Uji 2023–2026: drift teredam 0,318 vs naif 0,409. **Tugas Besar:** evaluasi ulang tiap pembaruan; naif kalah dua tahun berturut-turut (2024, 2025) → aturan tindak lanjut memilih ulang regresi (MAE 2026: 0,152 vs naif 0,241). Perkiraan provinsi 2027: 9,11% (rentang 80%: 8,33–10,12) | Sedikit: urutan wilayah tahun depan hampir pasti sama dengan tahun ini; lapis ini memberi rentang ketidakpastian |
| 4. Preskriptif | Dengan bobot kebijakan yang dipilih, 10 wilayah mana yang didahulukan dan arah program apa yang dipicu indikatornya? | Enam indikator di atas | Bobot awal: Brebes, Pemalang, Banjarnegara, Banyumas, Kebumen, Cilacap, Purbalingga, Grobogan, Wonosobo, Rembang; uji 2022–2025 menjangkau 46,4% penduduk miskin vs 43,4% cara "10 P0 tertinggi" | Ya: inilah keluaran yang dibawa ke rapat |

## Batasan yang disepakati
- P0 kabupaten/kota berasal dari survei sampel (Susenas Maret); selisih di bawah ±0,5 poin bisa masih dalam galat sampel.
- Analisis diagnostik = asosiasi antarwilayah, bukan sebab-akibat, dan tidak otomatis berlaku untuk rumah tangga.
- Bobot preskriptif adalah pilihan nilai, bukan hasil hitungan. Bobot awal 30/25/15/10/10/10 dipakai kelompok sebagai titik awal: tingkat dan jumlah kemiskinan diberi bobot terbesar karena itu ukuran utama masalahnya. Pengguna bisa mengubahnya lewat slider.
