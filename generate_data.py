"""
Генерация данных варианта 15 (seed=10202).
Задача: максимальный поток в сети передачи данных.
12 узлов, 18 каналов (дуг). Источник s=0, сток t=11.
"""
import json
import numpy as np

SEED = 10202
rng = np.random.default_rng(SEED)

N_NODES = 12
N_ARCS = 18
SOURCE = 0
SINK = 11

# Генерируем связный DAG: дуги только от меньшего номера к большему
# (гарантирует отсутствие циклов и достижимость стока)
possible = [(i, j) for i in range(N_NODES) for j in range(i+1, N_NODES)]

# Обеспечим достижимость: цепочка 0→1→2→...→11
chain = [(i, i+1) for i in range(N_NODES-1)]
remaining = [e for e in possible if e not in chain]
rng.shuffle(remaining)
extra = remaining[:N_ARCS - len(chain)]
arcs = sorted(chain + extra)

# Пропускные способности (Мбит/с)
capacity = rng.integers(50, 200, len(arcs)).astype(float)
# Стоимости (условные единицы за Мбит/с) — для сценария min-cost
cost = rng.integers(1, 10, len(arcs)).astype(float)

# Источник и сток
nodes = list(range(N_NODES))

data = {
    "meta": {
        "variant": 15,
        "seed": SEED,
        "N": 2, "Q": 2, "Y": 26,
        "n_nodes": N_NODES,
        "n_arcs": len(arcs),
        "source": SOURCE,
        "sink": SINK,
        "units": {
            "capacity": "Мбит/с",
            "flow": "Мбит/с",
            "cost": "у.е./Мбит/с"
        }
    },
    "nodes": nodes,
    "arcs": [{"u": int(u), "v": int(v),
              "capacity": float(capacity[k]),
              "cost": float(cost[k])}
             for k, (u, v) in enumerate(arcs)]
}

with open("data_variant15.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print("=== Данные варианта 15 (seed=10202) ===")
print(f"Узлов: {N_NODES}, дуг: {len(arcs)}")
print(f"Источник: {SOURCE}, сток: {SINK}")
print("\nДуги (u→v, capacity, cost):")
for k, a in enumerate(data["arcs"]):
    print(f"  {k:2d}: {a['u']:2d} → {a['v']:2d}  cap={a['capacity']:5.0f}  cost={a['cost']:4.0f}")

# Проверка достижимости
import networkx as nx
G = nx.DiGraph()
G.add_nodes_from(nodes)
for a in data["arcs"]:
    G.add_edge(a["u"], a["v"], capacity=a["capacity"])
reachable = nx.has_path(G, SOURCE, SINK)
print(f"\nСток достижим из источника: {reachable}")
print(f"Файл data_variant15.json сохранён.")