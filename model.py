"""
ЛП-модель максимального потока (корректная версия).
Цель: max F, где F = сумма потоков, выходящих из s.
"""
import json
import numpy as np
import pandas as pd
from scipy.optimize import linprog

with open("data_variant15.json", encoding="utf-8") as f:
    d = json.load(f)

nodes = d["nodes"]; arcs = d["arcs"]
S = d["meta"]["source"]; T = d["meta"]["sink"]
n = len(arcs); N = len(nodes)

# Переменные: f_0..f_{n-1}, F (последняя)
# Цель: max F  ->  min -F
c = np.zeros(n + 1)
c[n] = -1.0

A_eq, b_eq = [], []
# Баланс для всех узлов, кроме S и T:
#   in - out = 0
for v in nodes:
    if v in (S, T):
        continue
    row = np.zeros(n + 1)
    for k, a in enumerate(arcs):
        if a["v"] == v: row[k] += 1
        if a["u"] == v: row[k] -= 1
    A_eq.append(row); b_eq.append(0.0)

# Источник: out - in - F = 0
row = np.zeros(n + 1)
for k, a in enumerate(arcs):
    if a["u"] == S: row[k] += 1
    if a["v"] == S: row[k] -= 1
row[n] = -1.0
A_eq.append(row); b_eq.append(0.0)

# Сток: in - out - F = 0
row = np.zeros(n + 1)
for k, a in enumerate(arcs):
    if a["v"] == T: row[k] += 1
    if a["u"] == T: row[k] -= 1
row[n] = -1.0
A_eq.append(row); b_eq.append(0.0)

# Ограничения f_a <= capacity_a
A_ub = np.hstack([np.eye(n), np.zeros((n, 1))])
b_ub = np.array([a["capacity"] for a in arcs])

res = linprog(c, A_ub=A_ub, b_ub=b_ub,
              A_eq=np.array(A_eq), b_eq=np.array(b_eq),
              bounds=[(0, None)] * (n + 1),
              method="highs",
              options={"presolve": True})

flow = res.x[:n]
F = res.x[n]

with open("solver.log", "w", encoding="utf-8") as f:
    f.write(f"Status: {res.status} ({res.message})\n")
    f.write(f"Max flow F: {F:.4f} Мбит/с\n")
    f.write(f"Iterations: {res.nit}\n")
    for k, a in enumerate(arcs):
        f.write(f"  {a['u']:2d}->{a['v']:2d}: {flow[k]:8.2f} / {a['capacity']:5.0f}\n")

print("=== Статус солвера ===")
print(f"status = {res.status} ({res.message})")
print(f"Максимальный поток F = {F:.4f} Мбит/с")
print(f"Итераций: {res.nit}")
print("\n=== Потоки на дугах ===")

rows = []
for k, a in enumerate(arcs):
    rows.append({
        "arc": f"{a['u']}->{a['v']}",
        "flow": round(flow[k], 2),
        "capacity": a["capacity"],
        "utilization %": round(flow[k] / a["capacity"] * 100, 1) if a["capacity"] > 0 else 0,
        "saturated": flow[k] >= a["capacity"] - 1e-6
    })
df = pd.DataFrame(rows)
print(df.to_string(index=False))
df.to_csv("solution.csv", index=False)

# Теневые цены (двойственные) для ограничений f_a <= cap_a
dual_cap = -res.ineqlin.marginals
print("\n=== Теневые цены пропускных способностей (dF/dcap) ===")
for k, a in enumerate(arcs):
    if abs(dual_cap[k]) > 1e-6:
        print(f"  {a['u']:2d}->{a['v']:2d}: λ = {dual_cap[k]:.4f}")