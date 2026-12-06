# -*- coding: utf-8 -*-
"""Veri kaynaklari.

Is Yatirim  -> mali tablolar (TL), gecmis fiyat, piyasa degeri, halka aciklik
Yahoo       -> gun ici / anlik fiyat

Ucretsiz ve herkese acik uclar kullanilir; kimlik dogrulama gerektirmez.
"""

import json
import time
import urllib.error
import urllib.parse
import urllib.request

BASLIK = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) BorsaKaplani/1.0",
    "Accept": "application/json, text/plain, */*",
}

IS_KOK = "https://www.isyatirim.com.tr/_layouts/15/IsYatirim.Website/Common/Data.aspx"
YAHOO_KOK = "https://query1.finance.yahoo.com/v8/finance/chart"


class VeriHatasi(Exception):
    pass


def _getir(url, deneme=3, zaman_asimi=30):
    """JSON ceker; gecici hatalarda artan bekleme ile yeniden dener."""
    son_hata = None
    for i in range(deneme):
        try:
            istek = urllib.request.Request(url, headers=BASLIK)
            with urllib.request.urlopen(istek, timeout=zaman_asimi) as yanit:
                ham = yanit.read()
            return json.loads(ham.decode("utf-8", errors="replace"))
        except Exception as e:  # noqa: BLE001 - agin her turlu hatasini yut
            son_hata = e
            if i < deneme - 1:
                time.sleep(1.5 * (i + 1))
    raise VeriHatasi(f"{type(son_hata).__name__}: {son_hata}")


# ---------------------------------------------------------------------------
# Mali tablolar
# ---------------------------------------------------------------------------

def mali_tablo(kod, grup, y1, p1, y2, p2, y3, p3, y4, p4):
    """Dort donemi tek istekte ceker.

    Donus: {itemCode: {"ad": ..., "d1": float, "d2": ..., "d3": ..., "d4": ...}}
    """
    q = urllib.parse.urlencode({
        "companyCode": kod, "exchange": "TRY", "financialGroup": grup,
        "year1": y1, "period1": p1, "year2": y2, "period2": p2,
        "year3": y3, "period3": p3, "year4": y4, "period4": p4,
    })
    veri = _getir(f"{IS_KOK}/MaliTablo?{q}")
    satirlar = veri.get("value") or []
    if not satirlar:
        return {}

    def sayi(x):
        try:
            return float(x)
        except (TypeError, ValueError):
            return None

    cikti = {}
    for s in satirlar:
        kalem = (s.get("itemCode") or "").strip()
        if not kalem:
            continue
        cikti[kalem] = {
            "ad": (s.get("itemDescTr") or "").strip(),
            "d1": sayi(s.get("value1")), "d2": sayi(s.get("value2")),
            "d3": sayi(s.get("value3")), "d4": sayi(s.get("value4")),
        }
    return cikti


def _dolu_mu(tablo, grup):
    """Tablonun gercekten veri icerip icermedigini anlar."""
    if not tablo:
        return False
    # Sinai icin satis geliri, banka icin faiz geliri anahtar kalem
    anahtar = "3A" if grup == "UFRS" else "3C"
    kalem = tablo.get(anahtar)
    if not kalem:
        return False
    return bool(kalem.get("d1"))


def son_mali_tablo(kod, grup, bugun_yil, bugun_ay, geri=6):
    """En guncel yayinlanmis mali tabloyu bulur.

    Sirketler tabloyu 1-3 ay gecikmeli yayinlar; bu yuzden en yeni donemden
    geriye dogru denenir. Bulunan donem icin d1..d4 su siradadir:
        d1 = yil/donem          (cari donem, kumulatif)
        d2 = yil/(donem-3)      (bir onceki ceyrek, kumulatif)
        d3 = (yil-1)/12         (gecen yil tamami)
        d4 = (yil-1)/donem      (gecen yilin ayni donemi)
    """
    adaylar = []
    y, d = bugun_yil, (bugun_ay - 1) // 3 * 3  # tamamlanmis son ceyrek
    if d == 0:
        y, d = y - 1, 12
    for _ in range(geri):
        adaylar.append((y, d))
        d -= 3
        if d == 0:
            y, d = y - 1, 12

    for (yil, donem) in adaylar:
        onceki = donem - 3
        oy, od = (yil, onceki) if onceki > 0 else (yil - 1, 12)
        try:
            t = mali_tablo(kod, grup, yil, donem, oy, od, yil - 1, 12, yil - 1, donem)
        except VeriHatasi:
            continue
        if _dolu_mu(t, grup):
            return {"yil": yil, "donem": donem, "grup": grup, "kalemler": t}
    return None


# ---------------------------------------------------------------------------
# Fiyat gecmisi + piyasa degeri
# ---------------------------------------------------------------------------

def fiyat_gecmisi(kod, baslangic, bitis):
    """Gunluk kapanis, XU100, USD/TRY, piyasa degeri ve halka acik PD.

    baslangic/bitis: 'GG-AA-YYYY'
    """
    q = urllib.parse.urlencode({"hisse": kod, "startdate": baslangic, "enddate": bitis})
    veri = _getir(f"{IS_KOK}/HisseTekil?{q}", zaman_asimi=45)
    satirlar = veri.get("value") or []

    def sayi(x):
        try:
            v = float(x)
            return v if v == v else None  # NaN ele
        except (TypeError, ValueError):
            return None

    cikti = []
    for s in satirlar:
        kapanis = sayi(s.get("HGDG_KAPANIS"))
        if not kapanis:
            continue
        cikti.append({
            "tarih": s.get("HGDG_TARIH"),
            "kapanis": kapanis,
            "hacim": sayi(s.get("HGDG_HACIM")),
            "endeks": sayi(s.get("END_DEGER")),
            "usdtry": sayi(s.get("DD_DEGER")),
            "usd_fiyat": sayi(s.get("DOLAR_BAZLI_FIYAT")),
            "pd": sayi(s.get("PD")),
            "hao_pd": sayi(s.get("HAO_PD")),
            "sermaye": sayi(s.get("SERMAYE")),
        })
    return cikti


# ---------------------------------------------------------------------------
# Anlik / gun ici fiyat
# ---------------------------------------------------------------------------

def anlik_fiyat(kod, aralik="1d", adim="5m"):
    """BIST hissesi icin gun ici fiyat. Yahoo'da BIST ~15 dk gecikmelidir."""
    return anlik_fiyat_ham(f"{kod}.IS", aralik, adim)


def anlik_fiyat_ham(sembol, aralik="1d", adim="5m"):
    """Yahoo sembolu dogrudan verilerek gun ici fiyat cekilir.

    ABD hisseleri icin sembol eksiz kullanilir (AAPL), BIST icin .IS eklenir.
    """
    q = urllib.parse.urlencode({"range": aralik, "interval": adim})
    veri = _getir(f"{YAHOO_KOK}/{sembol}?{q}", deneme=2, zaman_asimi=20)
    sonuc = (veri.get("chart") or {}).get("result") or []
    if not sonuc:
        return None
    meta = sonuc[0].get("meta") or {}
    son = meta.get("regularMarketPrice")
    onceki = meta.get("previousClose") or meta.get("chartPreviousClose")
    if son is None:
        return None

    seri = []
    try:
        zaman = sonuc[0].get("timestamp") or []
        kapanis = sonuc[0]["indicators"]["quote"][0]["close"]
        for t, k in zip(zaman, kapanis):
            if k is not None:
                seri.append({"t": t, "f": round(float(k), 4)})
    except (KeyError, IndexError, TypeError):
        seri = []

    degisim = None
    if onceki:
        degisim = (son - onceki) / onceki * 100

    return {
        "son": son,
        "onceki_kapanis": onceki,
        "degisim_yuzde": round(degisim, 2) if degisim is not None else None,
        "gun_yuksek": meta.get("regularMarketDayHigh"),
        "gun_dusuk": meta.get("regularMarketDayLow"),
        "hacim": meta.get("regularMarketVolume"),
        "zaman": meta.get("regularMarketTime"),
        "seri": seri,
    }


def endeks_anlik(sembol="XU100.IS"):
    """BIST 100 endeksinin anlik degeri."""
    try:
        veri = _getir(f"{YAHOO_KOK}/{sembol}?range=1d&interval=15m", deneme=2, zaman_asimi=20)
        meta = ((veri.get("chart") or {}).get("result") or [{}])[0].get("meta") or {}
        son = meta.get("regularMarketPrice")
        onceki = meta.get("previousClose") or meta.get("chartPreviousClose")
        if son is None:
            return None
        return {
            "son": son,
            "onceki_kapanis": onceki,
            "degisim_yuzde": round((son - onceki) / onceki * 100, 2) if onceki else None,
        }
    except VeriHatasi:
        return None
