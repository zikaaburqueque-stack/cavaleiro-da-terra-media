extends RefCounted
## Dados do Espadão — a única arma do jogo. Separados da lógica (scripts/weapons/espadao.gd).
## O Espadão tem 10 níveis; cada nível libera um ataque novo (pedido do Léo, 16/12/2026).
## Caixas de acerto: [centro_x, centro_y, largura, altura] relativas aos pés do slime,
## olhando para a direita. "frames": quadros-chave da animação em que o golpe acerta.

const WEAPONS := {
	"espadao": {
		"nome": "Espadão",
		"descricao": "Lâmina de duas mãos que o slime segura com o próprio corpo. Golpes pesados e de grande alcance.",
		"forca": "Dano alto, alcance longo, atordoa.",
		"fraqueza": "Recuperação lenta entre golpes.",
		"sheet": "characters/knight_espadao",
		"icone": "ui/weapon_espadao",
		"recurso": "",
		"ataques": {
			# Nv1 — Corte Leve (no Nv3 vira o começo do Combo Triplo)
			"atk1": {"frames": [3, 4], "box": [30, -18, 52, 38], "dano": 16, "kb": [130, -60], "atordoa": 0.3, "avanco": 45, "fx": "slash_espadao", "fx_pos": [22, -16], "som": "espadao_swing", "combo": "atk2", "combo_de": 4, "cancelavel": 5},
			"atk2": {"frames": [2, 3], "box": [28, -24, 50, 46], "dano": 20, "kb": [150, -140], "atordoa": 0.35, "avanco": 50, "fx": "slash_espadao_up", "fx_pos": [20, -18], "som": "espadao_swing", "combo": "atk3", "combo_de": 4, "cancelavel": 5},
			"atk3": {"frames": [3, 4], "box": [34, -18, 60, 42], "dano": 32, "kb": [230, -150], "atordoa": 0.6, "avanco": 75, "fx": "slash_espadao_v", "fx_pos": [26, -4], "som": "espadao_heavy", "combo": "", "combo_de": 99, "cancelavel": 6, "finalizador": "charge_rel", "combo_de_final": 5},
			# Nv2 — Golpe Pesado (toque no botão secundário)
			"heavy": {"frames": [4, 5], "box": [34, -16, 58, 40], "dano": 38, "kb": [230, -150], "atordoa": 0.8, "avanco": 55, "fx": "slash_espadao_v", "fx_pos": [26, -4], "som": "espadao_heavy", "cancelavel": 7, "pancada": true},
			# Nv4 — Contra-Golpe (atacar logo depois de esquivar)
			"counter": {"frames": [1, 3], "box": [40, -14, 70, 26], "dano": 42, "kb": [220, -90], "atordoa": 0.9, "avanco": 230, "fx": "thrust_slime", "fx_pos": [46, -10], "som": "espadao_heavy", "cancelavel": 4},
			# Nv8 — Corte Ascendente (cima + atacar): joga o inimigo para o alto
			"uppercut": {"frames": [2, 3], "box": [28, -36, 46, 64], "dano": 34, "kb": [70, -400], "atordoa": 1.0, "avanco": 35, "fx": "slash_espadao_up", "fx_pos": [18, -22], "som": "espadao_heavy", "cancelavel": 5},
			# Nv5 — Ataque Carregado (segure o botão secundário e solte)
			"charge_rel": {"frames": [1, 3], "box": [38, -20, 70, 44], "dano": 30, "dano_max": 64, "kb": [280, -170], "atordoa": 0.7, "avanco": 100, "fx": "slash_espadao", "fx_pos": [24, -16], "som": "espadao_heavy", "cancelavel": 5},
		},
		"habilidades": [
			{"id": "sismico", "nome": "Impacto no Chão", "desc": "Pula e crava o espadão no chão, soltando ondas de pedra para os dois lados.", "icone": "ui/ability_sismico", "recarga": 6.0, "nivel": 6, "anim": "ab1", "dano": 34},
			{"id": "devastador", "nome": "Investida Gelatinosa", "desc": "O slime se estica para a frente e atravessa os inimigos cortando. Não pode ser interrompida.", "icone": "ui/ability_devastador", "recarga": 8.0, "nivel": 7, "anim": "ab2", "dano": 60},
			{"id": "giratoria", "nome": "Redemoinho", "desc": "Gira três vezes com o espadão cortando tudo em volta. Dá para andar girando; puxa os inimigos e o último giro os arremessa.", "icone": "ui/ability_giratoria", "recarga": 9.0, "nivel": 9, "anim": "ab3", "dano": 14},
			{"id": "furia", "nome": "Lâmina Colossal", "desc": "O espadão cresce e brilha; um corte gigante atravessa a tela e acerta cada inimigo à vista. Invencível durante o golpe.", "icone": "ui/ability_furia", "recarga": 15.0, "nivel": 10, "anim": "ab4", "dano": 90},
		],
		# Os 10 níveis. "bonus" são as melhorias da arte de referência (passivas do espadão).
		"niveis": [
			{"nivel": 1, "nome": "Corte Leve", "tecla": "atacar", "desc": "Golpe rápido com o espadão."},
			{"nivel": 2, "nome": "Golpe Pesado", "tecla": "secundario", "desc": "Toque o botão secundário: pancada lenta e forte, com tremor."},
			{"nivel": 3, "nome": "Combo Triplo", "tecla": "atacar", "teclas": "%s três vezes", "desc": "Três cortes seguidos; o terceiro é uma pirueta por cima.", "bonus": "Gume Afiado: +15% de dano nos cortes do combo."},
			{"nivel": 4, "nome": "Contra-Golpe", "tecla": "atacar", "teclas": "%s logo depois de esquivar", "desc": "Estocada esticando o corpo, logo depois de uma esquiva.", "bonus": "Vontade Inabalável: a esquiva recarrega 20% mais rápido."},
			{"nivel": 5, "nome": "Ataque Carregado", "tecla": "secundario", "teclas": "segure %s e solte", "desc": "Quanto mais carregar, mais forte. Carga completa atordoa.", "bonus": "Lâmina Pesada: o golpe carregado fica 15% mais forte."},
			{"nivel": 6, "nome": "Impacto no Chão", "tecla": "habilidade1", "desc": "Pula e crava o espadão no chão, soltando ondas de pedra.", "bonus": "Ondas Crescentes: o carregado completo também solta ondas."},
			{"nivel": 7, "nome": "Investida Gelatinosa", "tecla": "habilidade2", "desc": "Estica o corpo e atravessa os inimigos cortando.", "bonus": "Corte Devastador: +20% de dano no Golpe Pesado."},
			{"nivel": 8, "nome": "Corte Ascendente", "tecla": "atacar", "teclas": "cima + %s", "desc": "Salta cortando para cima e joga o inimigo para o alto.", "bonus": "Força do Gigante: os golpes atordoam por mais tempo."},
			{"nivel": 9, "nome": "Redemoinho", "tecla": "habilidade3", "desc": "Gira três vezes cortando tudo em volta.", "bonus": "As ondas do Impacto no Chão vão mais longe."},
			{"nivel": 10, "nome": "Lâmina Colossal", "tecla": "habilidade4", "desc": "O espadão cresce e um corte gigante acerta a tela inteira."},
		],
	},
}

const LEVEL_MULT := [1.0, 1.0, 1.05, 1.1, 1.15, 1.2, 1.27, 1.34, 1.42, 1.5, 1.6]
