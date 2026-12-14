import os, subprocess
import matplotlib.pyplot as plt

ZAD = r"C:\Users\Krzysztof\Studia\PZ\Lab_05\Zadania"
RAM_EXE = os.path.join(ZAD, "ramanujan_bench.exe")
GAUSS_EXE = os.path.join(ZAD, "gauss_bench.exe")
OUT = os.path.join(ZAD, "Wykresy", "wykres_alternatywne.png")

threads = list(range(1, 51))

def bench(exe):
    times = []
    for th in threads:
        runs = []
        for _ in range(10):
            p = subprocess.run([exe, str(th)], capture_output=True, text=True, check=True)
            d = dict(x.split("=") for x in p.stdout.strip().split(";"))
            runs.append(float(d["TIME_MS"]))
        times.append(sum(runs) / len(runs))
    return times

t_ram = bench(RAM_EXE)
t_gauss = bench(GAUSS_EXE)

plt.figure(figsize=(10, 4.8))
plt.plot(threads, t_ram, color="darkorange", marker="^", markersize=4, label="Szereg Srinivasy Ramanujana (zbieznosc liniowa, ~8 cyfr/krok)")
plt.plot(threads, t_gauss, color="teal", marker="d", markersize=4, label="Algorytm Gaussa-Legendre'a (zbieznosc kwadratowa, bariera sekwencyjna)")
plt.title("Eksperyment porownawczy: narzut watkowania dla metod szybko zbieznych")
plt.xlabel("Liczba watkow")
plt.ylabel("Czas wykonania [ms]")
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend()
plt.tight_layout()
plt.savefig(OUT, dpi=300)