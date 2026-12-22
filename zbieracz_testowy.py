import os, sys, json, math, subprocess, webbrowser
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ZAD_DIR = os.path.join(BASE_DIR, "Lab_05", "Zadania")
EXE_FILE = os.path.join(ZAD_DIR, "pi_calc.exe")
DEMO_DIR = os.path.join(ZAD_DIR, "Testy_Demo")
os.makedirs(DEMO_DIR, exist_ok=True)

steps = int(sys.argv[1]) if len(sys.argv) >= 2 else 500_000_000
threads_list = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) >= 3 else [1, 2, 4, 8, 12, 16, 32, 50]

print(f"\n=== ZBIERACZ TESTOWY (TRYB DEMO - BEZ NADPISYWANIA PROJEKTU) ===")
print(f"Liczba podzialow: {steps:,} | Testowane watki: {threads_list}\n".replace(",", " "))
print(f"{'Watki':>5} | {'Obliczone PI':<17} | {'Blad bezwzg.':<12} | {'Czas [ms]':>10} | {'Speedup':>7} | Wydajnosc")
print("-" * 82)

records = []
t1_ms = None

for th in threads_list:
    p = subprocess.run([EXE_FILE, str(steps), str(th)], capture_output=True, text=True, check=True)
    d = dict(x.split("=") for x in p.stdout.strip().split(";"))
    pi_val = float(d["PI"])
    t_ms = float(d["TIME_MS"])
    if t1_ms is None:
        t1_ms = t_ms
    speedup = t1_ms / t_ms
    err = abs(math.pi - pi_val)
    bar = "#" * min(25, max(1, int(speedup * 3)))
    print(f"{th:>5} | {pi_val:<17.15f} | {err:<12.2e} | {t_ms:>10.2f} | {speedup:>6.2f}x | {bar}")
    records.append({
        "watki": th,
        "pi": pi_val,
        "blad_bezwzgledny": err,
        "czas_ms": round(t_ms, 3),
        "speedup": round(speedup, 3)
    })

json_path = os.path.join(DEMO_DIR, "wyniki_test.json")
with open(json_path, "w", encoding="utf-8") as f:
    json.dump({
        "data_testu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "liczba_podzialow": steps,
        "wyniki": records
    }, f, indent=4, ensure_ascii=False)

rows_html = "\n".join(
    f"<tr><td>{r['watki']}</td><td>{r['pi']:.15f}</td><td>{r['blad_bezwzgledny']:.2e}</td><td>{r['czas_ms']:.2f} ms</td><td><b>{r['speedup']:.2f}x</b></td></tr>"
    for r in records
)

html_path = os.path.join(DEMO_DIR, "raport_testowy.html")
html = f"""<!DOCTYPE html>
<html lang="pl"><head><meta charset="utf-8"><title>Zbieracz Testowy - Podglad</title>
<style>
body {{ font-family: Segoe UI, sans-serif; margin: 40px; background: #f8fafc; color: #1e293b; }}
table {{ border-collapse: collapse; width: 100%; max-width: 850px; background: white; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
th, td {{ padding: 12px 15px; border-bottom: 1px solid #e2e8f0; text-align: right; }}
th {{ background: #0f172a; color: white; }}
td:first-child, th:first-child {{ text-align: center; }}
</style></head><body>
<h2>Raport testowy (Podzialy: {steps:,})</h2>
<p>Wygenerowano: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Dane zapisane rowniez w <code>wyniki_test.json</code></p>
<table><tr><th>Watki</th><th>Obliczone PI</th><th>Blad wzgledem math.pi</th><th>Czas wykonania</th><th>Przyspieszenie</th></tr>
{rows_html}
</table></body></html>"""

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"\nZapisano JSON: {json_path}")
print(f"Otwieram podglad HTML: {html_path}")
webbrowser.open(html_path)