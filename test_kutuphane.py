import io
import sqlite3

from app import app, kutuphaneye_ekle, verileri_sifirla
from yonetici_yap import yonetici_yap

app.config["VERITABANI"] = "test.db"
verileri_sifirla()


def uye_client(eposta, yonetici=False):
    client = app.test_client()
    form = {"ad": "Furkan", "eposta": eposta, "sifre": "12345678"}
    client.post("/kayit", data=form)
    if yonetici:
        yonetici_yap(eposta, "test.db")
    client.post("/giris", data=form)
    return client


def uye_id(eposta):
    baglanti = sqlite3.connect("test.db")
    satir = baglanti.execute(
        "SELECT id FROM kullanicilar WHERE eposta = ?", (eposta,)
    ).fetchone()
    baglanti.close()
    return satir[0]


def son_oyun_id():
    baglanti = sqlite3.connect("test.db")
    satir = baglanti.execute("SELECT MAX(id) FROM oyunlar").fetchone()
    baglanti.close()
    return satir[0]


def test_giris_yapmayan_indiremez():
    client = app.test_client()
    assert client.get("/indir/1").status_code == 403


def test_satin_almayan_indiremez():
    client = uye_client("k1@deneme.com")
    assert client.get("/indir/1").status_code == 403


def test_sahibi_indirebilir():
    client = uye_client("k2@deneme.com")
    kutuphaneye_ekle(uye_id("k2@deneme.com"), 1)
    yanit = client.get("/indir/1")
    assert yanit.status_code == 200
    assert "attachment" in yanit.headers["Content-Disposition"]


def test_kutuphanede_gorunur_ve_cikarilir():
    client = uye_client("k3@deneme.com")
    kutuphaneye_ekle(uye_id("k3@deneme.com"), 2)
    assert "Gece Vardiyası" in client.get("/kutuphanem").get_data(as_text=True)

    client.post("/kutuphane/2/cikar")
    assert "Kütüphanen şu an boş" in client.get("/kutuphanem").get_data(as_text=True)


def test_yuklenen_dosya_iner_ve_silinince_duser():
    client = uye_client("k4@deneme.com", yonetici=True)
    form = {"ad": "Dosyalı Oyun", "aciklama": "Deneme", "fiyat": "10"}
    form["dosya"] = (io.BytesIO(b"benim oyunum"), "oyun.jpg")
    client.post("/oyun-ekle", data=form)
    oyun_id = son_oyun_id()
    kutuphaneye_ekle(uye_id("k4@deneme.com"), oyun_id)
    assert client.get(f"/indir/{oyun_id}").data == b"benim oyunum"

    client.post(f"/oyun/{oyun_id}/sil")
    assert client.get(f"/indir/{oyun_id}").status_code == 403
