memory = [0] * 256
initial_memory = [0] * 256

def read_byte (address):
    return memory[address & 0xFF]

def write_byte(address,value):
    memory[address & 0xFF] = value & 0xFF

def reset_memory():
    memory[:] = [0] * 256
    initial_memory[:] = [0] * 256

def get_changed_memory():
    changed = {}
    for i in range(256):
        if memory[i] != initial_memory[i]:
            changed[i] = memory[i]
    return changed

def load_program(file_name):
    reset_memory()
    adres = 0 
    with open(file_name, "r",encoding="utf-8")as file:
        for satir in file:
            satir = satir.split("#")[0].split(";")[0].strip()
            if not satir:
                continue
            if ":" in satir:
                adres_kismi, veri_kismi = satir.split(":", 1)
                adres = int(adres_kismi.strip(), 16) & 0xFF
                satir = veri_kismi.strip()

            satir = "".join(satir.split())
            if not satir:
                continue

            for i in range(0, len(satir), 2):
                if adres < 256:
                    bayt = int(satir[i:i + 2], 16)
                    memory[adres] = bayt
                    adres += 1

    initial_memory[:] = memory[:]