"""W10-W16. Reproduce the numerical examples using NumPy, without training.

All inputs are synthetic. No file access, model downloads or credentials.
Run from the course root: python Track-A-Model/objectives_lab.py
"""
import numpy as np


def mean_nll(p, mask=None):
    """One probability for each correct next token. Exclude masked positions."""
    p = np.asarray(p, dtype=np.float64)
    if mask is not None:
        p = p[np.asarray(mask, dtype=bool)]
    if p.size == 0 or not np.all((0 < p) & (p <= 1)):
        raise ValueError("Expected at least one valid probability in (0, 1]")
    return -np.log(p).mean()


def preference_loss(policy, reference, beta=1.0):
    """Each pair contains full completion probabilities (chosen, rejected).

    Real systems sum token log probabilities directly to avoid underflow.
    """
    delta = np.log(policy) - np.log(reference)
    return np.logaddexp(0, -beta * (delta[0] - delta[1]))


def advantages(rewards):
    """One group, terminal rewards, population standard deviation."""
    r = np.asarray(rewards, dtype=np.float64)
    if r.std() == 0:
        return np.zeros_like(r)
    return (r - r.mean()) / r.std()


def kv_mib(layers, batch, length, kv_heads, dim, bytes_each):
    return 2 * layers * batch * length * kv_heads * dim * bytes_each / 2**20


def demo():
    p = [0.50, 0.25, 1.0]
    loss = mean_nll(p)
    np.testing.assert_allclose(loss, np.log(2.0))
    print(f"W10 mean NLL={loss:.4f}, W11 perplexity={np.exp(loss):.2f}")
    # Two unequal batches: average per token, not per batch.
    weighted = (2 * mean_nll(p[:2]) + mean_nll(p[2:])) / 3
    np.testing.assert_allclose(weighted, loss)
    print(f"W11 naive batch average={(mean_nll(p[:2])+mean_nll(p[2:])) / 2:.4f}")
    answer_loss = mean_nll([.1, .2, .5, .5], [0, 0, 1, 1])
    np.testing.assert_allclose(answer_loss, np.log(2))
    print(f"W12 answer-only loss={answer_loss:.4f}")

    # Column-vector convention for this LoRA example.
    w = np.eye(2)
    a = np.array([[1., -1.]])
    b = np.array([[2.], [1.]])
    x = np.array([3., 1.])
    result = w @ x + b @ (a @ x)
    np.testing.assert_allclose(result, (w + b @ a) @ x)
    np.testing.assert_allclose(result, [7., 3.])
    print("W12 adapter output", result.tolist())

    dpo = preference_loss([.6, .2], [.4, .4])
    np.testing.assert_allclose(dpo, np.log(4 / 3))
    print(f"W13 DPO loss={dpo:.4f}, neutral={np.log(2):.4f}")
    group = advantages([1, 0, 1, 0])
    np.testing.assert_allclose(group, [1, -1, 1, -1])
    np.testing.assert_allclose(advantages([1, 1]), [0, 0])
    print("W13 normalized group rewards", group.tolist())

    gates = np.array([.6, .3, .1])
    outputs = np.array([[3., 0.], [0., 3.], [1., 1.]])
    selected = np.argsort(-gates)[:2]
    y = gates[selected] @ outputs[selected] / gates[selected].sum()
    np.testing.assert_allclose(y, [2., 1.])
    print("W14 top-2 output", np.round(y, 4).tolist())

    sizes = [kv_mib(32, 1, 4096, h, 128, 2) for h in (32, 8, 1)]
    np.testing.assert_allclose(sizes, [2048, 512, 64])
    print("W15 MHA / GQA / MQA cache (MiB)", sizes)

    p_success = .4
    oracle = 1 - (1 - p_success) ** 3
    majority = p_success**3 + 3 * p_success**2 * (1 - p_success)
    np.testing.assert_allclose([oracle, majority], [.784, .352])
    print(f"W16 ideal selector={oracle:.3f}, binary majority={majority:.3f}")


if __name__ == "__main__":
    demo()
