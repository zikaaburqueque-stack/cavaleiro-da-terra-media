extends RefCounted
## Textos das placas (tutorial integrado ao cenário) e das pedras de memória (história de Valdora).
## Use {acao} para mostrar a tecla configurada pelo jogador.

const REGION_NAMES := {
	"vila": "Vila em Ruínas",
}

const REGION_SUBTITLES := {
	"vila": "Arredores de Brumália, antiga vila do reino de Valdora",
}

const SIGNS := {
	"vila": [
		"Estrada de Brumália.\n{mover_esquerda}/{mover_direita}: andar.  {pular}: pular — segure para ir mais alto.",
		"{esquivar}: esquivar (você fica invulnerável por um instante).\n{atacar}: atacar.  {secundario}: defesa ou golpe carregado.",
		"O Espadão tem quatro habilidades, uma por nível: {habilidade1}, {habilidade2}, {habilidade3} e {habilidade4}.\nMelhore-o na forja dos estandartes.  {pocao}: poção.",
		"Estandartes de Valdora ainda queimam. Aperte {interagir} para descansar, salvar e usar a forja.\nDescansar faz os corrompidos voltarem.",
		"Portão trancado. A chave do guarda caiu no porão da vila.",
		"Adiante, a praça do sino. Algo enorme guarda o portão para a Floresta dos Antigos.",
	],
}

const LORE := {
	"vila": [
		{
			"titulo": "O Despertar sob Valdora",
			"texto": "Na noite do Eclipse Pálido, o chão de Valdora tremeu. Das minas do norte subiu uma névoa rosada que não se dissipava com o vento. Os que a respiraram por tempo demais esqueceram o próprio nome — e passaram a obedecer a uma voz que vinha de baixo da terra.",
		},
	],
}

const JOURNAL_INTRO := "Sou Aldren, último cavaleiro da Ordem do Sol Partido. A Coroa caiu, as estradas foram abandonadas e a corrupção avança a partir das Minas Profundas. Devo atravessar o reino, recuperar as relíquias da Ordem e descobrir o que despertou sob Valdora."
