from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from datetime import datetime
from app.database import Base


class AdminUser(Base):
    __tablename__ = "admin_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(80), unique=True, index=True, nullable=False)
    full_name = Column(String(160), nullable=False)
    role = Column(String(40), default="admin", nullable=False)
    password_hash = Column(Text, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class PermohonanItsbat(Base):
    __tablename__ = "permohonan_itsbat"

    id = Column(Integer, primary_key=True, index=True)
    nomor_permohonan = Column(String(80), unique=True, index=True, nullable=False)

    nama_pengadilan = Column(String(160), nullable=False)
    kota_pengadilan = Column(String(120), nullable=False)

    suami_nama = Column(String(180), nullable=False)
    suami_nik_enc = Column(Text, nullable=False)
    suami_umur = Column(String(10), nullable=False)
    suami_agama = Column(String(50), nullable=False)
    suami_pendidikan = Column(String(100), nullable=False)
    suami_tempat_lahir = Column(String(120), nullable=False)
    suami_tanggal_lahir = Column(String(20), nullable=False)
    suami_pekerjaan = Column(String(120), nullable=False)
    suami_alamat_enc = Column(Text, nullable=False)
    suami_email_enc = Column(Text, nullable=True)

    istri_nama = Column(String(180), nullable=False)
    istri_nik_enc = Column(Text, nullable=False)
    istri_umur = Column(String(10), nullable=False)
    istri_agama = Column(String(50), nullable=False)
    istri_pendidikan = Column(String(100), nullable=False)
    istri_tempat_lahir = Column(String(120), nullable=False)
    istri_tanggal_lahir = Column(String(20), nullable=False)
    istri_pekerjaan = Column(String(120), nullable=False)
    istri_alamat_enc = Column(Text, nullable=False)

    tanggal_menikah = Column(String(20), nullable=False)
    tempat_menikah_enc = Column(Text, nullable=False)
    suami_status_saat_menikah = Column(String(80), nullable=False)
    suami_umur_saat_menikah = Column(String(10), nullable=False)
    istri_status_saat_menikah = Column(String(80), nullable=False)
    istri_umur_saat_menikah = Column(String(10), nullable=False)
    wali_nikah = Column(String(180), nullable=False)
    qabul_oleh = Column(String(180), nullable=False)
    saksi_1 = Column(String(180), nullable=False)
    saksi_2 = Column(String(180), nullable=False)
    mahar = Column(String(240), nullable=False)

    cantumkan_suket_kua = Column(String(10), default="tidak", nullable=False)
    nomor_suket_kua = Column(String(180), nullable=True)
    tanggal_suket_kua = Column(String(20), nullable=True)
    kecamatan_kua = Column(String(120), nullable=False)
    kabupaten_kua = Column(String(120), nullable=False)
    provinsi_kua = Column(String(120), nullable=False)

    alasan_itsbat_enc = Column(Text, nullable=False)
    kepentingan_hukum_enc = Column(Text, nullable=False)

    jumlah_anak = Column(String(10), nullable=True)
    jumlah_anak_terbilang = Column(String(50), nullable=True)

    anak_1_nama = Column(String(180), nullable=True)
    anak_1_jenis_kelamin = Column(String(30), nullable=True)
    anak_1_tempat_lahir = Column(String(120), nullable=True)
    anak_1_tanggal_lahir = Column(String(20), nullable=True)

    anak_2_nama = Column(String(180), nullable=True)
    anak_2_jenis_kelamin = Column(String(30), nullable=True)
    anak_2_tempat_lahir = Column(String(120), nullable=True)
    anak_2_tanggal_lahir = Column(String(20), nullable=True)

    anak_3_nama = Column(String(180), nullable=True)
    anak_3_jenis_kelamin = Column(String(30), nullable=True)
    anak_3_tempat_lahir = Column(String(120), nullable=True)
    anak_3_tanggal_lahir = Column(String(20), nullable=True)

    anak_4_nama = Column(String(180), nullable=True)
    anak_4_jenis_kelamin = Column(String(30), nullable=True)
    anak_4_tempat_lahir = Column(String(120), nullable=True)
    anak_4_tanggal_lahir = Column(String(20), nullable=True)

    anak_5_nama = Column(String(180), nullable=True)
    anak_5_jenis_kelamin = Column(String(30), nullable=True)
    anak_5_tempat_lahir = Column(String(120), nullable=True)
    anak_5_tanggal_lahir = Column(String(20), nullable=True)

    status = Column(String(30), default="baru", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
