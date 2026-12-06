# -*- coding: utf-8 -*-
"""Borsa Kaplani veri toplayicisi (BIST + ABD).

Kullanim:
    python scripts/veri_cek.py                     # iki pazar, tam guncelleme
    python scripts/veri_cek.py --pazar abd         # sadece ABD
    python scripts/veri_cek.py --mod fiyat         # sadece fiyat (hizli)
    python scripts/veri_cek.py --hisse THYAO AAPL  # sadece belirtilenler

Cikti: data/ozet.json, data/durum.json, data/fiyat.json, data/hisse/<KOD>.json
"""

import argparse
import concurrent.futures as cf
import datetime as dt
import json
import os
import sys
import time

BURASI = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.dirname(BURASI)
sys.path.insert(0, BURASI)

import abd_hisseler   # noqa: E402
import abd_kaynak      # noqa: E402
import analiz          # noqa: E402
import hisseler        # noqa: E402
import kaynaklar       # noqa: E402
import puanlama        # noqa: E402

VERI = os.path.join(KOK, "data")
HISSE_DIZIN = os.path.join(VERI, "hisse")

# Mali tablolarda hangi kalemleri kullaniciya ham olarak da gosterecegiz
GOSTERILECEK_KALEMLER_SINAI = [
    ("3C", "Satış Gelirleri"), ("3D", "Brüt Kâr"), ("3DF", "Faaliyet Kârı"),
    ("3L", "Dönem Kârı"), ("3Z", "Ana Ortaklık Payı Kâr"), ("4B", "Amortisman"),
    ("1A", "Dönen Varlıklar"), ("2A", "Kısa Vadeli Yükümlülükler"),
    ("2N", "Özkaynaklar"), ("2ODB", "Toplam Kaynaklar"),
    ("4CAI", "Sabit Sermaye Yatırımları"), ("4CB", "Serbest Nakit Akım"),
    ("4C", "Faaliyetlerden Nakit"), ("4CBB", "Temettü Ödemeleri"),
]
GOSTERILECEK_KALEMLER_BANKA = [
    ("3A", "Faiz Gelirleri"), ("3B", "Faiz Giderleri"), ("3C", "Net Faiz Geliri"),
    ("3Z", "Net Dönem Kârı"), ("2O", "Özkaynaklar"), ("1Z", "Aktif Toplamı"),
    ("2A", "Mevduat"),
]


def _bugun():
    return dt.date.today()


def _seyreltilmis_seri(seri):
    """Grafik icin veriyi kucultur: son 1 yil gunluk, oncesi haftalik."""
    if not seri:
        return []
    son_yil = seri[-252:]
    onceki = seri[:-252]
    haftalik = onceki[::5]
    birlesik = haftalik + son_yil
    return [
        {"t": g["tarih"], "f": round(g["kapanis"], 2),
         "e": round(g["endeks"], 1) if g.get("endeks") else None,
         "u": round(g["usd_fiyat"], 3) if g.get("usd_fiyat") else None}
        for g in birlesik
    ]


def _kalem_tablosu(mali):
    """Ham mali tablo kalemlerini donem donem gosterilecek sekilde duzenler."""
    if not mali:
        return []
    liste = GOSTERILECEK_KALEMLER_BANKA if mali["grup"] == "UFRS" else GOSTERILECEK_KALEMLER_SINAI
    yil, donem = mali["yil"], mali["donem"]
    onceki = donem - 3
    oy, od = (yil, onceki) if onceki > 0 else (yil - 1, 12)
    basliklar = [
        f"{yil}/{donem:02d}", f"{oy}/{od:02d}", f"{yil - 1}/12", f"{yil - 1}/{donem:02d}",
    ]
    satirlar = []
    for kod, ad in liste:
        k = mali["kalemler"].get(kod)
        if not k:
            continue
        degerler = [k.get("d1"), k.get("d2"), k.get("d3"), k.get("d4")]
        if not any(v for v in degerler):
            continue
        satirlar.append({"ad": ad, "degerler": degerler})
    return {"basliklar": basliklar, "satirlar": satirlar}


def pazar_bul(kod):
    """Kodun hangi pazara ait oldugunu soyler."""
    if hisseler.bilgi(kod):
        return "BIST"
    if abd_hisseler.bilgi(kod):
        return "ABD"
    return None


def hisse_isle(kod, tam=True):
    """Tek bir hisse icin tum veriyi toplar ve metrikleri hesaplar."""
    if abd_hisseler.bilgi(kod) and not hisseler.bilgi(kod):
        return abd_hisse_isle(kod, tam=tam)

    bilgi = hisseler.bilgi(kod)
    if not bilgi:
        return {"kod": kod, "hata": "bu kod hisse evreninde tanimli degil"}

    bugun = _bugun()
    sonuc = {
        "kod": kod,
        "ad": bilgi["ad"],
        "sektor": bilgi["sektor"],
        "aciklama": bilgi["aciklama"],
        "pazar": "BIST",
        "para": "TRY",
        "guncelleme": dt.datetime.now().isoformat(timespec="seconds"),
    }

    # 1) Fiyat gecmisi (metriklerin cogu buna dayaniyor)
    try:
        seri = kaynaklar.fiyat_gecmisi(
            kod,
            (bugun - dt.timedelta(days=365 * 8)).strftime("%d-%m-%Y"),
            bugun.strftime("%d-%m-%Y"),
        )
    except kaynaklar.VeriHatasi as e:
        return {"kod": kod, "hata": f"fiyat: {e}"}

    if not seri:
        return {"kod": kod, "hata": "fiyat verisi bos"}

    fm = analiz.fiyat_metrikleri(seri)
    sonuc["fiyat"] = fm
    sonuc["grafik"] = _seyreltilmis_seri(seri)
    sonuc["son_kapanis_tarihi"] = seri[-1]["tarih"]

    # 2) Anlik fiyat (Yahoo, ~15 dk gecikmeli)
    try:
        anlik = kaynaklar.anlik_fiyat(kod)
        if anlik:
            sonuc["anlik"] = anlik
    except kaynaklar.VeriHatasi:
        sonuc["anlik"] = None

    # 3) Mali tablolar
    if tam:
        try:
            mali = kaynaklar.son_mali_tablo(kod, bilgi["grup"], bugun.year, bugun.month)
        except kaynaklar.VeriHatasi:
            mali = None
        if mali:
            sonuc["temel"] = analiz.temel_metrikler(mali, fm.get("piyasa_degeri"))
            sonuc["mali_tablo"] = _kalem_tablosu(mali)
        else:
            sonuc["temel"] = {}
            sonuc["mali_tablo"] = []
    else:
        # Fiyat modunda mali tablo yeniden cekilmez; onceki calismadan korunur.
        # Korunmazsa tum puanlar sifirlanir ve ozet temel verisini kaybeder.
        eski = _eski_kayit(kod)
        if eski:
            sonuc["temel"] = eski.get("temel", {})
            sonuc["mali_tablo"] = eski.get("mali_tablo", [])
            # Piyasa degeri degistigi icin degerleme oranlari yeniden hesaplanir
            _degerleme_tazele(sonuc["temel"], fm.get("piyasa_degeri"))
    return sonuc


def abd_hisse_isle(kod, tam=True):
    """Tek bir ABD hissesi icin veri toplar.

    BIST tarafiyla ayni sekli uretir; tek fark para birimi (USD) ve
    metriklerin yfinance'ten gelmesidir.
    """
    bilgi = abd_hisseler.bilgi(kod)
    if not bilgi:
        return None

    sonuc = {
        "kod": kod,
        "ad": bilgi["ad"],
        "sektor": bilgi["sektor"],
        "aciklama": bilgi["aciklama"],
        "pazar": "ABD",
        "para": "USD",
        "guncelleme": dt.datetime.now().isoformat(timespec="seconds"),
    }

    if not tam:
        # Fiyat modunda ABD hisseleri de yeniden hesaplanmaz; onceki kayit korunur
        eski = _eski_kayit(kod)
        if eski:
            return eski
        return {"kod": kod, "hata": "onceki kayit yok"}

    try:
        d = abd_kaynak.hisse_verisi(kod, bilgi)
    except abd_kaynak.VeriHatasi as e:
        return {"kod": kod, "hata": str(e)}
    except Exception as e:  # noqa: BLE001
        return {"kod": kod, "hata": f"{type(e).__name__}: {e}"}

    seri = d["seri"]
    fm = analiz.fiyat_metrikleri(seri)
    info = d["info"]

    # Piyasa degeri yfinance'ten daha guvenilir geliyor
    if info.get("marketCap"):
        fm["piyasa_degeri"] = info["marketCap"]
    # ADR'lerde floatShares yerel hisseyi, sharesOutstanding ADR'yi sayabiliyor;
    # bu durumda oran %100'u asiyor ve anlamsiz oluyor (TSM'de %730 gibi).
    if info.get("floatShares") and info.get("sharesOutstanding"):
        oran = info["floatShares"] / info["sharesOutstanding"] * 100
        if 0 < oran <= 100:
            fm["halka_aciklik"] = round(oran, 1)

    sonuc["fiyat"] = fm
    sonuc["grafik"] = _seyreltilmis_seri(seri)
    sonuc["son_kapanis_tarihi"] = seri[-1]["tarih"]
    sonuc["anlik"] = {
        "son": info.get("currentPrice") or info.get("regularMarketPrice"),
        "onceki_kapanis": info.get("previousClose"),
        "degisim_yuzde": round(
            (info["currentPrice"] - info["previousClose"]) / info["previousClose"] * 100, 2
        ) if (info.get("currentPrice") and info.get("previousClose")) else None,
    }
    sonuc["temel"] = d["metrikler"]
    sonuc["mali_tablo"] = d["mali_tablo"]
    return sonuc


def _eski_kayit(kod):
    """Onceki calismanin yazdigi hisse dosyasini okur."""
    yol = os.path.join(HISSE_DIZIN, f"{kod}.json")
    try:
        with open(yol, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _degerleme_tazele(temel, piyasa_degeri):
    """Fiyat degisince F/K, PD/DD gibi oranlari guncel fiyata gore yeniler."""
    if not temel or not piyasa_degeri:
        return
    net = temel.get("net_kar_ttm")
    ozkaynak = temel.get("ozkaynak")
    satis = temel.get("satis_ttm")
    favok = temel.get("favok_ttm")
    net_borc = temel.get("net_borc")

    temel["piyasa_degeri"] = piyasa_degeri
    temel["fiyat_kazanc"] = round(piyasa_degeri / net, 2) if (net and net > 0) else None
    temel["pd_dd"] = round(piyasa_degeri / ozkaynak, 2) if ozkaynak else None
    if satis:
        temel["pd_satis"] = round(piyasa_degeri / satis, 2)
    if favok and favok > 0 and net_borc is not None:
        temel["fd_favok"] = round((piyasa_degeri + net_borc) / favok, 2)
    temettu = temel.get("temettu_odemesi")
    if temettu:
        temel["temettu_verimi"] = round(temettu / piyasa_degeri * 100, 2)


def yaz(yol, veri):
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))


def sadece_fiyat(kodlar, paralel):
    """Hafif fiyat guncellemesi.

    Yalnizca data/fiyat.json yazilir; 88 hisse detay dosyasina dokunulmaz.
    Sebep: detay dosyalari 8 yillik grafik verisi tasidigi icin toplam ~3,5 MB.
    Bunlari borsa saatlerinde her yarim saatte yeniden yazmak git gecmisini
    gereksiz yere sisirirdi. Bu yol ~15 KB'lik tek dosya uretir.
    """
    print(f"[borsa kaplani] hizli fiyat guncellemesi: {len(kodlar)} hisse", flush=True)
    basla = time.time()
    fiyatlar, hatalar = {}, {}

    def is_yap(kod):
        # BIST kodlarina .IS eki gerekiyor, ABD kodlari dogrudan calisiyor
        try:
            if abd_hisseler.bilgi(kod) and not hisseler.bilgi(kod):
                return kod, kaynaklar.anlik_fiyat_ham(kod)
            return kod, kaynaklar.anlik_fiyat(kod)
        except Exception as e:  # noqa: BLE001
            return kod, {"hata": f"{type(e).__name__}: {e}"}

    with cf.ThreadPoolExecutor(max_workers=paralel) as havuz:
        for kod, veri in havuz.map(is_yap, kodlar):
            if not veri or veri.get("hata"):
                hatalar[kod] = (veri or {}).get("hata", "veri yok")
                continue
            fiyatlar[kod] = {
                "f": veri["son"],
                "d": veri.get("degisim_yuzde"),
                "z": veri.get("zaman"),
            }

    yaz(os.path.join(VERI, "fiyat.json"), {
        "guncelleme": dt.datetime.now().isoformat(timespec="seconds"),
        "fiyatlar": fiyatlar,
    })

    # durum.json'un yalnizca fiyatla ilgili alanlari tazelenir
    durum_yolu = os.path.join(VERI, "durum.json")
    try:
        with open(durum_yolu, encoding="utf-8") as f:
            durum = json.load(f)
    except (OSError, ValueError):
        durum = {}
    durum["fiyat_guncelleme"] = dt.datetime.now().isoformat(timespec="seconds")
    durum["endeks"] = kaynaklar.endeks_anlik() or durum.get("endeks")
    durum["endeks_abd"] = kaynaklar.endeks_anlik("^GSPC") or durum.get("endeks_abd")
    durum["usd_try"] = abd_kaynak.usd_try() or durum.get("usd_try")
    yaz(durum_yolu, durum)

    print(f"[borsa kaplani] {len(fiyatlar)} fiyat guncellendi, "
          f"{len(hatalar)} hatali, {round(time.time() - basla, 1)} sn", flush=True)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mod", choices=["tam", "fiyat"], default="tam")
    ap.add_argument("--pazar", choices=["bist", "abd", "hepsi"], default="hepsi")
    ap.add_argument("--hisse", nargs="*", help="Sadece bu hisseler")
    ap.add_argument("--paralel", type=int, default=4)
    args = ap.parse_args()

    if args.hisse:
        kodlar = [k.upper() for k in args.hisse]
    else:
        kodlar = []
        if args.pazar in ("bist", "hepsi"):
            kodlar += hisseler.hisse_listesi()
        if args.pazar in ("abd", "hepsi"):
            kodlar += abd_hisseler.hisse_listesi()

    if args.mod == "fiyat":
        return sadece_fiyat(kodlar, args.paralel)

    tam = True

    print(f"[borsa kaplani] {len(kodlar)} hisse, mod={args.mod}, pazar={args.pazar}", flush=True)
    basla = time.time()

    kayitlar, hatalar = {}, {}

    def is_yap(kod):
        try:
            return kod, hisse_isle(kod, tam=tam)
        except Exception as e:  # noqa: BLE001
            return kod, {"kod": kod, "hata": f"{type(e).__name__}: {e}"}

    with cf.ThreadPoolExecutor(max_workers=args.paralel) as havuz:
        for i, (kod, veri) in enumerate(havuz.map(is_yap, kodlar), 1):
            if not veri or veri.get("hata"):
                hatalar[kod] = (veri or {}).get("hata", "bilinmeyen")
                print(f"  [{i}/{len(kodlar)}] {kod} HATA: {hatalar[kod]}", flush=True)
                continue
            kayitlar[kod] = veri
            f = veri.get("fiyat", {})
            sim = "$" if veri.get("pazar") == "ABD" else "TL"
            print(f"  [{i}/{len(kodlar)}] {kod} {f.get('son_kapanis', '-')} {sim}", flush=True)

    # Evrenin tamami islenmediyse (--hisse veya --pazar ile daraltildiysa),
    # geri kalan hisseler diskteki son hâlleriyle havuza katilir. Aksi hâlde
    # hem ozet.json digerlerini kaybeder hem de yuzdelik puanlama sadece
    # islenen hisseler uzerinden hesaplanip bozulur.
    tum_evren = hisseler.hisse_listesi() + abd_hisseler.hisse_listesi()
    if len(kodlar) < len(tum_evren):
        eklenen = 0
        for kod in tum_evren:
            if kod in kayitlar or kod in hatalar:
                continue
            eski = _eski_kayit(kod)
            if eski and not eski.get("hata"):
                kayitlar[kod] = eski
                eklenen += 1
        if eklenen:
            print(f"  (daraltilmis calistirma: {eklenen} hisse diskten havuza alindi)",
                  flush=True)

    # --- Puanlama (evren ici karsilastirma) -------------------------------
    temeller = {k: v.get("temel", {}) for k, v in kayitlar.items() if v.get("temel")}
    # Fiyat metriklerini de puanlamaya kat
    for k, v in kayitlar.items():
        if k in temeller:
            temeller[k] = {**temeller[k], **v.get("fiyat", {})}

    sutunlar = puanlama.sutun_puanlari(temeller) if temeller else {}

    # Sektor medyanlari pazar bazinda ayri hesaplanir: BIST'teki bir bankanin
    # ROE'siyle ABD'deki bir bankanin ROE'sini ayni medyanda toplamak yaniltir.
    def grup_bul(kod):
        sektor = kayitlar[kod]["sektor"]
        if kayitlar[kod].get("pazar") == "ABD":
            return abd_hisseler.sektor_grubu(sektor)
        return hisseler.sektor_grubu(sektor)

    def pazar_eki(kod):
        return kayitlar[kod].get("pazar") or "BIST"

    detay_sektor = {k: f"{pazar_eki(k)} · {kayitlar[k]['sektor']}" for k in temeller}
    genis_sektor = {k: f"{pazar_eki(k)} · {grup_bul(k)}" for k in temeller}
    med_detay = puanlama.sektor_medyanlari(temeller, detay_sektor)
    med_genis = puanlama.sektor_medyanlari(temeller, genis_sektor)

    def medyan_sec(kod):
        sektor = kayitlar[kod]["sektor"]
        d = med_detay.get(f"{pazar_eki(kod)} · {sektor}", {})
        if d.get("adet", 0) >= 3:
            return d, sektor
        g = grup_bul(kod)
        return med_genis.get(f"{pazar_eki(kod)} · {g}", {}), g

    ozet = []
    for kod, veri in kayitlar.items():
        s = sutunlar.get(kod, {})
        veri["sutun_puanlari"] = s
        veri["puanlar"] = {
            vade: puanlama.toplam_puan(s, vade) for vade in ("kisa", "orta", "uzun")
        } if s else {}
        med, med_ad = medyan_sec(kod) if kod in temeller else ({}, veri["sektor"])
        veri["sektor_medyan"] = med
        veri["sektor_medyan_kaynak"] = med_ad
        hisse_bilgi = (abd_hisseler.bilgi(kod) if veri.get("pazar") == "ABD"
                       else hisseler.bilgi(kod))
        veri["notlar"] = puanlama.notlar_uret(
            kod, hisse_bilgi, veri.get("temel", {}), veri.get("fiyat", {}), med
        )
        yaz(os.path.join(HISSE_DIZIN, f"{kod}.json"), veri)

        t = veri.get("temel", {})
        f = veri.get("fiyat", {})
        a = veri.get("anlik") or {}
        ozet.append({
            "kod": kod, "ad": veri["ad"], "sektor": veri["sektor"],
            "sektor_grubu": grup_bul(kod),
            "pazar": veri.get("pazar") or "BIST",
            "para": veri.get("para") or "TRY",
            "fiyat": a.get("son") or f.get("son_kapanis"),
            "degisim": a.get("degisim_yuzde"),
            "piyasa_degeri": f.get("piyasa_degeri"),
            "getiri_1y": f.get("getiri_1y"),
            "endekse_gore_1y": f.get("endekse_gore_1y"),
            "volatilite": f.get("volatilite"),
            "temettu_verimi": t.get("temettu_verimi"),
            "net_marj": t.get("net_marj"),
            "roe": t.get("ozkaynak_karliligi"),
            "fk": t.get("fiyat_kazanc"),
            "pd_dd": t.get("pd_dd"),
            "net_borc_favok": t.get("net_borc_favok"),
            "satis_buyume": t.get("satis_buyume"),
            "net_kar_buyume": t.get("net_kar_buyume"),
            "ihracat_orani": t.get("ihracat_orani"),
            "donem": t.get("donem"),
            "tur": t.get("tur"),
            "sutunlar": s,
            "puanlar": veri["puanlar"],
        })

    ozet.sort(key=lambda x: (x["puanlar"].get("orta") or 0), reverse=True)
    yaz(os.path.join(VERI, "ozet.json"), ozet)

    endeks = kaynaklar.endeks_anlik()
    durum = {
        "guncelleme": dt.datetime.now().isoformat(timespec="seconds"),
        "guncelleme_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "mod": args.mod,
        "hisse_sayisi": len(kayitlar),
        "hatali": hatalar,
        "endeks": endeks,
        "sure_sn": round(time.time() - basla, 1),
        "sektorler": sorted({v["sektor"] for v in kayitlar.values()}),
        "sektor_gruplari": sorted({grup_bul(k) for k in kayitlar}),
        "pazarlar": {
            "BIST": sum(1 for v in kayitlar.values() if (v.get("pazar") or "BIST") == "BIST"),
            "ABD": sum(1 for v in kayitlar.values() if v.get("pazar") == "ABD"),
        },
        "endeks_abd": kaynaklar.endeks_anlik("^GSPC"),
        "usd_try": abd_kaynak.usd_try(),
        "sektor_medyan": med_genis,
        "vade_aciklama": puanlama.VADE_ACIKLAMA,
        "vade_agirlik": puanlama.VADE_AGIRLIK,
        "sutun_adlari": puanlama.SUTUN_ADLARI,
    }
    yaz(os.path.join(VERI, "durum.json"), durum)

    print(f"[borsa kaplani] bitti: {len(kayitlar)} basarili, "
          f"{len(hatalar)} hatali, {durum['sure_sn']} sn", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
