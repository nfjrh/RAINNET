"""JST Backpropagation sederhana, ditulis dengan NumPy (tanpa scikit-learn).

Arsitektur 4 - 4 - 1:
    4 input -> 1 hidden layer (4 neuron, sigmoid) -> 1 output (sigmoid = peluang hujan)

Maju (forward):
    h = sigmoid(x . W1 + b1)
    p = sigmoid(h . W2 + b2)
Belajar (backpropagation):
    selisih output  d2 = p - y
    selisih hidden  d1 = (d2 . W2^T) * h * (1 - h)
    bobot dikoreksi sedikit demi sedikit (gradient descent)
"""
import numpy as np


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -60, 60)))


class JSB:
    def __init__(self, n_input=4, n_hidden=4, seed=42):
        acak = np.random.default_rng(seed)
        self.W1 = acak.normal(0, 0.5, (n_input, n_hidden))
        self.b1 = np.zeros(n_hidden)
        self.W2 = acak.normal(0, 0.5, (n_hidden, 1))
        self.b2 = np.zeros(1)
        self.rata = np.zeros(n_input)   # untuk menyeragamkan input
        self.simpangan = np.ones(n_input)

    def _seragam(self, X):
        return (np.asarray(X, dtype=float) - self.rata) / self.simpangan

    def _maju(self, Z):
        h = sigmoid(Z @ self.W1 + self.b1)
        p = sigmoid(h @ self.W2 + self.b2)
        return h, p

    def latih(self, X, y, epoch=3000, laju=0.5):
        X = np.asarray(X, dtype=float)
        y = np.asarray(y, dtype=float).reshape(-1, 1)
        self.rata = X.mean(axis=0)
        self.simpangan = X.std(axis=0)
        Z = self._seragam(X)
        n = len(Z)
        for _ in range(epoch):
            h, p = self._maju(Z)
            d2 = p - y                              # kesalahan di output
            d1 = (d2 @ self.W2.T) * h * (1 - h)     # kesalahan dikirim mundur ke hidden
            self.W2 -= laju * (h.T @ d2) / n
            self.b2 -= laju * d2.mean(axis=0)
            self.W1 -= laju * (Z.T @ d1) / n
            self.b1 -= laju * d1.mean(axis=0)
        return self

    def peluang(self, X):
        """Peluang hujan (0-1) untuk tiap baris X."""
        _, p = self._maju(self._seragam(np.atleast_2d(X)))
        return p[:, 0]

    def prediksi(self, X):
        return (self.peluang(X) >= 0.5).astype(int)

    def simpan(self, path):
        np.savez(path, W1=self.W1, b1=self.b1, W2=self.W2, b2=self.b2,
                 rata=self.rata, simpangan=self.simpangan)

    @classmethod
    def muat(cls, path):
        d = np.load(path)
        m = cls(d["W1"].shape[0], d["W1"].shape[1])
        m.W1, m.b1, m.W2, m.b2 = d["W1"], d["b1"], d["W2"], d["b2"]
        m.rata, m.simpangan = d["rata"], d["simpangan"]
        return m
