# Mobs 3D para Minecraft Bedrock

Quarenta e três mobs com modelo, pintura e animações, feitos em código e gerados no formato do jogo. O que cada um **faz no mundo** (atacar, consertar, carregar itens) ainda não está programado: o addon daqui é só para ver o corpo e os movimentos. A exceção é o Golem de Magnetita (veja abaixo).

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
| **Trio Parafuso** | Porca, Parafuso e Arruela, os ajudantes do Rei Bigorna. Sozinhos fogem de você; juntos, se encaixam e viram um golem grande. | montar (pepita de ferro), rodopio (machado de ferro), separar (pepita de ouro), rolar (bola de slime) |
| **Golem de Lápide** | Pequeno e fixo no lugar: nasce onde você morreu, com seus itens enterrados na frente. Desenterra para o dono, e dá pazada em quem mexer. | emergir (osso), devolver (baú), proteger (escudo), descansar (areia das almas) |
| **Golem de Mausoléu** | Um cofre que anda: tranca seus itens na cela do peito, vai atrás de você e só abre para o dono. | emergir (osso), devolver (baú), proteger (escudo), descansar (areia das almas) |
| **Golem de Ametista** | Canta uma nota diferente para cada minério escondido por perto, e os cristais ficam da cor dele. Os das costas dá para colher. | nota do ouro (barra de ouro), do diamante (diamante), da esmeralda (esmeralda), afinar (fragmento de ametista) |
| **Golem de Magma** | Anda por cima da lava e deixa um caminho de pedra atrás. Na água vira obsidiana e trava, até alguém quebrar a casca. | trilha (pedregulho), erupção (creme de magma), esfriar (balde de água), esquentar (balde de lava) |
| **Golem de Esponja** | Bebe a água da caverna alagada, fica enorme e pesado, e depois se torce e espreme tudo onde você mandar. | beber (balde de água), esguichar (fragmento de prismarinho), espremer (balde) |
| **Golem Relojoeiro** | Perto dele a plantação e a fornalha andam mais rápido. Com o tempo o cobre verdeja e ele trava, até alguém passar cera. | acelerar (relógio), dar corda (barra de cobre), oxidar (balde de água), encerar (favo de mel) |
| **Golem de Magnetita** | Estátua pomposa que mantém a chunk carregada, segura o item que você der e troca de pose. | entregar ou pegar o item (qualquer item), carregar a chunk (bússola), trocar de pose (agachado) |
| **Golem de Obsidiana** | Chefe que carrega um portal do Nether nas costas. Joga blocos, faz espinhos saírem do chão, e quando ajoelha saem monstros do portal. | arremessar (obsidiana), esmagar (obsidiana chorona), abrir o portal (isqueiro), morte (rosa do wither) |
| **Baleia das Nuvens** | Voa devagar com um jardim nas costas, e leva dois no banco. Canta, solta arco-íris, chove na plantação e desce para você subir. | cantar (chifre de cabra), chover na plantação (balde de água), soltar um arco-íris (frasco de vidro), descer para você subir (sela) |
| **Piglin Parrudo** | O valentão dos piglins. Bate nos próprios companheiros e finca o marco no chão que diz que é dele. | cascudo (barra de ouro), barrigada (couro), fincar o marco do território (fungo carmesim), tacada com o tronco (machado de ouro) |
| **Coágulo** | Uma bola de carne que flutua na altura da cabeça, pingando sangue. Não chega perto: cospe um coágulo escuro de longe. | pulsar (bife cru), pingar (pó de redstone), cuspir de longe (carne podre), morte (rosa do wither) |
| **Vulto da Sombra** | Um vulto transparente que fica parado na sombra, encarando você. Quando ele sorri e aponta, a lua de sangue vai começar. | encarar (olho de Ender), espiar de lado (luneta), apontar para você (flecha), sorrir (abóbora entalhada), sumir na sombra (bolsa de tinta) |
| **Rainha Esmeril** | A rainha do Rei Bigorna. A saia é uma pedra de amolar que não para de girar. Na luta, ela arranca os encantamentos da sua arma e usa contra você. | amolar as lâminas (rebolo), arrancar o encantamento (livro encantado), lançar o feitiço roubado (lápis-lazúli), rodopio (tesoura), morte (rosa do wither) |
| **Marionetista** | Chefe que flutua no alto e move duas armaduras vazias por fios. Corte os fios para derrubar cada uma, e depois ele. | golpe (espada de ferro), cortar os fios de uma armadura (tesoura), cortar os últimos fios (sílex), erguer as armaduras de novo (linha), morte (rosa do wither) |
| **Wendigo** | O chefe da Lua de Sangue: alguma coisa magra e enorme vestida de alce. Anda em pé, e de quatro passa por um alce doente até chegar perto. | ficar de pé (osso), investida de quatro (couro), bramido (chifre de cabra), garrada (sílex), morte (rosa do wither) |
| **Olho Guloso** | Uma bola de couro em chamas com um olho só, que voa atrás de você. A pupila é uma boca: ele chupa o seu XP, e o papo das costas estufa e acende de verde quando enche. | sugar o XP (frasco de experiência), engolir (pó de pedra luminosa), fechar a pálpebra (couro), morte (rosa do wither) |
| **Zumbi Primordial** | O primeiro zumbi, um antigo da cidade antiga tomado pelo sculk. Sai do chão, escuta, morde, e abre as costelas para soltar o grito das almas. | sair do chão (sculk), morder (carne podre), escutar (sensor de vibrações), grito das almas (fragmento de eco), morte (rosa do wither) |
| **Locomotiva** | Maria-fumaça de bitola estreita que puxa o Vagão de Passageiros. Leva o maquinista na cabine, apita, e bufa fumaça quando anda. | apitar (chifre de cabra), pôr carvão na fornalha (carvão), dar a partida (trilho), frear (alavanca) |
| **Vagão de Passageiros** | Carro aberto do trenzinho, com dois bancos de madeira para dois passageiros e um lampião em cada ponta. Engata atrás da Locomotiva. | abrir a porta para embarcar (porta de ferro), acender os lampiões (lampião), sacolejar no trilho (trilho), engatar (barra de ferro) |
| **Britadeira** | Ferramenta feita de um bloco motor, um pistão e barras de ferro: quebra os blocos em 3x3. Aqui ela fica em pé, de vitrine. | ligar (pó de redstone), quebrar em 3x3 (picareta de ferro), superaquecer (pó de chamas), desligar (alavanca) |
| **Bloco Motor** | O motor da britadeira: um bloco de ferro e latão que não sai do lugar. Ligado na alavanca, gira o volante e solta um pulso de redstone por segundo. | ligar o motor (alavanca), soltar um pulso de redstone (pó de redstone), engasgar (carvão), desligar o motor (barra de ferro) |
| **Feiticeiro Pillager** | O feiticeiro dos pillagers: veste o couro de um devastador e transforma os colegas em devastadores. Quando bebe a poção, as runas do couro e os olhos dele acendem. | transformar em devastador (totem da imortalidade), rugido da fera (chifre de cabra), cajadada (graveto), beber a poção (frasco de vidro) |
| **Golem de Baú** | Um baú com pernas que segue você carregando os seus itens. Mande sentar e ele fica quietinho no chão, esperando. | sentar e ficar quietinho (graveto), levantar para seguir você (laço), abrir a tampa (baú), guardar um item (funil) |
| **Leão da Montanha** | Puma que caça sozinho: se abaixa, espreita a presa e dá o bote com as garras de fora. | espreitar a presa (coelho cru), dar o bote (couro), rosnar (osso), patada (sílex) |
| **Besouro Assassino** | Caça nos túneis fundos fingindo que é uma pedra. Quando o mineiro chega perto, a pedra abre as mandíbulas. | tesourada das mandíbulas (tesoura), abrir as asas e zumbir (membrana de fantasma), fingir de pedra (ardosiabissal), cavar a rocha (pá de ferro) |
| **Comprador Viajante** | Um mercador que não vende: ele compra. Avalia o que você traz, pesa na balança e paga em esmeraldas. | avaliar a mercadoria (luneta), pesar na balança (ferro bruto), pagar em esmeraldas (esmeralda), recusar a oferta (carne podre) |
| **Caranguejo-Eremita** | Mora na casa que achar: uma concha de náutilo ou um capacete velho. Dê um balde, e ele entrega o que tem nas costas e se enterra na areia. | trocar a concha pelo capacete (capacete de ferro), dar o balde: ele entrega a concha e se enterra (balde), dar o balde: ele entrega o capacete e se enterra (balde de água), sair da areia (concha de náutilo), entrar na concha (graveto) |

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
![Trio Parafuso](docs/imagens/trio_parafuso.png)
![Golem de Lápide](docs/imagens/golem_de_lapide.png)
![Golem de Mausoléu](docs/imagens/golem_de_mausoleu.png)
![Golem de Ametista](docs/imagens/golem_de_ametista.png)
![Golem de Magma](docs/imagens/golem_de_magma.png)
![Golem de Esponja](docs/imagens/golem_de_esponja.png)
![Golem Relojoeiro](docs/imagens/golem_relojoeiro.png)
![Golem de Magnetita](docs/imagens/golem_de_magnetita.png)
![Golem de Obsidiana](docs/imagens/golem_de_obsidiana.png)
![Baleia das Nuvens](docs/imagens/baleia_das_nuvens.png)
![Piglin Parrudo](docs/imagens/piglin_parrudo.png)
![Coágulo](docs/imagens/coagulo.png)
![Vulto da Sombra](docs/imagens/vulto_da_sombra.png)
![Rainha Esmeril](docs/imagens/rainha_esmeril.png)
![Marionetista](docs/imagens/marionetista.png)
![Wendigo](docs/imagens/wendigo.png)
![Olho Guloso](docs/imagens/olho_guloso.png)
![Zumbi Primordial](docs/imagens/zumbi_primordial.png)
![Locomotiva](docs/imagens/locomotiva.png)
![Vagão de Passageiros](docs/imagens/vagao_de_passageiros.png)
![Britadeira](docs/imagens/britadeira.png)
![Bloco Motor](docs/imagens/bloco_motor.png)
![Feiticeiro Pillager](docs/imagens/feiticeiro_pillager.png)
![Golem de Baú](docs/imagens/golem_de_bau.png)
![Leão da Montanha](docs/imagens/leao_da_montanha.png)
![Besouro Assassino](docs/imagens/besouro_assassino.png)
![Comprador Viajante](docs/imagens/mercador_comprador.png)
![Caranguejo-Eremita](docs/imagens/caranguejo_eremita.png)

## Ver no jogo

1. Dê dois cliques em `Mobs.mcaddon` e ative os dois packs em um mundo criativo.
2. Procure os ovos pelo nome do mob.
3. Segure o item da ação e toque no mob. Sem item, ele anda, voa e olha para você.

### O Golem de Magnetita já funciona

Ele faz o que promete só com o `BP/entities/golem_de_magnetita.json`, sem script. Falta testar no jogo.

- **Item:** toque com o item na mão para ele segurar, e de mão vazia para pegar de volta (`minecraft:interact` com `give_item` e `take_item`, e um inventário de um espaço, como o Allay).
- **Pose:** agache e toque para passar para a próxima. São oito.
- **Chunk:** `minecraft:tick_world`, com `radius` 2, mantém carregadas as chunks em volta. Cada um deles pesa no mundo o tempo todo: no seu mod, faça a receita ser cara ou limite quantos cada jogador pode ter.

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
- **Corpo simples de longe.** A mais de 24 blocos (16 no Golenzinho, 40 nos chefes e nos maiores, como a Baleia) o jogo troca por um modelo com menos peças e o mesmo contorno.
- **Material opaco e de um lado só.** O transparente, que é mais caro, fica só nas peças que têm furo na pintura, como a pele das asas do Phantom Boss, o gelo da fornalha, o Vulto da Sombra, a chama do Olho Guloso e os trapos do Wendigo.
- **Pinturas pequenas**, de 128x128 a 256x256 (a do Golem de Obsidiana é 128x512, com a mesma área), e uma só quando dois estados são iguais.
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
| Trio Parafuso | 336 | 298 | 256 |
| Golem de Lápide | 252 | 230 | 121 |
| Golem de Mausoléu | 330 | 298 | 204 |
| Golem de Ametista | 384 | 346 | 284 |
| Golem de Magma | 246 | 222 | 180 |
| Golem de Esponja | 264 | 246 | 168 |
| Golem Relojoeiro | 366 | 345 | 283 |
| Golem de Magnetita | 378 | 345 | 230 |
| Golem de Obsidiana | 396 | 369 | 288 |
| Baleia das Nuvens | 558 | 409 | 327 |
| Piglin Parrudo | 330 | 304 | 263 |
| Coágulo | 288 | 249 | 188 |
| Vulto da Sombra | 168 | 103 | 91 |
| Rainha Esmeril | 600 | 456 | 344 |
| Marionetista | 636 | 563 | 354 |
| Wendigo | 546 | 460 | 318 |
| Olho Guloso | 372 | 227 | 213 |
| Zumbi Primordial | 438 | 334 | 282 |
| Locomotiva | 612 | 419 | 293 |
| Vagão de Passageiros | 444 | 309 | 218 |
| Britadeira | 378 | 307 | 221 |
| Bloco Motor | 288 | 226 | 158 |
| Feiticeiro Pillager | 372 | 337 | 301 |
| Golem de Baú | 216 | 196 | 132 |
| Leão da Montanha | 312 | 301 | 215 |
| Besouro Assassino | 468 | 382 | 290 |
| Comprador Viajante | 468 | 388 | 301 |
| Caranguejo-Eremita | 348 | 332 | 270 |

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

- **Golem de Colmeia:** as abelhas moram dentro dele. Poliniza a horta, dá mel para quem chega com calma, e solta o enxame em quem bate.
- **Golem de Estante:** o corpo é cheio de livros. Guarda seus encantamentos e troca um livro por outro na hora que você precisar.
- **Golem de Trilhos:** assenta trilho enquanto anda e puxa os carrinhos de mina atrás dele, como uma locomotiva.
- **Golem de Abóbora:** só acorda à noite. Troca de cara conforme o humor, e os monstros têm medo da cara errada.

## Outras ideias

- **Besouro-Jardineiro:** tem um canteiro nas costas. Colhe o que está maduro, replanta e joga farinha de osso no que falta crescer.
- **Coruja de Livros:** as asas são páginas. Pousa na mesa de encantamento e deixa você ver os três encantamentos antes de gastar o nível.
- **Espelho Vivo:** copia a armadura e a arma de quem olha para ele. Para ganhar, é preciso tirar o próprio equipamento.
- **Leviatã de Magma:** chefe do Nether que nada na lava e levanta ondas. Só dá para acertar quando a carapaça esfria e racha.
- **Gaiola de Costelas:** monstro da Lua de Sangue. Uma caixa de costelas que anda nas próprias pontas e se fecha para prender quem está perto.
- **Urubu Catador:** aparece no fim da Lua de Sangue, cata os ossos que sobraram e troca o que juntou com você.
- **Piglin Capacho:** o pequeno que carrega o ouro da tribo. Se você derruba a carga, ele larga tudo e foge.
- **Piglin Mandachuva:** chefe da tribo, carregado numa liteira pelos Capachos. Quando eles fogem, ele cai e luta em pé.
- **Cavalo Primordial:** o cavalo que o sculk pegou primeiro. Dá para montar, e ele escuta os monstros de longe.
- **Berço Primordial:** a planta de sculk onde os zumbis nascem. Presa no chão, bate com as raízes em quem chega perto.
- **Rei Morsa:** chefe do gelo. Racha o chão com as presas e se joga de barriga para fazer onda.
- **Capitão Polvo:** mora no navio afundado, com uma coisa do navio em cada tentáculo. Cada objeto derrubado é um ataque a menos.
- **Capivara-Balsa:** atravessa o rio com você e um amigo nas costas, e os outros bichos pegam carona.
- **Andorinha-Bússola:** pousa no ombro e aponta o bico para a sua cama ou para onde você morreu.
- **Cacto Pugilista:** parece um cacto qualquer, até um monstro chegar perto. Aí ele levanta a guarda e sai no soco.
- **Carpa de Papel:** nada no ar quando chove. Quem vai atrás dela chega a um tesouro.
- **Curupira e o Queixada:** protege a mata montado num porco-do-mato. Quem derruba árvore demais se perde, e quem replanta ganha presente.
- **Lagarta-Ônibus:** leva você e mais três, um em cada gomo. Devagar, mas sobe parede de caverna.
