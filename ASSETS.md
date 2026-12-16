# Ficha técnica dos assets

Toda a arte e todo o áudio são **originais**, gerados pelos scripts em `tools/` (nada foi extraído de outros jogos).
Para regerar tudo: `sh tools/build_assets.sh` (Python 3 com Pillow e NumPy, e ffmpeg para as músicas).

## Personagens (spritesheets com várias animações)

Pivô = ponto entre os pés. Uma linha por animação.

### `assets/bosses/cavaleiro_corrompido.png` — quadro 112×96 px, pivô [54, 85]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 6 | 7 | sim |
| run | 8 | 14 | sim |
| slash_wind | 3 | 9 | não |
| slash | 5 | 15 | não |
| slash2 | 5 | 15 | não |
| dash | 4 | 14 | não |
| plunge | 4 | 12 | não |
| cast | 6 | 9 | não |
| stagger | 4 | 8 | não |
| roar | 6 | 8 | não |
| death | 8 | 7 | não |

### `assets/bosses/fera.png` — quadro 176×128 px, pivô [84, 120]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 6 | 6 | sim |
| walk | 6 | 8 | sim |
| roar | 6 | 8 | não |
| charge_wind | 3 | 7 | não |
| charge | 4 | 12 | sim |
| slam_wind | 4 | 7 | não |
| slam | 4 | 12 | não |
| spit | 4 | 10 | não |
| stagger | 3 | 8 | não |
| death | 8 | 7 | não |

### `assets/bosses/guardiao_fortaleza.png` — quadro 192×160 px, pivô [92, 146]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 6 | 6 | sim |
| walk | 6 | 7 | sim |
| guard | 2 | 4 | sim |
| slam_wind | 4 | 7 | não |
| slam | 6 | 13 | não |
| bash_wind | 3 | 8 | não |
| bash | 4 | 12 | não |
| leap | 6 | 9 | não |
| stagger | 4 | 8 | não |
| roar | 6 | 8 | não |
| death | 8 | 7 | não |

### `assets/bosses/sentinela.png` — quadro 176×144 px, pivô [84, 136]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 6 | 6 | sim |
| walk | 6 | 7 | sim |
| sweep_wind | 4 | 7 | não |
| sweep | 6 | 14 | não |
| slam_wind | 5 | 7 | não |
| slam | 6 | 14 | não |
| charge_wind | 3 | 8 | não |
| charge | 4 | 12 | sim |
| stagger | 4 | 8 | não |
| roar | 8 | 9 | não |
| summon | 6 | 9 | não |
| death | 8 | 7 | não |

### `assets/characters/knight_espadao.png` — quadro 80×80 px, pivô [39, 71]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 24 | 21 | sim |
| run | 24 | 39 | sim |
| run_start | 9 | 42 | não |
| run_stop | 9 | 36 | não |
| jump | 6 | 30 | não |
| fall | 6 | 30 | sim |
| land | 9 | 48 | não |
| hurt | 9 | 36 | não |
| death | 24 | 27 | não |
| interact | 12 | 36 | não |
| use_item | 15 | 27 | não |
| climb | 12 | 27 | sim |
| atk1 | 21 | 42 | não |
| atk2 | 24 | 39 | não |
| air | 18 | 42 | não |
| charge | 12 | 30 | sim |
| charge_rel | 21 | 48 | não |
| ab1 | 27 | 42 | não |
| ab2 | 30 | 45 | não |
| ab3 | 30 | 48 | não |
| ab4 | 36 | 42 | não |
| dodge | 18 | 66 | não |

### `assets/characters/knight_espadao_bronze.png` — quadro 80×80 px, pivô [39, 71]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 24 | 21 | sim |
| run | 24 | 39 | sim |
| run_start | 9 | 42 | não |
| run_stop | 9 | 36 | não |
| jump | 6 | 30 | não |
| fall | 6 | 30 | sim |
| land | 9 | 48 | não |
| hurt | 9 | 36 | não |
| death | 24 | 27 | não |
| interact | 12 | 36 | não |
| use_item | 15 | 27 | não |
| climb | 12 | 27 | sim |
| atk1 | 21 | 42 | não |
| atk2 | 24 | 39 | não |
| air | 18 | 42 | não |
| charge | 12 | 30 | sim |
| charge_rel | 21 | 48 | não |
| ab1 | 27 | 42 | não |
| ab2 | 30 | 45 | não |
| ab3 | 30 | 48 | não |
| ab4 | 36 | 42 | não |
| dodge | 18 | 66 | não |

### `assets/characters/knight_espadao_negra.png` — quadro 80×80 px, pivô [39, 71]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 24 | 21 | sim |
| run | 24 | 39 | sim |
| run_start | 9 | 42 | não |
| run_stop | 9 | 36 | não |
| jump | 6 | 30 | não |
| fall | 6 | 30 | sim |
| land | 9 | 48 | não |
| hurt | 9 | 36 | não |
| death | 24 | 27 | não |
| interact | 12 | 36 | não |
| use_item | 15 | 27 | não |
| climb | 12 | 27 | sim |
| atk1 | 21 | 42 | não |
| atk2 | 24 | 39 | não |
| air | 18 | 42 | não |
| charge | 12 | 30 | sim |
| charge_rel | 21 | 48 | não |
| ab1 | 27 | 42 | não |
| ab2 | 30 | 45 | não |
| ab3 | 30 | 48 | não |
| ab4 | 36 | 42 | não |
| dodge | 18 | 66 | não |

### `assets/characters/knight_espadao_real.png` — quadro 80×80 px, pivô [39, 71]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 24 | 21 | sim |
| run | 24 | 39 | sim |
| run_start | 9 | 42 | não |
| run_stop | 9 | 36 | não |
| jump | 6 | 30 | não |
| fall | 6 | 30 | sim |
| land | 9 | 48 | não |
| hurt | 9 | 36 | não |
| death | 24 | 27 | não |
| interact | 12 | 36 | não |
| use_item | 15 | 27 | não |
| climb | 12 | 27 | sim |
| atk1 | 21 | 42 | não |
| atk2 | 24 | 39 | não |
| air | 18 | 42 | não |
| charge | 12 | 30 | sim |
| charge_rel | 21 | 48 | não |
| ab1 | 27 | 42 | não |
| ab2 | 30 | 45 | não |
| ab3 | 30 | 48 | não |
| ab4 | 36 | 42 | não |
| dodge | 18 | 66 | não |

### `assets/enemies/arqueiro.png` — quadro 64×64 px, pivô [31, 57]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 4 | 6 | sim |
| walk | 6 | 9 | sim |
| draw | 5 | 8 | não |
| shoot | 3 | 12 | não |
| hurt | 2 | 10 | não |
| death | 7 | 10 | não |

### `assets/enemies/bruto.png` — quadro 96×88 px, pivô [46, 80]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 4 | 5 | sim |
| walk | 6 | 7 | sim |
| windup | 4 | 7 | não |
| attack | 5 | 12 | não |
| hurt | 2 | 10 | não |
| death | 7 | 9 | não |

### `assets/enemies/guardiao.png` — quadro 64×64 px, pivô [31, 57]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 4 | 5 | sim |
| walk | 6 | 7 | sim |
| windup | 4 | 8 | não |
| attack | 4 | 14 | não |
| block | 1 | 4 | não |
| hurt | 2 | 10 | não |
| death | 7 | 9 | não |

### `assets/enemies/saltador.png` — quadro 40×32 px, pivô [19, 29]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 4 | 6 | sim |
| hop | 4 | 10 | sim |
| crouch | 3 | 8 | não |
| leap | 3 | 10 | não |
| hurt | 2 | 10 | não |
| death | 4 | 9 | não |

### `assets/enemies/soldado.png` — quadro 64×64 px, pivô [31, 57]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 4 | 6 | sim |
| walk | 6 | 9 | sim |
| windup | 4 | 10 | não |
| attack | 5 | 16 | não |
| hurt | 2 | 10 | não |
| death | 7 | 10 | não |

### `assets/enemies/verme.png` — quadro 48×52 px, pivô [24, 50]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| hidden | 2 | 3 | sim |
| emerge | 5 | 12 | não |
| idle | 4 | 6 | sim |
| windup | 3 | 9 | não |
| attack | 4 | 12 | não |
| burrow | 4 | 10 | não |
| hurt | 2 | 10 | não |
| death | 5 | 9 | não |

### `assets/enemies/voador.png` — quadro 44×36 px, pivô [22, 26]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| fly | 6 | 12 | sim |
| windup | 3 | 8 | não |
| dive | 2 | 10 | sim |
| hurt | 2 | 10 | não |
| death | 5 | 10 | não |

## Objetos, efeitos e interface (tiras horizontais)

| Arquivo | Quadro (px) | Quadros | fps | Repete |
|---|---|---|---|---|
| `assets/props/banner.png` | 24×48 | 9 | 10 | sim |
| `assets/props/chest.png` | 24×20 | 5 | 12 | não |
| `assets/props/gate.png` | 16×48 | 6 | 10 | não |
| `assets/props/arena_gate.png` | 16×64 | 6 | 12 | não |
| `assets/props/coin.png` | 10×10 | 6 | 10 | sim |
| `assets/props/key.png` | 16×16 | 6 | 8 | sim |
| `assets/props/heart_piece.png` | 16×16 | 6 | 8 | sim |
| `assets/props/sign.png` | 16×20 | 1 | 1 | sim |
| `assets/props/lore_stone.png` | 20×28 | 6 | 6 | sim |
| `assets/props/exit_arch.png` | 48×64 | 1 | 1 | sim |
| `assets/props/torch_flame.png` | 12×16 | 6 | 12 | sim |
| `assets/props/debris.png` | 16×16 | 4 | 12 | sim |
| `assets/effects/glow_warm.png` | 64×64 | 1 | 1 | sim |
| `assets/effects/glow_magic.png` | 48×48 | 1 | 1 | sim |
| `assets/effects/glow_corrupt.png` | 48×48 | 1 | 1 | sim |
| `assets/effects/arrow.png` | 14×5 | 1 | 1 | sim |
| `assets/effects/root.png` | 24×48 | 7 | 10 | não |
| `assets/effects/thorn.png` | 12×6 | 1 | 1 | sim |
| `assets/effects/dark_orb.png` | 16×16 | 4 | 12 | sim |
| `assets/effects/explosion_corrupt.png` | 64×64 | 7 | 16 | não |
| `assets/effects/sun_burst.png` | 112×112 | 8 | 16 | não |
| `assets/effects/slash_espadao.png` | 96×80 | 5 | 22 | não |
| `assets/effects/slash_espadao_v.png` | 96×80 | 5 | 22 | não |
| `assets/effects/slash_espadao_up.png` | 96×80 | 5 | 22 | não |
| `assets/effects/slash_spin.png` | 112×72 | 6 | 24 | não |
| `assets/effects/shockwave.png` | 48×28 | 6 | 18 | não |
| `assets/effects/shockwave_stone.png` | 48×28 | 6 | 18 | não |
| `assets/effects/spark_hit.png` | 24×24 | 4 | 24 | não |
| `assets/effects/spark_metal.png` | 20×20 | 4 | 24 | não |
| `assets/effects/spark_magic.png` | 24×24 | 4 | 24 | não |
| `assets/effects/dust.png` | 16×16 | 5 | 16 | não |
| `assets/effects/corruption_burst.png` | 48×48 | 8 | 16 | não |
| `assets/effects/flare.png` | 48×64 | 7 | 14 | não |
| `assets/effects/warn.png` | 8×14 | 2 | 8 | sim |
| `assets/effects/telegraph.png` | 32×8 | 4 | 10 | sim |
| `assets/ui/weapon_espadao.png` | 32×32 | 1 | 1 | sim |
| `assets/ui/ability_sismico.png` | 20×20 | 1 | 1 | sim |
| `assets/ui/ability_devastador.png` | 20×20 | 1 | 1 | sim |
| `assets/ui/ability_giratoria.png` | 20×20 | 1 | 1 | sim |
| `assets/ui/ability_furia.png` | 20×20 | 1 | 1 | sim |
| `assets/ui/relic_brasa.png` | 18×18 | 1 | 1 | sim |
| `assets/ui/relic_pena.png` | 18×18 | 1 | 1 | sim |
| `assets/ui/relic_presa.png` | 18×18 | 1 | 1 | sim |
| `assets/ui/relic_olho.png` | 18×18 | 1 | 1 | sim |
| `assets/ui/relic_eco.png` | 18×18 | 1 | 1 | sim |
| `assets/ui/relic_escama.png` | 18×18 | 1 | 1 | sim |
| `assets/ui/relic_sino.png` | 18×18 | 1 | 1 | sim |
| `assets/ui/relic_faminta.png` | 18×18 | 1 | 1 | sim |
| `assets/ui/heart_full.png` | 9×8 | 1 | 1 | sim |
| `assets/ui/heart_empty.png` | 9×8 | 1 | 1 | sim |
| `assets/ui/coin.png` | 10×10 | 1 | 1 | sim |
| `assets/ui/potion.png` | 10×14 | 1 | 1 | sim |
| `assets/ui/potion_empty.png` | 10×14 | 1 | 1 | sim |
| `assets/ui/key.png` | 14×8 | 1 | 1 | sim |
| `assets/ui/panel.png` | 24×24 | 1 | 1 | sim |
| `assets/ui/select.png` | 24×24 | 1 | 1 | sim |

## Cenário

- `assets/tilesets/vila_*.png`: arte da Vila desenhada a partir do mapa feito à mão `data/levels/vila.txt` (blocos de 16×16 px).
- `assets/backgrounds/vila_*.png`: camadas de parallax 512×288 px.

## Áudio

- `assets/audio/sfx/*.wav`: 48 efeitos (22 kHz, mono).
- `assets/audio/music/*.ogg`: `menu`, `vila`, `chefe`, `vitoria` (originais).
