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
