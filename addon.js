// O Brazuca 2027 — catálogo pt-BR legal
// Só filmes brasileiros em domínio público (divulgados até 1955; Lei 9.610/98,
// art. 44: 70 anos da divulgação) hospedados no Internet Archive / Wikimedia,
// e obras de licença aberta. Sem fonte pirata, sem embed de terceiros.
const { addonBuilder } = require('stremio-addon-sdk');
const data = require('./data.json');

const manifest = {
  id: 'org.brazuca2027.catalogo',
  version: '1.0.1',
  name: 'O Brazuca 2027',
  description: 'Filmes e séries brasileiros legais em pt-BR: clássicos em domínio público (até 1955) e obras de licença aberta, direto do Internet Archive e do Wikimedia Commons.',
  logo: 'https://archive.org/services/img/limite_1931',
  background: 'https://archive.org/services/img/limite_1931',
  resources: ['catalog', 'meta', 'stream'],
  types: ['movie', 'series'],
  idPrefixes: ['brazuca:'],
  catalogs: [
    { type: 'movie', id: 'brazuca-classicos', name: 'O Brazuca 2027 — Clássicos Brasileiros',
      extra: [{ name: 'search', isRequired: false }, { name: 'skip', isRequired: false }, { name: 'genre', isRequired: false, options: ['Drama', 'Comédia', 'Musical', 'Documentário', 'Experimental'] }] },
    { type: 'movie', id: 'brazuca-documentarios', name: 'O Brazuca 2027 — Documentários e Curtas',
      extra: [{ name: 'search', isRequired: false }, { name: 'skip', isRequired: false }] },
    { type: 'series', id: 'brazuca-series', name: 'O Brazuca 2027 — Séries e Coleções',
      extra: [{ name: 'search', isRequired: false }, { name: 'skip', isRequired: false }] }
  ],
  behaviorHints: { configurable: false, configurationRequired: false, adult: false, p2p: false }
};

const builder = new addonBuilder(manifest);
const byId = new Map(data.items.map(i => [i.id, i]));
const norm = s => (s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');

function preview(i) {
  return {
    id: i.id, type: i.type, name: i.name, poster: i.poster, posterShape: 'poster',
    background: i.poster, description: i.description, releaseInfo: String(i.year || ''),
    genres: i.genres || [], director: i.director ? [i.director] : undefined
  };
}

builder.defineCatalogHandler(({ type, id, extra }) => {
  let items = data.items.filter(i => i.catalog === id && i.type === type);
  if (extra && extra.search) {
    const q = norm(extra.search);
    items = items.filter(i => norm(i.name).includes(q) || norm(i.director).includes(q));
  }
  if (extra && extra.genre) items = items.filter(i => (i.genres || []).includes(extra.genre));
  const skip = parseInt((extra && extra.skip) || 0, 10) || 0;
  return Promise.resolve({ metas: items.slice(skip, skip + 100).map(preview) });
});

builder.defineMetaHandler(({ type, id }) => {
  const i = byId.get(id);
  if (!i || i.type !== type) return Promise.resolve({ meta: null });
  const meta = { ...preview(i) };
  if (i.runtime) meta.runtime = i.runtime;
  if (i.cast && i.cast.length) meta.cast = i.cast;
  if (!/licença aberta/.test(i.source || '')) { meta.country = 'Brasil'; meta.language = 'Português'; }
  if (i.type === 'series') {
    meta.videos = (i.episodes || []).map((e, n) => ({
      id: `${i.id}:${n + 1}`, title: e.title, season: 1, episode: n + 1,
      released: e.released || undefined, overview: e.overview || i.description
    }));
  }
  return Promise.resolve({ meta });
});

builder.defineStreamHandler(({ type, id }) => {
  const [base, ep] = id.split(/:(?=\d+$)/);
  const i = byId.get(base) || byId.get(id);
  if (!i) return Promise.resolve({ streams: [] });
  let streams = [];
  if (i.type === 'series' && ep) {
    const e = (i.episodes || [])[parseInt(ep, 10) - 1];
    if (e && e.url) streams = [{ name: 'O Brazuca 2027', url: e.url, title: `${e.title}\nFonte legal: ${e.source || i.source}`, description: `${e.title}\nFonte legal: ${e.source || i.source}`, behaviorHints: { notWebReady: false, bingeGroup: 'brazuca2027', filename: decodeURIComponent(new URL(e.url).pathname.split('/').pop()) } }];
  } else if (i.streams) {
    streams = i.streams.map(s => ({ name: 'O Brazuca 2027', url: s.url, title: `${s.label}\nFonte legal: ${i.source}`, description: `${s.label}\nFonte legal: ${i.source}`, behaviorHints: { notWebReady: false, filename: decodeURIComponent(new URL(s.url).pathname.split('/').pop()) } }));
  }
  return Promise.resolve({ streams });
});

module.exports = builder.getInterface();
