/* Plan — yatırım süresi ve tutarına göre gerekçeli değerlendirme */

const RISK_TANIM = {
  dusuk: { ad: 'Temkinli', volTavan: 45, aciklama: 'Oynaklığı yüksek hisseler elenir; öncelik sermayeyi korumaktır.' },
  orta: { ad: 'Dengeli', volTavan: 65, aciklama: 'Aşırı oynak olanlar dışında tüm hisseler değerlendirilir.' },
  yuksek: { ad: 'Agresif', volTavan: 999, aciklama: 'Oynaklık filtresi uygulanmaz; yüksek risk kabul edilir.' },
};

function adetOner(tutar) {
  if (tutar < 10000) return { adet: 3, not: 'Küçük tutarlarda çok fazla hisseye bölmek işlem maliyetini artırır.' };
  if (tutar < 50000) return { adet: 5, not: 'Bu tutar birkaç farklı sektöre dağılmak için yeterli.' };
  if (tutar < 250000) return { adet: 7, not: 'Sektör çeşitlendirmesi bu tutarda anlamlı fark yaratır.' };
  return { adet: 9, not: 'Büyük tutarlarda tek bir hisseye yoğunlaşmak riski gereksiz yükseltir.' };
}

async function planCiz(kap) {
  const ayar = oku('plan_ayar', { yil: 4, tutar: 50000, risk: 'orta', pazar: 'hepsi' });

  kap.innerHTML = `
    <div class="sayfa-ust">
      <h1>Yatırım planı</h1>
      <p>Ne kadar süre ve ne kadar parayla yatırım yapacağını söyle; hangi hisselerin
         bu profile uyduğunu gerekçeleriyle göstereyim.</p>
    </div>

    <div class="kart bolum">
      <div class="alan">
        <label for="tutarGirdi">Yatırmayı düşündüğün tutar (₺)</label>
        <input class="girdi" id="tutarGirdi" type="number" inputmode="numeric"
               min="1000" step="1000" value="${ayar.tutar}" placeholder="örn. 50000">
      </div>

      <div class="alan">
        <label>Ne kadar süre tutmayı planlıyorsun?</label>
        <div class="secim-grup" id="yilSecim">
          ${[1, 2, 3, 5, 7, 10].map((y) => `
            <button class="secim ${ayar.yil === y ? 'aktif' : ''}" data-yil="${y}">${y} yıl</button>
          `).join('')}
        </div>
      </div>

      <div class="alan">
        <label>Hangi piyasa?</label>
        <div class="secim-grup" id="planPazar">
          ${[['hepsi', 'Tümü'], ['bist', '🇹🇷 BIST'], ['abd', '🇺🇸 ABD']].map(([k, ad]) => `
            <button class="secim ${(ayar.pazar || 'hepsi') === k ? 'aktif' : ''}" data-pazar="${k}">${ad}</button>
          `).join('')}
        </div>
      </div>

      <div class="alan" style="margin-bottom:16px">
        <label>Risk toleransın</label>
        <div class="secim-grup" id="riskSecim">
          ${Object.entries(RISK_TANIM).map(([k, v]) => `
            <button class="secim ${ayar.risk === k ? 'aktif' : ''}" data-risk="${k}">${v.ad}</button>
          `).join('')}
        </div>
      </div>

      <button class="dugme" id="planHesapla">Değerlendir</button>
    </div>

    <div id="planSonuc"></div>
  `;

  const durumTut = { ...ayar };

  kap.querySelector('#yilSecim').addEventListener('click', (e) => {
    const d = e.target.closest('[data-yil]');
    if (!d) return;
    durumTut.yil = Number(d.dataset.yil);
    kap.querySelectorAll('#yilSecim .secim').forEach((b) => b.classList.toggle('aktif', b === d));
  });

  kap.querySelector('#planPazar').addEventListener('click', (e) => {
    const d = e.target.closest('[data-pazar]');
    if (!d) return;
    durumTut.pazar = d.dataset.pazar;
    kap.querySelectorAll('#planPazar .secim').forEach((b) => b.classList.toggle('aktif', b === d));
  });

  kap.querySelector('#riskSecim').addEventListener('click', (e) => {
    const d = e.target.closest('[data-risk]');
    if (!d) return;
    durumTut.risk = d.dataset.risk;
    kap.querySelectorAll('#riskSecim .secim').forEach((b) => b.classList.toggle('aktif', b === d));
  });

  kap.querySelector('#planHesapla').addEventListener('click', async () => {
    durumTut.tutar = Number(kap.querySelector('#tutarGirdi').value) || 50000;
    kaydet('plan_ayar', durumTut);
    kaydet('vade', vadeKovasi(durumTut.yil));
    const hedef = kap.querySelector('#planSonuc');
    hedef.innerHTML = '<div class="yukleniyor"><div class="spinner"></div><p>Hesaplanıyor…</p></div>';
    await planSonucCiz(hedef, durumTut);
    hedef.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });

  // Daha önce hesaplanmışsa doğrudan göster
  if (oku('plan_gosterildi')) {
    await planSonucCiz(kap.querySelector('#planSonuc'), ayar);
  }
}

function vadeKovasi(yil) {
  if (yil <= 2) return 'kisa';
  if (yil <= 5) return 'orta';
  return 'uzun';
}

async function planSonucCiz(kap, ayar) {
  kaydet('plan_gosterildi', true);
  const [ozet, durum] = await Promise.all([ozetYukle(), durumYukle()]);
  const vade = vadeKovasi(ayar.yil);
  const risk = RISK_TANIM[ayar.risk];
  const oneri = adetOner(ayar.tutar);

  // Eleme: puanı olan, fiyatı olan, risk filtresini geçen
  let havuz = ozet.filter((h) => h.puanlar?.[vade] != null && h.fiyat);
  const secPazar = ayar.pazar || 'hepsi';
  if (secPazar !== 'hepsi') {
    const hedef = secPazar === 'abd' ? 'ABD' : 'BIST';
    havuz = havuz.filter((h) => (h.pazar || 'BIST') === hedef);
  }
  const elenenVol = havuz.filter((h) => h.volatilite && h.volatilite > risk.volTavan).length;
  havuz = havuz.filter((h) => !h.volatilite || h.volatilite <= risk.volTavan);

  // Zarar edenleri uzun vadede ele
  let elenenZarar = 0;
  if (vade !== 'kisa') {
    const once = havuz.length;
    havuz = havuz.filter((h) => h.net_marj === null || h.net_marj === undefined || h.net_marj > 0);
    elenenZarar = once - havuz.length;
  }

  havuz.sort((a, b) => b.puanlar[vade] - a.puanlar[vade]);

  // Sektör çeşitlendirmesi: aynı sektör grubundan en fazla 2 hisse
  const secilen = [];
  const sektorSayaci = {};
  for (const h of havuz) {
    const g = h.sektor_grubu || h.sektor;
    if ((sektorSayaci[g] || 0) >= 2) continue;
    secilen.push(h);
    sektorSayaci[g] = (sektorSayaci[g] || 0) + 1;
    if (secilen.length >= oneri.adet) break;
  }

  // Puanla ağırlıklandırılmış dağılım
  const toplamPuan = secilen.reduce((t, h) => t + h.puanlar[vade], 0);
  const kur = durum.usd_try;
  const dagilim = secilen.map((h) => {
    const pay = h.puanlar[vade] / toplamPuan;
    const tutar = ayar.tutar * pay;              // TL cinsinden ayrılan pay
    const f = guncelFiyat(h);
    // Dolar hisselerinde lot, TL tutarının dolar karşılığından hesaplanır
    const tutarKendiParasi = h.pazar === 'ABD' && kur ? tutar / kur : tutar;
    return {
      ...h, pay: pay * 100, tutar,
      tutarKendiParasi,
      lot: f.fiyat ? Math.floor(tutarKendiParasi / f.fiyat) : null,
      birim: f.fiyat,
    };
  });

  const vadeAciklama = durum.vade_aciklama?.[vade] || '';
  const agirlik = durum.vade_agirlik?.[vade] || {};
  const sutunAd = durum.sutun_adlari || {};

  kap.innerHTML = `
    <div class="bolum">
      <div class="kart">
        <h2 style="margin-bottom:8px">Profilin</h2>
        <div class="satir-arasi"><span class="k">Tutar</span><span class="v">${tl(ayar.tutar, 0)} ₺</span></div>
        <div class="satir-arasi"><span class="k">Süre</span><span class="v">${ayar.yil} yıl</span></div>
        <div class="satir-arasi"><span class="k">Risk</span><span class="v">${risk.ad}</span></div>
        <div class="satir-arasi"><span class="k">Piyasa</span><span class="v">${
          secPazar === 'abd' ? '🇺🇸 ABD' : secPazar === 'bist' ? '🇹🇷 BIST' : 'BIST + ABD'}</span></div>
        <div class="satir-arasi"><span class="k">Önerilen dağılım</span><span class="v">${oneri.adet} hisse</span></div>
      </div>
    </div>

    <div class="bolum">
      <div class="bolum-baslik"><h2>Bu süre için neye bakıyorum?</h2></div>
      <div class="kart">
        <p style="font-size:13px;color:var(--yazi-soluk);line-height:1.65;margin-bottom:13px">${kacik(vadeAciklama)}</p>
        <div class="sutun-liste">
          ${Object.entries(agirlik).sort((a, b) => b[1] - a[1]).map(([k, v]) => `
            <div class="sutun">
              <span class="ad">${kacik(sutunAd[k] || k)}</span>
              <span class="cubuk"><i style="width:${v * 3.33}%"></i></span>
              <span class="p">%${v}</span>
            </div>`).join('')}
        </div>
        <div class="ayrac"></div>
        <p style="font-size:12px;color:var(--yazi-cok-soluk);line-height:1.6">
          <b style="color:var(--yazi-soluk)">Risk filtresi:</b> ${kacik(risk.aciklama)}
          ${elenenVol ? ` Bu filtre ${elenenVol} hisseyi eledi.` : ''}
          ${elenenZarar ? ` Ayrıca son 12 ayda zarar yazan ${elenenZarar} şirket, uzun vadeli değerlendirmeye alınmadı.` : ''}
          <br><br>
          <b style="color:var(--yazi-soluk)">Çeşitlendirme:</b> ${kacik(oneri.not)}
          Aynı sektör grubundan en fazla 2 hisse seçilir — böylece tek bir sektörün
          kötü gitmesi portföyün tamamını aşağı çekmez.
        </p>
      </div>
    </div>

    <div class="bolum">
      <div class="bolum-baslik">
        <h2>Bu profile en uyanlar</h2>
        <span class="yan">${dagilim.length} hisse</span>
      </div>
      ${dagilim.map((h, i) => planKarti(h, i, vade)).join('')}
    </div>

    <div class="bolum">
      <div class="uyari-kutu">
        <b>Bu bir alım listesi değil, bir eleme sonucudur.</b> Yukarıdaki sıralama,
        şirketlerin açıkladığı mali tablolardan hesaplanan ölçümlerin bu vadeye göre
        ağırlıklandırılmasıyla oluştu. Model şirketin geleceğini, sektör haberlerini,
        yönetim kalitesini veya ülke riskini bilmez. Her hisseye dokunup gerekçelerini
        okumadan karar verme; ve kararın sorumluluğunun sende olduğunu unutma.
      </div>
    </div>
  `;
}

/* Bazı sektörlerde metrikler olduğu gibi okunamaz. Bu şirketler listeye
   girdiğinde uyarıyı kartın üstünde göstermek gerekir — yoksa model,
   nakit olmayan kârı gerçek kâr sanıp yanıltıcı bir sıralama üretir. */
const SEKTOR_CEKINCESI = {
  Gayrimenkul: 'Kârının büyük kısmı binaların yeniden değerlemesinden gelir, nakit değildir — yüksek marj ve düşük F/K burada yanıltıcıdır.',
  Holding: 'Holdingler iştiraklerinin toplam değerinin altında işlem görme eğilimindedir; F/K ve PD/DD tek başına yeterli değildir.',
  Spor: 'Futbol şirketlerinin finansalları transfer hareketlerine bağlı olarak çok oynaktır; klasik oranlarla yorumlanamaz.',
};

function planKarti(h, sira, vade) {
  const f = guncelFiyat(h);
  const gerekce = [];
  if (h.roe != null) gerekce.push(`ROE %${tl(h.roe, 1)}`);
  if (h.net_marj != null) gerekce.push(`net marj %${tl(h.net_marj, 1)}`);
  if (h.fk != null) gerekce.push(`F/K ${tl(h.fk, 1)}`);
  if (h.net_borc_favok != null) gerekce.push(`net borç/FAVÖK ${tl(h.net_borc_favok, 1)}`);
  if (h.temettu_verimi != null) gerekce.push(`temettü %${tl(h.temettu_verimi, 1)}`);

  const enGuclu = Object.entries(h.sutunlar || {})
    .filter(([, v]) => v != null).sort((a, b) => b[1] - a[1])[0];
  const enZayif = Object.entries(h.sutunlar || {})
    .filter(([, v]) => v != null).sort((a, b) => a[1] - b[1])[0];
  const adlar = {
    karlilik: 'kârlılık', buyume: 'büyüme', bilanco: 'bilanço sağlamlığı',
    deger: 'ucuzluk', momentum: 'fiyat momentumu',
  };

  return `<a class="kart" href="#/hisse/${h.kod}" style="display:block;margin-bottom:9px">
    <div style="display:flex;align-items:center;gap:11px;margin-bottom:11px">
      <div class="rozet" style="background:var(--vurgu);color:#1a1409;border-color:var(--vurgu)">${sira + 1}</div>
      <div style="flex:1;min-width:0">
        <div class="hisse-kod">${kacik(h.kod)}${h.pazar === 'ABD' ? ' <span class="pazar-rozet">ABD</span>' : ''}</div>
        <div class="hisse-ad">${kacik(h.ad)} · ${kacik(h.sektor)}</div>
      </div>
      ${puanHalkasi(h.puanlar[vade], 42)}
    </div>

    <div style="display:flex;gap:9px;margin-bottom:10px">
      <div style="flex:1;background:var(--kart-2);border-radius:10px;padding:9px 10px">
        <div style="font-size:10px;color:var(--yazi-cok-soluk);text-transform:uppercase;letter-spacing:.4px">Ayrılan tutar</div>
        <div style="font-weight:700;font-size:15px">${tl(h.tutar, 0)} ₺</div>
        <div style="font-size:11px;color:var(--yazi-soluk)">
          portföyün ${yuzdeSi(h.pay)}${h.pazar === 'ABD' && h.tutarKendiParasi ? ` · ${tl(h.tutarKendiParasi, 0)} $` : ''}
        </div>
      </div>
      <div style="flex:1;background:var(--kart-2);border-radius:10px;padding:9px 10px">
        <div style="font-size:10px;color:var(--yazi-cok-soluk);text-transform:uppercase;letter-spacing:.4px">Yaklaşık lot</div>
        <div style="font-weight:700;font-size:15px">${h.lot != null ? tl(h.lot, 0) : '—'} adet</div>
        <div style="font-size:11px;color:var(--yazi-soluk)">${fiyatYaz(f.fiyat, h)}'den</div>
      </div>
    </div>

    <div style="font-size:12px;color:var(--yazi-soluk);line-height:1.6">
      <b style="color:var(--yesil)">Güçlü yanı:</b> ${kacik(adlar[enGuclu?.[0]] || '—')}
      (${Math.round(enGuclu?.[1] || 0)}/100)<br>
      <b style="color:var(--vurgu)">Zayıf yanı:</b> ${kacik(adlar[enZayif?.[0]] || '—')}
      (${Math.round(enZayif?.[1] || 0)}/100)
    </div>

    ${SEKTOR_CEKINCESI[h.sektor] ? `
      <div style="margin-top:9px;padding:9px 10px;border-radius:10px;
                  background:rgba(245,165,36,.08);border:1px solid rgba(245,165,36,.25);
                  font-size:11.5px;color:#f0d9ae;line-height:1.55">
        <b>Bu sektörde dikkat:</b> ${kacik(SEKTOR_CEKINCESI[h.sektor])}
      </div>` : ''}

    ${gerekce.length ? `<div style="margin-top:9px;display:flex;gap:5px;flex-wrap:wrap">
      ${gerekce.map((g) => `<span class="etiket-kucuk">${kacik(g)}</span>`).join('')}
    </div>` : ''}
  </a>`;
}
