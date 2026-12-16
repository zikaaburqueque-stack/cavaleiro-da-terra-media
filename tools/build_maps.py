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
terras = [
    # T1 — planície de cinzas
    S(E8 + [
        "                                   ====         ",
        "      a            V                         a  ",
        "             ====          a           V        ",
        " P  i    u        J     W        J   u     S   a",
    ]),
    # T2 — crateras e espinhos de cinza
    S([
        "",
        "",
        "",
        "",
        "            V                       V              ",
        "",
        "       ====    ====    ====    ====    ====         ",
        "",
        "",
        "  C       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^   $  ",
        "##########################################################",
        "##########################################################",
    ], ground=True),
    # T3 — ruínas de uma cidade queimada (combate avançado)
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
    # T4 — saída para o Santuário
    S(E8 + [
        "                      t                    ",
        "        ====                    ====       ",
        "                 V                         ",
        "  C   o      W        a     K       o    X ",
    ]),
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
