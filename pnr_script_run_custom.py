import os
import sys
import shutil

if len(sys.argv) != 5:
    print("Usage: python script_name.py <category> <filename> <utility_ratio> <placement_flow>")
    print("Run a single design. Category and filename are passed as arguments to allow each one to run in parallel.")
    sys.exit(1)

# Get the argument
cat = sys.argv[1]
file_name = sys.argv[2]
utility_ratio = sys.argv[3]
placement_flow = sys.argv[4]

BASE_DIR = "/home/grads/s/shaowei22/Innovus/results"

# Set general environment variables
os.environ["TECH_DIR"] = "/home/grads/s/shaowei22/Innovus/TECH"
os.environ["MMMC_FILE"] = "/home/grads/s/shaowei22/Innovus/mmmc.tcl"

dirs = ["Placer_Logs", "Placer_Outputs", "Placer_Reports"]
# Benchmark list
file_name_list = ["b14_C", "b15_C", "b17_C", "b20_C", "b21_C", "b22_C", "c1908", "c5315", "c6288", "c7552", "s13207", "s15850", "s208", "s35932", "s38417", "s38584", "s5378", "s9234", "fftmain", "filter", "fpu_mul", "multiplier", "sha512"]
cat_list = ["dirL0", "dirL5", "dirL7", "dirL9", "dirL11"]

# for cat in cat_list:

# # CREATE LOG, RESULT, AND OUTPUT DIRECTORIES
# for dir_name in dirs:
#   if os.path.exists(f"{BASE_DIR}/{cat}/{dir_name}"):
#     shutil.rmtree(f"{BASE_DIR}/{cat}/{dir_name}")
#   os.makedirs(f"{BASE_DIR}/{cat}/{dir_name}", exist_ok=True)

# for file_name in file_name_list:
# Set environment variables
DESIGN = file_name + "_hyb"
os.environ["DESIGN"] = DESIGN
os.environ["BENCHMARK_DIR"] = f"{BASE_DIR}/{cat}/Netlist"
os.environ["VERILOG_FILE"] = f"{BASE_DIR}/{cat}/Netlist/{file_name}_patched.v"
os.environ["SDC_FILE"] = f"{BASE_DIR}/{cat}/Netlist/{file_name}_patched.sdc"

# os.environ["OUTPUT_DIR"] = f"{BASE_DIR}/{cat}/Placer_Outputs"
# os.environ["REPORT_DIR"] = f"{BASE_DIR}/{cat}/Placer_Reports"
# os.environ["LOG_DIR"] = f"{BASE_DIR}/{cat}/Placer_Logs"
# os.system(f"innovus -files placer.tcl | tee {BASE_DIR}/{cat}/Placer_Logs/{DESIGN}.log")

# Custom to explore utility ratio
test_dir = f"{BASE_DIR}/test"
os.environ["OUTPUT_DIR"] = f"{test_dir}/Placer_Outputs"
os.environ["REPORT_DIR"] = f"{test_dir}/Placer_Reports"
os.environ["LOG_DIR"] = f"{test_dir}/Placer_Logs"

os.environ["UTILITY_RATIO"] = utility_ratio
os.environ["EXTENSION"] = f"ratio_{utility_ratio}"
os.environ["PLACEMENT_FLOW"] = placement_flow
os.system(f"innovus -files placer.tcl | tee {test_dir}/Placer_Logs/{DESIGN}.{utility_ratio}.log")
