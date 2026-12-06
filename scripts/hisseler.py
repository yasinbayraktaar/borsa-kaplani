# -*- coding: utf-8 -*-
"""BIST hisse evreni: kod, sirket adi, sektor, mali tablo grubu ve is tanimi.

grup:  XI_29 -> sinai/ticari sirketler (klasik bilanco + gelir tablosu)
       UFRS  -> banka ve finans kuruluslari (farkli kalem kodlari)
"""


def _s(ad, sektor, aciklama, grup="XI_29"):
    return {"ad": ad, "sektor": sektor, "aciklama": aciklama, "grup": grup}


HISSELER = {
    # --- Bankacilik -------------------------------------------------------
    "AKBNK": _s("Akbank", "Bankacılık",
                "Sabancı Holding'in bankası. Kurumsal, ticari ve bireysel bankacılıkta faaliyet gösterir; kredi kartı (Axess) ve dijital bankacılıkta güçlü konumdadır.", "UFRS"),
    "GARAN": _s("Garanti BBVA", "Bankacılık",
                "Çoğunluk hissesi İspanyol BBVA'ya ait özel banka. Dijital bankacılık altyapısı ve kredi kartı (Bonus) ağıyla öne çıkar.", "UFRS"),
    "ISCTR": _s("İş Bankası (C)", "Bankacılık",
                "Türkiye'nin en büyük özel bankalarından. Bankacılığın yanında İş Yatırım, Şişecam ve İş GYO gibi geniş bir iştirak portföyü taşır.", "UFRS"),
    "YKBNK": _s("Yapı ve Kredi Bankası", "Bankacılık",
                "Koç Holding kontrolündeki özel banka. Kredi kartı (World) ve bireysel bankacılıkta yüksek pazar payına sahiptir.", "UFRS"),
    "VAKBN": _s("VakıfBank", "Bankacılık",
                "Kamu sermayeli mevduat bankası. Kurumsal krediler ve konut kredilerinde ağırlıklı konumdadır.", "UFRS"),
    "HALKB": _s("Halkbank", "Bankacılık",
                "Kamu bankası. KOBİ ve esnaf kredilerinde geleneksel olarak uzmanlaşmıştır.", "UFRS"),
    "TSKB": _s("T.S.K.B.", "Bankacılık",
               "Kalkınma ve yatırım bankası. Yenilenebilir enerji ve sürdürülebilirlik odaklı uzun vadeli proje finansmanı sağlar.", "UFRS"),
    "ALBRK": _s("Albaraka Türk", "Bankacılık",
                "Katılım bankacılığı modeliyle çalışan, faizsiz finans ürünleri sunan banka.", "UFRS"),
    "SKBNK": _s("Şekerbank", "Bankacılık",
                "Anadolu'da tarım ve KOBİ bankacılığına odaklanan orta ölçekli banka.", "UFRS"),

    # --- Holding ----------------------------------------------------------
    "KCHOL": _s("Koç Holding", "Holding",
                "Türkiye'nin en büyük holdingi. Otomotiv (Ford Otosan, Tofaş), dayanıklı tüketim (Arçelik), enerji (Tüpraş, Aygaz) ve finans (Yapı Kredi) ana kollarıdır."),
    "SAHOL": _s("Sabancı Holding", "Holding",
                "Bankacılık (Akbank), enerji (Enerjisa), çimento, sanayi ve dijital iş kollarında faaliyet gösteren holding."),
    "AGHOL": _s("Anadolu Grubu Holding", "Holding",
                "Anadolu Efes, Coca-Cola İçecek, Migros ve McDonald's Türkiye gibi tüketim odaklı şirketleri çatısında toplayan holding."),
    "ALARK": _s("Alarko Holding", "Holding",
                "Taahhüt (altyapı, metro), enerji üretimi ve dağıtımı, sanayi ve turizm alanlarında faaliyet gösterir."),
    "GLYHO": _s("Global Yatırım Holding", "Holding",
                "Liman işletmeciliği (kruvaziyer limanları), enerji ve finans alanlarında yatırımları olan holding."),
    "TKFEN": _s("Tekfen Holding", "Holding",
                "Taahhüt (petrol, gaz ve altyapı projeleri) ile tarımsal sanayi (gübre) ana iş kollarıdır."),
    "DOHOL": _s("Doğan Holding", "Holding",
                "Enerji, madencilik, finans, gayrimenkul ve internet girişimlerinde faaliyet gösteren holding."),

    # --- Sanayi / Cam -----------------------------------------------------
    "SISE": _s("Şişecam", "Cam & Kimya",
               "Düzcam, cam ambalaj, cam ev eşyası ve kimyasallar (soda, krom) üreticisi. Üretiminin büyük kısmını yurt dışına satar; çok sayıda ülkede fabrikası vardır."),
    "ENKAI": _s("Enka İnşaat", "İnşaat & Taahhüt",
                "Uluslararası müteahhitlik, enerji üretimi ve gayrimenkul kiralama yapar. Yüksek nakit pozisyonu ve döviz varlıklarıyla bilinir."),

    # --- Ulastirma --------------------------------------------------------
    "THYAO": _s("Türk Hava Yolları", "Ulaştırma",
                "300'den fazla noktaya uçan bayrak taşıyıcı havayolu. Gelirinin büyük kısmı dövizdir; yakıt fiyatı, yolcu doluluğu ve geniş uçak alım programı sonuçları belirler."),
    "PGSUS": _s("Pegasus Hava Yolları", "Ulaştırma",
                "Düşük maliyetli havayolu modeliyle çalışır. Yan gelirler (bagaj, koltuk seçimi) kârlılıkta önemli paya sahiptir."),
    "TAVHL": _s("TAV Havalimanları", "Ulaştırma",
                "Havalimanı işletmeciliği yapar; yurt dışında çok sayıda terminal işletir. Gelirleri yolcu sayısına ve dövize bağlıdır."),

    # --- Otomotiv ---------------------------------------------------------
    "FROTO": _s("Ford Otosan", "Otomotiv",
                "Ford'un Avrupa ticari araç üretim merkezi. Transit ve Custom modellerini üretip ağırlıklı olarak Avrupa'ya ihraç eder; Romanya fabrikasıyla kapasitesini büyüttü."),
    "TOASO": _s("Tofaş Oto Fabrika", "Otomotiv",
                "Koç Holding ve Stellantis ortaklığı. Binek ve hafif ticari araç üretir, üretiminin önemli kısmını ihraç eder."),
    "TTRAK": _s("Türk Traktör", "Otomotiv",
                "Türkiye'nin en büyük traktör üreticisi. Talebi tarım gelirlerine ve kredi faizlerine duyarlıdır."),
    "OTKAR": _s("Otokar", "Otomotiv & Savunma",
                "Otobüs, minibüs ve zırhlı askeri araç üreticisi. Savunma sanayi ihaleleri kârlılığında belirleyicidir."),
    "KARSN": _s("Karsan Otomotiv", "Otomotiv",
                "Otobüs ve hafif ticari araç üretir; elektrikli ve otonom otobüs projeleriyle Avrupa ve ABD pazarlarına açılmaktadır."),
    "DOAS": _s("Doğuş Otomotiv", "Otomotiv",
               "Volkswagen Grubu markalarının (VW, Audi, Skoda, Seat) Türkiye distribütörü. Kârı satış hacmi ve kur farkına duyarlıdır."),
    "EGEEN": _s("Ege Endüstri", "Otomotiv Yan Sanayi",
                "Ağır ticari araçlar için şasi ve döküm parçalar üretir; üretiminin çok büyük bölümünü ihraç eder."),
    "BRISA": _s("Brisa Bridgestone", "Otomotiv Yan Sanayi",
                "Lastik üreticisi (Lassa, Bridgestone). İç pazar talebi ve ihracat dengesiyle çalışır."),

    # --- Savunma & Enerji -------------------------------------------------
    "ASELS": _s("Aselsan", "Savunma",
                "Türkiye'nin en büyük savunma elektroniği şirketi. Radar, elektronik harp, haberleşme ve optik sistemler üretir; bakiye siparişi çok yıllı gelir görünürlüğü sağlar."),
    "TUPRS": _s("Tüpraş", "Enerji & Rafineri",
                "Türkiye'nin tek ham petrol rafinericisi. Kârlılığı ürün ile ham petrol arasındaki rafineri marjına ve kura bağlıdır; SAF ve yenilenebilir yatırımları vardır."),
    "ENJSA": _s("Enerjisa Enerji", "Enerji Dağıtım",
                "Elektrik dağıtım ve perakende satış şirketi. Geliri düzenlenmiş tarifelere (RAB modeli) bağlı olduğu için görece öngörülebilirdir."),
    "AKSEN": _s("Aksa Enerji", "Enerji Üretim",
                "Doğal gaz ve kömür santralleri işletir; Afrika ve Orta Asya'da yurt dışı santral yatırımları vardır."),
    "ZOREN": _s("Zorlu Enerji", "Enerji Üretim",
                "Jeotermal, rüzgâr ve doğal gaz santralleri işletir; elektrikli araç şarj ağı (ZES) yatırımı bulunur."),
    "AYDEM": _s("Aydem Yenilenebilir Enerji", "Enerji Üretim",
                "Hidroelektrik, rüzgâr ve jeotermal santrallerden yenilenebilir elektrik üretir."),
    "SMRTG": _s("Smart Güneş Enerjisi", "Enerji & Sanayi",
                "Güneş paneli ve hücre üretimi yapar; yenilenebilir enerji yatırım dalgasından beslenir."),
    "KONTR": _s("Kontrolmatik Teknoloji", "Enerji & Teknoloji",
                "Endüstriyel otomasyon, enerji depolama (batarya) ve altyapı projeleri yürütür."),
    "ASTOR": _s("Astor Enerji", "Elektrik Ekipman",
                "Güç transformatörü ve şalt ekipmanı üreticisi. Küresel elektrik şebekesi yenileme yatırımlarıyla ihracatı hızla büyümüştür."),

    # --- Perakende & Tuketim ---------------------------------------------
    "BIMAS": _s("BİM Birleşik Mağazalar", "Perakende",
                "İndirim marketi zinciri. Sınırlı ürün çeşidi ve yüksek ciro devir hızıyla düşük marj - yüksek hacim modeli uygular; Fas ve Mısır'da da faaliyet gösterir."),
    "MGROS": _s("Migros Ticaret", "Perakende",
                "Süpermarket zinciri. Online market tarafında güçlüdür; mağaza açılış hızı büyümenin ana kaynağıdır."),
    "SOKM": _s("Şok Marketler", "Perakende",
               "İndirim market zinciri. Yaygın mağaza ağı ve kendi markalı ürün stratejisiyle çalışır."),
    "BIZIM": _s("Bizim Toptan", "Perakende",
                "Toptan gıda ve tüketim ürünleri satışı yapar; bakkal, market ve HORECA kanalına hizmet verir."),
    "MAVI": _s("Mavi Giyim", "Perakende & Tekstil",
               "Denim ağırlıklı hazır giyim markası; Türkiye dışında ABD ve Avrupa'da da satış yapar."),
    "ULKER": _s("Ülker Bisküvi", "Gıda",
                "Bisküvi, çikolata ve kek üreticisi. Yurt dışı operasyonları ve kakao ile buğday gibi emtia fiyatları marjını doğrudan etkiler."),
    "CCOLA": _s("Coca-Cola İçecek", "İçecek",
                "Coca-Cola'nın Türkiye, Orta Asya ve Pakistan şişeleyicisi. Büyümenin ana kaynağı yurt dışı pazarlardaki hacim artışıdır."),
    "AEFES": _s("Anadolu Efes", "İçecek",
                "Bira (Efes) ve meşrubat (CCI üzerinden) operasyonlarını birleştiren içecek grubu. Rusya ve Orta Asya bira pazarında güçlüdür."),
    "TATGD": _s("Tat Gıda", "Gıda",
                "Salça, ketçap, makarna ve süt ürünleri üretir; Koç Grubu şirketidir."),
    "TUKAS": _s("Tukaş Gıda", "Gıda",
                "Salça, konserve ve hazır gıda üreticisi; ihracat ağırlıklı çalışır."),

    # --- Dayanikli tuketim & Telekom -------------------------------------
    "ARCLK": _s("Arçelik", "Dayanıklı Tüketim",
                "Beyaz eşya ve elektronik üreticisi (Arçelik, Beko, Grundig). Avrupa'da geniş üretim ve satış ağı vardır; Whirlpool Avrupa birleşmesiyle ölçeği büyüdü."),
    "VESTL": _s("Vestel", "Dayanıklı Tüketim",
                "Televizyon ve beyaz eşya üreticisi; Avrupa'ya hem fason hem kendi markasıyla ihracat yapar."),
    "VESBE": _s("Vestel Beyaz Eşya", "Dayanıklı Tüketim",
                "Buzdolabı, çamaşır makinesi ve klima üretir; üretiminin büyük kısmı ihracata gider."),
    "TCELL": _s("Turkcell", "Telekom",
                "Mobil ve sabit telekom operatörü. Veri kullanımı, ARPU artışı, dijital servisler ve veri merkezi yatırımları büyümeyi taşır."),
    "TTKOM": _s("Türk Telekom", "Telekom",
                "Sabit hat, fiber internet ve mobil hizmetler sunar. Fiber altyapısı en geniş olan operatördür."),

    # --- Demir-Celik ------------------------------------------------------
    "EREGL": _s("Ereğli Demir Çelik", "Demir-Çelik",
                "Türkiye'nin en büyük yassı çelik üreticisi (OYAK Grubu). Kârı çelik ile cevher fiyatı arasındaki makasa ve otomotiv ile beyaz eşya talebine bağlıdır."),
    "KRDMD": _s("Kardemir (D)", "Demir-Çelik",
                "Uzun ürün ve demiryolu rayı üreticisi. Altyapı ve inşaat talebine duyarlıdır."),
    "ISDMR": _s("İskenderun Demir Çelik", "Demir-Çelik",
                "Ereğli grubunun yassı ve uzun çelik üreten tesisi."),
    "CEMTS": _s("Çemtaş Çelik", "Demir-Çelik",
                "Otomotiv ve makine sanayine yönelik alaşımlı çelik çubuk üretir."),
    "BRSAN": _s("Borusan Boru", "Demir-Çelik",
                "Çelik boru üreticisi; enerji nakil hatları ve inşaat sektörüne satış yapar, ABD ve Avrupa'ya ihracat gerçekleştirir."),

    # --- Kimya & Ilac -----------------------------------------------------
    "PETKM": _s("Petkim", "Petrokimya",
                "Türkiye'nin tek entegre petrokimya üreticisi (SOCAR grubu). Kârı nafta-etilen makasına ve küresel petrokimya döngüsüne bağlıdır."),
    "SASA": _s("Sasa Polyester", "Petrokimya",
               "Polyester elyaf, iplik ve PTA üreticisi. Büyük kapasite yatırımlarını yüksek borçlanmayla finanse etmesiyle dikkat çeker."),
    "GUBRF": _s("Gübre Fabrikaları", "Kimya & Gübre",
                "Kimyevi gübre üreticisi; İran'daki Razi iştiraki ve doğal gaz maliyeti sonuçlarında belirleyicidir."),
    "HEKTS": _s("Hektaş", "Kimya & Tarım",
                "Zirai ilaç, tohum ve hayvan sağlığı ürünleri üretir ve dağıtır."),
    "ALKIM": _s("Alkim Kimya", "Kimya",
                "Sodyum sülfat ve türev kimyasallar üretir; ihracat ağırlıklıdır."),
    "AKSA": _s("Aksa Akrilik", "Kimya",
               "Dünyanın en büyük akrilik elyaf üreticisi; karbon elyaf (DowAksa) yatırımı stratejik önemdedir."),
    "KORDS": _s("Kordsa", "Kimya & Sanayi",
                "Lastik güçlendirme (kord bezi) ve kompozit malzeme üreticisi; küresel lastik üreticilerine satış yapar."),
    "DEVA": _s("Deva Holding", "İlaç",
               "Jenerik ilaç üreticisi; geniş ürün portföyü ve ihracat operasyonu vardır."),
    "SELEC": _s("Selçuk Ecza Deposu", "İlaç Dağıtım",
                "Türkiye'nin en büyük ilaç dağıtım şirketi. Düşük marjla çok yüksek ciro döndürür; kârlılığı ilaç fiyat kararnamesine duyarlıdır."),
    "MPARK": _s("MLP Sağlık (Medical Park)", "Sağlık",
                "Türkiye'nin en büyük özel hastane zincirlerinden. Sağlık turizmi döviz geliri sağlar."),
    "LKMNH": _s("Lokman Hekim", "Sağlık",
                "Özel hastane zinciri işletir; sağlık turizmi gelirleri artmaktadır."),

    # --- Cimento ----------------------------------------------------------
    "AKCNS": _s("Akçansa Çimento", "Çimento",
                "Sabancı ve Heidelberg ortaklığı çimento üreticisi. İnşaat talebi ve enerji maliyeti kârını belirler."),
    "CIMSA": _s("Çimsa Çimento", "Çimento",
                "Gri ve beyaz çimento üreticisi; beyaz çimentoda küresel ölçekte önemli oyuncudur, ihracat payı yüksektir."),
    "OYAKC": _s("Oyak Çimento", "Çimento",
                "Türkiye'nin en büyük çimento üreticilerinden; yaygın fabrika ağına sahiptir."),

    # --- Teknoloji --------------------------------------------------------
    "LOGO": _s("Logo Yazılım", "Teknoloji",
               "Kurumsal kaynak planlama (ERP) ve muhasebe yazılımları üretir. Abonelik modeline geçişi tekrarlayan gelir yaratır."),
    "ARENA": _s("Arena Bilgisayar", "Teknoloji Dağıtım",
                "Bilişim ürünleri distribütörü; düşük marjlı ama yüksek hacimli dağıtım işi yapar."),
    "INDES": _s("İndeks Bilgisayar", "Teknoloji Dağıtım",
                "Teknoloji ürünleri dağıtımı yapar; büyük küresel markaların Türkiye distribütörlerindendir."),
    "KAREL": _s("Karel Elektronik", "Teknoloji",
                "Haberleşme cihazları, elektronik üretim hizmetleri ve savunma elektroniği alanlarında çalışır."),
    "NETAS": _s("Netaş Telekom", "Teknoloji",
                "Telekom altyapısı, siber güvenlik ve sistem entegrasyonu çözümleri sunar."),

    # --- Madencilik & Gayrimenkul ----------------------------------------
    "EKGYO": _s("Emlak Konut GYO", "Gayrimenkul",
                "TOKİ iştiraki, Türkiye'nin en büyük GYO'su. Gelir paylaşımı modeliyle konut projeleri geliştirir; arsa stoku çok büyüktür."),
    "TRGYO": _s("Torunlar GYO", "Gayrimenkul",
                "AVM, ofis ve konut projeleri geliştirir ve kiralar; kira gelirleri döviz endekslidir."),
    "ISGYO": _s("İş GYO", "Gayrimenkul",
                "Ofis, AVM ve otel gayrimenkulleri geliştirir ve kiralar."),
    "AKFGY": _s("Akfen GYO", "Gayrimenkul",
                "Otel gayrimenkullerine yatırım yapan GYO; gelirleri turizm doluluk oranlarına bağlıdır."),

    # --- Sigorta ----------------------------------------------------------
    "AGESA": _s("Agesa Hayat ve Emeklilik", "Sigorta",
                "Hayat sigortası ve bireysel emeklilik (BES) şirketi. Fon büyüklüğü ve teknik kâr sonuçlarını belirler.", "UFRS"),
    "ANHYT": _s("Anadolu Hayat Emeklilik", "Sigorta",
                "Türkiye'nin en büyük bireysel emeklilik şirketlerinden; İş Bankası grubuna aittir.", "UFRS"),
    "TURSG": _s("Türkiye Sigorta", "Sigorta",
                "Kamu sermayeli elementer sigorta şirketi; yangın, kaza ve sağlık branşlarında faaliyet gösterir.", "UFRS"),

    # --- Diger ------------------------------------------------------------
    "YATAS": _s("Yataş", "Mobilya",
                "Yatak ve mobilya üreticisi; bayi ve mağaza ağıyla perakende satış yapar."),
    "GSRAY": _s("Galatasaray Sportif", "Spor",
                "Galatasaray Spor Kulübü'nün sportif faaliyetlerini yöneten şirket; gelirleri yayın, transfer ve sponsorluktan oluşur."),
    "FENER": _s("Fenerbahçe Futbol", "Spor",
                "Fenerbahçe'nin futbol faaliyetlerini yürüten şirket."),
    "BJKAS": _s("Beşiktaş Futbol", "Spor",
                "Beşiktaş'ın futbol faaliyetlerini yürüten şirket."),
}

# Varsayilan takip listesi: en likit ve en cok islem goren hisseler
VARSAYILAN_LISTE = [
    "THYAO", "ASELS", "TUPRS", "KCHOL", "SAHOL", "GARAN", "AKBNK", "ISCTR",
    "YKBNK", "EREGL", "BIMAS", "FROTO", "TOASO", "ARCLK", "SISE", "TCELL",
    "PETKM", "SASA", "EKGYO", "PGSUS", "MGROS", "TTKOM", "ENKAI", "TAVHL",
    "ASTOR", "AEFES", "CCOLA", "ULKER", "TTRAK", "VAKBN", "HALKB", "ENJSA",
]


# Detayli sektorlerin cogunda 1-2 sirket var; medyan kiyasi icin daha genis
# gruplara ihtiyac duyuluyor. Kiyas once detayli sektorde, yeterli sirket
# yoksa bu genis grupta yapilir.
SEKTOR_GRUBU = {
    "Bankacılık": "Finans", "Sigorta": "Finans", "Holding": "Finans",
    "Otomotiv": "Otomotiv & Yan Sanayi", "Otomotiv Yan Sanayi": "Otomotiv & Yan Sanayi",
    "Otomotiv & Savunma": "Otomotiv & Yan Sanayi",
    "Demir-Çelik": "Ağır Sanayi", "Çimento": "Ağır Sanayi", "Cam & Kimya": "Ağır Sanayi",
    "Petrokimya": "Kimya & Enerji", "Kimya": "Kimya & Enerji",
    "Kimya & Gübre": "Kimya & Enerji", "Kimya & Tarım": "Kimya & Enerji",
    "Kimya & Sanayi": "Kimya & Enerji", "Enerji & Rafineri": "Kimya & Enerji",
    "Enerji Üretim": "Kimya & Enerji", "Enerji Dağıtım": "Kimya & Enerji",
    "Enerji & Sanayi": "Kimya & Enerji", "Enerji & Teknoloji": "Kimya & Enerji",
    "Elektrik Ekipman": "Kimya & Enerji",
    "Perakende": "Tüketim", "Perakende & Tekstil": "Tüketim", "Gıda": "Tüketim",
    "İçecek": "Tüketim", "Dayanıklı Tüketim": "Tüketim", "Mobilya": "Tüketim",
    "Teknoloji": "Teknoloji & Telekom", "Teknoloji Dağıtım": "Teknoloji & Telekom",
    "Telekom": "Teknoloji & Telekom", "Savunma": "Teknoloji & Telekom",
    "İlaç": "Sağlık", "İlaç Dağıtım": "Sağlık", "Sağlık": "Sağlık",
    "Gayrimenkul": "Gayrimenkul & İnşaat", "İnşaat & Taahhüt": "Gayrimenkul & İnşaat",
    "Ulaştırma": "Ulaştırma",
    "Madencilik": "Madencilik", "Madencilik & Enerji": "Madencilik",
    "Spor": "Diğer",
}


def sektor_grubu(sektor):
    return SEKTOR_GRUBU.get(sektor, "Diğer")


def hisse_listesi():
    return sorted(HISSELER.keys())


def bilgi(kod):
    return HISSELER.get(kod.upper())


def banka_mi(kod):
    h = HISSELER.get(kod.upper())
    return bool(h and h["grup"] == "UFRS")
