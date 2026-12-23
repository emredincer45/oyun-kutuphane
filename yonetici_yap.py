import sqlite3


def yonetici_yap(eposta, veritabani="oyun.db"):
    baglanti = sqlite3.connect(veritabani)
    imlec = baglanti.execute(
        "UPDATE kullanicilar SET yonetici = 1 WHERE eposta = ?", (eposta,)
    )
    baglanti.commit()
    baglanti.close()
    return imlec.rowcount


if __name__ == "__main__":
    eposta = input("Yönetici yapılacak e-posta: ").strip().lower()
    if yonetici_yap(eposta):
        print("Tamam. Sitede çıkış yapıp tekrar giriş yap.")
    else:
        print("Bu e-posta ile kayıt yok.")
