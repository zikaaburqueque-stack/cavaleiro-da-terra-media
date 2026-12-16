# Ficha técnica dos assets

Toda a arte e todo o áudio são **originais**, gerados pelos scripts em `tools/` (nada foi extraído de outros jogos).
Para regerar tudo: `sh tools/build_assets.sh` (Python 3 com Pillow e NumPy, e ffmpeg para as músicas).

## Personagens (spritesheets com várias animações)

Pivô = ponto entre os pés. Uma linha por animação.

### `assets/bosses/cavaleiro_corrompido.png` — quadro 112×96 px, pivô [54, 85]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 18 | 21 | sim |
| run | 24 | 42 | sim |
| slash_wind | 9 | 27 | não |
| slash | 15 | 45 | não |
| slash2 | 15 | 45 | não |
| dash | 12 | 42 | não |
| plunge | 12 | 36 | não |
| cast | 18 | 27 | não |
| stagger | 12 | 24 | não |
| roar | 18 | 24 | não |
| death | 24 | 21 | não |

### `assets/bosses/fera.png` — quadro 176×128 px, pivô [84, 120]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 18 | 18 | sim |
| walk | 18 | 24 | sim |
| roar | 18 | 24 | não |
| charge_wind | 9 | 21 | não |
| charge | 12 | 36 | sim |
| slam_wind | 12 | 21 | não |
| slam | 12 | 36 | não |
| spit | 12 | 30 | não |
| stagger | 9 | 24 | não |
| death | 24 | 21 | não |

### `assets/bosses/guardiao_fortaleza.png` — quadro 192×160 px, pivô [92, 146]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 18 | 18 | sim |
| walk | 18 | 21 | sim |
| guard | 6 | 12 | sim |
| slam_wind | 12 | 21 | não |
| slam | 18 | 39 | não |
| bash_wind | 9 | 24 | não |
| bash | 12 | 36 | não |
| leap | 18 | 27 | não |
| stagger | 12 | 24 | não |
| roar | 18 | 24 | não |
| death | 24 | 21 | não |

### `assets/bosses/lobo.png` — quadro 176×128 px, pivô [84, 120]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 18 | 18 | sim |
| walk | 18 | 27 | sim |
| charge_wind | 9 | 21 | não |
| charge | 12 | 39 | sim |
| leap_wind | 9 | 21 | não |
| leap | 12 | 30 | não |
| claw_wind | 9 | 24 | não |
| claw | 12 | 36 | não |
| howl | 18 | 21 | não |
| stagger | 9 | 24 | não |
| death | 24 | 21 | não |

### `assets/bosses/sentinela.png` — quadro 176×144 px, pivô [84, 136]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 18 | 18 | sim |
| walk | 18 | 21 | sim |
| sweep_wind | 12 | 21 | não |
| sweep | 18 | 42 | não |
| slam_wind | 15 | 21 | não |
| slam | 18 | 42 | não |
| charge_wind | 9 | 24 | não |
| charge | 12 | 36 | sim |
| stagger | 12 | 24 | não |
| roar | 24 | 27 | não |
| summon | 18 | 27 | não |
| death | 24 | 21 | não |

### `assets/characters/knight_espadao.png` — quadro 144×112 px, pivô [72, 100]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 24 | 21 | sim |
| run | 24 | 36 | sim |
| run_start | 9 | 42 | não |
| run_stop | 9 | 36 | não |
| jump | 6 | 30 | não |
| fall | 6 | 24 | sim |
| land | 9 | 48 | não |
| hurt | 9 | 36 | não |
| interact | 12 | 36 | não |
| use_item | 15 | 27 | não |
| climb | 12 | 27 | sim |
| death | 24 | 27 | não |
| atk1 | 21 | 48 | não |
| atk2 | 21 | 45 | não |
| atk3 | 24 | 42 | não |
| heavy | 27 | 39 | não |
| counter | 18 | 54 | não |
| uppercut | 21 | 45 | não |
| charge | 12 | 30 | sim |
| charge_rel | 21 | 48 | não |
| ab1 | 27 | 42 | não |
| ab2 | 30 | 48 | não |
| ab3 | 30 | 48 | não |
| ab4 | 42 | 42 | não |
| dodge | 21 | 66 | não |

### `assets/characters/knight_espadao_bronze.png` — quadro 144×112 px, pivô [72, 100]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 24 | 21 | sim |
| run | 24 | 36 | sim |
| run_start | 9 | 42 | não |
| run_stop | 9 | 36 | não |
| jump | 6 | 30 | não |
| fall | 6 | 24 | sim |
| land | 9 | 48 | não |
| hurt | 9 | 36 | não |
| interact | 12 | 36 | não |
| use_item | 15 | 27 | não |
| climb | 12 | 27 | sim |
| death | 24 | 27 | não |
| atk1 | 21 | 48 | não |
| atk2 | 21 | 45 | não |
| atk3 | 24 | 42 | não |
| heavy | 27 | 39 | não |
| counter | 18 | 54 | não |
| uppercut | 21 | 45 | não |
| charge | 12 | 30 | sim |
| charge_rel | 21 | 48 | não |
| ab1 | 27 | 42 | não |
| ab2 | 30 | 48 | não |
| ab3 | 30 | 48 | não |
| ab4 | 42 | 42 | não |
| dodge | 21 | 66 | não |

### `assets/characters/knight_espadao_negra.png` — quadro 144×112 px, pivô [72, 100]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 24 | 21 | sim |
| run | 24 | 36 | sim |
| run_start | 9 | 42 | não |
| run_stop | 9 | 36 | não |
| jump | 6 | 30 | não |
| fall | 6 | 24 | sim |
| land | 9 | 48 | não |
| hurt | 9 | 36 | não |
| interact | 12 | 36 | não |
| use_item | 15 | 27 | não |
| climb | 12 | 27 | sim |
| death | 24 | 27 | não |
| atk1 | 21 | 48 | não |
| atk2 | 21 | 45 | não |
| atk3 | 24 | 42 | não |
| heavy | 27 | 39 | não |
| counter | 18 | 54 | não |
| uppercut | 21 | 45 | não |
| charge | 12 | 30 | sim |
| charge_rel | 21 | 48 | não |
| ab1 | 27 | 42 | não |
| ab2 | 30 | 48 | não |
| ab3 | 30 | 48 | não |
| ab4 | 42 | 42 | não |
| dodge | 21 | 66 | não |

### `assets/characters/knight_espadao_real.png` — quadro 144×112 px, pivô [72, 100]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 24 | 21 | sim |
| run | 24 | 36 | sim |
| run_start | 9 | 42 | não |
| run_stop | 9 | 36 | não |
| jump | 6 | 30 | não |
| fall | 6 | 24 | sim |
| land | 9 | 48 | não |
| hurt | 9 | 36 | não |
| interact | 12 | 36 | não |
| use_item | 15 | 27 | não |
| climb | 12 | 27 | sim |
| death | 24 | 27 | não |
| atk1 | 21 | 48 | não |
| atk2 | 21 | 45 | não |
| atk3 | 24 | 42 | não |
| heavy | 27 | 39 | não |
| counter | 18 | 54 | não |
| uppercut | 21 | 45 | não |
| charge | 12 | 30 | sim |
| charge_rel | 21 | 48 | não |
| ab1 | 27 | 42 | não |
| ab2 | 30 | 48 | não |
| ab3 | 30 | 48 | não |
| ab4 | 42 | 42 | não |
| dodge | 21 | 66 | não |

### `assets/enemies/arqueiro.png` — quadro 64×64 px, pivô [31, 57]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 12 | 18 | sim |
| walk | 18 | 27 | sim |
| draw | 15 | 24 | não |
| shoot | 9 | 36 | não |
| hurt | 6 | 30 | não |
| death | 21 | 30 | não |

### `assets/enemies/arvore.png` — quadro 72×72 px, pivô [35, 66]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 12 | 12 | sim |
| walk | 18 | 18 | sim |
| windup | 6 | 18 | não |
| attack | 12 | 36 | não |
| cast | 12 | 24 | não |
| hurt | 6 | 30 | não |
| death | 18 | 21 | não |

### `assets/enemies/bruto.png` — quadro 96×88 px, pivô [46, 80]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 12 | 15 | sim |
| walk | 18 | 21 | sim |
| windup | 12 | 21 | não |
| attack | 15 | 36 | não |
| hurt | 6 | 30 | não |
| death | 21 | 27 | não |

### `assets/enemies/guardiao.png` — quadro 64×64 px, pivô [31, 57]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 12 | 15 | sim |
| walk | 18 | 21 | sim |
| windup | 12 | 24 | não |
| attack | 12 | 42 | não |
| block | 3 | 12 | não |
| hurt | 6 | 30 | não |
| death | 21 | 27 | não |

### `assets/enemies/lobinho.png` — quadro 48×32 px, pivô [22, 29]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 12 | 18 | sim |
| hop | 12 | 36 | sim |
| crouch | 9 | 24 | não |
| leap | 9 | 30 | não |
| hurt | 6 | 30 | não |
| death | 12 | 27 | não |

### `assets/enemies/saltador.png` — quadro 40×32 px, pivô [19, 29]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 12 | 18 | sim |
| hop | 12 | 30 | sim |
| crouch | 9 | 24 | não |
| leap | 9 | 30 | não |
| hurt | 6 | 30 | não |
| death | 12 | 27 | não |

### `assets/enemies/soldado.png` — quadro 64×64 px, pivô [31, 57]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| idle | 12 | 18 | sim |
| walk | 18 | 27 | sim |
| windup | 12 | 30 | não |
| attack | 15 | 48 | não |
| hurt | 6 | 30 | não |
| death | 21 | 30 | não |

### `assets/enemies/verme.png` — quadro 48×52 px, pivô [24, 50]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| hidden | 6 | 9 | sim |
| emerge | 15 | 36 | não |
| idle | 12 | 18 | sim |
| windup | 9 | 27 | não |
| attack | 12 | 36 | não |
| burrow | 12 | 30 | não |
| hurt | 6 | 30 | não |
| death | 15 | 27 | não |

### `assets/enemies/voador.png` — quadro 44×36 px, pivô [22, 26]

| Animação | Quadros | fps | Repete |
|---|---|---|---|
| fly | 18 | 36 | sim |
| windup | 9 | 24 | não |
| dive | 6 | 30 | sim |
| hurt | 6 | 30 | não |
| death | 15 | 30 | não |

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
| `assets/effects/arrow.png` | 18×7 | 2 | 8 | sim |
| `assets/effects/root.png` | 24×48 | 7 | 10 | não |
| `assets/effects/thorn.png` | 16×8 | 1 | 1 | sim |
| `assets/effects/dark_orb.png` | 20×20 | 6 | 14 | sim |
| `assets/effects/explosion_corrupt.png` | 64×64 | 7 | 16 | não |
| `assets/effects/sun_burst.png` | 112×112 | 8 | 16 | não |
| `assets/effects/slash_espadao.png` | 96×80 | 5 | 22 | não |
| `assets/effects/slash_espadao_v.png` | 96×80 | 5 | 22 | não |
| `assets/effects/slash_espadao_up.png` | 96×80 | 5 | 22 | não |
| `assets/effects/slash_spin.png` | 112×72 | 6 | 24 | não |
| `assets/effects/vendaval.png` | 112×80 | 8 | 20 | não |
| `assets/effects/enemy_streak.png` | 60×16 | 6 | 24 | não |
| `assets/effects/enemy_slash.png` | 80×64 | 5 | 22 | não |
| `assets/effects/shadow_slash.png` | 112×88 | 6 | 22 | não |
| `assets/effects/claw.png` | 36×36 | 6 | 22 | não |
| `assets/effects/claw_big.png` | 72×72 | 6 | 20 | não |
| `assets/effects/dirt_burst.png` | 48×44 | 8 | 18 | não |
| `assets/effects/rock_burst.png` | 64×52 | 8 | 18 | não |
| `assets/effects/smoke_trail.png` | 24×24 | 6 | 16 | não |
| `assets/effects/shard_burst.png` | 56×56 | 7 | 18 | não |
| `assets/effects/crystal_burst.png` | 64×64 | 7 | 18 | não |
| `assets/effects/shield_wave.png` | 48×30 | 6 | 18 | não |
| `assets/effects/wave_enemy.png` | 48×28 | 6 | 18 | não |
| `assets/effects/wave_shadow.png` | 52×32 | 6 | 18 | não |
| `assets/effects/glint.png` | 16×16 | 6 | 20 | não |
| `assets/ambient/bird.png` | 9×5 | 1 | 1 | sim |
| `assets/ambient/bat.png` | 9×5 | 1 | 1 | sim |
| `assets/ambient/glow.png` | 7×7 | 1 | 1 | sim |
| `assets/ambient/butterfly.png` | 6×5 | 1 | 1 | sim |
| `assets/effects/wave_root.png` | 52×32 | 6 | 18 | não |
| `assets/effects/wave_crystal.png` | 52×32 | 6 | 18 | não |
| `assets/effects/sun_ray.png` | 28×176 | 9 | 18 | não |
| `assets/effects/shockwave.png` | 48×28 | 6 | 18 | não |
| `assets/effects/shockwave_stone.png` | 48×28 | 6 | 18 | não |
| `assets/effects/spark_hit.png` | 24×24 | 4 | 24 | não |
| `assets/effects/spark_metal.png` | 20×20 | 4 | 24 | não |
| `assets/effects/spark_magic.png` | 24×24 | 4 | 24 | não |
| `assets/effects/dust.png` | 16×16 | 5 | 16 | não |
| `assets/effects/corruption_burst.png` | 48×48 | 8 | 16 | não |
| `assets/effects/flare.png` | 48×64 | 7 | 14 | não |
| `assets/effects/warn.png` | 14×16 | 4 | 8 | sim |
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
| `assets/effects/goo_splash.png` | 40×28 | 6 | 18 | não |
| `assets/effects/thrust_slime.png` | 80×24 | 4 | 22 | não |
| `assets/effects/colossal_slash.png` | 240×120 | 7 | 18 | não |
| `assets/effects/colossal_cut.png` | 48×72 | 6 | 20 | não |

## Cenário

- `assets/tilesets/vila_*.png`: arte da Vila desenhada a partir do mapa feito à mão `data/levels/vila.txt` (blocos de 16×16 px).
- `assets/backgrounds/vila_*.png`: camadas de parallax 512×288 px.

## Áudio

- `assets/audio/sfx/*.wav`: 48 efeitos (22 kHz, mono).
- `assets/audio/music/*.ogg`: `menu`, `vila`, `chefe`, `vitoria` (originais).
