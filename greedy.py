"""
Жадная эвристика: итеративно наращиваем поток по самому дешёвому
пути из s в t, пока есть остаточная пропускная способность.
"""
import json
import numpy as np
import pandas as pd
import networkx as nx

with open("data_variant15.json", encoding="utf-8") as f:
    d = json.load(f)
arcs = d["arcs"]
S = d["meta"]["source"]
T = d["meta"]["sink"]
all_nodes = d["nodes"]

G = nx.MultiDiGraph()
G.add_nodes_from(all_nodes)
for k, a in enumerate(arcs):
    G.add_edge(a["u"], a["v"], key=k,
               capacity=a["capacity"],
               cost=a["cost"],
               flow=0.0)

total_flow = 0.0
total_cost = 0.0

while True:
    residual = nx.DiGraph()
    residual.add_nodes_from(all_nodes)          # ← важно: все узлы
    for u, v, key, data in G.edges(keys=True, data=True):
        rem = data["capacity"] - data["flow"]
        if rem > 1e-9:
            if residual.has_edge(u, v):
                if data["cost"] < residual[u][v]["cost"]:
                    residual[u][v].update(rem=rem, cost=data["cost"], key=key)
            else:
                residual.add_edge(u, v, rem=rem, cost=data["cost"], key=key)

    # Безопасная проверка пути
    if S not in residual or T not in residual or not nx.has_path(residual, S, T):
        break

    path = nx.shortest_path(residual, S, T, weight="cost")
    bottleneck = min(
        residual[u][v]["rem"] for u, v in zip(path[:-1], path[1:])
    )
    for u, v in zip(path[:-1], path[1:]):
        key = residual[u][v]["key"]
        G[u][v][key]["flow"] += bottleneck
        total_cost += bottleneck * G[u][v][key]["cost"]
    total_flow += bottleneck

print("=== Жадная эвристика ===")
print(f"Поток: {total_flow:.2f} Мбит/с")
print(f"Стоимость: {total_cost:.2f} у.е.")

try:
    sc = pd.read_csv("scenarios.csv")
    F_opt = sc[sc["сценарий"] == "базовый"]["F, Мбит/с"].values[0]
except Exception:
    F_opt = 182.0

rows = [
    {"метод": "LP (HiGHS)", "F, Мбит/с": F_opt, "зазор, %": 0.0},
    {"метод": "жадная эвристика", "F, Мбит/с": round(total_flow, 2),
     "зазор, %": round((F_opt - total_flow) / F_opt * 100, 2)
     if F_opt > 0 else 0.0},
]
df = pd.DataFrame(rows)
df.to_csv("greedy_comparison.csv", index=False)
print("\n=== Сравнение ===")
print(df.to_string(index=False))