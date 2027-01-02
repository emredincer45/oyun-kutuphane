import sqlite3

from app import app, form_hatasi, odemeyi_isle, oyun_sahibi_mi, verileri_sifirla

app.config["VERITABANI"] = "test.db"
verileri_sifirla()


def uye_ac(eposta):
    client = app.test_client()
    form = {"ad": "Emre", "eposta": eposta, "sifre": "12345678"}
    client.post("/kayit", data=form)

    baglanti = sqlite3.connect("test.db")
    satir = baglanti.execute(
        "SELECT id FROM kullanicilar WHERE eposta = ?", (eposta,)
    ).fetchone()
    baglanti.close()
    return satir[0]


def test_giris_yapmadan_satin_alinmaz():
    client = app.test_client()
    yanit = client.post("/oyun/1/satin-al")
    assert yanit.location == "/giris"


def test_basarili_odeme_oyunu_ekler():
    uye = uye_ac("o1@deneme.com")
    sonuc = {"paymentStatus": "SUCCESS", "basketId": f"{uye}-1"}
    assert odemeyi_isle(sonuc)
    assert oyun_sahibi_mi(uye, 1)


def test_basarisiz_odeme_eklemez():
    uye = uye_ac("o2@deneme.com")
    sonuc = {"paymentStatus": "FAILURE", "basketId": f"{uye}-1"}
    assert not odemeyi_isle(sonuc)
    assert not oyun_sahibi_mi(uye, 1)


def test_fiyat_sifir_olamaz():
    hata = form_hatasi("Oyun", "Açıklama", "0", None, None)
    assert hata == "Fiyat 1 veya daha büyük bir sayı olmalı."
