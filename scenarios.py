"""
Сценарии:
1. Базовый — как есть.
2. Отказ дуги — закрываем самую загруженную дугу (0→1).
3. Рост спроса — увеличиваем пропускные способности в 1.2 раза
   (или, если рассматривать как "рост спроса" — увеличиваем cap всех
   дуг на 20%, что эквивалентно росту спроса и доступной пропускной
   способности; для сравнения — без роста cap задача остаётся прежней,
   поэтому рост спроса моделируем ростом требуемой пропускной
   способности — то есть масштабируем задачу).
"""
import json
import numpy as np
import pandas as pd
from scipy.optimize import linprog

with open("data_variant15.json", encoding="utf-8") as f:
    d = json.load(f)
arcs = d["arcs"]; nodes = d["nodes"]
S = d["meta"]["source"]; T = d["meta"]["sink"]
N = d["meta"]["n_nodes"]

def solve_maxflow(arcs, exclude=None):
    """Решает max flow. exclude — индекс дуги для удаления."""
    kept = [a for k, a in enumerate(arcs) if k != exclude]
    n = len(kept)
    c = np.zeros(n + 1); c[n] = -1.0

    A_eq, b_eq = [], []
    for v in nodes:
        if v in (S, T): continue
        row = np.zeros(n + 1)
        for k, a in enumerate(kept):
            if a["v"] == v: row[k] += 1
            if a["u"] == v: row[k] -= 1
        A_eq.append(row); b_eq.append(0.0)

    row = np.zeros(n + 1)
    for k, a in enumerate(kept):
        if a["u"] == S: row[k] += 1
        if a["v"] == S: row[k] -= 1
    row[n] = -1.0
    A_eq.append(row); b_eq.append(0.0)

    row = np.zeros(n + 1)
    for k, a in enumerate(kept):
        if a["v"] == T: row[k] += 1
        if a["u"] == T: row[k] -= 1
    row[n] = -1.0
    A_eq.append(row); b_eq.append(0.0)

    A_ub = np.hstack([np.eye(n), np.zeros((n, 1))])
    b_ub = np.array([a["capacity"] for a in kept])

    res = linprog(c, A_ub=A_ub, b_ub=b_ub,
                  A_eq=np.array(A_eq), b_eq=np.array(b_eq),
                  bounds=[(0, None)] * (n + 1),
                  method="highs", options={"presolve": True})
    if res.status != 0:
        return None, None, res.status
    return res.x[:n], res.x[n], 0

# 1) Базовый
flow_b, F_b, st_b = solve_maxflow(arcs)
print(f"Базовый: F = {F_b:.2f} Мбит/с")

# 2) Отказ самой загруженной дуги (0→1)
# Найдём её индекс
sat_idx = max(range(len(arcs)),
              key=lambda k: flow_b[k] / arcs[k]["capacity"])
print(f"Самая загруженная дуга: {arcs[sat_idx]['u']}->{arcs[sat_idx]['v']}")
flow_f, F_f, st_f = solve_maxflow(arcs, exclude=sat_idx)
if F_f is not None:
    print(f"Отказ дуги: F = {F_f:.2f} Мбит/с  (ущерб = {(1-F_f/F_b)*100:.1f}%)")
else:
    print("Отказ дуги: поток = 0 (сеть разорвана)")

# 3) Рост спроса: +20% к cap (как если бы каналы были мощнее)
arcs_plus = [dict(a, capacity=a["capacity"]*1.2) for a in arcs]
flow_p, F_p, st_p = solve_maxflow(arcs_plus)
print(f"Рост cap +20%: F = {F_p:.2f} Мбит/с  (+{(F_p/F_b-1)*100:.1f}%)")

# Таблица
rows = [
    {"сценарий": "базовый", "F, Мбит/с": round(F_b, 2), "Δ, %": 0.0},
    {"сценарий": "отказ 0→1", "F, Мбит/с": round(F_f, 2) if F_f else 0,
     "Δ, %": round((F_f/F_b-1)*100, 1) if F_f else -100.0},
    {"сценарий": "рост cap +20%", "F, Мбит/с": round(F_p, 2),
     "Δ, %": round((F_p/F_b-1)*100, 1)},
]
df = pd.DataFrame(rows)
df.to_csv("scenarios.csv", index=False)
print("\n=== Сценарный анализ ===")
print(df.to_string(index=False))