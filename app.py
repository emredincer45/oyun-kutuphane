from flask import Flask, render_template, request

app = Flask(__name__)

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


if __name__ == "__main__":
    app.run(debug=True)
