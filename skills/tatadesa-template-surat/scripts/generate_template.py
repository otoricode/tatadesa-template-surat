#!/usr/bin/env python3
"""TataDesa Template Surat - generator file impor Template Surat aplikasi TataDesa (offline).

Pemakaian:
    python3 generate_template.py spec.json [output_dir]

spec.json:
{
  "kode": "SPTJM Nikah",
  "judul": "Surat Pernyataan ...",
  "deskripsi": "...",
  "kop": "resmi",            # "resmi" | null (tanpa kop)
  "format_nomor": "resmi",   # "resmi" | "rt" | "tanpa"
  "variabel": [              # TANPA NomorSurat & ProfileDesa (ditambah otomatis)
    {"nama": "CalonSuami", "label": "Data Calon Suami", "tipe": "WARGA",
     "placeholder": "Pilih warga atau isi manual", "wajib": true},
    {"nama": "Jenis", "label": "Jenis", "tipe": "ENUM", "opsi": ["A", "B"]}
  ],
  "konten_file": "konten.html"   # atau "konten_html": "<h4>...</h4>"
}
Hasil: <output_dir>/template-<slug>.json dan preview-<slug>.html
"""
import json, os, re, sys, uuid, datetime

TIPE_VALID = {"TEKS", "TEKS_AREA", "NOMOR", "ENUM", "TANGGAL", "BOOLEAN", "CHARACTER", "WARGA", "KELUARGA",
              "DUSUN", "RW", "RT", "DESA", "KECAMATAN", "KOTA_KABUPATEN", "PROVINSI", "PENANDATANGAN",
              "PEJABAT", "FOTO"}

WARGA_FIELDS = ["agama", "alamat", "desa", "dusun", "golonganDarah", "hubunganKeluarga", "jenisKelamin",
                "jenisKelaminKepalaKeluarga", "kabupaten", "kecamatan", "kepalaKeluarga", "kewarganegaraan",
                "nama", "namaAyah", "namaIbu", "nik", "nikAyah", "nikIbu", "nomorKK", "pekerjaan", "pendidikan",
                "provinsi", "rt", "rw", "statusPerkawinan", "tanggalLahir", "tempatLahir", "usia"]

EXPORTED_BY = "4a46808a-8d4c-4b9b-8703-a859cfd2e2d2"

FORMAT_NOMOR = {
    "resmi": {"formatString": "{{KODE_SURAT}}/{{NOMOR}}/413.3000/{{BULAN_ROMAWI}}/{{TAHUN}}",
              "id": "304d03eb-3689-40dd-94b2-98853bc6db64", "isDefault": True,
              "nama": "FORMAT PENOMORAN RESMI", "resetPeriode": "TAHUN"},
    "rt": {"formatString": "{{KODE_SURAT}}/{{NOMOR}}/1005/RW03/RT03/{{BULAN_ROMAWI}}/{{TAHUN}}",
           "isDefault": False, "nama": "FORMAT RT", "resetPeriode": "TAHUN"},
    "tanpa": {"formatString": "{{NOMOR}}/413.3000/{{BULAN}}/{{TAHUN}}",
              "isDefault": False, "nama": "FORMAT TANPA PENOMORAN", "resetPeriode": "TAHUN"},
}

KOP_RESMI = {
    "id": "cc3ea42f-5f5f-41ee-92fc-c63529d34753", "isActive": True, "isDefault": True, "nama": "Kop Surat Resmi",
    "kontenKop": (
        "<div style=\"text-align: center; margin-bottom: 30px; padding-bottom: 20px; line-height: 1.1; font-family: 'Times New Roman', Times, serif;\">\n"
        "<table style=\"width: 100%; border-collapse: collapse; font-family: 'Times New Roman', Times, serif; border-bottom: 3px double rgb(0, 0, 0); height: 130.99px;\">\n<tbody>\n<tr style=\"height: 130.99px;\">\n"
        "<td style=\"width: 14.9727%; vertical-align: middle; text-align: center; padding: 0px;\">\n"
        "<p style=\"display: flex; align-items: center; justify-content: center; line-height: 1;\"><img src=\"https://storage.tatadesa.com/61df5f84-3ba9-400a-908f-4f194fab08be.avif\" alt=\"logokab.png\" width=\"101\" height=\"101\"></p>\n</td>\n"
        "<td style=\"width: 70.2732%; text-align: center; vertical-align: middle; padding: 0px 20px; line-height: 1; font-family: 'Times New Roman', Times, serif;\">\n"
        "<p style=\"margin: 0; font-size: 16px; font-weight: bold; text-transform: uppercase; line-height: 1.2;\"><span style=\"font-size: 14pt;\">PEMERINTAH [ProfileDesa.kabupaten.sebutan] [ProfileDesa.kabupaten.nama]</span></p>\n"
        "<p style=\"margin: 3px 0; font-size: 16px; font-weight: bold; text-transform: uppercase; line-height: 1.2;\"><span style=\"font-size: 14pt;\">[ProfileDesa.kecamatan.sebutan] [ProfileDesa.kecamatan.nama]</span></p>\n"
        "<p style=\"margin: 3px 0; font-size: 20px; font-weight: bold; text-transform: uppercase; line-height: 1.1;\"><span style=\"font-size: 18pt;\">[ProfileDesa.sebutan] [profiledesa.nama]</span></p>\n"
        "<p style=\"margin: 3px 0; font-size: 12px; line-height: 1.0;\"><span style=\"font-size: 10pt;\">Alamat: [ProfileDesa.alamat] Kode Pos [ProfileDesa.kodePos].</span></p>\n"
        "<p style=\"margin: 3px 0; font-size: 12px; line-height: 1.0;\"><span style=\"font-size: 10pt;\">Website: [ProfileDesa.website]</span></p>\n</td>\n"
        "<td style=\"width: 14.7541%; vertical-align: middle; text-align: center; line-height: 1;\"></td>\n</tr>\n</tbody>\n</table>\n</div>"),
}

VAR_RE = re.compile(r"\[([A-Za-z][A-Za-z0-9_]*)((?:\.[A-Za-z0-9_]+)*)\]")


def fail(msg):
    sys.exit("ERROR: " + msg)


def main():
    if len(sys.argv) < 2:
        fail(__doc__)
    spec_path = sys.argv[1]
    out_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(spec_path))
    spec = json.load(open(spec_path, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(spec_path))

    konten = spec.get("konten_html")
    if not konten and spec.get("konten_file"):
        konten = open(os.path.join(base, spec["konten_file"]), encoding="utf-8").read()
    if not konten:
        fail("konten_html atau konten_file wajib diisi")
    for k in ("kode", "judul"):
        if not spec.get(k):
            fail(f"'{k}' wajib diisi")

    # --- variabel ---
    variabel = [
        {"nama": "NomorSurat", "label": "Nomor Surat", "tipe": "TEKS",
         "placeholder": "Nomor surat yang otomatis terbentuk atau diisi manual"},
        {"nama": "ProfileDesa", "label": "Profile Desa", "tipe": "PROFILE_DESA",
         "placeholder": "Informasi profile desa yang otomatis tersedia"},
    ] + [v for v in spec.get("variabel", []) if v["nama"].lower() not in ("nomorsurat", "profiledesa")]

    names = {}
    for v in variabel:
        key = v["nama"].lower()
        if key in names:
            fail(f"nama variabel ganda: {v['nama']}")
        if v["tipe"] not in TIPE_VALID | {"PROFILE_DESA"}:
            fail(f"tipe tidak valid untuk {v['nama']}: {v['tipe']}")
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", v["nama"]):
            fail(f"nama variabel harus alfanumerik tanpa spasi: {v['nama']}")
        names[key] = v

    # --- cek pemakaian di konten ---
    used = {}
    for m in VAR_RE.finditer(konten):
        root, path = m.group(1), m.group(2)
        if root.lower() == "kk":  # [KK.daftarAnggotaKeluarga] dll
            continue
        used.setdefault(root.lower(), set())
        if path:
            used[root.lower()].add(path[1:])
    undeclared = [r for r in used if r not in names]
    if undeclared:
        fail("variabel dipakai di konten tapi tidak dideklarasikan: " + ", ".join(undeclared))
    unused = [v["nama"] for k, v in names.items() if k not in used and k not in ("nomorsurat", "profiledesa")]

    # --- susun variabelInput ---
    out_vars = []
    warnings = []
    for i, v in enumerate(variabel):
        opsi = v.get("opsi", [])
        item = {"id": str(uuid.uuid4()), "isWajib": bool(v.get("wajib", True)), "label": v["label"],
                "nama": v["nama"], "opsi": json.dumps(opsi, ensure_ascii=False) if opsi else "[]",
                "placeholder": v.get("placeholder", v["label"]), "tipe": v["tipe"], "urutan": i}
        if v["tipe"] == "ENUM" and not opsi:
            warnings.append(f"ENUM {v['nama']} tanpa opsi")
        if v["tipe"] == "WARGA":
            dipakai = set()
            for p in used.get(v["nama"].lower(), set()):
                top = p.split(".")[0]
                match = next((f for f in WARGA_FIELDS if f.lower() == top.lower()), None)
                if match:
                    dipakai.add(match)
                else:
                    warnings.append(f"properti Warga tidak dikenal: [{v['nama']}.{p}]")
            dipakai |= set(v.get("field_tambahan", []))
            item.update({"fieldConfig": {f: f in dipakai for f in WARGA_FIELDS},
                         "allowAutoFill": v.get("allowAutoFill", True),
                         "allowManualInput": v.get("allowManualInput", True),
                         "requiresSourceRef": v.get("requiresSourceRef", False)})
            v["_aktif"] = sorted(dipakai)
        out_vars.append(item)

    judul = spec["judul"]
    data = {
        "dokumenPendukung": spec.get("dokumen_pendukung", []),
        "exportedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
        "exportedBy": EXPORTED_BY,
        "formatNomorSurat": FORMAT_NOMOR[spec.get("format_nomor", "resmi")],
        "metadata": {"appVersion": "2025.1.0", "description": f"Export template: {judul}"},
        "organizationType": "PEMERINTAH_DESA",
        "template": {"deskripsi": spec.get("deskripsi", ""), "id": str(uuid.uuid4()), "isAktif": True,
                     "judul": judul, "kodeTemplate": spec["kode"], "konten": konten, "metadata": {}},
        "variabelInput": out_vars,
        "version": "1.0.0",
    }
    kop_html = ""
    if spec.get("kop") == "resmi":
        data["kopSurat"] = KOP_RESMI
        data["template"]["kopSuratId"] = KOP_RESMI["id"]
        kop_html = KOP_RESMI["kontenKop"]

    slug = re.sub(r"[^a-z0-9]+", "-", spec["kode"].lower()).strip("-")
    os.makedirs(out_dir, exist_ok=True)
    out_json = os.path.join(out_dir, f"template-{slug}.json")
    json.dump(data, open(out_json, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    out_html = os.path.join(out_dir, f"preview-{slug}.html")
    open(out_html, "w", encoding="utf-8").write(
        '<html><head><meta charset="utf-8"></head><body style="width:170mm;margin:20mm auto;">'
        + kop_html + konten + "</body></html>")

    print("OK  ", out_json)
    print("HTML", out_html)
    for v in variabel:
        extra = f"  field aktif: {', '.join(v['_aktif'])}" if v["tipe"] == "WARGA" else ""
        print(f" - [{v['nama']}] {v['tipe']}{extra}")
    for w in warnings:
        print("PERINGATAN:", w)
    if unused:
        print("PERINGATAN: variabel dideklarasikan tapi tidak dipakai di konten:", ", ".join(unused))


if __name__ == "__main__":
    main()
