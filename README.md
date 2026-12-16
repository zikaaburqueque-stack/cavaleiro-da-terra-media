# Cavaleiro da Terra Média

Ação e aventura 2D em pixel art, num universo de fantasia medieval original: o reino de **Valdora**.
Você é Aldren, o último cavaleiro da Ordem do Sol Partido, atravessando um reino tomado por uma corrupção que sobe das minas.

**Jogar no navegador:** https://zikaaburqueque-stack.github.io/cavaleiro-da-terra-media/

Feito em **Godot 4.3** com **GDScript** (projeto 2D nativo).

---

## Mudança de projeto (pedido do Léo, 15/12/2026)

- O jogo agora tem **uma única arma: o Espadão**. Orbe, Adaga e Escudo foram retirados (continuam no histórico do Git, se um dia quiser voltar).
- O Espadão tem **4 níveis**, e cada nível libera uma habilidade diferente.
- **Moedas ilimitadas**: a forja não cobra e cair não tira moedas.

Isso substitui a regra das "quatro categorias de arma" do documento mestre.

## Estado atual: as 6 regiões estão jogáveis

Vila em Ruínas → Floresta dos Antigos → Minas Profundas → Fortaleza Caída → Terras Cinzentas → Santuário Final (com final da história).

| Região | Destaques | Chefe |
|---|---|---|
| Vila em Ruínas | casas, porão secreto, portão com chave | Sentinela do Portão |
| Floresta dos Antigos | árvores colossais, copa, túnel de raízes, folhas caindo | **Fera das Raízes Antigas** |
| Minas Profundas | elevadores, pontes sobre espinhos, túnel com a chave, poeira | — |
| Fortaleza Caída | muralhas, salão de pilares, torres, sala secreta, chuva | **Guardião da Fortaleza Caída** |
| Terras Cinzentas | planície queimada, crateras de espinhos, cinzas no vento | — |
| Santuário Final | colunas, galeria de runas, altar | **Sir Kaelen, o Cavaleiro Corrompido** (final) |

Inimigos: Soldado Corrompido, Arqueiro, Saltador Cinzento, **Bruto de Pedra**, **Corvo de Névoa** (voador), **Guardião Blindado** (bloqueia de frente), **Verme das Profundezas** (sai da terra).
Cada região tem música, cores, cenário de fundo e clima próprios.

**Pulo duplo:** liberado ao derrotar a Fera das Raízes Antigas (aperte pular de novo no ar).

**Relíquias aleatórias:** caem de baús (60% de chance) e de todo chefe; a relíquia é sorteada entre as que você ainda não tem. Use até 2 ao mesmo tempo (troque no estandarte → Relíquias):
Coração de Brasa (incendeia), Pena do Corvo (mais rápido), Presa da Fera (cura ao derrotar), Olho da Sentinela (críticos), Runa do Eco (habilidades recarregam mais rápido), Escama de Pedra (menos dano), Sino Partido (poção solta um toque que fere), Lâmina Faminta (mais dano com pouca vida).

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
| Atacar (no ar: mergulho) | J ou clique esquerdo | X |
| Golpe carregado (segure e solte) | K ou clique direito | Y |
| Habilidade 1 — Impacto Sísmico | Q | RB |
| Habilidade 2 — Corte Devastador | R | RT |
| Habilidade 3 — Vendaval de Aço | C | LB |
| Habilidade 4 — Queda do Sol | V | clique do analógico direito |
| Interagir (estandarte, baú, portão, pedra) | E | ↑ no direcional |
| Poção | F | LT |
| Pausar | Esc ou P | Start |

## O Espadão e seus 4 níveis

Golpes básicos: combo pesado de 2 golpes; no ar, **mergulho** com impacto no pouso; segure **K** para um **golpe carregado** (quanto mais carregar, mais dano).

| Nível | Habilidade | Tecla | O que faz |
|---|---|---|---|
| 1 | **Impacto Sísmico** | Q | Crava a lâmina no chão e solta ondas de pedra para os dois lados. |
| 2 | **Corte Devastador** | R | Investida com um corte que não pode ser interrompido. |
| 3 | **Vendaval de Aço** | C | Gira três vezes cortando tudo em volta dentro de um redemoinho; puxa os inimigos e o último corte os arremessa. |
| 4 | **Queda do Sol** | V | Crava a espada no chão: explosão de luz e raios de sol sobre cada inimigo na tela. |

## Loja do Mercador

Descanse num estandarte (**E**) e abra a **Loja do Mercador**:
- **Mantos/armaduras:** Andarilho (roxo e vermelho, inicial), Sol Nascente (azul e dourado, −10% de dano), Aço Negro (preto e verde, −18%), Real de Valdora (branco e azul, −28%). A loja mostra uma prévia de cada um.
- **Passivas dos mantos:** Andarilho — *Fôlego do Viajante* (recupera vida fora de combate); Sol Nascente — *Luz do Amanhecer* (+20% de dano nas habilidades); Aço Negro — *Espinhos Negros* (devolve metade do dano a quem acerta de perto); Real — *Bênção Real* (+20 de vida e +1 poção).
- **Poções:** Frasco Extra (até 6 poções) e Elixir Concentrado (poção cura 60).
- **Melhorias:** Vigor (+20 de vida), Força (+10% de dano), Agilidade (esquiva recarrega mais rápido), Foco (habilidades recarregam mais rápido).

Como as moedas são ilimitadas, tudo pode ser comprado.

Cada nível também aumenta o dano (×1,15 no 2, ×1,3 no 3, ×1,5 no 4). Suba de nível na **Forja** de qualquer estandarte — é de graça, porque as moedas são ilimitadas.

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
