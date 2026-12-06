# -*- coding: utf-8 -*-
"""Puanlama ve Türkçe yorum üretimi.

Puanlama mutlak eşiklerle değil, evren içi yüzdelik sıralama ile yapılır.
Sebep: yüksek enflasyon mutlak eşikleri ("F/K 10 ucuzdur" gibi) anlamsızlaştırır;
bir hissenin F/K'si ancak diğerlerine göre anlam taşır.

Yorumlar da mümkün olduğunca sektör medyanıyla karşılaştırılarak üretilir:
bir indirim marketinin %3 net marjı ile bir savunma şirketinin %3 net marjı
aynı şey değildir.

Puanlar bir yatırım tavsiyesi değil, karşılaştırmalı bir sıralamadır.
"""

import statistics

# Türkiye'de reel getiri kıyası için kullanılan kaba enflasyon çıpası.
# Yorumlarda "reel olarak" ifadesini kalibre etmek için kullanılır.
ENFLASYON_CIPA = 30.0

# Sütun -> (metrik adı, yön) ; yön +1 büyük iyi, -1 küçük iyi
SUTUNLAR = {
    "karlilik": {
        "sinai": [("net_marj", 1), ("faaliyet_marj", 1), ("ozkaynak_karliligi", 1)],
        "banka": [("ozkaynak_karliligi", 1), ("aktif_karliligi", 1), ("net_faiz_marji", 1)],
    },
    "buyume": {
        "sinai": [("satis_buyume", 1), ("net_kar_buyume", 1)],
        "banka": [("satis_buyume", 1), ("net_kar_buyume", 1)],
    },
    "bilanco": {
        "sinai": [("net_borc_favok", -1), ("cari_oran", 1), ("ozkaynak_orani", 1)],
        "banka": [("ozkaynak_orani", 1)],
    },
    "deger": {
        "sinai": [("fiyat_kazanc", -1), ("pd_dd", -1), ("fd_favok", -1)],
        "banka": [("fiyat_kazanc", -1), ("pd_dd", -1)],
    },
    "momentum": {
        "sinai": [("endekse_gore_1y", 1), ("getiri_3a", 1), ("volatilite", -1)],
        "banka": [("endekse_gore_1y", 1), ("getiri_3a", 1), ("volatilite", -1)],
    },
}

SUTUN_ADLARI = {
    "karlilik": "Kârlılık",
    "buyume": "Büyüme",
    "bilanco": "Bilanço sağlamlığı",
    "deger": "Değerleme (ucuzluk)",
    "momentum": "Fiyat momentumu",
}

# Yatırım vadesine göre sütun ağırlıkları (toplam 100)
VADE_AGIRLIK = {
    "kisa": {"momentum": 30, "deger": 25, "karlilik": 20, "bilanco": 15, "buyume": 10},
    "orta": {"karlilik": 25, "buyume": 25, "deger": 20, "bilanco": 20, "momentum": 10},
    "uzun": {"karlilik": 30, "bilanco": 25, "buyume": 25, "deger": 15, "momentum": 5},
}

VADE_ACIKLAMA = {
    "kisa": "1–2 yıl: fiyat momentumu ve ucuzluk öne çıkarılır; kısa vadede fiyatı bunlar sürükler. "
            "Bu vadede şirketin uzun vadeli kalitesi henüz fiyata yansımaya vakit bulamaz.",
    "orta": "3–5 yıl: kârlılık, büyüme ve değerleme dengeli ağırlıklandırılır. "
            "Şirketin operasyonel performansı fiyata yansımaya başlar.",
    "uzun": "6+ yıl: sürdürülebilir kârlılık ve sağlam bilanço öne çıkarılır. "
            "Kısa vadeli fiyat hareketi neredeyse hiç dikkate alınmaz; uzun vadede getiriyi şirketin "
            "kâr üretme kapasitesi belirler.",
}


def vade_kovasi(yil):
    if yil <= 2:
        return "kisa"
    if yil <= 5:
        return "orta"
    return "uzun"


def _yuzdelik(deger, havuz, yon):
    """Değerin havuz içindeki yüzdelik sırası (0–100)."""
    if deger is None or not havuz:
        return None
    kucuk = sum(1 for d in havuz if d < deger)
    esit = sum(1 for d in havuz if d == deger)
    ham = (kucuk + esit / 2) / len(havuz) * 100
    return ham if yon > 0 else 100 - ham


def _havuz_anahtari(m):
    """Karşılaştırma havuzu: pazar + şirket türü.

    BIST ve ABD hisseleri asla aynı havuzda kıyaslanmaz. İki piyasanın
    enflasyonu, faiz seviyesi ve değerleme normları farklı; ABD'de olağan
    sayılan bir F/K, BIST'te çok pahalı olabilir (ya da tersi).
    """
    return f"{m.get('pazar') or 'BIST'}:{m.get('tur') or 'sinai'}"


def sutun_puanlari(kayitlar):
    """Tüm hisseler için sütun puanlarını hesaplar. kayitlar: {kod: metrik dict}"""
    havuzlar = {}
    for m in kayitlar.values():
        anahtar = _havuz_anahtari(m)
        tur = m.get("tur") or "sinai"
        for sutun in SUTUNLAR.values():
            for ad, _ in sutun.get(tur, []):
                v = m.get(ad)
                if isinstance(v, (int, float)):
                    havuzlar.setdefault(anahtar, {}).setdefault(ad, []).append(v)

    sonuc = {}
    for kod, m in kayitlar.items():
        anahtar = _havuz_anahtari(m)
        tur = m.get("tur") or "sinai"
        havuz = havuzlar.get(anahtar, {})
        puanlar = {}
        for sutun_adi, tanim in SUTUNLAR.items():
            parcalar = []
            for ad, yon in tanim.get(tur, []):
                p = _yuzdelik(m.get(ad), havuz.get(ad, []), yon)
                if p is not None:
                    parcalar.append(p)
            puanlar[sutun_adi] = round(sum(parcalar) / len(parcalar), 1) if parcalar else None
        sonuc[kod] = puanlar
    return sonuc


def toplam_puan(sutunlar, vade="orta"):
    """Sütun puanlarını vade ağırlıklarıyla birleştirir."""
    agirlik = VADE_AGIRLIK[vade]
    toplam_agirlik = 0
    toplam = 0.0
    for ad, a in agirlik.items():
        p = sutunlar.get(ad)
        if p is not None:
            toplam += p * a
            toplam_agirlik += a
    if not toplam_agirlik:
        return None
    return round(toplam / toplam_agirlik, 1)


def sektor_medyanlari(kayitlar, sektorler):
    """Her sektör için metrik medyanları. kayitlar: {kod: metrik}, sektorler: {kod: sektör}"""
    gruplar = {}
    for kod, m in kayitlar.items():
        s = sektorler.get(kod)
        if s:
            gruplar.setdefault(s, []).append(m)

    ilgi = ["net_marj", "faaliyet_marj", "favok_marj", "ozkaynak_karliligi",
            "fiyat_kazanc", "pd_dd", "net_borc_favok", "satis_buyume", "volatilite"]
    cikti = {}
    for sektor, uyeler in gruplar.items():
        med = {}
        for ad in ilgi:
            degerler = [u[ad] for u in uyeler if isinstance(u.get(ad), (int, float))]
            if len(degerler) >= 2:
                med[ad] = round(statistics.median(degerler), 2)
        med["adet"] = len(uyeler)
        cikti[sektor] = med
    return cikti


# ---------------------------------------------------------------------------
# Türkçe yorum üretimi
# ---------------------------------------------------------------------------

def _s(sayi, basamak=1):
    """Sayıyı Türkçe biçimde yazar: ondalık ayracı virgül, binlik nokta."""
    if sayi is None:
        return "—"
    metin = f"{sayi:,.{basamak}f}"
    return metin.replace(",", "\x00").replace(".", ",").replace("\x00", ".")


# Türkçe iyelik eki: sayının okunuşunun son hecesine göre değişir.
# "%92'si", "%13'ü", "%8'i" gibi doğru ekler için son rakama bakılır.
_EK_BIRLER = {0: "ı", 1: "i", 2: "si", 3: "ü", 4: "ü",
              5: "i", 6: "sı", 7: "si", 8: "i", 9: "u"}
_EK_ONLAR = {1: "u", 2: "si", 3: "u", 4: "ı", 5: "si",
             6: "ı", 7: "i", 8: "i", 9: "ı"}  # 70 "yetmişi" -> %70'i


def _yuzde_si(sayi):
    """'%92'si' gibi eki doğru yazar (yüzde X'i / X'si / X'ü)."""
    tam = int(round(sayi))
    if tam % 100 == 0 and tam >= 100:
        ek = "ü"                       # 100'ü, 200'ü
    elif tam % 10 == 0 and tam >= 10:
        ek = _EK_ONLAR.get((tam // 10) % 10, "ı")
    else:
        ek = _EK_BIRLER[tam % 10]
    return f"%{tam}'{ek}"


def _mv(sayi, birim="TL"):
    """Büyük sayıları okunur hâle getirir."""
    if sayi is None:
        return "-"
    m = abs(sayi)
    if m >= 1e12:
        return f"{_s(sayi / 1e12, 2)} trilyon {birim}"
    if m >= 1e9:
        return f"{_s(sayi / 1e9, 1)} milyar {birim}"
    if m >= 1e6:
        return f"{_s(sayi / 1e6, 1)} milyon {birim}"
    return f"{_s(sayi, 0)} {birim}"


def _kiyas(deger, medyan, birim="%"):
    """'sektör medyanı %X' şeklinde kıyas cümlesi parçası."""
    if medyan is None:
        return ""
    fark = deger - medyan
    yon = "üzerinde" if fark > 0 else "altında"
    return f" Sektör medyanı {birim}{_s(medyan)}; bu şirket {_s(abs(fark))} puan {yon}."


def notlar_uret(kod, bilgi, m, f, sektor_med=None):
    """Metriklerden okunabilir Türkçe tespitler üretir.

    Her not: {"tur": "iyi" | "uyari" | "bilgi", "baslik": ..., "metin": ...}
    """
    n = []
    sm = sektor_med or {}
    banka = m.get("tur") == "banka"
    abd = m.get("pazar") == "ABD"
    # Mali tablo kaynakli tutarlar sirketin raporladigi para biriminde yazilir.
    # TSM dolarla islem gorse de tablolarini TWD ile acikliyor.
    if m.get("para_uyusmazligi"):
        birim = m.get("finansal_para", "yerel para")
    else:
        birim = "dolar" if abd else "TL"
    endeks_adi = "S&P 500" if abd else "BIST 100"
    sektor = (bilgi or {}).get("sektor", "")

    def ekle(tur, baslik, metin):
        n.append({"tur": tur, "baslik": baslik, "metin": metin})

    if m.get("para_uyusmazligi"):
        fp = m.get("finansal_para", "yerel para")
        ekle("bilgi", "Finansallar farklı para biriminde",
             f"Bu şirket ABD borsasında dolarla işlem görüyor ama mali tablolarını "
             f"{fp} cinsinden açıklıyor. Aşağıdaki satış, kâr ve bilanço rakamları "
             f"{fp} cinsindendir — dolar sanılmamalı. Kâr marjı ve ROE gibi oranlar "
             "aynı para birimi içinde hesaplandığı için geçerlidir. PD/DD, PD/Satış "
             f"ve FD/FAVÖK ise piyasa değeri güncel kurla {fp}'ye çevrilerek "
             "hesaplanır; kur oynadıkça bu oranlar da bir miktar oynar.")

    # --- Sektöre özgü okuma uyarıları -------------------------------------
    if sektor == "Gayrimenkul":
        ekle("uyari", "GYO kârı nakit kâr değildir",
             "Gayrimenkul yatırım ortaklıklarında net kârın büyük kısmı, elde tutulan binaların "
             "yeniden değerlemesinden gelen kâğıt üstü kazançtır — kasaya giren para değildir. "
             "Bu yüzden GYO'larda yüksek net marj ve düşük F/K yanıltıcı olabilir. "
             "Bakılması gereken asıl kalem kira geliri ve nakit akımıdır.")
    elif sektor == "Holding":
        ekle("bilgi", "Holdinglerde 'holding iskontosu'",
             "Holdingler genellikle sahip oldukları iştiraklerin toplam piyasa değerinin altında "
             "işlem görür; buna holding iskontosu denir. Bu şirketlerde F/K ve PD/DD tek başına "
             "yeterli değildir — asıl belirleyici, ana iştiraklerin (bankası, otomotiv şirketi vb.) "
             "performansıdır.")
    elif sektor == "Spor":
        ekle("uyari", "Futbol şirketleri farklı okunur",
             "Futbol kulüplerinin finansalları transfer gelir/giderleri ve sportif başarıya bağlı "
             "olarak çok oynaktır. Kârlılık oranları klasik şirket mantığıyla yorumlanamaz; "
             "borç yapısı ve öz sermaye durumu daha belirleyicidir.")

    # --- Kârlılık ---------------------------------------------------------
    nm = m.get("net_marj")
    if nm is not None:
        med = sm.get("net_marj")
        kiyas = _kiyas(nm, med)
        if nm <= 0:
            ekle("uyari", "Son 12 ayda zarar",
                 f"Net kâr marjı %{_s(nm, 1)} — şirket son dört çeyrekte toplamda zarar yazmış. "
                 "Zararın tek seferlik bir kalemden mi (kur farkı, değer düşüklüğü) yoksa "
                 "esas faaliyetten mi kaynaklandığı mutlaka incelenmeli." + kiyas)
        elif med is not None and nm >= med * 1.5:
            ekle("iyi", "Sektörün üzerinde kâr marjı",
                 f"Net kâr marjı %{_s(nm, 1)}." + kiyas +
                 " Rakiplerinden daha iyi fiyatlama gücü ya da daha düşük maliyet yapısı olduğuna işaret eder.")
        elif med is not None and nm <= med * 0.6:
            ekle("uyari", "Sektörün gerisinde kâr marjı",
                 f"Net kâr marjı %{_s(nm, 1)}." + kiyas +
                 " Aynı işi yapan şirketler bu satıştan daha fazla kâr çıkarabiliyor.")
        elif nm >= 15:
            ekle("iyi", "Yüksek kâr marjı",
                 f"Her 100 {birim} satıştan {_s(nm, 1)} {birim} net kâr kalıyor. Yüksek sayılan bir orandır." + kiyas)
        else:
            ekle("bilgi", "Kâr marjı sektörüne uygun",
                 f"Net kâr marjı %{_s(nm, 1)}." + kiyas +
                 (" Düşük marjla çalışmak bu iş modelinin doğasıdır; asıl belirleyici olan ciro devir hızıdır."
                  if sektor in ("Perakende", "İlaç Dağıtım", "Teknoloji Dağıtım") else ""))

    roe = m.get("ozkaynak_karliligi")
    if roe is not None:
        if abd:
            # ABD'de enflasyon çıpası anlamsız; sektörler arası kabul gören
            # eşikler kullanılır. Ayrıca yoğun hisse geri alımı özkaynağı
            # küçülttüğü için ROE'yi yapay olarak şişirebiliyor.
            if roe >= 100:
                ekle("bilgi", "ROE olağandışı yüksek",
                     f"ROE %{_s(roe, 0)}. Bu kadar yüksek bir oran genelde şirketin yıllarca hisse "
                     "geri alımı yaparak özkaynağını erittiğini gösterir — payda küçüldüğü için oran "
                     "şişer. Kârlılığın gerçek göstergesi olarak burada net marja ve nakit üretimine bakmak daha doğru.")
            elif roe >= 20:
                ekle("iyi", "Özkaynak kârlılığı çok güçlü",
                     f"ROE %{_s(roe, 1)}. ABD piyasasında %20 üzeri güçlü kabul edilir; şirket "
                     "ortakların sermayesini verimli çalıştırıyor.")
            elif roe >= 12:
                ekle("iyi", "Sağlıklı özkaynak kârlılığı",
                     f"ROE %{_s(roe, 1)}. Uzun vadeli borsa getirisinin üzerinde bir sermaye getirisi.")
            elif roe > 0:
                ekle("uyari", "Düşük özkaynak kârlılığı",
                     f"ROE %{_s(roe, 1)}. ABD'de %10'un altı zayıf sayılır; şirket sermayesinden "
                     "rakiplerine göre daha az kâr çıkarabiliyor.")
        else:
            if roe >= ENFLASYON_CIPA * 1.5:
                ekle("iyi", "Özkaynak kârlılığı çok yüksek",
                     f"ROE %{_s(roe, 1)}. Ortakların koyduğu her 100 TL sermaye yılda {_s(roe, 0)} TL kâr üretiyor. "
                     "Enflasyonun belirgin şekilde üzerinde, yani reel olarak değer yaratıyor.")
            elif roe >= ENFLASYON_CIPA:
                ekle("iyi", "Enflasyonun üzerinde sermaye getirisi",
                     f"ROE %{_s(roe, 1)}. Kabaca enflasyon çıpasının (~%{ENFLASYON_CIPA:.0f}) üzerinde; "
                     "sermaye reel olarak korunuyor.")
            elif roe > 0:
                ekle("uyari", "Sermaye getirisi enflasyonun altında",
                     f"ROE %{_s(roe, 1)}, kabaca %{ENFLASYON_CIPA:.0f} olan enflasyon çıpasının altında. "
                     "Şirket muhasebe olarak kâr ediyor ama ortağın parası reel olarak yerinde sayıyor olabilir. "
                     "Not: enflasyon muhasebesi bu oranı aşağı çekebiliyor.")

    # --- Büyüme -----------------------------------------------------------
    sb, kb = m.get("satis_buyume"), m.get("net_kar_buyume")
    if sb is not None and kb is not None:
        if kb > sb + 10:
            ekle("iyi", "Kâr satıştan hızlı büyüyor",
                 f"Satışlar %{_s(sb, 0)} artarken net kâr %{_s(kb, 0)} artmış. Operasyonel kaldıraç çalışıyor: "
                 "ciro büyürken sabit giderler aynı hızda artmadığı için kârın büyümesi hızlanıyor.")
        elif kb < 0 < sb:
            ekle("uyari", "Satış büyüyor ama kâr düşüyor",
                 f"Satışlar %{_s(sb, 0)} artmasına rağmen net kâr %{abs(kb):.0f} gerilemiş. "
                 "Maliyetler, finansman gideri veya kur farkı kârı aşındırıyor olabilir — "
                 "büyümenin kaliteli olup olmadığı sorgulanmalı.")
        elif sb < 0:
            ekle("uyari", "Satışlar geriliyor",
                 f"Satış gelirleri geçen yılın aynı dönemine göre %{abs(sb):.0f} azalmış. "
                 "Nominal cironun düştüğü bir ortamda enflasyon düşünülünce reel daralma daha da sert demektir.")

    # --- Bilanço ----------------------------------------------------------
    nbf = m.get("net_borc_favok")
    if nbf is not None:
        if nbf < 0:
            ekle("iyi", "Net nakit pozisyonu",
                 f"Şirketin borcundan fazla nakdi var — {_mv(abs(m.get('net_borc') or 0), birim)} net nakit. "
                 "Faiz yükü taşımıyor; faizlerin yüksek olduğu dönemlerde bu ciddi bir avantajdır.")
        elif nbf <= 2:
            ekle("iyi", "Borçluluk düşük",
                 f"Net borç, yıllık FAVÖK'ün {_s(nbf, 1)} katı. Rahat bir seviye; şirket borcunu "
                 "operasyonel kârıyla kolayca çevirebilir.")
        elif nbf <= 4:
            ekle("bilgi", "Borçluluk yönetilebilir",
                 f"Net borç / FAVÖK {_s(nbf, 1)}. Takip edilmesi gereken ama alarm vermeyen bir seviye.")
        else:
            ekle("uyari", "Yüksek borçluluk",
                 f"Net borç, yıllık FAVÖK'ün {_s(nbf, 1)} katı — şirket mevcut kârıyla borcunu kapatmak için "
                 f"{_s(nbf, 0)} yıl çalışması gerekir. Faiz artışları ve kur hareketleri bu şirketi "
                 "diğerlerinden daha sert vurur.")

    co = m.get("cari_oran")
    if co is not None and co < 1:
        ekle("uyari", "Kısa vadeli likidite baskısı",
             f"Cari oran {_s(co, 2)}. Bir yıl içinde ödenecek borçlar, bir yıl içinde nakde dönecek "
             "varlıklardan fazla. Tek başına felaket değil (peşin çalışan perakendecilerde olağandır) "
             "ama nakit akışının izlenmesi gerekir.")

    # --- Döviz ------------------------------------------------------------
    yp = m.get("net_yp_pozisyon")
    if yp is not None and m.get("toplam_varlik"):
        oran = abs(yp) / m["toplam_varlik"] * 100
        if yp < 0 and oran > 10:
            ekle("uyari", "Açık döviz pozisyonu",
                 f"Net {_mv(abs(yp), birim)} açık döviz pozisyonu var; toplam varlıkların {_yuzde_si(oran)} kadar. "
                 "TL değer kaybettiğinde bilançoya kur farkı zararı yazılır. Gelirin de dövizli olup "
                 "olmadığına bakmak gerekir — dövizli gelir bu riski doğal olarak dengeler.")
        elif yp > 0 and oran > 10:
            ekle("iyi", "Fazla döviz pozisyonu",
                 f"Net {_mv(yp, birim)} fazla döviz pozisyonu var. TL değer kaybettiğinde bu kalem kâra katkı yapar.")

    ih = m.get("ihracat_orani")
    if ih is not None:
        if ih >= 50:
            ekle("iyi", "İhracat ağırlıklı gelir",
                 f"Satışların {_yuzde_si(ih)} yurt dışına. Geliri büyük ölçüde döviz olduğu için "
                 "TL'deki değer kaybına karşı doğal koruması var; buna karşılık Avrupa/ABD talebindeki "
                 "yavaşlamaya duyarlıdır.")
        elif ih >= 20:
            ekle("bilgi", "Kısmi ihracat geliri",
                 f"Satışların {_yuzde_si(ih)} yurt dışından geliyor; gelir tabanı kısmen dövizli.")
        else:
            ekle("bilgi", "İç pazara bağlı",
                 f"Satışların sadece {_yuzde_si(ih)} ihracat. Sonuçları büyük ölçüde Türkiye'deki talep, "
                 "faiz ve alım gücü belirliyor.")

    # --- Yatırımlar -------------------------------------------------------
    ys = m.get("yatirim_satis_orani")
    if not banka and ys is not None and m.get("yatirim_harcamasi"):
        if ys >= 15:
            ekle("bilgi", "Ağır yatırım dönemi",
                 f"Son 12 ayda {_mv(m['yatirim_harcamasi'], birim)} sabit sermaye yatırımı yapılmış — "
                 f"satışların {_yuzde_si(ys)}ne denk geliyor. Şirket kapasitesini büyütüyor. "
                 "Bu harcama kısa vadede serbest nakdi ve kârı baskılar; getirisi birkaç yıl sonra görünür.")
        elif ys >= 5:
            ekle("bilgi", "Düzenli yatırım",
                 f"Yatırım harcaması {_mv(m['yatirim_harcamasi'], birim)} — satışların {_yuzde_si(ys)}. "
                 "Mevcut kapasiteyi yenileyen normal bir seviye.")
        else:
            ekle("bilgi", "Düşük yatırım ihtiyacı",
                 f"Yatırım harcaması satışların sadece {_yuzde_si(ys)}. Ürettiği nakdin büyük kısmı "
                 "şirkette kalıyor; temettü veya borç azaltma kapasitesi yüksek.")

    snf = m.get("serbest_nakit_akim")
    if not banka and snf is not None:
        if snf < 0:
            ekle("uyari", "Serbest nakit akımı negatif",
                 "Şirket faaliyetlerinden ürettiği nakitten fazlasını yatırıma harcıyor. "
                 "Büyüme dönemlerinde normaldir ama uzun sürerse borçlanma veya sermaye artırımı ihtiyacı doğurur.")
        elif snf > 0:
            # Nakit akımı / piyasa değeri oranı ikisinin aynı para biriminde
            # olmasını gerektirir. TSM gibi şirketlerde nakit TWD, piyasa
            # değeri USD; bu yüzden mali tablo para birimine çevrilmiş
            # piyasa değeri (piyasa_degeri_mali) kullanılır. Çevrim
            # yapılamadıysa alan boş gelir ve oran hesaplanmaz.
            pd_mali = m.get("piyasa_degeri_mali") or (
                m["piyasa_degeri"] if m.get("piyasa_degeri")
                and not m.get("para_uyusmazligi") else None)
            verim = snf / pd_mali * 100 if pd_mali else None
            if verim is not None and verim >= 10:
                ekle("iyi", "Güçlü nakit üretimi",
                     f"Son 12 ayda {_mv(snf, birim)} serbest nakit üretmiş; piyasa değerinin "
                     f"{_yuzde_si(verim)}ne denk geliyor. Muhasebe kârı değil, gerçekten kasaya "
                     "giren para olduğu için kaliteli bir göstergedir.")
            elif verim is None and snf > 0:
                ekle("iyi", "Pozitif serbest nakit akımı",
                     f"Son 12 ayda {_mv(snf, birim)} serbest nakit üretmiş — yatırımlarını "
                     "kendi ürettiği nakitle karşılayıp üstüne para artırıyor.")

    tv = m.get("temettu_verimi")
    if tv is not None and tv >= 2:
        ekle("iyi", "Temettü ödemesi",
             f"Son 12 ayda {_mv(m.get('temettu_odemesi') or 0, birim)} temettü dağıtılmış; "
             f"bugünkü fiyata göre %{_s(tv, 1)} verim. Temettü, şirketin nakdinin gerçek olduğunun kanıtıdır.")

    # --- Banka özel -------------------------------------------------------
    if banka:
        oo = m.get("ozkaynak_orani")
        if oo is not None:
            if oo >= 10:
                ekle("iyi", "Güçlü sermaye tabanı",
                     f"Özkaynaklar toplam aktifin {_yuzde_si(oo)}. Bankalar için rahat bir tampon; "
                     "kredi zararlarını karşılama kapasitesi yüksek.")
            elif oo < 7:
                ekle("uyari", "İnce sermaye tamponu",
                     f"Özkaynak / aktif oranı %{_s(oo, 1)}. Kredi zararlarına karşı tampon görece dar. "
                     "Bankalarda bu oran düştükçe kredi büyümesi de yavaşlamak zorunda kalır.")
        if m.get("mevduat") and m.get("toplam_varlik"):
            mo = m["mevduat"] / m["toplam_varlik"] * 100
            ekle("bilgi", "Fonlama yapısı",
                 f"Aktiflerin {_yuzde_si(mo)} mevduatla fonlanıyor. Mevduat ağırlığı yüksek bankalar "
                 "genelde daha ucuz ve istikrarlı fonlanır; piyasa dalgalanmalarına daha az açıktır.")
        nfm = m.get("net_faiz_marji")
        if nfm is not None:
            ekle("bilgi", "Net faiz marjı",
                 f"Net faiz geliri, aktiflerin {_yuzde_si(nfm)}ne denk geliyor. Bankanın topladığı parayla "
                 "kullandırdığı kredi arasındaki farkı gösterir; faiz indirim dönemlerinde genelde genişler.")

    # --- Değerleme --------------------------------------------------------
    fk, pddd = m.get("fiyat_kazanc"), m.get("pd_dd")
    if fk is not None:
        med = sm.get("fiyat_kazanc")
        kiyas = f" Sektör medyanı {_s(med)}." if med else ""
        if fk < 5:
            ekle("iyi", "Düşük fiyat/kazanç",
                 f"F/K {_s(fk, 1)} — şirket bugünkü kârını sürdürürse piyasa değerini {_s(fk, 1)} yılda "
                 f"kâr olarak geri üretir.{kiyas} Düşük F/K ya ucuzluğa ya da piyasanın bu kârın "
                 "sürmeyeceğini düşünmesine işaret eder; hangisi olduğunu anlamak için kârın "
                 "kaynağına bakmak gerekir.")
        elif fk > 25:
            ekle("uyari", "Yüksek fiyat/kazanç",
                 f"F/K {_s(fk, 1)}.{kiyas} Fiyat, mevcut kârın çok üzerinde. Bu ancak kârın hızla "
                 "büyümesi hâlinde haklı çıkar; büyüme yavaşlarsa fiyat sert düzeltebilir.")
        elif med:
            ekle("bilgi", "Değerleme sektöre yakın",
                 f"F/K {_s(fk, 1)}.{kiyas} Sektör içinde olağan bir seviyede fiyatlanıyor.")
    if pddd is not None:
        if pddd < 1:
            ekle("iyi", "Defter değerinin altında",
                 f"PD/DD {_s(pddd, 2)}. Piyasa, şirkete muhasebe defterindeki özkaynağından daha düşük "
                 "değer biçiyor. Ya piyasa karamsar ya da varlıkların defterdeki değeri gerçekçi değil.")
        elif pddd > 5:
            ekle("uyari", "Defter değerinin çok üstünde",
                 f"PD/DD {_s(pddd, 2)}. Yatırımcılar şirketin varlıklarına değil, gelecekteki kazanma "
                 "gücüne prim ödüyor. Beklenti karşılanmazsa düşüş sert olur.")

    # --- Fiyat / risk -----------------------------------------------------
    eg = f.get("endekse_gore_1y")
    if eg is not None:
        if eg > 15:
            ekle("iyi", "Endeksten iyi performans",
                 f"Son 1 yılda {endeks_adi}'ü {_s(eg, 0)} puan geride bırakmış. "
                 "Piyasa bu şirkete diğerlerinden daha olumlu bakıyor.")
        elif eg < -15:
            ekle("uyari", "Endeksin gerisinde",
                 f"Son 1 yılda {endeks_adi}'ün {_s(abs(eg), 0)} puan gerisinde kalmış. "
                 "Bu bir fırsat da olabilir, piyasanın gördüğü bir sorunun işareti de — "
                 "mali tablolardaki eğilimle birlikte okunmalı.")

    vol = f.get("volatilite")
    if vol is not None:
        if vol >= 55:
            ekle("uyari", "Çok oynak",
                 f"Yıllık volatilite %{_s(vol, 0)}. Bu hissede sert iniş çıkışlar olağandır. "
                 "Kısa vadede ihtiyaç duyacağınız para için uygun değildir.")
        elif vol <= 30:
            ekle("bilgi", "Görece sakin seyir",
                 f"Yıllık volatilite %{_s(vol, 0)}. BIST ortalamasına göre daha az oynak.")

    md = f.get("max_dusus")
    if md is not None and md <= -50:
        ekle("uyari", "Geçmişte sert düşüş yaşadı",
             f"Son 3 yıl içinde zirveden %{abs(md):.0f} geri çekilme yaşanmış. "
             "Aynı büyüklükte bir düşüş tekrar yaşanabilir; pozisyon büyüklüğünü buna göre düşünmek gerekir.")

    hao = f.get("halka_aciklik")
    if hao is not None and hao < 20:
        ekle("uyari", "Düşük halka açıklık",
             f"Hisselerin sadece {_yuzde_si(hao)} piyasada işlem görüyor. Az sayıda emirle fiyat sert "
             "oynayabilir; çıkmak istediğinizde alıcı bulmak zorlaşabilir.")

    return n
