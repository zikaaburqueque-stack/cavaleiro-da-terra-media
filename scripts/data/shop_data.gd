extends RefCounted
## Itens da Loja do Mercador (nos estandartes). Moedas são ilimitadas, então os preços são só referência.

## Espadões da loja (antes eram mantos/armaduras; os ids continuam os mesmos para não perder o salvamento).
## dano: multiplica todos os golpes. hab: multiplica as 4 habilidades. recarga: tempo de recarga das habilidades.
const ARMORS := [
	{"id": "ferro", "nome": "Espadão de Ferro", "desc": "A lâmina com que Pingo começou a jornada", "dano": 1.0, "hab": 1.0, "recarga": 1.0, "defesa": 0.0, "preco": 0, "sheet": "", "passiva": "Fôlego do Viajante", "passiva_desc": "Fora de combate, recupera vida aos poucos (3 por segundo, depois de 4 s sem levar dano)."},
	{"id": "bronze", "nome": "Espadão do Sol Nascente", "desc": "Lâmina de bronze quente que brilha como o amanhecer", "dano": 1.15, "hab": 1.25, "recarga": 0.85, "defesa": 0.0, "preco": 120, "sheet": "_bronze", "passiva": "Luz do Amanhecer", "passiva_desc": "Todos os seus golpes causam 10% a mais de dano."},
	{"id": "negra", "nome": "Espadão de Aço Negro", "desc": "Forjado nas Minas, escuro como a noite, com brilho violeta", "dano": 1.3, "hab": 1.45, "recarga": 0.75, "defesa": 0.0, "preco": 220, "sheet": "_negra", "passiva": "Espinhos Negros", "passiva_desc": "Quem te acerta de perto leva de volta metade do dano (mínimo 8)."},
	{"id": "real", "nome": "Espadão Real de Valdora", "desc": "A lâmina prateada e dourada dos reis de Valdora", "dano": 1.5, "hab": 1.7, "recarga": 0.6, "defesa": 0.0, "preco": 400, "sheet": "_real", "passiva": "Bênção Real", "passiva_desc": "+20 de vida máxima e +1 poção no cinto."},
]

const POTIONS := [
	{"id": "frasco", "nome": "Frasco Extra", "desc": "+1 poção no cinto (máximo 6).", "preco": 80, "max": 3},
	{"id": "elixir", "nome": "Elixir Concentrado", "desc": "Cada poção cura 60 de vida em vez de 40.", "preco": 150, "max": 1},
]

const UPGRADES := [
	{"id": "vigor", "nome": "Vigor", "desc": "+20 de vida máxima.", "preco": 100, "max": 3},
	{"id": "forca", "nome": "Força", "desc": "+10% de dano com o Espadão.", "preco": 120, "max": 3},
	{"id": "agilidade", "nome": "Agilidade", "desc": "Esquiva recarrega 20% mais rápido.", "preco": 90, "max": 2},
]


static func armor(id: String) -> Dictionary:
	for a in ARMORS:
		if a.id == id:
			return a
	return ARMORS[0]
