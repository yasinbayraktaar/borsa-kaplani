/* Yönlendirici ve uygulama başlangıcı */

const ROTALAR = {
  panel: panelCiz,
  plan: planCiz,
  tara: taraCiz,
  portfoy: portfoyCiz,
  hisse: hisseCiz,
};

function rotaCozumle() {
  const h = (location.hash || '#/panel').replace(/^#\/?/, '');
  const parcalar = h.split('/').filter(Boolean);
  return { ad: parcalar[0] || 'panel', arg: parcalar[1] };
}

async function yonlendir() {
  const { ad, arg } = rotaCozumle();
  const kap = document.getElementById('icerik');
  const ciz = ROTALAR[ad] || panelCiz;

  document.querySelectorAll('.menu-og').forEach((m) => {
    m.classList.toggle('aktif', m.dataset.yol === ad);
  });

  kap.innerHTML = '<div class="yukleniyor"><div class="spinner"></div><p>Yükleniyor…</p></div>';
  try {
    await ciz(kap, arg);
    window.scrollTo(0, 0);
  } catch (e) {
    console.error(e);
    kap.innerHTML = `<div class="bos">
      <span class="em">⚠️</span>
      <b>Bir şeyler ters gitti</b><br>
      <span style="font-size:12px">${kacik(e.message)}</span><br><br>
      <button class="dugme ikincil" onclick="location.reload()" style="max-width:200px;margin:0 auto">
        Sayfayı yenile</button>
    </div>`;
  }
}

async function ustBilgiCiz() {
  try {
    const durum = await durumYukle();
    const e = durum.endeks;
    if (e) {
      document.getElementById('endeksKutu').innerHTML = `
        <div class="ad">BIST 100</div>
        <div class="deger">${tl(e.son, 0)}
          <span class="${yonSinif(e.degisim_yuzde)}">${yuzde(e.degisim_yuzde, 1)}</span>
        </div>`;
    }
    const yas = (Date.now() - new Date(durum.guncelleme).getTime()) / 3600000;
    document.getElementById('tazelikSerit').innerHTML = `
      <span class="nokta ${yas > 24 ? 'eski' : ''}"></span>
      Fiyatlar ${zamanFarki(durum.fiyat_guncelleme || durum.guncelleme)} güncellendi
      · mali tablolar ${zamanFarki(durum.guncelleme)}
      · ${durum.hisse_sayisi} hisse
      · ~15 dk gecikmeli`;
  } catch (e) {
    document.getElementById('tazelikSerit').textContent = 'Veri dosyaları yüklenemedi.';
  }
}

async function fiyatlariYenile() {
  const dugme = document.getElementById('yenileDugme');
  dugme.classList.add('donuyor');
  try {
    const ozet = await ozetYukle();
    const portfoy = oku('portfoy', []).map((p) => p.kod);
    const { ad, arg } = rotaCozumle();
    // Öncelik: açık olan hisse, portföy, sonra en büyük 20 hisse
    const kodlar = [...new Set([
      ...(arg ? [arg.toUpperCase()] : []),
      ...portfoy,
      ...ozet.slice(0, 20).map((h) => h.kod),
    ])];
    await canliFiyatCek(kodlar);
    await yonlendir();
  } finally {
    dugme.classList.remove('donuyor');
  }
}

window.addEventListener('hashchange', yonlendir);
document.getElementById('yenileDugme').addEventListener('click', fiyatlariYenile);

/* Sekmeye geri dönüldüğünde ve borsa açıkken fiyatları tazele */
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'visible' && borsaAcikMi()) {
    const sonYenileme = oku('son_yenileme', 0);
    if (Date.now() - sonYenileme > 120000) {
      kaydet('son_yenileme', Date.now());
      fiyatlariYenile();
    }
  }
});

(async function baslat() {
  await ustBilgiCiz();
  await yonlendir();
  // Açılışta arka planda canlı fiyatları çek
  if (borsaAcikMi()) {
    const ozet = await ozetYukle().catch(() => []);
    const portfoy = oku('portfoy', []).map((p) => p.kod);
    const kodlar = [...new Set([...portfoy, ...ozet.slice(0, 20).map((h) => h.kod)])];
    canliFiyatCek(kodlar).then(() => {
      if (Object.keys(BK.canliFiyat).length) yonlendir();
    });
  }
})();
