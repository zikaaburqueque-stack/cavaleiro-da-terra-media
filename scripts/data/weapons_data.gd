extends RefCounted
## Dados das quatro categorias de arma (separados da lógica).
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
			"atk2": {"frames": [3, 5], "box": [22, -20, 38, 46], "dano": 30, "kb": [190, -120], "atordoa": 0.5, "avanco": 70, "fx": "slash_espadao_v", "fx_pos": [4, -40], "som": "espadao_heavy", "combo": "", "combo_de": 99, "cancelavel": 7},
			"air": {"frames": [2, 4], "box": [10, -6, 30, 22], "dano": 24, "kb": [120, 60], "atordoa": 0.4, "som": "espadao_heavy"},
			"pouso": {"box": [0, -8, 64, 18], "dano": 26, "kb": [180, -150], "atordoa": 0.5, "som": "espadao_slam"},
			"charge_rel": {"frames": [2, 4], "box": [28, -18, 50, 36], "dano": 30, "dano_max": 58, "kb": [260, -160], "atordoa": 0.7, "avanco": 90, "fx": "slash_espadao_up", "fx_pos": [6, -42], "som": "espadao_heavy", "cancelavel": 6},
		},
		"habilidades": [
			{"id": "sismico", "nome": "Impacto Sísmico", "desc": "Salta e crava a lâmina no chão, lançando ondas de pedra para os dois lados.", "icone": "ui/ability_sismico", "recarga": 6.0, "nivel": 1, "anim": "ab1", "dano": 32},
			{"id": "devastador", "nome": "Corte Devastador", "desc": "Investida com um corte giratório imparável que atravessa a guarda inimiga.", "icone": "ui/ability_devastador", "recarga": 10.0, "nivel": 2, "anim": "ab2", "dano": 62},
		],
		"melhorias": [
			{"nivel": 2, "custo": 60, "desc": "+20% de dano e libera o Corte Devastador."},
			{"nivel": 3, "custo": 150, "desc": "+45% de dano, carga mais rápida e ondas sísmicas maiores."},
		],
	},
	"orbe": {
		"nome": "Orbe Arcano",
		"descricao": "Um orbe rúnico flutuante que dispara magia. Controla a distância e marca inimigos.",
		"forca": "Ataques à distância, explosões em área.",
		"fraqueza": "Gasta energia arcana; fraco de perto.",
		"sheet": "characters/knight_orbe",
		"icone": "ui/weapon_orbe",
		"recurso": "Energia arcana",
		"ataques": {
			"atk1": {"disparo": 1, "custo": 9, "dano": 11, "velocidade": 330, "som": "orb_cast", "combo": "atk2", "combo_de": 2, "cancelavel": 3},
			"atk2": {"disparo": 1, "custo": 9, "dano": 11, "velocidade": 330, "angulo": -8, "som": "orb_cast", "combo": "atk1", "combo_de": 2, "cancelavel": 3},
			"air": {"disparo": 1, "custo": 9, "dano": 11, "velocidade": 330, "angulo": 35, "som": "orb_cast"},
			"charge_rel": {"disparo": 1, "custo": 28, "dano": 40, "raio": 44, "velocidade": 210, "som": "orb_cast"},
		},
		"habilidades": [
			{"id": "pulso", "nome": "Pulso Arcano", "desc": "Uma onda de energia ao redor do cavaleiro que empurra inimigos e desfaz projéteis.", "icone": "ui/ability_pulso", "recarga": 6.0, "nivel": 1, "anim": "ab1", "dano": 16},
			{"id": "chuva", "nome": "Chuva de Runas", "desc": "Invoca cinco runas que perseguem os inimigos mais próximos.", "icone": "ui/ability_chuva", "recarga": 10.0, "nivel": 2, "anim": "ab2", "dano": 13},
		],
		"melhorias": [
			{"nivel": 2, "custo": 60, "desc": "+20% de dano mágico, mais energia e libera a Chuva de Runas."},
			{"nivel": 3, "custo": 150, "desc": "+45% de dano; os dardos atravessam um inimigo e a energia volta mais rápido."},
		],
	},
	"adaga": {
		"nome": "Adaga",
		"descricao": "Lâmina curta para combate veloz. Sequências rápidas e golpes oportunos após a esquiva.",
		"forca": "Muito rápida; crítico logo após esquivar.",
		"fraqueza": "Alcance curto e pouco dano por golpe.",
		"sheet": "characters/knight_adaga",
		"icone": "ui/weapon_adaga",
		"recurso": "",
		"ataques": {
			"atk1": {"frames": [1, 2], "box": [15, -16, 22, 16], "dano": 8, "kb": [60, -20], "atordoa": 0.15, "avanco": 30, "fx": "thrust_adaga", "fx_pos": [4, -22], "som": "adaga_stab", "combo": "atk2", "combo_de": 2, "cancelavel": 3},
			"atk2": {"frames": [1, 2], "box": [14, -18, 24, 22], "dano": 8, "kb": [60, -20], "atordoa": 0.15, "avanco": 30, "fx": "slash_adaga", "fx_pos": [2, -36], "som": "adaga_swing", "combo": "atk3", "combo_de": 2, "cancelavel": 3},
			"atk3": {"frames": [1, 2], "box": [16, -12, 26, 18], "dano": 9, "kb": [70, -20], "atordoa": 0.15, "avanco": 36, "fx": "slash_adaga", "fx_pos": [4, -30], "som": "adaga_swing", "combo": "atk4", "combo_de": 2, "cancelavel": 3},
			"atk4": {"frames": [1, 3], "box": [10, -26, 24, 34], "dano": 13, "kb": [90, -230], "atordoa": 0.35, "avanco": 20, "fx": "slash_adaga_up", "fx_pos": [0, -48], "som": "adaga_swing", "combo": "", "combo_de": 99, "cancelavel": 5},
			"air": {"frames": [1, 2], "box": [14, -14, 26, 24], "dano": 9, "kb": [60, -40], "atordoa": 0.15, "fx": "slash_adaga", "fx_pos": [2, -34], "som": "adaga_swing", "combo": "air", "combo_de": 3, "cancelavel": 3},
			"thrust": {"frames": [2, 3], "box": [22, -16, 36, 12], "dano": 15, "kb": [160, -40], "atordoa": 0.3, "avanco": 140, "fx": "thrust_adaga", "fx_pos": [8, -22], "som": "adaga_stab", "cancelavel": 5},
		},
		"habilidades": [
			{"id": "investida", "nome": "Investida Precisa", "desc": "Atravessa os inimigos em um avanço invulnerável, cortando quem estiver no caminho.", "icone": "ui/ability_investida", "recarga": 5.0, "nivel": 1, "anim": "ab1", "dano": 18},
			{"id": "tempestade", "nome": "Tempestade de Lâminas", "desc": "Uma sequência de oito cortes velozes à frente.", "icone": "ui/ability_tempestade", "recarga": 9.0, "nivel": 2, "anim": "ab2", "dano": 6},
		],
		"melhorias": [
			{"nivel": 2, "custo": 60, "desc": "+20% de dano e libera a Tempestade de Lâminas."},
			{"nivel": 3, "custo": 150, "desc": "+45% de dano e a janela do Golpe Oportuno fica maior."},
		],
	},
	"escudo": {
		"nome": "Escudo",
		"descricao": "Defesa e contra-ataque. Bloqueia de frente, apara no tempo certo e empurra inimigos.",
		"forca": "Bloqueio, aparo que atordoa e devolve flechas.",
		"fraqueza": "Pouco dano direto; exige ler o tempo dos ataques.",
		"sheet": "characters/knight_escudo",
		"icone": "ui/weapon_escudo",
		"recurso": "Guarda",
		"ataques": {
			"atk1": {"frames": [1, 2], "box": [14, -16, 20, 30], "dano": 10, "kb": [230, -60], "atordoa": 0.45, "avanco": 50, "fx": "bash", "fx_pos": [8, -40], "som": "shield_bash", "combo": "atk2", "combo_de": 3, "cancelavel": 4},
			"atk2": {"frames": [1, 3], "box": [12, -26, 22, 34], "dano": 12, "kb": [140, -260], "atordoa": 0.5, "avanco": 30, "fx": "bash", "fx_pos": [6, -50], "som": "shield_bash", "combo": "", "combo_de": 99, "cancelavel": 5},
			"air": {"frames": [1, 3], "box": [6, -4, 22, 16], "dano": 12, "kb": [120, 80], "atordoa": 0.4, "som": "shield_bash"},
			"pouso": {"box": [0, -8, 56, 18], "dano": 18, "kb": [200, -160], "atordoa": 0.6, "som": "shockwave"},
			"counter": {"frames": [1, 3], "box": [18, -16, 30, 32], "dano": 40, "kb": [320, -180], "atordoa": 1.0, "avanco": 110, "fx": "bash", "fx_pos": [12, -40], "som": "hit_crit", "cancelavel": 5},
		},
		"habilidades": [
			{"id": "carga", "nome": "Investida de Escudo", "desc": "Avança protegido pelo escudo, empurrando e derrubando tudo pela frente.", "icone": "ui/ability_carga", "recarga": 5.0, "nivel": 1, "anim": "ab1", "dano": 20},
			{"id": "onda", "nome": "Onda de Choque", "desc": "Bate o escudo no chão e solta ondas que repelem inimigos dos dois lados.", "icone": "ui/ability_onda", "recarga": 9.0, "nivel": 2, "anim": "ab2", "dano": 24},
		],
		"melhorias": [
			{"nivel": 2, "custo": 60, "desc": "+20% de dano, guarda maior e libera a Onda de Choque."},
			{"nivel": 3, "custo": 150, "desc": "+45% de dano e a janela de aparo fica maior."},
		],
	},
}

const LEVEL_MULT := [1.0, 1.0, 1.2, 1.45]
