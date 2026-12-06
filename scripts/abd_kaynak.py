# -*- coding: utf-8 -*-
"""ABD hisseleri için veri kaynağı (yfinance / Yahoo Finance).

Üretilen metrik adları BIST tarafıyla birebir aynıdır (net_marj,
ozkaynak_karliligi, fiyat_kazanc, net_borc_favok ...). Böylece puanlama ve
Türkçe yorum motoru iki pazar için de değişmeden çalışır.

Para birimi USD'dir; dönüştürme yapılmaz, arayüz birimi kendisi gösterir.
"""

import datetime as dt
import math

import yfinance as yf


class VeriHatasi(Exception):
    pass


# yfinance satır adları sürümden sürüme ve şirketten şirkete değişebiliyor;
# bu yüzden her kalem için birkaç olası ad denenir.
GELIR = {
    "satis": ["Total Revenue", "Operating Revenue"],
    "brut_kar": ["Gross Profit"],
    "faaliyet_kari": ["Operating Income", "Total Operating Income As Reported"],
    "net_kar": ["Net Income", "Net Income Common Stockholders",
                "Net Income From Continuing Operation Net Minority Interest"],
    "favok": ["EBITDA", "Normalized EBITDA"],
    "amortisman": ["Reconciled Depreciation", "Depreciation And Amortization"],
    "faiz_geliri": ["Interest Income", "Total Interest Income"],
    "net_faiz_geliri": ["Net Interest Income"],
}

BILANCO = {
    "toplam_varlik": ["Total Assets"],
    "ozkaynak": ["Stockholders Equity", "Common Stock Equity",
                 "Total Equity Gross Minority Interest"],
    "finansal_borc": ["Total Debt"],
    "nakit": ["Cash And Cash Equivalents", "Cash Cash Equivalents And Short Term Investments"],
    "donen_varlik": ["Current Assets", "Total Current Assets"],
    "kv_yukumluluk": ["Current Liabilities", "Total Current Liabilities"],
}

NAKIT = {
    "faaliyet_nakit_akim": ["Operating Cash Flow", "Cash Flow From Continuing Operating Activities"],
    "capex": ["Capital Expenditure", "Purchase Of PPE"],
    "serbest_nakit_akim": ["Free Cash Flow"],
    "temettu": ["Cash Dividends Paid", "Common Stock Dividend Paid"],
}


def _satir(tablo, adlar, sutun=0):
    """Tablodan ilk eşleşen satırın belirtilen sütundaki değerini alır."""
    if tablo is None or getattr(tablo, "empty", True):
        return None
    for ad in adlar:
        if ad in tablo.index:
            try:
                d = tablo.loc[ad].iloc[sutun]
            except (IndexError, KeyError):
                continue
            if d is None:
                continue
            try:
                v = float(d)
            except (TypeError, ValueError):
                continue
            if math.isnan(v):
                continue
            return v
    return None


def _ttm(tablo, adlar, ceyrek=4):
    """Son dört çeyreğin toplamı. Yeterli çeyrek yoksa None döner."""
    if tablo is None or getattr(tablo, "empty", True):
        return None
    for ad in adlar:
        if ad not in tablo.index:
            continue
        try:
            seri = tablo.loc[ad].iloc[:ceyrek]
        except (IndexError, KeyError):
            continue
        degerler = []
        for d in seri:
            try:
                v = float(d)
            except (TypeError, ValueError):
                continue
            if not math.isnan(v):
                degerler.append(v)
        if len(degerler) >= ceyrek:
            return sum(degerler)
        # Çeyreklik veri eksikse yıllık tabloya düşülür (çağıran karar verir)
    return None


def _bol(a, b):
    if a is None or b in (None, 0):
        return None
    return a / b


def _yuzde(a, b, basamak=2):
    o = _bol(a, b)
    return round(o * 100, basamak) if o is not None else None


_ENDEKS_ONBELLEK = {}


def sp500_serisi():
    """S&P 500 kapanışları {tarih: değer}. ABD hisselerinin karşılaştırma ölçütü.

    Bir kez çekilip önbelleğe alınır; her hisse için ayrı istek atılmaz.
    """
    if "gspc" in _ENDEKS_ONBELLEK:
        return _ENDEKS_ONBELLEK["gspc"]
    harita = {}
    try:
        d = yf.Ticker("^GSPC").history(period="8y", interval="1d", auto_adjust=True)
        if d is not None and not d.empty:
            for tarih, satir in d.iterrows():
                try:
                    v = float(satir["Close"])
                except (TypeError, ValueError, KeyError):
                    continue
                if not math.isnan(v):
                    harita[tarih.strftime("%d-%m-%Y")] = v
    except Exception:  # noqa: BLE001
        pass
    _ENDEKS_ONBELLEK["gspc"] = harita
    return harita


def hisse_verisi(kod, bilgi):
    """Tek bir ABD hissesi için fiyat serisi, metrikler ve mali tablo."""
    t = yf.Ticker(kod)

    try:
        info = t.info or {}
    except Exception as e:  # noqa: BLE001
        raise VeriHatasi(f"info: {type(e).__name__}: {e}") from e

    fiyat = info.get("currentPrice") or info.get("regularMarketPrice")
    if not fiyat:
        raise VeriHatasi("fiyat verisi yok")

    # --- Fiyat geçmişi ---------------------------------------------------
    try:
        gecmis = t.history(period="8y", interval="1d", auto_adjust=True)
    except Exception as e:  # noqa: BLE001
        raise VeriHatasi(f"gecmis: {type(e).__name__}: {e}") from e
    if gecmis is None or gecmis.empty:
        raise VeriHatasi("fiyat gecmisi bos")

    endeks = sp500_serisi()
    seri = []
    for tarih, satir in gecmis.iterrows():
        try:
            kapanis = float(satir["Close"])
        except (TypeError, ValueError, KeyError):
            continue
        if math.isnan(kapanis):
            continue
        gun = tarih.strftime("%d-%m-%Y")
        seri.append({
            "tarih": gun,
            "kapanis": kapanis,
            "hacim": float(satir.get("Volume") or 0) * kapanis,
            "endeks": endeks.get(gun),     # S&P 500
            "usdtry": None,
            "usd_fiyat": kapanis,          # zaten dolar bazlı
            "pd": None,
            "hao_pd": None,
        })
    if len(seri) < 30:
        raise VeriHatasi("yeterli fiyat gecmisi yok")

    # Piyasa değeri her güne pay adediyle yaklaştırılır (grafikte kullanılmaz,
    # yalnızca en güncel değer metriklerde işe yarar)
    pay = info.get("sharesOutstanding")
    piyasa_degeri = info.get("marketCap") or (pay * fiyat if pay else None)
    if piyasa_degeri:
        seri[-1]["pd"] = piyasa_degeri

    # --- Mali tablolar ---------------------------------------------------
    def guvenli(cagri):
        try:
            return cagri()
        except Exception:  # noqa: BLE001
            return None

    ceyrek_gelir = guvenli(lambda: t.quarterly_income_stmt)
    ceyrek_nakit = guvenli(lambda: t.quarterly_cashflow)
    yil_gelir = guvenli(lambda: t.income_stmt)
    yil_nakit = guvenli(lambda: t.cashflow)
    bilanco = guvenli(lambda: t.quarterly_balance_sheet)
    if bilanco is None or getattr(bilanco, "empty", True):
        bilanco = guvenli(lambda: t.balance_sheet)

    def gelir_ttm(anahtar):
        """Önce son 4 çeyrek, olmazsa son yıllık dönem."""
        v = _ttm(ceyrek_gelir, GELIR[anahtar])
        if v is None:
            v = _satir(yil_gelir, GELIR[anahtar])
        return v

    def nakit_ttm(anahtar):
        v = _ttm(ceyrek_nakit, NAKIT[anahtar])
        if v is None:
            v = _satir(yil_nakit, NAKIT[anahtar])
        return v

    banka = bilgi["sektor"] in ("Bankacılık",)

    satis = gelir_ttm("satis")
    brut = gelir_ttm("brut_kar")
    faaliyet = gelir_ttm("faaliyet_kari")
    net = gelir_ttm("net_kar")
    favok = gelir_ttm("favok")
    if favok is None and faaliyet is not None:
        amort = gelir_ttm("amortisman")
        favok = faaliyet + amort if amort is not None else None

    ozkaynak = _satir(bilanco, BILANCO["ozkaynak"])
    toplam_varlik = _satir(bilanco, BILANCO["toplam_varlik"])
    borc = _satir(bilanco, BILANCO["finansal_borc"]) or 0
    nakit = _satir(bilanco, BILANCO["nakit"]) or 0
    donen = _satir(bilanco, BILANCO["donen_varlik"])
    kv_yuk = _satir(bilanco, BILANCO["kv_yukumluluk"])
    net_borc = borc - nakit

    m = {
        "tur": "banka" if banka else "sinai",
        "pazar": "ABD",
        "para": "USD",
        "satis_ttm": satis, "brut_kar_ttm": brut, "faaliyet_kari_ttm": faaliyet,
        "net_kar_ttm": net, "favok_ttm": favok,
        "ozkaynak": ozkaynak, "toplam_varlik": toplam_varlik,
        "finansal_borc": borc, "nakit": nakit, "net_borc": net_borc,
        "piyasa_degeri": piyasa_degeri,
    }

    m["brut_marj"] = _yuzde(brut, satis)
    m["faaliyet_marj"] = _yuzde(faaliyet, satis)
    m["net_marj"] = _yuzde(net, satis)
    m["favok_marj"] = _yuzde(favok, satis)
    m["ozkaynak_karliligi"] = _yuzde(net, ozkaynak)
    m["aktif_karliligi"] = _yuzde(net, toplam_varlik)
    m["ozkaynak_orani"] = _yuzde(ozkaynak, toplam_varlik)
    if banka:
        nfg = gelir_ttm("net_faiz_geliri")
        m["net_faiz_geliri_ttm"] = nfg
        m["net_faiz_marji"] = _yuzde(nfg, toplam_varlik)

    co = _bol(donen, kv_yuk)
    m["cari_oran"] = round(co, 2) if co is not None else None
    nbf = _bol(net_borc, favok)
    m["net_borc_favok"] = round(nbf, 2) if nbf is not None else None

    # --- Degerleme oranlari --------------------------------------------------
    # Bazi sirketler (TSM, NVO, SPOT gibi) finansallarini kendi ulke para
    # biriminde bildirir; piyasa degeri ise dolardir. Bu ikisini bolmek anlamsiz
    # bir F/K uretir (TSM'de 0,98 gibi). Yahoo bu donusumu kendi tarafinda dogru
    # yaptigi icin oranlar oncelikle onun hesapladigi degerlerden alinir.
    finansal_para = info.get("financialCurrency") or "USD"
    para_uyusuyor = finansal_para == (info.get("currency") or "USD")
    m["finansal_para"] = finansal_para
    m["para_uyusmazligi"] = not para_uyusuyor

    def gecerli(x, ust=100000, alt=0.01):
        """Sifir, absurt ve yuvarlandiginda sifira inen degerleri eler.

        BRK-B'de Yahoo PD/DD'yi 0,00096 olarak donuyor: defter degeri A
        hissesi basina, fiyat ise B hissesi basina hesaplandigi icin oran
        1500 kat sasiyor. Pozitif oldugu icin eski sifir kontrolunden
        geciyor, sonra round(...,2) onu 0,0'a indiriyordu. Alt sinir bunu
        eliyor; deger elenince asagidaki yedek hesap devreye giriyor."""
        try:
            v = float(x)
        except (TypeError, ValueError):
            return None
        if math.isnan(v) or v < alt or v > ust:
            return None
        return round(v, 2)

    # Yahoo bazi hisselerde (MU gibi) hem marketCap'i hem pay adedini bos
    # birakiyor; bu durumda tum degerleme oranlari kayboluyor. Pay adedini
    # hisse basi kazanctan ya da defter degerinden geri hesaplayip piyasa
    # degerini kendimiz kuruyoruz. Yalnizca para birimleri ortustugunde
    # guvenli: aksi halde EPS dolar, net kar yerel para olur ve bolum sasar.
    if not piyasa_degeri and fiyat and para_uyusuyor:
        eps = info.get("trailingEps")
        defter = info.get("bookValue")
        pay_tahmin = None
        if eps and net and eps > 0 and net > 0:
            pay_tahmin = net / eps
        elif defter and ozkaynak and defter > 0 and ozkaynak > 0:
            pay_tahmin = ozkaynak / defter
        if pay_tahmin and pay_tahmin > 0:
            piyasa_degeri = pay_tahmin * fiyat
            m["piyasa_degeri"] = piyasa_degeri
            m["piyasa_degeri_tahmini"] = True
            seri[-1]["pd"] = piyasa_degeri

    m["fiyat_kazanc"] = gecerli(info.get("trailingPE"))

    if para_uyusuyor:
        m["kur"] = None
        piyasa_degeri_mali = piyasa_degeri
        m["pd_dd"] = gecerli(info.get("priceToBook"))
        m["pd_satis"] = gecerli(info.get("priceToSalesTrailing12Months"))
        m["fd_favok"] = gecerli(info.get("enterpriseToEbitda"))
    else:
        # Yahoo bu sirketlerde hisse basi kazanci dolara cevirip F/K'yi dogru
        # hesapliyor, ama defter degerini ve firma degerini yerel para biriminde
        # birakiyor. Sonucta TSM'de PD/DD 86 gibi gercek disi degerler cikiyor.
        # Bu yuzden Yahoo'nun hazir oranlarini kullanmak yerine piyasa degerini
        # guncel kurla mali tablonun para birimine ceviriyoruz; boylece oranlar
        # kullanicinin ekranda gordugu bilanco kalemleriyle tutarli oluyor.
        # Kur cekilemezse oranlar bos kalir - yanlis gostermektense hic gosterme.
        m["kur"] = usd_kuru(finansal_para)
        piyasa_degeri_mali = (piyasa_degeri * m["kur"]
                              if (piyasa_degeri and m["kur"]) else None)
        m["pd_dd"] = None
        m["pd_satis"] = None
        m["fd_favok"] = None

    m["piyasa_degeri_mali"] = piyasa_degeri_mali

    # Yahoo vermediyse kendimiz hesaplariz. piyasa_degeri_mali her zaman mali
    # tablolarla ayni para biriminde oldugu icin uyusmazlik halinde de gecerli.
    if piyasa_degeri_mali:
        if m["fiyat_kazanc"] is None and net and net > 0:
            m["fiyat_kazanc"] = gecerli(piyasa_degeri_mali / net)
        if m["pd_dd"] is None and ozkaynak and ozkaynak > 0:
            m["pd_dd"] = gecerli(piyasa_degeri_mali / ozkaynak)
        if m["pd_satis"] is None and satis and satis > 0:
            m["pd_satis"] = gecerli(piyasa_degeri_mali / satis)
        if m["fd_favok"] is None and favok and favok > 0:
            m["fd_favok"] = gecerli((piyasa_degeri_mali + net_borc) / favok)

    # Büyüme: son 12 ay vs bir önceki 12 ay (çeyreklik veriden)
    m["satis_buyume"] = _buyume(ceyrek_gelir, GELIR["satis"], yil_gelir)
    m["net_kar_buyume"] = _buyume(ceyrek_gelir, GELIR["net_kar"], yil_gelir)

    capex = nakit_ttm("capex")
    m["yatirim_harcamasi"] = abs(capex) if capex is not None else None
    m["yatirim_satis_orani"] = _yuzde(abs(capex), satis) if (capex is not None and satis) else None
    m["faaliyet_nakit_akim"] = nakit_ttm("faaliyet_nakit_akim")
    snf = nakit_ttm("serbest_nakit_akim")
    if snf is None and m["faaliyet_nakit_akim"] is not None and capex is not None:
        snf = m["faaliyet_nakit_akim"] + capex      # capex negatif gelir
    m["serbest_nakit_akim"] = snf
    temettu = nakit_ttm("temettu")
    m["temettu_odemesi"] = abs(temettu) if temettu else None
    # Temettü verimi de para birimi karışımından etkilenir; Yahoo'nun hazır
    # değeri (zaten yüzde olarak gelir) varsa o kullanılır.
    yahoo_verim = info.get("dividendYield")
    if isinstance(yahoo_verim, (int, float)) and 0 < yahoo_verim < 50:
        m["temettu_verimi"] = round(float(yahoo_verim), 2)
    elif piyasa_degeri_mali and temettu:
        m["temettu_verimi"] = _yuzde(abs(temettu), piyasa_degeri_mali)

    m["donem"] = _donem_etiketi(ceyrek_gelir, yil_gelir)

    return {
        "info": info,
        "seri": seri,
        "metrikler": m,
        "mali_tablo": _mali_tablo(ceyrek_gelir, bilanco, ceyrek_nakit, banka),
    }


def _buyume(ceyrek, adlar, yillik):
    """Son 4 çeyrek toplamı ile ondan önceki 4 çeyrek toplamını karşılaştırır."""
    if ceyrek is None or getattr(ceyrek, "empty", True):
        return None
    for ad in adlar:
        if ad not in ceyrek.index:
            continue
        try:
            seri = [float(x) for x in ceyrek.loc[ad] if x is not None and not math.isnan(float(x))]
        except (TypeError, ValueError):
            continue
        if len(seri) >= 8:
            yeni, eski = sum(seri[:4]), sum(seri[4:8])
            if eski and eski > 0:
                return round((yeni - eski) / eski * 100, 2)
            return None
        # 8 çeyrek yoksa yıllık tablodan iki dönem karşılaştırılır
        break
    if yillik is not None and not getattr(yillik, "empty", True):
        for ad in adlar:
            if ad in yillik.index:
                try:
                    y = [float(x) for x in yillik.loc[ad][:2]]
                except (TypeError, ValueError):
                    return None
                if len(y) == 2 and y[1] and y[1] > 0 and not any(math.isnan(v) for v in y):
                    return round((y[0] - y[1]) / y[1] * 100, 2)
    return None


def _donem_etiketi(ceyrek, yillik):
    for tablo in (ceyrek, yillik):
        if tablo is not None and not getattr(tablo, "empty", True) and len(tablo.columns):
            try:
                return tablo.columns[0].strftime("%Y/%m")
            except AttributeError:
                return str(tablo.columns[0])[:7]
    return None


def _mali_tablo(gelir, bilanco, nakit, banka):
    """Arayüzde gösterilecek ham kalem tablosu (son 4 çeyrek)."""
    if gelir is None or getattr(gelir, "empty", True):
        return []

    sutunlar = list(gelir.columns)[:4]
    basliklar = []
    for c in sutunlar:
        try:
            basliklar.append(c.strftime("%Y/%m"))
        except AttributeError:
            basliklar.append(str(c)[:7])

    if banka:
        istek = [("Faiz Gelirleri", gelir, GELIR["faiz_geliri"]),
                 ("Net Faiz Geliri", gelir, GELIR["net_faiz_geliri"]),
                 ("Net Dönem Kârı", gelir, GELIR["net_kar"]),
                 ("Özkaynaklar", bilanco, BILANCO["ozkaynak"]),
                 ("Aktif Toplamı", bilanco, BILANCO["toplam_varlik"])]
    else:
        istek = [("Satış Gelirleri", gelir, GELIR["satis"]),
                 ("Brüt Kâr", gelir, GELIR["brut_kar"]),
                 ("Faaliyet Kârı", gelir, GELIR["faaliyet_kari"]),
                 ("Net Kâr", gelir, GELIR["net_kar"]),
                 ("FAVÖK", gelir, GELIR["favok"]),
                 ("Toplam Varlıklar", bilanco, BILANCO["toplam_varlik"]),
                 ("Özkaynaklar", bilanco, BILANCO["ozkaynak"]),
                 ("Toplam Borç", bilanco, BILANCO["finansal_borc"]),
                 ("Faaliyetlerden Nakit", nakit, NAKIT["faaliyet_nakit_akim"]),
                 ("Yatırım Harcaması", nakit, NAKIT["capex"]),
                 ("Serbest Nakit Akım", nakit, NAKIT["serbest_nakit_akim"]),
                 ("Temettü Ödemeleri", nakit, NAKIT["temettu"])]

    satirlar = []
    for ad, tablo, adlar in istek:
        if tablo is None or getattr(tablo, "empty", True):
            continue
        degerler = [_satir(tablo, adlar, i) for i in range(4)]
        if not any(v for v in degerler):
            continue
        satirlar.append({"ad": ad, "degerler": degerler})

    return {"basliklar": basliklar, "satirlar": satirlar} if satirlar else []


_KUR_ONBELLEK = {}


def usd_kuru(para):
    """1 USD kaç birim `para` eder? Mali tabloları kendi ülke parasıyla
    açıklayan şirketlerde (SKHY→KRW, TSM→TWD, ASML→EUR) piyasa değerini
    bilançoyla aynı para birimine çevirmek için kullanılır."""
    if not para or para == "USD":
        return 1.0
    if para in _KUR_ONBELLEK:
        return _KUR_ONBELLEK[para]
    kur = None
    try:
        d = yf.Ticker(f"{para}=X").history(period="5d", interval="1d")
        if d is not None and not d.empty:
            deger = float(d["Close"].iloc[-1])
            if deger > 0 and not math.isnan(deger):
                kur = deger
    except Exception:  # noqa: BLE001
        pass
    _KUR_ONBELLEK[para] = kur
    return kur


def usd_try():
    """Güncel USD/TRY kuru. Portföyün TL karşılığını göstermek için."""
    try:
        d = yf.Ticker("TRY=X").history(period="5d", interval="1d")
        if d is not None and not d.empty:
            return round(float(d["Close"].iloc[-1]), 4)
    except Exception:  # noqa: BLE001
        pass
    return None
