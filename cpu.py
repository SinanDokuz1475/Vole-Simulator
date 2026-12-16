import memory
import float8

registers = [0] * 16
pc = 0
halted = False
halt_reason = None
stop_reason = None
outputs = []
step_count = 0
ir = 0
overflow = False

def reset():
    global registers, pc, halted, step_count
    global halt_reason, ir, overflow, stop_reason, outputs

    step_count = 0
    registers = [0] * 16
    pc = 0
    halted = False
    halt_reason = None
    stop_reason = None
    outputs = []
    ir = 0
    overflow = False

def step():
    global pc, halted, halt_reason, ir, overflow, stop_reason

    komut_pc = pc

    ilk_bayt = memory.read_byte(pc)
    ikinci_bayt = memory.read_byte(pc + 1)

    ir = (ilk_bayt << 8) | ikinci_bayt

    pc = (pc + 2) & 0xFF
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
        hedef = ikinci_bayt & 0x0F
        registers[hedef] = registers[kaynak]

    elif opcode == 0x5:#ADD
        kaynak1 = (ikinci_bayt >> 4) & 0x0F
        kaynak2 = ikinci_bayt & 0x0F

        if registers[kaynak1] > 127:
            sayi1 = registers[kaynak1] - 256
        else:
            sayi1 = registers[kaynak1]

        if registers[kaynak2] > 127:
            sayi2 = registers[kaynak2] - 256
        else:
            sayi2 = registers[kaynak2]

        toplam = sayi1 + sayi2
        overflow = toplam > 127 or toplam < -128
        registers[register] = toplam & 0xFF

    elif opcode == 0x6:# ADD FLOAT
        kaynak1 = (ikinci_bayt >> 4) & 0x0F
        kaynak2 = ikinci_bayt & 0x0F

        try:
            registers[register] = float8.add_float8(registers[kaynak1],registers[kaynak2])

        except float8.FloatOverflowError:
            halted = True
            halt_reason = f"FLOAT OVERFLOW at PC={komut_pc:02X}"
            stop_reason = halt_reason

    elif opcode == 0x7:#OR
        kaynak1 = (ikinci_bayt >> 4) & 0x0F
        kaynak2 = ikinci_bayt & 0x0F
        registers[register] = (registers[kaynak1] | registers[kaynak2]) & 0xFF

    elif opcode == 0x8:#AND
        kaynak1 = (ikinci_bayt >> 4) & 0x0F
        kaynak2 = ikinci_bayt & 0x0F
        registers[register] = (registers[kaynak1] & registers[kaynak2]) & 0xFF

    elif opcode == 0x9:#XOR
        kaynak1 = (ikinci_bayt >> 4) & 0x0F
        kaynak2 = ikinci_bayt & 0x0F
        registers[register] = (registers[kaynak1] ^ registers[kaynak2]) & 0xFF

    elif opcode == 0xA:#ROTATE
        x = ikinci_bayt & 0x0F
        x = x % 8
        deger = registers[register]
        sonuc = ((deger >> x) | (deger << (8 - x))) & 0xFF
        registers[register] = sonuc

    elif opcode == 0xB:#JUMP
        adres = ikinci_bayt
        if register == 0 or registers[register] == registers[0]:
            pc = adres

    elif opcode == 0xD:# INDIRECT LOAD
        kaynak = ikinci_bayt & 0x0F
        registers[register] = memory.read_byte(registers[kaynak])

    elif opcode == 0xE:  # INDIRECT STORE
        kaynak = ikinci_bayt & 0x0F
        memory.write_byte(registers[kaynak], registers[register])

    elif opcode == 0xF:  # PRINT
        x = ikinci_bayt & 0x0F
        val = registers[register]
        if x == 0:
            outputs.append(f"{val:02X}")
        elif x == 1:
            signed_val = val - 256 if val > 127 else val
            outputs.append(str(signed_val))
        elif x == 2:
            outputs.append(chr(val))
        elif x == 3:
            outputs.append(float8.format_float8(val))

    elif opcode == 0xC:
            halted = True
            halt_reason = f"HALT at PC={komut_pc:02X}"
            stop_reason = halt_reason

    elif opcode == 0x0:
        halted = True
        halt_reason = f"INVALID INSTRUCTION at PC={komut_pc:02X}"
        stop_reason = halt_reason

def run_cpu(start_pc, trace):
    global pc, step_count, halted, halt_reason, overflow, stop_reason

    reset()
    pc = start_pc & 0xFF

    while not halted:
        if step_count >= 1000:
            halt_reason = "STEP LIMIT REACHED"
            stop_reason = halt_reason
            halted = True
            break

        eski_pc = pc
        eski_registers = registers.copy()
        eski_memory = memory.memory.copy()

        overflow = False
        step()
        step_count += 1
        if trace:
            komut = disassemble(ir)
            print(f"Step: {step_count} | PC: {eski_pc:02X} | IR: {ir:04X} | {komut}")

            for i in range(16):
                if registers[i] != eski_registers[i]:
                    print(f"R{i:X}: {eski_registers[i]:02X} -> {registers[i]:02X}")

            if overflow:
                print("OVERFLOW: True")

            for i in range(256):
                if memory.memory[i] != eski_memory[i]:
                     print(f"Memory[{i:02X}]: {eski_memory[i]:02X} -> {memory.memory[i]:02X}")

def disassemble(ir):
    opcode = (ir >> 12) & 0x0F
    register = (ir >> 8) & 0x0F
    ikinci_bayt = ir & 0xFF

    if opcode == 0x1:#LOAD
        return f"LOAD R{register:X}, {ikinci_bayt:02X}"
    elif opcode == 0x2:#LOAD IMMEDIATE
        return f"LOADI R{register:X}, {ikinci_bayt:02X}"
    elif opcode == 0x3:#STORE
        return f"STORE R{register:X}, {ikinci_bayt:02X}"
    elif opcode == 0x4:#MOVE
        kaynak = (ikinci_bayt >> 4) & 0x0F
        hedef = ikinci_bayt & 0x0F
        return f"MOVE R{kaynak:X}, R{hedef:X}"
    elif opcode == 0x5:#ADD
        kaynak1 = (ikinci_bayt >> 4) & 0x0F
        kaynak2 = ikinci_bayt & 0x0F
        return f"ADD R{register:X}, R{kaynak1:X}, R{kaynak2:X}"
    elif opcode == 0x6:
        kaynak1 = (ikinci_bayt >> 4) & 0x0F
        kaynak2 = ikinci_bayt & 0x0F
        return f"ADDF R{register:X}, R{kaynak1:X}, R{kaynak2:X}"
    elif opcode == 0x7:#OR
        kaynak1 = (ikinci_bayt >> 4) & 0x0F
        kaynak2 = ikinci_bayt & 0x0F
        return f"OR R{register:X}, R{kaynak1:X}, R{kaynak2:X}"
    elif opcode == 0x8:#AND
        kaynak1 = (ikinci_bayt >> 4) & 0x0F
        kaynak2 = ikinci_bayt & 0x0F
        return f"AND R{register:X}, R{kaynak1:X}, R{kaynak2:X}"
    elif opcode == 0x9:#XOR
        kaynak1 = (ikinci_bayt >> 4) & 0x0F
        kaynak2 = ikinci_bayt & 0x0F
        return f"XOR R{register:X}, R{kaynak1:X}, R{kaynak2:X}"
    elif opcode == 0xA:#ROTATE
        x = ikinci_bayt & 0x0F
        return f"ROTATE R{register:X}, {x}"
    elif opcode == 0xB:#JUMP
        adres = ikinci_bayt
        return f"JUMP R{register:X}, {adres:02X}"
    elif opcode == 0xF:
        x = ikinci_bayt & 0x0F
        return f"PRINT R{register:X}, {x}"
    elif opcode == 0xD:
        kaynak = ikinci_bayt & 0x0F
        return f"LOAD INDIRECT R{register:X}, R{kaynak:X}"
    elif opcode == 0xE:
        kaynak = ikinci_bayt & 0x0F
        return f"STORE INDIRECT R{register:X}, R{kaynak:X}"
    elif opcode == 0xC:#HALT
        return "HALT"
    else:
        return f"INVALID INSTRUCTION: {ir:04X}"
