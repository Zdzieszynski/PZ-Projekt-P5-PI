import os, subprocess, csv, glob, shutil
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LAB_DIR = os.path.join(BASE_DIR, "Lab_05")
ZADANIA_DIR = os.path.join(LAB_DIR, "Zadania")
ODDANE_DIR = os.path.join(LAB_DIR, "Oddane")
TEX_DIR = os.path.join(LAB_DIR, "tex")

SRC_FILE = os.path.join(ZADANIA_DIR, "src", "main.cpp")
EXE_FILE = os.path.join(ZADANIA_DIR, "pi_calc.exe")
ZRZUTY_DIR = os.path.join(ZADANIA_DIR, "Zrzuty")
WYKRESY_DIR = os.path.join(ZADANIA_DIR, "Wykresy")
CSV_FILE = os.path.join(ZADANIA_DIR, "wyniki_benchmark.csv")
ROZDZIAL4_FILE = os.path.join(TEX_DIR, "rozdzial4.tex")
MAIN_TEX = "PZ_L2_Zdzieszynski_Krzysztof_05.tex"
MAIN_PDF = "PZ_L2_Zdzieszynski_Krzysztof_05.pdf"

STEPS_LIST = [100_000_000, 1_000_000_000, 3_000_000_000]
THREADS_LIST = list(range(1, 51))

def compile_cpp():
    print("[1/5] Kompilacja programu C++ z optymalizacja -O3...")
    subprocess.run(["g++", "-O3", "-std=c++17", "-pthread", SRC_FILE, "-o", EXE_FILE], check=True)

def run_benchmarks():
    print("[2/5] Uruchamianie testow wydajnosci (1-50 watkow dla 3 rozmiarow)...")
    results = {s: [] for s in STEPS_LIST}
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Podzialy", "Watki", "PI", "Czas_ms"])
        for steps in STEPS_LIST:
            print(f"  -> Testowanie dla {steps} podzialow...")
            for th in THREADS_LIST:
                p = subprocess.run([EXE_FILE, str(steps), str(th)], capture_output=True, text=True, check=True)
                d = dict(x.split("=") for x in p.stdout.strip().split(";"))
                pi_v, t_ms = float(d["PI"]), float(d["TIME_MS"])
                results[steps].append((th, pi_v, t_ms))
                w.writerow([steps, th, f"{pi_v:.15f}", f"{t_ms:.3f}"])
    return results

def generate_plots(results):
    print("[3/5] Generowanie wykresow (czas + speedup)...")
    plt.figure(figsize=(10, 6))
    for steps in STEPS_LIST:
        plt.plot([r[0] for r in results[steps]], [r[2]/1000.0 for r in results[steps]], marker="o", markersize=3, label=f"Podzialy: {steps}")
    plt.title("Zaleznosc czasu obliczen liczby PI od liczby watkow")
    plt.xlabel("Liczba watkow")
    plt.ylabel("Czas wykonania [s]")
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(WYKRESY_DIR, "wykres_zbiorczy.png"), dpi=300)
    plt.close()

    ms = max(STEPS_LIST)
    plt.figure(figsize=(10, 5))
    plt.plot([r[0] for r in results[ms]], [r[2]/1000.0 for r in results[ms]], color="crimson", marker="s", markersize=4, label=f"Podzialy: {ms}")
    plt.title(f"Skalowanie wielowatkowe dla {ms} podzialow")
    plt.xlabel("Liczba watkow")
    plt.ylabel("Czas wykonania [s]")
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(WYKRESY_DIR, "wykres_3mld.png"), dpi=300)
    plt.close()

    plt.figure(figsize=(10, 5.2))
    for steps in STEPS_LIST:
        t1 = results[steps][0][2]
        plt.plot([r[0] for r in results[steps]], [t1 / r[2] for r in results[steps]], marker="o", markersize=3, label=f"Podzialy: {steps}")
    plt.plot([1, 16], [1, 16], linestyle="--", color="gray", label="Idealne przyspieszenie liniowe S(p) = p")
    plt.title("Przyspieszenie obliczen (Speedup S(p) = T(1) / T(p))")
    plt.xlabel("Liczba watkow (p)")
    plt.ylabel("Przyspieszenie S(p) [x]")
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(WYKRESY_DIR, "wykres_speedup.png"), dpi=300)
    plt.close()

def update_rozdzial4(results):
    print("[4/5] Aktualizacja tex/rozdzial4.tex w szablonie ANS Nowy Sacz...")
    tab_rows = ""
    min_summary = ""
    for steps in STEPS_LIST:
        for th, pi_v, t_ms in results[steps]:
            if th in:
                tab_rows += f"{steps} & {th} & {pi_v:.12f} & {t_ms:.2f} \\\\\n"
        best_th, _, best_ms = min(results[steps], key=lambda x: x[2])
        min_summary += f"\\item Dla \\textbf{{{steps}}} podzia\\l{{}}\\'{{o}}w: najmniejszy czas wyni\\'{{o}}s\\l{{}} \\textbf{{{best_ms:.2f} ms}} przy \\textbf{{{best_th} w\\k{{a}}tkach}}.\n"

    shots = sorted(glob.glob(os.path.join(ZRZUTY_DIR, "*.png")))
    shots_tex = ""
    for s in shots:
        fn = os.path.basename(s)
        safe = fn.replace("_", "\\_")
        shots_tex += f"\\begin{{figure}}[H]\n\\centering\n\\includegraphics[width=0.9\\textwidth]{{Zadania/Zrzuty/{fn}}}\n\\caption{{Zrzut ekranu: \\texttt{{{safe}}}}}\n\\end{{figure}}\n"

    r4 = f"""\\newpage
\\section{{Implementacja i wyniki bada\\'{{n}} wydajno\\'{{s}}ciowych}}

\\subsection{{Kod \\'{{z}}r\\'{{o}}d\\l{{}}owy programu C++}}
Na listingu \\ref{{lst:maincpp}} przedstawiono g\\l{{}}\\'{{o}}wny modu\\l{{}} obliczeniowy w j\\k{{e}}zyku C++ wykorzystuj\\k{{a}}cy bibliotek\\k{{e}} \\texttt{{<thread>}} oraz wyra\\.{{z}}enie lambda.

\\lstinputlisting[caption={{G\\l{{}}\\'{{o}}wny kod \\'{{z}}r\\'{{o}}d\\l{{}}owy programu obliczaj\\k{{a}}cego liczb\\k{{e}} $\\pi$ (\\texttt{{main.cpp}}).}}, label={{lst:maincpp}}]{{Zadania/src/main.cpp}}

\\subsection{{Zestawienie tabelaryczne pomiar\\'{{o}}w}}
Program skompilowano kompilatorem GCC (\\texttt{{g++ -O3 -std=c++17 -pthread}}) i uruchomiono za pomoc\\k{{a}} skryptu \\texttt{{zbieracz\\_pz.py}} dla 3 g\\k{{e}}sto\\'{{s}}ci podzia\\l{{}}u oraz od 1 do 50 w\\k{{a}}tk\\'{{o}}w. Wybrane wyniki zaprezentowano w tabeli \\ref{{tab:wyniki}}.

\\begin{{table}}[H]
\\centering
\\caption{{Zestawienie wybranych wynik\\'{{o}}w oblicze\\'{{n}} liczby $\\pi$ oraz czas\\'{{o}}w wykonania.}}
\\label{{tab:wyniki}}
\\begin{{tabular}}{{rrrr}}
\\toprule
Liczba podzia\\l{{}}\\'{{o}}w & Liczba w\\k{{a}}tk\\'{{o}}w & Obliczone $\\pi$ & Czas [ms] \\\\
\\midrule
{tab_rows}\\bottomrule
\\end{{tabular}}
\\end{{table}}

\\subsection{{Wykresy skalowania oraz analiza najkr\\'{{o}}tszych czas\\'{{o}}w}}
\\begin{{figure}}[H]
\\centering
\\includegraphics[width=0.95\\textwidth]{{Zadania/Wykresy/wykres_zbiorczy.png}}
\\caption{{Zale\\.{{z}}no\\'{{s}}\\'{{c}} czasu oblicze\\'{{n}} liczby $\\pi$ od liczby w\\k{{a}}tk\\'{{o}}w dla trzech g\\k{{e}}sto\\'{{s}}ci podzia\\l{{}}u.}}
\\label{{fig:zbiorczy}}
\\end{{figure}}

\\begin{{figure}}[H]
\\centering
\\includegraphics[width=0.95\\textwidth]{{Zadania/Wykresy/wykres_3mld.png}}
\\caption{{Czas oblicze\\'{{n}} dla $3\\,000\\,000\\,000$ podzia\\l{{}}\\'{{o}}w w funkcji liczby w\\k{{a}}tk\\'{{o}}w.}}
\\label{{fig:3mld}}
\\end{{figure}}

\\begin{{figure}}[H]
\\centering
\\includegraphics[width=0.95\\textwidth]{{Zadania/Wykresy/wykres_speedup.png}}
\\caption{{Wykres przyspieszenia (\\textit{{Speedup}} $S(p) = T(1)/T(p)$) na tle idealnego skalowania liniowego.}}
\\label{{fig:speedup}}
\\end{{figure}}

\\textbf{{Zestawienie najkr\\'{{o}}tszych uzyskanych czas\\'{{o}}w wykonania:}}
\\begin{{itemize}}
{min_summary}\\end{{itemize}}

\\subsection{{Obserwacje w Mened\\.{{z}}erze zada\\'{{n}} i zrzuty ekranu}}
Podczas test\\'{{o}}w obci\\k{{a}}\\.{{z}}eniowych dla $3\\,000\\,000\\,000$ podzia\\l{{}}\\'{{o}}w w Mened\\.{{z}}erze zada\\'{{n}} systemu Windows zaobserwowano pe\\l{{}}ne wysycenie wszystkich rdzeni logicznych CPU (blisko $100\\%$).
{shots_tex}
\\subsection{{Eksperyment por\\'{{o}}wnawczy: Ramanujan oraz Gauss--Legendre}}
\\begin{{figure}}[H]
\\centering
\\includegraphics[width=0.92\\textwidth]{{Zadania/Wykresy/wykres_alternatywne.png}}
\\caption{{Eksperyment por\\'{{o}}wnawczy: czas oblicze\\'{{n}} dla szeregu Ramanujana oraz algorytmu Gaussa--Legendre'a (1--50 w\\k{{a}}tk\\'{{o}}w).}}
\\label{{fig:alt}}
\\end{{figure}}
"""
    with open(ROZDZIAL4_FILE, "w", encoding="utf-8") as f:
        f.write(r4)

def build_pdf():
    print("[5/5] Kompilacja dokumentacji LaTeX (pdflatex + biber) do folderu Oddane...")
    subprocess.run(["pdflatex", "-interaction=nonstopmode", MAIN_TEX], cwd=LAB_DIR, stdout=subprocess.DEVNULL)
    subprocess.run(["biber", MAIN_TEX[:-4]], cwd=LAB_DIR, stdout=subprocess.DEVNULL)
    subprocess.run(["pdflatex", "-interaction=nonstopmode", MAIN_TEX], cwd=LAB_DIR, stdout=subprocess.DEVNULL)
    subprocess.run(["pdflatex", "-interaction=nonstopmode", MAIN_TEX], cwd=LAB_DIR, stdout=subprocess.DEVNULL)
    shutil.copy2(os.path.join(LAB_DIR, MAIN_PDF), os.path.join(ODDANE_DIR, MAIN_PDF))
    print("GOTOWE! Zaktualizowano PDF w:", os.path.join(ODDANE_DIR, MAIN_PDF))

if __name__ == "__main__":
    compile_cpp()
    res = run_benchmarks()
    generate_plots(res)
    update_rozdzial4(res)
    build_pdf()