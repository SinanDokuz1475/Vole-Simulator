class FloatOverflowError(Exception):
    pass

def unpack_float8(byte_val):
    byte_val &= 0xFF
    sign = (byte_val >> 7) & 0x01
    exponent = ((byte_val >> 4) & 0x07) - 4
    mantissa = byte_val & 0x0F
    return sign, exponent, mantissa

def pack_float8(sign, exponent, mantissa):
    if mantissa == 0:
        return 0x00
    raw_exp = (exponent + 4) & 0x07
    return ((sign & 0x01) << 7) | (raw_exp << 4) | (mantissa & 0x0F)

def add_float8(byte1, byte2):
    byte1 &= 0xFF
    byte2 &= 0xFF

    if byte1 == 0x00:
        return byte2
    if byte2 == 0x00:
        return byte1

    s1, e1, m1 = unpack_float8(byte1)
    s2, e2, m2 = unpack_float8(byte2)

    if m1 == 0:
        return 0x00 if m2 == 0 else byte2
    if m2 == 0:
        return byte1

    # Hizalama sırasında sağa kaydırılan bitlerin hemen kaybolmaması için 12 bit tampon
    GUARD_BITS = 12
    aligned_m1 = m1 << GUARD_BITS
    aligned_m2 = m2 << GUARD_BITS

    if e1 > e2:
        aligned_m2 >>= (e1 - e2)
        result_exp = e1
    elif e2 > e1:
        aligned_m1 >>= (e2 - e1)
        result_exp = e2
    else:
        result_exp = e1

    val1 = -aligned_m1 if s1 == 1 else aligned_m1
    val2 = -aligned_m2 if s2 == 1 else aligned_m2
    total = val1 + val2

    if total == 0:
        return 0x00

    result_sign = 1 if total < 0 else 0
    magnitude = abs(total)

    NORM_MIN = 1 << (GUARD_BITS + 3)
    NORM_MAX = 1 << (GUARD_BITS + 4)

    while magnitude >= NORM_MAX:
        magnitude >>= 1
        result_exp += 1

    while magnitude < NORM_MIN:
        magnitude <<= 1
        result_exp -= 1

    if result_exp > 3:
        raise FloatOverflowError("FLOAT OVERFLOW")
    if result_exp < -4:
        return 0x00

    final_mantissa = (magnitude >> GUARD_BITS) & 0x0F
    return pack_float8(result_sign, result_exp, final_mantissa)

def format_float8(byte_val):
    byte_val &= 0xFF
    if byte_val == 0x00:
        return "0.0"
    sign, exponent, mantissa = unpack_float8(byte_val)
    if mantissa == 0:
        return "0.0"
    value = (mantissa / 16.0) * (2.0 ** exponent)
    return str(-value if sign == 1 else value)
