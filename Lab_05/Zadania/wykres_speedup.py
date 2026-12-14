import os, csv
import matplotlib.pyplot as plt

ZAD = r"C:\Users\Krzysztof\Studia\PZ\Lab_05\Zadania"
CSV_FILE = os.path.join(ZAD, "wyniki_benchmark.csv")
OUT_PNG = os.path.join(ZAD, "Wykresy", "wykres_speedup.png")

data = {}
with open(CSV_FILE, encoding="utf-8") as f:
    reader = csv.DictReader(f, delimiter=";")
    for row in reader:
        s = int(row["Podzialy"])
        th = int(row["Watki"])
        t_ms = float(row["Czas_ms"])
        data.setdefault(s, []).append((th, t_ms))

plt.figure(figsize=(10, 5.2))
for s, pts in sorted(data.items()):
    pts.sort()
    t1 = pts[0][1]
    ths = [p[0] for p in pts]
    speedups = [t1 / p[1] for p in pts]
    plt.plot(ths, speedups, marker="o", markersize=3, label=f"Podzialy: {s}")

max_th = max(p[0] for p in next(iter(data.values())))
plt.plot([1, min(16, max_th)], [1, min(16, max_th)], linestyle="--", color="gray", label="Idealne przyspieszenie liniowe S(p) = p")
plt.title("Przyspieszenie obliczen (Speedup S(p) = T(1) / T(p)) w funkcji liczby watkow")
plt.xlabel("Liczba watkow (p)")
plt.ylabel("Przyspieszenie S(p) [x]")
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend()
plt.tight_layout()
plt.savefig(OUT_PNG, dpi=300)