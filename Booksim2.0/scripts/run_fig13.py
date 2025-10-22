import math
import subprocess
import helpers as hlp
from multiprocessing import Pool

def run_booksim_simulation_sub(name, precision, saturation_factor, traffic_mode):
    config_path = "Booksim2.0/src/configs/fail_links_large_test/%s.conf" % name 
    # Iterate through loads
    results = {}
    load = (1.0 if traffic_mode == "trace" else 0.001)
    granularity = 0.05
    while True:
        saturation_reached = False
        # Write the BookSim config file
        write_booksim_config(load, config_path)
        # Run BookSim
        proc = subprocess.Popen(['Booksim2.0/src/booksim', config_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        out = proc.stdout.read()
        err = proc.stderr.read()
        # BookSim log files
        out_string = out.decode("utf-8")
        err_string = err.decode("utf-8")
        output_log_path = "logs_booksim/mixed/output_%s_%.5f.log" % (name, load)
        error_log_path = "logs_booksim/mixed/error_%s_%.5f.log" % (name, load)
        with open(output_log_path, "w", encoding = "utf-8") as file:
            file.write(out_string)
        with open(error_log_path, "w", encoding = "utf-8") as file:
            file.write(err_string)
        # If unstable
        if "unstable" in out_string:
            # Saturation point has been reached
            saturation_reached = True
            if load not in results:
                results[load] = {}
            results[load]["packet_latency"] = {
                "avg": 500,
                "min": float('inf'),  # 使用 float('inf') 表示无效的最小值
                "max": float('-inf')  # 使用 float('-inf') 表示无效的最大值
               }
        # If stable: Read results
        else:
            # Read result
            result_lines = out_string.split("\n")[-35:]
            metrics = ["Packet latency","Network latency","Flit latency","Fragmentation","Injected packet rate","Accepted packet rate","Injected flit rate","Accepted flit rate"]
            results[load] = {}
            for (line_idx, line) in enumerate(result_lines):
                for metric in metrics:
                    if (metric + " average") in line:
                        key = metric.lower().replace(" ","_")
                        key_length = len(key.split("_"))	
                        results[load][key] = {}
                        results[load][key]["avg"] = float(result_lines[line_idx].split(" ")[key_length + 2])
                        results[load][key]["min"] = float(result_lines[line_idx+1].split(" ")[2])
                        results[load][key]["max"] = float(result_lines[line_idx+2].split(" ")[2])
                if "Injected packet size average" in line:
                    results[load]["injected_packet_size"] = {}
                    results[load]["injected_packet_size"]["avg"] = float(line.split(" ")[5])
                if "Accepted packet size average" in line:
                    results[load]["accepted_packet_size"] = {}
                    results[load]["accepted_packet_size"]["avg"] = float(line.split(" ")[5])
                if "Hops average" in line:
                    results[load]["hops"] = {}
                    results[load]["hops"]["avg"] = float(line.split(" ")[3])
                if "Total run time" in line:
                    results[load]["total_run_time"] = float(line.split(" ")[3])
                if "Total time needed in cycles average" in line:
                    results[load]["total_run_time_cycles"] = float(line.split(" ")[7])
                if "Hops count" in line:
                    # 提取 Hops count 数据
                    count_data = line.split("[")[1].split("]")[0].strip() 
                    results[load]["hops"]["count"] = [int(x) for x in count_data.split()]  # 转换为整数列表
            # Check if saturation throughput has been reached
            if ("packet_latency" not in results[0.001]):
                break
            if (0.001 in results) and ((results[0.001]["packet_latency"]["avg"] * saturation_factor) < results[load]["packet_latency"]["avg"]):
                saturation_reached = True
        # If we simulate a trace, we only need one simulation 
        if traffic_mode == "trace":
            break
        # If the saturation point has been reached go to finer granularity or abort
        if saturation_reached:
            # We already are at the maximum precision -> Terminate
            if round(granularity, (-int(math.log10(precision)))) <= precision:
                break
            # We can reduce granularity
            else:
                load = (load - granularity) + (granularity / 5)
                granularity *= 0.2
        # Saturation point not reached yet
        elif load < 0.999:
            load = min((0.0 if load == 0.001 else load) + granularity, 0.999)
        # Network can support a load of 0.999 -> Terminate
        else:
            break
    return dict(sorted(results.items()))
            
def run_booksim_simulation(name):
    # Run simulation for multiple loads
    traffic_mode = "synthetic"
    # Check that the design is valid for trace-based simulations
    # Run for different granularities for synthetic traffic, run only once for real traces
    precision = 0.02
    saturation_factor = 7
    return run_booksim_simulation_sub(name, precision, saturation_factor, traffic_mode)

def write_booksim_config(load, path):

    booksim_config_file = {}

    # Add parameters for BookSim2 that were not in the RapidChiplet booksim config file
    booksim_config_file["injection_rate"] = load

    # Convert config to file format
    config_lines = [(key + " = " + str(booksim_config_file[key]) + ";") for key in booksim_config_file]
    # Store the file
    with open(path, "r") as file:
        lines = file.readlines()

    # 过滤掉包含目标字符串的行
    target_string = "injection_rate ="
    filtered_lines = [line for line in lines if target_string not in line]
    with open(path, "w") as file:
        file.truncate(0)
        for line in filtered_lines:
            file.write(line)
        for line in config_lines:
            file.write(line + "\n")

def run_parallel_simulation(args):
    # 用于并行运行的封装函数，接收参数进行模拟
    pattern, route = args
    name = "dragonflynew_%s_%s" % (pattern, route)
    results = run_booksim_simulation(name)
    result_path = "results/new_mix_large/%s.json" % name
    hlp.write_file(result_path, results)

if __name__ == "__main__":
    traffic_patterns = [
        "rl_mixed_ru(25,75)", "rl_mixed_ru(50,50)", "rl_mixed_ru(75,25)",
        "rl_mixed_bu(25,75)", "rl_mixed_bu(50,50)", "rl_mixed_bu(75,25)",
        "nl_mixed_ru(25,75)", "nl_mixed_ru(50,50)", "nl_mixed_ru(75,25)",
        "nl_mixed_bu(25,75)", "nl_mixed_bu(50,50)", "nl_mixed_bu(75,25)"
    ]

    routing = ["DOAR"]#"min", "vlb", "UGAL_L", "UGAL_G", "PAR", "PAR_W2L_avg_offset", "DOAR"

    # 创建参数列表，每个元素是一个(pattern, route)对
    tasks = [(pattern, route) for pattern in traffic_patterns for route in routing]

    # 创建进程池，指定进程数为 CPU 核心数
    with Pool() as pool:
        pool.map(run_parallel_simulation, tasks)

