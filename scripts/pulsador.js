// O Pulsador Britadeira (mobs/pulsador.py): de tempos em tempos sai um pulso de redstone pela frente dele.
// O clique liga e desliga; agachado, o clique muda o tempo. Os dois estados ficam salvos no mundo:
// "mobs:modo" (0 = em repouso, 1 = esperando a hora, 2 = pulsando) e "mobs:tempo" (0 a 3).
import { system } from "@minecraft/server";

const MODO = "mobs:modo";
const TEMPO = "mobs:tempo";
const REPOUSO = 0, ESPERA = 1, PULSO = 2;
const TEMPOS = [2, 4, 8, 16]; // em vezes que o bloco acorda, e ele acorda 4 vezes por segundo: 0,5, 1, 2 e 4 segundos

// quantas vezes cada um já acordou desde o último pulso. Não precisa ser salvo: quando o mundo abre, a conta só recomeça
const contas = new Map();
const chave = ({ dimension, location: { x, y, z } }) => `${dimension.id} ${x} ${y} ${z}`;
const trocar = (bloco, estado, valor) => bloco.setPermutation(bloco.permutation.withState(estado, valor));
const avisar = (jogador, qual) => jogador?.onScreenDisplay.setActionBar({ translate: `mobs.pulsador.${qual}` });

system.beforeEvents.startup.subscribe(({ blockComponentRegistry }) => {
  blockComponentRegistry.registerCustomComponent("mobs:pulsador", {
    onPlayerInteract({ block, dimension, player }) {
      const ligado = block.permutation.getState(MODO) !== REPOUSO;
      let tempo = block.permutation.getState(TEMPO);
      if (player?.isSneaking) {
        tempo = (tempo + 1) % TEMPOS.length;
        trocar(block, TEMPO, tempo);
        avisar(player, tempo);
      } else {
        trocar(block, MODO, ligado ? REPOUSO : ESPERA);
        avisar(player, ligado ? "repouso" : tempo);
      }
      contas.delete(chave(block)); // o próximo pulso sai logo, e já no tempo novo
      dimension.playSound("random.click", block.center(), { volume: 0.4, pitch: ligado ? 0.5 : 0.6 });
    },
    onTick({ block, dimension }) {
      const modo = block.permutation.getState(MODO);
      if (modo === REPOUSO) return;
      const qual = chave(block);
      const conta = contas.get(qual) ?? 0;
      contas.set(qual, (conta + 1) % TEMPOS[block.permutation.getState(TEMPO)]);
      const novo = conta === 0 ? PULSO : ESPERA;
      if (novo === modo) return;
      trocar(block, MODO, novo);
      if (novo === PULSO) dimension.playSound("tile.piston.out", block.center(), { volume: 0.15, pitch: 1.6 });
    },
  });
});
