# 🐯 Borsa Kaplanı

**BIST ve ABD** hisseleri için canlı fiyat, mali tablo analizi, portföy takibi ve
takas değerlendirmesi yapan web uygulaması. Telefon, tablet ve bilgisayardan çalışır.
Midas'ta işlem gördüğün iki piyasa da tek uygulamada.

> **Bu bir yatırım tavsiyesi aracı değildir.** Uygulama, şirketlerin kamuya açık
> mali tablolarından metrikler hesaplar ve bunları karşılaştırır. Yatırım
> kararlarının sorumluluğu tamamen kullanıcıya aittir.

---

## Ne yapar?

| Sayfa | İşlevi |
|---|---|
| **Panel** | BIST 100 / S&P 500 durumu, dolar kuru, günün yükselen ve düşenleri, portföy özeti |
| **Plan** | Yatırım süreni, tutarını ve hangi piyasayı istediğini sorar; o profile uyan hisseleri gerekçeleriyle sıralar |
| **Tara** | 176 hissenin sıralanabilir, filtrelenebilir metrik tablosu (BIST / ABD süzgeciyle) |
| **Hisse detay** | Şirketin ne iş yaptığı, fiyat grafiği, kâr marjları, borç durumu, yatırım harcamaları, mali tablo ve otomatik Türkçe yorumlar |
| **Portföy** | Pozisyonlarını gir, değerini canlı izle, sektör dağılımını gör. Dolar pozisyonları güncel kurla TL'ye çevrilir |
| **Takas** | Elindeki her hisseyi daha yüksek puanlı alternatiflerle karşılaştırır; aynı sektörden bir seçenek de gösterir, komisyon, vergi ve piyasa değiştirmede kur riski uyarısı verir |

---

## Veri nereden geliyor?

Midas'ın herkese açık bir API'si yoktur ve uygulamanın senin hesabına girmesi
güvenli değildir. Bunun yerine Midas'ın da beslendiği kamuya açık kaynaklar kullanılır:

| Veri | BIST | ABD |
|---|---|---|
| Mali tablolar (bilanço, gelir tablosu, nakit akım) | İş Yatırım | Yahoo Finance (yfinance) |
| Geçmiş fiyat, piyasa değeri | İş Yatırım | Yahoo Finance |
| Gün içi / anlık fiyat | Yahoo Finance | Yahoo Finance |
| Karşılaştırma endeksi | BIST 100 | S&P 500 |
| Para birimi | ₺ | $ (portföyde TL'ye çevrilir) |

**Fiyatlar yaklaşık 15 dakika gecikmelidir.** Ücretsiz kaynaklarda gerçek zamanlı
veri bulunmuyor. Alım-satım anında Midas'taki fiyatı esas al.

Portföyün **yalnızca senin cihazında** (tarayıcının yerel deposunda) saklanır;
hiçbir sunucuya gönderilmez.

---

## Nasıl çalışır?

Uygulama tamamen statiktir — sunucu gerektirmez.

```
GitHub Actions (zamanlanmış)  →  scripts/veri_cek.py  →  data/*.json  →  GitHub Pages
                                                                              ↓
                                                        tarayıcı açılınca canlı fiyat tazelenir
```

- **GitHub Actions** borsa saatlerinde 15 dakikada bir yalnızca `data/fiyat.json` dosyasını günceller;
  kapanıştan sonra günde bir kez mali tablolar dahil her şeyi yeniler.
- **Tarayıcı**, sayfayı her açtığında güncel fiyatları ayrıca tazelemeye çalışır.
- Tazeleme başarısız olursa uygulama son kaydedilen veriyle çalışmayı sürdürür.

---

## Kurulum

### 1. Yerelde çalıştır

```bash
pip install -r scripts/requirements.txt
```

```bash
python scripts/veri_cek.py
```

```bash
python -m http.server 8765
```

Sonra tarayıcıda `http://localhost:8765` adresini aç.
Aynı Wi-Fi'daki telefonundan girmek için bilgisayarının yerel IP'sini kullan
(`http://192.168.1.x:8765`).

### 2. GitHub Pages'e yayınla (her yerden erişim)

```bash
git init && git add . && git commit -m "Borsa Kaplanı ilk sürüm"
```

```bash
git branch -M main && git remote add origin https://github.com/KULLANICI/borsa-kaplani.git && git push -u origin main
```

Ardından GitHub'da: **Settings → Pages → Source: Deploy from a branch → main / (root) → Save**

Birkaç dakika sonra uygulama şu adreste yayında olur:
`https://KULLANICI.github.io/borsa-kaplani/`

**Önemli:** Depo **public** olmalı. Private depolarda GitHub Actions dakikaları
aylık 2000 ile sınırlıdır ve bu zamanlama onu aşar; public depolarda sınırsızdır.
Depoda kişisel hiçbir veri tutulmaz — portföyün tarayıcında kalır.

### 3. Telefona uygulama gibi ekle

Safari veya Chrome'da siteyi aç → **Paylaş → Ana Ekrana Ekle**.
Tam ekran, uygulama görünümünde açılır.

---

## Veriyi elle güncelleme

```bash
python scripts/veri_cek.py --mod fiyat
```

```bash
python scripts/veri_cek.py --hisse THYAO ASELS TUPRS
```

| Seçenek | Anlamı |
|---|---|
| `--mod tam` | Mali tablolar dahil her şey; `data/hisse/*.json` yeniden yazılır (~3 dk) |
| `--mod fiyat` | Yalnızca `data/fiyat.json` (~4 KB, ~12 sn). Detay dosyalarına dokunmaz — bu sayede borsa saatlerinde sık çalışsa da git geçmişi şişmez |
| `--pazar bist \| abd \| hepsi` | Hangi piyasa çekilsin (varsayılan `hepsi`) |
| `--hisse KOD…` | Yalnızca belirtilen hisseler; kalanlar diskteki hâliyle korunur |
| `--paralel N` | Eşzamanlı istek sayısı (varsayılan 4) |

GitHub'da **Actions → Veri güncelle → Run workflow** ile de elle tetikleyebilirsin.

---

## Puanlama nasıl hesaplanıyor?

Puanlar mutlak eşiklerle değil, **evren içi yüzdelik sıralamayla** hesaplanır.
Sebebi şu: yüksek enflasyon ortamında "F/K 10'un altı ucuzdur" gibi sabit
kurallar anlamını yitirir. Bir hissenin ucuz olup olmadığı ancak diğerlerine
göre söylenebilir.

Beş sütun hesaplanır — **kârlılık, büyüme, bilanço sağlamlığı, değerleme,
fiyat momentumu** — ve yatırım vadesine göre farklı ağırlıklandırılır:

| Vade | En ağır iki sütun |
|---|---|
| 1–2 yıl | Fiyat momentumu (%30), değerleme (%25) |
| 3–5 yıl | Kârlılık (%25), büyüme (%25) |
| 6+ yıl | Kârlılık (%30), bilanço sağlamlığı (%25) |

Karşılaştırma havuzları **pazar ve şirket türüne göre** ayrılır: bir BIST bankası
yalnızca diğer BIST bankalarıyla, bir ABD sanayi şirketi yalnızca diğer ABD sanayi
şirketleriyle kıyaslanır. İki piyasanın enflasyonu, faiz seviyesi ve değerleme
normları farklı — ABD'de olağan sayılan bir F/K, BIST'te çok pahalı olabilir.

Aynı sebeple yorumlar da pazara göre değişir: BIST'te ROE enflasyon çıpasıyla (~%30)
kıyaslanırken, ABD'de %20 üzeri güçlü kabul edilir.

70 puan almak "hisselerin %70'inden daha iyi" demektir — mutlak bir kalite notu değildir.

---

## Bilinmesi gereken sınırlar

- **Enflasyon muhasebesi (TMS-29):** Yıllık tablolar enflasyona göre düzeltilir,
  çeyreklik tablolar düzeltilmeyebilir. Son 12 ay (TTM) hesabı bu iki tabanı
  karıştırdığı için büyüme oranları olduğundan farklı görünebilir.
- **GYO'lar:** Net kârın büyük kısmı binaların yeniden değerlemesinden gelen
  kâğıt üstü kazançtır, nakit değildir. Uygulama bu şirketlerde ayrıca uyarı gösterir.
- **Model bilmedikleri:** Sektör haberleri, yönetim kalitesi, KAP açıklamaları,
  bekleyen davalar, ülke riski ve şirketin geleceği modele girmez.
- **Koza grubu** (KOZAL, KOZAA, IPEKE) veri kaynağında bulunmadığı için listede yoktur.
- **ABD'de hisse geri alımı:** Yıllarca geri alım yapan şirketlerde özkaynak eridiği
  için ROE olağandışı yükselir (Apple'da %100'ün üzerinde). Uygulama bu durumu ayrıca
  not düşer; oranı olduğu gibi okumamak gerekir.
- **ABD bankalarında** nakit akım tablosu klasik anlamda okunamadığı için serbest nakit
  akımı ve yatırım harcaması yorumları gösterilmez.
- **Yerel para birimiyle raporlayanlar:** SKHY (KRW), TSM (TWD), ASML ve SPOT (EUR),
  NVO (DKK) ABD borsasında dolarla işlem görür ama mali tablolarını kendi para
  birimleriyle açıklar. PD/DD, PD/Satış ve FD/FAVÖK hesaplanırken piyasa değeri
  güncel kurla o para birimine çevrilir; dolayısıyla bu üç oran kur hareketinden
  de etkilenir. Kur çekilemezse oran yanlış gösterilmez, boş bırakılır.
- **Negatif özkaynak:** Uzun süre geri alım yapan şirketlerde (ABBV, MCD, SBUX, DELL)
  defter değeri eksiye döndüğü için PD/DD hesaplanamaz ve boş gösterilir.
- **Kur riski:** ABD hisselerinin TL getirisi, hisse fiyatının yanında dolar/TL
  kurundan da etkilenir. Uygulama portföyde güncel kuru kullanır ama kurun geleceğini
  tahmin etmez.

---

## Dosya yapısı

```
borsa kaplanı/
├── index.html                  Uygulama kabuğu
├── manifest.json               Ana ekrana ekleme ayarları
├── css/style.css
├── js/
│   ├── ortak.js                Biçimlendirme, veri yükleme, canlı fiyat
│   ├── grafik.js               SVG grafikler (harici kütüphane yok)
│   ├── app.js                  Yönlendirici
│   └── panel.js · plan.js · tara.js · hisse.js · portfoy.js
├── scripts/
│   ├── hisseler.py             BIST evreni, sektörler, şirket tanımları
│   ├── abd_hisseler.py         ABD evreni, sektörler, şirket tanımları
│   ├── kaynaklar.py            İş Yatırım ve Yahoo istemcileri (BIST)
│   ├── abd_kaynak.py           yfinance istemcisi ve metrik çıkarımı (ABD)
│   ├── analiz.py               Metrik hesaplama
│   ├── puanlama.py             Puanlama ve Türkçe yorum üretimi
│   ├── requirements.txt        Python bağımlılıkları
│   └── veri_cek.py             Ana toplayıcı
├── data/                       Üretilen JSON dosyaları
└── .github/workflows/          Zamanlanmış güncelleme
```

Yeni hisse eklemek için `scripts/hisseler.py` (BIST) veya `scripts/abd_hisseler.py`
(ABD) dosyasına bir satır ekleyip `python scripts/veri_cek.py --hisse YENIKOD`
çalıştırman yeterli.
