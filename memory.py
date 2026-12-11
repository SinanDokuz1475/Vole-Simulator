memory = [0] * 256
initial_memory = [0] * 256

def read_byte (address):
    return memory[address & 0xFF]

def write_byte(address,value):
    memory[address & 0xFF] = value & 0xFF
