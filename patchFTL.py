import sys
import re
import math
path_patchinfo = "../FTL"
path_synfiles = "../DC/results"
path_pnrfiles = "../Innovus/results"

# Benchmark list
file_name_list = ["b14_C", "b15_C", "b17_C", "b20_C", "b21_C", "b22_C", "c1908", "c5315", "c6288", "c7552", "s13207", "s15850", "s208", "s35932", "s38417", "s38584", "s5378", "s9234", "fftmain", "filter", "fpu_mul", "multiplier", "sha512"]
cat_list = ["dirL0", "dirL5", "dirL7", "dirL9", "dirL11"]

def parse_patchinfo(file_path):
    patches = []
    with open(file_path) as f:
        for line in f:
            parts = line.strip().split(', ')
            if not parts or len(parts) < 8:
                continue
            name, cell_type, delay, area, power, output, *inputs = parts
            patches.append({
                'name': name,
                'direction': name[0],
                'cell_type': cell_type,
                'delay': float(delay),
                'area': float(area),
                'power': float(power),
                'output': output,
                'inputs': inputs
            })
    return patches

def find_block_indices(lines, keyword):
    start_idx = end_idx = None
    pattern = rf'^\s*{keyword}\b'
    for i, line in enumerate(lines):
        if line.strip().startswith('//'):
            continue
        if re.match(pattern, line):
            start_idx = i
            for j in range(i, len(lines)):
                if lines[j].strip().startswith('//'):
                    continue
                if ';' in lines[j]:
                    end_idx = j
                    break
            break
    return start_idx, end_idx

def patch_verilog(infile, outfile, patches):
    with open(infile) as f:
        lines = f.readlines()

    # Modify module name
    # lines = [re.sub(rf"\bmodule\s+{design}_hyb\b", f"module {design}_patched", line) for line in lines]

    # Find lines
    module_start_idx, module_end_idx = find_block_indices(lines, "module")
    wire_start_idx, wire_end_idx = find_block_indices(lines, "wire")
    input_start_idx, input_end_idx = find_block_indices(lines, "input")
    output_start_idx, output_end_idx = find_block_indices(lines, "output")
    end_idx = next((i for i, l in enumerate(lines) if l.strip().startswith("endmodule") or l.strip().startswith(".end")), None)
    
    # Gather and modify the wire declaration
    wire_lines = lines[wire_start_idx:wire_end_idx + 1]
    full_wire_line = ''.join(wire_lines).strip().rstrip(';')
    existing_wires = [w.strip() for w in full_wire_line.replace('wire', '').split(',') if w.strip()]

    input_lines = lines[input_start_idx:input_end_idx + 1]
    full_input_line = ''.join(input_lines).strip().rstrip(';')
    existing_inputs = [i.strip() for i in full_input_line.replace('input', '').split(',') if i.strip()]

    output_lines = lines[output_start_idx:output_end_idx + 1]
    full_output_line = ''.join(output_lines).strip().rstrip(';')
    existing_outputs = [o.strip() for o in full_output_line.replace('output', '').split(',') if o.strip()]

    module_lines = ''.join(lines[module_start_idx:module_end_idx + 1])
    port_list_str = re.search(r'\((.*)\);', module_lines, re.DOTALL).group(1)
    existing_ports = {p.strip() for p in port_list_str.split(',') if p.strip()}

    # Collect new wires/inputs/outputs from patch info
    new_wires = set()
    # rm_wires = set()
    new_inputs = set()
    rm_inputs = set()
    new_outputs = set()
    rm_outputs = set()
    for patch in patches:
        inputs = patch['inputs']
        output = patch['output']

        if patch['direction'] == 'O':
            new_wires.update(inputs)
            rm_outputs.update(inputs)
            new_outputs.add(output)
        else:
            new_wires.add(output)
            rm_inputs.add(output)
            new_inputs.update(inputs)

        # pad to 5 inputs
        inputs += [inputs[-1]] * (5 - len(inputs))  

        # Add cell instantiation before end
        inst_line = f"  FTL_{patch['cell_type']} {patch['name']} (.I0({inputs[0]}), .I1({inputs[1]}), .I2({inputs[2]}), .I3({inputs[3]}), .I4({inputs[4]}), .O0({output}));\n"
        lines.insert(end_idx, inst_line)

    # Update modole/wires/inputs/outputs, in reversed order to avoid index shifting
    all_wires = sorted(set(existing_wires).union(new_wires))
    updated_wire_line = '  wire ' + ', '.join(all_wires) + ';\n'
    lines[wire_start_idx:wire_end_idx + 1] = [updated_wire_line]

    all_outputs = sorted(set(existing_outputs)-rm_outputs | new_outputs)
    updated_output_line = '  output ' + ', '.join(all_outputs) + ';\n'
    lines[output_start_idx:output_end_idx + 1] = [updated_output_line]

    all_inputs = sorted(set(existing_inputs)-rm_inputs | new_inputs)
    updated_input_line = '  input ' + ', '.join(all_inputs) + ';\n'
    lines[input_start_idx:input_end_idx + 1] = [updated_input_line]

    all_ports = sorted(set(existing_ports)-rm_inputs-rm_outputs | new_inputs | new_outputs)
    module_header = re.match(r'(module\s+\w+\s*)\(', lines[module_start_idx]).group(1)
    port_lines = '  ' + ',  '.join(sorted(all_ports))
    new_module = module_header + '(' + port_lines + ');\n'
    lines[module_start_idx:module_end_idx + 1] = [new_module]

    with open(outfile, 'w') as f:
        f.writelines(lines)

def patch_sdc(infile, outfile, patches):
    with open(infile) as f:
        lines = f.readlines()

    # Collect new wires/inputs/outputs from patch info
    new_inputs = set()
    rm_inputs = set()
    new_outputs = set()
    rm_outputs = set()
    for patch in patches:
        inputs = patch['inputs']
        output = patch['output']

        if patch['direction'] == 'O':
            rm_outputs.update(inputs)
            new_outputs.add(output)
        else:
            rm_inputs.add(output)
            new_inputs.update(inputs)

    # Remove lines
    new_lines = []
    max_delay = 0
    for line in lines:
        skip = False
        if any(f"[get_ports {pin}]" in line for pin in rm_inputs):
            skip = True
        if any(f"[get_ports {pin}]" in line for pin in rm_outputs):
            skip = True
        if not skip:
            new_lines.append(line)
        
        # Handle set_max_delay for outputs
        if max_delay is 0 and not skip:
            match = re.match(r"set_max_delay\s+([\d.]+)\s+-to\s+\[get_ports\s+(\S+)\]", line)
            if match:
                max_delay = float(match.group(1))
    
    # Add lines
    for o in new_outputs:
        new_lines.append(f"set_load -pin_load 0.05 [get_ports {o}]\n")
        new_lines.append(f"set_max_delay {max_delay} -to [get_ports {o}]\n")
    for i in new_inputs:
        new_lines.append(f"set_input_delay 0  [get_ports {i}]\n")
            
    with open(outfile, 'w') as f:
        f.writelines(new_lines)

if __name__ == "__main__":
    if len(sys.argv) != 1:
        print("Usage: python patchFTL.py")
        sys.exit(1)

    for cat in cat_list:
        for file_name in file_name_list:
            patchinfo_file = f"{path_patchinfo}/{cat}/{file_name}_patchinfo.txt"
            patches = parse_patchinfo(patchinfo_file)

            v_infile = f"{path_synfiles}/{cat}/Netlist/{file_name}_hyb_SYN.v"
            v_outfile = f"{path_pnrfiles}/{cat}/Netlist/{file_name}_patched.v"
            patch_verilog(v_infile, v_outfile, patches)
            
            sdc_infile = f"{path_synfiles}/{cat}/Netlist/{file_name}_hyb_SYN.sdc"
            sdc_outfile = f"{path_pnrfiles}/{cat}/Netlist/{file_name}_patched.sdc"
            patch_sdc(sdc_infile, sdc_outfile, patches)

            print(f"Patched files: {v_outfile}, {sdc_outfile}")
