/* Panel — piyasa özeti, öne çıkanlar, hızlı erişim */

async function panelCiz(kap) {
  const [ozet, durum] = await Promise.all([ozetYukle(), durumYukle()]);

  const vade = oku('vade', 'orta');
  const pazar = oku('pazar', 'hepsi');
  const pazarSuz = (liste) => (pazar === 'hepsi' ? liste
    : liste.filter((h) => (h.pazar || 'BIST') === (pazar === 'abd' ? 'ABD' : 'BIST')));
  const gecerli = pazarSuz(ozet.filter((h) => h.fiyat));

  // Canlı fiyatlar geldiyse onları kullan
  const yukselen = [...gecerli].filter((h) => guncelFiyat(h).degisim !== null)
    .sort((a, b) => guncelFiyat(b).degisim - guncelFiyat(a).degisim);
  const dusen = [...yukselen].reverse();

  const enIyiPuan = [...gecerli].filter((h) => h.puanlar?.[vade] != null)
    .sort((a, b) => b.puanlar[vade] - a.puanlar[vade]).slice(0, 5);

  const portfoy = oku('portfoy', []);

  // Piyasa geneli
  const degisimler = gecerli.map((h) => guncelFiyat(h).degisim).filter((d) => d !== null);
  const artan = degisimler.filter((d) => d > 0).length;
  const azalan = degisimler.filter((d) => d < 0).length;
  const ortDegisim = degisimler.length
    ? degisimler.reduce((t, d) => t + d, 0) / degisimler.length : null;

  kap.innerHTML = `
    <div class="sayfa-ust">
      <h1>Panel</h1>
      <p>${gecerli.length} hisse takip ediliyor · ${borsaAcikMi() ? '<span class="canli-rozet">BIST açık</span>' : 'BIST kapalı'}</p>
    </div>

    <div class="pazar-secim" id="pazarSecim">
      <button class="secim ${pazar === 'hepsi' ? 'aktif' : ''}" data-pazar="hepsi">Tümü</button>
      <button class="secim ${pazar === 'bist' ? 'aktif' : ''}" data-pazar="bist">🇹🇷 BIST</button>
      <button class="secim ${pazar === 'abd' ? 'aktif' : ''}" data-pazar="abd">🇺🇸 ABD</button>
    </div>

    <div class="izgara izgara-3 bolum">
      ${pazar === 'abd'
        ? metrikKutu('S&P 500', durum.endeks_abd ? tl(durum.endeks_abd.son, 0) : '—',
            durum.endeks_abd ? `<span class="${yonSinif(durum.endeks_abd.degisim_yuzde)}">${yuzde(durum.endeks_abd.degisim_yuzde)}</span>` : '')
        : metrikKutu('BIST 100', durum.endeks ? tl(durum.endeks.son, 0) : '—',
            durum.endeks ? `<span class="${yonSinif(durum.endeks.degisim_yuzde)}">${yuzde(durum.endeks.degisim_yuzde)}</span>` : '')}
      ${metrikKutu('Ortalama', yuzde(ortDegisim), `${artan} artan · ${azalan} azalan`)}
      ${durum.usd_try
        ? metrikKutu('Dolar/TL', tl(durum.usd_try, 2),
            ortDegisim > 0.3 ? '📈 piyasa alıcılı' : ortDegisim < -0.3 ? '📉 piyasa satıcılı' : '➖ piyasa yatay')
        : metrikKutu('Piyasa yönü', ortDegisim > 0.3 ? '📈 Alıcılı' : ortDegisim < -0.3 ? '📉 Satıcılı' : '➖ Yatay',
            'takip listesi geneli')}
    </div>

    ${portfoy.length ? await portfoyOzetKarti(portfoy, ozet) : `
      <div class="kart bolum" style="text-align:center">
        <div style="font-size:26px;margin-bottom:6px">💼</div>
        <h2 style="margin-bottom:5px">Portföyünü ekle</h2>
        <p style="font-size:12.5px;color:var(--yazi-soluk);margin-bottom:12px">
          Midas'taki hisselerini girdiğinde değerini canlı takip eder,
          takas yapmanın mantıklı olup olmadığını hesaplarım.
        </p>
        <a href="#/portfoy"><button class="dugme">Portföy oluştur</button></a>
      </div>`}

    <div class="bolum">
      <div class="bolum-baslik">
        <h2>${vade === 'kisa' ? '1–2 yıl' : vade === 'orta' ? '3–5 yıl' : '6+ yıl'} için en yüksek puanlılar</h2>
        <a href="#/tara" class="yan">tümü →</a>
      </div>
      ${enIyiPuan.map((h) => hisseSatiri(h, vade)).join('')}
    </div>

    <div class="bolum">
      <div class="bolum-baslik"><h2>Günün yükselenleri</h2></div>
      ${yukselen.slice(0, 5).map((h) => hisseSatiri(h, vade)).join('') || '<div class="bos">Veri yok</div>'}
    </div>

    <div class="bolum">
      <div class="bolum-baslik"><h2>Günün düşenleri</h2></div>
      ${dusen.slice(0, 5).map((h) => hisseSatiri(h, vade)).join('') || '<div class="bos">Veri yok</div>'}
    </div>

    <div class="bolum">${YASAL_UYARI}</div>
  `;

  pazarSecimBagla(kap, () => panelCiz(kap));
}

function pazarSecimBagla(kap, yenidenCiz) {
  kap.querySelector('#pazarSecim')?.addEventListener('click', (e) => {
    const d = e.target.closest('[data-pazar]');
    if (!d) return;
    kaydet('pazar', d.dataset.pazar);
    yenidenCiz();
  });
}

async function portfoyOzetKarti(portfoy, ozet) {
  const harita = Object.fromEntries(ozet.map((h) => [h.kod, h]));
  // Karışık para birimi: dolar pozisyonları güncel kurla TL'ye çevrilir,
  // yoksa toplam anlamsız olur (313 doları 313 lira gibi toplamak).
  let maliyet = 0; let deger = 0; let dolarli = 0;
  portfoy.forEach((p) => {
    const h = harita[p.kod];
    if (!h) return;
    const f = guncelFiyat(h);
    const m = tlKarsiligi(p.adet * p.maliyet, h);
    const d = tlKarsiligi(p.adet * (f.fiyat || p.maliyet), h);
    if (m === null || d === null) return;   // kur yoksa bu pozisyon atlanır
    maliyet += m; deger += d;
    if (h.pazar === 'ABD') dolarli += d;
  });
  const kar = deger - maliyet;
  const karYuzde = maliyet ? (kar / maliyet) * 100 : 0;

  return `<a href="#/portfoy" class="kart bolum" style="display:block">
    <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:11px">
      <div>
        <div style="font-size:10.5px;color:var(--yazi-cok-soluk);text-transform:uppercase;letter-spacing:.5px">Portföyüm</div>
        <div style="font-size:24px;font-weight:700;letter-spacing:-.5px">${tl(deger)} ₺</div>
      </div>
      <div style="text-align:right">
        <div class="${yonSinif(kar)}" style="font-size:16px;font-weight:700">${kar >= 0 ? '+' : ''}${tl(kar)} ₺</div>
        <div class="${yonSinif(kar)}" style="font-size:12.5px;font-weight:600">${yuzde(karYuzde)}</div>
      </div>
    </div>
    <div style="font-size:11.5px;color:var(--yazi-cok-soluk)">
      ${portfoy.length} pozisyon · maliyet ${tl(maliyet, 0)} ₺
      ${dolarli ? `· ${yuzdeSi(deger ? (dolarli / deger) * 100 : 0)} dolar bazlı ` : ''}· detay için dokun →
    </div>
  </a>`;
}
