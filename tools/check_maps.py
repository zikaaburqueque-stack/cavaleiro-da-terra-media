"""Verifica se cada mapa pode ser atravessado: do início (P) até a saída (X), passando por
estandartes, baús, chaves, pedras de memória e segredos. Simula andar, cair, pular
(até 4 blocos de altura e 5 de distância), escadas e elevadores."""
import math, os, sys
from collections import deque
D = os.path.join(os.path.dirname(__file__), '..', 'data', 'levels')
SOLID = set('#G')
def load(n):
    rows = open(os.path.join(D, n + '.txt')).read().rstrip('\n').split('\n')
    w = max(map(len, rows)); return [r.ljust(w) for r in rows]
DJ = {'vila': False, 'floresta': False}


def check(name, gates_open=True):
    dj = DJ.get(name, True)
    m = load(name); H, W = len(m), len(m[0])
    def c(x, y):
        if y < 0: return ' '
        if y >= H or x < 0 or x >= W: return '#'
        ch = m[y][x]
        if ch == 'G' and gates_open: return ' '
        if ch == 'D': return ' '
        return ch
    def solid(x, y): return c(x, y) in SOLID or c(x, y) == '#'
    def floor(x, y): return c(x, y + 1) in '#=G' or (c(x, y + 1) == 'H' and c(x, y) != 'H') or (x, y) in vfloor
    def free(x, y): return not solid(x, y) and not solid(x, y - 1)
    def stand(x, y): return free(x, y) and c(x, y) != '^' and (floor(x, y) or c(x, y) == 'H' or c(x, y + 1) == 'H')
    elev = {}
    vfloor = set()
    for y in range(H):
        for x in range(W):
            if m[y][x] == 'E':
                ty = y
                while ty > 0 and m[ty][x] != 'e' and not (x + 1 < W and m[ty][x + 1] == 'e') and not (x > 0 and m[ty][x - 1] == 'e'):
                    ty -= 1
                elev[(x, y)] = ty
    for (ex, ey), ty in list(elev.items()):
        for k in range(-1, 2):
            for yy in range(ty - 1, ey + 1):
                vfloor.add((ex + k, yy))
    start = None
    for y in range(H):
        for x in range(W):
            if m[y][x] == 'P': start = (x, y)
    seen = {start}; q = deque([start])
    def fall(x, y):
        while y < H - 1 and not floor(x, y) and c(x, y) != 'H' and c(x, y + 1) != 'H':
            y += 1
        return (x, y)
    while q:
        x, y = q.popleft()
        nxt = []
        for dx in (-1, 1):
            if free(x + dx, y):
                f = fall(x + dx, y)
                if c(*f) != '^': nxt.append(f)  # cair nos espinhos não vale
        if c(x, y) == 'H' or c(x, y + 1) == 'H':
            if free(x, y - 1) or c(x, y - 1) == 'H': nxt.append((x, y - 1))
            if c(x, y + 1) == 'H': nxt.append((x, y + 1))
        if c(x, y + 1) == '=' : nxt.append(fall(x, y + 1))
        for (ex, ey), ty in elev.items():
            if abs(ex - x) <= 1 and ey == y: nxt.append((x, ty - 1 if ty < ey else ty))
            if abs(ex - x) <= 1 and y in (ty - 1, ty): nxt.append((x, ey))
        if floor(x, y) or c(x, y) == 'H':
            # pulo com física aproximada: o teto limita a altura e, com isso, a distância
            head = 0
            while head < 5 and free(x, y - 1 - head):
                head += 1
            while dj and head < 9 and free(x, y - 1 - head):
                head += 1
            peak = min(148.0 if dj else 80.0, head * 16.0 + 4.0)
            for h in range(0, 9 if dj else 5):
                if h * 16 + 2 > peak:
                    break
                g = 1150.0
                air = math.sqrt(2 * peak / g) + math.sqrt(2 * max(0.0, peak - h * 16) / (g * 1.25))
                dxmax = min(8 if dj else 6, int(132.0 * air / 16.0))
                for dx in range(-dxmax, dxmax + 1):
                    tx, ty2 = x + dx, y - h
                    ok = all(free(x + (k if dx > 0 else -k), y - h) for k in range(0, abs(dx) + 1))
                    if ok and stand(tx, ty2):
                        nxt.append((tx, ty2))
                    if ok and h == 0:
                        f = fall(tx, ty2)
                        if c(*f) != '^': nxt.append(f)
        for n in nxt:
            if 0 <= n[0] < W and 0 <= n[1] < H and n not in seen and free(*n):
                seen.add(n); q.append(n)
    probs = []
    for y in range(H):
        for x in range(W):
            ch = m[y][x]
            if ch in 'CTUkLhXiB':
                if not any((x + dx, y + dy) in seen for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                    probs.append(f"{ch} em ({x},{y}) inalcançável")
    # plataformas que ninguém alcança (sem função)
    seen_pl = set()
    for y in range(H):
        x = 0
        while x < W:
            if m[y][x] == '=':
                x2 = x
                while x2 + 1 < W and m[y][x2 + 1] == '=':
                    x2 += 1
                if not any((k, y - 1) in seen for k in range(x, x2 + 1)):
                    probs.append(f"plataforma inalcançável em ({x}-{x2},{y})")
                x = x2 + 1
            else:
                x += 1
    print(name, 'OK' if not probs else 'PROBLEMAS', *probs[:20], sep='\n  ')
    return not probs
ok = all([check(n) for n in (sys.argv[1:] or ['vila', 'floresta', 'minas', 'fortaleza', 'terras', 'santuario'])])
sys.exit(0 if ok else 1)
