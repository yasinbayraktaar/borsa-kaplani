/* Basit SVG çizgi grafikleri — harici kütüphane yok */

function cizgiGrafik(noktalar, secenek = {}) {
  const {
    genislik = 700, yukseklik = 210, renk = 'var(--vurgu)',
    dolgu = true, ikinciSeri = null, ikinciRenk = 'var(--yazi-cok-soluk)',
  } = secenek;

  const veri = noktalar.filter((n) => n !== null && n !== undefined && !isNaN(n));
  if (veri.length < 2) return '<div class="bos">Grafik için yeterli veri yok</div>';

  const enAz = Math.min(...veri);
  const enCok = Math.max(...veri);
  const aralik = (enCok - enAz) || 1;
  const ustBosluk = 8;
  const kullanilir = yukseklik - ustBosluk * 2;

  const x = (i, n) => (i / (n - 1)) * genislik;
  const y = (v) => ustBosluk + kullanilir - ((v - enAz) / aralik) * kullanilir;

  const yol = veri.map((v, i) => `${i === 0 ? 'M' : 'L'}${x(i, veri.length).toFixed(1)},${y(v).toFixed(1)}`).join('');
  const kimlik = `g${Math.random().toString(36).slice(2, 8)}`;

  let ikinciYol = '';
  if (ikinciSeri) {
    const i2 = ikinciSeri.filter((n) => n !== null && !isNaN(n));
    if (i2.length > 1) {
      // İkinci seriyi aynı ölçeğe normalize et (ilk değere göre yüzde bazlı)
      const taban = i2[0];
      const ilkTaban = veri[0];
      const olcekli = i2.map((v) => (v / taban) * ilkTaban);
      const oEnAz = Math.min(...olcekli, enAz);
      const oEnCok = Math.max(...olcekli, enCok);
      const oAralik = (oEnCok - oEnAz) || 1;
      const y2 = (v) => ustBosluk + kullanilir - ((v - oEnAz) / oAralik) * kullanilir;
      ikinciYol = `<path d="${olcekli.map((v, i) => `${i === 0 ? 'M' : 'L'}${x(i, olcekli.length).toFixed(1)},${y2(v).toFixed(1)}`).join('')}"
        fill="none" stroke="${ikinciRenk}" stroke-width="1.4" stroke-dasharray="4 3" opacity=".8"/>`;
    }
  }

  const alanYolu = dolgu
    ? `<path d="${yol}L${genislik},${yukseklik}L0,${yukseklik}Z" fill="url(#${kimlik})" stroke="none"/>`
    : '';

  return `<div class="grafik-sarmal">
  <svg viewBox="0 0 ${genislik} ${yukseklik}" preserveAspectRatio="none" style="height:${yukseklik}px">
    <defs>
      <linearGradient id="${kimlik}" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="${renk}" stop-opacity=".26"/>
        <stop offset="100%" stop-color="${renk}" stop-opacity="0"/>
      </linearGradient>
    </defs>
    ${alanYolu}
    ${ikinciYol}
    <path d="${yol}" fill="none" stroke="${renk}" stroke-width="1.9"
          stroke-linejoin="round" stroke-linecap="round"/>
  </svg>
  </div>`;
}

/* Yatay karşılaştırma çubuğu: şirket değeri vs sektör medyanı */
function kiyasCubugu(etiket, deger, medyan, birim = '%', tersYon = false) {
  if (deger === null || deger === undefined) return '';
  const enCok = Math.max(Math.abs(deger), Math.abs(medyan || 0)) * 1.15 || 1;
  const g = (v) => Math.min(100, (Math.abs(v) / enCok) * 100);
  const iyiMi = medyan === null || medyan === undefined ? null
    : (tersYon ? deger < medyan : deger > medyan);
  const renk = iyiMi === null ? 'var(--mavi)' : iyiMi ? 'var(--yesil)' : 'var(--vurgu)';

  return `<div style="margin-bottom:11px">
    <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:5px">
      <span style="color:var(--yazi-soluk)">${kacik(etiket)}</span>
      <span style="font-weight:700;font-variant-numeric:tabular-nums;color:${renk}">
        ${tl(deger, 1)}${birim}
      </span>
    </div>
    <div style="height:6px;background:var(--kart-2);border-radius:99px;position:relative;overflow:hidden">
      <i style="display:block;height:100%;width:${g(deger)}%;background:${renk};border-radius:99px"></i>
      ${medyan !== null && medyan !== undefined ? `
        <span style="position:absolute;top:-3px;left:${g(medyan)}%;width:2px;height:12px;
                     background:var(--yazi-soluk);border-radius:2px"></span>` : ''}
    </div>
    ${medyan !== null && medyan !== undefined ? `
      <div style="font-size:10.5px;color:var(--yazi-cok-soluk);margin-top:3px">
        Sektör medyanı: ${tl(medyan, 1)}${birim}
      </div>` : ''}
  </div>`;
}
