# TataDesa Template Surat — plugin Claude Code

Ubah scan/PDF/foto surat desa menjadi file JSON yang bisa diimpor ke aplikasi **TataDesa** lewat
*Kelola Surat → Template Surat → Impor Template*. Bekerja offline (tidak membuka website TataDesa).

## Instalasi
```bash
claude plugin marketplace add otoricode/tatadesa-template-surat
claude plugin install tatadesa-template-surat@otoricode
```
Atau dari dalam sesi Claude Code:
```
/plugin install tatadesa-template-surat --marketplace otoricode/tatadesa-template-surat
```

## Pemakaian
> Buatkan template surat TataDesa dari ./scan/surat-keterangan-usaha.pdf

Claude membaca scan, merancang variabel (Warga, Penandatangan, Tanggal, dll.), menulis konten HTML,
lalu menjalankan generator dan menghasilkan `template-<kode>.json` + `preview-<kode>.html`.

Syarat: Python 3. Opsional untuk cek tampilan: Chrome/Chromium atau wkhtmltoimage.

## Isi
- `skills/tatadesa-template-surat/SKILL.md` — panduan skill
- `skills/tatadesa-template-surat/scripts/generate_template.py` — generator (tanpa dependensi)
- `skills/tatadesa-template-surat/examples/sptjm-nikah/` — contoh spec & konten

## Catatan
ID kop surat, format nomor, dan `exportedBy` di generator berasal dari desa demo TataDesa. Untuk desa lain,
salin nilai `kopSurat`, `formatNomorSurat`, dan `exportedBy` dari file ekspor template desa tersebut.
