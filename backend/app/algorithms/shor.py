"""Educational Shor factoring for small composites.

The period-finding distribution is computed exactly with NumPy FFTs. The cost grows
exponentially with the size of N, so this demonstrates the algorithm and is not a
cryptographic attack.
"""
from __future__ import annotations

from math import ceil, gcd, log2

import numpy as np

from app.core.errors import QuantumError

MAX_N = 127


def _is_prime(n: int) -> bool:
    return n > 1 and all(n % i for i in range(2, int(n**0.5) + 1))


def _is_prime_power(n: int) -> bool:
    for k in range(2, n.bit_length() + 1):
        p = round(n ** (1 / k))
        if p**k == n and _is_prime(p):
            return True
    return False


def validate(n: int) -> None:
    if not 15 <= n <= MAX_N:
        raise QuantumError(f"N must be between 15 and {MAX_N}")
    if n % 2 == 0 or _is_prime(n) or _is_prime_power(n):
        raise QuantumError("N must be an odd composite that is not a prime power")


def period_distribution(a: int, n: int) -> np.ndarray:
    q = 2 ** ceil(log2(n * n))
    values = np.empty(q, dtype=np.int64)
    v = 1
    for x in range(q):
        values[x] = v
        v = (v * a) % n
    probs = np.zeros(q)
    for residue in np.unique(values):
        amplitudes = np.fft.fft((values == residue) / q)
        probs += np.abs(amplitudes) ** 2
    return probs


def convergent_denominators(y: int, q: int) -> list[int]:
    out: list[int] = []
    k_prev, k = 1, 0
    num, den = y, q
    while den:
        a = num // den
        k_prev, k = k, a * k + k_prev
        out.append(k)
        num, den = den, num - a * den
    return out


def attempt(n: int, a: int, seed: int | None = None) -> dict:
    validate(n)
    if not 1 < a < n:
        raise QuantumError("The base must satisfy 1 < a < N")
    g = gcd(a, n)
    if g > 1:
        return {"success": True, "factors": [g, n // g], "period": None, "measured": None,
                "message": "gcd(a, N) already gives a factor"}
    probs = period_distribution(a, n)
    y = int(np.random.default_rng(seed).choice(probs.size, p=probs / probs.sum()))
    base = {"success": False, "factors": None, "period": None, "measured": y,
            "counting_qubits": int(log2(probs.size))}
    r = next((d for d in convergent_denominators(y, probs.size) if 0 < d < n and pow(a, d, n) == 1), None)
    if r is None:
        return {**base, "message": "No valid period from this sample; measure again"}
    base["period"] = r
    if r % 2:
        return {**base, "message": "Odd period; choose another base"}
    half = pow(a, r // 2, n)
    if half == n - 1:
        return {**base, "message": "a^(r/2) = -1 mod N; choose another base"}
    for candidate in (gcd(half - 1, n), gcd(half + 1, n)):
        if 1 < candidate < n:
            return {**base, "success": True, "factors": [candidate, n // candidate], "message": "Factored"}
    return {**base, "message": "Only trivial factors found"}
