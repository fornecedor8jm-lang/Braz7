# O Brazuca 2027 — addon Stremio (catálogo pt-BR legal)

Catálogo de filmes e séries brasileiros **legais**:

- **Clássicos Brasileiros**: filmes divulgados até 1955, em domínio público no
  Brasil (Lei 9.610/98, art. 44 — 70 anos da divulgação), com arquivo direto
  no Internet Archive. Ex.: *Limite* (1931), *Ganga Bruta* (1933),
  *O Descobrimento do Brasil* (1937), chanchadas da Atlântida, Vera Cruz,
  *O Cangaceiro* (1953), *Rio, 40 Graus* (1955).
- **Documentários, Curtas e Licença Aberta**: curtas do INCE/Humberto Mauro,
  cinejornais e propagandas antigas, e obras Creative Commons em exibição
  livre na Libreflix (ex.: *O Menino da Internet*, dublado pt-BR).
- **Séries e Coleções**: curtas do INCE e Brasil Antigo em episódios.

Sem fonte pirata, sem embed de terceiros: o stream é o arquivo direto do
Internet Archive. Busca por título/diretor e filtro de gênero incluídos.

## Rodar local

```bash
npm install
npm start
# manifest: http://127.0.0.1:7000/manifest.json
```

Instalar no Stremio: Addons → colar a URL do `manifest.json` na busca →
Instalar. (URL pública precisa ser HTTPS; local só 127.0.0.1.)

## Publicar (grátis)

- **Beamup** (hospedagem da comunidade Stremio): `npm i -g beamup-cli`,
  depois `beamup` na pasta e `git push beamup main:master`.
  Precisa de conta GitHub com chave SSH.
- **Vercel/Render/Railway/Hugging Face**: conectar a conta e importar a pasta;
  o comando de start é `npm start` e a porta vem de `PORT`.

## Atualizar o catálogo

Edite a lista branca em `build-data.py` (só título brasileiro até 1955 ou
licença aberta comprovada) e rode `python3 build-data.py`. Ele confere cada
item na API do Internet Archive e só inclui quem tem arquivo de vídeo direto.
