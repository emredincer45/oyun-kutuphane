import json

import iyzipay


def secenekler():
    # anahtarlar.txt GitHub'a gitmez. 1. satır API anahtarı, 2. satır güvenlik anahtarı
    with open("anahtarlar.txt", encoding="utf-8") as dosya:
        api_anahtari, guvenlik_anahtari = dosya.read().split()
    return {
        "api_key": api_anahtari,
        "secret_key": guvenlik_anahtari,
        "base_url": "sandbox-api.iyzipay.com",  # test sunucusu, gerçek para yok
    }


def odeme_baslat(oyun, sepet, ad, eposta, donus_adresi):
    fiyat = str(oyun["fiyat"])
    # sandbox olduğu için adres ve kimlik numarası uydurma
    adres = {
        "contactName": ad,
        "address": "Deneme adresi",
        "city": "Istanbul",
        "country": "Turkey",
    }
    alici = {
        "id": eposta,
        "name": ad,
        "surname": "Oyuncu",
        "email": eposta,
        "identityNumber": "11111111111",
        "registrationAddress": "Deneme adresi",
        "city": "Istanbul",
        "country": "Turkey",
        "ip": "85.34.78.112",
    }
    urun = {
        "id": str(oyun["id"]),
        "name": oyun["ad"],
        "category1": "Oyun",
        "itemType": "VIRTUAL",
        "price": fiyat,
    }
    istek = {
        "locale": "tr",
        "price": fiyat,
        "paidPrice": fiyat,
        "currency": "TRY",
        "basketId": sepet,
        "callbackUrl": donus_adresi,
        "buyer": alici,
        "billingAddress": adres,
        "basketItems": [urun],
    }
    yanit = iyzipay.CheckoutFormInitialize().create(istek, secenekler())
    return json.load(yanit)


def odeme_sorgula(token):
    istek = {"locale": "tr", "token": token}
    yanit = iyzipay.CheckoutForm().retrieve(istek, secenekler())
    return json.load(yanit)
