import os
import sys
import shutil

# Get the argument
# cat = "original"
cat = "original"

BASE_DIR = "/home/grads/s/shaowei22/DC/results"

# Set general environment variables
os.environ["TECH_DIR"] = "/home/grads/s/shaowei22/Innovus/TECH"
os.environ["MMMC_FILE"] = "/home/grads/s/shaowei22/Innovus/mmmc.tcl"

dirs = ["Placer_Logs", "Placer_Outputs", "Placer_Reports"]
# Benchmark list
# file_name_list = ["b14_C", "b15_C", "b17_C", "b20_C", "b21_C", "b22_C", "c1908", "c5315", "c6288", "c7552", "s13207", "s15850", "s208", "s35932", "s38417", "s38584", "s5378", "s9234", "fftmain", "filter", "fpu_mul", "multiplier", "sha512"]
file_name_list = ["multiplier"]

# CREATE LOG, RESULT, AND OUTPUT DIRECTORIES
# for dir_name in dirs:
#   if os.path.exists(f"{BASE_DIR}/{cat}/{dir_name}"):
#     shutil.rmtree(f"{BASE_DIR}/{cat}/{dir_name}")
#   os.makedirs(f"{BASE_DIR}/{cat}/{dir_name}", exist_ok=True)

for file_name in file_name_list:
  DESIGN = file_name
  
  # Set environment variables
  os.environ["DESIGN"] = DESIGN
  os.environ["BENCHMARK_DIR"] = f"{BASE_DIR}/{cat}/Netlist"
  os.environ["VERILOG_FILE"] = f"{BASE_DIR}/{cat}/Netlist/{file_name}_SYN.v"
  os.environ["SDC_FILE"] = f"{BASE_DIR}/{cat}/Netlist/{file_name}_SYN.sdc"
  os.environ["OUTPUT_DIR"] = f"{BASE_DIR}/{cat}/Placer_Outputs"
  os.environ["REPORT_DIR"] = f"{BASE_DIR}/{cat}/Placer_Reports"
  os.environ["LOG_DIR"] = f"{BASE_DIR}/{cat}/Placer_Logs"

  os.system(f"innovus -files placer.tcl | tee {BASE_DIR}/{cat}/Placer_Logs/{DESIGN}.log")
    