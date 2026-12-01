---
name: tatadesa-template-surat
description: Ubah scan/PDF surat jadi file JSON impor Template Surat TataDesa secara offline (tanpa akses website): susun variabel, konten HTML, fieldConfig Warga, lalu jalankan generator. Gunakan saat pengguna memberi scan/foto/PDF surat desa dan ingin template untuk diimpor ke aplikasi TataDesa.
---

# TataDesa Template Surat: dari Scan ke File Impor (offline)

Hasilkan file JSON yang bisa diimpor pengguna lewat **Kelola Surat → Template Surat → Impor Template** di aplikasi TataDesa. Skill ini **tidak membuka website**: semua acuan ada di sini, dan file dibuat oleh `scripts/generate_template.py` (di folder skill ini). Jawab pengguna dalam Bahasa Indonesia.

Contoh lengkap: `examples/sptjm-nikah/` (spec.json + konten.html).

## Alur
1. **Baca scan** (PDF/gambar). Catat: judul, kop (ada/tidak), nomor surat (ada/tidak), pihak-pihak, isian bebas/titik-titik, tempat & tanggal, blok tanda tangan.
2. **Rancang variabel** (tabel tipe di bawah). Data orang → WARGA; data KK → KELUARGA; pejabat desa yang menandatangani → PENANDATANGAN; tanggal → TANGGAL; pilihan tetap → ENUM; isian bebas → TEKS/TEKS_AREA/NOMOR. Nama tempat spesifik di scan (mis. "Kraksaan", "Desa X") ganti dengan `[ProfileDesa...]` agar template generik. Jangan ubah teks baku surat selain itu.
3. **Buat folder kerja** (mis. `./template-<nama>/`), tulis `konten.html` mengikuti Gaya HTML di bawah.
4. **Tulis `spec.json`** di folder yang sama, lalu jalankan:
   ```bash
   python3 <folder-skill>/scripts/generate_template.py ./template-<nama>/spec.json
   ```
   Perbaiki semua `ERROR`; tinjau `PERINGATAN`.
5. **Cek tampilan**: render `preview-<kode>.html` ke gambar bila ada alat (mis. `google-chrome --headless --no-sandbox --screenshot=preview.png --window-size=900,1250 preview-x.html` atau `wkhtmltoimage`) lalu bandingkan dengan scan. Jika tidak ada alat render, minta pengguna membuka file preview di browser.
6. **Laporkan** lokasi `template-<kode>.json` beserta ringkasan.

## Spec untuk generator
```json
{
  "kode": "SPTJM Nikah",
  "judul": "Surat Pernyataan Tanggung Jawab Mutlak (SPTJM) Nikah",
  "deskripsi": "Surat pernyataan ... untuk pendaftaran nikah di KUA",
  "kop": null,
  "format_nomor": "resmi",
  "variabel": [
    {"nama": "CalonSuami", "label": "Data Calon Suami", "tipe": "WARGA", "placeholder": "Pilih warga atau isi manual"},
    {"nama": "JenisKelaminBayi", "label": "Jenis Kelamin Bayi", "tipe": "ENUM", "opsi": ["Laki-laki", "Perempuan"]},
    {"nama": "TanggalSurat", "label": "Tanggal Surat", "tipe": "TANGGAL"}
  ],
  "konten_file": "konten.html"
}
```
- `kop`: `"resmi"` (Kop Surat Resmi, default desa) atau `null` (tanpa kop, mis. surat pernyataan warga).
- `format_nomor`: `"resmi"` | `"rt"` | `"tanpa"`. Tetap pilih satu walau nomor tidak tampil di surat.
- `NomorSurat` (TEKS) dan `ProfileDesa` (PROFILE_DESA) ditambahkan otomatis sebagai urutan 0 dan 1.
- Opsional per variabel: `wajib` (default true), `placeholder`, `opsi` (ENUM). Khusus WARGA: `field_tambahan` (field yang tetap diaktifkan walau tak tampil di konten), `allowAutoFill`, `allowManualInput`, `requiresSourceRef`.
- `kode` harus unik di aplikasi. Kode yang sudah dipakai di desa demo (per 1 Des 2026) antara lain: 470, 140, 472, 400, 716, 503, 331, 005, 000, Lampiran N2/N4/N5/N7, SPTJM, TEMPLATE1. Kode boleh angka klasifikasi atau teks; jika ragu, pakai teks deskriptif (mis. "SPTJM Nikah") dan sebutkan ke pengguna.

## Tipe variabel & properti yang bisa dipakai di konten
| tipe | kegunaan | penulisan di konten |
|---|---|---|
| TEKS, TEKS_AREA, NOMOR, CHARACTER | isian bebas | `[Kode]` |
| ENUM | pilihan (isi `opsi`) | `[Kode]` |
| TANGGAL | tanggal | `[Kode]` |
| BOOLEAN | Ya/Tidak | `[Kode]` |
| FOTO | foto | `[Kode]` |
| WARGA | data warga; bisa pilih dari database atau isi manual | `[Kode.nama]` `.nik` `.nomorKK` `.tempatLahir` `.tanggalLahir` `.usia` `.jenisKelamin` `.agama` `.pekerjaan` `.pendidikan` `.statusPerkawinan` `.kewarganegaraan` `.golonganDarah` `.hubunganKeluarga` `.namaAyah` `.namaIbu` `.nikAyah` `.nikIbu` `.kepalaKeluarga` `.alamat` `.rt` `.rw` `.dusun` `.desa.nama` `.desa.sebutan` `.kecamatan.nama/.sebutan` `.kabupaten.nama/.sebutan` `.provinsi.nama` |
| KELUARGA | data KK | `.kepalaKeluarga` `.dataKartuKeluarga` `.dusun` `.rt.kepala` `.rt.nomor.0` `.rw.kepala` `.rw.nomor.0` `.desa` `.kecamatan` `.kabupaten` `.kodePos.0`; tabel anggota: `[KK.daftarAnggotaKeluarga]`, `[KK.daftarAnggotaKeluargaSederhana]` |
| PENANDATANGAN | pejabat yang menandatangani | `.nama` `.nip` `.nik` `.jabatan` `.nomorSK` `.alamat` `.tandaTangan` |
| PEJABAT | pejabat lain yang disebut | sama seperti penandatangan |
| DESA (juga DUSUN, RW, RT, KECAMATAN, KOTA_KABUPATEN, PROVINSI) | pilih wilayah | mis. `.desa.nama` `.desa.sebutan` `.kecamatan.nama` `.kabupaten.nama` |
| PROFILE_DESA (otomatis) | profil desa | `[ProfileDesa.nama]` `.sebutan` `.alamat` `.kodePos` `.email` `.telepon` `.website` `.logo` `.kepalaDesaNama` `.kepalaDesaNip` `.camatNama` `.camatNip` `.kecamatan.nama/.sebutan` `.kabupaten.nama/.sebutan` `.provinsi.nama/.sebutan`; digit: `.kode.0` `.kodePos.0` |

Statis: `[NomorSurat]`. Jangan pakai tipe PENDUDUK dan KARTU_KELUARGA (tidak tersedia). Nama variabel: alfanumerik camelCase/PascalCase tanpa spasi.

### fieldConfig Warga (penting)
Setiap variabel WARGA menyimpan 28 field yang aktif/nonaktif. Field aktif harus diisi saat membuat surat, jadi aktifkan **hanya field yang dipakai di konten**. Generator menghitungnya otomatis dari `[Kode.properti]` di konten (properti bertingkat seperti `.desa.nama` mengaktifkan `desa`). File ekspor bawaan aplikasi tidak menyertakan fieldConfig; belum dipastikan apakah impor membacanya, jadi sampaikan ke pengguna: setelah impor, cek tab Variabel Input; bila semua 28 field aktif, matikan yang tidak perlu lewat Edit Template pada template baru itu.

## Gaya HTML konten (sesuai template existing)
- Semua teks: `<span style="font-size: 12pt; font-family: 'times new roman', times, serif;">...</span>`.
- Judul: `<h4 style="margin: 0px; text-align: center; line-height: 1.5;"><span style="text-decoration: underline; font-size: 14pt; font-family: 'times new roman', times, serif;">SURAT KETERANGAN ...</span></h4>` (surat keterangan desa). Ikuti scan bila berbeda (mis. 12pt tebal tanpa garis bawah).
- Nomor (jika ada di scan): `<p style="margin: 0px; text-align: center; line-height: 1.5;"><span ...>Nomor : <span style="text-transform: uppercase;">[NomorSurat]</span></span><br><br></p>`.
- Paragraf: `<p style="line-height: 1.5; text-align: justify;">`; bila scan menjorok, beri `margin-left: 40px` pada span. Nama/tempat dibungkus `<span style="text-transform: capitalize;">`.
- Data pihak: tabel tanpa garis `<table style="border-collapse: collapse; width: 100%; border-spacing: 0px;" border="0" cellspacing="0" cellpadding="0" role="presentation">`, 4 kolom: nomor/indent (3-4%), label (30%), `:` (2%, center), nilai (64%, justify, capitalize). Sel: `vertical-align: top; padding: 1px;`. Nama ditebalkan `<strong>`. Baris pemisah antarpihak: `<tr><td colspan="4" style="height: 14px; padding: 0px;">&nbsp;</td></tr>`.
- Tanda tangan pejabat desa: tabel 3 kolom (32% | 32% | 36% rata tengah) berisi baris `[ProfileDesa.nama], [TanggalSurat]` → `[Penandatangan.jabatan]` → baris tinggi ~80px `[Penandatangan.tandaTangan]` → `[Penandatangan.nama]` → `NIP : [Penandatangan.nip]`.
- Tanda tangan warga (surat pernyataan): kolom berdampingan rata tengah (label pihak), baris kosong ~80px, lalu `[Pihak.nama]` dengan `font-weight: bold; text-decoration: underline; text-transform: capitalize;` menggantikan titik-titik.
- Konten tidak memuat kop; kop ditambahkan aplikasi bila `kop: "resmi"`.

## Laporan ke pengguna
Singkat: kode & judul, kop & format nomor, daftar variabel (dengan field Warga aktif), teks spesifik yang diganti variabel, dan cara impor: Template Surat → Impor Template → pilih file → biarkan opsi "Gunakan format nomor yang sudah ada" → Impor Template → cek tab Variabel Input & pratinjau.

## Desa lain
ID kop, format nomor, dan `EXPORTED_BY` di `scripts/generate_template.py` berasal dari desa demo TataDesa. Bila pengguna melampirkan file ekspor template dari desanya, salin `kopSurat`, `formatNomorSurat`, dan `exportedBy` dari file itu ke konstanta `KOP_RESMI`, `FORMAT_NOMOR`, `EXPORTED_BY` di generator.
