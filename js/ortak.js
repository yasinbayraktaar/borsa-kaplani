/* Borsa Kaplanı — ortak yardımcılar, veri yükleme ve canlı fiyat */

const BK = {
  onbellek: {},
  ozet: null,
  durum: null,
  canliFiyat: {},   // tarayıcıdan çekilen anlık fiyat { KOD: {son, degisim} }
  fiyatlar: {},     // data/fiyat.json içeriği { KOD: {f, d, z} }
  fiyatZamani: null,
};

/* ---------------- Biçimlendirme ---------------- */

function tl(sayi, basamak = 2) {
  if (sayi === null || sayi === undefined || isNaN(sayi)) return '—';
  return Number(sayi).toLocaleString('tr-TR', {
    minimumFractionDigits: basamak, maximumFractionDigits: basamak,
  });
}

function buyukSayi(sayi, birim = '₺') {
  if (sayi === null || sayi === undefined || isNaN(sayi)) return '—';
  const m = Math.abs(sayi);
  const isaret = sayi < 0 ? '-' : '';
  if (m >= 1e12) return `${isaret}${birim}${(m / 1e12).toLocaleString('tr-TR', { maximumFractionDigits: 2 })} trilyon`;
  if (m >= 1e9) return `${isaret}${birim}${(m / 1e9).toLocaleString('tr-TR', { maximumFractionDigits: 1 })} milyar`;
  if (m >= 1e6) return `${isaret}${birim}${(m / 1e6).toLocaleString('tr-TR', { maximumFractionDigits: 1 })} milyon`;
  if (m >= 1e3) return `${isaret}${birim}${(m / 1e3).toLocaleString('tr-TR', { maximumFractionDigits: 0 })} bin`;
  return `${isaret}${birim}${m.toLocaleString('tr-TR', { maximumFractionDigits: 0 })}`;
}

function yuzde(sayi, basamak = 2, isaretli = true) {
  if (sayi === null || sayi === undefined || isNaN(sayi)) return '—';
  const s = isaretli && sayi > 0 ? '+' : '';
  return `${s}${tl(sayi, basamak)}%`;
}

/* Türkçe iyelik eki: "%14'ü", "%92'si", "%8'i".
   Ek, sayının okunuşunun son hecesine göre değişir. */
const _EK_BIRLER = { 0: 'ı', 1: 'i', 2: 'si', 3: 'ü', 4: 'ü', 5: 'i', 6: 'sı', 7: 'si', 8: 'i', 9: 'u' };
const _EK_ONLAR = { 1: 'u', 2: 'si', 3: 'u', 4: 'ı', 5: 'si', 6: 'ı', 7: 'i', 8: 'i', 9: 'ı' };

function yuzdeSi(sayi) {
  if (sayi === null || sayi === undefined || isNaN(sayi)) return '—';
  const t = Math.round(sayi);
  let ek;
  if (t % 100 === 0 && t >= 100) ek = 'ü';
  else if (t % 10 === 0 && t >= 10) ek = _EK_ONLAR[(Math.floor(t / 10)) % 10] || 'ı';
  else ek = _EK_BIRLER[t % 10];
  return `%${t}'${ek}`;
}

/* ---------------- Para birimi ---------------- */

const PARA_SIMGE = { TRY: '₺', USD: '$' };

function simge(kayit) {
  return PARA_SIMGE[kayit?.para] || (kayit?.pazar === 'ABD' ? '$' : '₺');
}

/* Fiyatı kendi para biriminde yazar: "308,50 ₺" veya "313,45 $" */
function fiyatYaz(deger, kayit, basamak = 2) {
  if (deger === null || deger === undefined || isNaN(deger)) return '—';
  return `${tl(deger, basamak)} ${simge(kayit)}`;
}

/* Bir tutarı TL karşılığına çevirir (ABD hisseleri için kur uygulanır) */
function tlKarsiligi(deger, kayit) {
  if (deger === null || deger === undefined) return null;
  if ((kayit?.para || 'TRY') === 'TRY') return deger;
  const kur = BK.durum?.usd_try;
  return kur ? deger * kur : null;
}

function yonSinif(sayi) {
  if (sayi === null || sayi === undefined || isNaN(sayi)) return 'notr';
  if (sayi > 0.005) return 'artis';
  if (sayi < -0.005) return 'dusus';
  return 'notr';
}

function kacik(s) {
  return String(s === null || s === undefined ? '' : s)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

function zamanFarki(isoMetin) {
  if (!isoMetin) return '';
  const fark = (Date.now() - new Date(isoMetin).getTime()) / 1000;
  if (fark < 90) return 'az önce';
  if (fark < 3600) return `${Math.round(fark / 60)} dakika önce`;
  if (fark < 86400) return `${Math.round(fark / 3600)} saat önce`;
  return `${Math.round(fark / 86400)} gün önce`;
}

/* Borsa açık mı? BIST: hafta içi 10:00–18:10 (Türkiye saati) */
function borsaAcikMi() {
  const s = new Date(new Date().toLocaleString('en-US', { timeZone: 'Europe/Istanbul' }));
  const gun = s.getDay();
  if (gun === 0 || gun === 6) return false;
  const dk = s.getHours() * 60 + s.getMinutes();
  return dk >= 600 && dk <= 1090;
}

/* ---------------- Veri yükleme ---------------- */

async function veriYukle(yol) {
  if (BK.onbellek[yol]) return BK.onbellek[yol];
  const yanit = await fetch(`${yol}?v=${Date.now()}`, { cache: 'no-store' });
  if (!yanit.ok) throw new Error(`${yol} yüklenemedi (${yanit.status})`);
  const veri = await yanit.json();
  BK.onbellek[yol] = veri;
  return veri;
}

async function ozetYukle() {
  if (BK.ozet) return BK.ozet;
  const ozet = await veriYukle('data/ozet.json');

  // Hızlı fiyat güncellemesi (data/fiyat.json) ozet.json'dan daha taze
  // olabilir; varsa fiyatların üzerine geçirilir. Bu dosya olmayabilir —
  // ilk kurulumda veya sadece tam güncelleme çalıştıysa yoktur.
  try {
    const f = await veriYukle('data/fiyat.json');
    if (f?.fiyatlar) {
      BK.fiyatZamani = f.guncelleme;
      BK.fiyatlar = f.fiyatlar;
      ozet.forEach((h) => {
        const y = f.fiyatlar[h.kod];
        if (y && y.f) { h.fiyat = y.f; h.degisim = y.d; }
      });
    }
  } catch (e) { /* dosya yoksa anlık görüntüyle devam */ }

  BK.ozet = ozet;
  return BK.ozet;
}

async function durumYukle() {
  if (!BK.durum) BK.durum = await veriYukle('data/durum.json');
  return BK.durum;
}

async function hisseYukle(kod) {
  return veriYukle(`data/hisse/${kod.toUpperCase()}.json`);
}

/* ---------------- Canlı fiyat ----------------
   GitHub Pages statik olduğu için sunucu tarafı yok. Yahoo doğrudan
   tarayıcıdan çekilemiyor (CORS başlığı göndermiyor), bu yüzden açık bir
   okuma proxy'si üzerinden çekiliyor. Başarısız olursa uygulama sessizce
   GitHub Actions'ın son yazdığı anlık görüntüyü kullanmayı sürdürür.

   Not: BIST verisi bu ücretsiz kaynakta ~15 dakika gecikmelidir.
------------------------------------------------ */

const PROXILER = [
  (u) => `https://r.jina.ai/${u}`,
  (u) => `https://api.allorigins.win/raw?url=${encodeURIComponent(u)}`,
];

/* Yahoo sembolü: BIST hisseleri .IS ekiyle, ABD hisseleri eksiz sorgulanır */
function yahooSembolu(kod) {
  const kayit = BK.ozet?.find((h) => h.kod === kod);
  if (kayit?.pazar === 'ABD') return kod;
  return `${kod}.IS`;
}

async function canliFiyatCek(kodlar, zamanAsimi = 9000) {
  const hedefler = kodlar.slice(0, 30);
  const sonuc = {};
  await Promise.all(hedefler.map(async (kod) => {
    const url = `https://query1.finance.yahoo.com/v8/finance/chart/${yahooSembolu(kod)}?range=1d&interval=15m`;
    for (const yap of PROXILER) {
      try {
        const kontrol = new AbortController();
        const sayac = setTimeout(() => kontrol.abort(), zamanAsimi);
        const yanit = await fetch(yap(url), { signal: kontrol.signal });
        clearTimeout(sayac);
        if (!yanit.ok) continue;
        const metin = await yanit.text();
        const veri = JSON.parse(metin);
        const meta = veri?.chart?.result?.[0]?.meta;
        if (!meta || meta.regularMarketPrice == null) continue;
        const onceki = meta.previousClose ?? meta.chartPreviousClose;
        sonuc[kod] = {
          son: meta.regularMarketPrice,
          degisim: onceki ? ((meta.regularMarketPrice - onceki) / onceki) * 100 : null,
          zaman: meta.regularMarketTime,
        };
        return;
      } catch (e) { /* sıradaki proxy denenir */ }
    }
  }));
  Object.assign(BK.canliFiyat, sonuc);
  return sonuc;
}

/* Bir hissenin gösterilecek fiyatı: canlı varsa o, yoksa anlık görüntü */
function guncelFiyat(kayit) {
  const canli = BK.canliFiyat[kayit.kod];
  if (canli) return { fiyat: canli.son, degisim: canli.degisim, canli: true };
  return { fiyat: kayit.fiyat, degisim: kayit.degisim, canli: false };
}

/* ---------------- Yerel depolama ---------------- */

function kaydet(anahtar, deger) {
  try { localStorage.setItem(`bk_${anahtar}`, JSON.stringify(deger)); }
  catch (e) { /* özel sekme vb. */ }
}

function oku(anahtar, varsayilan = null) {
  try {
    const h = localStorage.getItem(`bk_${anahtar}`);
    return h ? JSON.parse(h) : varsayilan;
  } catch (e) { return varsayilan; }
}

/* ---------------- Ortak bileşenler ---------------- */

function puanHalkasi(puan, boyut = 44) {
  if (puan === null || puan === undefined) {
    return `<div class="puan-halka" style="width:${boyut}px;height:${boyut}px">
      <span class="sayi notr">—</span></div>`;
  }
  const r = boyut / 2 - 3;
  const cevre = 2 * Math.PI * r;
  const dolu = (puan / 100) * cevre;
  const renk = puan >= 65 ? 'var(--yesil)' : puan >= 45 ? 'var(--vurgu)' : 'var(--kirmizi)';
  return `<div class="puan-halka" style="width:${boyut}px;height:${boyut}px">
    <svg viewBox="0 0 ${boyut} ${boyut}">
      <circle cx="${boyut / 2}" cy="${boyut / 2}" r="${r}" fill="none"
              stroke="var(--kart-2)" stroke-width="3.5"/>
      <circle cx="${boyut / 2}" cy="${boyut / 2}" r="${r}" fill="none"
              stroke="${renk}" stroke-width="3.5" stroke-linecap="round"
              stroke-dasharray="${dolu} ${cevre}"/>
    </svg>
    <span class="sayi" style="color:${renk}">${Math.round(puan)}</span>
  </div>`;
}

function hisseSatiri(kayit, puanVade = 'orta') {
  const f = guncelFiyat(kayit);
  const puan = kayit.puanlar?.[puanVade];
  return `<a class="hisse-satir" href="#/hisse/${kayit.kod}">
    ${puanHalkasi(puan, 40)}
    <div class="hisse-orta">
      <div class="hisse-kod">${kacik(kayit.kod)}${kayit.pazar === 'ABD' ? ' <span class="pazar-rozet">ABD</span>' : ''}</div>
      <div class="hisse-ad">${kacik(kayit.ad)}</div>
    </div>
    <div class="hisse-sag">
      <div class="hisse-fiyat">${fiyatYaz(f.fiyat, kayit)}</div>
      <div class="hisse-degisim ${yonSinif(f.degisim)}">${yuzde(f.degisim)}</div>
    </div>
  </a>`;
}

function notKarti(not) {
  const im = { iyi: '✓', uyari: '!', bilgi: 'i' }[not.tur] || 'i';
  return `<div class="not ${not.tur}">
    <span class="im">${im}</span>
    <div>
      <div class="baslik">${kacik(not.baslik)}</div>
      <div class="metin">${kacik(not.metin)}</div>
    </div>
  </div>`;
}

function metrikKutu(etiket, deger, alt) {
  return `<div class="metrik">
    <div class="etiket">${kacik(etiket)}</div>
    <div class="deger">${deger}</div>
    ${alt ? `<div class="alt">${alt}</div>` : ''}
  </div>`;
}

const YASAL_UYARI = `<div class="uyari-kutu">
  <b>Bu bir yatırım tavsiyesi değildir.</b> Burada gördüğünüz puanlar ve yorumlar,
  şirketlerin kamuya açık mali tablolarından otomatik olarak hesaplanan
  karşılaştırmalı ölçümlerdir. Geçmiş performans gelecek getirinin garantisi değildir.
  Yatırım kararlarınızdan yalnızca siz sorumlusunuz.
</div>`;
