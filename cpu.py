import memory

def run_cpu(start_pc, trace):
    pc = start_pc
    komut = memory.read_byte(pc)