/* Tara — tüm hisselerin sıralanabilir, filtrelenebilir tablosu */

const SUTUN_TANIM = [
  { anahtar: 'kod', ad: 'Hisse', tur: 'metin' },
  { anahtar: 'puan', ad: 'Puan', tur: 'sayi', basamak: 0 },
  { anahtar: 'fiyat', ad: 'Fiyat', tur: 'sayi', basamak: 2 },
  { anahtar: 'degisim', ad: 'Gün %', tur: 'yuzde' },
  { anahtar: 'getiri_1y', ad: '1 Yıl %', tur: 'yuzde' },
  { anahtar: 'endekse_gore_1y', ad: 'Endekse Göre', tur: 'yuzde' },
  { anahtar: 'fk', ad: 'F/K', tur: 'sayi', basamak: 1 },
  { anahtar: 'pd_dd', ad: 'PD/DD', tur: 'sayi', basamak: 2 },
  { anahtar: 'roe', ad: 'ROE %', tur: 'sayi', basamak: 1 },
  { anahtar: 'net_marj', ad: 'Net Marj %', tur: 'sayi', basamak: 1 },
  { anahtar: 'satis_buyume', ad: 'Satış Büy. %', tur: 'sayi', basamak: 1 },
  { anahtar: 'net_borc_favok', ad: 'Net Borç/FAVÖK', tur: 'sayi', basamak: 1 },
  { anahtar: 'temettu_verimi', ad: 'Temettü %', tur: 'sayi', basamak: 1 },
  { anahtar: 'ihracat_orani', ad: 'İhracat %', tur: 'sayi', basamak: 0 },
  { anahtar: 'volatilite', ad: 'Oynaklık %', tur: 'sayi', basamak: 0 },
  { anahtar: 'piyasa_degeri', ad: 'Piyasa Değeri', tur: 'buyuk' },
];

const TARA_DURUM = { sirala: 'puan', yon: -1, arama: '', sektor: '' };

async function taraCiz(kap) {
  const [ozet, durum] = await Promise.all([ozetYukle(), durumYukle()]);
  const vade = oku('vade', 'orta');

  kap.innerHTML = `
    <div class="sayfa-ust">
      <h1>Hisse tarama</h1>
      <p>${ozet.length} hisse · sütun başlığına dokunarak sırala</p>
    </div>

    <div class="pazar-secim" id="pazarSecim">
      <button class="secim" data-pazar="hepsi">Tümü</button>
      <button class="secim" data-pazar="bist">🇹🇷 BIST</button>
      <button class="secim" data-pazar="abd">🇺🇸 ABD</button>
    </div>

    <div class="kart bolum" style="padding:11px">
      <input class="girdi" id="aramaGirdi" placeholder="Kod veya şirket adı ara…"
             style="margin-bottom:9px" autocomplete="off">
      <div class="yatay-kaydir">
        <button class="secim aktif" data-sektor="">Tümü</button>
        ${(durum.sektor_gruplari || []).map((s) => `
          <button class="secim" data-sektor="${kacik(s)}">${kacik(s)}</button>
        `).join('')}
      </div>
    </div>

    <div class="bolum">
      <div class="bolum-baslik">
        <h2>Puanlama vadesi</h2>
        <span class="yan" id="sonucSayisi"></span>
      </div>
      <div class="secim-grup" id="vadeSecim">
        <button class="secim ${vade === 'kisa' ? 'aktif' : ''}" data-vade="kisa">1–2 yıl</button>
        <button class="secim ${vade === 'orta' ? 'aktif' : ''}" data-vade="orta">3–5 yıl</button>
        <button class="secim ${vade === 'uzun' ? 'aktif' : ''}" data-vade="uzun">6+ yıl</button>
      </div>
    </div>

    <div class="tablo-sarmal bolum" id="tabloKap"></div>
    <div class="bolum">${YASAL_UYARI}</div>
  `;

  const tabloCiz = () => {
    const v = oku('vade', 'orta');
    let liste = ozet.map((h) => ({ ...h, puan: h.puanlar?.[v] ?? null }));

    const pz = oku('pazar', 'hepsi');
    if (pz !== 'hepsi') {
      const hedef = pz === 'abd' ? 'ABD' : 'BIST';
      liste = liste.filter((h) => (h.pazar || 'BIST') === hedef);
    }

    if (TARA_DURUM.arama) {
      const a = TARA_DURUM.arama.toLocaleLowerCase('tr');
      liste = liste.filter((h) => h.kod.toLocaleLowerCase('tr').includes(a)
        || h.ad.toLocaleLowerCase('tr').includes(a));
    }
    if (TARA_DURUM.sektor) {
      liste = liste.filter((h) => (h.sektor_grubu || h.sektor) === TARA_DURUM.sektor);
    }

    liste.sort((a, b) => {
      const x = a[TARA_DURUM.sirala]; const y = b[TARA_DURUM.sirala];
      if (x === null || x === undefined) return 1;
      if (y === null || y === undefined) return -1;
      if (typeof x === 'string') return x.localeCompare(y, 'tr') * TARA_DURUM.yon;
      return (x - y) * TARA_DURUM.yon;
    });

    kap.querySelector('#sonucSayisi').textContent = `${liste.length} sonuç`;
    kap.querySelector('#tabloKap').innerHTML = `
      <table>
        <thead><tr>${SUTUN_TANIM.map((s) => `
          <th data-sirala="${s.anahtar}" class="${TARA_DURUM.sirala === s.anahtar ? 'sirali' : ''}">
            ${kacik(s.ad)}${TARA_DURUM.sirala === s.anahtar ? (TARA_DURUM.yon === -1 ? ' ↓' : ' ↑') : ''}
          </th>`).join('')}</tr></thead>
        <tbody>${liste.map((h) => `
          <tr data-kod="${h.kod}">${SUTUN_TANIM.map((s) => hucre(h, s)).join('')}</tr>
        `).join('')}</tbody>
      </table>`;
  };

  const hucre = (h, s) => {
    const d = s.anahtar === 'fiyat' || s.anahtar === 'degisim'
      ? guncelFiyat(h)[s.anahtar === 'fiyat' ? 'fiyat' : 'degisim'] : h[s.anahtar];
    if (s.anahtar === 'kod') {
      return `<td><b>${kacik(h.kod)}</b>${h.pazar === 'ABD' ? ' <span class="pazar-rozet">ABD</span>' : ''}<br>
        <span style="font-size:10.5px;color:var(--yazi-cok-soluk)">${kacik(h.ad.slice(0, 22))}</span></td>`;
    }
    if (d === null || d === undefined) return '<td style="color:var(--yazi-cok-soluk)">—</td>';
    if (s.anahtar === 'fiyat') return `<td>${fiyatYaz(d, h)}</td>`;
    if (s.tur === 'yuzde') return `<td class="${yonSinif(d)}">${yuzde(d, 1)}</td>`;
    if (s.tur === 'buyuk') return `<td>${buyukSayi(d, simge(h))}</td>`;
    if (s.anahtar === 'puan') {
      const renk = d >= 65 ? 'var(--yesil)' : d >= 45 ? 'var(--vurgu)' : 'var(--kirmizi)';
      return `<td style="color:${renk};font-weight:700">${tl(d, 0)}</td>`;
    }
    return `<td>${tl(d, s.basamak ?? 2)}</td>`;
  };

  const pazarDugmeleriniTazele = () => {
    const pz = oku('pazar', 'hepsi');
    kap.querySelectorAll('[data-pazar]').forEach((b) => b.classList.toggle('aktif', b.dataset.pazar === pz));
  };
  pazarDugmeleriniTazele();

  kap.querySelector('#pazarSecim').addEventListener('click', (e) => {
    const d = e.target.closest('[data-pazar]');
    if (!d) return;
    kaydet('pazar', d.dataset.pazar);
    TARA_DURUM.sektor = '';   // sektör listesi pazara göre değişiyor
    kap.querySelectorAll('[data-sektor]').forEach((b) => b.classList.toggle('aktif', b.dataset.sektor === ''));
    pazarDugmeleriniTazele();
    tabloCiz();
  });

  kap.querySelector('#aramaGirdi').addEventListener('input', (e) => {
    TARA_DURUM.arama = e.target.value.trim(); tabloCiz();
  });

  kap.querySelector('.yatay-kaydir').addEventListener('click', (e) => {
    const d = e.target.closest('[data-sektor]');
    if (!d) return;
    TARA_DURUM.sektor = d.dataset.sektor;
    kap.querySelectorAll('[data-sektor]').forEach((b) => b.classList.toggle('aktif', b === d));
    tabloCiz();
  });

  kap.querySelector('#vadeSecim').addEventListener('click', (e) => {
    const d = e.target.closest('[data-vade]');
    if (!d) return;
    kaydet('vade', d.dataset.vade);
    kap.querySelectorAll('[data-vade]').forEach((b) => b.classList.toggle('aktif', b === d));
    tabloCiz();
  });

  kap.querySelector('#tabloKap').addEventListener('click', (e) => {
    const th = e.target.closest('th[data-sirala]');
    if (th) {
      const a = th.dataset.sirala;
      if (TARA_DURUM.sirala === a) TARA_DURUM.yon *= -1;
      else { TARA_DURUM.sirala = a; TARA_DURUM.yon = a === 'kod' ? 1 : -1; }
      tabloCiz();
      return;
    }
    const tr = e.target.closest('tr[data-kod]');
    if (tr) location.hash = `#/hisse/${tr.dataset.kod}`;
  });

  tabloCiz();
}
