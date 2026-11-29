#!/usr/bin/env python3
"""Homophonic-substitution annealer over a 27-char alphabet (a-z + space).

Builds a quadgram model from a plain-English corpus, then runs simulated
annealing on a ciphertext given as a sequence of symbol ids (0..k-1).
Includes a synthetic self-test (encode English with random homophones and
check recovery) so we know whether the approach is viable at all.
"""
import re, sys, math, random
import numpy as np

CORPUS = "/home/r00tK1ngX/.hermes/cache/scratch/big.txt"
ALPHA = "abcdefghijklmnopqrstuvwxyz "
A = {c: i for i, c in enumerate(ALPHA)}
K = len(ALPHA)


def normalize(t):
    t = t.lower()
    t = re.sub(r"[^a-z]+", " ", t)
    t = re.sub(r"\s+", " ", t)
    return t


def build_quadgrams(path):
    txt = normalize(open(path, encoding="utf-8", errors="ignore").read())
    ids = np.array([A[c] for c in txt if c in A], dtype=np.int32)
    idx = (ids[:-3] * K**3 + ids[1:-2] * K**2 + ids[2:-1] * K + ids[3:])
    counts = np.bincount(idx, minlength=K**4).astype(np.float64)
    # smoothing: add 0.01 to all
    counts += 0.01
    logp = np.log(counts / counts.sum()).astype(np.float64)
    return logp


class Annealer:
    def __init__(self, logp, cipher):
        self.logp = logp
        self.cipher = np.array(cipher, dtype=np.int32)
        self.n_sym = int(self.cipher.max()) + 1

    def score(self, mapping):
        t = mapping[self.cipher]
        idx = t[:-3] * K**3 + t[1:-2] * K**2 + t[2:-1] * K + t[3:]
        return self.logp[idx].sum() / (len(t) - 3)

    def run(self, iters=60000, t0=0.9, t1=0.02, seed=0):
        rng = random.Random(seed)
        mapping = np.array([rng.randrange(K) for _ in range(self.n_sym)], dtype=np.int32)
        cur = self.score(mapping)
        best, bestmap = cur, mapping.copy()
        for it in range(iters):
            T = t0 * (t1 / t0) ** (it / iters)
            s = rng.randrange(self.n_sym)
            old = mapping[s]
            new = rng.randrange(K)
            if new == old:
                continue
            mapping[s] = new
            sc = self.score(mapping)
            if sc >= cur or rng.random() < math.exp((sc - cur) / T):
                cur = sc
                if sc > best:
                    best, bestmap = sc, mapping.copy()
            else:
                mapping[s] = old
        return best, bestmap

    def text(self, mapping):
        return "".join(ALPHA[x] for x in mapping[self.cipher])


def readability(t):
    tri = ["the", "and", "ing", "her", "tha", "ent", "ion", "you", "not", "for", "hat", "his", "ere", "ate"]
    return sum(t.count(x) for x in tri)


def main():
    logp = build_quadgrams(CORPUS)
    print("model built", logp.shape, flush=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "test"
    if mode == "test":
        # synthetic homophonic: 69 symbols for 27 chars, random homophone per char
        txt = normalize(open(CORPUS, encoding="utf-8", errors="ignore").read())[50000:50000 + 1499]
        ids = [A[c] for c in txt if c in A][:1499]
        rng = random.Random(7)
        syms = list(range(69))
        rng.shuffle(syms)
        homophones = {}
        pool = list(range(69)); rng.shuffle(pool)
        homophones = {ch: [pool.pop(), pool.pop()] for ch in range(K)}
        while pool:
            homophones[rng.randrange(K)].append(pool.pop())
        ciph = [rng.choice(homophones[c]) for c in ids]
        an = Annealer(logp, ciph)
        best, m = an.run(iters=30000, seed=1)
        t = an.text(m)
        print("TEST score/char", round(best, 3), "readability", readability(t))
        print("truth:", txt[:80])
        print("got  :", t[:80], flush=True)
    else:
        data = np.load("/home/r00tK1ngX/.hermes/cache/scratch/cipher.npy")
        an = Annealer(logp, data)
        results = []
        for seed in range(1, 9):
            best, m = an.run(iters=120000, seed=seed)
            t = an.text(m)
            results.append((best, readability(t), seed, t))
            print("seed", seed, "score", round(best, 3), "read", readability(t), t[:60], flush=True)
        results.sort(reverse=True)
        best = results[0]
        print("BEST", round(best[0], 3), best[1])
        print(best[3])


if __name__ == "__main__":
    main()
