/* Hisse detay — şirket, fiyat, metrikler, mali tablo, gerekçeler */

async function hisseCiz(kap, kod) {
  const [veri, durum] = await Promise.all([hisseYukle(kod), durumYukle()]);
  const vade = oku('vade', 'orta');
  const t = veri.temel || {};
  const f = veri.fiyat || {};
  const a = veri.anlik || {};
  const med = veri.sektor_medyan || {};
  const canli = BK.canliFiyat[kod];

  // Tazelik sırası: tarayıcıdan çekilen canlı > data/fiyat.json > detay
  // dosyasındaki anlık görüntü > son kapanış
  const hizli = BK.fiyatlar?.[kod];
  const fiyat = canli?.son ?? hizli?.f ?? a.son ?? f.son_kapanis;
  const degisim = canli?.degisim ?? hizli?.d ?? a.degisim_yuzde;
  const banka = t.tur === 'banka';
  const sim = veri.para === 'USD' ? '$' : '₺';
  // Mali tablo kalemleri şirketin raporlama para biriminde (TSM'de TWD gibi);
  // fiyat ve piyasa değeri ise işlem gördüğü para biriminde. Karıştırmamak için
  // ayrı simge kullanılır.
  const finSim = t.para_uyusmazligi ? ` ${t.finansal_para}` : sim;
  const bu = { pazar: veri.pazar, para: veri.para };   // biçimlendirme için

  kap.innerHTML = `
    <a class="geri" href="#/tara">← Listeye dön</a>

    <div class="kart bolum">
      <div style="display:flex;align-items:flex-start;gap:12px;margin-bottom:13px">
        <div style="flex:1;min-width:0">
          <h1 style="margin-bottom:2px">${kacik(veri.kod)}${veri.pazar === 'ABD' ? ' <span class="pazar-rozet">ABD</span>' : ''}</h1>
          <div style="font-size:13px;color:var(--yazi-soluk)">${kacik(veri.ad)}</div>
          <span class="etiket-kucuk" style="margin-top:6px">${kacik(veri.sektor)}</span>
        </div>
        ${puanHalkasi(veri.puanlar?.[vade], 54)}
      </div>

      <div style="display:flex;align-items:baseline;gap:10px;flex-wrap:wrap">
        <div style="font-size:30px;font-weight:700;letter-spacing:-.8px">${tl(fiyat)} ${sim}</div>
        <div class="${yonSinif(degisim)}" style="font-size:16px;font-weight:700">${yuzde(degisim)}</div>
        ${canli ? '<span class="canli-rozet">canlı</span>' : ''}
      </div>
      <div style="font-size:11px;color:var(--yazi-cok-soluk);margin-top:4px">
        ${f.y52_dusuk != null ? `52 hafta: ${tl(f.y52_dusuk)} – ${tl(f.y52_yuksek)} ${sim}` : ''}
        ${veri.son_kapanis_tarihi ? ` · son kapanış ${kacik(veri.son_kapanis_tarihi)}` : ''}
      </div>
    </div>

    <div class="bolum">
      <div class="bolum-baslik"><h2>Şirket ne yapıyor?</h2></div>
      <div class="kart">
        <p style="font-size:13.5px;line-height:1.7;color:var(--yazi)">${kacik(veri.aciklama)}</p>
      </div>
    </div>

    <div class="bolum">
      <div class="bolum-baslik">
        <h2>Fiyat geçmişi</h2>
        <span class="yan" id="grafikEtiket">5 yıl · BIST 100 ile</span>
      </div>
      <div class="kart" id="grafikKart"></div>
      <div class="grafik-dugmeler" id="grafikDugmeler">
        ${[['1y', '1 Yıl'], ['3y', '3 Yıl'], ['5y', '5 Yıl'], ['tum', 'Tümü']].map(([k, ad], i) => `
          <button class="secim ${k === '5y' ? 'aktif' : ''}" data-aralik="${k}">${ad}</button>
        `).join('')}
      </div>
    </div>

    <div class="izgara izgara-2 bolum">
      ${metrikKutu('1 yıllık getiri', `<span class="${yonSinif(f.getiri_1y)}">${yuzde(f.getiri_1y, 1)}</span>`,
        f.endeks_getiri_1y != null ? `${veri.pazar === 'ABD' ? 'S&P 500' : 'BIST 100'}: ${yuzde(f.endeks_getiri_1y, 1)}` : '')}
      ${veri.pazar === 'ABD'
        ? metrikKutu('3 aylık getiri', `<span class="${yonSinif(f.getiri_3a)}">${yuzde(f.getiri_3a, 1)}</span>`, 'son çeyrek')
        : metrikKutu('Dolar bazlı 1 yıl', `<span class="${yonSinif(f.usd_getiri_1y)}">${yuzde(f.usd_getiri_1y, 1)}</span>`, 'kur etkisi arındırılmış')}
      ${metrikKutu('Oynaklık', f.volatilite != null ? `%${tl(f.volatilite, 0)}` : '—', 'yıllık dalgalanma')}
      ${metrikKutu('En sert düşüş', f.max_dusus != null ? `<span class="dusus">%${tl(Math.abs(f.max_dusus), 0)}</span>` : '—', 'son 3 yıl, zirveden')}
      ${metrikKutu('Piyasa değeri', buyukSayi(f.piyasa_degeri, sim), f.halka_aciklik != null ? `halka açıklık %${tl(f.halka_aciklik, 0)}` : '')}
      ${metrikKutu('Günlük hacim', buyukSayi(f.ort_hacim, sim), '3 aylık ortalama')}
    </div>

    ${veri.notlar?.length ? `
      <div class="bolum">
        <div class="bolum-baslik">
          <h2>Neye dikkat etmeli?</h2>
          <span class="yan">${veri.notlar.length} tespit</span>
        </div>
        ${veri.notlar.map(notKarti).join('')}
      </div>` : ''}

    ${veri.sutun_puanlari ? `
      <div class="bolum">
        <div class="bolum-baslik">
          <h2>Puan dağılımı</h2>
          <span class="yan">${veri.sektor_medyan_kaynak ? kacik(veri.sektor_medyan_kaynak) + ' içinde' : ''}</span>
        </div>
        <div class="kart">
          <div class="sutun-liste">
            ${Object.entries(veri.sutun_puanlari).filter(([, v]) => v != null).map(([k, v]) => `
              <div class="sutun">
                <span class="ad">${kacik(durum.sutun_adlari?.[k] || k)}</span>
                <span class="cubuk"><i style="width:${v}%"></i></span>
                <span class="p">${Math.round(v)}</span>
              </div>`).join('')}
          </div>
          <div class="ayrac"></div>
          <p style="font-size:11.5px;color:var(--yazi-cok-soluk);line-height:1.6">
            Her puan, bu hissenin aynı türdeki diğer şirketler arasındaki yüzdelik sırasıdır.
            70 puan, "hisselerin %70'inden daha iyi" demektir — mutlak bir kalite notu değildir.
          </p>
        </div>
      </div>` : ''}

    ${Object.keys(t).length ? `
      <div class="bolum">
        <div class="bolum-baslik">
          <h2>${banka ? 'Bankacılık göstergeleri' : 'Kârlılık ve sektör kıyası'}</h2>
          <span class="yan">${kacik(t.donem || '')} dönemi</span>
        </div>
        <div class="kart">
          ${banka ? `
            ${kiyasCubugu('Özkaynak kârlılığı (ROE)', t.ozkaynak_karliligi, med.ozkaynak_karliligi)}
            ${kiyasCubugu('Aktif kârlılığı (ROA)', t.aktif_karliligi, null)}
            ${kiyasCubugu('Net faiz marjı', t.net_faiz_marji, null)}
            ${kiyasCubugu('Özkaynak / aktif', t.ozkaynak_orani, null)}
          ` : `
            ${kiyasCubugu('Brüt kâr marjı', t.brut_marj, null)}
            ${kiyasCubugu('Faaliyet kâr marjı', t.faaliyet_marj, med.faaliyet_marj)}
            ${kiyasCubugu('Net kâr marjı', t.net_marj, med.net_marj)}
            ${kiyasCubugu('FAVÖK marjı', t.favok_marj, med.favok_marj)}
            ${kiyasCubugu('Özkaynak kârlılığı (ROE)', t.ozkaynak_karliligi, med.ozkaynak_karliligi)}
          `}
          <p style="font-size:11px;color:var(--yazi-cok-soluk);margin-top:4px">
            Gri çizgi sektör medyanını gösterir. Yeşil, şirketin medyanın üzerinde olduğu anlamına gelir.
          </p>
        </div>
      </div>

      <div class="bolum">
        <div class="bolum-baslik"><h2>Değerleme</h2></div>
        <div class="kart">
          <div class="satir-arasi"><span class="k">Fiyat / Kazanç (F/K)</span>
            <span class="v">${t.fiyat_kazanc != null ? tl(t.fiyat_kazanc, 2) : '—'}
            ${med.fiyat_kazanc ? `<br><span style="font-size:10.5px;color:var(--yazi-cok-soluk);font-weight:400">sektör ${tl(med.fiyat_kazanc, 1)}</span>` : ''}</span></div>
          <div class="satir-arasi"><span class="k">Piyasa Değeri / Defter Değeri</span>
            <span class="v">${t.pd_dd != null ? tl(t.pd_dd, 2) : '—'}
            ${med.pd_dd ? `<br><span style="font-size:10.5px;color:var(--yazi-cok-soluk);font-weight:400">sektör ${tl(med.pd_dd, 2)}</span>` : ''}</span></div>
          ${!banka ? `
            <div class="satir-arasi"><span class="k">Firma Değeri / FAVÖK</span>
              <span class="v">${t.fd_favok != null ? tl(t.fd_favok, 2) : '—'}</span></div>
            <div class="satir-arasi"><span class="k">Piyasa Değeri / Satışlar</span>
              <span class="v">${t.pd_satis != null ? tl(t.pd_satis, 2) : '—'}</span></div>` : ''}
          ${t.temettu_verimi != null ? `
            <div class="satir-arasi"><span class="k">Temettü verimi</span>
              <span class="v">%${tl(t.temettu_verimi, 2)}</span></div>` : ''}
        </div>
      </div>

      ${!banka ? `
        <div class="bolum">
          <div class="bolum-baslik"><h2>Şirket ne kazanıyor, nereye harcıyor?</h2></div>
          <div class="kart">
            <div class="satir-arasi"><span class="k">Satış geliri <span style="color:var(--yazi-cok-soluk);font-size:11px">(son 12 ay)</span></span>
              <span class="v">${buyukSayi(t.satis_ttm, finSim)}</span></div>
            <div class="satir-arasi"><span class="k">FAVÖK</span><span class="v">${buyukSayi(t.favok_ttm, finSim)}</span></div>
            <div class="satir-arasi"><span class="k">Net kâr</span><span class="v">${buyukSayi(t.net_kar_ttm, finSim)}</span></div>
            <div class="satir-arasi"><span class="k">Faaliyetlerden gelen nakit</span>
              <span class="v">${buyukSayi(t.faaliyet_nakit_akim, finSim)}</span></div>
            <div class="satir-arasi"><span class="k">Yatırım harcaması <span style="color:var(--yazi-cok-soluk);font-size:11px">(CAPEX)</span></span>
              <span class="v">${buyukSayi(t.yatirim_harcamasi, finSim)}
              ${t.yatirim_satis_orani != null ? `<br><span style="font-size:10.5px;color:var(--yazi-cok-soluk);font-weight:400">satışların %${tl(t.yatirim_satis_orani, 1)}'i</span>` : ''}</span></div>
            <div class="satir-arasi"><span class="k">Serbest nakit akım</span>
              <span class="v ${yonSinif(t.serbest_nakit_akim)}">${buyukSayi(t.serbest_nakit_akim, finSim)}</span></div>
            ${t.temettu_odemesi ? `
              <div class="satir-arasi"><span class="k">Ödenen temettü</span>
                <span class="v">${buyukSayi(t.temettu_odemesi, finSim)}</span></div>` : ''}
          </div>
        </div>

        <div class="bolum">
          <div class="bolum-baslik"><h2>Borç ve döviz durumu</h2></div>
          <div class="kart">
            <div class="satir-arasi"><span class="k">Özkaynaklar</span><span class="v">${buyukSayi(t.ozkaynak, finSim)}</span></div>
            <div class="satir-arasi"><span class="k">Toplam varlıklar</span><span class="v">${buyukSayi(t.toplam_varlik, finSim)}</span></div>
            <div class="satir-arasi"><span class="k">Finansal borç</span><span class="v">${buyukSayi(t.finansal_borc, finSim)}</span></div>
            <div class="satir-arasi"><span class="k">Nakit ve benzerleri</span><span class="v">${buyukSayi(t.nakit, finSim)}</span></div>
            <div class="satir-arasi"><span class="k">Net borç</span>
              <span class="v ${t.net_borc < 0 ? 'artis' : ''}">${buyukSayi(t.net_borc, finSim)}</span></div>
            <div class="satir-arasi"><span class="k">Net borç / FAVÖK</span>
              <span class="v">${t.net_borc_favok != null ? tl(t.net_borc_favok, 2) + '×' : '—'}</span></div>
            <div class="satir-arasi"><span class="k">Cari oran</span>
              <span class="v">${t.cari_oran != null ? tl(t.cari_oran, 2) : '—'}</span></div>
            ${t.ihracat_orani != null ? `
              <div class="satir-arasi"><span class="k">İhracat payı</span>
                <span class="v">%${tl(t.ihracat_orani, 0)}</span></div>` : ''}
            ${t.net_yp_pozisyon != null ? `
              <div class="satir-arasi"><span class="k">Net döviz pozisyonu</span>
                <span class="v ${yonSinif(t.net_yp_pozisyon)}">${buyukSayi(t.net_yp_pozisyon, finSim)}</span></div>` : ''}
          </div>
        </div>` : `
        <div class="bolum">
          <div class="bolum-baslik"><h2>Bilanço büyüklükleri</h2></div>
          <div class="kart">
            <div class="satir-arasi"><span class="k">Aktif toplamı</span><span class="v">${buyukSayi(t.toplam_varlik, finSim)}</span></div>
            <div class="satir-arasi"><span class="k">Mevduat</span><span class="v">${buyukSayi(t.mevduat, finSim)}</span></div>
            <div class="satir-arasi"><span class="k">Özkaynaklar</span><span class="v">${buyukSayi(t.ozkaynak, finSim)}</span></div>
            <div class="satir-arasi"><span class="k">Net faiz geliri <span style="color:var(--yazi-cok-soluk);font-size:11px">(son 12 ay)</span></span>
              <span class="v">${buyukSayi(t.net_faiz_geliri_ttm, finSim)}</span></div>
            <div class="satir-arasi"><span class="k">Net kâr</span><span class="v">${buyukSayi(t.net_kar_ttm, finSim)}</span></div>
          </div>
        </div>`}
    ` : `<div class="bolum"><div class="uyari-kutu">
        Bu şirket için mali tablo verisi çekilemedi. Fiyat verileri güncel,
        temel analiz göstergeleri eksik.
      </div></div>`}

    ${veri.mali_tablo?.satirlar?.length ? `
      <div class="bolum">
        <div class="bolum-baslik">
          <h2>Mali tablo</h2>
          <span class="yan">milyon ${t.para_uyusmazligi ? t.finansal_para : sim}</span>
        </div>
        <div class="tablo-sarmal">
          <table>
            <thead><tr><th style="text-align:left">Kalem</th>
              ${veri.mali_tablo.basliklar.map((b) => `<th>${kacik(b)}</th>`).join('')}
            </tr></thead>
            <tbody>${veri.mali_tablo.satirlar.map((s) => `
              <tr><td>${kacik(s.ad)}</td>
                ${s.degerler.map((d) => `<td class="${yonSinif(d)}">${d != null ? tl(d / 1e6, 0) : '—'}</td>`).join('')}
              </tr>`).join('')}</tbody>
          </table>
        </div>
        <p style="font-size:11px;color:var(--yazi-cok-soluk);margin-top:8px;line-height:1.6">
          Dönemler kümülatiftir: 2026/06, yılın ilk altı ayının toplamıdır.
          Yıllık sütunlar enflasyon muhasebesine göre düzeltilmiş olabileceğinden
          çeyreklik rakamlarla birebir kıyaslanmamalıdır.
        </p>
      </div>` : ''}

    <div class="bolum">
      <a href="#/portfoy"><button class="dugme ikincil">Portföyüme ekle</button></a>
    </div>

    <div class="bolum">${YASAL_UYARI}</div>
  `;

  // --- Grafik ---
  // Grafik verisi seyreltilmiş olduğu için (eski dönem haftalık, son yıl günlük)
  // aralık nokta sayısına göre değil, gerçek tarihe göre kesilmeli.
  const tarihCevir = (t) => {
    const [g, a, y] = String(t).split('-');
    return new Date(Number(y), Number(a) - 1, Number(g));
  };

  const grafikCiz = (aralik) => {
    const g = veri.grafik || [];
    let dilim = g;
    if (aralik !== 'tum' && g.length) {
      const yil = { '1y': 1, '3y': 3, '5y': 5 }[aralik];
      const son = tarihCevir(g[g.length - 1].t);
      const sinir = new Date(son.getFullYear() - yil, son.getMonth(), son.getDate());
      dilim = g.filter((n) => tarihCevir(n.t) >= sinir);
    }
    if (dilim.length < 2) dilim = g;
    kap.querySelector('#grafikKart').innerHTML = cizgiGrafik(
      dilim.map((n) => n.f),
      { ikinciSeri: dilim.map((n) => n.e), yukseklik: 200 },
    );
    const ilk = dilim[0]?.f; const son = dilim[dilim.length - 1]?.f;
    const dgs = ilk ? ((son - ilk) / ilk) * 100 : null;
    kap.querySelector('#grafikEtiket').innerHTML =
      `<span class="${yonSinif(dgs)}">${yuzde(dgs, 1)}</span> · kesikli çizgi ${veri.pazar === 'ABD' ? 'S&P 500' : 'BIST 100'}`;
  };
  grafikCiz('5y');
  kap.querySelector('#grafikDugmeler').addEventListener('click', (e) => {
    const d = e.target.closest('[data-aralik]');
    if (!d) return;
    kap.querySelectorAll('[data-aralik]').forEach((b) => b.classList.toggle('aktif', b === d));
    grafikCiz(d.dataset.aralik);
  });

  // Bu hissenin canlı fiyatını çek. Yalnızca bir kez yeniden çizilir;
  // aksi hâlde her çizim yeni bir istek doğurup sonsuz döngü olur.
  if (!BK.canliFiyat[kod] && !hisseCiz._bekleyen) {
    hisseCiz._bekleyen = kod;
    canliFiyatCek([kod]).finally(() => {
      hisseCiz._bekleyen = null;
      if (BK.canliFiyat[kod] && location.hash.includes(kod)) hisseCiz(kap, kod);
    });
  }
}
