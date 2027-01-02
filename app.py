import os
import sqlite3
import time

from flask import (
    Flask,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from odeme import odeme_baslat, odeme_sorgula

app = Flask(__name__)
app.secret_key = os.environ.get("GIZLI_ANAHTAR", "oyunkutuphanesi123")
app.config["VERITABANI"] = "oyun.db"
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

BASLANGIC_OYUNLARI = [
    (
        "Sis Hattı",
        "Son tren gittikten sonra istasyonun ışıkları yeniden yandı.",
        49,
        "sis.webp",
    ),
    (
        "Gece Vardiyası",
        "Yağmurlu bir gecede son paketi gün doğmadan limana yetiştir.",
        39,
        "gece.webp",
    ),
    (
        "Kızıl Ufuk",
        "Kum fırtınasında kaybolan araştırma istasyonunu bul.",
        59,
        "kizil.webp",
    ),
    (
        "Kayıp Atlas",
        "Eski haritanın eksik parçalarını ormandaki kalıntılarda ara.",
        45,
        "atlas.webp",
    ),
]

YETKI_YOK = "Bu sayfayı sadece yönetici açabilir."


def baglan():
    baglanti = sqlite3.connect(app.config["VERITABANI"])
    baglanti.row_factory = sqlite3.Row
    return baglanti


def tablolari_kur():
    os.makedirs("static/yuklenen", exist_ok=True)
    os.makedirs("yuklemeler", exist_ok=True)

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
    baglanti.execute(
        """
        CREATE TABLE IF NOT EXISTS oyunlar (
            id INTEGER PRIMARY KEY,
            ad TEXT,
            aciklama TEXT,
            fiyat INTEGER,
            resim TEXT,
            dosya TEXT
        )
        """
    )
    baglanti.execute(
        """
        CREATE TABLE IF NOT EXISTS kutuphane (
            kullanici_id INTEGER,
            oyun_id INTEGER
        )
        """
    )
    sayi = baglanti.execute("SELECT COUNT(*) FROM oyunlar").fetchone()[0]
    if sayi == 0:
        for oyun in BASLANGIC_OYUNLARI:
            baglanti.execute(
                "INSERT INTO oyunlar (ad, aciklama, fiyat, resim) VALUES (?, ?, ?, ?)",
                oyun,
            )
    baglanti.commit()
    baglanti.close()


def verileri_sifirla():
    baglanti = baglan()
    baglanti.execute("DROP TABLE IF EXISTS kullanicilar")
    baglanti.execute("DROP TABLE IF EXISTS oyunlar")
    baglanti.execute("DROP TABLE IF EXISTS kutuphane")
    baglanti.commit()
    baglanti.close()
    tablolari_kur()


def oyunlari_getir():
    baglanti = baglan()
    oyunlar = baglanti.execute("SELECT * FROM oyunlar ORDER BY id").fetchall()
    baglanti.close()
    return oyunlar


def oyun_getir(oyun_id):
    baglanti = baglan()
    oyun = baglanti.execute("SELECT * FROM oyunlar WHERE id = ?", (oyun_id,)).fetchone()
    baglanti.close()
    return oyun


def oyun_sahibi_mi(kullanici_id, oyun_id):
    baglanti = baglan()
    satir = baglanti.execute(
        "SELECT * FROM kutuphane WHERE kullanici_id = ? AND oyun_id = ?",
        (kullanici_id, oyun_id),
    ).fetchone()
    baglanti.close()
    return satir is not None


def kutuphaneye_ekle(kullanici_id, oyun_id):
    if oyun_sahibi_mi(kullanici_id, oyun_id):
        return
    baglanti = baglan()
    baglanti.execute(
        "INSERT INTO kutuphane (kullanici_id, oyun_id) VALUES (?, ?)",
        (kullanici_id, oyun_id),
    )
    baglanti.commit()
    baglanti.close()


@app.get("/")
def ana_sayfa():
    return render_template("index.html", oyunlar=oyunlari_getir())


@app.get("/arama")
def arama():
    aranan = request.args.get("q", "").strip()
    baglanti = baglan()
    oyunlar = baglanti.execute(
        "SELECT * FROM oyunlar WHERE ad LIKE ?", (f"%{aranan}%",)
    ).fetchall()
    baglanti.close()
    return render_template("arama.html", aranan=aranan, oyunlar=oyunlar)


@app.get("/oyun/<int:oyun_id>")
def oyun_sayfasi(oyun_id):
    oyun = oyun_getir(oyun_id)
    if oyun is None:
        return render_template("bulunamadi.html"), 404
    sahip = oyun_sahibi_mi(session.get("kullanici_id"), oyun_id)
    return render_template("oyun.html", oyun=oyun, sahip=sahip)


@app.get("/kutuphanem")
def kutuphanem():
    baglanti = baglan()
    satirlar = baglanti.execute(
        "SELECT oyun_id FROM kutuphane WHERE kullanici_id = ?",
        (session.get("kullanici_id"),),
    ).fetchall()
    baglanti.close()
    oyunlar = []
    for satir in satirlar:
        oyunlar.append(oyun_getir(satir["oyun_id"]))
    return render_template("kutuphanem.html", oyunlar=oyunlar)


@app.post("/kutuphane/<int:oyun_id>/cikar")
def kutuphaneden_cikar(oyun_id):
    baglanti = baglan()
    baglanti.execute(
        "DELETE FROM kutuphane WHERE kullanici_id = ? AND oyun_id = ?",
        (session.get("kullanici_id"), oyun_id),
    )
    baglanti.commit()
    baglanti.close()
    return redirect(url_for("kutuphanem"))


@app.get("/indir/<int:oyun_id>")
def indir(oyun_id):
    if not oyun_sahibi_mi(session.get("kullanici_id"), oyun_id):
        return "Bu oyunu satın almadın.", 403
    oyun = oyun_getir(oyun_id)
    if oyun["dosya"]:
        return send_from_directory("yuklemeler", oyun["dosya"], as_attachment=True)
    # hazır gelen oyunlarda dosya yok, kapak resmi iniyor
    return send_from_directory("static", oyun["resim"], as_attachment=True)


@app.post("/oyun/<int:oyun_id>/satin-al")
def satin_al(oyun_id):
    kullanici_id = session.get("kullanici_id")
    if kullanici_id is None:
        return redirect(url_for("giris_formu"))
    oyun = oyun_getir(oyun_id)
    if oyun is None or oyun_sahibi_mi(kullanici_id, oyun_id):
        return redirect(url_for("kutuphanem"))

    donus_adresi = url_for("odeme_sonucu", _external=True)
    sepet = f"{kullanici_id}-{oyun_id}"
    sonuc = odeme_baslat(oyun, sepet, session["ad"], session["eposta"], donus_adresi)
    if sonuc["status"] != "success":
        print("iyzico hatası:", sonuc.get("errorMessage"))
        return redirect(url_for("kutuphanem", odeme="hata"))
    return redirect(sonuc["paymentPageUrl"])


def odemeyi_isle(sonuc):
    if sonuc.get("paymentStatus") != "SUCCESS":
        return False
    # sepet numarasını "üye-oyun" diye biz vermiştik, iyzico aynen geri yolluyor
    kullanici_id, oyun_id = sonuc["basketId"].split("-")
    kutuphaneye_ekle(int(kullanici_id), int(oyun_id))
    return True


@app.post("/odeme-sonucu")
def odeme_sonucu():
    # iyzico buraya sadece token yollar, sonucu iyzico'ya kendimiz soruyoruz
    sonuc = odeme_sorgula(request.form.get("token", ""))
    if odemeyi_isle(sonuc):
        return redirect(url_for("kutuphanem", odeme="tamam"))
    return redirect(url_for("kutuphanem", odeme="hata"))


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


def yonetici_degil():
    return session.get("yonetici") != 1


def uzanti_uygun(dosya, uzantilar):
    if dosya is None or dosya.filename == "":
        return True
    return dosya.filename.lower().endswith(uzantilar)


def form_hatasi(ad, aciklama, fiyat, resim, dosya):
    if ad == "" or aciklama == "":
        return "Oyun adı ve açıklama boş olamaz."
    if not fiyat.isdecimal() or int(fiyat) == 0:
        return "Fiyat 1 veya daha büyük bir sayı olmalı."
    if not uzanti_uygun(resim, (".png", ".jpg", ".jpeg", ".webp")):
        return "Resim png, jpg veya webp olmalı."
    if not uzanti_uygun(dosya, (".zip", ".jpg", ".jpeg", ".png", ".webp")):
        return "Oyun dosyası zip veya resim olmalı."
    return ""


def resim_kaydet(resim):
    if resim is None or resim.filename == "":
        return ""
    resim.save("static/yuklenen/" + resim.filename)
    return "yuklenen/" + resim.filename


def oyun_dosyasi_kaydet(dosya):
    if dosya is None or dosya.filename == "":
        return ""
    # aynı adlı iki dosya karışmasın diye başına o anın zamanını ekliyoruz
    dosya_adi = str(time.time_ns()) + "-" + dosya.filename
    dosya.save("yuklemeler/" + dosya_adi)
    return dosya_adi


@app.get("/yonetim")
def yonetim():
    if yonetici_degil():
        return YETKI_YOK, 403
    return render_template("yonetim.html", oyunlar=oyunlari_getir())


@app.get("/oyun-ekle")
def oyun_ekle_formu():
    if yonetici_degil():
        return YETKI_YOK, 403
    return render_template("oyun-ekle.html")


@app.post("/oyun-ekle")
def oyun_ekle():
    if yonetici_degil():
        return YETKI_YOK, 403
    ad = request.form.get("ad", "").strip()
    aciklama = request.form.get("aciklama", "").strip()
    fiyat = request.form.get("fiyat", "").strip()
    resim = request.files.get("resim")
    dosya = request.files.get("dosya")

    hata = form_hatasi(ad, aciklama, fiyat, resim, dosya)
    if hata:
        return render_template("oyun-ekle.html", hata=hata), 400

    resim_adi = resim_kaydet(resim)
    dosya_adi = oyun_dosyasi_kaydet(dosya)
    baglanti = baglan()
    imlec = baglanti.execute(
        "INSERT INTO oyunlar (ad, aciklama, fiyat, resim, dosya)"
        " VALUES (?, ?, ?, ?, ?)",
        (ad, aciklama, int(fiyat), resim_adi, dosya_adi),
    )
    baglanti.commit()
    yeni_id = imlec.lastrowid
    baglanti.close()
    return redirect(url_for("oyun_sayfasi", oyun_id=yeni_id))


@app.get("/oyun-sil")
def oyun_sil_sayfasi():
    if yonetici_degil():
        return YETKI_YOK, 403
    return render_template("oyun-sil.html", oyunlar=oyunlari_getir())


@app.post("/oyun/<int:oyun_id>/sil")
def oyun_sil(oyun_id):
    if yonetici_degil():
        return YETKI_YOK, 403
    baglanti = baglan()
    baglanti.execute("DELETE FROM oyunlar WHERE id = ?", (oyun_id,))
    baglanti.execute("DELETE FROM kutuphane WHERE oyun_id = ?", (oyun_id,))
    baglanti.commit()
    baglanti.close()
    return redirect(url_for("oyun_sil_sayfasi"))


if __name__ == "__main__":
    tablolari_kur()
    app.run(debug=True)
