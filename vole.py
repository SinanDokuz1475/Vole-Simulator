import memory
import cpu
import sys

def run_program(file_name):
    memory.load_program(file_name)
    cpu.reset()
    while not cpu.halted:
        cpu.step()

def print_state():
    print("=== FINAL STATE ===")
    print("Registers:")
    for i in range(16):
        print(f"R{i:X}: {cpu.registers[i]:02X}") 

    print("\nChanged Memory :")
    degisenler = memory.get_changed_memory()
    if not degisenler:
        print("None")

    else:
        for adres, deger in degisenler.items():
            print(f"{adres:02X}: {deger:02X}")

def main():
    if len(sys.argv) > 1:
        file_name = sys.argv[1]
    else:
        file_name = input("Program dosya adını girin: ").strip()

    run_program(file_name)
    print_state()


if __name__ == "__main__":
    main()