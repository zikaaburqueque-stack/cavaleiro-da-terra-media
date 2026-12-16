# Ficha técnica dos assets

Toda a arte e todo o áudio são **originais**, gerados pelos scripts em `tools/` (nada foi extraído de outros jogos).
Para regerar tudo: `sh tools/build_assets.sh` (precisa de Python 3 com Pillow e NumPy, e do ffmpeg para as músicas).

## Personagens (spritesheets com várias animações)

Origem (pivô) = ponto entre os pés do personagem. Uma linha por animação.

### `assets/bosses/sentinela.png` — quadro 176×144 px, pivô [84, 136]

| Animação | Quadros | Velocidade (fps) | Repete |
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

### `assets/characters/knight_adaga.png` — quadro 64×64 px, pivô [31, 57]

| Animação | Quadros | Velocidade (fps) | Repete |
|---|---|---|---|
| idle | 6 | 7 | sim |
| run | 8 | 13 | sim |
| run_start | 3 | 14 | não |
| run_stop | 3 | 12 | não |
| jump | 2 | 10 | não |
| fall | 2 | 10 | sim |
| land | 3 | 16 | não |
| hurt | 3 | 12 | não |
| death | 8 | 9 | não |
| interact | 4 | 12 | não |
| use_item | 5 | 9 | não |
| climb | 4 | 9 | sim |
| atk1 | 4 | 24 | não |
| atk2 | 4 | 24 | não |
| atk3 | 4 | 24 | não |
| atk4 | 6 | 20 | não |
| air | 5 | 20 | não |
| thrust | 6 | 18 | não |
| ab1 | 6 | 22 | não |
| ab2 | 10 | 24 | não |
| dodge | 7 | 22 | não |

### `assets/characters/knight_escudo.png` — quadro 64×64 px, pivô [31, 57]

| Animação | Quadros | Velocidade (fps) | Repete |
|---|---|---|---|
| idle | 6 | 7 | sim |
| run | 8 | 13 | sim |
| run_start | 3 | 14 | não |
| run_stop | 3 | 12 | não |
| jump | 2 | 10 | não |
| fall | 2 | 10 | sim |
| land | 3 | 16 | não |
| hurt | 3 | 12 | não |
| death | 8 | 9 | não |
| interact | 4 | 12 | não |
| use_item | 5 | 9 | não |
| climb | 4 | 9 | sim |
| atk1 | 5 | 16 | não |
| atk2 | 6 | 16 | não |
| air | 6 | 16 | não |
| block | 2 | 6 | sim |
| parry | 4 | 20 | não |
| counter | 7 | 18 | não |
| ab1 | 6 | 16 | não |
| ab2 | 8 | 17 | não |
| dodge | 7 | 22 | não |

### `assets/characters/knight_espadao.png` — quadro 64×64 px, pivô [31, 57]

| Animação | Quadros | Velocidade (fps) | Repete |
|---|---|---|---|
| idle | 6 | 7 | sim |
| run | 8 | 13 | sim |
| run_start | 3 | 14 | não |
| run_stop | 3 | 12 | não |
| jump | 2 | 10 | não |
| fall | 2 | 10 | sim |
| land | 3 | 16 | não |
| hurt | 3 | 12 | não |
| death | 8 | 9 | não |
| interact | 4 | 12 | não |
| use_item | 5 | 9 | não |
| climb | 4 | 9 | sim |
| atk1 | 7 | 14 | não |
| atk2 | 8 | 13 | não |
| air | 6 | 14 | não |
| charge | 4 | 10 | sim |
| charge_rel | 7 | 16 | não |
| ab1 | 9 | 14 | não |
| ab2 | 10 | 15 | não |
| dodge | 7 | 22 | não |

### `assets/characters/knight_orbe.png` — quadro 64×64 px, pivô [31, 57]

| Animação | Quadros | Velocidade (fps) | Repete |
|---|---|---|---|
| idle | 6 | 7 | sim |
| run | 8 | 13 | sim |
| run_start | 3 | 14 | não |
| run_stop | 3 | 12 | não |
| jump | 2 | 10 | não |
| fall | 2 | 10 | sim |
| land | 3 | 16 | não |
| hurt | 3 | 12 | não |
| death | 8 | 9 | não |
| interact | 4 | 12 | não |
| use_item | 5 | 9 | não |
| climb | 4 | 9 | sim |
| atk1 | 5 | 18 | não |
| atk2 | 5 | 18 | não |
| air | 5 | 18 | não |
| charge | 4 | 10 | sim |
| charge_rel | 6 | 18 | não |
| ab1 | 8 | 16 | não |
| ab2 | 9 | 17 | não |
| dodge | 7 | 22 | não |

### `assets/enemies/arqueiro.png` — quadro 64×64 px, pivô [31, 57]

| Animação | Quadros | Velocidade (fps) | Repete |
|---|---|---|---|
| idle | 4 | 6 | sim |
| walk | 6 | 9 | sim |
| draw | 5 | 8 | não |
| shoot | 3 | 12 | não |
| hurt | 2 | 10 | não |
| death | 7 | 10 | não |

### `assets/enemies/saltador.png` — quadro 40×32 px, pivô [19, 29]

| Animação | Quadros | Velocidade (fps) | Repete |
|---|---|---|---|
| idle | 4 | 6 | sim |
| hop | 4 | 10 | sim |
| crouch | 3 | 8 | não |
| leap | 3 | 10 | não |
| hurt | 2 | 10 | não |
| death | 4 | 9 | não |

### `assets/enemies/soldado.png` — quadro 64×64 px, pivô [31, 57]

| Animação | Quadros | Velocidade (fps) | Repete |
|---|---|---|---|
| idle | 4 | 6 | sim |
| walk | 6 | 9 | sim |
| windup | 4 | 10 | não |
| attack | 5 | 16 | não |
| hurt | 2 | 10 | não |
| death | 7 | 10 | não |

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
| `assets/effects/orb.png` | 16×16 | 8 | 12 | sim |
| `assets/effects/bolt.png` | 16×10 | 4 | 16 | sim |
| `assets/effects/sphere.png` | 24×24 | 4 | 12 | sim |
| `assets/effects/rune.png` | 12×12 | 4 | 12 | sim |
| `assets/effects/arrow.png` | 14×5 | 1 | 1 | sim |
| `assets/effects/explosion_magic.png` | 48×48 | 7 | 18 | não |
| `assets/effects/explosion_corrupt.png` | 64×64 | 7 | 16 | não |
| `assets/effects/slash_espadao.png` | 96×80 | 5 | 22 | não |
| `assets/effects/slash_espadao_v.png` | 96×80 | 5 | 22 | não |
| `assets/effects/slash_espadao_up.png` | 96×80 | 5 | 22 | não |
| `assets/effects/slash_adaga.png` | 48×40 | 3 | 30 | não |
| `assets/effects/slash_adaga_up.png` | 48×48 | 3 | 30 | não |
| `assets/effects/thrust_adaga.png` | 48×12 | 3 | 24 | não |
| `assets/effects/thrust_espadao.png` | 80×16 | 4 | 24 | não |
| `assets/effects/bash.png` | 40×48 | 4 | 24 | não |
| `assets/effects/shockwave.png` | 48×28 | 6 | 18 | não |
| `assets/effects/shockwave_stone.png` | 48×28 | 6 | 18 | não |
| `assets/effects/pulse_ring.png` | 112×112 | 6 | 20 | não |
| `assets/effects/parry_ring.png` | 48×48 | 6 | 24 | não |
| `assets/effects/spark_hit.png` | 24×24 | 4 | 24 | não |
| `assets/effects/spark_metal.png` | 20×20 | 4 | 24 | não |
| `assets/effects/spark_magic.png` | 24×24 | 4 | 24 | não |
| `assets/effects/dust.png` | 16×16 | 5 | 16 | não |
| `assets/effects/corruption_burst.png` | 48×48 | 8 | 16 | não |
| `assets/effects/flare.png` | 48×64 | 7 | 14 | não |
| `assets/effects/warn.png` | 8×14 | 2 | 8 | sim |
| `assets/effects/telegraph.png` | 32×8 | 4 | 10 | sim |
| `assets/ui/weapon_espadao.png` | 32×32 | 1 | 1 | sim |
| `assets/ui/weapon_orbe.png` | 32×32 | 1 | 1 | sim |
| `assets/ui/weapon_adaga.png` | 32×32 | 1 | 1 | sim |
| `assets/ui/weapon_escudo.png` | 32×32 | 1 | 1 | sim |
| `assets/ui/ability_sismico.png` | 20×20 | 1 | 1 | sim |
| `assets/ui/ability_devastador.png` | 20×20 | 1 | 1 | sim |
| `assets/ui/ability_pulso.png` | 20×20 | 1 | 1 | sim |
| `assets/ui/ability_chuva.png` | 20×20 | 1 | 1 | sim |
| `assets/ui/ability_investida.png` | 20×20 | 1 | 1 | sim |
| `assets/ui/ability_tempestade.png` | 20×20 | 1 | 1 | sim |
| `assets/ui/ability_carga.png` | 20×20 | 1 | 1 | sim |
| `assets/ui/ability_onda.png` | 20×20 | 1 | 1 | sim |
| `assets/ui/heart_full.png` | 9×8 | 1 | 1 | sim |
| `assets/ui/heart_empty.png` | 9×8 | 1 | 1 | sim |
| `assets/ui/coin.png` | 10×10 | 1 | 1 | sim |
| `assets/ui/potion.png` | 10×14 | 1 | 1 | sim |
| `assets/ui/potion_empty.png` | 10×14 | 1 | 1 | sim |
| `assets/ui/key.png` | 14×8 | 1 | 1 | sim |
| `assets/ui/panel.png` | 24×24 | 1 | 1 | sim |
| `assets/ui/select.png` | 24×24 | 1 | 1 | sim |

## Cenário

- `assets/tilesets/vila_front.png` / `vila_back.png` / `vila_secret.png`: arte da Vila desenhada a partir do mapa feito à mão `data/levels/vila.txt` (blocos de 16×16 px).
- `assets/backgrounds/vila_*.png`: camadas de parallax (céu, montanhas com a Fortaleza Caída ao fundo, colinas, névoa), 512×288 px, repetem na horizontal.

## Áudio

- `assets/audio/sfx/*.wav`: 48 efeitos (22 kHz, mono).
- `assets/audio/music/*.ogg`: músicas originais — `menu`, `vila` (exploração), `chefe` (Sentinela do Portão), `vitoria`.
