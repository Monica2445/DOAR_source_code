import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams, font_manager

# Import Helpers Files
import helpers as hlp
np.set_printoptions(suppress=True, precision=2)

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
rcParams["mathtext.fontset"] = "stix"  # 保证数学模式字体一致


# Colors and markers for plotting
# ["#BB9727","#54B345","#32B897","#05B9E2","#8983BF","#C76DA2","#F27970"]
# colors = ["#E08B00", "#2F8E23", "#1D9770", "#0084C8", "#5E52AA", "#9F3E6A", "#D84329", "#F0E442"]
colors = [
"#D58A33", "#4B9B52", "#3A8F78", "#4092B6", "#726BAA", "#A15F75", 
    "#FF0000", # 深红色，突出重点
    "#F0E442",
]

markers = ["o", "s", "^", "d", "p", "v", "*", "+"]

titles = ["(a) N_MIXED_UA(75,25)", "(b) N_MIXED_UA(50,50)", "(c) N_MIXED_UA(25,75)"]

def create_accuracy_plot():
    # One plot for latency, one for throughput
    for metric in ["latency"]:
        (fig, ax) = plt.subplots(2, 3, figsize = (12,8), dpi=300)
        plt.subplots_adjust(left=0.09, right=0.9, top=0.85, bottom=0.25, wspace=0.3, hspace=0.45)
        # fig, ax = plt.subplots(2, 3, figsize=(18, 12), dpi=300)
        ax = ax.flatten()  # Flatten to 1D array for easy indexing

    # Define traffic types
    traffic_types = ["nl_mixed_bu(75,25)", "nl_mixed_bu(50,50)", "nl_mixed_bu(25,75)"]

    # Define routing and fault-tolerant schemes
    routing_schemes = ["vlb", "PAR_W2L_avg_offset", "DOAR", "DOAR_Fault_Tolerant_100_latency"]

    # Number of schemes per traffic type
    schemes = routing_schemes
    num_schemes = len(schemes)

    # Define bar width and positions
    bar_width = 0.15
    hop_counts = np.arange(1, 7)  # 假设跳数从1到6

    for idx, traffic in enumerate(traffic_types):
        scheme_percentages = []
        labels = []
        for s_idx, scheme in enumerate(schemes):
            path = f"results/new_mix_large1/dragonflynew_{traffic}_{scheme}.json"

            if os.path.exists(path):
                results = hlp.read_file(path)

                found_count = 0
                total_counts = np.zeros(6)


                for key in sorted(results.keys(), key=float, reverse=True):
                    counts = results[key].get("hops", {}).get("count", [])

                    if len(counts) == 6:
                        found_count += 1

                        if found_count == 2:
                            total_counts = np.array(counts)
                            break

                # 计算百分比
                total = total_counts.sum()
                if total > 0:
                    percentages = (total_counts / total) * 100
                    print(percentages)
                else:
                    percentages = np.zeros_like(total_counts)

                scheme_percentages.append(percentages)
                labels.append(name_mapping.get(scheme, scheme))

            else:
                print(f"File not found: {path}")
                scheme_percentages.append(np.zeros(6))
                labels.append(name_mapping.get(scheme, scheme))

        # Convert to numpy array for easier manipulation
        scheme_percentages = np.array(scheme_percentages)
        ax[idx].set_axisbelow(True)
        ax[idx].grid(axis='y', which="major", linestyle="--", linewidth=0.8, color="#666666")
                # 禁用次级网格
        ax[idx].grid(visible=False, which="minor")

        # 重新设置主刻度线的位置
        ax[idx].tick_params(axis='x', which="major", direction="in", length=0, width=1, grid_color="#666666", grid_alpha=0.7)
        ax[idx].tick_params(axis='y', which="major", direction="in", length=4, width=1, grid_color="#666666", grid_alpha=0.7)
        colors_bar = ["#FFFFFF", "#DDDDDD", "#BBBBBB", "#888888", "#555555", "#222222"]
        hatches = ["", "////////", "", "\\\\\\\\\\\\\\", "", ""]

        # Plot grouped bars with percentages
        for s in range(num_schemes):
            ax[idx].bar(
                hop_counts + (s - num_schemes / 2) * bar_width + bar_width / 2,
                scheme_percentages[s],
                width=bar_width,
                color=colors_bar[s % len(colors_bar)],
                hatch=hatches[s % len(hatches)],
                label=labels[s],
                edgecolor='black',  # 边框颜色
                linewidth=0.5       # 边框粗细，可根据需求调整
            )

        # Configure the subplot
        ax[idx].set_xlabel("Number of Hops")
        ax[idx].set_ylabel("Percentage of Packets [%]")
        #ax[idx].text(0.5, -0.25, titles[idx], ha='center', va='center', transform=ax[idx].transAxes, fontsize=12)

        ax[idx].set_xticks(hop_counts)
        ax[idx].set_xticklabels([str(hop) for hop in hop_counts])
        ax[idx].set_ylim(0, 90)
        # ax[idx].grid(True, linestyle="--", linewidth=0.5, alpha=0.7)

        # Add legend
        ax[idx].legend(
            loc="upper center",
            fontsize=8,
            bbox_to_anchor=(0.5, 1.15),
            ncol=4,
            columnspacing=0.65,
            handletextpad=0.5,
            labelspacing=0.5,    # 图例行间距（默认是0.5）
            frameon=True,  # 开启图例边框
            edgecolor="black"  # 设置边框颜色为黑色
        )

        # Define routing styles for legend
        routing_styles = {}

        # One subplot per topology
        for (j, traffic) in enumerate(["nl_mixed_bu(75,25)", "nl_mixed_bu(50,50)", "nl_mixed_bu(25,75)"]):
            for (i, routing) in enumerate(["min", "vlb",  "UGAL_L", "UGAL_G" ,"PAR", "PAR_W2L_avg_offset", "DOAR", "DOAR_Fault_Tolerant_100_latency"]):
                # Read data
                latencies = []
                injection_rates = []

                path_bs = "results/new_mix_large1/dragonflynew_%s_%s.json" % (traffic, routing)
                # BookSim
                if os.path.exists(path_bs):
                    results_bs = hlp.read_file(path_bs)
                    if metric == "latency":
                        for key in sorted(results_bs.keys(), key=float):
                            latencies.append(results_bs[key]["packet_latency"]["avg"])  
                            injection_rates.append(float(key))

                # Plot the data
                xvals = injection_rates
                yvals = latencies
                line, = ax[j+3].plot(xvals, yvals, label = f"{routing}", marker=markers[i], color=colors[i], markerfacecolor="none")

                # Add handles and labels for the legend
                display_name = name_mapping.get(routing, routing)
                if display_name not in routing_styles:
                    routing_styles[display_name] = line

                # Configure the sub-plot
                ax[j+3].grid(visible=True, which="major", linestyle="--", linewidth=0.8, color="#666666")  # 仅在主刻度显示虚线

                # 禁用次级网格
                ax[j+3].grid(visible=False, which="minor")

                # 重新设置主刻度线的位置
                ax[j+3].tick_params(which="major", direction="in", length=4, width=1, grid_color="#666666", grid_alpha=0.7)

                # Generate ticks based on traffic pattern
                if traffic == "nl_mixed_bu(25,75)":
                    ticks = np.arange(0, 0.61, 0.05)
                    tick_labels = ["","","0.1","","0.2","","0.3","","0.4","","0.5","","0.6"]
                elif traffic == "nl_mixed_bu(50,50)":
                    ticks = np.arange(0, 0.71, 0.05)
                    tick_labels = ["","","0.1","","0.2","","0.3","","0.4","","0.5","","0.6","","0.7"]
                else:
                    ticks = np.arange(0, 0.81, 0.05)
                    tick_labels = ["","","0.1","","0.2","","0.3","","0.4","","0.5","","0.6","","0.7","","0.8"]

                ax[j+3].set_xticks(ticks)
                ax[j+3].set_xticklabels(tick_labels)

                # Axis labels and title
                ax[j+3].set_xlabel("Injection Rate [flits/cycle/node]")
                ax[j+3].text(0.5, -0.25, titles[j], ha='center', va='center', transform=ax[j+3].transAxes, fontsize=12)
                ax[j+3].set_ylabel("Latency [cycles]" if metric == "latency" else "Throughput [%]")

                # Y-axis limits
                ax[j+3].set_ylim(100, 400)
                ax[j+3].set_xlim(0, ticks[-1])

            # Add a legend specific to each subplot
            ax[j+3].legend(
                routing_styles.values(),
                routing_styles.keys(),
                loc="upper center",
                fontsize=8,
                bbox_to_anchor=(0.5, 1.23),
                ncol=4,
                columnspacing=0.28,
                handletextpad=0.5,
                labelspacing=0.5,    # 图例行间距（默认是0.5）
                frameon=True,  # 开启图例边框
                edgecolor="black"  # 设置边框颜色为黑色
            )
            
        # Store the plot
        plt.savefig("plots/CJC/fig16.PNG", format='png', dpi=300, bbox_inches='tight')

if __name__ == "__main__":
    create_accuracy_plot()
