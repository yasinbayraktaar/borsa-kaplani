# -*- coding: utf-8 -*-
"""ABD hisse evreni.

Midas üzerinden işlem gören, en çok tercih edilen ABD hisseleri.
Sektör adları BIST tarafıyla aynı dili kullanır ki karşılaştırma tutarlı olsun.
"""


def _s(ad, sektor, aciklama):
    return {"ad": ad, "sektor": sektor, "aciklama": aciklama, "pazar": "ABD", "para": "USD"}


HISSELER = {
    # --- Teknoloji: donanım ve yarı iletken ------------------------------
    "AAPL": _s("Apple", "Teknoloji Donanım",
               "iPhone, Mac ve iPad üreticisi. Gelirinin giderek artan kısmı App Store, iCloud ve Apple Music gibi yüksek marjlı servislerden geliyor; bu geçiş kârlılığını yukarı çekiyor."),
    "MSFT": _s("Microsoft", "Yazılım & Bulut",
               "Windows ve Office'in yanında Azure bulut platformunu işletiyor. OpenAI ortaklığıyla yapay zekâ altyapısında en agresif yatırım yapan şirketlerden."),
    "NVDA": _s("NVIDIA", "Yarı İletken",
               "Yapay zekâ veri merkezlerinde kullanılan GPU'ların baskın üreticisi. Gelirinin büyük kısmı artık oyun kartlarından değil, veri merkezi çiplerinden geliyor."),
    "AVGO": _s("Broadcom", "Yarı İletken",
               "Ağ ve haberleşme çipleri ile kurumsal yazılım üretiyor. VMware satın alımıyla yazılım tarafını büyüttü; özel yapay zekâ çiplerinde de güçlü."),
    "AMD": _s("AMD", "Yarı İletken",
               "İşlemci ve grafik kartı üreticisi. Sunucu işlemcilerinde Intel'den pazar payı alıyor, yapay zekâ hızlandırıcılarında NVIDIA'ya rakip olmaya çalışıyor."),
    "INTC": _s("Intel", "Yarı İletken",
               "Klasik işlemci devi. Üretim teknolojisinde geri kaldıktan sonra kendi döküm (foundry) işini kurarak toparlanmaya çalışıyor; bu dönüşüm çok pahalı."),
    "TSM": _s("TSMC", "Yarı İletken",
              "Dünyanın en büyük çip üreticisi. Apple, NVIDIA ve AMD dahil neredeyse tüm gelişmiş çipler burada üretiliyor. Tayvan'daki jeopolitik risk en büyük belirsizliği."),
    "QCOM": _s("Qualcomm", "Yarı İletken",
               "Akıllı telefon modem ve işlemcileri üretiyor; ayrıca patent lisanslarından yüksek marjlı gelir elde ediyor."),
    "MU": _s("Micron", "Yarı İletken",
             "Bellek (DRAM ve NAND) üreticisi. Yapay zekâ sunucularının ihtiyaç duyduğu yüksek bant genişlikli bellekte öne çıktı. Bellek fiyatları çok döngüseldir."),
    "ARM": _s("Arm Holdings", "Yarı İletken",
              "Çip tasarım mimarisini lisanslıyor; kendisi üretim yapmaz. Dünyadaki telefonların neredeyse tamamı Arm mimarisi kullanır."),

    # --- İnternet ve yazılım ---------------------------------------------
    "GOOGL": _s("Alphabet (Google)", "İnternet",
                "Google arama, YouTube ve Android'in sahibi. Gelirin büyük kısmı reklamdan; Google Cloud ve Gemini yapay zekâ tarafı büyüme kolu."),
    "META": _s("Meta Platforms", "İnternet",
               "Facebook, Instagram ve WhatsApp'ın sahibi. Reklam geliriyle çalışıyor; metaverse ve yapay zekâ yatırımları büyük nakit yakıyor."),
    "AMZN": _s("Amazon", "İnternet & Perakende",
               "Dünyanın en büyük çevrimiçi perakendecisi. Asıl kârı ise AWS bulut biriminden geliyor — perakende düşük marjlı, bulut yüksek marjlı."),
    "NFLX": _s("Netflix", "Medya",
               "Abonelik tabanlı video platformu. Şifre paylaşımını kısıtlama ve reklamlı paket sonrası abone başına gelirini artırdı."),
    "CRM": _s("Salesforce", "Yazılım & Bulut",
              "Kurumsal müşteri ilişkileri yönetimi (CRM) yazılımında lider. Abonelik modeliyle tekrarlayan gelir üretiyor."),
    "ORCL": _s("Oracle", "Yazılım & Bulut",
               "Kurumsal veritabanı devi. Yapay zekâ eğitimi için bulut altyapısı kiralamaya yönelerek yeni bir büyüme kolu açtı; bu yatırımlar borcunu artırdı."),
    "ADBE": _s("Adobe", "Yazılım & Bulut",
               "Photoshop, Illustrator ve PDF araçlarının üreticisi. Abonelik modeline geçişi kârlılığını istikrarlı hâle getirdi."),
    "PLTR": _s("Palantir", "Yazılım & Bulut",
               "Devletler ve büyük şirketler için veri analizi platformları geliştiriyor. Savunma ve istihbarat sözleşmeleri ağırlıklı; değerlemesi çok yüksek."),
    "UBER": _s("Uber", "İnternet",
               "Yolcu taşıma ve yemek teslimatı platformu. Uzun süre zarar ettikten sonra kârlılığa geçti; ölçek arttıkça marjı genişliyor."),
    "ABNB": _s("Airbnb", "İnternet",
               "Kısa dönem konaklama kiralama platformu. Kendi mülkü olmadığı için sermaye ihtiyacı düşük, nakit üretimi güçlü."),
    "SHOP": _s("Shopify", "Yazılım & Bulut",
               "Küçük ve orta ölçekli işletmelere çevrimiçi mağaza altyapısı sağlıyor. Geliri müşterilerinin satış hacmiyle birlikte büyüyor."),
    "SPOT": _s("Spotify", "Medya",
               "Abonelik tabanlı müzik ve podcast platformu. Telif ödemeleri marjını sınırlıyor; fiyat artışları ve reklam geliriyle bunu aşmaya çalışıyor."),

    # --- Finans -----------------------------------------------------------
    "JPM": _s("JPMorgan Chase", "Bankacılık",
              "ABD'nin en büyük bankası. Yatırım bankacılığı, bireysel bankacılık ve varlık yönetiminde birden fazla ayağı olduğu için gelir tabanı çeşitli."),
    "BAC": _s("Bank of America", "Bankacılık",
              "Geniş şube ağıyla bireysel bankacılık ağırlıklı çalışıyor. Faiz oranlarındaki değişime kârı doğrudan duyarlı."),
    "GS": _s("Goldman Sachs", "Bankacılık",
             "Yatırım bankacılığı ve piyasa işlemlerinde uzmanlaşmış. Kârı halka arz ve şirket birleşmelerinin canlılığına bağlı olarak dalgalanır."),
    "V": _s("Visa", "Ödeme Sistemleri",
            "Kart ödeme ağını işletiyor; kredi riski taşımaz, her işlemden komisyon alır. Bu yüzden marjları olağanüstü yüksektir."),
    "MA": _s("Mastercard", "Ödeme Sistemleri",
             "Visa ile aynı iş modeli: ödeme ağı işletmeciliği. Nakitten karta geçiş eğiliminden uzun vadeli fayda sağlıyor."),
    "PYPL": _s("PayPal", "Ödeme Sistemleri",
               "Çevrimiçi ödeme platformu. Apple Pay ve diğer rakiplerin baskısıyla büyümesi yavaşladı, değerlemesi geriledi."),
    "BRK-B": _s("Berkshire Hathaway", "Holding",
                "Warren Buffett'ın holdingi. Sigorta, demiryolu ve enerji şirketlerine sahip; ayrıca çok büyük bir hisse portföyü ve nakit yığını taşıyor."),
    "BLK": _s("BlackRock", "Varlık Yönetimi",
              "Dünyanın en büyük varlık yöneticisi. iShares ETF ailesinin sahibi; geliri yönettiği varlık büyüklüğüne bağlı."),
    "COIN": _s("Coinbase", "Finans Teknoloji",
               "Kripto para borsası. Geliri işlem hacmine bağlı olduğu için kripto fiyatlarıyla birlikte çok sert dalgalanır."),

    # --- Sağlık -----------------------------------------------------------
    "UNH": _s("UnitedHealth", "Sağlık Sigorta",
              "ABD'nin en büyük sağlık sigortacısı. Optum birimiyle aynı zamanda sağlık hizmeti de veriyor; düzenleme değişikliklerine duyarlı."),
    "JNJ": _s("Johnson & Johnson", "İlaç",
              "İlaç ve tıbbi cihaz üreticisi. Onlarca yıldır kesintisiz temettü artıran, savunmacı kabul edilen bir şirket."),
    "LLY": _s("Eli Lilly", "İlaç",
              "Obezite ve diyabet ilaçları (Mounjaro, Zepbound) ile son yılların en hızlı büyüyen ilaç şirketi. Değerlemesi bu büyümeyi fiyatlıyor."),
    "PFE": _s("Pfizer", "İlaç",
              "Aşı ve ilaç üreticisi. Kovid döneminin olağanüstü gelirleri normale dönerken satın almalarla yeni ilaç hattı kurmaya çalışıyor."),
    "ABBV": _s("AbbVie", "İlaç",
               "Humira'nın patent koruması bittikten sonra Skyrizi ve Rinvoq ile geçişi yönetiyor. Yüksek temettü verimiyle bilinir."),
    "MRK": _s("Merck", "İlaç",
              "Kanser ilacı Keytruda'ya yüksek oranda bağımlı; patent süresinin dolacağı tarih yatırımcıların ana endişesi."),
    "NVO": _s("Novo Nordisk", "İlaç",
              "Danimarkalı ilaç şirketi; Ozempic ve Wegovy ile obezite ilacı pazarında Eli Lilly'nin başlıca rakibi."),

    # --- Tüketim ----------------------------------------------------------
    "KO": _s("Coca-Cola", "İçecek",
             "Dünyanın en tanınan içecek markası. Şişeleme işini büyük ölçüde ortaklarına bıraktığı için sermaye ihtiyacı düşük, marjı yüksek."),
    "PEP": _s("PepsiCo", "İçecek & Gıda",
              "İçeceğin yanında Frito-Lay atıştırmalıklarına da sahip. Bu ikili yapı geliri tek bir kategoriye bağımlı olmaktan kurtarıyor."),
    "PG": _s("Procter & Gamble", "Tüketim Ürünleri",
             "Ariel, Gillette, Pampers gibi markaların sahibi. Durgunluk dönemlerinde bile talebi çok düşmediği için savunmacı sayılır."),
    "COST": _s("Costco", "Perakende",
               "Üyelik ücretiyle çalışan toptan perakendeci. Ürünlerden neredeyse kâr etmez; asıl kârı yıllık üyelik aidatlarından gelir."),
    "WMT": _s("Walmart", "Perakende",
              "ABD'nin en büyük perakendecisi. Düşük fiyat stratejisiyle enflasyon dönemlerinde pazar payı kazanıyor; e-ticaret tarafı hızla büyüyor."),
    "MCD": _s("McDonald's", "Restoran",
              "Restoranlarının çoğu franchise; bu yüzden aslında büyük ölçüde bir gayrimenkul ve marka lisans şirketi gibi çalışır."),
    "SBUX": _s("Starbucks", "Restoran",
               "Kahve zinciri. Çin pazarındaki yavaşlama ve ABD'deki mağaza içi bekleme süreleri son dönemin başlıca sorunları."),
    "NKE": _s("Nike", "Giyim & Ayakkabı",
              "Spor giyim ve ayakkabıda küresel lider. Doğrudan tüketiciye satış stratejisi ve Çin talebi sonuçlarını belirliyor."),
    "DIS": _s("Walt Disney", "Medya & Eğlence",
              "Stüdyolar, tema parkları ve Disney+ platformunun sahibi. Parklar nakit üretirken yayın tarafı uzun süre zarar etti."),
    "TSLA": _s("Tesla", "Otomotiv",
               "Elektrikli araç üreticisi. Değerlemesinin büyük kısmı otomobil satışından değil, otonom sürüş ve robotik beklentilerinden geliyor; bu yüzden çok oynak."),

    # --- Sanayi ve enerji -------------------------------------------------
    "XOM": _s("Exxon Mobil", "Petrol & Gaz",
              "Entegre petrol devi. Kârı doğrudan ham petrol ve doğal gaz fiyatlarına bağlı; güçlü temettü geçmişi var."),
    "CVX": _s("Chevron", "Petrol & Gaz",
              "Exxon'un başlıca rakibi. Görece düşük borçluluğu sayesinde petrol fiyatı düştüğünde daha dayanıklı."),
    "CAT": _s("Caterpillar", "Ağır Makine",
              "İş makinesi ve madencilik ekipmanı üreticisi. Altyapı harcamaları ve emtia döngüsüyle birlikte hareket eder."),
    "BA": _s("Boeing", "Havacılık & Savunma",
             "Uçak üreticisi. Üretim kalitesi sorunları ve teslimat gecikmeleri nedeniyle uzun süredir zarar açıklıyor; borcu yüksek."),
    "LMT": _s("Lockheed Martin", "Havacılık & Savunma",
              "F-35 savaş uçağının üreticisi. Geliri büyük ölçüde ABD savunma bütçesine bağlı olduğu için öngörülebilir."),
    "GE": _s("GE Aerospace", "Havacılık & Savunma",
             "Uçak motoru üreticisi. Asıl kârı motor satışından değil, uzun vadeli bakım sözleşmelerinden geliyor."),
    "UPS": _s("UPS", "Lojistik",
              "Küresel kargo ve lojistik şirketi. Hacimleri e-ticaret ve genel ekonomik aktiviteyle birlikte hareket eder."),
    "HON": _s("Honeywell", "Sanayi",
               "Havacılık parçaları, bina otomasyonu ve endüstriyel yazılım üreten çeşitlendirilmiş sanayi şirketi."),

    # --- Altyapı ve hizmet ------------------------------------------------
    "LIN": _s("Linde", "Kimya",
              "Endüstriyel gaz üreticisi. Uzun vadeli sözleşmelerle çalıştığı için geliri çok istikrarlıdır."),
    "NEE": _s("NextEra Energy", "Enerji",
              "ABD'nin en büyük yenilenebilir enerji üreticisi; ayrıca Florida'da düzenlenmiş elektrik dağıtımı yapıyor."),
    "T": _s("AT&T", "Telekom",
            "Mobil ve fiber internet operatörü. Yüksek borcunu azaltmaya odaklandı; temettü verimi yüksek."),
    "VZ": _s("Verizon", "Telekom",
             "Mobil operatör. Büyümesi sınırlı ama nakit akışı istikrarlı; temettü odaklı yatırımcıların tercih ettiği bir hisse."),
    "AMT": _s("American Tower", "Gayrimenkul",
              "Baz istasyonu kulelerine sahip olup operatörlere kiralayan gayrimenkul yatırım ortaklığı (REIT). Geliri uzun vadeli kira sözleşmelerinden."),

    # --- Yarı iletken: çip tasarlayan ve üretenler ------------------------
    "SKHY": _s("SK hynix", "Yarı İletken",
               "Güney Koreli bellek üreticisi. Yapay zekâ hızlandırıcılarının ihtiyaç duyduğu yüksek bant genişlikli bellekte (HBM) öne çıkıyor. Bellek fiyatları çok döngüseldir; mali tablolarını Kore wonu ile açıklar."),
    "TXN": _s("Texas Instruments", "Yarı İletken",
              "Analog ve gömülü işlemci üreticisi. Otomotiv ile endüstriyel elektronikte yaygın kullanılır; kendi fabrikalarına yaptığı büyük yatırım serbest nakit akımını baskılıyor."),
    "ADI": _s("Analog Devices", "Yarı İletken",
              "Analog ve karma sinyal çipleri üretiyor. Sinyal işleme ve güç yönetiminde uzmanlaşmıştır; ürün ömürleri uzun olduğu için geliri görece istikrarlıdır."),
    "MRVL": _s("Marvell Technology", "Yarı İletken",
               "Veri merkezleri için özel tasarım çipler ve optik bağlantı ürünleri geliştiriyor. Geliri yapay zekâ altyapı harcamalarına giderek daha bağımlı hâle geldi."),
    "NXPI": _s("NXP Semiconductors", "Yarı İletken",
               "Hollanda merkezli, otomotiv çiplerinde güçlü üretici. Araç elektroniği ve güvenli bağlantı çözümleri ağırlıklıdır; otomotiv üretim döngüsüne duyarlıdır."),
    "MCHP": _s("Microchip Technology", "Yarı İletken",
               "Mikrodenetleyici ve analog çip üreticisi. Sanayi müşterilerine çok geniş bir ürün yelpazesi sunar; müşteri stok döngüleri gelirini belirgin biçimde dalgalandırır."),
    "ON": _s("ON Semiconductor", "Yarı İletken",
             "Güç yönetimi ve görüntü sensörü üreticisi. Elektrikli araç ile yenilenebilir enerji tarafındaki silisyum karbür (SiC) ürünlerine odaklandı."),
    "STM": _s("STMicroelectronics", "Yarı İletken",
              "Avrupa'nın en büyük çip üreticilerinden. Otomotiv, sanayi ve tüketici elektroniğine üretim yapar; geniş müşteri tabanı tek bir sektöre bağımlılığı azaltır."),
    "GFS": _s("GlobalFoundries", "Yarı İletken",
              "Sözleşmeli çip üreticisi (foundry). En ileri üretim düğümlerinde yarışmıyor; otomotiv ve iletişim için olgun teknolojilerde konumlanmış durumda."),
    "MPWR": _s("Monolithic Power Systems", "Yarı İletken",
               "Güç yönetimi çipleri üreticisi. Veri merkezi sunucularının güç dönüşümünde payı hızla arttı; müşteri yoğunlaşması başlıca riski."),
    "ALAB": _s("Astera Labs", "Yarı İletken",
               "Veri merkezlerinde sunucular ile hızlandırıcılar arasındaki bağlantıyı sağlayan çipler üretiyor. Genç ve hızlı büyüyen bir şirket; değerlemesi yüksektir."),
    "CRDO": _s("Credo Technology", "Yarı İletken",
               "Yüksek hızlı veri bağlantısı çipleri ve aktif kablolar üretiyor. Yapay zekâ kümelerindeki bant genişliği ihtiyacından besleniyor; gelir tabanı dar."),

    # --- Çip üretim ekipmanı ---------------------------------------------
    "ASML": _s("ASML Holding", "Çip Ekipmanı",
               "Gelişmiş çiplerin üretiminde zorunlu olan aşırı mor ötesi (EUV) litografi makinelerinin tek üreticisi. Fiilî tekel konumundadır; mali tablolarını euro ile açıklar."),
    "AMAT": _s("Applied Materials", "Çip Ekipmanı",
               "Çip üretim ekipmanlarında en geniş ürün yelpazesine sahip şirket. Kaplama, aşındırma ve ölçüm makineleri üretir; geliri fabrika yatırım döngüsüne bağlıdır."),
    "LRCX": _s("Lam Research", "Çip Ekipmanı",
               "Aşındırma (etch) ve kaplama ekipmanlarında lider. Özellikle bellek üreticilerinin yatırım kararlarına duyarlı olduğu için geliri döngüseldir."),
    "KLAC": _s("KLA Corporation", "Çip Ekipmanı",
               "Çip üretiminde hata denetimi ve ölçüm sistemleri üretiyor. Üretim verimini doğrudan etkilediği için marjları sektörün en yükseklerinden biridir."),
    "TER": _s("Teradyne", "Çip Ekipmanı",
              "Üretilen çipleri sınayan otomatik test ekipmanları yapıyor. Ayrıca endüstriyel robot kolu var; test hacmi çip üretim hacmiyle birlikte hareket eder."),
    "ENTG": _s("Entegris", "Çip Ekipmanı",
               "Çip üretiminde kullanılan ileri malzeme, kimyasal ve filtreleme çözümleri sağlıyor. Geliri makine satışından çok işlenen wafer adedine bağlı olduğu için daha istikrarlıdır."),

    # --- Çip tasarım yazılımı --------------------------------------------
    "SNPS": _s("Synopsys", "Çip Tasarım Yazılımı",
               "Çip tasarım yazılımı (EDA) üreticisi. Tasarım araçlarını ve hazır devre bloklarını lisanslar; abonelik modeli gelirini öngörülebilir kılar."),
    "CDNS": _s("Cadence Design Systems", "Çip Tasarım Yazılımı",
               "Synopsys'in başlıca rakibi olan çip tasarım yazılımı şirketi. Bu iki şirket EDA pazarını fiilen paylaşır; müşterileri tüm büyük çip tasarımcılarıdır."),

    # --- Veri depolama ve yapay zekâ donanımı ----------------------------
    "WDC": _s("Western Digital", "Veri Depolama",
              "Sabit disk ve flash bellek üreticisi. Veri merkezlerinin yüksek kapasiteli disk talebi ana büyüme kolu; ürün fiyatları döngüseldir."),
    "STX": _s("Seagate Technology", "Veri Depolama",
              "Sabit disk üreticisi. Bulut sağlayıcılarının arşiv depolama ihtiyacına yoğunlaşmıştır; ürün gamı Western Digital'e büyük ölçüde benzer."),
    "ANET": _s("Arista Networks", "Ağ Donanımı",
               "Veri merkezi ağ anahtarları (switch) üreticisi. Büyük bulut sağlayıcıları ana müşterisidir; bu da yüksek müşteri yoğunlaşması anlamına gelir."),
    "DELL": _s("Dell Technologies", "Teknoloji Donanım",
               "Sunucu, depolama ve bilgisayar üreticisi. Yapay zekâ sunucusu satışları hızla büyüyor ancak bu iş kolunun marjı geleneksel ürünlerden düşüktür."),
    "SMCI": _s("Super Micro Computer", "Teknoloji Donanım",
               "Yapay zekâ sunucuları üreticisi. Hızlandırıcı çipleri hazır sisteme dönüştürüp satar; hızlı büyür ama marjı incedir ve geçmişte muhasebe sorunları yaşamıştır."),
    "COHR": _s("Coherent", "Teknoloji Donanım",
               "Veri merkezi optik alıcı-vericileri ve lazer sistemleri üretiyor. Sunucular arası yüksek hızlı bağlantıda kritik bileşen sağlar."),
    "VRT": _s("Vertiv Holdings", "Veri Merkezi Altyapı",
              "Veri merkezleri için güç ve soğutma sistemleri üretiyor. Yapay zekâ sunucularının ısı yoğunluğu arttıkça sıvı soğutma talebinden faydalanıyor."),
}


# ABD sektörlerini medyan karşılaştırması için geniş gruplara indirger
SEKTOR_GRUBU = {
    "Teknoloji Donanım": "Teknoloji", "Yazılım & Bulut": "Teknoloji",
    "Yarı İletken": "Yarı İletken", "İnternet": "Teknoloji",
    "İnternet & Perakende": "Perakende & Tüketim", "Medya": "Medya & Eğlence",
    "Medya & Eğlence": "Medya & Eğlence",
    "Bankacılık": "Finans", "Ödeme Sistemleri": "Finans", "Holding": "Finans",
    "Varlık Yönetimi": "Finans", "Finans Teknoloji": "Finans",
    "Sağlık Sigorta": "Sağlık", "İlaç": "Sağlık",
    "İçecek": "Perakende & Tüketim", "İçecek & Gıda": "Perakende & Tüketim",
    "Tüketim Ürünleri": "Perakende & Tüketim", "Perakende": "Perakende & Tüketim",
    "Restoran": "Perakende & Tüketim", "Giyim & Ayakkabı": "Perakende & Tüketim",
    "Otomotiv": "Sanayi", "Ağır Makine": "Sanayi", "Sanayi": "Sanayi",
    "Havacılık & Savunma": "Sanayi", "Lojistik": "Sanayi",
    "Petrol & Gaz": "Enerji & Kimya", "Enerji": "Enerji & Kimya", "Kimya": "Enerji & Kimya",
    "Telekom": "Telekom & Altyapı", "Gayrimenkul": "Telekom & Altyapı",
    "Çip Ekipmanı": "Yarı İletken", "Çip Tasarım Yazılımı": "Yarı İletken",
    "Veri Depolama": "Teknoloji", "Ağ Donanımı": "Teknoloji",
    "Veri Merkezi Altyapı": "Telekom & Altyapı",
}

# ABD'de banka mantığıyla okunması gereken sektörler
BANKA_SEKTORLERI = {"Bankacılık"}


def sektor_grubu(sektor):
    return SEKTOR_GRUBU.get(sektor, "Diğer")


def hisse_listesi():
    return sorted(HISSELER.keys())


def bilgi(kod):
    return HISSELER.get(kod.upper())


def banka_mi(kod):
    h = HISSELER.get(kod.upper())
    return bool(h and h["sektor"] in BANKA_SEKTORLERI)
