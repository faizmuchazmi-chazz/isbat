# Daftar Variabel Template Permohonan Isbat Nikah

Patch ini menyesuaikan aplikasi dengan dua contoh permohonan resmi PA Rangkasbitung:

1. Format yang mencantumkan Surat Keterangan Nikah Tidak Tercatat dari KUA pada posita angka 1.
2. Format yang tidak mencantumkan surat KUA pada posita angka 1 dan memiliki lebih dari satu anak.

## Variabel umum

- `{{ tanggal_surat }}`
- `{{ nomor_permohonan }}`
- `{{ nama_pengadilan }}`
- `{{ kota_pengadilan }}`

## Pemohon I / Suami

- `{{ suami_nama }}`
- `{{ suami_nik }}`
- `{{ suami_umur }}`
- `{{ suami_agama }}`
- `{{ suami_pendidikan }}`
- `{{ suami_tempat_lahir }}`
- `{{ suami_tanggal_lahir }}`
- `{{ suami_pekerjaan }}`
- `{{ suami_alamat }}`
- `{{ suami_email }}`

## Pemohon II / Istri

- `{{ istri_nama }}`
- `{{ istri_nik }}`
- `{{ istri_umur }}`
- `{{ istri_agama }}`
- `{{ istri_pendidikan }}`
- `{{ istri_tempat_lahir }}`
- `{{ istri_tanggal_lahir }}`
- `{{ istri_pekerjaan }}`
- `{{ istri_alamat }}`

## Pernikahan

- `{{ tanggal_menikah }}`
- `{{ tempat_menikah }}`
- `{{ suami_status_saat_menikah }}`
- `{{ suami_umur_saat_menikah }}`
- `{{ istri_status_saat_menikah }}`
- `{{ istri_umur_saat_menikah }}`
- `{{ wali_nikah }}`
- `{{ qabul_oleh }}`
- `{{ saksi_1 }}`
- `{{ saksi_2 }}`
- `{{ mahar }}`

## KUA

- `{{ suket_kua_tersedia }}`
- `{{ suket_kua_kalimat }}`
- `{{ nomor_suket_kua }}`
- `{{ tanggal_suket_kua }}`
- `{{ kecamatan_kua }}`
- `{{ kabupaten_kua }}`
- `{{ provinsi_kua }}`
- `{{ alasan_itsbat }}`
- `{{ kepentingan_hukum }}`

## Anak

Patch ini menggunakan list `anak_list` agar bisa membuat daftar anak lebih dari satu.

Variabel ringkasan:

- `{{ jumlah_anak }}`
- `{{ jumlah_anak_terbilang }}`
- `{{ punya_anak }}`
- `{{ anak_tunggal }}`
- `{{ anak_banyak }}`

Loop anak pada template Word:

```jinja
{% for anak in anak_list %}
4.{{ loop.index }} {{ anak.nama }}, {{ anak.jenis_kelamin }}, lahir di {{ anak.tempat_lahir }}, pada tanggal {{ anak.tanggal_lahir }};
{% endfor %}
```

Variabel lama untuk anak pertama tetap tersedia:

- `{{ anak_nama }}`
- `{{ anak_jenis_kelamin }}`
- `{{ anak_tempat_lahir }}`
- `{{ anak_tanggal_lahir }}`

## Catatan penggunaan

- Jika surat tidak mencantumkan Surat Keterangan KUA pada posita angka 1, pilih `Tidak` pada field `suket_kua_tersedia`.
- Jika surat mencantumkan Surat Keterangan KUA, pilih `Ya`, lalu isi nomor dan tanggal surat.
- Untuk data anak, isi Anak 1, Anak 2, dan seterusnya sesuai kebutuhan. Jika tidak ada anak, kosongkan seluruh bagian anak.
- Jika database lokal lama masih digunakan, hapus `itsbat.db` saat uji coba lokal agar struktur tabel baru dibuat ulang.
