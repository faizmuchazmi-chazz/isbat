import os
import re
import uuid
from datetime import date
from docxtpl import DocxTemplate
from fastapi.responses import FileResponse
from app.crypto import decrypt_text


def safe_filename(text: str) -> str:
    text = (text or "permohonan").lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_")[:70] or "permohonan"


def format_tanggal_indonesia(tanggal: str) -> str:
    if not tanggal:
        return ""
    bulan = {
        "01": "Januari", "02": "Februari", "03": "Maret", "04": "April",
        "05": "Mei", "06": "Juni", "07": "Juli", "08": "Agustus",
        "09": "September", "10": "Oktober", "11": "November", "12": "Desember",
    }
    try:
        tahun, bulan_angka, hari = str(tanggal).split("-")
        return f"{int(hari)} {bulan[bulan_angka]} {tahun}"
    except Exception:
        return str(tanggal or "")


def decrypt_or_empty(value: str) -> str:
    if not value:
        return ""
    try:
        return decrypt_text(value)
    except Exception:
        return ""


def _anak_list(row):
    anak = []
    for i in range(1, 6):
        nama = getattr(row, f"anak_{i}_nama", None)
        if nama:
            anak.append({
                "no": i,
                "nama": nama,
                "jenis_kelamin": getattr(row, f"anak_{i}_jenis_kelamin", "") or "",
                "tempat_lahir": getattr(row, f"anak_{i}_tempat_lahir", "") or "",
                "tanggal_lahir": format_tanggal_indonesia(getattr(row, f"anak_{i}_tanggal_lahir", "") or ""),
            })
    return anak


def _anak_redaksi(row):
    anak = _anak_list(row)
    jumlah = row.jumlah_anak or str(len(anak))
    jumlah_terbilang = row.jumlah_anak_terbilang or ""

    if not anak:
        return "Bahwa setelah pernikahan, Para Pemohon hidup rukun dan telah melakukan hubungan suami istri (ba’da al dhukul) dan belum dikaruniai anak;"

    if len(anak) == 1:
        a = anak[0]
        return (
            f"Bahwa setelah pernikahan, Para Pemohon hidup rukun dan telah melakukan hubungan suami istri "
            f"(ba’da al dhukul) dan sudah dikaruniai {jumlah} ({jumlah_terbilang}) orang anak yang bernama "
            f"{a['nama']}, {a['jenis_kelamin']}, lahir di {a['tempat_lahir']}, pada tanggal {a['tanggal_lahir']};"
        )

    lines = [
        f"Bahwa setelah pernikahan, Para Pemohon hidup rukun dan telah melakukan hubungan suami istri "
        f"(ba’da al dhukul) dan sudah dikaruniai {jumlah} ({jumlah_terbilang}) orang anak yang bernama:"
    ]
    for idx, a in enumerate(anak, start=1):
        lines.append(f"4.{idx} {a['nama']}, {a['jenis_kelamin']}, lahir di {a['tempat_lahir']}, pada tanggal {a['tanggal_lahir']};")
    return "\n".join(lines)


def _suket_kua_text(row):
    if (getattr(row, "cantumkan_suket_kua", "") or "").lower() != "ya":
        return ""
    nomor = getattr(row, "nomor_suket_kua", "") or ""
    if not nomor:
        return ""
    tanggal = format_tanggal_indonesia(getattr(row, "tanggal_suket_kua", "") or "")
    return (
        f" Sebagaimana tercantum dalam Surat Keterangan Nikah Tidak Tercatat Nomor: {nomor} "
        f"yang dikeluarkan oleh Kantor Urusan Agama Kecamatan {getattr(row, 'kecamatan_kua', '')}, "
        f"Kabupaten {getattr(row, 'kabupaten_kua', '')}, Provinsi {getattr(row, 'provinsi_kua', '')} "
        f"pada tanggal {tanggal}"
    )


def build_context(row):
    suami_email = decrypt_or_empty(getattr(row, "suami_email_enc", "") or "")
    suami_email_text = f" Domisili Elektronik: {suami_email}" if suami_email else ""
    tempat_menikah = decrypt_or_empty(getattr(row, "tempat_menikah_enc", "") or "")

    anak = _anak_list(row)
    anak_pertama = anak[0] if anak else {}

    ctx = {
        "nomor_permohonan": row.nomor_permohonan,
        "nama_pengadilan": row.nama_pengadilan,
        "kota_pengadilan": row.kota_pengadilan,
        "tanggal_surat": format_tanggal_indonesia(date.today().strftime("%Y-%m-%d")),

        "suami_nama": row.suami_nama,
        "suami_nik": decrypt_or_empty(row.suami_nik_enc),
        "suami_umur": row.suami_umur,
        "suami_agama": row.suami_agama,
        "suami_pendidikan": row.suami_pendidikan,
        "suami_tempat_lahir": row.suami_tempat_lahir,
        "suami_tanggal_lahir": format_tanggal_indonesia(row.suami_tanggal_lahir),
        "suami_pekerjaan": row.suami_pekerjaan,
        "suami_alamat": decrypt_or_empty(row.suami_alamat_enc),
        "suami_email": suami_email,
        "suami_email_text": suami_email_text,

        "istri_nama": row.istri_nama,
        "istri_nik": decrypt_or_empty(row.istri_nik_enc),
        "istri_umur": row.istri_umur,
        "istri_agama": row.istri_agama,
        "istri_pendidikan": row.istri_pendidikan,
        "istri_tempat_lahir": row.istri_tempat_lahir,
        "istri_tanggal_lahir": format_tanggal_indonesia(row.istri_tanggal_lahir),
        "istri_pekerjaan": row.istri_pekerjaan,
        "istri_alamat": decrypt_or_empty(row.istri_alamat_enc),

        "tanggal_menikah": format_tanggal_indonesia(row.tanggal_menikah),
        "tempat_menikah": tempat_menikah,
        "suami_status_saat_menikah": row.suami_status_saat_menikah,
        "suami_umur_saat_menikah": row.suami_umur_saat_menikah,
        "istri_status_saat_menikah": row.istri_status_saat_menikah,
        "istri_umur_saat_menikah": row.istri_umur_saat_menikah,
        "wali_nikah": row.wali_nikah,
        "qabul_oleh": row.qabul_oleh,
        "saksi_1": row.saksi_1,
        "saksi_2": row.saksi_2,
        "mahar": row.mahar,

        "cantumkan_suket_kua": getattr(row, "cantumkan_suket_kua", "") or "",
        "nomor_suket_kua": getattr(row, "nomor_suket_kua", "") or "",
        "tanggal_suket_kua": format_tanggal_indonesia(getattr(row, "tanggal_suket_kua", "") or ""),
        "kecamatan_kua": getattr(row, "kecamatan_kua", "") or "",
        "kabupaten_kua": getattr(row, "kabupaten_kua", "") or "",
        "provinsi_kua": getattr(row, "provinsi_kua", "") or "",
        "suket_kua_text": _suket_kua_text(row),
        "kalimat_suket_kua": _suket_kua_text(row),
        "redaksi_suket_kua": _suket_kua_text(row),

        "alasan_itsbat": decrypt_or_empty(getattr(row, "alasan_itsbat_enc", "") or ""),
        "kepentingan_hukum": decrypt_or_empty(getattr(row, "kepentingan_hukum_enc", "") or ""),

        "jumlah_anak": row.jumlah_anak or "",
        "jumlah_anak_terbilang": row.jumlah_anak_terbilang or "",
        "anak_redaksi": _anak_redaksi(row),
        "redaksi_anak": _anak_redaksi(row),
        "daftar_anak": anak,
        "children": anak,

        "anak_nama": anak_pertama.get("nama", ""),
        "anak_jenis_kelamin": anak_pertama.get("jenis_kelamin", ""),
        "anak_tempat_lahir": anak_pertama.get("tempat_lahir", ""),
        "anak_tanggal_lahir": anak_pertama.get("tanggal_lahir", ""),
    }

    for i in range(1, 6):
        a = anak[i - 1] if len(anak) >= i else {}
        ctx[f"anak_{i}_nama"] = a.get("nama", "")
        ctx[f"anak_{i}_jenis_kelamin"] = a.get("jenis_kelamin", "")
        ctx[f"anak_{i}_tempat_lahir"] = a.get("tempat_lahir", "")
        ctx[f"anak_{i}_tanggal_lahir"] = a.get("tanggal_lahir", "")

    return ctx


def generate_docx_response(row):
    template_path = "word_templates/template_itsbat_nikah.docx"
    os.makedirs("output", exist_ok=True)

    doc = DocxTemplate(template_path)
    doc.render(build_context(row))

    random_id = uuid.uuid4().hex[:10]
    filename = f"permohonan_isbat_{safe_filename(row.suami_nama)}_{safe_filename(row.istri_nama)}_{random_id}.docx"
    output_path = os.path.join("output", filename)
    doc.save(output_path)

    return FileResponse(
        output_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=filename
    )
