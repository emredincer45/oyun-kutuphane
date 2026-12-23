import sqlite3

from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = "oyunkutuphanesi123"
app.config["VERITABANI"] = "oyun.db"

OYUNLAR = [
    {
        "id": 1,
        "ad": "Sis Hattı",
        "aciklama": "Son tren gittikten sonra istasyonun ışıkları yeniden yandı.",
        "fiyat": 49,
        "resim": "sis.webp",
    },
    {
        "id": 2,
        "ad": "Gece Vardiyası",
        "aciklama": "Yağmurlu bir gecede son paketi gün doğmadan limana yetiştir.",
        "fiyat": 39,
        "resim": "gece.webp",
    },
    {
        "id": 3,
        "ad": "Kızıl Ufuk",
        "aciklama": "Kum fırtınasında kaybolan araştırma istasyonunu bul.",
        "fiyat": 59,
        "resim": "kizil.webp",
    },
    {
        "id": 4,
        "ad": "Kayıp Atlas",
        "aciklama": "Eski haritanın eksik parçalarını ormandaki kalıntılarda ara.",
        "fiyat": 45,
        "resim": "atlas.webp",
    },
]


def baglan():
    baglanti = sqlite3.connect(app.config["VERITABANI"])
    baglanti.row_factory = sqlite3.Row
    return baglanti


def tablolari_kur():
    baglanti = baglan()
    baglanti.execute(
        """
        CREATE TABLE IF NOT EXISTS kullanicilar (
            id INTEGER PRIMARY KEY,
            ad TEXT,
            eposta TEXT UNIQUE,
            sifre TEXT,
            yonetici INTEGER DEFAULT 0
        )
        """
    )
    baglanti.commit()
    baglanti.close()


def verileri_sifirla():
    baglanti = baglan()
    baglanti.execute("DROP TABLE IF EXISTS kullanicilar")
    baglanti.commit()
    baglanti.close()
    tablolari_kur()


@app.get("/")
def ana_sayfa():
    return render_template("index.html", oyunlar=OYUNLAR)


@app.get("/arama")
def arama():
    aranan = request.args.get("q", "").strip()
    bulunanlar = []
    for oyun in OYUNLAR:
        if aranan.lower() in oyun["ad"].lower():
            bulunanlar.append(oyun)
    return render_template("arama.html", aranan=aranan, oyunlar=bulunanlar)


@app.get("/oyun/<int:oyun_id>")
def oyun_sayfasi(oyun_id):
    for oyun in OYUNLAR:
        if oyun["id"] == oyun_id:
            return render_template("oyun.html", oyun=oyun)
    return render_template("bulunamadi.html"), 404


@app.get("/kutuphanem")
def kutuphanem():
    return render_template("kutuphanem.html")


@app.get("/hesabim")
def hesabim():
    return render_template("hesabim.html")


@app.get("/hakkinda")
def hakkinda():
    return render_template("hakkinda.html")


@app.get("/giris")
def giris_formu():
    return render_template("giris.html")


@app.get("/kayit")
def kayit_formu():
    return render_template("kayit.html")


@app.get("/yonetim")
def yonetim():
    return render_template("yonetim.html", oyunlar=OYUNLAR)


@app.get("/oyun-ekle")
def oyun_ekle_formu():
    return render_template("oyun-ekle.html")


@app.get("/oyun-sil")
def oyun_sil_sayfasi():
    return render_template("oyun-sil.html", oyunlar=OYUNLAR)


@app.post("/kayit")
def kayit_ol():
    ad = request.form.get("ad", "").strip()
    eposta = request.form.get("eposta", "").strip().lower()
    sifre = request.form.get("sifre", "")

    if ad == "" or eposta == "":
        hata = "Ad ve e-posta boş olamaz."
        return render_template("kayit.html", hata=hata, ad=ad, eposta=eposta), 400
    if len(sifre) < 8:
        hata = "Şifre en az 8 karakter olmalı."
        return render_template("kayit.html", hata=hata, ad=ad, eposta=eposta), 400

    baglanti = baglan()
    eski = baglanti.execute(
        "SELECT id FROM kullanicilar WHERE eposta = ?", (eposta,)
    ).fetchone()
    if eski:
        baglanti.close()
        hata = "Bu e-posta zaten kayıtlı."
        return render_template("kayit.html", hata=hata, ad=ad, eposta=eposta), 400

    baglanti.execute(
        "INSERT INTO kullanicilar (ad, eposta, sifre) VALUES (?, ?, ?)",
        (ad, eposta, generate_password_hash(sifre)),
    )
    baglanti.commit()
    baglanti.close()
    return redirect(url_for("giris_formu", yeni=1))


@app.post("/giris")
def giris_yap():
    eposta = request.form.get("eposta", "").strip().lower()
    sifre = request.form.get("sifre", "")

    baglanti = baglan()
    kullanici = baglanti.execute(
        "SELECT * FROM kullanicilar WHERE eposta = ?", (eposta,)
    ).fetchone()
    baglanti.close()

    if kullanici is None or not check_password_hash(kullanici["sifre"], sifre):
        hata = "E-posta veya şifre hatalı."
        return render_template("giris.html", hata=hata, eposta=eposta), 401

    session["kullanici_id"] = kullanici["id"]
    session["ad"] = kullanici["ad"]
    session["eposta"] = kullanici["eposta"]
    session["yonetici"] = kullanici["yonetici"]
    return redirect(url_for("ana_sayfa"))


@app.post("/cikis")
def cikis():
    session.clear()
    return redirect(url_for("ana_sayfa"))


if __name__ == "__main__":
    tablolari_kur()
    app.run(debug=True)
