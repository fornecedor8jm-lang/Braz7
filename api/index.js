// O Brazuca 2027 — função Vercel (catálogo pt-BR legal, domínio público)
const data = require('./data.json');
const manifest = require('../manifest.json');
const byId = new Map(data.items.map(i => [i.id, i]));
const norm = s => (s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');

function preview(i) {
  return {
    id: i.id, type: i.type, name: i.name, poster: i.poster, posterShape: 'poster',
    background: i.poster, description: i.description, releaseInfo: String(i.year || ''),
    genres: i.genres || [], director: i.director ? [i.director] : undefined
  };
}
function cors(res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', '*');
}
function send(res, obj, status = 200) {
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  cors(res);
  res.setHeader('Cache-Control', 'public, max-age=3600');
  res.status(status).send(JSON.stringify(obj));
}
const stripJson = s => decodeURIComponent(String(s || '')).replace(/\.json$/, '');

module.exports = (req, res) => {
  if (req.method === 'OPTIONS') { cors(res); return res.status(204).send(''); }
  try {
    const url = new URL(req.url, 'https://localhost');
    const q = Object.fromEntries(url.searchParams.entries());
    const route = q.route || (url.pathname.includes('manifest') ? 'manifest' : '');
    if (route === 'manifest') return send(res, manifest);

    if (route === 'catalog') {
      const type = q.type;
      const id = q.id ? stripJson(q.id) : stripJson(q.file);
      const extra = {};
      if (q.extra) {
        // split antes de decodificar: valor com %26 nao pode virar separador
        for (const pair of String(q.extra).replace(/\.json$/, '').split('&')) {
          const [k, ...v] = pair.split('=');
          if (k) extra[decodeURIComponent(k)] = decodeURIComponent(v.join('='));
        }
      }
      // rewrite da Vercel pode entregar search/skip/genre como query separada
      for (const k of ['search', 'skip', 'genre']) {
        if (extra[k] === undefined && q[k] !== undefined) extra[k] = String(q[k]).replace(/\.json$/, '');
      }
      let items = data.items.filter(i => i.catalog === id && i.type === type);
      if (extra.search) {
        const s = norm(extra.search);
        items = items.filter(i => norm(i.name).includes(s) || norm(i.director).includes(s));
      }
      if (extra.genre) items = items.filter(i => (i.genres || []).includes(extra.genre));
      const skip = parseInt(extra.skip || 0, 10) || 0;
      return send(res, { metas: items.slice(skip, skip + 100).map(preview) });
    }

    if (route === 'meta') {
      const i = byId.get(stripJson(q.file));
      if (!i || i.type !== q.type) return send(res, { meta: null });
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
      return send(res, { meta });
    }

    if (route === 'stream') {
      const id = stripJson(q.file);
      const m = id.match(/^(.*):(\d+)$/);
      const i = byId.get(id) || (m && byId.get(m[1]));
      if (!i) return send(res, { streams: [] });
      let streams = [];
      if (i.type === 'series' && m) {
        const e = (i.episodes || [])[parseInt(m[2], 10) - 1];
        if (e && e.url) streams = [{ name: 'O Brazuca 2027', url: e.url, title: `${e.title}\nFonte legal: ${e.source || i.source}`, description: `${e.title}\nFonte legal: ${e.source || i.source}`, behaviorHints: { notWebReady: false, bingeGroup: 'brazuca2027', filename: decodeURIComponent(new URL(e.url).pathname.split('/').pop()) } }];
      } else if (i.streams) {
        streams = i.streams.map(s => ({ name: 'O Brazuca 2027', url: s.url, title: `${s.label}\nFonte legal: ${i.source}`, description: `${s.label}\nFonte legal: ${i.source}`, behaviorHints: { notWebReady: false, filename: decodeURIComponent(new URL(s.url).pathname.split('/').pop()) } }));
      }
      return send(res, { streams });
    }

    return send(res, { error: 'rota não encontrada' }, 404);
  } catch (e) {
    cors(res);
    res.status(500).send(JSON.stringify({ error: String(e && e.message || e) }));
  }
};
