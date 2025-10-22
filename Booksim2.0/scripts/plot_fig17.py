import json
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import rcParams, font_manager

# Font setup
font_path = "/usr/share/fonts/truetype/msttcorefonts/Times_New_Roman.ttf" # 替换为实际路径
chinese_font_path = "/mnt/c/Windows/Fonts/simsun.ttc"  # Windows 的 SimSun 宋体（适用于 WSL）
chinese_font = font_manager.FontProperties(fname=chinese_font_path)
times_new_roman = font_manager.FontProperties(fname=font_path)

# Set font and style for academic paper
rcParams["font.family"] = times_new_roman.get_name()
rcParams["font.size"] = 10
rcParams["axes.labelsize"] = 10
rcParams["axes.titlesize"] = 10
rcParams["xtick.labelsize"] = 10
rcParams["ytick.labelsize"] = 10
rcParams["legend.fontsize"] = 10
rcParams["mathtext.fontset"] = "stix"  # 保证数学模式字体一致

# Titles for the plots
titles = ["(a) Dfly(4,8,4,33)", "(b) Dfly(6,12,6,73)"]

# Function to read and filter data from JSON files
def read_and_filter_json(file_path, divisor):
    with open(file_path, "r") as file:
        data = json.load(file)
    
    time = []
    num = []
    
    for item in data:
        t = item["time"]
        n = item["num"] / divisor
 
        time.append(t)
        num.append(n)
    
    return time, num

def read_and_filter_latency_json(file_path):
    with open(file_path, "r") as file:
        data = json.load(file)
    latency = [item["latency"] for item in data if "latency" in item]
    return latency

# Function to compute average over a specific range
def compute_average(time, num, start, end):
    indices = [i for i, t in enumerate(time) if start <= t <= end]
    avg = np.mean([num[i] for i in indices])
    return avg

# File paths for small and large networks
large_fault50 = "Booksim2.0/src/stats_large_50_1w.json"
#large_fault100 = "Booksim2.0/src/stats_large_100.json"

# Read and filter throughput data
large_time_50, large_num_50 = read_and_filter_json(large_fault50, 5256)
#large_time_100, large_num_100 = read_and_filter_json(large_fault100, 5256)

# 新增：读取 latency 数据
large_latency_50 = read_and_filter_latency_json(large_fault50)
#large_latency_100 = read_and_filter_latency_json(large_fault100)

# # Calculate averages in 0-3000 cycles and 3000-7000 cycles
large_avg_50_early = compute_average(large_time_50, large_num_50, 500, 2000)
# large_avg_100_early = compute_average(large_time_100, large_num_100, 500, 2000)

# # Stable averages (3000-7000 cycles)
large_avg_50 = compute_average(large_time_50, large_num_50, 1000, 9000)
large_fault50_1 = compute_average(large_time_50, large_num_50, 4500, 5300)
large_fault50_2 = compute_average(large_time_50, large_num_50, 6000, 10000)
large_fault50_3 = compute_average(large_time_50, large_num_50, 12000, 17000)

large_avg_50_latency = compute_average(large_time_50, large_latency_50, 1000, 4000)
large_fault50_1_latency  = compute_average(large_time_50, large_latency_50, 4500, 5300)
large_fault50_2_latency  = compute_average(large_time_50, large_latency_50, 6000, 10000)
large_fault50_3_latency  = compute_average(large_time_50, large_latency_50, 17000, 17500)

print(large_avg_50, large_fault50_1, large_fault50_2, large_fault50_3)
print()
print(large_avg_50_latency, large_fault50_1_latency, large_fault50_2_latency, large_fault50_3_latency)

new_time_50 = []
new_num_50 = []
new_latency_50 = []
for t, n, lat in zip(large_time_50, large_num_50, large_latency_50):
    new_time_50.append(t)
    new_num_50.append(n)
    new_latency_50.append(lat)
# -----------------------------------------------------------------------

# Plot for large network
fig, ax = plt.subplots(figsize=(4.8, 3), dpi=300)
plt.subplots_adjust(left=0.11, right=0.9, top=0.93, bottom=0.15, wspace=0.3)
# Configure the plot
ax.grid(visible=True, which="major", linestyle="--", linewidth=0.8, color="#666666")  # 仅在主刻度显示虚线

# 禁用次级网格
ax.grid(visible=False, which="minor")

# 重新设置主刻度线的位置
ax.tick_params(which="major", direction="in", length=4, width=1, grid_color="#666666", grid_alpha=0.7)
ax.axvline(10000, color="black", linestyle="--", linewidth=1)  # 10000 cycles
ax.axvline(11700, color="black", linestyle="--", linewidth=1)  # 11700 cycles
ax.axvline(15000, color="black", linestyle="--", linewidth=1)  # 15000 cycles
ax.axvline(20000, color="black", linestyle="--", linewidth=1)  # 原30000处，现为20000
ax.axvline(26000, color="black", linestyle="--", linewidth=1)  # 原36000处，现为26000

ax.plot(new_time_50, new_num_50, label="吞吐率", color="blue")
# ax.plot(np.array(large_time_100), large_num_100, label="F_100 (Throughput)", color="red")

# ax.axhline(large_avg_50, color='blue', linestyle="--", linewidth=1)
# ax.axhline(large_avg_100, color='red', linestyle="--", linewidth=1)

ax.set_xlabel("Time [cycles]")
# 设置 "吞吐率"（中文部分）
ax.set_ylabel("吞吐率", fontproperties=chinese_font)
ax.yaxis.set_label_coords(-0.1, 0.3)  # x 控制左右，y 控制上下

# 绝对坐标放置 "[flits/cycle/node]"，并旋转 90°
ax.text(-0.1, 0.6, "[flits/cycle/node]", 
        fontproperties=times_new_roman, fontsize=10,
        verticalalignment='center', horizontalalignment='right',
        rotation=90, transform=ax.transAxes)  # 让文本固定在轴的左侧


ax.set_ylim(0.82, 0.96)  # 修改纵坐标范围
# 更新 x 轴刻度：对于原小于20000的不变，对于原>=30000的减去10000
new_xticks = [0, 5000, 10000, 15000, 20000, 25000, 30000, 35000, 40000, 45000, 50000]
ax.set_xticks(new_xticks)
ax.grid(True)
ax.legend(loc="lower right", fontsize=8, bbox_to_anchor=(1, 0), ncol=1, frameon=True, edgecolor="black")
ax.legend(prop=chinese_font) 

# Annotate averages (注释部分保持不变，如需可自行添加)
ax.annotate(
    '故障注入', 
    xy=(10000, 0.86), xytext=(4000, 0.83), 
    arrowprops=dict(arrowstyle='->', lw=1, color="black"), 
    fontproperties=chinese_font,
    fontsize=9, bbox=dict(boxstyle="round,pad=0.3", edgecolor="black", facecolor="white")
)

# 调整 Fault Recovery 注释：原 xy=(30000,0.86) 改为 (20000,0.86)，xytext 从22000调整为12000
ax.annotate(
    '故障恢复', 
    xy=(20000, 0.86), xytext=(14000, 0.83), 
    arrowprops=dict(arrowstyle='->', lw=1, color="black"), 
    fontproperties=chinese_font,
    fontsize=9, bbox=dict(boxstyle="round,pad=0.3", edgecolor="black", facecolor="white")
)

# ----------------- 新增部分：添加右侧纵轴显示平均延迟 -----------------
ax2 = ax.twinx()
ax2.set_ylim(130, 200)
ax2.tick_params(which="major", direction="in", length=4, width=1, grid_color="#666666", grid_alpha=0.7)

# 低时间范围 (0-800) 采用更高的分辨率
low_range_indices = np.arange(0, 400, 800)  # 每 800 取一个点（注意：这里仅取到0）
high_range_indices = np.arange(800, len(new_time_50), 800)  # 每800取一个点
combined_indices_50 = np.concatenate((low_range_indices, high_range_indices))

# 绘制数据
ax2.plot(np.array(new_time_50)[combined_indices_50], np.array(new_latency_50)[combined_indices_50], 
         label="延迟", color="purple", linestyle="--")

ax2.set_ylabel("平均包延迟", fontproperties=chinese_font)
ax2.yaxis.set_label_coords(1.08, 0.4)  # x 控制左右，y 控制上下
x_pos = ax2.get_xlim()[1] + 2800  # 控制横向位置（右移/左移）
y_pos = ax2.get_ylim()[0] + (ax2.get_ylim()[1] - ax2.get_ylim()[0]) / 2 +10  # 控制纵向位置（上移/下移）

ax2.text(x_pos, y_pos, "[cycles]", 
         fontproperties=times_new_roman, fontsize=10,
         verticalalignment='center', horizontalalignment='left',
         rotation=90)  # 逆时针旋转 90 度

ax2.set_yticks([130, 140, 150, 160, 170, 180, 190, 200])

ax2.legend(loc="upper left", fontsize=8)
ax2.legend(prop=chinese_font) 


# 获取两个轴的图例信息
handles1, labels1 = ax.get_legend_handles_labels()   # 吞吐量图例
handles2, labels2 = ax2.get_legend_handles_labels()  # 延迟图例

# 合并图例
handles = handles1 + handles2
labels = labels1 + labels2

# 统一添加合并后的图例
ax.legend(handles, labels, loc="lower right", fontsize=8, 
          prop=chinese_font, frameon=True, edgecolor="black", ncol=1)
# 移除 ax2 独立的图例
ax2.get_legend().remove()

# 调整阴影区域：原 (30000,36000) 改为 (20000,26000)
ax.axvspan(10000, 11700, facecolor='gray', alpha=0.8)
ax.axvspan(11700, 15000, facecolor='gray', alpha=0.5)
ax.axvspan(20000, 26000, facecolor='gray', alpha=0.2)

ax.text(
    x = (10000 + 11700) / 2,  
    y = 0.88,
    s = "A", 
    ha = "center",
    va = "center",
    fontsize = 10,
    color = "black"
)
ax.text(
    x = (11700 + 15000) / 2,  
    y = 0.88,
    s = "B", 
    ha = "center",
    va = "center",
    fontsize = 10,
    color = "black"
)
ax.text(
    x = (20000 + 26000) / 2,  # 调整后的 "C" 注释位置
    y = 0.88,
    s = "C", 
    ha = "center",
    va = "center",
    fontsize = 10,
    color = "black"
)

plt.savefig("fig17.png")
plt.close()
