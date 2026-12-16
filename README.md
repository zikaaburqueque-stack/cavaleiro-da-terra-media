# Cavaleiro da Terra Média

Ação e aventura 2D em pixel art, num universo de fantasia medieval original: o reino de **Valdora**.
Você é Aldren, o último cavaleiro da Ordem do Sol Partido, atravessando um reino tomado por uma corrupção que sobe das minas.

**Jogar no navegador:** https://zikaaburqueque-stack.github.io/cavaleiro-da-terra-media/

Feito em **Godot 4.3** com **GDScript** (projeto 2D nativo).

---

## Estado atual: Etapa 1 — Vila em Ruínas

| Item | Situação |
|---|---|
| Movimento (corrida com aceleração, pulo variável, *coyote time*, esquiva com invulnerabilidade, escadas, descer de plataformas) | ✅ |
| 4 categorias de arma independentes: **Espadão, Orbe, Adaga e Escudo** — golpes, 2 habilidades, animações, efeitos, sons e 3 níveis de melhoria cada | ✅ |
| Inimigos: Soldado Corrompido, Arqueiro Corrompido, Saltador Cinzento (com aviso visual antes de atacar) | ✅ |
| Chefe extra da Vila: **Sentinela do Portão** (2 fases, varredura, golpe com ondas, investida, chuva de destroços) | ✅ |
| Região feita à mão: Vila em Ruínas (estrada, casas, porão com segredo, portão trancado, espinhos, terraço, praça/arena) | ✅ |
| Estandartes (descanso + salvamento), forja, baús, moedas, chave, fragmento de vida, pedra de memória, diário | ✅ |
| Menus: inicial, escolha de estilo, pausa, configurações (áudio, tela, texto, tremor, clarões), controles remapeáveis, derrota, fim de etapa | ✅ |
| Salvamento local (tolerante a arquivo ausente ou corrompido) e opção de apagar com confirmação | ✅ |
| Teste automático que joga a fase sozinho a cada envio | ✅ 63 verificações |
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
| Atacar | J ou clique esquerdo | X |
| Defesa / golpe carregado / estocada | K ou clique direito | Y |
| Habilidade 1 | Q | RB |
| Habilidade 2 (libera no nível 2 da arma) | R | RT |
| Interagir (estandarte, baú, portão, pedra) | E | ↑ no direcional |
| Poção | F | LT |
| Trocar arma | 1, 2, 3, 4 ou Tab | LB |
| Pausar | Esc ou P | Start |

## As quatro categorias de arma

Cada uma funciona sozinha — nenhuma depende de outra. Troque a qualquer momento.

- **Espadão** (força): combo pesado de 2 golpes; no ar, mergulho com impacto no pouso; segure **K** para carregar um golpe ascendente. *Impacto Sísmico* (ondas de pedra) e *Corte Devastador* (investida imparável). Lento para se recuperar.
- **Orbe** (magia): dardos arcanos que gastam **Energia**; segure **K** para uma esfera explosiva. *Pulso Arcano* (empurra e desfaz projéteis) e *Chuva de Runas* (teleguiadas). Fraco de perto.
- **Adaga** (velocidade): combo de 4 golpes, golpes aéreos, estocada no **K**. Atacar logo depois de esquivar dá o **Golpe Oportuno** (crítico ×2). *Investida Precisa* (invulnerável) e *Tempestade de Lâminas*. Alcance curto.
- **Escudo** (defesa): empurrões e queda esmagadora; segure **K** para **bloquear** (gasta **Guarda**). Apertar **K** bem na hora do golpe faz um **aparo**: atordoa o inimigo, devolve flechas e libera o **contra-ataque**. *Investida de Escudo* e *Onda de Choque*. Pouco dano direto.

**Melhorias:** descanse num estandarte → **Forja**. Nível 2 = 60 moedas (libera a 2ª habilidade), nível 3 = 150 moedas.

**Ao cair:** você volta ao último estandarte e perde 25% das moedas. Melhorias, chaves, baús e segredos encontrados ficam salvos.

## Como rodar e exportar

### No navegador (recomendado)
É só abrir o link acima. Cada envio para a branch `main` dispara o GitHub Actions (`.github/workflows/publicar.yml`), que:
1. baixa o Godot 4.3 e os modelos de exportação;
2. importa os recursos;
3. **roda o teste automático** (o jogo joga a fase sozinho e confere 63 itens) — se algo falhar, nada é publicado;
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
  weapons/                       weapon_base + espadao, orbe, adaga, escudo (uma por categoria)
  combat/combat.gd               aplicação de golpes
  objects/                       projéteis, efeitos, estandarte, baú, itens, portões, placas, saída
  ui/                            tema e HUD
  data/weapons_data.gd           dados das armas (dano, caixas, habilidades, melhorias)
  data/region_text.gd            textos das placas, pedras de memória e diário
  data/meta.gd                   (gerado) metadados de sprites e mapas
data/levels/vila.txt             mapa da Vila desenhado à mão
assets/                          characters, enemies, bosses, tilesets, backgrounds, props, effects, ui, audio
tools/                           geradores de arte e áudio (Python) — ver ASSETS.md
```

## Créditos e licenças

Veja [`LICENCAS.md`](LICENCAS.md). Ficha técnica de sprites em [`ASSETS.md`](ASSETS.md).
