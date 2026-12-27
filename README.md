# Mobs 3D para Minecraft Bedrock

Seis mobs com modelo, pintura e animações, feitos em código e gerados no formato do jogo. O que cada um **faz no mundo** (atacar, consertar, carregar itens) ainda não está programado: o addon daqui é só para ver o corpo e os movimentos.

Para girar os modelos no navegador, abra `visualizador/index.html`.

## Os mobs

| Mob | O que ele deve fazer | Ações animadas (item que mostra no addon de teste) |
|---|---|---|
| **Golem de Sucata** | Conserta golens feridos, planta flores e cavuca a terra atrás de sucata. | cavucar (pá de ferro), plantar (papoula), consertar (barra de ferro) |
| **Golem de Fornalha** | Montaria voadora a carvão. Bola de neve apaga, e ele cai; carvão acende de novo. | abastecer (carvão), apagar (bola de neve), bufar (graveto) |
| **Phantom Boss** | Chefe voador de 13 blocos de asa a asa. O ponto fraco é o coração, dentro das costelas. | mergulho (pena), rugido (osso), rajada (graveto), agarrar (laço), morte (rosa do wither) |
| **Caranguejo-Baú** | Segue você carregando itens. Com medo, recolhe as patas e parece um baú qualquer. | abrir (barra de ouro), esconder (baú), beliscar (graveto) |
| **Golem de Sino** | Vigia da vila: toca o sino quando vem monstro e deixa os outros golens mais fortes. | tocar (sino), alerta (osso), saudar (papoula) |
| **Verme das Areias** | Chefe do deserto: sente seus passos e sai embaixo de você. Quem anda agachado não é sentido. | emergir (areia), bote (graveto), cuspir (arenito), enterrar (pá de ferro) |

![Golem de Sucata](docs/imagens/golem_de_sucata.png)
![Golem de Fornalha](docs/imagens/golem_de_fornalha.png)
![Phantom Boss](docs/imagens/phantom_boss.png)
![Caranguejo-Baú](docs/imagens/caranguejo_bau.png)
![Golem de Sino](docs/imagens/golem_de_sino.png)
![Verme das Areias](docs/imagens/verme_das_areias.png)

## Ver no jogo

1. Dê dois cliques em `Mobs.mcaddon` e ative os dois packs em um mundo criativo.
2. Procure os ovos pelo nome do mob.
3. Segure o item da ação e toque no mob. Sem item, ele anda, voa e olha para você.

## Levar um mob para o seu mod

1. Em `mobs/base.py`, troque `DONO = "mobs"` pelo começo dos ids do seu mod, e rode `python build.py`. Os ids, as propriedades e os caminhos saem todos com o seu nome.
2. Copie de `dist/RP` para o seu pack de recursos, mantendo as pastas:
   - `models/entity/<mob>.geo.json`
   - `animations/<mob>.animation.json`
   - `animation_controllers/<mob>.animation_controllers.json`
   - `render_controllers/<mob>.render_controllers.json`
   - `entity/<mob>.entity.json`
   - `textures/<dono>/<mob>*.png`
   - `particles/<dono>_fumaca.particle.json` e `textures/<dono>/fumaca.png`, só para os dois golens que soltam fumaça
3. Copie `dist/BP/entities/<mob>.json` para o seu pack de comportamento.
4. Junte ao seu `.lang` as linhas do mob que estão em `dist/RP/texts/pt_BR.lang`.
5. No `<mob>.json`, troque o `minecraft:interact` (que só serve para o teste) pelo comportamento de verdade.

Para tocar uma ação pelo seu script: `entidade.triggerEvent("mobs:faz_cavucar")`. O mob para, faz o movimento e volta a andar sozinho.

O material `entity_emissive_alpha` faz os olhos e o fogo brilharem no escuro. As partes que brilham têm o alfa baixo na textura; se trocar de material, use as pinturas `_opaca.png`.

## Mexer no Blockbench

Abra `modelos/<mob>/<mob>.geo.json`, ponha a textura `modelos/<mob>/blockbench/*_opaca.png` e importe `<mob>.animation.json`. O que for mudado lá não volta para o código: `build.py` escreve por cima de `modelos/`. Salve a sua versão em outra pasta.

## Mexer no código

Cada mob é um arquivo em `mobs/`: os cubos, quem pinta cada um e as animações. A folha de textura é montada sozinha.

```
python ferramentas/previa.py golem_de_sucata            # a folha dele, em docs/imagens
python ferramentas/previa.py golem_de_sucata:cavucar    # seis instantes da ação, em previa/
python ferramentas/testes.py                            # os testes
python build.py                                         # modelos/, visualizador/ e Mobs.mcaddon
```

Para um mob novo, copie o arquivo do mais parecido e acrescente em `mobs/__init__.py`. Precisa de Python com `pillow`, `numpy` e `pytest`.

## Ideias para os próximos

- **Mariposa-Lanterna:** voa em volta de você à noite e ilumina o caminho. A luz fica vermelha quando um monstro chega perto.
- **Tatu-Bigorna:** domesticado com minério, conserta sua armadura e suas ferramentas aos poucos. Com medo, vira uma bola de ferro que rola em cima dos inimigos.
- **Espantalho Vigia:** de dia afasta quem pisa na plantação. De noite sai da estaca e corre atrás dos zumbis.
- **Toupeira Mineira:** você mostra um minério e ela cava até achar um igual. Volta com ele na boca e deixa o túnel aberto.
- **Sapo-Boticário:** engole ingredientes e cospe uma poção pronta. A cor das costas mostra qual está fazendo.
- **Cavaleiro Vazio:** uma armadura sem ninguém dentro. Perde as peças quando apanha, e quem pega uma pode vestir.
- **Tartaruga-Ilha:** chefe calmo do oceano, com árvores no casco. Dá para morar em cima, e ela só briga se quebrarem a ilha.
- **Rei Bigorna:** o chefe dos golens de sucata. Junta o ferro que está no chão e cresce durante a luta. O ímã puxa quem usa armadura de ferro.
