import math
import subprocess
import os
import glob
import helpers as hlp
from multiprocessing import Pool

def run_booksim_simulation_sub(name, traffic_mode):
	config_path = "Booksim2.0/src/configs/DOAR/motif/%s.conf" % name 
	# Iterate through loads
	results = {}

	# Run BookSim
	proc = subprocess.Popen(['Booksim2.0/src/booksim', config_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
	out = proc.stdout.read()
	err = proc.stderr.read()
	# BookSim log files
	out_string = out.decode("utf-8")
	err_string = err.decode("utf-8")
	output_log_path = "logs_booksim/motif/output_%s.log" % (name)
	error_log_path = "logs_booksim/motif/error_%s.log" % (name)
	with open(output_log_path, "w", encoding = "utf-8") as file:
		file.write(out_string)
	with open(error_log_path, "w", encoding = "utf-8") as file:
		file.write(err_string)

	# Read result
	result_lines = out_string.split("\n")[-37:]
	metrics = ["Packet latency","Network latency","Flit latency","Fragmentation","Injected packet rate","Accepted packet rate","Injected flit rate","Accepted flit rate"]
	# results[load] = {}
	for (line_idx, line) in enumerate(result_lines):
		for metric in metrics:
			if (metric + " average") in line:
				key = metric.lower().replace(" ","_")
				key_length = len(key.split("_"))	
				results[key] = {}
				results[key]["avg"] = float(result_lines[line_idx].split(" ")[key_length + 2])
				results[key]["min"] = float(result_lines[line_idx+1].split(" ")[2])
				results[key]["max"] = float(result_lines[line_idx+2].split(" ")[2])
		if "Injected packet size average" in line:
			results["injected_packet_size"] = {}
			results["injected_packet_size"]["avg"] = float(line.split(" ")[5])
		if "Accepted packet size average" in line:
			results["accepted_packet_size"] = {}
			results["accepted_packet_size"]["avg"] = float(line.split(" ")[5])
		if "Hops average" in line:
			results["hops"] = {}
			results["hops"]["avg"] = float(line.split(" ")[3])
		if "Total run time" in line:
			results["total_run_time"] = float(line.split(" ")[3])
		if "Total time needed in cycles average" in line:
			results["total_run_time_cycles"] = float(line.split(" ")[7])
		if "Hops count" in line:
			# 提取 Hops count 数据
			count_data = line.split("[")[1].split("]")[0].strip() 
			results["hops"]["count"] = [int(x) for x in count_data.split()]  # 转换为整数列表
		if "Time taken is" in line:
			tokens = line.split(" ")
			results["run_cycles"] = int(tokens[3])

	return dict(sorted(results.items()))
			
def run_booksim_simulation(name):
	# Run simulation for multiple loads
	traffic_mode = "synthetic"
	# Check that the design is valid for trace-based simulations
	# Run for different granularities for synthetic traffic, run only once for real traces
	return run_booksim_simulation_sub(name, traffic_mode)

def run_parallel_simulation(args):
    # 用于并行运行的封装函数，接收参数进行模拟
    pattern, route = args
    name = "dragonflynew_%s_%s" % (pattern, route)
    results = run_booksim_simulation(name)
    result_path = "results/DOAR/motif/%s.json" % name
    hlp.write_file(result_path, results)

if __name__ == "__main__":
    #清理 logs_booksim/DOAR 中的所有 .log 文件
    log_dir = "logs_booksim/motif"
    log_files = glob.glob(os.path.join(log_dir, "*.log"))
    for log_file in log_files:
        os.remove(log_file)

    traffic_patterns = ["allreduce", "fft3d", "halo3d", "lu", "stencil5d", "lulesh"]#"allreduce", "fft3d", "halo3d", "lu", "stencil5d"
    routing = ["DOAR"]# "min", "vlb", "UGAL_L", "UGAL_G", "PAR", "PAR_W2L_avg_offset", "DOAR", "UGAL_LE", "TPR"

    # 创建参数列表，每个元素是一个(pattern, route)对
    tasks = [(pattern, route) for pattern in traffic_patterns for route in routing]

    # 创建进程池，指定进程数为 CPU 核心数
    with Pool() as pool:
        pool.map(run_parallel_simulation, tasks)
