import time

from playwright.sync_api import expect, sync_playwright

from yonetici_yap import yonetici_yap

ADRES = "http://127.0.0.1:5000"


def test_yonetici_oyun_ekler_ve_siler():
    zaman = time.time_ns()
    eposta = f"admin{zaman}@deneme.com"
    oyun_adi = f"Test Oyunu {zaman}"
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()

        sayfa.goto(ADRES + "/kayit")
        sayfa.get_by_label("Adın").fill("Emre")
        sayfa.get_by_label("E-posta").fill(eposta)
        sayfa.get_by_label("Şifre").fill("12345678")
        sayfa.get_by_role("button", name="Kayıt ol").click()
        expect(sayfa.get_by_text("Kayıt oldun")).to_be_visible()
        yonetici_yap(eposta)
        sayfa.get_by_label("E-posta").fill(eposta)
        sayfa.get_by_label("Şifre").fill("12345678")
        sayfa.get_by_role("button", name="Giriş yap").click()

        sayfa.get_by_role("link", name="Yönetim").click()
        sayfa.get_by_role("link", name="Oyun ekle").click()
        sayfa.get_by_label("Oyun adı").fill(oyun_adi)
        sayfa.get_by_label("Açıklama").fill("Tarayıcıdan eklendi")
        sayfa.get_by_label("Fiyat (TL)").fill("15")
        sayfa.get_by_label("Kapak resmi").set_input_files("static/atlas.webp")
        sayfa.get_by_role("button", name="Oyunu ekle").click()
        expect(sayfa.get_by_role("heading", name=oyun_adi)).to_be_visible()

        sayfa.goto(ADRES + "/oyun-sil")
        satir = sayfa.get_by_role("row", name=oyun_adi)
        satir.get_by_role("button", name="Sil").click()
        expect(sayfa.get_by_text(oyun_adi)).to_have_count(0)
        tarayici.close()
