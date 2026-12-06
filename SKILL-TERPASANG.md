# SKILL-TERPASANG.md

Penanggung jawab: Samuel Pinondang Simanjuntak · diperiksa 6 Des 2026 · harness: Claude Code

Cara memeriksa: kode skill dibaca, lalu dicari pola berisiko (`curl`, `wget`, `requests`, `urllib`, `subprocess`, `os.system`, `pip install`, `rm -rf`, `token`, `api_key`, `password`, `secret`). Setiap temuan dibaca baris aslinya. Tidak ada skill yang di-commit ke repo: semuanya dipakai di harness saja.

| Skill / alat | Sumber dan versi | Lisensi | Periksa keamanan | Dipakai untuk | Keputusan |
|---|---|---|---|---|---|
| **ui-ux-pro-max** | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/1edeab8), commit `1edeab8` (2 Des 2026) | MIT (`LICENSE` di akar repo) | Tidak ada akses internet, `subprocess`, atau `pip install`. Satu-satunya `urllib` adalah `urllib.parse` di `scripts/validate_data.py` (hanya mengurai URL). Skrip hanya membaca CSV lokal | `search.py --design-system` → gaya *Data-Dense Dashboard*, Fira Sans/Fira Code, daftar periksa aksesibilitas (kontras 4,5:1, fokus terlihat, `prefers-reduced-motion`, responsif 375–1440 px). Diterapkan di `dasbor/templat.html` | Dipakai di harness |
| **21st.dev** (konektor MCP) | [Stat Card oleh aadixc0de, pustaka chatcn](https://21st.dev/aadixc0de/stat-card), id 45564 | Ketentuan 21st.dev / pembuat komponen | Hanya teks kode yang dibaca; tidak ada paket yang dipasang atau dijalankan | Struktur kartu angka (nilai, perubahan berwarna sesuai arah yang baik, sparkline, garis pemisah tipis) ditulis ulang dalam HTML/CSS/JS biasa dengan warna dan font proyek | Dipakai sebagai referensi; tidak ada kode yang disalin utuh |
| **dataviz** (bawaan harness) | Skill bawaan Claude Code | Bawaan | Skrip `validate_palette.js` hanya menghitung warna | Palet peta `#f4a061 → #6d2900` lulus uji `--ordinal` (satu hue, terang ke gelap, kontras ujung terang 2,09:1). Pasangan biru `#257de0` / hijau-toska `#00a383` untuk kabupaten/kota lulus semua uji (ΔE protan 19,4; normal 20,3), tetapi tritan hanya 5,5, jadi kota juga dibedakan dengan **bentuk** (persegi vs lingkaran) dan legenda | Dipakai di harness |
