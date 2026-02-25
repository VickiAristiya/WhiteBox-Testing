import pytest
from datetime import datetime, timedelta
from app import validate_nama, validate_nominal, validate_tanggal, hitung_total


# ======================================================
# 1️⃣ TEST validate_nama()
# ======================================================

def test_nama_kosong():
    valid, _ = validate_nama("")
    assert valid == False

def test_nama_terlalu_panjang():
    valid, _ = validate_nama("A" * 60)
    assert valid == False

def test_nama_karakter_invalid():
    valid, _ = validate_nama("Nama@123")
    assert valid == False

def test_nama_valid():
    valid, _ = validate_nama("Target1")
    assert valid == True


# ======================================================
# 2️⃣ TEST validate_nominal()
# ======================================================

def test_nominal_bukan_angka():
    valid, _ = validate_nominal("abc")
    assert valid == False

def test_nominal_kurang_minimum():
    valid, _ = validate_nominal("50000")
    assert valid == False

def test_nominal_lebih_maksimum():
    valid, _ = validate_nominal("200000000")
    assert valid == False

def test_nominal_valid():
    valid, nominal = validate_nominal("500000")
    assert valid == True
    assert nominal == 500000


# ======================================================
# 3️⃣ TEST validate_tanggal()
# ======================================================

def test_tanggal_format_salah():
    valid, _ = validate_tanggal("2026/01/01")
    assert valid == False

def test_tanggal_kurang_dari_hari_ini():
    kemarin = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    valid, _ = validate_tanggal(kemarin)
    assert valid == False

def test_tanggal_lebih_dari_setahun():
    dua_tahun = (datetime.now() + timedelta(days=730)).strftime("%Y-%m-%d")
    valid, _ = validate_tanggal(dua_tahun)
    assert valid == False

def test_tanggal_valid():
    hari_ini = datetime.now().strftime("%Y-%m-%d")
    valid, _ = validate_tanggal(hari_ini)
    assert valid == True


# ======================================================
# 4️⃣ TEST hitung_total()
# ======================================================

def test_error_asuransi_dana_darurat():
    hasil = hitung_total(1000000, 12, "Premium", True, "Dana Darurat")
    assert hasil["error_asuransi"] == True

def test_diskon_premium():
    hasil = hitung_total(1000000, 12, "Premium", False, "Gadget")
    assert hasil["diskon"] == 100000
    assert hasil["error_asuransi"] == False

def test_biaya_asuransi():
    hasil = hitung_total(1000000, 6, "Reguler", True, "Gadget")
    assert hasil["biaya_asuransi"] == 50000

def test_normal():
    hasil = hitung_total(1000000, 6, "Reguler", False, "Gadget")
    assert hasil["diskon"] == 0
    assert hasil["biaya_asuransi"] == 0

# ======================================================
# 5️⃣ TEST ROUTE FLASK
# ======================================================

from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


# ---------- Test Halaman Index ----------
def test_index_page(client):
    response = client.get('/')
    assert response.status_code == 200


# ---------- Test List Target ----------
def test_list_targets_page(client):
    response = client.get('/list')
    assert response.status_code == 200


# ---------- Test Create - Invalid Nama ----------
def test_create_invalid_nama(client):
    response = client.post('/create', data={
        "nama": "",
        "kategori": "Gadget",
        "nominal": "500000",
        "jangka_waktu": "6",
        "tanggal_mulai": "2026-03-01",
        "status": "Reguler"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Nama target wajib diisi" in response.data


# ---------- Test Create - Valid Input ----------
def test_create_valid(client):
    response = client.post('/create', data={
        "nama": "Target1",
        "kategori": "Gadget",
        "nominal": "500000",
        "jangka_waktu": "6",
        "tanggal_mulai": "2026-03-01",
        "status": "Reguler"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Target Berhasil Dibuat" in response.data