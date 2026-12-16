#!/bin/sh
# Regera toda a arte, áudio e metadados do jogo a partir dos scripts em tools/.
set -e
cd "$(dirname "$0")/.."
python3 tools/build_vila_map.py
python3 tools/gen_characters.py
python3 tools/gen_level.py
python3 tools/build_maps.py
python3 tools/check_maps.py
python3 tools/gen_regions.py
python3 tools/gen_enemies2.py
python3 tools/gen_wolf_tree.py
python3 tools/gen_witch.py   # Bruxa do Lamento (chefe da Floresta)
python3 tools/gen_props.py
python3 tools/gen_slime.py   # herói (Slime), seus efeitos e ícones — depois de gen_props
python3 tools/import_slime_art.py  # arte do Slime Guerreiro feita pelo Léo (substitui as folhas do herói)
python3 tools/import_enemy_art.py  # arte dos inimigos feita pelo Léo
python3 tools/gen_floresta.py  # Floresta no estilo da arte de referência — depois de gen_regions/gen_props
python3 tools/gen_terras.py  # Terras Cinzentas refeitas — depois de build_maps e gen_regions
python3 tools/gen_audio.py
python3 tools/export_meta.py
python3 tools/gen_assets_doc.py
