def tr(s):
    o = []
    for ch in s:
        c = ord(ch)
        if 0xA00 <= c < 0xA80: o.append(chr(c - 0x100))
        elif 0xA80 <= c < 0xB00: o.append(chr(c - 0x180))
        elif 0x980 <= c < 0xA00: o.append(chr(c - 0x80))
        else: o.append(ch)
    return ''.join(o)
