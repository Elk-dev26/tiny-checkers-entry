# 4KB checkers engine: bitboard alpha-beta, TT, killers/history, capture extension.
import json, os, sys
from urllib.request import Request, urlopen
from urllib.error import HTTPError
U = os.environ.get("MAKEFUN_ENV_URL", "")
F = "abcdefgh"
RK = [i >> 2 for i in range(32)]
FL = [(i & 3) * 2 + (i >> 2 & 1) for i in range(32)]
def _sq(r, f):
    return r * 4 + (f >> 1) if 0 <= r < 8 and 0 <= f < 8 else -1
DIRS = ((1, -1), (1, 1), (-1, -1), (-1, 1))
ST = [[_sq(RK[s] + dr, FL[s] + df) for dr, df in DIRS] for s in range(32)]
JP = [[_sq(RK[s] + 2 * dr, FL[s] + 2 * df) for dr, df in DIRS] for s in range(32)]
AD = (0, 0, 2, 4, 7, 11, 16, 0)
MP = []
KP = []
for s in range(32):
    r, f = RK[s], FL[s]
    MP.append(AD[r] + (3 if 2 <= r <= 5 and 2 <= f <= 5 else 0) - (f in (0, 7)) + (8 if r == 0 and f in (2, 6) else 4 if r == 0 and f == 4 else 0))
    KP.append(3 * (min(f, 7 - f) + min(r, 7 - r)) - 6)
def _msk(s, ds):
    m = 0
    for d in ds:
        t = ST[s][d]
        if t >= 0:
            m |= 1 << t
    return m
NBB = [_msk(s, (0, 1)) for s in range(32)]
NBW = [_msk(s, (2, 3)) for s in range(32)]
NBK = [_msk(s, (0, 1, 2, 3)) for s in range(32)]
MM = [[(1 << ST[s][d]) if ST[s][d] >= 0 else 0 for d in range(4)] for s in range(32)]
LM = [[(1 << JP[s][d]) if JP[s][d] >= 0 else 0 for d in range(4)] for s in range(32)]
BM = [100 + MP[s] for s in range(32)]
KV = 200
MOBW = 3
TRD = 96
BK = [KV + KP[s] for s in range(32)]
WM = [100 + MP[31 - s] for s in range(32)]
WK = [KV + KP[31 - s] for s in range(32)]
MATE = 100000
TT = {}
KIL = [[0, 0] for _ in range(128)]
HIS = [0] * 2048
NODES = [0]
LIMIT = [0]
ABORT = [False]


def ev(b, w, k, side):
    occ = b | w
    bk = b & k
    wk = w & k
    v = 0
    mob = 0
    m = b ^ bk
    while m:
        l = m & -m
        s = l.bit_length() - 1
        m ^= l
        v += BM[s]
        mob += (NBB[s] & ~occ).bit_count()
    m = bk
    while m:
        l = m & -m
        s = l.bit_length() - 1
        m ^= l
        v += BK[s]
        mob += (NBK[s] & ~occ).bit_count()
    m = w ^ wk
    while m:
        l = m & -m
        s = l.bit_length() - 1
        m ^= l
        v -= WM[s]
        mob -= (NBW[s] & ~occ).bit_count()
    m = wk
    while m:
        l = m & -m
        s = l.bit_length() - 1
        m ^= l
        v -= WK[s]
        mob -= (NBK[s] & ~occ).bit_count()
    n = occ.bit_count()
    mat = 100 * (b.bit_count() - w.bit_count()) + (KV - 100) * (bk.bit_count() - wk.bit_count())
    t = mat * (24 - n)
    sc = v + MOBW * mob + (t // TRD if t >= 0 else -((-t) // TRD))
    return sc if side == 0 else -sc


def gencap(b, w, k, side, out):
    us = b if side == 0 else w
    them = w if side == 0 else b
    occ = b | w
    mf = 0 if side == 0 else 2
    crown = 7 if side == 0 else 0
    n = 0
    p = us
    while p:
        l = p & -p
        s = l.bit_length() - 1
        p ^= l
        king = k >> s & 1
        d0 = 0 if king else mf
        d1 = 3 if king else mf + 1
        for d in range(d0, d1 + 1):
            mm = MM[s][d]
            if not mm:
                continue
            if them & mm:
                lm = LM[s][d]
                if lm and not (occ & lm):
                    n = _jmp(s, s, king, d0, d1, occ ^ l, them, 0, crown, out, n)
                    break
    return n


def anymove(b, w, k, side):
    us = b if side == 0 else w
    occ = b | w
    bk = us & k
    m = bk
    while m:
        l = m & -m
        s = l.bit_length() - 1
        m ^= l
        if NBK[s] & ~occ:
            return True
    m = us ^ bk
    nb = NBB if side == 0 else NBW
    while m:
        l = m & -m
        s = l.bit_length() - 1
        m ^= l
        if nb[s] & ~occ:
            return True
    return False


def gen(b, w, k, side, out):
    n = gencap(b, w, k, side, out)
    if n:
        return n
    us = b if side == 0 else w
    occ = b | w
    mf = 0 if side == 0 else 2
    crown = 7 if side == 0 else 0
    q = 0
    p = us
    while p:
        l = p & -p
        s = l.bit_length() - 1
        p ^= l
        king = k >> s & 1
        d0 = 0 if king else mf
        d1 = 3 if king else mf + 1
        for d in range(d0, d1 + 1):
            mm = MM[s][d]
            if mm and not (occ & mm):
                out.append(s | ST[s][d] << 5 | ((1 << 42) if (not king and RK[ST[s][d]] == crown) else 0))
                q += 1
    return q


def _jmp(start, s, king, d0, d1, occ, them, taken, crown, out, n):
    # a jump sequence is a move only where it cannot go on (or crowns)
    any_j = False
    for d in range(d0, d1 + 1):
        mm = MM[s][d]
        if not mm or not (them & mm) or taken & mm:
            continue
        lm = LM[s][d]
        if not lm or (occ & lm):
            continue
        land = JP[s][d]
        nt = taken | mm
        any_j = True
        if (not king) and RK[land] == crown:
            out.append(start | land << 5 | nt << 10 | (1 << 42))
            n += 1
        else:
            n = _jmp(start, land, king, d0, d1, occ ^ mm, them, nt, crown, out, n)
    if not any_j and taken:
        out.append(start | s << 5 | taken << 10)
        n += 1
    return n


def domove(b, w, k, side, m):
    f = m & 31
    t = m >> 5 & 31
    caps = m >> 10 & 0xFFFFFFFF
    if side == 0:
        nb = b ^ (1 << f) | (1 << t)
        nw = w & ~caps
    else:
        nw = w ^ (1 << f) | (1 << t)
        nb = b & ~caps
    nk = k & ~(1 << f)
    if (k >> f & 1) or m >> 42:
        nk |= 1 << t
    return nb, nw, nk


def qsearch(b, w, k, side, alpha, beta, ply, gply, cap):
    NODES[0] += 1
    if NODES[0] >= LIMIT[0]:
        ABORT[0] = True
        return 0
    if gply >= cap:
        return 0
    if ply >= 128:
        return ev(b, w, k, side)
    stand = ev(b, w, k, side)
    if stand >= beta:
        return beta
    if stand > alpha:
        alpha = stand
    moves = []
    n = gencap(b, w, k, side, moves)
    if n == 0:
        if not anymove(b, w, k, side):
            return -MATE + ply
        return alpha
    moves.sort(key=lambda m: (m >> 10).bit_count(), reverse=True)
    for m in moves:
        nb, nw, nk = domove(b, w, k, side, m)
        sc = -qsearch(nb, nw, nk, side ^ 1, -beta, -alpha, ply + 1, gply + 1, cap)
        if ABORT[0]:
            return 0
        if sc > alpha:
            alpha = sc
            if alpha >= beta:
                break
    return alpha


def search(b, w, k, side, depth, alpha, beta, ply, quiet, gply, cap):
    NODES[0] += 1
    if NODES[0] >= LIMIT[0]:
        ABORT[0] = True
        return 0
    if quiet >= 40:
        return 0
    if gply >= cap:
        return 0
    if ply >= 128:
        return ev(b, w, k, side)
    left = cap - gply
    lk = left + 1 if left <= 128 else 0
    key = b | (w << 32) | (k << 64) | (side << 96) | (quiet << 97) | (lk << 103)
    ent = TT.get(key)
    ttm = -1
    if ent is not None and ent[1] >= depth:
        s = ent[0]
        if ent[2] == 1 or (ent[2] == 2 and s >= beta) or (ent[2] == 3 and s <= alpha):
            return s
        ttm = ent[3]
    if depth <= 0:
        return qsearch(b, w, k, side, alpha, beta, ply, gply, cap)
    if depth == 1:
        e = ev(b, w, k, side)
        if e + 120 < alpha:
            return qsearch(b, w, k, side, alpha, beta, ply, gply, cap)
    moves = []
    n = gen(b, w, k, side, moves)
    if n == 0:
        return -MATE + ply
    caps = moves[0] >> 10 & 0xFFFFFFFF != 0
    fut = False
    fe = 0
    if depth == 2 and not caps:
        fe = ev(b, w, k, side)
        if fe + 250 <= alpha:
            fut = True
    # order: TT move, captures by value, crowns, killers, history
    scored = []
    for m in moves:
        c = m >> 10 & 0xFFFFFFFF
        if m == ttm:
            s = 1 << 60
        elif c:
            s = (1 << 50) + c.bit_count() * 16 + ((c & k).bit_count() * 8) + (m >> 42)
        elif m >> 42:
            s = 1 << 40
        elif m == KIL[ply][0]:
            s = (1 << 30) + 1
        elif m == KIL[ply][1]:
            s = 1 << 30
        else:
            s = HIS[side * 1024 + (m & 1023)]
        scored.append((s, m))
    scored.sort(reverse=True)
    a0 = alpha
    best = -MATE - 1
    bm = scored[0][1]
    done = 0
    for i, (_, m) in enumerate(scored):
        c = m >> 10 & 0xFFFFFFFF
        if fut and not c and not (m >> 42):
            continue
        nb, nw, nk = domove(b, w, k, side, m)
        q2 = 0 if c else quiet + 1
        if i == 0:
            sc = -search(nb, nw, nk, side ^ 1, depth - 1, -beta, -alpha, ply + 1,
                         q2, gply + 1, cap)
        else:
            if not c and not (m >> 42) and depth >= 4 and i >= 4:
                red = depth - 3
            elif not c and not (m >> 42) and depth >= 3 and i >= 3:
                red = depth - 2
            else:
                red = depth - 1
            sc = -search(nb, nw, nk, side ^ 1, red, -alpha - 1, -alpha, ply + 1,
                         q2, gply + 1, cap)
            if alpha < sc < beta:
                sc = -search(nb, nw, nk, side ^ 1, depth - 1, -beta, -alpha, ply + 1,
                             q2, gply + 1, cap)
        if ABORT[0]:
            return 0
        done += 1
        if sc > best:
            best = sc
            bm = m
        if sc > alpha:
            alpha = sc
        if alpha >= beta:
            if not c and not (m >> 42):
                if KIL[ply][0] != m:
                    KIL[ply][1] = KIL[ply][0]
                    KIL[ply][0] = m
                HIS[side * 1024 + (m & 1023)] += depth * depth + 1
            break
    if done == 0:
        return fe
    if len(TT) > 300000:
        TT.clear()
    TT[key] = (best, depth, 3 if best <= a0 else 2 if best >= beta else 1, bm)
    return best


def parse(position):
    txt, sd, q = position.split()
    b = w = k = 0
    for i, ch in enumerate(txt):
        if ch == ".":
            continue
        if ch == "b":
            b |= 1 << i
        elif ch == "B":
            b |= 1 << i
            k |= 1 << i
        elif ch == "w":
            w |= 1 << i
        else:
            w |= 1 << i
            k |= 1 << i
    return b, w, k, 0 if sd == "b" else 1, int(q)


def find_path(b, w, k, side, m):
    # reconstruct the jump path for packed move m (root only)
    f = m & 31
    t = m >> 5 & 31
    caps = m >> 10 & 0xFFFFFFFF
    if not caps:
        return (f, t)
    occ = b | w
    them = w if side == 0 else b
    king = k >> f & 1
    mf = 0 if side == 0 else 2
    d0 = 0 if king else mf
    d1 = 3 if king else mf + 1
    crown = 7 if side == 0 else 0
    stack = [(f, occ ^ (1 << f), 0, (f,))]
    while stack:
        s, oc, taken, path = stack.pop()
        for d in range(d0, d1 + 1):
            mid = ST[s][d]
            if mid < 0 or not (them >> mid & 1) or taken >> mid & 1:
                continue
            land = JP[s][d]
            if land < 0 or (oc >> land & 1):
                continue
            nt = taken | (1 << mid)
            if land == t and nt == caps:
                # the sequence must end here: no further jump from land
                further = False
                for d2 in range(d0, d1 + 1):
                    mid2 = ST[land][d2]
                    if mid2 < 0 or not (them >> mid2 & 1) or nt >> mid2 & 1:
                        continue
                    land2 = JP[land][d2]
                    if land2 >= 0 and not (oc >> land2 & 1):
                        further = True
                        break
                if not further or (not king and RK[land] == crown):
                    return path + (land,)
            if king or RK[land] != crown:
                stack.append((land, oc ^ (1 << mid), nt, path + (land,)))
    return (f, t)


def choose(position, legal, budget, plies, maxplies):
    b, w, k, side, quiet = parse(position)
    if len(legal) == 1:
        return legal[0]
    moves = []
    gen(b, w, k, side, moves)
    if not moves:
        return legal[0]
    gply = plies
    cap = maxplies
    NODES[0] = 0
    LIMIT[0] = budget
    ABORT[0] = False
    best = moves[0]
    order = moves[:]
    for depth in range(1, 13):
        ABORT[0] = False
        alpha = -MATE - 1
        scored = []
        for i, m in enumerate(order):
            nb, nw, nk = domove(b, w, k, side, m)
            c = m >> 10 & 0xFFFFFFFF
            q2 = 0 if c else quiet + 1
            if i == 0:
                sc = -search(nb, nw, nk, side ^ 1, depth - 1, -MATE - 1, -alpha, 1,
                             q2, gply + 1, cap)
            else:
                sc = -search(nb, nw, nk, side ^ 1, depth - 1, -alpha - 1, -alpha, 1,
                             q2, gply + 1, cap)
                if sc > alpha:
                    sc = -search(nb, nw, nk, side ^ 1, depth - 1, -MATE - 1, -alpha, 1,
                                 q2, gply + 1, cap)
            if ABORT[0]:
                break
            scored.append((sc, m))
            if sc > alpha:
                alpha = sc
        if ABORT[0] or not scored:
            break
        scored.sort(key=lambda x: -x[0])
        order = [m for _, m in scored]
        best = order[0]
        if scored[0][0] >= MATE - 128:
            break
    path = find_path(b, w, k, side, best)
    txt = "".join(F[FL[s]] + str(RK[s] + 1) for s in path)
    for mv in legal:
        if mv == txt:
            return mv
    # fallback: match by from/to
    for mv in legal:
        if mv[:2] == txt[:2] and mv[-2:] == txt[-2:]:
            return mv
    return legal[0]


def post(path, body):
    if not U:
        sys.exit("MAKEFUN_ENV_URL is not set")
    req = Request(U + path, data=json.dumps(body).encode(),
                  headers={"content-type": "application/json"})
    try:
        with urlopen(req) as r:
            return json.load(r)
    except HTTPError as e:
        sys.exit(f"{path}: HTTP {e.code}")


def main():
    budget = 20000
    while True:
        g = post("/game", {})
        if g["status"] == "done":
            break
        while g["status"] == "your_move":
            try:
                mv = choose(g["position"], g["legal_moves"], budget, g["plies"], g["max_plies"])
            except Exception:
                mv = g["legal_moves"][0]
            g = post("/move", {"game": g["game"], "move": mv})
        print(f"game {g['game']}: {g['outcome']} by {g['reason']}", file=sys.stderr)
    print(f"done: {g.get('wins')}W {g.get('draws')}D {g.get('losses')}L", file=sys.stderr)


if __name__ == "__main__":
    main()
