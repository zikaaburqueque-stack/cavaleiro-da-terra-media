extends RefCounted
## Itens da Loja do Mercador (nos estandartes). Moedas são ilimitadas, então os preços são só referência.

const ARMORS := [
	{"id": "ferro", "nome": "Armadura de Ferro", "desc": "A armadura da Ordem do Sol Partido. Sem proteção extra.", "defesa": 0.0, "preco": 0, "sheet": ""},
	{"id": "bronze", "nome": "Armadura do Sol Nascente", "desc": "Placas de bronze polido e capa azul. Reduz 10% do dano recebido.", "defesa": 0.10, "preco": 120, "sheet": "_bronze"},
	{"id": "negra", "nome": "Armadura de Aço Negro", "desc": "Forjada nas Minas antes da corrupção. Reduz 18% do dano recebido.", "defesa": 0.18, "preco": 220, "sheet": "_negra"},
	{"id": "real", "nome": "Armadura Real de Valdora", "desc": "Usada pela guarda do rei. Reduz 28% do dano recebido.", "defesa": 0.28, "preco": 400, "sheet": "_real"},
]

const POTIONS := [
	{"id": "frasco", "nome": "Frasco Extra", "desc": "+1 poção no cinto (máximo 6).", "preco": 80, "max": 3},
	{"id": "elixir", "nome": "Elixir Concentrado", "desc": "Cada poção cura 60 de vida em vez de 40.", "preco": 150, "max": 1},
]

const UPGRADES := [
	{"id": "vigor", "nome": "Vigor", "desc": "+20 de vida máxima.", "preco": 100, "max": 3},
	{"id": "forca", "nome": "Força", "desc": "+10% de dano com o Espadão.", "preco": 120, "max": 3},
	{"id": "agilidade", "nome": "Agilidade", "desc": "Esquiva recarrega 20% mais rápido.", "preco": 90, "max": 2},
	{"id": "foco", "nome": "Foco", "desc": "Habilidades recarregam 15% mais rápido.", "preco": 140, "max": 2},
]


static func armor(id: String) -> Dictionary:
	for a in ARMORS:
		if a.id == id:
			return a
	return ARMORS[0]
