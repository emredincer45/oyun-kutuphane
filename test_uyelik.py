import sqlite3

import pytest

from app import app, verileri_sifirla

app.config["VERITABANI"] = "test.db"
verileri_sifirla()


def kayit_ol(client, ad, eposta, sifre):
    form = {"ad": ad, "eposta": eposta, "sifre": sifre}
    return client.post("/kayit", data=form)


def test_sayfalar_aciliyor():
    client = app.test_client()
    for adres in ["/", "/kayit", "/giris", "/hakkinda"]:
        assert client.get(adres).status_code == 200


def test_kayit_ve_giris():
    client = app.test_client()
    yanit = kayit_ol(client, "Furkan", "furkan@deneme.com", "12345678")
    assert yanit.status_code == 302

    form = {"eposta": "furkan@deneme.com", "sifre": "12345678"}
    yanit = client.post("/giris", data=form, follow_redirects=True)
    assert "Hesabım (Furkan)" in yanit.get_data(as_text=True)


def test_sifre_duz_yazi_kaydedilmiyor():
    client = app.test_client()
    kayit_ol(client, "Ayse", "ayse@deneme.com", "gizlisifre")

    baglanti = sqlite3.connect("test.db")
    satir = baglanti.execute(
        "SELECT sifre FROM kullanicilar WHERE eposta = ?", ("ayse@deneme.com",)
    ).fetchone()
    baglanti.close()
    assert satir[0] != "gizlisifre"


def test_ayni_eposta_ile_iki_kayit_olmaz():
    client = app.test_client()
    kayit_ol(client, "Ali", "ali@deneme.com", "12345678")
    yanit = kayit_ol(client, "Veli", "ali@deneme.com", "12345678")
    assert yanit.status_code == 400
    assert "zaten kayıtlı" in yanit.get_data(as_text=True)


@pytest.mark.parametrize(
    "ad, eposta, sifre",
    [
        ("", "bos@deneme.com", "12345678"),
        ("Ali", "", "12345678"),
        ("Ali", "kisa@deneme.com", "1234567"),
    ],
)
def test_hatali_kayit(ad, eposta, sifre):
    client = app.test_client()
    yanit = kayit_ol(client, ad, eposta, sifre)
    assert yanit.status_code == 400


def test_yanlis_sifre_ile_giris_olmaz():
    client = app.test_client()
    kayit_ol(client, "Can", "can@deneme.com", "12345678")
    form = {"eposta": "can@deneme.com", "sifre": "yanlis123"}
    yanit = client.post("/giris", data=form)
    assert yanit.status_code == 401
    assert "hatalı" in yanit.get_data(as_text=True)


def test_cikis_yapinca_oturum_kapaniyor():
    client = app.test_client()
    kayit_ol(client, "Ece", "ece@deneme.com", "12345678")
    client.post("/giris", data={"eposta": "ece@deneme.com", "sifre": "12345678"})
    client.post("/cikis")
    html = client.get("/").get_data(as_text=True)
    assert "Hesabım (Ece)" not in html
    assert "Giriş yap" in html
