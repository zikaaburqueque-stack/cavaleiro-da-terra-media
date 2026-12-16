"""Mapas feitos à mão das regiões 2 a 6 (a Vila está em build_vila_map.py).

Cada trecho é desenhado manualmente; o script só junta os trechos lado a lado.
Legenda extra (além da legenda da Vila):
  W  bruto de casca/pedra          V  voador            K  guardião blindado     M  verme das profundezas
  E  elevador (parte de baixo)     e  topo do percurso do elevador
  m  cogumelos   g  samambaia   o  cristais   n  estandarte rasgado   u  ossos   a  toco/árvore morta
"""
import os

from build_vila_map import ROWS as _R  # noqa: F401  (30 linhas por padrão)

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'levels')


def assemble(sections, rows=30, ground_row=24):
    out = [''] * rows
    for lines, top, ground in sections:
        width = max(len(l) for l in lines if l != '@') if lines else 1
        block = [' ' * width for _ in range(rows)]
        for i, l in enumerate(lines):
            block[top + i] = ('#' * width) if l == '@' else l.ljust(width)[:width]
        if ground:
            for r in range(ground_row, rows):
                block[r] = '#' * width
        for r in range(rows):
            out[r] += block[r]
    return out


def S(lines, top=12, ground=True):
    return (lines, top, ground)


E8 = [""] * 8

# ======================================================================= FLORESTA DOS ANTIGOS
floresta = [
    # F1 — entrada sob as árvores colossais
    S(E8[:4] + [
        "        wwwww                      wwwww    ",
        "        wwwww       =======        wwwww    ",
        "        wwwww                      wwwww    ",
        "   g    wwwww    V                 wwwww  m ",
        "        wwwww======          ======wwwww    ",
        "        wwwww                      wwwww    ",
        "    i   wwwww   t       g          wwwww    ",
        " P   g  wwwww  m   J     Y  a      wwwww  g ",
    ]),
    # F2 — túnel de raízes (desce pelo buraco, sobe pela escada)
    S(E8 + [
        "        t                            t     ",
        "",
        "    g          m          g                ",
        "  a      J            Y                m   ",
        "#########      ##################H##########",
        "#########      ##################H##########",
        "#####            J          $    H     #####",
        "#####       $        $           H     #####",
        "#####  $ T     u          u      H     #####",
        "############################################",
    ], ground=False),
    # F3 — escalada pelo tronco até a copa
    S([
        "                ========================        ",
        "            =====    A        V      $  ==      ",
        "      ====                                 ===  ",
        "                                                ",
        "  ======   wwwwwwwww                  wwwww  ===",
        "           wwwwwwwww    V             wwwww     ",
        "       ====wwwwwwwww                  wwwww     ",
        "           wwwwwwwww          ====    wwwww     ",
        "   ====    wwwwwwwww                  wwwww  ===",
        "           wwwwwwwww                  wwwww     ",
        "  g     m  wwwwwwwww    g  Y   J      wwwww  m  ",
        "           wwwwwwwww    i             wwwww     ",
    ], top=12),
    # F4 — ruínas cobertas de raízes, estandarte, pedra de memória e segredo
    S(E8 + [
        "                 ###########             ",
        "  t      ###     z         #      t      ",
        "         ###     z    $    #             ",
        "  C   L  ###  Y  z     h   #   g   m  S  ",
    ]),
    # F5 — clareira da Fera das Raízes
    S([
        "          #                                       #     ",
        "          #                                       #     ",
        "          #                                       #     ",
        "          #                                       #     ",
        "          #          t                   t        #     ",
        "          #                                       #     ",
        "          #                                       #     ",
        "          #                                       #     ",
        "          D        ======           ======        D     ",
        "          D                                       D     ",
        "          D                                       D     ",
        "  i  C    D   R                  B                D g X ",
    ]),
]

# ======================================================================= MINAS PROFUNDAS
MR = 30
ROCK = "@"  # linha inteira de rocha (largura do trecho)
minas = [
    # M1 — boca da mina e primeiro elevador
    S([
        ROCK, "",
        "                                                ",
        "                                                ",
        "                                                ",
        "                                     e  ########",
        "                                        ########",
        "                                        ########",
        "   t           t                        ########",
        "                                        ########",
        "     i                                  ########",
        " P        o        J         M      EEE ########",
    ]),
    # M2 — pontes sobre o fosso de espinhos
    S([
        ROCK, "",
        "                                                            ",
        "    t          A                    t                       ",
        "                                                            ",
        "######  =================  ============  ####              ",
        "######                                    ####   W          ",
        "######                                    ####              ",
        "######                                    ####       ===    ",
        "######                                    ####              ",
        "######   o                     o          ####       o      ",
        "######^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^####   C       i  ",
    ]),
    # M2b — sala secreta atrás de uma parede falsa
    S([
        ROCK, "", "", "", "", "", "", "",
        "                ###########         ",
        "     o    ###   z    $    #    t    ",
        "          ###   z         #         ",
        "   u      ###   z    C    #     o   ",
    ]),
    # M3 — elevador até o baú alto; túnel com a chave e a pedra de memória
    S([
        ROCK, "",
        "                        T                       ",
        "                  e   ###########               ",
        "        t             ###########          V    ",
        "                      ###########               ",
        "                                                ",
        "      o                                 o       ",
        "                            ====                ",
        "                                                ",
        "                                                ",
        "   M      J       EEE              W          u ",
        "##################################     #######H#",
        "##################################     #######H#",
        "#######   $              J                    H#",
        "#######                      $                H#",
        "#######  u      L          u        k    $    H#",
        "################################################",
    ], ground=False),
    # M4 — portão trancado, estandarte e saída para a Fortaleza
    S([
        ROCK, "",
        "                       ###                         ",
        "        t              ###          t              ",
        "                       ###                         ",
        "  ====                 ###      ====               ",
        "                       ###                 ====    ",
        "         V             ###                         ",
        "                       ###                         ",
        "                        G                          ",
        "                        G                          ",
        "  o    S      C   i     G     W     o   S     u   X",
    ]),
]

# ======================================================================= FORTALEZA CAÍDA
fortaleza = [
    # R1 — portão de entrada e muralha
    S([
        "",
        "",
        "                                    nnn            ",
        "                                ###########        ",
        "                     ====       #wwwwwwwww#        ",
        "                                #wwvwwwvww#        ",
        "        n      ====       A     #wwwwwwwww#   ===  ",
        "                                #wwwwwwwww#        ",
        "              K                 ===   =====        ",
        "                                wwwwwwwwwww        ",
        "         t            t         wwwvwwwvwww   t    ",
        " P  i S        u        S       wwwwwwwwwww     K  ",
    ]),
    # R2 — salão com pilares (guardiões e brutos)
    S([
        "#################################################",
        "#################################################",
        "#wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww#",
        "#wwwwnwwwwwwwwnwwwwwwwwwwwnwwwwwwwwwwwnwwwwwwwww#",
        "#ww#wwwwwww#wwwwwwww#wwwwwwww#wwwwwwww#wwwwwww#w#",
        "#ww#wwwwwww#wwwwwwww#wwwwwwww#wwwwwwww#wwwwwww#w ",
        "#ww#wwwwwww#=====www#wwwwwwww#www=====#wwwwwww#w ",
        "#ww#wwwwwww#wwwwwwww#wwwwwwww#wwwwwwww#wwwwwww#w ",
        "         t#wwwwwwwww#wwwwwww#wwwwwwww#w t        ",
        "            W                  K                 ",
        "                                                 ",
        "   C    i       S        $         V      S      ",
    ]),
    # R3 — torres e ameias (arqueiros), sala secreta atrás de parede falsa
    S([
        "",
        "",
        "                         ===                         ",
        "               A                     A               ",
        "             =====              ===========          ",
        "       ###                                           ",
        "       ###          =====                            ",
        "       ###    V                      ##########      ",
        "  ==== ###                     t     z        #      ",
        "       ###                           z   $    #      ",
        "       ###            u              z        #   $  ",
        "  t    ###  S  L       W             z   h    #      ",
    ]),
    # R4 — trono: arena do Guardião da Fortaleza Caída
    S([
        "          #                                         #     ",
        "          #                                         #     ",
        "          #   n           n           n         n   #     ",
        "          #                                         #     ",
        "          #       t                         t       #     ",
        "          #                                         #     ",
        "          #                                         #     ",
        "          #      =====                   =====      #     ",
        "          D                                         D     ",
        "          D                                         D     ",
        "          D                                         D     ",
        "  i C     D    R                   B                D   X ",
    ]),
]

# ======================================================================= TERRAS CINZENTAS
def grid(w, items):
    """Trecho de 12 linhas (0..11; a linha 11 é onde se pisa) montado por peças:
    ('bloco', x, y, larg, alt), ('plat', x, y, larg), ('esp', x, larg), (x, y, letra)."""
    g = [[' '] * w for _ in range(12)]
    for it in items:
        if it[0] == 'bloco':
            _, x, y, bw, bh = it
            for yy in range(y, y + bh):
                for xx in range(x, x + bw):
                    g[yy][xx] = '#'
        elif it[0] == 'plat':
            _, x, y, bw = it
            for xx in range(x, x + bw):
                g[y][xx] = '='
        elif it[0] == 'esp':
            _, x, bw = it
            for xx in range(x, x + bw):
                g[11][xx] = '^'
        else:
            x, y, ch = it
            g[y][x] = ch
    return [''.join(r) for r in g]


# Terras Cinzentas refeitas (pedido do Léo, 16/12/2026): caminho em vários andares, ruínas para
# escalar, mais inimigos e tesouros e só buracos curtos de espinhos (todos passam com pulo simples).
terras = [
    # T1 — planície de cinzas: entrada, primeiros corrompidos e um baú no alto das pedras
    S(grid(58, [
        (1, 11, 'P'), (3, 11, 'i'), (7, 8, 't'),
        ('bloco', 11, 9, 4, 3), (12, 8, 'a'),
        ('plat', 18, 7, 6), (19, 6, '$'), (21, 6, '$'), (23, 6, '$'),
        (26, 11, 'S'), (30, 11, 'u'), (33, 11, 'J'),
        ('bloco', 36, 8, 3, 4), ('plat', 40, 6, 6), (43, 5, 'T'),
        (45, 3, 'V'), (48, 11, 'u'), (50, 11, 'W'), (55, 11, 'a'),
    ])),
    # T2 — campo de crateras: buracos curtos de espinhos, um arqueiro na rocha e o 1º estandarte
    S(grid(62, [
        ('esp', 7, 3), (5, 8, 't'),
        ('bloco', 13, 8, 4, 4), (14, 7, 'A'),
        ('esp', 20, 4), ('plat', 20, 8, 4), (21, 7, '$'), (22, 7, '$'),
        ('bloco', 27, 9, 6, 3), (29, 8, 'K'), (31, 8, 'n'),
        (38, 11, 'C'), (36, 8, 't'),
        ('esp', 44, 3),
        ('plat', 48, 8, 4), ('plat', 53, 5, 5), (54, 4, '$'), (55, 4, 'h'), (56, 4, '$'),
        (50, 11, 'J'), (58, 3, 'V'), (60, 11, 'a'),
    ])),
    # T3 — ruínas de uma cidade queimada (combate avançado, duas torres)
    S(E8[:2] + [
        "            #####                   #####            ",
        "            #www#       V           #www#            ",
        "   ====     #wvw#                   #wvw#     ====   ",
        "            #wUw#   =======         #whw#            ",
        "      ===   =====              ==== =====   ===      ",
        "                    K                                ",
        "   t         A            u           A          t   ",
        "      S          W              W          K         ",
        "  i                                                  ",
        " a     u      a           u        a        u     L  ",
    ]),
    # T3b — sala secreta nas ruínas (parede falsa)
    S(E8 + [
        "                ###########         ",
        "     t    ###   z    $    #    t    ",
        "          ###   z         #         ",
        "   a      ###   z    C    #     u   ",
    ]),
    # T4 — escadaria de rocha queimada: sobe até um baú no topo e desce enfrentando o grupo
    S(grid(60, [
        ('bloco', 6, 9, 4, 3), ('bloco', 12, 7, 4, 5), ('bloco', 18, 5, 5, 7),
        (13, 6, 'S'), (20, 4, 'T'), (22, 4, 'n'), (19, 1, 'V'),
        ('plat', 26, 6, 4), (27, 5, '$'), ('plat', 32, 8, 4), (33, 7, '$'),
        (28, 11, 'u'), (34, 11, 'J'),
        ('esp', 38, 3),
        (43, 11, 'W'), (46, 2, 'V'),
        ('bloco', 47, 9, 5, 3), (49, 8, 'A'), ('plat', 53, 6, 4), (54, 5, '$'), (55, 5, '$'),
        (57, 11, 'K'),
    ])),
    # T5 — portão do Santuário: último estandarte, um baú e a saída
    S(grid(48, [
        (2, 11, 'C'), (4, 8, 't'), (8, 11, 'a'),
        ('plat', 12, 8, 5), (14, 7, 'T'),
        (18, 11, 'S'), (22, 3, 'V'), (24, 11, 'u'),
        ('bloco', 27, 9, 3, 3), (28, 8, 'A'),
        (33, 11, 'J'), (36, 8, 't'), (40, 11, 'o'),
        (44, 11, 'X'),
    ])),
]

# ======================================================================= SANTUÁRIO FINAL
santuario = [
    # S1 — escadaria e colunas
    S([
        "",
        "",
        "                                ======         ",
        "                         ====== wwwwww         ",
        "                  ====== wwwwww wwvwww   o     ",
        "          ======  wwwwww wwvwww wwwwww         ",
        "    o     wwwwww  wwvwww wwwwww wwwwww   K     ",
        "          wwvwww  wwwwww wwwwww wwwwww         ",
        "          wwwwww  wwwwww wwwwww wwwwww  ####   ",
        "          wwwwww  wwwwww wwwwww wwwwww  ####   ",
        "          wwwwww  wwwwww wwwwww wwwwww  ####   ",
        " P i  o   wwwwww  wwSwww wVwwww wwWwww  ####  C",
    ]),
    # S2 — galeria de runas (últimos desafios)
    S([
        "",
        "                                  ===                 ",
        "                    =====                  =====      ",
        "          ===                                         ",
        "    o                      V            o             ",
        "               K                                      ",
        "     ====              =====       ===        ====    ",
        "                                                      ",
        "   t        o       A           t         A        t  ",
        "                      ====                            ",
        "          W                        K         V        ",
        "  i L       S      ^^^^^^^^^^             W       o   ",
    ]),
    # S2b — câmara secreta do santuário (parede falsa)
    S(E8 + [
        "                ###########         ",
        "     o    ###   z    $    #    o    ",
        "          ###   z         #         ",
        "   i      ###   z    C    #         ",
    ]),
    # S3 — altar do Sol Partido: arena do Cavaleiro Corrompido
    S([
        "          #                                             #   ",
        "          #                                             #   ",
        "          #                       o                     #   ",
        "          #                                             #   ",
        "          #     t           o           o         t     #   ",
        "          #                                             #   ",
        "          #                                             #   ",
        "          #        =====                   =====        #   ",
        "          D                                             D   ",
        "          D                                             D   ",
        "          D                                             D   ",
        "  i C     D    R                   B                    D  X",
    ]),
]


# ======================================================================= ARENA DE DESAFIO
# Ondas de inimigos sem fim; o recorde fica salvo. Sem chefe e sem saída.
arena = [
    S([
        "#                                                    #",
        "#                                                    #",
        "#                                                    #",
        "#     t              t           t              t    #",
        "#                                                    #",
        "#        =======                      =======        #",
        "#                                                    #",
        "#                    ============                    #",
        "#                                                    #",
        "#                                                    #",
        "#                                                    #",
        "#                         P                          #",
    ]),
]


def fix_floor_pickups(rows):
    return rows


def settle(rows):
    """Objetos (placas, estandartes, baús, chaves...) descem até apoiar no chão, como no jogo."""
    rows = [list(r) for r in rows]
    H = len(rows)
    for y in range(H - 2, -1, -1):
        for x in range(len(rows[y])):
            if rows[y][x] in 'iLCTkhX':
                yy = y
                while yy + 1 < H and rows[yy + 1][x] == ' ':
                    yy += 1
                if yy != y:
                    rows[yy][x] = rows[y][x]
                    rows[y][x] = ' '
    return [''.join(r) for r in rows]


def pad_exit(rows, n=16):
    """Espaço depois da saída (X): a câmera para na borda do mapa, então sem isso o arco
    de saída ficava colado na beira da tela (pedido do Léo, 16/12/2026)."""
    if not any('X' in r for r in rows):
        return rows
    w = max(len(r) for r in rows)
    rows = [r.ljust(w) for r in rows]
    return [r + (r[-1] if r[-1] == '#' else ' ') * n for r in rows]


def write(name, rows):
    w = max(len(r) for r in rows)
    rows = pad_exit(settle([r.ljust(w) for r in rows]))
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name + '.txt'), 'w').write('\n'.join(rows) + '\n')
    print(name, w, 'x', len(rows))


def floresta_extras(rows):
    """Floresta no estilo da arte de referência (16/12/2026): cachoeiras (~), raios de luz (l),
    subida nova até uma pedra alta, 4 Fragmentos da Luz (1) e plantas penduradas (Q)."""
    rows = [list(r) for r in rows]

    def put(x, y, ch):
        assert rows[y][x] == ' ', (x, y, rows[y][x])
        rows[y][x] = ch

    for x in (27, 66, 92, 135, 176):
        put(x, 6, '~')
    for x in (8, 48, 84, 122, 150, 190):
        put(x, 0, 'l')
    for i, c in enumerate('===='):
        put(66 + i, 20, c)
    for i, c in enumerate('====='):
        put(72 + i, 17, c)
    for i, c in enumerate('===='):
        put(78 + i, 14, c)
    for i, c in enumerate('####'):
        put(82 + i, 11, c)
    for (x, y) in ((83, 10), (116, 11), (70, 27), (165, 21)):
        put(x, y, '1')
    for (x, y) in ((15, 21), (31, 21), (98, 15), (74, 18)):
        put(x, y, 'Q')
    return [''.join(r) for r in rows]


if __name__ == '__main__':
    write('floresta', floresta_extras(assemble(floresta)))
    rows = assemble(minas)
    rows = ['#' * len(rows[0]) if r < 12 else rows[r] for r in range(len(rows))]
    write('minas', rows)
    write('fortaleza', assemble(fortaleza))
    write('terras', assemble(terras))
    write('santuario', assemble(santuario))
    write('arena', assemble(arena))
