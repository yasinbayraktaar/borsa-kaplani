# -*- coding: utf-8 -*-
"""Mali tablo ve fiyat verisinden metrik uretimi, puanlama ve Turkce yorum.

Onemli not (enflasyon muhasebesi):
TMS-29 geregi 2023 sonundan itibaren yillik tablolar enflasyona gore
duzeltilmis, ceyreklik tablolar ise donem fiyatlariyla raporlanabiliyor.
Son 12 ay (TTM) hesabi bu iki tabani karistirdigi icin buyume oranlari
oldugundan farkli gorunebilir. Uygulama bunu kullaniciya not olarak gosterir.
"""

import math

# ---------------------------------------------------------------------------
# Kalem kodlari
# ---------------------------------------------------------------------------

SINAI = {
    "donen_varlik": "1A",
    "nakit": "1AA",
    "finansal_yatirim": "1AB",
    "kv_yukumluluk": "2A",
    "kv_finansal_borc": "2AA",
    "uv_finansal_borc": "2BA",
    "ozkaynak": "2N",
    "odenmis_sermaye": "2OA",
    "toplam_varlik": "2ODB",
    "satis": "3C",
    "brut_kar": "3D",
    "faaliyet_kari": "3DF",
    "net_kar": "3L",
    "ana_ortaklik_kari": "3Z",
    "amortisman": "4B",
    "yurtici_satis": "4BC",
    "yurtdisi_satis": "4BD",
    "net_yp_pozisyon": "4BE",
    "faaliyet_nakit": "4C",
    "capex": "4CAI",
    "serbest_nakit": "4CB",
    "temettu": "4CBB",
}

BANKA = {
    "toplam_varlik": "1Z",
    "mevduat": "2A",
    "ozkaynak": "2O",
    "faiz_geliri": "3A",
    "faiz_gideri": "3B",
    "net_faiz_geliri": "3C",
    "net_kar": "3Z",
}


def _al(kalemler, kod, alan="d1"):
    k = kalemler.get(kod)
    if not k:
        return None
    return k.get(alan)


def _bol(a, b):
    if a is None or b in (None, 0):
        return None
    try:
        return a / b
    except ZeroDivisionError:
        return None


def _yuzde(a, b, basamak=2):
    o = _bol(a, b)
    return round(o * 100, basamak) if o is not None else None


def _ttm(kalemler, kod):
    """Son 12 ay = cari kumulatif + gecen yil tamami - gecen yil ayni donem."""
    d1 = _al(kalemler, kod, "d1")
    d3 = _al(kalemler, kod, "d3")
    d4 = _al(kalemler, kod, "d4")
    if d1 is None:
        return None
    if d3 is None or d4 is None:
        return d1
    return d1 + d3 - d4


# ---------------------------------------------------------------------------
# Fiyat metrikleri
# ---------------------------------------------------------------------------

def fiyat_metrikleri(seri):
    """Gunluk kapanis serisinden getiri, volatilite ve dip/zirve mesafesi."""
    if not seri or len(seri) < 30:
        return {}

    kapanis = [g["kapanis"] for g in seri]
    son = kapanis[-1]
    m = {"son_kapanis": son}

    # Yaklasik islem gunu sayilari
    for etiket, gun in (("1a", 21), ("3a", 63), ("1y", 252), ("3y", 756), ("5y", 1260)):
        if len(kapanis) > gun:
            onceki = kapanis[-gun - 1]
            m[f"getiri_{etiket}"] = _yuzde(son - onceki, onceki)

    # XU100'e gorece 1 yillik getiri
    endeksler = [g.get("endeks") for g in seri]
    if len(endeksler) > 252 and endeksler[-1] and endeksler[-253]:
        end_getiri = (endeksler[-1] - endeksler[-253]) / endeksler[-253] * 100
        if m.get("getiri_1y") is not None:
            m["endekse_gore_1y"] = round(m["getiri_1y"] - end_getiri, 2)
            m["endeks_getiri_1y"] = round(end_getiri, 2)

    # Dolar bazli 1 yillik getiri
    usd = [g.get("usd_fiyat") for g in seri if g.get("usd_fiyat")]
    if len(usd) > 252:
        m["usd_getiri_1y"] = _yuzde(usd[-1] - usd[-253], usd[-253])

    # Yillik volatilite (gunluk getirilerin standart sapmasi)
    pencere = kapanis[-252:] if len(kapanis) > 252 else kapanis
    getiriler = []
    for i in range(1, len(pencere)):
        if pencere[i - 1]:
            getiriler.append(pencere[i] / pencere[i - 1] - 1)
    if len(getiriler) > 20:
        ort = sum(getiriler) / len(getiriler)
        var = sum((g - ort) ** 2 for g in getiriler) / (len(getiriler) - 1)
        m["volatilite"] = round(math.sqrt(var) * math.sqrt(252) * 100, 1)

    # Maksimum dusus (son 3 yil)
    p3 = kapanis[-756:] if len(kapanis) > 756 else kapanis
    zirve, en_kotu = p3[0], 0.0
    for f in p3:
        zirve = max(zirve, f)
        if zirve:
            en_kotu = min(en_kotu, (f - zirve) / zirve)
    m["max_dusus"] = round(en_kotu * 100, 1)

    # 52 hafta bandi
    y52 = kapanis[-252:] if len(kapanis) > 252 else kapanis
    m["y52_yuksek"] = round(max(y52), 2)
    m["y52_dusuk"] = round(min(y52), 2)
    m["zirveye_uzaklik"] = _yuzde(son - max(y52), max(y52))

    # Ortalama gunluk islem hacmi (TL, son 3 ay) - likidite gostergesi
    hacimler = [g["hacim"] for g in seri[-63:] if g.get("hacim")]
    if hacimler:
        m["ort_hacim"] = round(sum(hacimler) / len(hacimler))

    # Piyasa degeri ve halka aciklik
    for g in reversed(seri):
        if g.get("pd"):
            m["piyasa_degeri"] = g["pd"]
            if g.get("hao_pd"):
                m["halka_aciklik"] = round(g["hao_pd"] / g["pd"] * 100, 1)
            break
    return m


# ---------------------------------------------------------------------------
# Temel (mali tablo) metrikleri
# ---------------------------------------------------------------------------

def _sinai_metrikler(kalemler, piyasa_degeri):
    m = {}
    K = SINAI

    satis = _ttm(kalemler, K["satis"])
    brut = _ttm(kalemler, K["brut_kar"])
    faaliyet = _ttm(kalemler, K["faaliyet_kari"])
    net = _ttm(kalemler, K["ana_ortaklik_kari"]) or _ttm(kalemler, K["net_kar"])
    amortisman = _ttm(kalemler, K["amortisman"])
    favok = (faaliyet + amortisman) if (faaliyet is not None and amortisman is not None) else None

    ozkaynak = _al(kalemler, K["ozkaynak"])
    toplam_varlik = _al(kalemler, K["toplam_varlik"])
    donen = _al(kalemler, K["donen_varlik"])
    kv_yuk = _al(kalemler, K["kv_yukumluluk"])
    nakit = _al(kalemler, K["nakit"]) or 0
    fin_yat = _al(kalemler, K["finansal_yatirim"]) or 0
    borc = (_al(kalemler, K["kv_finansal_borc"]) or 0) + (_al(kalemler, K["uv_finansal_borc"]) or 0)
    net_borc = borc - nakit - fin_yat

    m.update({
        "satis_ttm": satis, "brut_kar_ttm": brut, "faaliyet_kari_ttm": faaliyet,
        "net_kar_ttm": net, "favok_ttm": favok, "ozkaynak": ozkaynak,
        "toplam_varlik": toplam_varlik, "finansal_borc": borc, "net_borc": net_borc,
        "nakit": nakit + fin_yat,
    })

    # Marjlar
    m["brut_marj"] = _yuzde(brut, satis)
    m["faaliyet_marj"] = _yuzde(faaliyet, satis)
    m["net_marj"] = _yuzde(net, satis)
    m["favok_marj"] = _yuzde(favok, satis)

    # Getiri oranlari
    m["ozkaynak_karliligi"] = _yuzde(net, ozkaynak)          # ROE
    m["aktif_karliligi"] = _yuzde(net, toplam_varlik)        # ROA

    # Bilanco saglamligi
    m["cari_oran"] = round(_bol(donen, kv_yuk), 2) if _bol(donen, kv_yuk) else None
    m["ozkaynak_orani"] = _yuzde(ozkaynak, toplam_varlik)
    nb_favok = _bol(net_borc, favok)
    m["net_borc_favok"] = round(nb_favok, 2) if nb_favok is not None else None

    # Degerleme
    if piyasa_degeri:
        m["fiyat_kazanc"] = round(_bol(piyasa_degeri, net), 2) if (net and net > 0) else None
        m["pd_dd"] = round(_bol(piyasa_degeri, ozkaynak), 2) if ozkaynak else None
        m["pd_satis"] = round(_bol(piyasa_degeri, satis), 2) if satis else None
        if favok and favok > 0:
            m["fd_favok"] = round((piyasa_degeri + net_borc) / favok, 2)

    # Buyume (cari donem kumulatif vs gecen yil ayni donem)
    s1, s4 = _al(kalemler, K["satis"], "d1"), _al(kalemler, K["satis"], "d4")
    n1 = _al(kalemler, K["ana_ortaklik_kari"], "d1") or _al(kalemler, K["net_kar"], "d1")
    n4 = _al(kalemler, K["ana_ortaklik_kari"], "d4") or _al(kalemler, K["net_kar"], "d4")
    m["satis_buyume"] = _yuzde(s1 - s4, s4) if (s1 is not None and s4) else None
    m["net_kar_buyume"] = _yuzde(n1 - n4, n4) if (n1 is not None and n4 and n4 > 0) else None

    # Yatirim ve nakit uretimi
    capex = _ttm(kalemler, K["capex"])
    m["yatirim_harcamasi"] = abs(capex) if capex is not None else None
    m["yatirim_satis_orani"] = _yuzde(abs(capex), satis) if (capex is not None and satis) else None
    m["serbest_nakit_akim"] = _ttm(kalemler, K["serbest_nakit"])
    m["faaliyet_nakit_akim"] = _ttm(kalemler, K["faaliyet_nakit"])
    temettu = _ttm(kalemler, K["temettu"])
    m["temettu_odemesi"] = abs(temettu) if temettu else None
    if piyasa_degeri and temettu:
        m["temettu_verimi"] = _yuzde(abs(temettu), piyasa_degeri)

    # Ihracat payi ve doviz pozisyonu (ayni donem icinde tutarli olmali)
    yi = _al(kalemler, K["yurtici_satis"], "d1")
    yd = _al(kalemler, K["yurtdisi_satis"], "d1")
    if yi is not None and yd is not None and (yi + yd) > 0:
        oran = yd / (yi + yd) * 100
        if 0 <= oran <= 100:
            m["ihracat_orani"] = round(oran, 1)
    m["net_yp_pozisyon"] = _al(kalemler, K["net_yp_pozisyon"], "d1")
    return m


def _banka_metrikler(kalemler, piyasa_degeri):
    m = {}
    K = BANKA
    net = _ttm(kalemler, K["net_kar"])
    nfg = _ttm(kalemler, K["net_faiz_geliri"])
    ozkaynak = _al(kalemler, K["ozkaynak"])
    aktif = _al(kalemler, K["toplam_varlik"])

    m.update({
        "net_kar_ttm": net, "net_faiz_geliri_ttm": nfg,
        "ozkaynak": ozkaynak, "toplam_varlik": aktif,
        "mevduat": _al(kalemler, K["mevduat"]),
    })
    m["ozkaynak_karliligi"] = _yuzde(net, ozkaynak)
    m["aktif_karliligi"] = _yuzde(net, aktif)
    m["ozkaynak_orani"] = _yuzde(ozkaynak, aktif)
    m["net_faiz_marji"] = _yuzde(nfg, aktif)

    if piyasa_degeri:
        m["fiyat_kazanc"] = round(_bol(piyasa_degeri, net), 2) if (net and net > 0) else None
        m["pd_dd"] = round(_bol(piyasa_degeri, ozkaynak), 2) if ozkaynak else None

    n1 = _al(kalemler, K["net_kar"], "d1")
    n4 = _al(kalemler, K["net_kar"], "d4")
    m["net_kar_buyume"] = _yuzde(n1 - n4, n4) if (n1 is not None and n4 and n4 > 0) else None
    g1 = _al(kalemler, K["net_faiz_geliri"], "d1")
    g4 = _al(kalemler, K["net_faiz_geliri"], "d4")
    m["satis_buyume"] = _yuzde(g1 - g4, g4) if (g1 is not None and g4 and g4 > 0) else None
    return m


def temel_metrikler(mali, piyasa_degeri):
    if not mali:
        return {}
    if mali["grup"] == "UFRS":
        m = _banka_metrikler(mali["kalemler"], piyasa_degeri)
        m["tur"] = "banka"
    else:
        m = _sinai_metrikler(mali["kalemler"], piyasa_degeri)
        m["tur"] = "sinai"
    m["donem"] = f"{mali['yil']}/{mali['donem']:02d}"
    return m
