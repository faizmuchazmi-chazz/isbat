from datetime import datetime
from math import ceil

from fastapi import FastAPI, Request, Depends, HTTPException, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.config import settings
from app.database import Base, engine, get_db, SessionLocal
from app.models import PermohonanItsbat, AdminUser
from app.crypto import encrypt_text, decrypt_text
from app.security import (
    require_admin,
    clean_text,
    validate_nik,
    create_admin_session,
    hash_password,
    verify_password,
    SESSION_COOKIE_NAME,
    SESSION_MAX_AGE_SECONDS,
)
from app.docx_service import generate_docx_response, format_tanggal_indonesia


Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME)
templates = Jinja2Templates(directory="app/templates")


def init_default_admin_user():
    db = SessionLocal()
    try:
        total_users = db.query(AdminUser).count()
        if total_users == 0:
            default_user = AdminUser(
                username=settings.ADMIN_USERNAME,
                full_name="Administrator",
                role="superadmin",
                password_hash=hash_password(settings.ADMIN_PASSWORD),
                is_active=True,
            )
            db.add(default_user)
            db.commit()
    finally:
        db.close()


init_default_admin_user()


def f(form, name, default=""):
    value = form.get(name)
    if value is None:
        return default
    return str(value).strip()


def child_field(form, i, suffix):
    return f(form, f"anak_{i}_{suffix}") or f(form, f"anak{i}_{suffix}")


def apply_permohonan_form(row: PermohonanItsbat, form):
    suami_nik = validate_nik(f(form, "suami_nik"))
    istri_nik = validate_nik(f(form, "istri_nik"))

    anak1_nama = child_field(form, 1, "nama") or f(form, "anak_nama")
    anak1_jk = child_field(form, 1, "jenis_kelamin") or f(form, "anak_jenis_kelamin")
    anak1_tempat = child_field(form, 1, "tempat_lahir") or f(form, "anak_tempat_lahir")
    anak1_tanggal = child_field(form, 1, "tanggal_lahir") or f(form, "anak_tanggal_lahir")

    row.nama_pengadilan = clean_text(f(form, "nama_pengadilan", "Rangkasbitung"), 160)
    row.kota_pengadilan = clean_text(f(form, "kota_pengadilan", "Rangkasbitung"), 120)

    row.suami_nama = clean_text(f(form, "suami_nama"), 180)
    row.suami_nik_enc = encrypt_text(suami_nik)
    row.suami_umur = clean_text(f(form, "suami_umur"), 10)
    row.suami_agama = clean_text(f(form, "suami_agama", "Islam"), 50)
    row.suami_pendidikan = clean_text(f(form, "suami_pendidikan"), 100)
    row.suami_tempat_lahir = clean_text(f(form, "suami_tempat_lahir"), 120)
    row.suami_tanggal_lahir = clean_text(f(form, "suami_tanggal_lahir"), 20)
    row.suami_pekerjaan = clean_text(f(form, "suami_pekerjaan"), 120)
    row.suami_alamat_enc = encrypt_text(clean_text(f(form, "suami_alamat"), 1200))
    row.suami_email_enc = (
        encrypt_text(clean_text(f(form, "suami_email"), 160))
        if f(form, "suami_email")
        else None
    )

    row.istri_nama = clean_text(f(form, "istri_nama"), 180)
    row.istri_nik_enc = encrypt_text(istri_nik)
    row.istri_umur = clean_text(f(form, "istri_umur"), 10)
    row.istri_agama = clean_text(f(form, "istri_agama", "Islam"), 50)
    row.istri_pendidikan = clean_text(f(form, "istri_pendidikan"), 100)
    row.istri_tempat_lahir = clean_text(f(form, "istri_tempat_lahir"), 120)
    row.istri_tanggal_lahir = clean_text(f(form, "istri_tanggal_lahir"), 20)
    row.istri_pekerjaan = clean_text(f(form, "istri_pekerjaan"), 120)
    row.istri_alamat_enc = encrypt_text(clean_text(f(form, "istri_alamat"), 1200))

    row.tanggal_menikah = clean_text(f(form, "tanggal_menikah"), 20)
    row.tempat_menikah_enc = encrypt_text(clean_text(f(form, "tempat_menikah"), 1500))
    row.suami_status_saat_menikah = clean_text(f(form, "suami_status_saat_menikah"), 80)
    row.suami_umur_saat_menikah = clean_text(f(form, "suami_umur_saat_menikah"), 10)
    row.istri_status_saat_menikah = clean_text(f(form, "istri_status_saat_menikah"), 80)
    row.istri_umur_saat_menikah = clean_text(f(form, "istri_umur_saat_menikah"), 10)
    row.wali_nikah = clean_text(f(form, "wali_nikah"), 180)
    row.qabul_oleh = clean_text(f(form, "qabul_oleh", "Pemohon I"), 180)
    row.saksi_1 = clean_text(f(form, "saksi_1"), 180)
    row.saksi_2 = clean_text(f(form, "saksi_2"), 180)
    row.mahar = clean_text(f(form, "mahar"), 240)

    row.cantumkan_suket_kua = clean_text(f(form, "cantumkan_suket_kua", "tidak"), 10)
    row.nomor_suket_kua = clean_text(f(form, "nomor_suket_kua"), 180)
    row.tanggal_suket_kua = clean_text(f(form, "tanggal_suket_kua"), 20)
    row.kecamatan_kua = clean_text(f(form, "kecamatan_kua", "Rangkasbitung"), 120)
    row.kabupaten_kua = clean_text(f(form, "kabupaten_kua", "Lebak"), 120)
    row.provinsi_kua = clean_text(f(form, "provinsi_kua", "Banten"), 120)

    row.alasan_itsbat_enc = encrypt_text(clean_text(f(form, "alasan_itsbat"), 2000))
    row.kepentingan_hukum_enc = encrypt_text(
        clean_text(
            f(
                form,
                "kepentingan_hukum",
                "kepentingan hukum lainnya yang berkaitan dengan perkawinan Para Pemohon",
            ),
            2000,
        )
    )

    row.jumlah_anak = clean_text(f(form, "jumlah_anak"), 10)
    row.jumlah_anak_terbilang = clean_text(f(form, "jumlah_anak_terbilang"), 50)

    row.anak_1_nama = clean_text(anak1_nama, 180)
    row.anak_1_jenis_kelamin = clean_text(anak1_jk, 30)
    row.anak_1_tempat_lahir = clean_text(anak1_tempat, 120)
    row.anak_1_tanggal_lahir = clean_text(anak1_tanggal, 20)

    for i in range(2, 6):
        setattr(row, f"anak_{i}_nama", clean_text(child_field(form, i, "nama"), 180))
        setattr(
            row,
            f"anak_{i}_jenis_kelamin",
            clean_text(child_field(form, i, "jenis_kelamin"), 30),
        )
        setattr(
            row,
            f"anak_{i}_tempat_lahir",
            clean_text(child_field(form, i, "tempat_lahir"), 120),
        )
        setattr(
            row,
            f"anak_{i}_tanggal_lahir",
            clean_text(child_field(form, i, "tanggal_lahir"), 20),
        )

    if f(form, "status"):
        row.status = clean_text(f(form, "status", "baru"), 30)


def build_permohonan_edit_data(row: PermohonanItsbat):
    return {
        "suami_nik": decrypt_text(row.suami_nik_enc),
        "suami_alamat": decrypt_text(row.suami_alamat_enc),
        "suami_email": decrypt_text(row.suami_email_enc) if row.suami_email_enc else "",
        "istri_nik": decrypt_text(row.istri_nik_enc),
        "istri_alamat": decrypt_text(row.istri_alamat_enc),
        "tempat_menikah": decrypt_text(row.tempat_menikah_enc),
        "alasan_itsbat": decrypt_text(row.alasan_itsbat_enc),
        "kepentingan_hukum": decrypt_text(row.kepentingan_hukum_enc),
    }


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(
        "login.html",
        {
            "request": request,
            "app_name": settings.APP_NAME,
            "error": None,
        },
    )


@app.post("/login")
def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    user = db.query(AdminUser).filter(AdminUser.username == username.strip()).first()

    if not user or not user.is_active or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "app_name": settings.APP_NAME,
                "error": "Nama pengguna atau sandi tidak sesuai.",
            },
            status_code=401,
        )

    response = RedirectResponse(url="/admin", status_code=303)
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=create_admin_session(user.username),
        max_age=SESSION_MAX_AGE_SECONDS,
        httponly=True,
        samesite="lax",
        secure=False,
    )
    return response


@app.get("/logout")
def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie(SESSION_COOKIE_NAME)
    return response


@app.get("/", response_class=HTMLResponse)
def form_page(request: Request):
    return templates.TemplateResponse(
        "form.html",
        {
            "request": request,
            "app_name": settings.APP_NAME,
        },
    )


@app.post("/permohonan")
async def create_permohonan(request: Request, db: Session = Depends(get_db)):
    form = await request.form()

    count_today = db.query(PermohonanItsbat).count() + 1
    nomor = f"ITSBAT-{datetime.now().strftime('%Y%m%d')}-{count_today:04d}"

    row = PermohonanItsbat(
        nomor_permohonan=nomor,
        nama_pengadilan="",
        kota_pengadilan="",
        suami_nama="",
        suami_nik_enc="",
        suami_umur="",
        suami_agama="",
        suami_pendidikan="",
        suami_tempat_lahir="",
        suami_tanggal_lahir="",
        suami_pekerjaan="",
        suami_alamat_enc="",
        istri_nama="",
        istri_nik_enc="",
        istri_umur="",
        istri_agama="",
        istri_pendidikan="",
        istri_tempat_lahir="",
        istri_tanggal_lahir="",
        istri_pekerjaan="",
        istri_alamat_enc="",
        tanggal_menikah="",
        tempat_menikah_enc="",
        suami_status_saat_menikah="",
        suami_umur_saat_menikah="",
        istri_status_saat_menikah="",
        istri_umur_saat_menikah="",
        wali_nikah="",
        qabul_oleh="",
        saksi_1="",
        saksi_2="",
        mahar="",
        kecamatan_kua="",
        kabupaten_kua="",
        provinsi_kua="",
        alasan_itsbat_enc="",
        kepentingan_hukum_enc="",
    )

    apply_permohonan_form(row, form)

    db.add(row)
    db.commit()
    db.refresh(row)

    return RedirectResponse(url=f"/permohonan/{row.id}/download", status_code=303)


@app.get("/permohonan/{permohonan_id}/download")
def download_permohonan(permohonan_id: int, db: Session = Depends(get_db)):
    row = db.query(PermohonanItsbat).filter(PermohonanItsbat.id == permohonan_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Permohonan tidak ditemukan.")
    return generate_docx_response(row)


@app.get("/admin", response_class=HTMLResponse)
def admin_list(
    request: Request,
    db: Session = Depends(get_db),
    admin: str = Depends(require_admin),
    page: int = 1,
    per_page: int = 25,
    q: str = "",
    status: str = "semua",
):
    allowed_per_page = [10, 25, 50, 100]
    if per_page not in allowed_per_page:
        per_page = 25

    if page < 1:
        page = 1

    q = (q or "").strip()
    status = (status or "semua").strip().lower()

    query = db.query(PermohonanItsbat)

    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(
                PermohonanItsbat.nomor_permohonan.ilike(like),
                PermohonanItsbat.suami_nama.ilike(like),
                PermohonanItsbat.istri_nama.ilike(like),
                PermohonanItsbat.status.ilike(like),
            )
        )

    allowed_status = ["semua", "baru", "diproses", "selesai", "arsip"]
    if status not in allowed_status:
        status = "semua"

    if status != "semua":
        query = query.filter(PermohonanItsbat.status == status)

    total_rows = query.count()
    total_pages = max(ceil(total_rows / per_page), 1)

    if page > total_pages:
        page = total_pages

    offset = (page - 1) * per_page
    rows = (
        query.order_by(PermohonanItsbat.created_at.desc())
        .offset(offset)
        .limit(per_page)
        .all()
    )

    return templates.TemplateResponse(
        "admin_list.html",
        {
            "request": request,
            "rows": rows,
            "admin": admin,
            "format_tanggal": format_tanggal_indonesia,
            "page": page,
            "per_page": per_page,
            "allowed_per_page": allowed_per_page,
            "q": q,
            "status_filter": status,
            "allowed_status": allowed_status,
            "total_rows": total_rows,
            "total_pages": total_pages,
            "start_index": offset + 1 if total_rows > 0 else 0,
            "end_index": min(offset + len(rows), total_rows),
        },
    )


@app.post("/admin/permohonan/{permohonan_id}/change_status")
def admin_change_status(
    permohonan_id: int,
    status: str = Form(...),
    db: Session = Depends(get_db),
    admin: str = Depends(require_admin),
):
    allowed_status = ["baru", "diproses", "selesai", "arsip"]

    if status not in allowed_status:
        raise HTTPException(status_code=400, detail="Status tidak valid.")

    row = db.query(PermohonanItsbat).filter(PermohonanItsbat.id == permohonan_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Permohonan tidak ditemukan.")

    row.status = status
    db.commit()

    return RedirectResponse(url="/admin", status_code=303)


@app.get("/admin/permohonan/{permohonan_id}", response_class=HTMLResponse)
def admin_detail(
    request: Request,
    permohonan_id: int,
    db: Session = Depends(get_db),
    admin: str = Depends(require_admin),
):
    row = db.query(PermohonanItsbat).filter(PermohonanItsbat.id == permohonan_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Permohonan tidak ditemukan.")

    return templates.TemplateResponse(
        "admin_detail.html",
        {
            "request": request,
            "row": row,
            "data": build_permohonan_edit_data(row),
            "admin": admin,
            "format_tanggal": format_tanggal_indonesia,
        },
    )


@app.get("/admin/permohonan/{permohonan_id}/edit", response_class=HTMLResponse)
def admin_permohonan_edit_page(
    request: Request,
    permohonan_id: int,
    db: Session = Depends(get_db),
    admin: str = Depends(require_admin),
):
    row = db.query(PermohonanItsbat).filter(PermohonanItsbat.id == permohonan_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Permohonan tidak ditemukan.")

    return templates.TemplateResponse(
        "admin_permohonan_edit.html",
        {
            "request": request,
            "row": row,
            "data": build_permohonan_edit_data(row),
            "admin": admin,
            "error": None,
        },
    )


@app.post("/admin/permohonan/{permohonan_id}/edit", response_class=HTMLResponse)
async def admin_permohonan_edit_submit(
    request: Request,
    permohonan_id: int,
    db: Session = Depends(get_db),
    admin: str = Depends(require_admin),
):
    row = db.query(PermohonanItsbat).filter(PermohonanItsbat.id == permohonan_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Permohonan tidak ditemukan.")

    form = await request.form()

    try:
        apply_permohonan_form(row, form)
        db.commit()
    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        return templates.TemplateResponse(
            "admin_permohonan_edit.html",
            {
                "request": request,
                "row": row,
                "data": build_permohonan_edit_data(row),
                "admin": admin,
                "error": f"Gagal menyimpan perubahan: {exc}",
            },
            status_code=500,
        )

    return RedirectResponse(url=f"/admin/permohonan/{row.id}", status_code=303)


@app.get("/admin/users", response_class=HTMLResponse)
def admin_users(
    request: Request,
    db: Session = Depends(get_db),
    admin: str = Depends(require_admin),
):
    users = db.query(AdminUser).order_by(AdminUser.created_at.desc()).all()
    return templates.TemplateResponse(
        "admin_users.html",
        {
            "request": request,
            "users": users,
            "admin": admin,
            "error": None,
            "success": None,
        },
    )


@app.get("/admin/users/create", response_class=HTMLResponse)
def admin_user_create_page(
    request: Request,
    admin: str = Depends(require_admin),
):
    return templates.TemplateResponse(
        "admin_user_form.html",
        {
            "request": request,
            "admin": admin,
            "error": None,
        },
    )


@app.post("/admin/users/create", response_class=HTMLResponse)
def admin_user_create_submit(
    request: Request,
    full_name: str = Form(...),
    username: str = Form(...),
    password: str = Form(...),
    role: str = Form("admin"),
    db: Session = Depends(get_db),
    admin: str = Depends(require_admin),
):
    username = username.strip()

    if len(username) < 4:
        return templates.TemplateResponse(
            "admin_user_form.html",
            {
                "request": request,
                "admin": admin,
                "error": "Username minimal 4 karakter.",
            },
            status_code=400,
        )

    if len(password) < 8:
        return templates.TemplateResponse(
            "admin_user_form.html",
            {
                "request": request,
                "admin": admin,
                "error": "Password minimal 8 karakter.",
            },
            status_code=400,
        )

    exists = db.query(AdminUser).filter(AdminUser.username == username).first()
    if exists:
        return templates.TemplateResponse(
            "admin_user_form.html",
            {
                "request": request,
                "admin": admin,
                "error": "Username sudah digunakan.",
            },
            status_code=400,
        )

    user = AdminUser(
        username=clean_text(username, 80),
        full_name=clean_text(full_name, 160),
        role=clean_text(role, 40),
        password_hash=hash_password(password),
        is_active=True,
    )
    db.add(user)
    db.commit()

    return RedirectResponse(url="/admin/users", status_code=303)


@app.get("/admin/users/{user_id}/edit", response_class=HTMLResponse)
def admin_user_edit_page(
    request: Request,
    user_id: int,
    db: Session = Depends(get_db),
    admin: str = Depends(require_admin),
):
    user = db.query(AdminUser).filter(AdminUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan.")

    return templates.TemplateResponse(
        "admin_user_edit.html",
        {
            "request": request,
            "admin": admin,
            "user": user,
            "error": None,
        },
    )


@app.post("/admin/users/{user_id}/edit", response_class=HTMLResponse)
def admin_user_edit_submit(
    request: Request,
    user_id: int,
    full_name: str = Form(...),
    username: str = Form(...),
    role: str = Form("admin"),
    password: str = Form(""),
    is_active: str = Form("off"),
    db: Session = Depends(get_db),
    admin: str = Depends(require_admin),
):
    user = db.query(AdminUser).filter(AdminUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan.")

    username = username.strip()

    if len(username) < 4:
        return templates.TemplateResponse(
            "admin_user_edit.html",
            {
                "request": request,
                "admin": admin,
                "user": user,
                "error": "Username minimal 4 karakter.",
            },
            status_code=400,
        )

    exists = (
        db.query(AdminUser)
        .filter(AdminUser.username == username, AdminUser.id != user.id)
        .first()
    )
    if exists:
        return templates.TemplateResponse(
            "admin_user_edit.html",
            {
                "request": request,
                "admin": admin,
                "user": user,
                "error": "Username sudah digunakan oleh user lain.",
            },
            status_code=400,
        )

    if password.strip() and len(password.strip()) < 8:
        return templates.TemplateResponse(
            "admin_user_edit.html",
            {
                "request": request,
                "admin": admin,
                "user": user,
                "error": "Password baru minimal 8 karakter.",
            },
            status_code=400,
        )

    if user.username == admin:
        active_value = True
    else:
        active_value = is_active == "on"

    user.full_name = clean_text(full_name, 160)
    user.username = clean_text(username, 80)
    user.role = clean_text(role, 40)
    user.is_active = active_value

    if password.strip():
        user.password_hash = hash_password(password.strip())

    db.commit()

    return RedirectResponse(url="/admin/users", status_code=303)


@app.post("/admin/users/{user_id}/toggle")
def admin_user_toggle(
    user_id: int,
    db: Session = Depends(get_db),
    admin: str = Depends(require_admin),
):
    user = db.query(AdminUser).filter(AdminUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan.")

    if user.username == admin:
        return RedirectResponse(url="/admin/users", status_code=303)

    user.is_active = not user.is_active
    db.commit()
    return RedirectResponse(url="/admin/users", status_code=303)


@app.post("/admin/users/{user_id}/delete")
def admin_user_delete(
    user_id: int,
    db: Session = Depends(get_db),
    admin: str = Depends(require_admin),
):
    user = db.query(AdminUser).filter(AdminUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan.")

    if user.username == admin:
        return RedirectResponse(url="/admin/users", status_code=303)

    active_count = db.query(AdminUser).filter(AdminUser.is_active == True).count()
    if user.is_active and active_count <= 1:
        return RedirectResponse(url="/admin/users", status_code=303)

    db.delete(user)
    db.commit()
    return RedirectResponse(url="/admin/users", status_code=303)


@app.get("/health")
def health():
    return {"status": "ok"}
