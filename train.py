"""Latih model JSB (JST Backpropagation 4-4-1, ditulis dengan NumPy) untuk
prediksi hujan / tidak hujan.

Jalankan:  python train.py
Hasil   :  models/rainnet_model.npz  dan  models/metrics.json

Input model (4 variabel, sesuai mockup):
    suhu (C), kelembapan (%), tekanan laut (hPa ), kecepatan angin (km/jam)
Target:
    hujan = 1 jika curah hujan >= 1 mm pada hari yang sama, selain itu 0.

Arsitektur: 4 input -> 1 hidden layer (4 neuron, sigmoid) -> 1 output (sigmoid).
Kode jaringannya ada di jsb.py.

Data dibagi berdasarkan WAKTU (bukan acak): 2015-2023 untuk latih,
2024-2025 untuk uji, supaya akurasi tidak terlalu optimis.
"""
import json
import os

import numpy as np
import pandas as pd

from jsb import JSB

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "dataset_cuaca_makassar_harian.csv")
OUT_MODEL = os.path.join(BASE, "models", "rainnet_model.npz")
OUT_METRICS = os.path.join(BASE, "models", "metrics.json")

FITUR = ["suhu", "kelembapan", "tekanan", "angin"]
TANGGAL_UJI = "2024-01-01"
EPOCH = 2000   # berapa kali jaringan melihat seluruh data latih
LAJU = 0.5     # seberapa besar bobot dikoreksi tiap langkah


def muat_data():
    df = pd.read_csv(DATA, parse_dates=["tanggal"])
    df = df.rename(columns={
        "suhu_rata": "suhu",
        "kelembapan_rata": "kelembapan",
        "tekanan_laut_rata_hpa": "tekanan",
    })
    df["angin"] = df["kecepatan_angin_rata_ms"] * 3.6  # m/s -> km/jam
    df = df.dropna(subset=FITUR + ["hujan"])
    return df


def buat_model():
    return JSB(n_input=len(FITUR), n_hidden=4, seed=42)


def main():
    df = muat_data()
    latih = df[df["tanggal"] < TANGGAL_UJI]
    uji = df[df["tanggal"] >= TANGGAL_UJI]

    model = buat_model().latih(latih[FITUR].values, latih["hujan"].values,
                               epoch=EPOCH, laju=LAJU)
    y = uji["hujan"].values
    pred = model.prediksi(uji[FITUR].values)

    tp = int(((pred == 1) & (y == 1)).sum())
    tn = int(((pred == 0) & (y == 0)).sum())
    fp = int(((pred == 1) & (y == 0)).sum())
    fn = int(((pred == 0) & (y == 1)).sum())
    akurasi = (tp + tn) / len(y)
    f1 = 2 * tp / (2 * tp + fp + fn)
    mayoritas = max(y.mean(), 1 - y.mean())
    metrik = {
        "jumlah_data": int(len(df)),
        "data_latih": int(len(latih)),
        "data_uji": int(len(uji)),
        "periode": f"{df['tanggal'].min().date()} s.d. {df['tanggal'].max().date()}",
        "akurasi_uji": round(akurasi * 100, 1),
        "f1_uji": round(f1 * 100, 1),
        "akurasi_tebak_mayoritas": round(float(mayoritas) * 100, 1),
        "tn": tn, "fp": fp, "fn": fn, "tp": tp,
    }

    # Model akhir dilatih ulang dengan seluruh data
    final = buat_model().latih(df[FITUR].values, df["hujan"].values,
                               epoch=EPOCH, laju=LAJU)
    os.makedirs(os.path.dirname(OUT_MODEL), exist_ok=True)
    final.simpan(OUT_MODEL)
    with open(OUT_METRICS, "w", encoding="utf-8") as f:
        json.dump(metrik, f, indent=2, ensure_ascii=False)

    print(json.dumps(metrik, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
