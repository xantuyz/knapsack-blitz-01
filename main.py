import os


def solve_capacity(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        for c in range(W, w - 1, -1):
            nv = dp[c - w] + v
            if nv > dp[c]:
                dp[c] = nv
    return dp[W]


def solve_value(items, W, sumV):
    # items sorted ascending by value; dp[s] = min weight for exactly value s
    INF = W + 1
    dp = [INF] * (sumV + 1)
    dp[0] = 0
    s = 0
    for w, v in items:
        for x in range(s, -1, -1):
            nw = dp[x] + w
            if nw < dp[x + v]:
                dp[x + v] = nw
        s += v
    for x in range(sumV, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def _prune(packed, B, mask):
    fr = []
    best = -1
    prev_w = -1
    prev_v = 0
    for p in packed:
        w = p >> B
        if w == prev_w:
            prev_v = p & mask
        else:
            if prev_w >= 0 and prev_v > best:
                fr.append((prev_w, prev_v))
                best = prev_v
            prev_w = w
            prev_v = p & mask
    if prev_w >= 0 and prev_v > best:
        fr.append((prev_w, prev_v))
    return fr


def solve_mitm(items, W):
    n = len(items)
    half = n // 2
    tot_v = 0
    for _, v in items:
        tot_v += v
    B = tot_v.bit_length()
    mask = (1 << B) - 1
    lim = (W + 1) << B
    left = [0]
    for w, v in items[:half]:
        p = (w << B) | v
        t = lim - p
        left.extend([x + p for x in left if x < t])
    right = [0]
    for w, v in items[half:]:
        p = (w << B) | v
        t = lim - p
        right.extend([x + p for x in right if x < t])
    left.sort()
    right.sort()
    L = _prune(left, B, mask)
    R = _prune(right, B, mask)
    best = 0
    j = len(R) - 1
    for wl, vl in L:
        room = W - wl
        while R[j][0] > room:
            j -= 1
        s = vl + R[j][1]
        if s > best:
            best = s
    return best


def _reduce_buckets(use, W):
    buckets = {}
    for w, v in use:
        b = buckets.get(w)
        if b is None:
            buckets[w] = [v]
        else:
            b.append(v)
    out = []
    for w, vals in buckets.items():
        vals.sort(reverse=True)
        k = W // w
        if len(vals) > k:
            vals = vals[:k]
        for v in vals:
            out.append((w, v))
    return out


def solve_case(items, W):
    tot_w = 0
    tot_v = 0
    use = []
    for w, v in items:
        if w <= W and v:
            use.append((w, v))
            tot_w += w
            tot_v += v
    n = len(use)
    if n == 0:
        return 0
    if tot_w <= W:
        return tot_v
    if W <= 128 and n > 2 * W:
        use = _reduce_buckets(use, W)
        n = len(use)
        tot_w = 0
        tot_v = 0
        for w, v in use:
            tot_w += w
            tot_v += v
        if n == 0:
            return 0
        if tot_w <= W:
            return tot_v
    if n == 1:
        return use[0][1]
    if n == 2:
        w1, v1 = use[0]
        w2, v2 = use[1]
        best = v1 if v1 > v2 else v2
        if w1 + w2 <= W:
            s = v1 + v2
            if s > best:
                best = s
        return best
    # Exact work counts, compared in common units (x100 to stay in integers).
    # Calibrated on CPython 3.12 (dev/calibrate.py): a capacity-DP update costs
    # ~100 ns, a value-DP update ~1.15x that, and one MITM score unit
    # (4*(a+b) + 0.15*(a*log2 a + b*log2 b) in the original units) costs
    # ~60 ns, i.e. 0.6x a capacity update. So MITM is scored at 0.6x the
    # original formula: 240*(a+b) + 9*((n//2)*a + (n-n//2)*b), all x100.
    cw = 0
    for w, v in use:
        cw += W - w + 1
    best_score = 100 * cw
    best_method = 0  # 0 capacity, 1 value, 2 mitm
    srt = None
    cv = None
    if n * tot_v <= 2000000:
        srt = sorted(use, key=lambda t: t[1])
        cv = 0
        s = 0
        for w, v in srt:
            cv += s + 1
            s += v
        sc = 115 * cv
        if sc < best_score:
            best_score = sc
            best_method = 1
    if n <= 30:
        a = 1 << (n // 2)
        b = 1 << (n - n // 2)
        sc = 240 * (a + b) + 9 * ((n // 2) * a + (n - n // 2) * b)
        if sc < best_score:
            best_method = 2
    if best_method == 0:
        return solve_capacity(use, W)
    if best_method == 1:
        return solve_value(srt, W, tot_v)
    return solve_mitm(use, W)


def main():
    names = os.listdir('/input')
    name = None
    for nm in names:
        if nm.endswith('.in'):
            name = nm
            break
    if name is None:
        name = names[0]
    with open('/input/' + name, 'rb') as f:
        data = f.read()
    it = iter(map(int, data.split()))
    t = next(it, 0)
    out = []
    for _ in range(t):
        n_in = next(it)
        W = next(it)
        items = [(next(it), next(it)) for _ in range(n_in)]
        out.append(str(solve_case(items, W)))
    os.makedirs('/output', exist_ok=True)
    oname = name[:-3] + '.out' if name.endswith('.in') else name + '.out'
    fd = os.open('/output/' + oname, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.fchmod(fd, 0o644)
        os.write(fd, ('\n'.join(out) + '\n').encode())
    finally:
        os.close(fd)


if __name__ == "__main__":
    main()
