extends RefCounted
## Dados do Espadão — a única arma do jogo (decisão do Léo, 15/12/2026). Separados da lógica.
## Caixas de acerto: [centro_x, centro_y, largura, altura] relativas aos pés do cavaleiro,
## olhando para a direita. "frames": quadros da animação em que o golpe acerta.

const WEAPONS := {
	"espadao": {
		"nome": "Espadão",
		"descricao": "Lâmina de duas mãos. Golpes lentos, pesados e de grande alcance. Interrompe inimigos leves.",
		"forca": "Dano alto, alcance longo, quebra a guarda.",
		"fraqueza": "Recuperação lenta entre golpes.",
		"sheet": "characters/knight_espadao",
		"icone": "ui/weapon_espadao",
		"recurso": "",
		"ataques": {
			"atk1": {"frames": [3, 4], "box": [24, -16, 42, 34], "dano": 22, "kb": [150, -60], "atordoa": 0.35, "avanco": 50, "fx": "slash_espadao", "fx_pos": [6, -38], "som": "espadao_swing", "combo": "atk2", "combo_de": 4, "cancelavel": 6},
			"atk2": {"frames": [3, 5], "box": [22, -20, 38, 46], "dano": 30, "kb": [190, -120], "atordoa": 0.5, "avanco": 70, "fx": "slash_espadao_v", "fx_pos": [4, -40], "som": "espadao_heavy", "combo": "", "combo_de": 99, "cancelavel": 7, "finalizador": "charge_rel", "combo_de_final": 4},
			"air": {"frames": [2, 4], "box": [10, -6, 30, 22], "dano": 24, "kb": [120, 60], "atordoa": 0.4, "som": "espadao_heavy"},
			"pouso": {"box": [0, -8, 64, 18], "dano": 26, "kb": [180, -150], "atordoa": 0.5, "som": "espadao_slam"},
			"charge_rel": {"frames": [2, 4], "box": [28, -18, 50, 36], "dano": 30, "dano_max": 58, "kb": [260, -160], "atordoa": 0.7, "avanco": 90, "fx": "slash_espadao_up", "fx_pos": [6, -42], "som": "espadao_heavy", "cancelavel": 6},
		},
		"habilidades": [
			{"id": "sismico", "nome": "Impacto Sísmico", "desc": "Salta e crava a lâmina no chão, lançando ondas de pedra para os dois lados.", "icone": "ui/ability_sismico", "recarga": 6.0, "nivel": 1, "anim": "ab1", "dano": 32},
			{"id": "devastador", "nome": "Corte Devastador", "desc": "Investida com um corte imparável que atravessa a guarda inimiga.", "icone": "ui/ability_devastador", "recarga": 9.0, "nivel": 2, "anim": "ab2", "dano": 62},
			{"id": "giratoria", "nome": "Vendaval de Aço", "desc": "Gira três vezes cortando tudo em volta, dentro de um redemoinho. Dá para andar girando; puxa os inimigos e o último corte os arremessa.", "icone": "ui/ability_giratoria", "recarga": 9.0, "nivel": 3, "anim": "ab3", "dano": 12},
			{"id": "furia", "nome": "Queda do Sol", "desc": "Ergue a espada para o céu e a crava no chão: a luz explode em volta e raios de sol caem sobre cada inimigo na tela. Invencível durante o golpe.", "icone": "ui/ability_furia", "recarga": 15.0, "nivel": 4, "anim": "ab4", "dano": 85},
		],
		"melhorias": [
			{"nivel": 2, "custo": 60, "desc": "+15% de dano e libera o Corte Devastador (R)."},
			{"nivel": 3, "custo": 150, "desc": "+30% de dano, carga mais rápida, ondas sísmicas maiores e libera o Vendaval de Aço (C)."},
			{"nivel": 4, "custo": 300, "desc": "+50% de dano e libera a Queda do Sol (V)."},
		],
	},
}

const LEVEL_MULT := [1.0, 1.0, 1.15, 1.3, 1.5]
