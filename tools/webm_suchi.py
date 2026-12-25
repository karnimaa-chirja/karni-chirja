"""v74 — आवाज़ (webm) की विषय-सूची: किस सेकंड का टुकड़ा फ़ाइल में कहाँ है.

सीधे चलाने पर Chrome 15 सेकंड सुनने के लिए भी 9 MB खींच लेता है (नापा: 25-12-2026), यानी 1,100 बार दबाने में Firebase का महीने भर का हिस्सा खत्म.
app.js saTukde() इस सूची से सिर्फ़ 40 सेकंड आगे तक उतारता है. फ़ाइल वही रहती है, आवाज़ दोबारा नहीं बनती."""


def _v(b, i, id_=False):
    n = 1; m = 0x80
    while not b[i] & m: m >>= 1; n += 1
    v = b[i] if id_ else b[i] & (m - 1)
    for k in range(1, n): v = v << 8 | b[i + k]
    return v, n


def suchi(p, har=4):
    """→ [शुरू का हिस्सा कहाँ तक, कुल बाइट, [हर टुकड़े का शुरू, मिलीसेकंड], [हर टुकड़े का पहला बाइट]]; har = इतने cluster (5-5 सेकंड) का एक टुकड़ा"""
    b = open(p, "rb").read(); i, N, C, init, sc = 0, len(b), [], None, 1_000_000
    while i < N:
        d, n = _v(b, i, True); s, m = _v(b, i + n); h = i + n + m
        if d == 0x18538067: i = h; continue  # Segment: इसके अंदर
        if d == 0x1549A966:  # Info
            j = h
            while j < h + s:
                x, a = _v(b, j, True); y, c = _v(b, j + a)
                if x == 0x2AD7B1: sc = int.from_bytes(b[j + a + c:j + a + c + y], "big")
                j += a + c + y
        if d in (0x1C53BB6B, 0x1F43B675) and init is None: init = i  # Cues या पहला Cluster: इससे पहले का सब = शुरू का हिस्सा
        if d == 0x1F43B675:
            x, a = _v(b, h, True); y, c = _v(b, h + a); assert x == 0xE7, "Cluster में समय नहीं"
            C.append((round(int.from_bytes(b[h + a + c:h + a + c + y], "big") * sc / 1e6), i))
        i = h + s
    assert i == N and init and len(C) > har and all(a[0] < z[0] for a, z in zip(C, C[1:])), f"{p}: webm का ढाँचा अलग है"
    C = C[::har]; return [init, N, [t for t, _ in C], [o for _, o in C]]
