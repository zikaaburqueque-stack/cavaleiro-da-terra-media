# Cavaleiro da Terra Média

Ação e aventura 2D em pixel art, num universo de fantasia medieval original: o reino de **Valdora**.
Você é **Pingo, um slime aventureiro** — corpo gelatinoso, olhos expressivos, capa e cachecol — que empunha um Espadão maior do que ele e atravessa um reino tomado por uma corrupção que sobe das minas.

**Jogar no navegador:** https://zikaaburqueque-stack.github.io/cavaleiro-da-terra-media/

Feito em **Godot 4.3** com **GDScript** (projeto 2D nativo).

---

## Atualização: o herói agora é um Slime (pedido do Léo, 16/12/2026)

- O protagonista virou o **Slime aventureiro** (sem humano de armadura): corpo gelatinoso translúcido com brilho e bolhas, olhos expressivos, capa e cachecol que balançam, cinto com fivela e o espadão segurado por um "braço" de gosma. Animações com amassar e esticar em tudo: quica ao correr, comprime antes do pulo, estica no ar, vira poça na esquiva e derrete (sem nada gráfico) ao cair.
- **Uma única arma: o Espadão**, agora com **10 níveis**, e cada nível libera **um ataque diferente** (tabela abaixo).
- **Sem ataque aéreo**: no ar só se pula.
- **Sem sangue**: os golpes soltam faíscas e respingos de gosma.
- Os 4 mantos da loja continuam, com cores bem diferentes e um enfeite na cabeça (diadema, elmo, coroa).
- HUD novo: retrato do slime, barra vermelha de vida e barra azul de energia (Fúria).
- Moedas ilimitadas, loja, controles de toque e as 6 regiões continuam iguais.

## Inimigos com arte nova (16/12/2026)

Os 10 inimigos usam a arte feita pelo Léo (folhas em `assets/source/inimigo_*.png`): Soldado Corrompido,
Arqueiro Corrompido (com flecha nova), Saltador Cinzento, Bruto de Pedra, Corvo de Névoa, Guardião Blindado,
Verme das Profundezas, Árvore Corrompida, Lobinho Sombrio e Planta Cuspideira (com semente nova).
`tools/import_enemy_art.py` acha as linhas e os quadros de cada folha, tira o fundo branco, alinha pelos pés e
monta um atlas em alta definição por inimigo; `scripts/actors/art_hd.gd` desenha a arte por cima do sprite antigo,
que continua guiando a IA e os golpes (nada do comportamento mudou).

## Slime Guerreiro com arte nova (16/12/2026)

- O herói agora usa a **arte do Slime Guerreiro feita pelo Léo** (15 animações geradas no ChatGPT, em `assets/source/`).
  `tools/import_slime_art.py` tira o fundo quadriculado, separa os quadros, alinha pelo chão e monta um atlas em
  alta definição (3x), desenhado com filtro suave — nítido no celular. Cada manto da loja acrescenta um enfeite na cabeça.
- Golpes com **energia verde**; faíscas verdes nos acertos.
- **Barra de vida** em cima dos inimigos (aparece quando levam dano) e **sombra suave** embaixo dos personagens.
- A lógica de combate não mudou: as animações têm os mesmos quadros e tempos de antes.

## Floresta nova, missão, minimapa e nível do herói (16/12/2026)

- **Floresta dos Antigos** com o visual da imagem de referência (em pixel art): cachoeiras que caem de verdade, cipós pendurados nas pedras e plataformas, musgo, raios de luz e uma subida nova até uma pedra alta.
- **Missão Atual** (painel no canto): *Fragmentos da Luz* — ache os 4 fragmentos espirituais escondidos na Floresta (+25 de vida máxima). Nas outras regiões o painel mostra o objetivo (vencer o chefe / achar a saída).
- **Minimapa** no canto de cima: chão, plataformas, cachoeiras, estandartes, fragmentos que faltam e o Slime.
- **Nível do herói** embaixo do retrato: inimigos dão experiência; cada nível dá +5 de vida máxima e cura tudo.
- **Fadinha companheira** que voa ao lado do Slime e ilumina em volta.
- **Planta Cuspideira**: bulbo pendurado embaixo das plataformas que cospe sementes em arco.

## Estado atual: as 6 regiões estão jogáveis

Vila em Ruínas → Floresta dos Antigos → Minas Profundas → Fortaleza Caída → Terras Cinzentas → Santuário Final (com final da história).

| Região | Destaques | Chefe |
|---|---|---|
| Vila em Ruínas | casas, porão secreto, portão com chave | Sentinela do Portão |
| Floresta dos Antigos | refeita no estilo da arte de referência: céu claro, penhascos com cachoeiras animadas, copa e cipós, raios de luz, pedras com musgo; 4 Fragmentos da Luz e plantas cuspideiras | **Bruxa do Lamento** (flutua, leque de lamentos, chuva de almas, grito e passo sombrio) |
| Minas Profundas | elevadores, pontes sobre espinhos, túnel com a chave, poeira | — |
| Fortaleza Caída | muralhas, salão de pilares, torres, sala secreta, chuva | **Guardião da Fortaleza Caída** |
| Terras Cinzentas | planície queimada, crateras de espinhos, cinzas no vento | — |
| Santuário Final | colunas, galeria de runas, altar | **Sir Kaelen, o Cavaleiro Corrompido** (final) |

Inimigos: Soldado Corrompido, Arqueiro, Saltador Cinzento, **Bruto de Pedra**, **Corvo de Névoa** (voador), **Guardião Blindado** (bloqueia de frente), **Verme das Profundezas** (sai da terra).
Cada região tem música, cores, cenário de fundo e clima próprios.

**Pulo duplo:** liberado ao derrotar a Bruxa do Lamento (aperte pular de novo no ar).

**Relíquias aleatórias:** caem de baús (60% de chance) e de todo chefe; a relíquia é sorteada entre as que você ainda não tem. Use até 2 ao mesmo tempo (troque no estandarte → Relíquias):
Coração de Brasa (incendeia), Pena do Corvo (mais rápido), Presa da Fera (cura ao derrotar), Olho da Sentinela (críticos), Escama de Pedra (menos dano), Sino Partido (poção solta um toque que fere), Lâmina Faminta (mais dano com pouca vida).

## Etapa 1 (histórico)

| Item | Situação |
|---|---|
| Movimento (corrida com aceleração, pulo variável, *coyote time*, esquiva com invulnerabilidade, escadas, descer de plataformas) | ✅ |
| **Espadão**: combo de 2 golpes, mergulho aéreo, golpe carregado e **4 habilidades em 4 níveis** (animações, efeitos e sons próprios) | ✅ |
| Moedas ilimitadas | ✅ |
| **Animação fluida**: o dobro de quadros com movimento suavizado, borrão nos golpes rápidos, rastro na esquiva/investidas/mergulho, amassar e esticar no pulo e na aterrissagem, poeira ao correr | ✅ |
| **Loja do Mercador** (nos estandartes): 4 mantos/armaduras com cores bem diferentes (prévia na loja) que reduzem o dano, frasco extra, elixir, Vigor, Força, Agilidade e Foco | ✅ |
| **Herói redesenhado**: encapuzado, maior, com manto e cachecol longo que tremula; 3 quadros por pose com movimento suavizado e capa que atrasa como pano | ✅ |
| Inimigos: Soldado Corrompido, Arqueiro Corrompido, Saltador Cinzento (com aviso visual antes de atacar) | ✅ |
| Chefe extra da Vila: **Sentinela do Portão** (2 fases, varredura, golpe com ondas, investida, chuva de destroços) | ✅ |
| Região feita à mão: Vila em Ruínas (estrada, casas, porão com segredo, portão trancado, espinhos, terraço, praça/arena) | ✅ |
| Estandartes (descanso + salvamento), forja, baús, moedas, chave, fragmento de vida, pedra de memória, diário | ✅ |
| Menus: inicial, escolha de estilo, pausa, configurações (áudio, tela, texto, tremor, clarões), controles remapeáveis, derrota, fim de etapa | ✅ |
| Salvamento local (tolerante a arquivo ausente ou corrompido) e opção de apagar com confirmação | ✅ |
| Teste automático que joga a fase sozinho a cada envio | ✅ |
| Regiões 2–6 e os 3 chefes da campanha (Guardião da Fortaleza Caída, Fera das Raízes Antigas, Cavaleiro Corrompido) | ⏳ próximas etapas |
| Inimigos voador, guardião blindado e criatura das minas | ⏳ próximas etapas |

Veja o detalhamento em [`RELATORIO_DE_TESTES.md`](RELATORIO_DE_TESTES.md).

## Controles

Todos podem ser trocados em **Configurações → Controles**. Controle/gamepad funciona automaticamente.

| Ação | Teclado / mouse | Controle |
|---|---|---|
| Mover | A / D ou ← / → | Analógico esquerdo / direcional |
| Pular (segure para ir mais alto) | Espaço | A |
| Descer de plataforma de madeira | ↓ + Espaço | ↓ + A |
| Subir/descer escada | W / S | ↑ / ↓ |
| Esquivar | Shift | B |
| Atacar | automático (o Slime ataca sozinho) | — |
| Interagir (estandarte, baú, portão, pedra) | E | ↑ no direcional |
| Poção | F | LT |
| Pausar | Esc ou P | Start |

## O Espadão e seus 10 níveis

Suba de nível na **Forja** de qualquer estandarte (de graça: moedas ilimitadas). Cada nível também aumenta o dano (até ×1,6 no nível 10).

| Nível | Ataque | Quando sai | Melhoria junto |
|---|---|---|---|
| 1 | **Corte Leve** | inimigo perto | — |
| 2 | **Golpe Pesado** | na rodada | — |
| 3 | **Combo Triplo** | na rodada | Gume Afiado: +15% de dano no combo |
| 4 | **Contra-Golpe** | logo depois de esquivar | Vontade Inabalável: esquiva recarrega 20% mais rápido |
| 5 | **Ataque Carregado** | na rodada | Lâmina Pesada: carregado 15% mais forte |
| 6 | **Impacto no Chão** | vários inimigos perto | Ondas Crescentes: carregado completo solta ondas |
| 7 | **Investida Gelatinosa** | inimigo um pouco longe | Corte Devastador: +20% no Golpe Pesado |
| 8 | **Corte Ascendente** | na rodada / inimigo no alto | Força do Gigante: golpes atordoam mais |
| 9 | **Redemoinho** | dois ou mais em volta | ondas do Impacto no Chão vão mais longe |
| 10 | **Lâmina Colossal** | tela cheia ou chefe | — |

**Ataque automático (celular e computador):** não há botão de bater. Quando um inimigo chega perto, o Slime vira para ele e ataca sozinho, alternando entre todos os golpes que o nível já liberou. A Investida busca inimigos um pouco longe, o Redemoinho e o Impacto no Chão saem quando há vários em volta, e a Lâmina Colossal quando a tela está cheia ou contra chefes. No ar ele não ataca. Depois de esquivar sai o Contra-Golpe.

No celular ficam só: **joystick** (andar), **pular**, **esquivar**, **interagir** (portas, baús, estandartes) e **poção**.

## Loja do Mercador

Descanse num estandarte (**E**) e abra a **Loja do Mercador**:
- **Mantos:** Andarilho (capa e cachecol azuis, inicial), Sol Nascente (capa laranja, cachecol dourado e diadema, −10% de dano), Aço Negro (capa negra, cachecol verde e elmo, −18%), Real de Valdora (capa branca, cachecol azul e coroa, −28%). A loja mostra uma prévia de cada um.
- **Passivas dos mantos:** Andarilho — *Fôlego do Viajante* (recupera vida fora de combate); Sol Nascente — *Luz do Amanhecer* (+20% de dano nas habilidades Q, R, C e V); Aço Negro — *Espinhos Negros* (devolve metade do dano a quem acerta de perto); Real — *Bênção Real* (+20 de vida e +1 poção).
- **Poções:** Frasco Extra (até 6 poções) e Elixir Concentrado (poção cura 60).
- **Melhorias:** Vigor (+20 de vida), Força (+10% de dano), Agilidade (esquiva recarrega mais rápido), Foco (habilidades recarregam mais rápido).

Como as moedas são ilimitadas, tudo pode ser comprado.


## Como rodar e exportar

### No navegador (recomendado)
É só abrir o link acima. Cada envio para a branch `main` dispara o GitHub Actions (`.github/workflows/publicar.yml`), que:
1. baixa o Godot 4.3 e os modelos de exportação;
2. importa os recursos;
3. **roda o teste automático** (o jogo joga a fase sozinho e confere cada sistema) — se algo falhar, nada é publicado;
4. exporta para Web (sem *threads*, compatível com o GitHub Pages) e publica.

### No Godot (opcional)
1. Instale o **Godot 4.3** (ou 4.x mais recente).
2. Abra o Godot → **Importar** → escolha o `project.godot`.
3. Aperte **F5**.

Para rodar o teste automático localmente: `godot --headless --path . -- --autotest`

Para gerar um executável: **Projeto → Exportar…** (há predefinições para Web e Windows).

## Estrutura do projeto

```
project.godot, export_presets.cfg
scenes/main.tscn                 cena inicial
scripts/
  main.gd                        telas e menus
  core/game.gd                   progresso, salvamento, configurações, controles (autoload Game)
  core/audio.gd                  efeitos e música (autoload Sfx)
  core/autotest.gd               teste automático
  world/level.gd                 monta a região a partir do mapa ASCII
  actors/                        actor, player, enemy, soldier, archer, jumper, boss_sentinel
  weapons/                       weapon_base + espadao (a única arma)
  combat/combat.gd               aplicação de golpes
  objects/                       projéteis, efeitos, estandarte, baú, itens, portões, placas, saída
  ui/                            tema e HUD
  data/weapons_data.gd           dados do Espadão (dano, caixas, 4 habilidades, níveis)
  data/region_text.gd            textos das placas, pedras de memória e diário
  data/meta.gd                   (gerado) metadados de sprites e mapas
data/levels/vila.txt             mapa da Vila desenhado à mão
assets/                          characters, enemies, bosses, tilesets, backgrounds, props, effects, ui, audio
tools/                           geradores de arte e áudio (Python) — ver ASSETS.md
```

## Créditos e licenças

Veja [`LICENCAS.md`](LICENCAS.md). Ficha técnica de sprites em [`ASSETS.md`](ASSETS.md).


## Novidades
- **Herói boneco palito:** corpo preto de traços finos, com capacete, peitoral, ombreiras, braçadeiras e capa (as armaduras mudam as cores).
- **Aparar:** esquive bem na hora do golpe inimigo (logo depois do brilho vermelho) para desviar o ataque e deixar o inimigo tonto.
- **Combo:** atacar, atacar e o golpe secundário em seguida = golpe final mais forte.
- **Fúria:** a barra laranja embaixo da vida enche acertando golpes; cheia, o herói fica 25% mais forte e as habilidades recarregam no dobro da velocidade por 8 s.
- **Inimigos de elite:** maiores e dourados, com bem mais vida; deixam relíquia ou recuperam sua vida.
- **Salas secretas:** paredes falsas em todas as regiões, com baú escondido.
- **Arena de Desafio** (menu inicial): ondas sem fim e recorde salvo.
- **Modo Pesadelo:** liberado ao zerar; recomeça mantendo espada, mantos e relíquias, com inimigos bem mais fortes.
- **Celular:** editor de botões (Configurações → Editar botões na tela), tremor ao levar dano, tela sempre cheia.
- **Visual:** números de dano, pássaros, morcegos, vagalumes, borboletas e brasas no cenário.
