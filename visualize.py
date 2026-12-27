"""
Визуализация сети с потоками на дугах.
"""
import json
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt

with open("data_variant15.json", encoding="utf-8") as f:
    d = json.load(f)
arcs = d["arcs"]; S = d["meta"]["source"]; T = d["meta"]["sink"]

sol = pd.read_csv("solution.csv")
flows = dict(zip(sol["arc"], sol["flow"]))

G = nx.DiGraph()
for a in arcs:
    key = f"{a['u']}->{a['v']}"
    G.add_edge(a["u"], a["v"], capacity=a["capacity"],
               flow=flows.get(key, 0.0),
               cost=a["cost"])

pos = nx.spring_layout(G, seed=10202, k=1.2)

plt.figure(figsize=(12, 8))
# Узлы
node_colors = ["red" if n == S else "green" if n == T else "skyblue"
               for n in G.nodes()]
nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=600)
nx.draw_networkx_labels(G, pos, font_size=10, font_weight="bold")

# Рёбра
for u, v, data in G.edges(data=True):
    util = data["flow"] / data["capacity"] if data["capacity"] > 0 else 0
    color = "red" if util >= 0.99 else "orange" if util >= 0.7 else "green"
    style = "solid" if data["flow"] > 0 else "dotted"
    nx.draw_networkx_edges(G, pos, [(u, v)], edge_color=color,
                           style=style, arrows=True, width=2,
                           connectionstyle="arc3,rad=0.1")
    # Подпись: flow/cap
    midx = (pos[u][0] + pos[v][0]) / 2
    midy = (pos[u][1] + pos[v][1]) / 2
    plt.text(midx, midy, f"{data['flow']:.0f}/{data['capacity']:.0f}",
             fontsize=8, color="black",
             bbox=dict(facecolor="white", edgecolor="none", alpha=0.7, pad=1))

plt.title("Сеть передачи данных: потоки / пропускные способности (Мбит/с)\n"
          f"Максимальный поток F = {sum(flows.values()):.0f} Мбит/с "
          f"(источник {S}, сток {T})")
plt.axis("off")
plt.tight_layout()
plt.savefig("network.png", dpi=150)
print("Файл network.png сохранён.")