/* Portföy ve takas analizi */

async function portfoyCiz(kap) {
  const [ozet, durum] = await Promise.all([ozetYukle(), durumYukle()]);
  const portfoy = oku('portfoy', []);
  const harita = Object.fromEntries(ozet.map((h) => [h.kod, h]));
  const vade = oku('vade', 'orta');
  const kur = durum.usd_try;

  // Her pozisyon hem kendi para biriminde (deger) hem TL karşılığıyla
  // (degerTl) tutulur. Toplamlar yalnızca TL üzerinden alınır — dolar ile
  // lirayı doğrudan toplamak anlamsız bir rakam üretir.
  const satirlar = portfoy.map((p) => {
    const h = harita[p.kod];
    const f = h ? guncelFiyat(h) : { fiyat: p.maliyet, degisim: null };
    const deger = p.adet * (f.fiyat || p.maliyet);
    const maliyet = p.adet * p.maliyet;
    const abd = h?.pazar === 'ABD';
    const carpan = abd ? (kur || null) : 1;
    return {
      ...p, h, abd, fiyat: f.fiyat, gunDegisim: f.degisim, deger, maliyet,
      degerTl: carpan ? deger * carpan : null,
      maliyetTl: carpan ? maliyet * carpan : null,
      kar: deger - maliyet, karYuzde: maliyet ? ((deger - maliyet) / maliyet) * 100 : 0,
      puan: h?.puanlar?.[vade] ?? null,
    };
  });

  const toplamDeger = satirlar.reduce((t, s) => t + (s.degerTl || 0), 0);
  const toplamMaliyet = satirlar.reduce((t, s) => t + (s.maliyetTl || 0), 0);
  const toplamKar = toplamDeger - toplamMaliyet;
  const dolarliDeger = satirlar.filter((s) => s.abd).reduce((t, s) => t + (s.degerTl || 0), 0);
  const kursuz = satirlar.some((s) => s.degerTl === null);

  kap.innerHTML = `
    <div class="sayfa-ust">
      <h1>Portföyüm</h1>
      <p>Midas'taki pozisyonlarını gir; değerini canlı takip edeyim ve
         takas etmenin mantıklı olup olmadığını hesaplayayım.</p>
    </div>

    ${satirlar.length ? `
      <div class="kart bolum">
        <div style="text-align:center;padding:6px 0 12px">
          <div style="font-size:10.5px;color:var(--yazi-cok-soluk);text-transform:uppercase;letter-spacing:.6px">Toplam değer</div>
          <div style="font-size:32px;font-weight:700;letter-spacing:-1px;margin:2px 0">${tl(toplamDeger)} ₺</div>
          <div class="${yonSinif(toplamKar)}" style="font-size:15px;font-weight:700">
            ${toplamKar >= 0 ? '+' : ''}${tl(toplamKar)} ₺
            (${yuzde(toplamMaliyet ? (toplamKar / toplamMaliyet) * 100 : 0)})
          </div>
        </div>
        <div class="ayrac"></div>
        <div class="satir-arasi"><span class="k">Toplam maliyet</span><span class="v">${tl(toplamMaliyet)} ₺</span></div>
        <div class="satir-arasi"><span class="k">Pozisyon sayısı</span><span class="v">${satirlar.length}</span></div>
        ${dolarliDeger ? `
          <div class="satir-arasi"><span class="k">Dolar bazlı kısım</span>
            <span class="v">${yuzdeSi(toplamDeger ? (dolarliDeger / toplamDeger) * 100 : 0)}
            <br><span style="font-size:10.5px;color:var(--yazi-cok-soluk);font-weight:400">kur ${tl(kur, 2)}</span></span></div>` : ''}
        <div class="satir-arasi"><span class="k">Ortalama puan</span>
          <span class="v">${tl(satirlar.filter((s) => s.puan != null).reduce((t, s, _, d) => t + s.puan / d.length, 0), 0)}/100</span></div>
      </div>

      <div class="bolum">
        <div class="bolum-baslik"><h2>Pozisyonlar</h2></div>
        ${satirlar.map(pozisyonKarti).join('')}
      </div>

      ${dagilimKarti(satirlar, toplamDeger)}

      <div class="bolum">
        <div class="bolum-baslik">
          <h2>Takas değerlendirmesi</h2>
          <span class="yan">elindeki vs alternatifler</span>
        </div>
        <div id="takasKap"></div>
      </div>
    ` : `
      <div class="kart bolum">
        <div class="bos" style="padding:26px 10px">
          <span class="em">💼</span>
          Henüz pozisyon eklemedin.<br>
          Aşağıdan ilk hisseni ekle.
        </div>
      </div>`}

    <div class="bolum">
      <div class="bolum-baslik"><h2>Pozisyon ekle</h2></div>
      <div class="kart">
        <div class="alan">
          <label for="pKod">Hisse</label>
          <input class="girdi" id="pKod" list="hisseListesi" placeholder="örn. THYAO" autocomplete="off"
                 style="text-transform:uppercase">
          <datalist id="hisseListesi">
            ${ozet.map((h) => `<option value="${h.kod}">${kacik(h.ad)}${h.pazar === 'ABD' ? ' (ABD)' : ''}</option>`).join('')}
          </datalist>
        </div>
        <div style="display:flex;gap:9px">
          <div class="alan" style="flex:1">
            <label for="pAdet">Adet (lot)</label>
            <input class="girdi" id="pAdet" type="number" inputmode="decimal" min="0" step="1" placeholder="100">
          </div>
          <div class="alan" style="flex:1">
            <label for="pMaliyet">Ortalama maliyet <span id="pParaEtiket">(₺)</span></label>
            <input class="girdi" id="pMaliyet" type="number" inputmode="decimal" min="0" step="0.01" placeholder="250.00">
          </div>
        </div>
        <button class="dugme" id="pEkle">Ekle</button>
      </div>
    </div>

    ${satirlar.length ? `
      <div class="bolum">
        <button class="dugme tehlike" id="pTemizle">Portföyü temizle</button>
      </div>` : ''}

    ${kursuz ? `<div class="bolum"><div class="uyari-kutu">
      <b>Dolar kuru alınamadı.</b> ABD hisselerinin TL karşılığı hesaplanamadığı için
      toplam değere dahil edilmedi. Veri güncellendiğinde düzelir.
    </div></div>` : ''}

    <div class="bolum">
      <div class="uyari-kutu">
        <b>Portföyün yalnızca senin cihazında saklanır.</b> Hiçbir sunucuya gönderilmez,
        tarayıcının yerel deposunda tutulur. Tarayıcı verilerini silersen kaybolur.
      </div>
    </div>
  `;

  kap.querySelector('#pKod')?.addEventListener('input', (e) => {
    const h = harita[e.target.value.trim().toUpperCase()];
    const etiket = kap.querySelector('#pParaEtiket');
    if (etiket) etiket.textContent = h ? `(${simge(h)})` : '(₺)';
  });

  kap.querySelector('#pEkle')?.addEventListener('click', () => {
    const kod = kap.querySelector('#pKod').value.trim().toUpperCase();
    const adet = Number(kap.querySelector('#pAdet').value);
    const maliyet = Number(kap.querySelector('#pMaliyet').value);
    if (!kod || !harita[kod]) { alert('Geçerli bir hisse kodu gir.'); return; }
    if (!adet || adet <= 0) { alert('Adet 0’dan büyük olmalı.'); return; }
    if (!maliyet || maliyet <= 0) { alert('Ortalama maliyet 0’dan büyük olmalı.'); return; }

    const mevcut = portfoy.find((p) => p.kod === kod);
    if (mevcut) {
      // Ağırlıklı ortalama maliyet
      const yeniAdet = mevcut.adet + adet;
      mevcut.maliyet = (mevcut.adet * mevcut.maliyet + adet * maliyet) / yeniAdet;
      mevcut.adet = yeniAdet;
    } else {
      portfoy.push({ kod, adet, maliyet });
    }
    kaydet('portfoy', portfoy);
    portfoyCiz(kap);
  });

  kap.querySelector('#pTemizle')?.addEventListener('click', () => {
    if (confirm('Tüm pozisyonlar silinsin mi?')) { kaydet('portfoy', []); portfoyCiz(kap); }
  });

  kap.addEventListener('click', (e) => {
    const sil = e.target.closest('[data-sil]');
    if (!sil) return;
    e.preventDefault();
    const yeni = portfoy.filter((p) => p.kod !== sil.dataset.sil);
    kaydet('portfoy', yeni);
    portfoyCiz(kap);
  });

  if (satirlar.length) {
    takasCiz(kap.querySelector('#takasKap'), satirlar, ozet, vade, kur);
    // Portföydeki hisselerin canlı fiyatını çek
    if (!portfoyCiz._cekildi) {
      portfoyCiz._cekildi = true;
      canliFiyatCek(satirlar.map((s) => s.kod)).then(() => {
        if (location.hash.startsWith('#/portfoy')) portfoyCiz(kap);
      });
    }
  }
}

function pozisyonKarti(s) {
  return `<div class="kart" style="margin-bottom:8px">
    <div style="display:flex;align-items:center;gap:11px;margin-bottom:10px">
      ${puanHalkasi(s.puan, 38)}
      <a href="#/hisse/${s.kod}" style="flex:1;min-width:0">
        <div class="hisse-kod">${kacik(s.kod)}${s.abd ? ' <span class="pazar-rozet">ABD</span>' : ''}</div>
        <div class="hisse-ad">${kacik(s.h?.ad || '')}</div>
      </a>
      <div style="text-align:right">
        <div style="font-weight:700;font-variant-numeric:tabular-nums">${fiyatYaz(s.deger, s.h)}</div>
        <div class="${yonSinif(s.karYuzde)}" style="font-size:12px;font-weight:600">
          ${s.kar >= 0 ? '+' : ''}${tl(s.kar, 0)} ${simge(s.h)} · ${yuzde(s.karYuzde, 1)}
        </div>
        ${s.abd && s.degerTl ? `<div style="font-size:10.5px;color:var(--yazi-cok-soluk)">≈ ${tl(s.degerTl, 0)} ₺</div>` : ''}
      </div>
    </div>
    <div style="display:flex;justify-content:space-between;font-size:11.5px;color:var(--yazi-cok-soluk)">
      <span>${tl(s.adet, 0)} adet × ${fiyatYaz(s.fiyat, s.h)}
        (maliyet ${fiyatYaz(s.maliyet / s.adet, s.h)})</span>
      <button data-sil="${s.kod}" style="color:var(--kirmizi);font-size:11.5px">kaldır</button>
    </div>
  </div>`;
}

function dagilimKarti(satirlar, toplam) {
  const gruplar = {};
  satirlar.forEach((s) => {
    const g = s.h?.sektor_grubu || s.h?.sektor || 'Bilinmiyor';
    gruplar[g] = (gruplar[g] || 0) + (s.degerTl || 0);   // TL bazında karşılaştırılır
  });
  const sirali = Object.entries(gruplar).sort((a, b) => b[1] - a[1]);
  const enBuyuk = sirali[0];
  const enBuyukPay = toplam ? (enBuyuk[1] / toplam) * 100 : 0;

  let uyari = '';
  if (enBuyukPay > 50) {
    uyari = `<div class="not uyari" style="margin-top:11px">
      <span class="im">!</span>
      <div><div class="baslik">Tek sektöre yoğunlaşma</div>
      <div class="metin">Portföyünün ${yuzdeSi(enBuyukPay)} ${kacik(enBuyuk[0])} sektöründe.
      Bu sektörü etkileyen bir gelişme portföyünün yarısından fazlasını birden vurur.
      Farklı sektörlere dağılmak bu riski azaltır.</div></div></div>`;
  } else if (satirlar.length < 3) {
    uyari = `<div class="not uyari" style="margin-top:11px">
      <span class="im">!</span>
      <div><div class="baslik">Az sayıda pozisyon</div>
      <div class="metin">${satirlar.length} hisseyle çeşitlendirme sınırlı.
      Tek bir şirkete özgü kötü haber portföyünü orantısız etkiler.</div></div></div>`;
  }

  return `<div class="bolum">
    <div class="bolum-baslik"><h2>Sektör dağılımı</h2></div>
    <div class="kart">
      ${sirali.map(([ad, deger]) => {
        const pay = toplam ? (deger / toplam) * 100 : 0;
        return `<div style="margin-bottom:9px">
          <div style="display:flex;justify-content:space-between;font-size:12.5px;margin-bottom:4px">
            <span>${kacik(ad)}</span>
            <span style="font-weight:700;font-variant-numeric:tabular-nums">%${tl(pay, 0)}</span>
          </div>
          <div style="height:6px;background:var(--kart-2);border-radius:99px;overflow:hidden">
            <i style="display:block;height:100%;width:${pay}%;background:var(--vurgu);border-radius:99px"></i>
          </div>
        </div>`;
      }).join('')}
      ${uyari}
    </div>
  </div>`;
}

/* ---------------- Takas analizi ---------------- */

function takasCiz(kap, satirlar, ozet, vade, kur) {
  if (!kap) return;
  const elimdekiler = new Set(satirlar.map((s) => s.kod));

  // Her pozisyon için aynı puan mantığında daha yüksek puanlı alternatifler
  const kartlar = satirlar.map((s) => {
    if (s.puan === null) {
      return `<div class="kart" style="margin-bottom:9px">
        <b>${kacik(s.kod)}</b>
        <p style="font-size:12.5px;color:var(--yazi-soluk);margin-top:5px">
          Bu hisse için temel analiz verisi yok, karşılaştırma yapılamıyor.</p>
      </div>`;
    }

    const benimGrup = s.h?.sektor_grubu || s.h?.sektor;
    const daha = ozet
      .filter((h) => !elimdekiler.has(h.kod) && h.puanlar?.[vade] != null && h.fiyat)
      .filter((h) => h.puanlar[vade] > s.puan + 8)
      .sort((a, b) => b.puanlar[vade] - a.puanlar[vade]);

    // Genel en iyi ikisi + varsa aynı sektörden en iyisi. Aynı sektörden bir
    // alternatif göstermek önemli: böylece takas, portföyün sektör dengesini
    // bozmadan yapılabilir mi sorusu da yanıtlanmış olur.
    const adaylar = daha.slice(0, 2);
    const ayniSektorEnIyi = daha.find((h) => (h.sektor_grubu || h.sektor) === benimGrup
      && !adaylar.some((x) => x.kod === h.kod));
    if (ayniSektorEnIyi) adaylar.push(ayniSektorEnIyi);

    const ayniSektor = adaylar.filter((h) => (h.sektor_grubu || h.sektor) === benimGrup);

    if (!adaylar.length) {
      return `<div class="kart" style="margin-bottom:9px;border-left:3px solid var(--yesil)">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:7px">
          ${puanHalkasi(s.puan, 36)}
          <div><b>${kacik(s.kod)}</b>
            <div style="font-size:11.5px;color:var(--yazi-cok-soluk)">${kacik(s.h?.ad || '')}</div></div>
        </div>
        <p style="font-size:12.5px;color:var(--yazi-soluk);line-height:1.6">
          Takip listesinde bu hisseden belirgin şekilde (8 puandan fazla) daha yüksek puanlı
          bir alternatif yok. Model açısından elde tutmak için değiştirmeyi gerektiren
          bir neden görünmüyor.
        </p>
      </div>`;
    }

    return `<div class="kart" style="margin-bottom:9px;border-left:3px solid var(--vurgu)">
      <div style="display:flex;align-items:center;gap:10px;margin-bottom:11px">
        ${puanHalkasi(s.puan, 36)}
        <div style="flex:1">
          <b>${kacik(s.kod)}</b>
          <div style="font-size:11.5px;color:var(--yazi-cok-soluk)">
            ${kacik(s.h?.ad || '')} · ${s.karYuzde >= 0 ? 'kârda' : 'zararda'} ${yuzde(s.karYuzde, 1)}
          </div>
        </div>
      </div>

      <div style="font-size:12px;color:var(--yazi-soluk);margin-bottom:9px">
        Bu vadede daha yüksek puan alan ${adaylar.length} hisse var:
      </div>

      ${adaylar.map((h) => {
        const fark = h.puanlar[vade] - s.puan;
        const f = guncelFiyat(h);
        // Pozisyonun TL değeri, hedef hissenin kendi para birimine çevrilir
        const hedefKendi = h.pazar === 'ABD' && kur ? (s.degerTl || 0) / kur : s.degerTl;
        const yeniLot = f.fiyat && hedefKendi ? Math.floor(hedefKendi / f.fiyat) : null;
        const neden = takasNedeni(s.h, h);
        const ayni = (h.sektor_grubu || h.sektor) === benimGrup;
        const capraz = (h.pazar || 'BIST') !== (s.h?.pazar || 'BIST');
        return `<a href="#/hisse/${h.kod}" style="display:block;background:var(--kart-2);
                   border-radius:11px;padding:10px 11px;margin-bottom:7px">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:9px;margin-bottom:6px">
            <div style="min-width:0">
              <b style="font-size:13.5px">${kacik(h.kod)}</b>
              <span style="font-size:11px;color:var(--yazi-cok-soluk)"> ${kacik(h.sektor)}</span>
              ${h.pazar === 'ABD' ? '<span class="pazar-rozet" style="margin-left:4px">ABD</span>' : ''}
              ${ayni ? '<span class="etiket-kucuk" style="margin-left:5px;padding:1px 6px;font-size:9.5px">aynı sektör</span>' : ''}
            </div>
            <span style="color:var(--yesil);font-weight:700;font-size:12.5px;white-space:nowrap">
              +${tl(fark, 0)} puan
            </span>
          </div>
          <div style="font-size:11.5px;color:var(--yazi-soluk);line-height:1.55">${neden}</div>
          <div style="font-size:11px;color:var(--yazi-cok-soluk);margin-top:6px">
            ${yeniLot === 0
              ? `Bu pozisyon (${tl(s.degerTl, 0)} ₺) tek bir ${kacik(h.kod)} hissesi almaya yetmiyor —
                 hisse başı ${fiyatYaz(f.fiyat, h)}.`
              : `${tl(s.degerTl, 0)} ₺'lik pozisyonun karşılığı ≈ ${yeniLot != null ? tl(yeniLot, 0) : '—'} adet ${kacik(h.kod)}`}
            ${capraz ? `<br><b style="color:var(--vurgu)">Farklı piyasa:</b> bu takas parayı
               ${h.pazar === 'ABD' ? 'liradan dolara' : 'dolardan liraya'} çevirmek demek;
               getirin bundan sonra kur hareketine de bağlı olur.` : ''}
          </div>
        </a>`;
      }).join('')}

      ${takasUyarisi(s, ayniSektor.length)}
    </div>`;
  });

  kap.innerHTML = kartlar.join('') + `
    <div class="uyari-kutu" style="margin-top:11px">
      <b>Takas kararı puan farkından ibaret değildir.</b> Bu karşılaştırma yalnızca
      mali tablo ve fiyat verisine bakar. Hesaba katmadığı şeyler:
      satışta ödeyeceğin <b>işlem komisyonu</b>, kârdaysan doğabilecek
      <b>vergi yükümlülüğü</b>, iki piyasa arasında geçişte <b>kur riski ve
      döviz alım-satım maliyeti</b>, şirkete dair güncel haberler, sektör
      beklentileri ve senin bu şirketi seçme gerekçen. Puan farkı küçükken takas yapmak,
      çoğu zaman maliyeti kazancından büyük olan bir işlemdir.
    </div>`;
}

function takasNedeni(mevcut, aday) {
  const nedenler = [];
  const kiyas = (anahtar, ad, tersYon = false, birim = '') => {
    const a = aday[anahtar]; const m = mevcut?.[anahtar];
    if (a == null || m == null) return;
    const daha = tersYon ? a < m : a > m;
    if (!daha) return;
    nedenler.push(`${ad} ${tl(a, 1)}${birim} <span style="color:var(--yazi-cok-soluk)">(${kacik(mevcut.kod)}: ${tl(m, 1)}${birim})</span>`);
  };
  kiyas('roe', 'ROE', false, '%');
  kiyas('net_marj', 'net marj', false, '%');
  kiyas('fk', 'F/K', true);
  kiyas('net_borc_favok', 'net borç/FAVÖK', true, '×');
  kiyas('satis_buyume', 'satış büyümesi', false, '%');

  if (!nedenler.length) return 'Genel puanı daha yüksek; detaylar için hisseye dokun.';
  return nedenler.slice(0, 3).join(' · ');
}

function takasUyarisi(s, ayniSektorSayisi) {
  const parcalar = [];
  if (s.karYuzde > 20) {
    parcalar.push(`Bu pozisyonda %${tl(s.karYuzde, 0)} kârdasın. Satarsan bu kâr realize olur;
      yürürlükteki vergi kurallarını kontrol et.`);
  }
  if (s.karYuzde < -20) {
    parcalar.push(`Bu pozisyonda %${tl(Math.abs(s.karYuzde), 0)} zarardasın.
      Zararda satmak psikolojik olarak zordur ama karar, zararın büyüklüğüne değil
      paranın bundan sonra nerede daha iyi çalışacağına göre verilir.`);
  }
  if (ayniSektorSayisi === 0) {
    parcalar.push('Alternatiflerin hepsi farklı sektörden — takas, portföyünün sektör dengesini de değiştirir.');
  }
  if (!parcalar.length) return '';
  return `<div style="font-size:11.5px;color:var(--yazi-cok-soluk);line-height:1.6;
    border-top:1px solid var(--cizgi);padding-top:9px;margin-top:3px">
    ${parcalar.join(' ')}</div>`;
}
