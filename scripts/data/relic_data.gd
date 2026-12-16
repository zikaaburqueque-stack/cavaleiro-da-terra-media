extends RefCounted
## Relíquias: encontradas em baús (chance) e sempre ao vencer um chefe. A relíquia que cai é
## sorteada entre as que você ainda não tem. Até 2 podem ser usadas ao mesmo tempo (troque no estandarte).

const MAX_EQUIPPED := 2

const RELICS := {
	"brasa": {"nome": "Coração de Brasa", "desc": "20% de chance de incendiar o inimigo atingido (dano extra por 2 segundos)."},
	"pena": {"nome": "Pena do Corvo", "desc": "Corre 10% mais rápido e a esquiva vai mais longe."},
	"presa": {"nome": "Presa da Fera", "desc": "Cada inimigo derrotado devolve 6 de vida."},
	"olho": {"nome": "Olho da Sentinela", "desc": "15% de chance de golpe crítico (dano x1,8)."},
	"eco": {"nome": "Runa do Eco", "desc": "As quatro habilidades recarregam 25% mais rápido."},
	"escama": {"nome": "Escama de Pedra", "desc": "Recebe 12% menos dano e fica invulnerável por mais tempo depois de ser atingido."},
	"sino": {"nome": "Sino Partido", "desc": "Ao beber uma poção, solta um toque que empurra e fere os inimigos próximos."},
	"faminta": {"nome": "Lâmina Faminta", "desc": "+30% de dano quando sua vida está abaixo de 40%."},
}
