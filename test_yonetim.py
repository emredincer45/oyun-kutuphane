import io
import sqlite3

import pytest

from app import app, verileri_sifirla
from yonetici_yap import yonetici_yap

app.config["VERITABANI"] = "test.db"
verileri_sifirla()


def giris_yapmis_client(eposta, yonetici):
    client = app.test_client()
    form = {"ad": "Emre", "eposta": eposta, "sifre": "12345678"}
    client.post("/kayit", data=form)
    if yonetici:
        yonetici_yap(eposta, "test.db")
    client.post("/giris", data=form)
    return client


def oyun_formu(ad):
    return {"ad": ad, "aciklama": "Deneme oyunu", "fiyat": "25"}


def son_oyun_id():
    baglanti = sqlite3.connect("test.db")
    satir = baglanti.execute("SELECT MAX(id) FROM oyunlar").fetchone()
    baglanti.close()
    return satir[0]


def test_normal_uye_yonetimi_acamaz():
    client = giris_yapmis_client("uye@deneme.com", False)
    assert client.get("/yonetim").status_code == 403
    assert client.get("/oyun-ekle").status_code == 403
    yanit = client.post("/oyun-ekle", data=oyun_formu("Olmaz"))
    assert yanit.status_code == 403


def test_giris_yapmayan_oyun_silemez():
    client = app.test_client()
    assert client.post("/oyun/1/sil").status_code == 403
    assert client.get("/oyun/1").status_code == 200


def test_yonetici_oyun_ekler():
    client = giris_yapmis_client("admin1@deneme.com", True)
    form = oyun_formu("Yeni Oyun")
    yanit = client.post("/oyun-ekle", data=form, follow_redirects=True)
    assert yanit.status_code == 200
    assert "<h1>Yeni Oyun</h1>" in yanit.get_data(as_text=True)


def test_resim_ve_oyun_dosyasi_yukleme():
    client = giris_yapmis_client("admin2@deneme.com", True)
    form = oyun_formu("Resimli Oyun")
    form["resim"] = (io.BytesIO(b"resim"), "deneme.png")
    form["dosya"] = (io.BytesIO(b"zip"), "deneme.zip")
    yanit = client.post("/oyun-ekle", data=form, follow_redirects=True)
    assert "yuklenen/deneme.png" in yanit.get_data(as_text=True)


@pytest.mark.parametrize("alan, deger", [("ad", ""), ("fiyat", "on lira")])
def test_hatali_form(alan, deger):
    client = giris_yapmis_client(f"{alan}@deneme.com", True)
    form = oyun_formu("Hatalı Oyun")
    form[alan] = deger
    yanit = client.post("/oyun-ekle", data=form)
    assert yanit.status_code == 400


def test_exe_dosyasi_kabul_edilmez():
    client = giris_yapmis_client("admin3@deneme.com", True)
    form = oyun_formu("Exe Oyun")
    form["dosya"] = (io.BytesIO(b"x"), "oyun.exe")
    yanit = client.post("/oyun-ekle", data=form)
    assert yanit.status_code == 400


def test_yonetici_oyun_siler():
    client = giris_yapmis_client("admin4@deneme.com", True)
    client.post("/oyun-ekle", data=oyun_formu("Silinecek"))
    oyun_id = son_oyun_id()
    client.post(f"/oyun/{oyun_id}/sil")
    assert client.get(f"/oyun/{oyun_id}").status_code == 404


def test_arama():
    client = app.test_client()
    html = client.get("/arama?q=Atlas").get_data(as_text=True)
    assert "Kayıp Atlas" in html
    assert "Gece Vardiyası" not in html
