import os
import sys
sys.setrecursionlimit(10000)

_peers_cache = {}

def peers_for(n):
    peers = _peers_cache.get(n)
    if peers is None:
        peers = []
        for r in range(n):
            for c in range(n):
                ps = [r * n + cc for cc in range(n) if cc != c]
                ps += [rr * n + c for rr in range(n) if rr != r]
                peers.append(ps)
        _peers_cache[n] = peers
    return peers

def solve_puzzle(n, givens, ineq):
    size = n * n
    full = (1 << (n + 1)) - 2
    peers = peers_for(n)
    greater = [[] for _ in range(size)]  # greater[a] = cells b with a < b
    smaller = [[] for _ in range(size)]  # smaller[b] = cells a with a < b
    degree = [0] * size
    for a, b in ineq:
        greater[a].append(b)
        smaller[b].append(a)
        degree[a] += 1
        degree[b] += 1
    dom0 = [full] * size
    for i, v in enumerate(givens):
        if v:
            dom0[i] = 1 << v

    def propagate(dom, queue):
        inq = bytearray(size)
        for i in queue:
            inq[i] = 1
        head = 0
        while head < len(queue):
            i = queue[head]
            head += 1
            inq[i] = 0
            di = dom[i]
            if di == 0:
                return False
            if di & (di - 1) == 0:  # singleton: clear from row/column
                for j in peers[i]:
                    dj = dom[j]
                    if dj & di:
                        dj &= ~di
                        if dj == 0:
                            return False
                        dom[j] = dj
                        if not inq[j]:
                            inq[j] = 1
                            queue.append(j)
            # i < b: b must exceed min(i)
            if greater[i]:
                keep = full & ~((1 << (((di & -di).bit_length()))) - 1)
                # keep bits > min(di): min bit position is bit_length-1,
                # so clear bits up to and including it.
                for b in greater[i]:
                    db = dom[b]
                    nd = db & keep
                    if nd != db:
                        if nd == 0:
                            return False
                        dom[b] = nd
                        if not inq[b]:
                            inq[b] = 1
                            queue.append(b)
            # a < i: a must be below max(i)
            if smaller[i]:
                keep = (1 << (di.bit_length() - 1)) - 2
                for a in smaller[i]:
                    da = dom[a]
                    nd = da & keep
                    if nd != da:
                        if nd == 0:
                            return False
                        dom[a] = nd
                        if not inq[a]:
                            inq[a] = 1
                            queue.append(a)
        return True

    def search(dom):
        # MRV cell, tie-break by inequality degree
        best = -1
        best_key = None
        for i in range(size):
            c = dom[i].bit_count()
            if c > 1:
                key = (c, -degree[i])
                if best_key is None or key < best_key:
                    best_key = key
                    best = i
                    if c == 2 and degree[i] >= 4:
                        pass
        if best < 0:
            return dom
        m = dom[best]
        while m:
            bit = m & -m
            m ^= bit
            nd = dom[:]
            nd[best] = bit
            if propagate(nd, [best]):
                r = search(nd)
                if r is not None:
                    return r
        return None

    dom = dom0[:]
    queue = [i for i in range(size) if givens[i] or greater[i] or smaller[i]]
    if not propagate(dom, queue):
        return [0] * size
    sol = search(dom)
    return [d.bit_length() - 1 for d in sol]

def solve(data):
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]; pos += 1
    out = []
    for _ in range(t):
        n = nums[pos]; k = nums[pos + 1]; pos += 2
        givens = nums[pos:pos + n * n]; pos += n * n
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]; pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        sol = solve_puzzle(n, givens, ineq)
        for r in range(n):
            out.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    return ("\n".join(out) + "\n").encode()

def main():
    try:
        name = os.listdir("/input")[0]
    except (FileNotFoundError, IndexError):
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))
        return
    with open("/input/" + name, "rb") as f:
        data = f.read()
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + name.rsplit(".", 1)[0] + ".out", "wb") as f:
        f.write(solve(data))

if __name__ == "__main__":
    main()
