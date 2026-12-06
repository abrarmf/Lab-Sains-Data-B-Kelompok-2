# HARNESS

Penanggung jawab: Abrar Mohammad Fathur · diperbarui 6 Des 2026

```
Harness       : Claude Code (Anthropic), dipakai lewat aplikasi Claude (claude.ai) yang tersambung ke repo ini.
Biaya         : butuh langganan Claude berbayar (Pro ke atas). Sumber: https://claude.com/pricing, dicek 26 Nov 2026.
File instruksi: CLAUDE.md berisi "@AGENTS.md", sehingga AGENTS.md ikut dibaca di awal setiap sesi.
Commit        : dibuat dari harness atas nama akun abrarmf; pesan commit memuat tautan sesi Claude.
```

## Alat yang dipakai di proyek Lentera Jateng

| Alat | Untuk apa | Catatan |
|---|---|---|
| Panel browser aplikasi Claude | Membaca tabel dinamis BPS Jateng: kemiskinan 17 tahun, TPT 15 tahun, RLS 7 tahun | Satu tahun per permintaan, tidak massal. Endpoint JSON BPS butuh WebAPI key, jadi tidak dipakai |
| Shell + Python (pandas, numpy, scipy) | `analisis/bangun_data.py`, `analisis/rakit_html.py`, cek checksum | – |
| Chrome tanpa layar (Playwright) | Merender dasbor di 1366 px dan 390 px untuk mencari error dan tata letak rusak | – |
| Skill `ui-ux-pro-max` | Sistem desain dasbor | Diperiksa, lihat `SKILL-TERPASANG.md` |
| Konektor MCP 21st.dev | Referensi komponen UI | Lihat `SKILL-TERPASANG.md` |
| Skill `dataviz` (bawaan harness) | Validasi palet warna peta | Lihat `SKILL-TERPASANG.md` |
| Artifact Claude | Menerbitkan `dasbor/index.html` sebagai halaman daring privat milik Abrar | Berbagi tautan diatur pemilik di claude.ai |
