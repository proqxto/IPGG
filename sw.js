/* =====================================================================
   Guarda os arquivos do mascote no celular (service worker).
   - Bibliotecas, placa (targets.mind) e imagens: usa a cópia guardada
     (abre na hora a partir da 2ª vez).
   - Páginas e textos (.html, .json): busca sempre a versão nova do site;
     a cópia guardada só é usada se estiver sem internet.
   - Áudios (.mp3): não passam por aqui (o navegador cuida, e a versão
     nova chega sozinha quando a fala muda pelo admin).
   Ao mudar a lista abaixo ou uma biblioteca, troque o número da VERSAO.
   ===================================================================== */
const VERSAO = 'mascote-v1';
const ESSENCIAIS = [
  './', 'index.html',
  'assets/lib/aframe.min.js',
  'assets/lib/mindar-image-aframe.prod.js',
  'assets/alvos/targets.mind',
  'assets/logo_ipgg.jpg',
  'assets/mascote/corpo.png', 'assets/mascote/cabeca.png', 'assets/mascote/braco.png',
  'assets/mascote/boca.png', 'assets/mascote/olhos.png',
];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSAO).then(c => Promise.all(ESSENCIAIS.map(u => c.add(u).catch(() => {})))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSAO).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== location.origin) return;          // GitHub API, etc.: não mexe
  if (url.pathname.includes('/admin/') || /\.mp3$/i.test(url.pathname)) return; // admin e áudio: direto do site
  const dinamico = req.mode === 'navigate' || /\.(html|json)$/i.test(url.pathname) || url.pathname.endsWith('/');
  if (dinamico){
    // rede primeiro (versão nova), cópia guardada se estiver sem internet
    e.respondWith(fetch(req).then(r => {
      if (r.ok && !url.search){ const cp = r.clone(); caches.open(VERSAO).then(c => c.put(req, cp)); }
      return r;
    }).catch(() => caches.match(req, { ignoreSearch: true })));
    return;
  }
  // arquivos pesados que quase não mudam: cópia guardada primeiro
  e.respondWith(caches.match(req, { ignoreSearch: true }).then(hit => hit || fetch(req).then(r => {
    if (r.ok){ const cp = r.clone(); caches.open(VERSAO).then(c => c.put(req, cp)); }
    return r;
  })));
});
