extends RefCounted
## Textos das regiões: nomes, placas (tutorial no cenário), pedras de memória (história) e final.
## Use {acao} para mostrar a tecla configurada pelo jogador.

const ORDER := ["vila", "floresta", "minas", "fortaleza", "terras", "santuario"]

const REGION_NAMES := {
	"vila": "Vila em Ruínas",
	"floresta": "Floresta dos Antigos",
	"minas": "Minas Profundas",
	"fortaleza": "Fortaleza Caída",
	"arena": "Arena de Desafio",
	"terras": "Terras Cinzentas",
	"santuario": "Santuário Final",
}

const REGION_SUBTITLES := {
	"vila": "Arredores de Brumália, antiga vila do reino de Valdora",
	"floresta": "Onde as árvores são mais velhas que o reino",
	"minas": "De onde subiu a névoa rosada",
	"fortaleza": "Último bastião da Coroa de Valdora",
	"arena": "Quantas ondas você aguenta?",
	"terras": "O que restou depois da Queima",
	"santuario": "Altar da Ordem do Sol Partido",
}

const SIGNS := {
	"vila": [
		"Estrada de Brumália.\n{mover_esquerda}/{mover_direita}: andar.  {pular}: pular — segure para ir mais alto.",
		"{esquivar}: esquivar (você fica invulnerável por um instante).\n{atacar}: atacar.  {secundario}: golpe carregado.",
		"O Espadão tem quatro habilidades, uma por nível: {habilidade1}, {habilidade2}, {habilidade3} e {habilidade4}.\nMelhore-o na forja dos estandartes.  {pocao}: poção.",
		"Estandartes de Valdora ainda queimam. Aperte {interagir} para descansar, salvar, usar a forja e a loja.\nDescansar faz os corrompidos voltarem.",
		"Portão trancado. A chave do guarda caiu no porão da vila.",
		"Adiante, a praça do sino. Algo enorme guarda o portão para a Floresta dos Antigos.",
	],
	"floresta": [
		"Floresta dos Antigos. Os galhos das árvores colossais servem de passarela — pule para alcançar a copa.",
		"Lá no alto há um baú esquecido. Corvos de Névoa avisam antes de mergulhar: esquive com {esquivar}.",
		"As raízes se mexem sob a clareira. Algo antigo despertou.",
	],
	"minas": [
		"Minas Profundas. Fique sobre a plataforma do elevador para subir e descer.",
		"Montes de terra escondem o Verme das Profundezas. Quando o chão tremer, afaste-se.",
		"Portão da mina trancado. A chave do capataz caiu no túnel lá embaixo.",
	],
	"fortaleza": [
		"Fortaleza Caída. Guardiões Blindados bloqueiam golpes de frente: ataque pelas costas, use habilidades ou o mergulho.",
		"Brutos de Pedra golpeiam devagar, mas com muita força. Esquive no tempo certo.",
		"A sala do trono. O último guardião da Fortaleza ainda cumpre seu juramento.",
	],
	"terras": [
		"Terras Cinzentas. A corrupção queimou tudo, e quem sobreviveu ficou mais forte.",
		"Siga o vento de cinzas para o leste. O Santuário do Sol Partido está perto.",
	],
	"santuario": [
		"Santuário Final. A luz do Sol Partido ainda resiste aqui.",
		"Último estandarte. Depois daqui, não há volta.",
		"O Altar do Sol Partido. Ele espera por você.",
	],
}

const LORE := {
	"vila": [
		{"titulo": "O Despertar sob Valdora", "texto": "Na noite do Eclipse Pálido, o chão de Valdora tremeu. Das minas do norte subiu uma névoa rosada que não se dissipava com o vento. Os que a respiraram por tempo demais esqueceram o próprio nome — e passaram a obedecer a uma voz que vinha de baixo da terra."},
	],
	"floresta": [
		{"titulo": "Os Antigos", "texto": "Antes de Valdora, a floresta já tinha guardiões: feras de casca e raiz que dormiam por séculos. A Ordem do Sol Partido jurou nunca acordá-las. A névoa não fez juramento nenhum."},
	],
	"minas": [
		{"titulo": "O que os mineiros encontraram", "texto": "Na galeria mais funda, os mineiros acharam uma porta que não era deles: pedra lisa, sem emendas, marcada com um sol quebrado ao contrário. Eles abriram. A névoa saiu primeiro. Depois, a voz."},
	],
	"fortaleza": [
		{"titulo": "O Juramento do Guardião", "texto": "O comandante da Fortaleza jurou que nenhum inimigo passaria pelo trono enquanto ele vivesse. A corrupção levou sua mente, mas não o juramento. Agora ele protege o trono de todos — inclusive de quem veio salvá-lo."},
	],
	"terras": [
		{"titulo": "A Queima", "texto": "Para conter a névoa, o Conselho mandou queimar os campos do leste. A névoa atravessou o fogo. Só os campos morreram. Desde então, nada cresce nas Terras Cinzentas."},
	],
	"santuario": [
		{"titulo": "O Sol Partido", "texto": "A Ordem leva o nome de um sol que se partiu para selar algo debaixo do mundo. Sir Kaelen, o melhor de nós, foi o primeiro a ouvir a voz do selo. Foi também o primeiro a responder."},
	],
}

const JOURNAL_INTRO := "Sou Aldren, último cavaleiro da Ordem do Sol Partido. A Coroa caiu, as estradas foram abandonadas e a corrupção avança a partir das Minas Profundas. Devo atravessar o reino, recuperar as relíquias da Ordem e descobrir o que despertou sob Valdora."

const ENDING := "Sir Kaelen cai de joelhos diante do altar. A névoa rosada sai dele como fumaça de uma vela apagada — e, por um instante, ele volta a ser o cavaleiro que Aldren conhecia.\n\n\"O selo... ainda pode ser refeito\", ele diz. \"Mas alguém precisa ficar de vigia.\"\n\nAldren finca o Espadão no altar. O Sol Partido brilha de novo sobre Valdora. Pela primeira vez em anos, amanhece."
