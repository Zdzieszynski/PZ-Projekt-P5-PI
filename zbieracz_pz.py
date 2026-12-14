import os, subprocess, csv, glob
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LAB_DIR = os.path.join(BASE_DIR, 'Lab_05')
ZADANIA_DIR = os.path.join(LAB_DIR, 'Zadania')
SRC_FILE = os.path.join(ZADANIA_DIR, 'src', 'main.cpp')
EXE_FILE = os.path.join(ZADANIA_DIR, 'pi_calc.exe')
ZRZUTY_DIR = os.path.join(ZADANIA_DIR, 'Zrzuty')
WYKRESY_DIR = os.path.join(ZADANIA_DIR, 'Wykresy')
CSV_FILE = os.path.join(ZADANIA_DIR, 'wyniki_benchmark.csv')
TEX_FILE = os.path.join(LAB_DIR, 'PZ_L2_Zdzieszynski_Krzysztof_05.tex')

STEPS_LIST = [100_000_000, 1_000_000_000, 3_000_000_000]
THREADS_LIST = list(range(1, 51))

def compile_cpp():
    print('[1/4] Kompilacja programu C++ z optymalizacja -O3...')
    subprocess.run(['g++', '-O3', '-std=c++17', '-pthread', SRC_FILE, '-o', EXE_FILE], check=True)

def run_benchmarks():
    print('[2/4] Uruchamianie testow wydajnosci (1-50 watkow dla 3 rozmiarow)...')
    results = {s: [] for s in STEPS_LIST}
    with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['Podzialy', 'Watki', 'PI', 'Czas_ms'])
        for steps in STEPS_LIST:
            print('  -> Testowanie dla', steps, 'podzialow...')
            for th in THREADS_LIST:
                p = subprocess.run([EXE_FILE, str(steps), str(th)], capture_output=True, text=True, check=True)
                d = dict(x.split('=') for x in p.stdout.strip().split(';'))
                pi_v, t_ms = float(d['PI']), float(d['TIME_MS'])
                results[steps].append((th, pi_v, t_ms))
                w.writerow([steps, th, f'{pi_v:.15f}', f'{t_ms:.3f}'])
    return results

def generate_plots(results):
    print('[3/4] Generowanie wykresow...')
    plt.figure(figsize=(10, 6))
    for steps in STEPS_LIST:
        plt.plot([r[0] for r in results[steps]], [r[2]/1000.0 for r in results[steps]], marker='o', markersize=3, label=f'Podzialy: {steps}')
    plt.title('Zaleznosc czasu obliczen liczby PI od liczby watkow')
    plt.xlabel('Liczba watkow')
    plt.ylabel('Czas wykonania [s]')
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(WYKRESY_DIR, 'wykres_zbiorczy.png'), dpi=300)
    plt.close()

    ms = max(STEPS_LIST)
    plt.figure(figsize=(10, 5))
    plt.plot([r[0] for r in results[ms]], [r[2]/1000.0 for r in results[ms]], color='crimson', marker='s', markersize=4, label=f'Podzialy: {ms}')
    plt.title(f'Skalowanie wielowatkowe dla {ms} podzialow')
    plt.xlabel('Liczba watkow')
    plt.ylabel('Czas wykonania [s]')
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(WYKRESY_DIR, 'wykres_3mld.png'), dpi=300)
    plt.close()

def generate_tex(results):
    print('[4/4] Generowanie pliku LaTeX (zbieracz)...')
    shots = sorted(glob.glob(os.path.join(ZRZUTY_DIR, '*.png')))
    tex = [
        r'\documentclass[12pt,a4paper]{article}',
        r'\usepackage[utf8]{inputenc}',
        r'\usepackage[T1]{fontenc}',
        r'\usepackage[polish]{babel}',
        r'\usepackage{graphicx}',
        r'\usepackage{geometry}',
        r'\usepackage{booktabs}',
        r'\usepackage{float}',
        r'\geometry{margin=2.5cm}',
        r'\title{\textbf{Programowanie Zaawansowane -- Projekt P5}\\[0.5em]\large Wielowatkowe obliczanie liczby $\pi$ z wykorzystaniem \texttt{std::thread} oraz wyrazen lambda}',
        r'\author{Krzysztof Zdzieszynski \\ Grupa L2}',
        r'\date{\today}',
        r'\begin{document}',
        r'\maketitle',
        r'\section{Cel projektu i zastosowana metoda}',
        r'Celem projektu jest implementacja wielowatkowego programu w jezyku C++ obliczajacego przyblizona wartosc liczby $\pi$ poprzez calkowanie numeryczne funkcji (x) = \frac{4}{1+x^2}$ na przedziale $[0, 1]$ metoda punktu srodkowego.',
        r'\section{Wybrane wyniki pomiarow}',
        r'\begin{table}[H]',
        r'\centering',
        r'\begin{tabular}{rrrr}',
        r'\toprule',
        r'Liczba podzialow & Liczba watkow & Obliczone $\pi$ & Czas [ms] \\',
        r'\midrule'
    ]
    for steps in STEPS_LIST:
        for t, pi_v, t_ms in results[steps]:
            if t in [1, 2, 4, 8, 16, 32, 50]:
                tex.append(f'{steps} & {t} & {pi_v:.12f} & {t_ms:.2f} \\\\')
    tex += [
        r'\bottomrule',
        r'\end{tabular}',
        r'\caption{Zestawienie wybranych wynikow obliczen i czasow wykonania.}',
        r'\end{table}',
        r'\section{Wykresy zaleznosci czasu od liczby watkow}',
        r'\begin{figure}[H]\centering\includegraphics[width=0.95\textwidth]{Zadania/Wykresy/wykres_zbiorczy.png}\caption{Porownanie czasu wykonania dla trzech roznych gestosci podzialu.}\end{figure}',
        r'\begin{figure}[H]\centering\includegraphics[width=0.95\textwidth]{Zadania/Wykresy/wykres_3mld.png}\caption{Czas obliczen dla 3000000000 podzialow w funkcji liczby watkow.}\end{figure}',
        r'\section{Analiza wykresow i wnioski}',
        r'% TODO: Analiza skalowania CPU',
        r'\section{Zrzuty ekranu (Menedzer zadan i dzialanie programu)}'
    ]
    if shots:
        for s in shots:
            fn = os.path.basename(s)
            sfn = fn.replace('_', r'\_')
            tex.append(rf'\begin{figure}[H]\centering\includegraphics[width=0.9\textwidth]{{Zadania/Zrzuty/{fn}}}\caption{{Zrzut ekranu: \texttt{{{sfn}}}}}\end{figure}')
    else:
        tex.append(r'\textit{Brak zrzutow w folderze Zadania/Zrzuty.}')
    tex += [r'\section{Dokumentacja promptow oraz konsultacja z drugim modelem AI}', r'\end{document}']
    with open(TEX_FILE, 'w', encoding='utf-8') as f:
        f.write('\n'.join(tex))
    print('GOTOWE! Wygenerowano:', TEX_FILE)

if __name__ == '__main__':
    compile_cpp()
    data = run_benchmarks()
    generate_plots(data)
    generate_tex(data)
