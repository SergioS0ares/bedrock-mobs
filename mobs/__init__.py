"""Os mobs deste repositório, na ordem do catálogo."""
from .golem_de_sucata import MOB as SUCATA
from .golem_de_fornalha import MOB as FORNALHA
from .phantom_boss import MOB as PHANTOM
from .caranguejo_bau import MOB as CARANGUEJO
from .golem_de_sino import MOB as SINO
from .verme_das_areias import MOB as VERME
from .mariposa_lanterna import MOB as MARIPOSA
from .tatu_bigorna import MOB as TATU
from .espantalho_vigia import MOB as ESPANTALHO
from .toupeira_mineira import MOB as TOUPEIRA
from .sapo_boticario import MOB as SAPO
from .cavaleiro_vazio import MOB as CAVALEIRO
from .sentinela_real import MOB as SENTINELA
from .rei_bigorna import MOB as REI
from .golenzinho_corrompido import MOB as GOLENZINHO
from .trio_parafuso import MOB as TRIO
from .golem_de_mausoleu import MOB as MAUSOLEU
from .golem_de_lapide import MOB as LAPIDE
from .golem_de_ametista import MOB as AMETISTA
from .golem_de_magma import MOB as MAGMA
from .golem_de_esponja import MOB as ESPONJA
from .golem_relojoeiro import MOB as RELOJOEIRO
from .golem_de_magnetita import MOB as MAGNETITA
from .golem_de_obsidiana import MOB as OBSIDIANA
from .baleia_das_nuvens import MOB as BALEIA
from .piglin_parrudo import MOB as PARRUDO
from .coagulo import MOB as COAGULO
from .vulto_da_sombra import MOB as VULTO
from .rainha_esmeril import MOB as RAINHA
from .marionetista import MOB as MARIONETISTA
from .wendigo import MOB as WENDIGO
from .olho_guloso import MOB as OLHO
from .zumbi_primordial import MOB as PRIMORDIAL
from .zumbi_costurado import MOB as COSTURADO
from .locomotiva import MOB as LOCOMOTIVA
from .vagao_de_passageiros import MOB as VAGAO
from .britadeira import MOB as BRITADEIRA
from .bloco_motor import MOB as MOTOR
from .feiticeiro_pillager import MOB as FEITICEIRO
from .golenzinho_de_feno import MOB as FENO
from .golem_de_bau import MOB as BAU
from .golem_de_bau_duplo import MOB as BAU_DUPLO
from .leao_da_montanha import MOB as LEAO
from .besouro_assassino import MOB as BESOURO
from .mercador_comprador import MOB as COMPRADOR
from .caranguejo_eremita import MOB as EREMITA
from .urgrath import MOB as URGRATH
from .coagulo_colossal import MOB as COLOSSAL
from .brutamonte_coagulado import MOB as BRUTAMONTE
from .phantom_filhote import MOB as FILHOTE

MOBS = (SUCATA, FORNALHA, PHANTOM, FILHOTE, CARANGUEJO, SINO, VERME, MARIPOSA, TATU, ESPANTALHO, TOUPEIRA, SAPO, CAVALEIRO, SENTINELA, REI, GOLENZINHO, TRIO, LAPIDE, MAUSOLEU, AMETISTA, MAGMA, ESPONJA, RELOJOEIRO, MAGNETITA, OBSIDIANA, BALEIA, PARRUDO, COAGULO, COLOSSAL, BRUTAMONTE, VULTO, RAINHA, MARIONETISTA, WENDIGO, OLHO, PRIMORDIAL, COSTURADO, LOCOMOTIVA, VAGAO, BRITADEIRA, MOTOR, FEITICEIRO, BAU, BAU_DUPLO, FENO, LEAO, BESOURO, COMPRADOR, EREMITA, URGRATH)

from . import bloco_britadeira, pulsador  # noqa: E402

BLOCOS = (bloco_britadeira, pulsador)                       # o que se põe no mundo como bloco, e não como mob
