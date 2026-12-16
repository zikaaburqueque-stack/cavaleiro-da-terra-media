# Recursos e licenças

## Conteúdo original deste projeto
Toda a arte (personagens, inimigos, chefe, cenários, objetos, efeitos, ícones), todos os efeitos sonoros e todas as músicas foram **criados especificamente para este jogo**, gerados pelos scripts em `tools/`.
Nenhum sprite, som, música, nome, personagem ou mapa foi copiado de Dead Cells, de O Senhor dos Anéis ou de qualquer outra obra.
Nomes do universo (Valdora, Brumália, Aldren, Ordem do Sol Partido, Sentinela do Portão etc.) são originais.

## Recursos de terceiros

| Recurso | Arquivo | Autor | Licença |
|---|---|---|---|
| Fonte **Lora** | `assets/ui/fonts/Lora.ttf` | Cyreal (Olga Karpushina) | SIL Open Font License 1.1 — https://openfontlicense.org |
| Motor **Godot Engine 4.3** | (usado para exportar) | Godot Engine contributors | MIT — https://godotengine.org/license |

A SIL OFL permite usar, embutir e redistribuir a fonte junto com o jogo, inclusive em projetos comerciais, desde que a fonte não seja vendida sozinha.

## Ferramentas usadas para gerar os assets
Python 3 com Pillow e NumPy (desenho e síntese) e ffmpeg/libvorbis (codificação das músicas em OGG). Essas ferramentas não fazem parte do jogo distribuído.
