"""
Независимая проверка допустимости и значения F.
Баланс потока в каждой вершине + границы на каждой дуге.
"""
import json
import numpy as np
import pandas as pd

with open("data_variant15.json", encoding="utf-8") as f:
    d = json.load(f)
arcs = d["arcs"]; S = d["meta"]["source"]; T = d["meta"]["sink"]
N = d["meta"]["n_nodes"]

sol = pd.read_csv("solution.csv")
flow = sol["flow"].values
cap = sol["capacity"].values

tol = 1e-7
checks = []
# Границы
checks.append(("f >= 0", np.all(flow >= -tol), float(flow.min())))
checks.append(("f <= cap", np.all(flow <= cap + tol), float((flow-cap).max())))

# Баланс
balance = {}
for v in range(N):
    inflow = sum(flow[k] for k, a in enumerate(arcs) if a["v"] == v)
    outflow = sum(flow[k] for k, a in enumerate(arcs) if a["u"] == v)
    balance[v] = inflow - outflow

for v in range(N):
    if v == S:
        ok = balance[v] <= tol  # из источника вытекает больше, чем втекает
        expected = -balance[v]
    elif v == T:
        ok = balance[v] >= -tol
        expected = balance[v]
    else:
        ok = abs(balance[v]) <= tol
        expected = 0.0
    checks.append((f"balance_v{v}", ok, balance[v]))

# F = outflow(S) - inflow(S)
F_check = sum(flow[k] for k, a in enumerate(arcs) if a["u"] == S) \
        - sum(flow[k] for k, a in enumerate(arcs) if a["v"] == S)

ok_all = True
with open("verification.txt", "w", encoding="utf-8") as f:
    f.write("=== Независимая проверка (NumPy) ===\n")
    for name, passed, val in checks:
        f.write(f"{'OK ' if passed else 'FAIL'} {name:15s} val={val:.4f}\n")
        ok_all &= passed
    f.write(f"\nALL PASS: {ok_all}\n")
    f.write(f"F (пересчёт) = {F_check:.6f} Мбит/с\n")

print("=== Независимая проверка ===")
print(f"все ограничения выполнены: {ok_all}")
print(f"F пересчитан = {F_check:.4f} Мбит/с")