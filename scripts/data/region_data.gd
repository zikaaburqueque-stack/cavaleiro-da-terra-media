extends RefCounted
## Configuração de cada região: música, chefe, clima, iluminação e próxima região.

const REGIONS := {
	"vila": {"musica": "vila", "proxima": "floresta", "clima": "", "luz": Color(1, 1, 1),
			"chefe": {"script": "res://scripts/actors/boss_sentinel.gd", "flag": "vila_sentinela", "musica": "chefe"}},
	"floresta": {"musica": "floresta", "proxima": "minas", "clima": "folhas", "luz": Color(0.95, 1.0, 0.95),
			"chefe": {"script": "res://scripts/actors/boss_beast.gd", "flag": "floresta_fera", "musica": "chefe_fera"}},
	"minas": {"musica": "minas", "proxima": "fortaleza", "clima": "poeira", "luz": Color(0.82, 0.8, 0.92), "chefe": {}},
	"fortaleza": {"musica": "fortaleza", "proxima": "terras", "clima": "chuva", "luz": Color(0.85, 0.88, 1.0),
			"chefe": {"script": "res://scripts/actors/boss_guardian.gd", "flag": "fortaleza_guardiao", "musica": "chefe_guardiao"}},
	"terras": {"musica": "terras", "proxima": "santuario", "clima": "cinzas", "luz": Color(1.0, 0.92, 0.85), "chefe": {}},
	"arena": {"musica": "chefe", "proxima": "", "clima": "", "luz": Color(1.0, 0.95, 0.92), "chefe": {}},
	"santuario": {"musica": "santuario", "proxima": "", "clima": "brilhos", "luz": Color(0.95, 0.9, 1.0),
			"chefe": {"script": "res://scripts/actors/boss_knight.gd", "flag": "santuario_cavaleiro", "musica": "chefe_final"}},
}
