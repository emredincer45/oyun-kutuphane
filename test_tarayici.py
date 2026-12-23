import time

from playwright.sync_api import expect, sync_playwright

ADRES = "http://127.0.0.1:5000"


def test_ana_sayfa():
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(ADRES)
        expect(sayfa).to_have_title("Oyun Kütüphanesi")
        expect(sayfa.get_by_role("heading", name="Tüm oyunlar")).to_be_visible()
        tarayici.close()


def test_kayit_ol_giris_yap_cikis_yap():
    eposta = f"test{time.time_ns()}@deneme.com"
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(ADRES)

        sayfa.get_by_role("link", name="Kayıt ol").click()
        sayfa.get_by_label("Adın").fill("Furkan")
        sayfa.get_by_label("E-posta").fill(eposta)
        sayfa.get_by_label("Şifre").fill("12345678")
        sayfa.get_by_role("button", name="Kayıt ol").click()
        expect(sayfa.get_by_text("Kayıt oldun")).to_be_visible()

        sayfa.get_by_label("E-posta").fill(eposta)
        sayfa.get_by_label("Şifre").fill("12345678")
        sayfa.get_by_role("button", name="Giriş yap").click()
        expect(sayfa.get_by_role("link", name="Hesabım (Furkan)")).to_be_visible()

        sayfa.get_by_role("button", name="Çıkış yap").click()
        expect(sayfa.get_by_role("link", name="Giriş yap")).to_be_visible()
        tarayici.close()
