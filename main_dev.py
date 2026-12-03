\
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
Z = 100000
TT = {}
J = [[0, 0] for _ in range(128)]
Y = [0] * 2048
N = [0]
L = [0]
A = [False]
\
\
def _lin(b, w, k, side):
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
_H=4
_Q='hvx\x95\x87\x89\x89\x858\x87\x87\x8a\x88\x88\x88\x88ji»\x8a«ªË·\x8bº»©ª«ª¨\x88\x88©\x9a\x9a\x8a¨y\x95i\x87x\x86y#\x98wwx\x89x\x87\x87uwwww\x97v§if\x87eyh\x96\x877©Xzdi\x97\x88\x88\x87\x98\x97w§\x89\x86X¦\x86\x96g\x88v\x89z\x88\x88i\x8aG§\x98\x89)¹\x97©¹¸w\x9a\x96U\x96e\x89g\x94f\x9aViWyhjzxjcheUfygxXhwz\x88\x88v\x97u\x96h\x97\x88xhuw\x86g\x87g\x85\x88\x88\x98\x8a¸\x98x\x97wwU\x87|\x98ùy¨\x99\x97\x88\x98\x87\x99\x89\x97\x89¹¹É\x8cØ¸edvewhg\x87f\x87u\x96uU\x88\x88\x97\x86\x84\x87\x86wgy\x94HUJUfU\x8a\x88\x88w\x87§\x88z\x99ª\x98ª\x99\x9a©½¹X\x89higzi\x8bx\x97\x88gWwH\x99'
_B=_Q.encode('latin-1')
_B1=[0, 0, 0, 7]
_T=[0]*128
for _i in range(128):
 _v=0
 for _h in range(_H): _v|=((_B[(_h*128+_i)//2]>>(4*(1-(_i&1))))&15)<<(16*_h)
 _T[_i]=_v
_A0=sum((2048+_B1[_h])<<(16*_h) for _h in range(_H))
_W2=[-127, -117, -118, -83]
_B2=650
_M2=59754
_D2=146638
def _corr(b,w,k,side):
    o=b if side==0 else w; e=w if side==0 else b; T=_T; W2=_W2
    a=_A0; n=0; r=31 if side else 0
    m=o&~k
    while m:
        l=m&-m; s=l.bit_length()-1; m^=l; a+=T[s^r]; n+=1
    m=o&k
    while m:
        l=m&-m; s=l.bit_length()-1; m^=l; a+=T[32+(s^r)]; n+=1
    m=e&~k
    while m:
        l=m&-m; s=l.bit_length()-1; m^=l; a+=T[64+(s^r)]; n+=1
    m=e&k
    while m:
        l=m&-m; s=l.bit_length()-1; m^=l; a+=T[96+(s^r)]; n+=1
    sc=0; off=2048+8*n
    for h in range(_H):
        v=((a>>(16*h))&65535)-off
        sc+=(0 if v<0 else 127 if v>127 else v)*W2[h]
    return (sc+_B2)*_M2//_D2
def ev(b,w,k,side):
    return _lin(b,w,k,side)+_corr(b,w,k,side)
def gp(b, w, k, side, out):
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
def gn(b, w, k, side, out):
    n = gp(b, w, k, side, out)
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
    \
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
def dv(b, w, k, side, m):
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
def sr(b, w, k, side, depth, alpha, beta, ply, quiet, gply, cap):
    N[0] += 1
    if N[0] >= L[0]:
        A[0] = True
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
    moves = []
    n = gn(b, w, k, side, moves)
    if n == 0:
        return -Z + ply
    caps = moves[0] >> 10 & 0xFFFFFFFF != 0
    if depth <= 0 and not caps:
        return ev(b, w, k, side)
    scored = []
    for m in moves:
        c = m >> 10 & 0xFFFFFFFF
        if m == ttm:
            s = 1 << 60
        elif c:
            s = (1 << 50) + c.bit_count() * 16 + ((c & k).bit_count() * 8) + (m >> 42)
        elif m >> 42:
            s = 1 << 40
        elif m == J[ply][0]:
            s = (1 << 30) + 1
        elif m == J[ply][1]:
            s = 1 << 30
        else:
            s = Y[side * 1024 + (m & 1023)]
        scored.append((s, m))
    scored.sort(key=lambda p: p[0], reverse=True)
    a0 = alpha
    best = -Z - 1
    bm = scored[0][1]
    done = 0
    for i, (_, m) in enumerate(scored):
        c = m >> 10 & 0xFFFFFFFF
        nb, nw, nk = dv(b, w, k, side, m)
        q2 = 0 if c else quiet + 1
        if i == 0:
            sc = -sr(nb, nw, nk, side ^ 1, depth - 1, -beta, -alpha, ply + 1,\
                         q2, gply + 1, cap)
        else:
            sc = -sr(nb, nw, nk, side ^ 1, depth - 1, -alpha - 1, -alpha, ply + 1,\
                         q2, gply + 1, cap)
            if alpha < sc < beta:
                sc = -sr(nb, nw, nk, side ^ 1, depth - 1, -beta, -alpha, ply + 1,\
                             q2, gply + 1, cap)
        if A[0]:
            return 0
        done += 1
        if sc > best:
            best = sc
            bm = m
        if sc > alpha:
            alpha = sc
        if alpha >= beta:
            if not c and not (m >> 42):
                if J[ply][0] != m:
                    J[ply][1] = J[ply][0]
                    J[ply][0] = m
                Y[side * 1024 + (m & 1023)] += depth * depth + 1
            break
    if len(TT) > 300000:
        TT.clear()
    TT[key] = (best, depth, 3 if best <= a0 else 2 if best >= beta else 1, bm)
    return best
def pr(position):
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
def fh(b, w, k, side, m):
    \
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
                \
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
def cs(position, legal, budget, plies, maxplies):
    b, w, k, side, quiet = pr(position)
    if len(legal) == 1:
        return legal[0]
    moves = []
    gn(b, w, k, side, moves)
    if not moves:
        return legal[0]
    gply = plies
    cap = maxplies
    N[0] = 0
    L[0] = budget
    A[0] = False
    best = moves[0]
    order = moves[:]
    for depth in range(1, 13):
        A[0] = False
        alpha = -Z - 1
        scored = []
        for i, m in enumerate(order):
            nb, nw, nk = dv(b, w, k, side, m)
            c = m >> 10 & 0xFFFFFFFF
            q2 = 0 if c else quiet + 1
            if i == 0:
                sc = -sr(nb, nw, nk, side ^ 1, depth - 1, -Z - 1, -alpha, 1,\
                             q2, gply + 1, cap)
            else:
                sc = -sr(nb, nw, nk, side ^ 1, depth - 1, -alpha - 1, -alpha, 1,\
                             q2, gply + 1, cap)
                if sc > alpha:
                    sc = -sr(nb, nw, nk, side ^ 1, depth - 1, -Z - 1, -alpha, 1,\
                                 q2, gply + 1, cap)
            if A[0]:
                break
            scored.append((sc, m))
            if sc > alpha:
                alpha = sc
        if A[0] or not scored:
            break
        scored.sort(key=lambda x: -x[0])
        order = [m for _, m in scored]
        best = order[0]
        if scored[0][0] >= Z - 128:
            break
    path = fh(b, w, k, side, best)
    txt = "".join(F[FL[s]] + str(RK[s] + 1) for s in path)
    for mv in legal:
        if mv == txt:
            return mv
    for mv in legal:
        if mv[:2] == txt[:2] and mv[-2:] == txt[-2:]:
            return mv
    return legal[0]
def pt(path, body):
    if not U:
        sys.exit("MAKEFUN_ENV_URL is not set")
    req = Request(U + path, data=json.dumps(body).encode(),\
                  headers={"content-type": "application/json"})
    try:
        with urlopen(req) as r:
            return json.load(r)
    except HTTPError as e:
        sys.exit(f"{path}: HTTP {e.code}")
def main():
    budget = 20000
    while True:
        g = pt("/game", {})
        if g["status"] == "done":
            break
        while g["status"] == "your_move":
            try:
                mv = cs(g["position"], g["legal_moves"], budget, g["plies"], g["max_plies"])
            except Exception:
                mv = g["legal_moves"][0]
            g = pt("/move", {"game": g["game"], "move": mv})
        print(f"game {g['game']}: {g['outcome']} by {g['reason']}", file=sys.stderr)
    print(f"done: {g.get('wins')}W {g.get('draws')}D {g.get('losses')}L", file=sys.stderr)
if __name__ == "__main__":
    main()
