import memory
import cpu
import sys
import float8

def run_program(file_name, start_pc=0, trace=False):
    memory.load_program(file_name)
    try:
        cpu.run_cpu(start_pc, trace)
    except float8.FloatOverflowError:
        if not cpu.stop_reason:
            cpu.stop_reason = f"FLOAT OVERFLOW at PC={cpu.pc:02X}"
        cpu.halted = True

def print_state():
    print("OUTPUT:")
    if not cpu.outputs:
        print("None")
    else:
        for item in cpu.outputs:
            print(item)
    print("\nFINAL STATE:")
    if cpu.stop_reason:
        print(cpu.stop_reason)
    for i in range(16):
        print(f"R{i:X}: {cpu.registers[i]:02X}") 

    print("\nChanged Memory:")
    degisenler = memory.get_changed_memory()
    if not degisenler:
        print("None")

    else:
        for adres, deger in degisenler.items():
            print(f"{adres:02X}: {deger:02X}")

def main():
    file_name = None
    start_pc = 0
    trace = False

    args = sys.argv[1:]
    i = 0
    while i < len(args):
        arg = args[i]
        if arg in ("--trace", "-t"):
            trace = True
        elif arg in ("--pc", "--start", "--start-pc") and i + 1 < len(args):
            start_pc = int(args[i + 1], 16)
            i += 1
        elif arg.startswith(("--pc=", "--start=", "--start-pc=")):
            start_pc = int(arg.split("=", 1)[1], 16)
        elif not arg.startswith("-"):
            if file_name is None:
                file_name = arg
            else:
                start_pc = int(arg, 16)
        i += 1

    if not file_name:
        file_name = input("Program dosya adını girin: ").strip()

    run_program(file_name, start_pc=start_pc, trace=trace)
    print_state()
if __name__ == "__main__":
     main() 