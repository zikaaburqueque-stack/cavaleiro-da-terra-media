extends RefCounted
## Itens da Loja do Mercador (nos estandartes). Moedas são ilimitadas, então os preços são só referência.

const ARMORS := [
	{"id": "ferro", "nome": "Manto do Andarilho", "desc": "Capuz roxo e cachecol vermelho. A roupa com que Aldren começou a jornada", "defesa": 0.0, "preco": 0, "sheet": "", "passiva": "Fôlego do Viajante", "passiva_desc": "Fora de combate, recupera vida aos poucos (3 por segundo, depois de 4 s sem levar dano)."},
	{"id": "bronze", "nome": "Manto do Sol Nascente", "desc": "Capuz azul, cachecol dourado e placas de bronze", "defesa": 0.10, "preco": 120, "sheet": "_bronze", "passiva": "Luz do Amanhecer", "passiva_desc": "As habilidades (Q, R, C e V) causam 20% a mais de dano."},
	{"id": "negra", "nome": "Manto de Aço Negro", "desc": "Capuz negro, cachecol verde e placas escuras das Minas", "defesa": 0.18, "preco": 220, "sheet": "_negra", "passiva": "Espinhos Negros", "passiva_desc": "Quem te acerta de perto leva de volta metade do dano (mínimo 8)."},
	{"id": "real", "nome": "Manto Real de Valdora", "desc": "Capuz branco, cachecol azul e placas douradas da guarda do rei", "defesa": 0.28, "preco": 400, "sheet": "_real", "passiva": "Bênção Real", "passiva_desc": "+20 de vida máxima e +1 poção no cinto."},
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
