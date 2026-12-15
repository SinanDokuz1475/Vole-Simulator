import memory

registers = [0] * 16
pc = 0
halted = False

def reset():
    global registers, pc, halted

    registers = [0] * 16
    pc = 0
    halted = False

def step():
    global pc, halted

    ilk_bayt = memory.read_byte(pc)
    ikinci_bayt = memory.read_byte(pc + 1)

    opcode = ilk_bayt >> 4
    register = ilk_bayt & 0x0F

    if opcode == 0x1:
        adres = ikinci_bayt
        registers[register] = memory.read_byte(adres)

    elif opcode == 0x2:
        registers[register] = ikinci_bayt

    elif opcode == 0x3:
        adres = ikinci_bayt
        memory.write_byte(adres, registers[register])

    elif opcode == 0x4:
        kaynak = (ikinci_bayt >> 4) & 0x0F
        registers[register] = registers[kaynak]

    elif opcode == 0xC:
        halted = True

    pc += 2

def run_cpu(start_pc, trace):
    reset()
    global pc
    pc = start_pc