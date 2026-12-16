"""Monta o mapa (feito à mão) da Vila em Ruínas em data/levels/vila.txt.

Cada trecho é desenhado manualmente abaixo. O script só junta os trechos lado a lado,
completa linhas curtas com espaço e preenche o chão padrão (linhas 24-29).

Legenda:
  #  pedra/terra sólida        =  plataforma de madeira (atravessável por baixo)
  H  escada                    ^  espinhos
  w  parede de fundo (casa)    v  janela de fundo
  P  início do jogador         C  estandarte (ponto de descanso + forja)
  T  baú                       $  moeda
  S  soldado corrompido        A  arqueiro            J  saltador cinzento
  B  chefe (Sentinela)         R  gatilho da arena    D  portão da arena
  k  chave                     G  portão trancado     z  parede falsa (segredo)
  h  fragmento de vida         i  placa (texto)       L  pedra de memória (história)
  t  tocha    b  barril    c  caixote    f  cerca    r  escombros   X  saída da região
"""
import os

ROWS = 30

SECTIONS = []


def section(lines, top=12, ground=True):
    """lines começam na linha `top`. Se ground=True, linhas 24-29 viram chão sólido."""
    SECTIONS.append((lines, top, ground))


# A — Estrada de entrada (tutorial de movimento)
section([
    "", "", "", "", "", "", "", "",
    "                           t",
    "                          #######",
    "                          #######",
    " P     i   t     bc  i    #######   ",
])

# B — Primeiro combate e primeiro estandarte
section([
    "", "", "", "", "", "", "", "",
    "               t           ",
    "",
    "",
    " i $ $     S       i   C     f   ",
])

# C — Casas em ruínas (subida por pisos de madeira, arqueiro no telhado)
section([
    "                             T              ",
    "                           ########         ",
    "                           wwwwwwww         ",
    "      A                    wwvwwvww   $     ",
    "    =========              wwwwwwww  ===    ",
    "    wwwwwwwww      =====   wwwwwwww         ",
    "    wwvwwwvww              ==========       ",
    "    wwwwwwwww  $ $     t   wwwwwwww         ",
    "    =========    =====     wwvwwvww    J    ",
    "    wwwwwwwww              wwwwwwww=========",
    "    wwvwwwvww     t        wwwwwwww         ",
    "  b wwwwwwwww c r    S   r wwwwwwww   c     ",
])

# D — Porão (buraco no chão, saltadores, chave e um segredo)
section([
    "", "", "", "", "", "", "", "",
    "        t                     t        ",
    "",
    "        L                              ",
    "   r        b                     b    ",
    "##########      ##################H#####",
    "##########      ##################H#####",
    "#     zz     J         J          H   ##",
    "#     zz                          H   ##",
    "#h $  zz  $  $      k     $  J    H   ##",
    "########################################",
], top=12, ground=False)

# E — Portão trancado e travessia de espinhos
section([
    "   ###",
    "   ###",
    "   ###",
    "   ###",
    "   ###",
    "   ###",
    "   ###            ====          ====",
    "   ###",
    "   ### t   ====          ====        t",
    "    G",
    "    G",
    " i  G        ^^^^^^^^^^^^^^^^^^^^^^   $  ",
])

# F — Terraço (degraus de madeira para pular, arqueiro e soldado no alto)
section([
    "", "", "",
    "            $          ",
    "         t      $    t ",
    "         ###############",
    "         ###############",
    "     === ###############",
    "         ###############",
    "  ===    ###############",
    "         ###############",
    " S       ###############    J   ",
])
# (inimigos do terraço ficam na linha logo acima do topo)

# G — Praça: segundo estandarte e arena da Sentinela do Portão
section([
    "          #                                   #     ",
    "          #                                   #     ",
    "          #                                   #     ",
    "          #                                   #     ",
    "          #         t                t        #     ",
    "          #                                   #     ",
    "          #                                   #     ",
    "          #                                   #     ",
    "          D       =====           =====       D     ",
    "          D                                   D     ",
    "          D                                   D     ",
    "  i C  t  D   R               B               D t X ",
])


def build():
    cols_total = 0
    rows = [''] * ROWS
    for lines, top, ground in SECTIONS:
        width = max(len(l) for l in lines)
        width = max(width, 1)
        block = [' ' * width for _ in range(ROWS)]
        for i, l in enumerate(lines):
            block[top + i] = l.ljust(width)
        if ground:
            for r in range(24, ROWS):
                block[r] = '#' * width
        for r in range(ROWS):
            rows[r] += block[r]
        cols_total += width
    # inimigos do terraço (F): coloca em cima do terraço
    return rows


def place_terrace_enemies(rows):
    # encontra o terraço (bloco H###) e põe um soldado e um arqueiro em cima dele
    r_top = None
    for r in range(ROWS):
        i = rows[r].find(' ###############')
        if i >= 0:
            r_top = r
            col = i
            break
    if r_top is not None:
        line = list(rows[r_top - 1])
        line[col + 6] = 'S'
        line[col + 13] = 'A'
        rows[r_top - 1] = ''.join(line)
    return rows


if __name__ == '__main__':
    from build_maps import pad_exit
    rows = pad_exit(place_terrace_enemies(build()))
    out = os.path.join(os.path.dirname(__file__), '..', 'data', 'levels', 'vila.txt')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write('\n'.join(rows) + '\n')
    print('vila', len(rows[0]), 'x', len(rows))
