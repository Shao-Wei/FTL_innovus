import os
import csv

# set = "postRoute"
# set = "preCTS"
set = "prePlace"

# Define base directory and subdirectories, original/ hybrid may have different paths.

# BASE_DIR = "/home/grads/s/shaowei22/DC/results"
BASE_DIR = "/home/grads/s/shaowei22/Innovus/results"
# dirs = ["original"]
dirs = ["dirL0", "dirL5", "dirL7", "dirL9", "dirL11"]
# file_list = ["b14_C", "b15_C", "b17_C", "b20_C", "b21_C", "b22_C", "c1908", "c5315", "c6288", "c7552", "s13207", "s15850", "s208", "s35932", "s38417", "s38584", "s5378", "s9234", "fftmain", "filter", "fpu_mul", "multiplier", "sha512"]
file_list = ["b14_C_hyb", "b15_C_hyb", "b17_C_hyb", "b20_C_hyb", "b21_C_hyb", "b22_C_hyb", "c1908_hyb", "c5315_hyb", "c6288_hyb", "c7552_hyb", "s13207_hyb", "s15850_hyb", "s208_hyb", "s35932_hyb", "s38417_hyb", "s38584_hyb", "s5378_hyb", "s9234_hyb", "fftmain_hyb", "filter_hyb", "fpu_mul_hyb", "multiplier_hyb", "sha512_hyb"]

# Iterate through each subdirectory
for subdir in dirs:
    # Define the path to Place_Results
    place_results_path = os.path.join(BASE_DIR, subdir, "Placer_Reports")

    ############
    ### AREA ###
    ############
    # Define the output CSV file for this directory
    output_file = f"{BASE_DIR}/{subdir}.{set}.area.csv"

    # Prepare CSV file with header
    with open(output_file, mode="w", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["Design", "Inst Count", "Area"])

        # Check if Place_Results exists
        if os.path.isdir(place_results_path):
            # Iterate through files in file_list
            for file_name in file_list:
                target_file = f"{file_name}.{set}.area.rpt"
                # target_file = f"{file_name}_hyb.{set}.area.rpt"
                file_path = os.path.join(place_results_path, target_file)

                # Check if the target file exists
                if os.path.isfile(file_path):
                    # Read the file and extract line 3
                    with open(file_path, "r") as f:
                        lines = f.readlines()
                        if len(lines) >= 3:
                            # Extract line 3 and split by whitespace
                            line = lines[2].strip()
                            parts = line.split()

                            # Ensure we have exactly 3 parts
                            if len(parts) == 3:
                                design_name, inst_number, area = parts
                                # Write to CSV
                                writer.writerow([design_name, inst_number, area])
                            else:
                                print(f"Error: Line 3 of {file_path} does not contain exactly 3 parts.")
                                writer.writerow([file_name, 0, 0])
                        else:
                            print(f"Error: {file_path} does not have at least 3 lines.")
                            writer.writerow([file_name, 0, 0])
                else:
                    print(f"Error: File not found - {file_path}")
                    # Write to CSV with zeros for missing file
                    writer.writerow([file_name, 0, 0])
        else:
            print(f"Error: Directory not found - {place_results_path}")

    print(f"Data has been written to {output_file}")

    #############
    ### POWER ###
    #############
    # Define the output CSV file for this directory
    output_file = f"{BASE_DIR}/{subdir}.{set}.power.csv"

    # Prepare CSV file with header
    with open(output_file, mode="w", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["design name", "total power (mW)"])

        # Check if Placer_Reports exists
        if os.path.isdir(place_results_path):
            # Iterate through files in file_list
            for file_name in file_list:
                target_file = f"{file_name}.{set}.power.rpt"
                # target_file = f"{file_name}_hyb.{set}.power.rpt"
                file_path = os.path.join(place_results_path, target_file)

                # Check if the target file exists
                if os.path.isfile(file_path):
                    # Read the file and extract Total Power
                    with open(file_path, "r") as f:
                        lines = f.readlines()
                        power_found = False

                        for line in lines:
                            if "Total Power:" in line:
                                parts = line.split()
                                if len(parts) >= 3:
                                    total_power = parts[2].strip()
                                    # Write to CSV
                                    writer.writerow([file_name, total_power])
                                    power_found = True
                                    break

                        if not power_found:
                            print(f"Error: 'Total Power' not found in {file_path}. Writing zero.")
                            writer.writerow([file_name, 0])
                else:
                    print(f"Error: File not found - {file_path}")
                    # Write to CSV with zero for missing file
                    writer.writerow([file_name, 0])
        else:
            print(f"Error: Directory not found - {place_results_path}")
    print(f"Data has been written to {output_file}")
