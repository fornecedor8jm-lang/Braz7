#!/usr/bin/env python3
"""Gera data.json do O Brazuca 2027 a partir de lista branca curada.
Regra legal: filme brasileiro divulgado até 1955 = domínio público no Brasil
(Lei 9.610/98, art. 44: 70 anos contados de 1º/jan do ano seguinte à divulgação;
1955 -> domínio público desde 01/01/2026). Mais obras de licença aberta
conhecida (Creative Commons). Cada item é conferido na API de metadados do
Internet Archive e só entra se tiver arquivo de vídeo direto (mp4/webm/mkv).
"""
import json, re, time, urllib.parse, urllib.request

H = {'User-Agent': 'O-Brazuca-2027/1.0 (catalogo legal dominio publico)'}
PD = 'Domínio público no Brasil (divulgado até 1955) · Internet Archive'

# identifier, nome, ano, diretor, gênero, catálogo, descrição
FEATURES = [
 ('exemplo-regenerador-jose-medina-bra-1919','Exemplo Regenerador',1919,'José Medina','Drama','classicos','Um dos mais antigos filmes de ficção do Brasil: curta mudo sobre um homem que se regenera do vício do jogo.'),
 ('1923-a-cancao-da-primavera_202409','A Canção da Primavera',1923,'Igino Bonfioli','Drama','classicos','Clássico do cinema mineiro mudo, filmado em Belo Horizonte.'),
 ('segredo-do-corcunda-o-alberto-traversa-bra-1924','O Segredo do Corcunda',1924,'Alberto Traversa','Drama','classicos','Drama mudo brasileiro dos anos 1920.'),
 ('tesouro-perdido-humberto-mauro-bra-1927','O Tesouro Perdido',1927,'Humberto Mauro','Drama','classicos','Primeiro longa de Humberto Mauro, marco do ciclo de Cataguases.'),
 ('1928-a-brasa-dormida_202603','Braza Dormida',1928,'Humberto Mauro','Drama','classicos','Drama mudo de Humberto Mauro no ciclo de Cataguases.'),
 ('sangue-mineiro-humberto-mauro-1929','Sangue Mineiro',1929,'Humberto Mauro','Drama','classicos','Melodrama mudo de Humberto Mauro, com Carmen Santos.'),
 ('sao-paulo-a-sinfonia-eng-vtt-subs-1929','São Paulo, a Sinfonia da Metrópole',1929,'Adalberto Kemeny e Rodolfo Rex Lustig','Documentário','documentarios','Documentário mudo que retrata um dia na São Paulo de 1929.'),
 ('1929-fragmentos-da-vida','Fragmentos da Vida',1929,'José Medina','Drama','classicos','Drama mudo paulista de José Medina.'),
 ('acabaram-se-os-otarios-fragmento','Acabaram-se os Otários (fragmento)',1929,'Luiz de Barros','Comédia','classicos','Fragmento sobrevivente da comédia muda com Genésio Arruda.'),
 ('labios-sem-beijos_1930','Lábios sem Beijos',1930,'Humberto Mauro','Drama','classicos','Drama de Humberto Mauro com Carmen Santos.'),
 ('limite_1931','Limite',1931,'Mário Peixoto','Experimental','classicos','Considerado o maior filme brasileiro de todos os tempos: três pessoas num barco, em linguagem experimental.'),
 ('coisas-nossas-wallace-downey-1931-trilha-sonora-720-p-hd','Coisas Nossas',1931,'Wallace Downey','Musical','classicos','Primeiro filme sonoro brasileiro de sucesso, revista musical.'),
 ('GangaBrutaHumbertoMauro1933Drama','Ganga Bruta',1933,'Humberto Mauro','Drama','classicos','Obra-prima do início do cinema falado brasileiro, da Cinédia.'),
 ('1936-alo-alo-carnaval','Alô, Alô, Carnaval!',1936,'Adhemar Gonzaga','Musical','classicos','Revista musical carnavalesca com Carmen Miranda.'),
 ('bonequinha-de-seda-1936','Bonequinha de Seda',1936,'Oduvaldo Vianna','Comédia','classicos','Comédia musical da Cinédia com Gilda de Abreu.'),
 ('o-grito-da-mocidade-1936-480-p','O Grito da Mocidade',1936,'Raul Roulien','Drama','classicos','Drama brasileiro dos anos 1930.'),
 ('1936-o-jovem-tataravo','O Jovem Tataravô',1936,'Luiz de Barros','Comédia','classicos','Comédia com Procópio Ferreira.'),
 ('o-descobrimento-do-brasil-1937','O Descobrimento do Brasil',1937,'Humberto Mauro','Drama','classicos','Reconstituição histórica da chegada de Cabral, com música de Villa-Lobos.'),
 ('1937-o-samba-da-vida','O Samba da Vida',1937,'Luiz de Barros','Musical','classicos','Musical carnavalesco com Jayme Costa.'),
 ('ArgilaHumbertoMauro1940','Argila',1940,'Humberto Mauro','Drama','classicos','Drama de Humberto Mauro sobre um escultor e uma mulher da alta sociedade.'),
 ('DespertarDaRedentoraOHumbertoMauro1942','O Despertar da Redentora',1942,'Humberto Mauro','Documentário','documentarios','Documentário do INCE sobre o Cristo Redentor e o Rio de Janeiro.'),
 ('BerlimNaBatucadaLuizDeBarros1944','Berlim na Batucada',1944,'Luiz de Barros','Musical','classicos','Revista musical de guerra com Grande Otelo.'),
 ('romance-proibido-1944-360-p','Romance Proibido',1944,'Adhemar Gonzaga','Drama','classicos','Drama da Cinédia.'),
 ('1946-o-ebrio_202502','O Ébrio',1946,'Gilda de Abreu','Drama','classicos','Melodrama de enorme sucesso com Vicente Celestino, dirigido por Gilda de Abreu.'),
 ('1947-luz-dos-meus-olhos','Luz dos Meus Olhos',1947,'José Carlos Burle','Drama','classicos','Drama da Atlântida com Celso Guimarães.'),
 ('UmCaulaDoBarulhoRiccardoFreda1949','Um Caçula do Barulho',1949,'Riccardo Freda','Comédia','classicos','Comédia com Oscarito e Grande Otelo.'),
 ('CarnavalNoFogoWatsonMacedo1949','Carnaval no Fogo',1949,'Watson Macedo','Comédia','classicos','Chanchada clássica com Oscarito e Grande Otelo num hotel no Carnaval.'),
 ('tambem-somos-irmaos-1949','Também Somos Irmãos',1949,'José Carlos Burle','Drama','classicos','Drama sobre racismo, com Grande Otelo.'),
 ('1950-aviso-aos-navegantes','Aviso aos Navegantes',1950,'Watson Macedo','Comédia','classicos','Chanchada em navio com Oscarito e Grande Otelo.'),
 ('caicara-filme-1950','Caiçara',1950,'Adolfo Celi','Drama','classicos','Primeiro filme da Vera Cruz, drama no litoral paulista.'),
 ('angela-filme-1951','Ângela',1951,'Tom Payne e Abílio Pereira de Almeida','Drama','classicos','Drama da Vera Cruz baseado em conto de Lygia Fagundes Telles.'),
 ('terra-e-sempre-terra-1951','Terra é Sempre Terra',1951,'Tom Payne','Drama','classicos','Drama rural da Vera Cruz.'),
 ('presenca-de-anita-ruggero-jacobbi-bra-1951','Presença de Anita',1951,'Ruggero Jacobbi','Drama','classicos','Drama da Vera Cruz com Tônia Carrero.'),
 ('o-comprador-de-fazendas-1951-low','O Comprador de Fazendas',1951,'Alberto Pieralisi','Comédia','classicos','Comédia da Vera Cruz com Procópio Ferreira.'),
 ('1951-suzana-e-o-presidente','Suzana e o Presidente',1951,'Ruggero Jacobbi','Comédia','classicos','Comédia da Vera Cruz.'),
 ('carnaval-atlantida-1952','Carnaval Atlântida',1952,'José Carlos Burle','Comédia','classicos','Chanchada que parodia os épicos: Oscarito e Grande Otelo querem filmar Helena de Troia.'),
 ('1952-e-fogo-na-roupa','É Fogo na Roupa',1952,'Watson Macedo','Comédia','classicos','Chanchada junina com Oscarito.'),
 ('barnabe-tu-es-meu-1952-burle-360-p','Barnabé, Tu És Meu',1952,'José Carlos Burle','Comédia','classicos','Comédia com Oscarito e Grande Otelo.'),
 ('paixaoflix-series-mazzaropi-sai-da-frente-1952','Sai da Frente',1952,'Abílio Pereira de Almeida','Comédia','classicos','Estreia de Mazzaropi no cinema, pela Vera Cruz.'),
 ('tico-tico-no-fuba-1952-720-p-hd','Tico-Tico no Fubá',1952,'Adolfo Celi','Drama','classicos','Cinebiografia do compositor Zequinha de Abreu, da Vera Cruz.'),
 ('simao.o.-caolho.-1952.-dvdrip.x-264','Simão, o Caolho',1952,'Alberto Cavalcanti','Comédia','classicos','Comédia de Alberto Cavalcanti com Mesquitinha.'),
 ('nadando-em-dinheiro-1952-ok.-ru-3','Nadando em Dinheiro',1952,'Abílio Pereira de Almeida','Comédia','classicos','Comédia com Mazzaropi.'),
 ('tres-vagabundos-1952.-360-p','Três Vagabundos',1952,'José Carlos Burle','Comédia','classicos','Comédia da Atlântida.'),
 ('tudo-azul-1952','Tudo Azul',1952,'Moacyr Fenelon','Musical','classicos','Musical carnavalesco brasileiro.'),
 ('1952-appassionata','Appassionata',1952,'Fernando de Barros','Drama','classicos','Drama da Vera Cruz com Tônia Carrero.'),
 ('CantoDaSaudadeOHumbertoMauro1952','O Canto da Saudade',1952,'Humberto Mauro','Drama','classicos','Drama tardio de Humberto Mauro, de volta a Cataguases.'),
 ('o-cangaceiro-lima-barreto-1953','O Cangaceiro',1953,'Lima Barreto','Drama','classicos','Clássico da Vera Cruz premiado em Cannes: o cangaço no sertão.'),
 ('sinha-moca-filme-1953','Sinhá Moça',1953,'Tom Payne','Drama','classicos','Drama abolicionista da Vera Cruz com Eliane Lage e Anselmo Duarte.'),
 ('o-saci-1953','O Saci',1953,'Rodolfo Nanni','Drama','classicos','Adaptação de Monteiro Lobato, primeiro filme com o Saci.'),
 ('sinfonia-amazonica-1953','Sinfonia Amazônica',1953,'Anélio Latini Filho','Experimental','classicos','Primeiro longa de animação brasileiro, feito artesanalmente.'),
 ('craqueojosecarlosburle1953','O Craque',1953,'José Carlos Burle','Comédia','classicos','Comédia futebolística com Oscarito.'),
 ('013909-640x-480','Agulha no Palheiro',1953,'Alex Viany','Comédia','classicos','Comédia de Alex Viany no Rio de Janeiro.'),
 ('floradas.na.-serra','Floradas na Serra',1954,'Luciano Salce','Drama','classicos','Drama da Vera Cruz em Campos do Jordão.'),
 ('e-proibido-beijar-1954-ugo-lombardi-720-p-hd','É Proibido Beijar',1954,'Ugo Lombardi','Comédia','classicos','Comédia com Tônia Carrero e Ziembinski.'),
 ('Mataroucorrer.1954.720p','Matar ou Correr',1954,'Carlos Manga','Comédia','classicos','Paródia de faroeste com Oscarito e Grande Otelo.'),
 ('filme-rua-sem-sol-1954-de-alex-viany-480-p','Rua sem Sol',1954,'Alex Viany','Drama','classicos','Drama policial de Alex Viany.'),
 ('filme-o-petroleo-e-nosso-1954-completo-480-p','O Petróleo é Nosso',1954,'Watson Macedo','Comédia','classicos','Chanchada com Oscarito sobre a campanha do petróleo.'),
 ('filme-antigo-carnaval-em-la-maior-filme-antigo-1954-restaurado-720-p-hd','Carnaval em Lá Maior',1954,'Adhemar Gonzaga','Musical','classicos','Musical carnavalesco.'),
 ('a.-sogra','A Sogra',1954,'Armando Couto','Comédia','classicos','Comédia com Dercy Gonçalves.'),
 ('rio-40-graus-hd-720p-filme-completo-720-p-hd','Rio, 40 Graus',1955,'Nelson Pereira dos Santos','Drama','classicos','Marco do cinema brasileiro moderno: um domingo no Rio pelos olhos de meninos vendedores de amendoim.'),
 ('angu_de_caroco_1955','Angu de Caroço',1955,'Eurides Ramos','Comédia','classicos','Comédia com Ankito.'),
 # Documentários e curtas (INCE e época)
 ('o-ceu-do-brasil-ince-1936','O Céu do Brasil',1936,'Humberto Mauro (INCE)','Documentário','documentarios','Curta educativo do Instituto Nacional de Cinema Educativo.'),
 ('1936-lampiao-o-rei-do-cangaco','Lampião, o Rei do Cangaço',1936,'Benjamin Abrahão','Documentário','documentarios','Raras imagens de Lampião e seu bando, filmadas por Benjamin Abrahão.'),
 ('victoria-regia-ince-1937-2','Vitória-Régia',1937,'Humberto Mauro (INCE)','Documentário','documentarios','Curta educativo do INCE sobre a planta amazônica.'),
 ('modulo-19-lagoa-santa-1937-ince','Lagoa Santa',1937,'Humberto Mauro (INCE)','Documentário','documentarios','Curta educativo do INCE.'),
 ('modulo-19-orchidas-1937-ince','Orquídeas',1937,'Humberto Mauro (INCE)','Documentário','documentarios','Curta educativo do INCE.'),
 ('modulo-19-aranhas-1938-ince-mudo','Aranhas',1938,'INCE','Documentário','documentarios','Curta educativo mudo do INCE.'),
 ('coracao-fisico-de-ostwald-mudo-ince-1942','Coração Físico de Ostwald',1942,'INCE','Documentário','documentarios','Curta científico mudo do INCE.'),
 ('miocardio-em-cultura-mudo-ince-1942','Miocárdio em Cultura',1942,'INCE','Documentário','documentarios','Curta científico mudo do INCE.'),
 ('modulo-19-flores-do-campo-1943-ince','Flores do Campo',1943,'Humberto Mauro (INCE)','Documentário','documentarios','Curta educativo do INCE.'),
 ('o-segredo-das-asas-1944','O Segredo das Asas',1944,'INCE','Documentário','documentarios','Documentário educativo brasileiro dos anos 1940.'),
 ('o-ensino-industrial-no-brasil-ince-1945','O Ensino Industrial no Brasil',1945,'INCE','Documentário','documentarios','Documentário do INCE sobre ensino industrial.'),
 ('modulo-19-gramineas-e-flores-silvestres-1947-ince','Gramíneas e Flores Silvestres',1947,'Humberto Mauro (INCE)','Documentário','documentarios','Curta educativo do INCE.'),
 ('FILMEPUBRECIFE-1945','Propagandas de Recife',1945,'','Documentário','documentarios','Filmes publicitários recifenses dos anos 1940.'),
 ('FILMEDETEFON-036753','Baile de Insetos (Detefon)',1949,'','Documentário','documentarios','Propaganda animada brasileira de 1949.'),
 # Licença aberta (Creative Commons), catálogo Libreflix
 ('theinternetsownboythestoryofaaronswartzhdbpofullmixunisomtrianonsjulianokimura-dublado-pt-br','O Menino da Internet: A História de Aaron Swartz',2014,'Brian Knappenberger','Documentário','documentarios','Documentário dublado em pt-BR sobre Aaron Swartz. Licença Creative Commons BY-NC-SA, em exibição livre na Libreflix.'),
 ('tears-of-steel_202504','Tears of Steel',2012,'Ian Hubert','Experimental','documentarios','Curta de ficção científica da Blender Foundation, licença Creative Commons, em exibição livre na Libreflix.'),
 ('big-buck-bunny-640x360_202403','Big Buck Bunny',2008,'Sacha Goedegebure','Comédia','documentarios','Animação aberta da Blender Foundation, licença Creative Commons.'),
]

SERIES = [
 ('brazuca:serie-ince','Curtas do INCE — Humberto Mauro',1936,'Humberto Mauro',
  'Série de curtas educativos do Instituto Nacional de Cinema Educativo, muitos dirigidos por Humberto Mauro. Domínio público.',
  ['o-ceu-do-brasil-ince-1936','victoria-regia-ince-1937-2','modulo-19-lagoa-santa-1937-ince','modulo-19-orchidas-1937-ince','modulo-19-aranhas-1938-ince-mudo','coracao-fisico-de-ostwald-mudo-ince-1942','miocardio-em-cultura-mudo-ince-1942','modulo-19-flores-do-campo-1943-ince','o-segredo-das-asas-1944','o-ensino-industrial-no-brasil-ince-1945','modulo-19-gramineas-e-flores-silvestres-1947-ince']),
 ('brazuca:serie-brasil-antigo','Brasil Antigo em Curtas',1929,'Vários',
  'Curtas, cinejornais e propagandas do Brasil de antigamente, em domínio público.',
  ['sao-paulo-a-sinfonia-eng-vtt-subs-1929','1936-lampiao-o-rei-do-cangaco','FILMEPUBRECIFE-1945','FILMEDETEFON-036753','DespertarDaRedentoraOHumbertoMauro1942']),
]

def meta(identifier):
    req = urllib.request.Request(f'https://archive.org/metadata/{identifier}', headers=H)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def best_file(files):
    vids = [f for f in files if re.search(r'\.(mp4|webm|mkv|ogv)$', f.get('name',''), re.I)
            and 'sample' not in f['name'].lower() and 'trailer' not in f['name'].lower()]
    if not vids: return None
    def score(f):
        ext = f['name'].rsplit('.',1)[-1].lower()
        size = int(f.get('size') or 0)
        # mp4 primeiro; tamanho ideal p/ streaming: maior arquivo até ~900 MB
        return (0 if ext=='mp4' else 1 if ext=='webm' else 2,
                0 if size <= 900*1048576 else 1,
                -size if size <= 900*1048576 else size)
    return sorted(vids, key=score)[0]

items, streams_by_ident, skipped = [], {}, []
for ident, name, year, director, genre, catalog, desc in FEATURES:
    try:
        m = meta(ident)
    except Exception as e:
        skipped.append((ident, str(e))); continue
    f = best_file(m.get('files', []))
    if not f:
        skipped.append((ident, 'sem arquivo de vídeo direto')); continue
    url = 'https://archive.org/download/' + ident + '/' + urllib.parse.quote(f['name'])
    size_mb = round(int(f.get('size') or 0)/1048576)
    label = f"{name} ({year}) · {f['name'].rsplit('.',1)[-1].upper()} · {size_mb} MB"
    streams_by_ident[ident] = (url, name, year)
    items.append({
        'id': 'brazuca:' + ident, 'type': 'movie',
        'catalog': 'brazuca-classicos' if catalog=='classicos' else 'brazuca-documentarios',
        'name': name, 'year': year, 'director': director, 'genres': [genre],
        'description': desc + ' ' + ('Licença aberta (Creative Commons).' if year > 1955 else PD + '.'),
        'poster': 'https://archive.org/services/img/' + ident,
        'source': 'Internet Archive' + (' · licença aberta' if year > 1955 else ' · domínio público'),
        'streams': [{'url': url, 'label': label}],
    })
    print('OK', year, name, size_mb, 'MB')
    time.sleep(0.1)

for sid, name, year, director, desc, idents in SERIES:
    eps = []
    for ident in idents:
        if ident in streams_by_ident:
            url, t, y = streams_by_ident[ident]
            eps.append({'title': f'{t} ({y})', 'url': url, 'source': 'Internet Archive · domínio público',
                        'released': f'{y}-01-01T00:00:00.000Z'})
    if eps:
        items.append({'id': sid, 'type': 'series', 'catalog': 'brazuca-series', 'name': name,
                      'year': year, 'director': director, 'genres': ['Documentário'],
                      'description': desc, 'poster': 'https://archive.org/services/img/' + idents[0],
                      'source': 'Internet Archive · domínio público', 'episodes': eps})
        print('SERIE', name, len(eps), 'episódios')

items.sort(key=lambda i: (i['catalog'], i['year'], i['name']))
with open('data.json','w',encoding='utf-8') as fh:
    json.dump({'generated': '2026-12-30', 'items': items}, fh, ensure_ascii=False, indent=1)
print('TOTAL', len(items), 'itens; pulados:', skipped)
