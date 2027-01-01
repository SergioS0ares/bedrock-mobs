// O Bloco Britadeira (mobs/bloco_britadeira.py): o clique liga e desliga, e ligado ele bate uma vez por segundo.
// O estado "mobs:passo" é a memória dele, e fica salvo no mundo: 0 = repouso, ímpar = batendo (com sinal de redstone), par = subindo.
import { system } from "@minecraft/server";

const PASSO = "mobs:passo";
const PASSOS = 8;

const passoDe = (bloco) => bloco.permutation.getState(PASSO);
const trocar = (bloco, passo) => bloco.setPermutation(bloco.permutation.withState(PASSO, passo));

system.beforeEvents.startup.subscribe(({ blockComponentRegistry }) => {
  blockComponentRegistry.registerCustomComponent("mobs:pulsar", {
    onPlayerInteract({ block, dimension, player }) {
      if (player?.isSneaking) return; // agachado, é para encostar outro bloco nele
      const ligar = passoDe(block) === 0;
      trocar(block, ligar ? PASSOS : 0); // começa com a ponta em cima: a primeira batida já sai inteira
      dimension.playSound("random.click", block.center(), { volume: 0.5, pitch: ligar ? 0.7 : 0.5 });
    },
    onTick({ block, dimension }) {
      const passo = passoDe(block);
      if (passo === 0) return;
      const novo = (passo % PASSOS) + 1;
      trocar(block, novo);
      if (novo % 2 === 0) return;
      const meio = block.center();
      dimension.playSound("tile.piston.out", meio, { volume: 0.25, pitch: 1.3 });
      dimension.spawnParticle("minecraft:basic_smoke_particle", { x: meio.x, y: meio.y + 0.6, z: meio.z });
    },
  });
});
