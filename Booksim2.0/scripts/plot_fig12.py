import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams, font_manager


# Import Helpers Files
import helpers as hlp
import matplotlib.patches as mpatches

font_path = "/usr/share/fonts/truetype/msttcorefonts/Times_New_Roman.ttf" # 替换为实际路径
times_new_roman = font_manager.FontProperties(fname=font_path)

# Set font and style for academic paper
rcParams["font.family"] = times_new_roman.get_name()
rcParams["font.size"] = 10
rcParams["axes.labelsize"] = 10
rcParams["axes.titlesize"] = 10
rcParams["xtick.labelsize"] = 10
rcParams["ytick.labelsize"] = 10
rcParams["legend.fontsize"] = 10

# —— 将刻度设置为向内 —— 
rcParams["xtick.direction"] = "in"
rcParams["ytick.direction"] = "in"

colors = [
  "#D58A33",  
  "#4B9B52",
  "#2E8B57",
  "#4682B4",
  "#5F99CF",
  "#8B5FBF",
  "#C3585F",
  "#FF0000"
]

titles = ["(a) Uniform random", "(b) Adversarial"]

name_mapping = {
    "min": "MIN",   
    "vlb": "VAL",
    "PAR_W2L_avg_offset": r"PAR$_{\mathrm{PH}}$",
    "DOAR": "DOAR"
}

# Define traffic types
traffic_types = ["uniform", "adv"]


# 解析数据
bar_width = 0.4
global_ports = list(range(72))
# usages = np.array([
#     11864, 11922, 11881, 11903, 11779, 11596, 11793, 11805, 11666, 11945,
#     11724, 11958, 11873, 11739, 12012, 11955, 11730, 11760, 12027, 11759,
#     11884, 11871, 11713, 11794, 11978, 11855, 11888, 11912, 11937, 11764,
#     11971, 11740, 11839, 11928, 11790, 11890, 11781, 11696, 11853, 11562,
#     11919, 11658, 11825, 11857, 12029, 11933, 11755, 12064, 11880, 11914,
#     11851, 11994, 11708, 11752, 11929, 11838, 11927, 11721, 11829, 11780,
#     11987, 11834, 11856, 12063, 11818, 11749, 11804, 11952, 11809, 11714,
#     11872, 11843
# ]) 

# uniform_usages = np.array([
#     25317, 25128, 25107, 25213, 59996, 25184, 22308, 22426, 22554, 22583,
#     22277, 22544, 22547, 22353, 22289, 22539, 22368, 22413, 22491, 22530,
#     22356, 22431, 22117, 22331, 22475, 22547, 22666, 22534, 22447, 22448,
#     22432, 22236, 22313, 22393, 22503, 22072, 22685, 22354, 22387, 22096,
#     22301, 22170, 22351, 22596, 22329, 22069, 22541, 22369, 22231, 22322,
#     22616, 22522, 22420, 22545, 22319, 22680, 22527, 22419, 22388, 22427,
#     22345, 22488, 22645, 22574, 22560, 22523, 22563, 22434, 22403, 22472,
#     22417, 22500
# ])

usages = np.array([
...
])

uniform_usages = np.array([
...
])

# 归一化
norm_usages = usages / usages.max()
norm_uniform_usages = uniform_usages / uniform_usages.max()

# 创建一张图，用折线图展示两种 traffic 的全局通道利用率
plt.figure(figsize=(4.5, 2.5), dpi=600)

plt.plot(global_ports, norm_uniform_usages, marker='o', linestyle='-', linewidth=1.0, markersize=2.5, label="Uniform (0.8)", color=colors[0])
plt.plot(global_ports, norm_usages, marker='s', linestyle='--', linewidth=1.0, markersize=2.5, label="ADV (0.4)", color=colors[3])

plt.xlabel("Global Channel ID")
plt.ylabel("Normalized Global Channel Usage")
plt.xticks(range(0, 73, 6))
# plt.yticks([0.2, 0.4, 0.6, 0.8, 1.0])
plt.yticks([0.6, 0.8, 1.0])
plt.grid(axis='y', linestyle='--', alpha=0.5)
plt.legend(loc="upper right", bbox_to_anchor=(1, 0.90),  fontsize=7.8, frameon=True)

# ax = plt.gca()

# 添加标注：minimal channel（针对通道4）
plt.annotate("minimal channel",
             xy=(4, norm_usages[4]-0.05),
             xytext=(10, 0.8),
             textcoords='data',
             arrowprops=dict(arrowstyle="->", lw=0.8),
             fontsize=9)

plt.tight_layout()
plt.savefig("plots/CJC/fig12.png", format='png', dpi=600, bbox_inches='tight')
plt.savefig("plots/CJC/fig12.pdf", format='pdf', dpi=600, bbox_inches='tight')