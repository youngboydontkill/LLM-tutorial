"""W09 / W14 / W15. A small decoder with RoPE and a reusable KV cache.

Only NumPy is required. Random weights demonstrate mechanics, never accuracy.
Run from the course root: python Track-A-Model/decoder_lab.py
"""
import numpy as np

VOCAB = ("今", "天", "下", "雨", "晴", "。", "雪", "风", "了")
WIDTH, HEADS, INNER, LAYERS = 8, 2, 12, 2
DIM = WIDTH // HEADS
assert WIDTH % HEADS == 0 and DIM % 2 == 0


def make_weights(seed=7):
    """Dense weights have shape [input width, output width]. No biases."""
    rng = np.random.default_rng(seed)

    def matrix(a, b):
        return rng.standard_normal((a, b)) / np.sqrt(a)

    embed = matrix(len(VOCAB), WIDTH)
    layers = []
    for _ in range(LAYERS):
        attn = {name: matrix(WIDTH, WIDTH) for name in ("q", "k", "v", "o")}
        layers.append(dict(attn, gate=matrix(WIDTH, INNER),
                           up=matrix(WIDTH, INNER), down=matrix(INNER, WIDTH)))
    return embed, layers


def norm(x):
    """RMSNorm with a fixed all-ones gain."""
    return x / np.sqrt(np.mean(x * x, axis=-1, keepdims=True) + 1e-6)


def rotate(x, pos):
    """Rotate consecutive channel pairs by position-dependent angles."""
    rates = 10000.0 ** (-np.arange(0, DIM, 2) / DIM)
    a = pos[:, None] * rates[None, :]
    c, s = np.cos(a), np.sin(a)
    u, v = x[..., ::2], x[..., 1::2]
    return np.stack((u * c - v * s, u * s + v * c), axis=-1).reshape(x.shape)


def softmax(z):
    e = np.exp(z - z.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


def split_heads(x):
    b, t, d = x.shape
    assert d == WIDTH
    return x.reshape(b, t, HEADS, DIM).transpose(0, 2, 1, 3)


def forward(ids, weights, past=None, trace=False):
    """Input [batch, new_tokens]. Cache holds one (K,V) pair per layer."""
    ids = np.asarray(ids)
    if ids.ndim != 2 or ids.shape[1] == 0 or not np.issubdtype(ids.dtype, np.integer):
        raise ValueError("Expected a non-empty, two-dimensional array of integer IDs")
    embed, layers = weights
    if not (0 <= ids.min() and ids.max() < len(embed)):
        raise ValueError("ID outside vocabulary")
    b, t = ids.shape
    offset = 0 if past is None else past[0][0].shape[2]
    if past is not None:
        assert len(past) == len(layers)
    pos = np.arange(offset, offset + t)
    # A row for each new query, a column for every available key.
    visible = np.arange(offset + t)[None, :] <= pos[:, None]
    x = embed[ids]
    cache = []
    if trace:
        print("ids", ids.shape, "embedding", x.shape, "positions", pos.tolist())
    for i, p in enumerate(layers):
        h = norm(x)
        q = rotate(split_heads(h @ p["q"]), pos)
        k = rotate(split_heads(h @ p["k"]), pos)
        v = split_heads(h @ p["v"])
        if past is not None:
            prev_k, prev_v = past[i]
            assert prev_k.shape == prev_v.shape == (b, HEADS, offset, DIM)
            # Cached keys are already rotated. Do not rotate them a second time.
            k = np.concatenate((prev_k, k), axis=2)
            v = np.concatenate((prev_v, v), axis=2)
        cache.append((k, v))
        scores = (q @ k.swapaxes(-1, -2)) / np.sqrt(DIM)
        attn = softmax(np.where(visible, scores, -np.inf))
        assert attn.shape == (b, HEADS, t, offset + t)
        np.testing.assert_allclose(attn.sum(-1), 1.0, atol=1e-12)
        assert np.all(attn[..., ~visible] == 0)
        mixed = (attn @ v).transpose(0, 2, 1, 3).reshape(b, t, WIDTH)
        x = x + mixed @ p["o"]
        h = norm(x)
        g = h @ p["gate"]
        silu = g / (1 + np.exp(-g))
        x = x + (silu * (h @ p["up"])) @ p["down"]
        if trace:
            print(f"layer {i}: Q {q.shape}, K,V {k.shape}, "
                  f"attn {attn.shape}, residual {x.shape}")
    logits = norm(x) @ embed.T  # tied output head
    assert logits.shape == (b, t, len(VOCAB))
    if trace:
        print("logits", logits.shape)
    return logits, cache


def demo():
    weights = make_weights()
    ids = np.array([[0, 1, 2, 3, 5], [0, 1, 2, 6, 5]])
    logits, full_cache = forward(ids, weights, trace=True)
    # Position 3 differs, so positions 0..2 must be identical.
    np.testing.assert_allclose(logits[0, :3], logits[1, :3], atol=1e-12, rtol=0)
    print("PASS: future tokens cannot affect earlier logits")
    for chunk_sizes in ((3, 2), (1, 1, 1, 1, 1)):
        cached, outputs, start = None, [], 0
        for count in chunk_sizes:
            y, cached = forward(ids[:, start:start + count], weights, cached,
                                trace=(chunk_sizes == (3, 2) and start == 3))
            outputs.append(y)
            start += count
        stream = np.concatenate(outputs, axis=1)
        np.testing.assert_allclose(stream, logits, atol=1e-12, rtol=0)
        print(f"PASS: chunks {chunk_sizes}, max error {np.max(abs(stream-logits)):.2e}")
    actual = sum(k.nbytes + v.nbytes for k, v in full_cache)
    expected = 2 * LAYERS * ids.size * HEADS * DIM * logits.itemsize
    assert actual == expected
    print("PASS: KV payload (bytes)", actual)
    p = softmax(logits[0, 2])
    print("Token probabilities after the first three IDs (random model):",
          np.round(p, 4).tolist())


if __name__ == "__main__":
    demo()
