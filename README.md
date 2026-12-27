# Mobs 3D para Minecraft Bedrock

Quinze mobs com modelo, pintura e animações, feitos em código e gerados no formato do jogo. O que cada um **faz no mundo** (atacar, consertar, carregar itens) ainda não está programado: o addon daqui é só para ver o corpo e os movimentos.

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
| **Mariposa-Lanterna** | Voa em volta de você à noite e ilumina o caminho. A luz fica vermelha quando um monstro chega perto. | iluminar (pó de pedra luminosa), avisar (osso), voar em volta (pena) |
| **Tatu-Bigorna** | Domesticado com minério, conserta sua armadura e suas ferramentas. Com medo, vira uma bola de ferro. | virar bola (escudo), martelar (barra de ferro), farejar (ferro bruto) |
| **Espantalho Vigia** | De dia afasta quem pisa na plantação. De noite sai da estaca e corre atrás dos zumbis. | ceifar (enxada de ferro), espantar (pena), fincar (trigo), acordar (tocha) |
| **Toupeira Mineira** | Você mostra um minério e ela cava até achar um igual. Volta com ele na boca. | cavar (picareta de ferro), farejar (ouro bruto), trazer o minério (ferro bruto) |
| **Sapo-Boticário** | Engole ingredientes e cospe uma poção. A cor do frasco nas costas mostra qual está fazendo. | engolir (fungo do Nether), misturar (pó de pedra luminosa), cuspir (frasco de vidro) |
| **Cavaleiro Vazio** | Uma armadura sem ninguém dentro. Perde as peças quando apanha, e quem pega uma pode vestir. | golpe (espada de ferro), guarda (escudo), desmontar (osso) |
| **Sentinela Real** | Guarda o lugar que você marcar. Fica imóvel como armadura de enfeite, até um inimigo chegar perto. | golpe (espada de ferro), guarda (escudo), desmontar (osso) |
| **Rei Bigorna** | O chefe dos golens de sucata. Junta o ferro do chão e cresce durante a luta. O ímã puxa quem usa armadura de ferro. | martelada (bigorna), ligar o ímã (magnetita), crescer (bloco de ferro), morte (rosa do wither) |
| **Golenzinho Corrompido** | Vaga no escuro da cidade antiga. Quando escuta alguém, o emissor de sculk da cabeça grita e chama o Guarda (Warden). | gritar (fragmento de eco), escutar (sensor de vibrações), dar um tapa (pedregulho) |

![Golem de Sucata](docs/imagens/golem_de_sucata.png)
![Golem de Fornalha](docs/imagens/golem_de_fornalha.png)
![Phantom Boss](docs/imagens/phantom_boss.png)
![Caranguejo-Baú](docs/imagens/caranguejo_bau.png)
![Golem de Sino](docs/imagens/golem_de_sino.png)
![Verme das Areias](docs/imagens/verme_das_areias.png)
![Mariposa-Lanterna](docs/imagens/mariposa_lanterna.png)
![Tatu-Bigorna](docs/imagens/tatu_bigorna.png)
![Espantalho Vigia](docs/imagens/espantalho_vigia.png)
![Toupeira Mineira](docs/imagens/toupeira_mineira.png)
![Sapo-Boticário](docs/imagens/sapo_boticario.png)
![Cavaleiro Vazio](docs/imagens/cavaleiro_vazio.png)
![Sentinela Real](docs/imagens/sentinela_real.png)
![Rei Bigorna](docs/imagens/rei_bigorna.png)
![Golenzinho Corrompido](docs/imagens/golenzinho_corrompido.png)

## Ver no jogo

1. Dê dois cliques em `Mobs.mcaddon` e ative os dois packs em um mundo criativo.
2. Procure os ovos pelo nome do mob.
3. Segure o item da ação e toque no mob. Sem item, ele anda, voa e olha para você.

## Levar um mob para o seu mod

1. Em `mobs/base.py`, troque `DONO = "mobs"` pelo começo dos ids do seu mod, e rode `python build.py`. Os ids, as propriedades e os caminhos saem todos com o seu nome.
2. Copie de `dist/RP` para o seu pack de recursos, mantendo as pastas:
   - `models/entity/<mob>.geo.json` e `models/entity/<mob>.longe.geo.json`
   - `animations/<mob>.animation.json`
   - `animation_controllers/<mob>.animation_controllers.json`
   - `render_controllers/<mob>.render_controllers.json`
   - `entity/<mob>.entity.json`
   - `textures/<dono>/<mob>*.png`
   - `particles/<dono>_fumaca.particle.json` e `textures/<dono>/fumaca.png`, só para os dois golens que soltam fumaça
   As linhas do mob em `textures/textures_list.json` entram na lista do seu pack.
3. Copie `dist/BP/entities/<mob>.json` para o seu pack de comportamento.
4. Junte ao seu `.lang` as linhas do mob que estão em `dist/RP/texts/pt_BR.lang`.
5. No `<mob>.json`, troque o `minecraft:interact` (que só serve para o teste) pelo comportamento de verdade.

Para tocar uma ação pelo seu script: `entidade.triggerEvent("mobs:faz_cavucar")`. O mob para, faz o movimento e volta a andar sozinho.

Os materiais `entity_emissive` fazem os olhos e o fogo brilharem no escuro. As partes que brilham têm o alfa baixo na textura; se trocar de material, use as pinturas `_opaca.png`.

## O que deixa eles leves

O corpo de cada mob já sai enxuto:

- **Face que ninguém vê não existe.** O que fica enterrado dentro de outra peça é cortado, e um teste desenha o corpo com o corte em magenta para garantir que nada aparece.
- **Corpo simples de longe.** A mais de 24 blocos (16 no Golenzinho, 40 nos chefes) o jogo troca por um modelo com menos peças e o mesmo contorno.
- **Material opaco e de um lado só.** O transparente, que é mais caro, ficou só na pele das asas do Phantom Boss e no gelo da fornalha.
- **Pinturas pequenas**, de 128x128 a 256x256, e uma só quando dois estados são iguais.
- **De longe, menos movimento:** quem está parado deixa de respirar, e a fumaça some. Quem voa procura caminho de vez em quando, e não o tempo todo.

| Mob | Faces, seis por cubo | De perto | De longe |
|---|---|---|---|
| Golem de Sucata | 420 | 366 | 179 |
| Golem de Fornalha | 498 | 408 | 265 |
| Phantom Boss | 942 | 831 | 348 |
| Caranguejo-Baú | 300 | 250 | 167 |
| Golem de Sino | 312 | 241 | 188 |
| Verme das Areias | 714 | 682 | 334 |
| Mariposa-Lanterna | 198 | 138 | 81 |
| Tatu-Bigorna | 216 | 202 | 191 |
| Espantalho Vigia | 192 | 180 | 90 |
| Toupeira Mineira | 222 | 213 | 129 |
| Sapo-Boticário | 150 | 144 | 107 |
| Cavaleiro Vazio | 312 | 288 | 224 |
| Sentinela Real | 450 | 417 | 307 |
| Rei Bigorna | 402 | 360 | 335 |
| Golenzinho Corrompido | 282 | 257 | 170 |

Ao pôr no seu mod:

- Limite quantos nascem juntos: `minecraft:density_limit` e `minecraft:herd` nas regras de spawn, e poucos por vez. O [guia de desempenho da Bedrock Wiki](https://wiki.bedrock.dev/meta/addon-performance) recomenda menos de 30 entidades carregadas.
- Tire o `minecraft:persistent` dos mobs comuns e ponha `minecraft:despawn`. No addon de teste ele fica para o mob não sumir enquanto você olha.
- Se criar um movimento para um osso que hoje não mexe, faça em `mobs/<mob>.py` e rode `python build.py`: o corte das faces escondidas depende de quais ossos se mexem.

## Mexer no Blockbench

Abra `modelos/<mob>/<mob>.geo.json`, ponha a textura `modelos/<mob>/blockbench/*_opaca.png` e importe `<mob>.animation.json`. O que for mudado lá não volta para o código: `build.py` escreve por cima de `modelos/`. Salve a sua versão em outra pasta.

## Mexer no código

Cada mob é um arquivo em `mobs/`: os cubos, quem pinta cada um e as animações. A folha de textura é montada sozinha.

```
python ferramentas/previa.py golem_de_sucata            # a folha dele, em docs/imagens
python ferramentas/previa.py golem_de_sucata:cavucar    # seis instantes da ação, em previa/
python ferramentas/testes.py                            # os testes
python ferramentas/maos.py                              # as mãos e o monte da Sentinela Real, depois de mexer no corpo dela
python build.py                                         # modelos/, visualizador/ e Mobs.mcaddon
```

Para um mob novo, copie o arquivo do mais parecido e acrescente em `mobs/__init__.py`. Precisa de Python com `pillow`, `numpy` e `pytest`.

## Ideias de golens

- **Trio Parafuso:** três golenzinhos do Rei Bigorna. Sozinhos fogem; juntos, sobem um no ombro do outro e viram um golem grande.
- **Golem de Lápide:** nasce onde você morreu, guarda seus itens no peito e fica parado esperando. Só abre para o dono.
- **Golem de Ametista:** crescem cristais nas costas, que você colhe. Ele canta uma nota diferente para cada minério que está por perto.
- **Golem de Magma:** anda por cima da lava e deixa um caminho de pedra atrás. Na água, vira obsidiana e trava até alguém quebrar a casca.
- **Golem de Redstone:** você mostra uma alavanca ou uma porta e ele aprende a ordem. Depois faz a ronda acionando tudo sozinho.
- **Golem de Esponja:** entra na caverna alagada e bebe a água toda. Fica enorme e pesado, e espreme tudo onde você mandar.
- **Golem Relojoeiro:** feito de cobre e com um relógio no peito. Perto dele a plantação e a fornalha andam mais rápido, até ele oxidar e pedir cera.
- **Golem de Obsidiana:** chefe que carrega um portal do Nether nas costas. Joga blocos, e quando ajoelha saem monstros do portal.

## Outras ideias

- **Besouro-Jardineiro:** tem um canteiro nas costas. Colhe o que está maduro, replanta e joga farinha de osso no que falta crescer.
- **Coruja de Livros:** as asas são páginas. Pousa na mesa de encantamento e deixa você ver os três encantamentos antes de gastar o nível.
- **Espelho Vivo:** copia a armadura e a arma de quem olha para ele. Para ganhar, é preciso tirar o próprio equipamento.
- **Leviatã de Magma:** chefe do Nether que nada na lava e levanta ondas. Só dá para acertar quando a carapaça esfria e racha.
