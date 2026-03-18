from Node import Mux, Cat, Const, Node, Slice

# --- existing functions fixed ---

def mux(sel, a, b):
    return Mux(sel, a, b)

def cat(*nodes):
    return Cat(*nodes)

def const(value, width):
    return Const(value, width)

def priority(sel, cases, default):
    """
    Priority mux — first matching condition wins.

    priority(sel, [
        (0b00, val0),
        (0b01, val1),
    ], default=val2)
    """
    t = default
    for value, load in reversed(cases):
        value = value if isinstance(value, Node) else Const(value, sel.width)
        t = mux(sel == value, load, t)
    return t

def pack(*nodes):
    """
    Pack nodes into a single wide cat node, with metadata for unpacking.

    meta, packed = pack(a, b, c)
    a, b, c      = unpack(meta, packed.wire("bus"))
    """
    total  = sum(n.width for n in nodes)
    meta   = []
    cursor = total
    for node in nodes:
        high = cursor - 1
        low  = cursor - node.width
        meta.append((getattr(node, "name", None), high, low))
        cursor -= node.width
    return (meta, cat(*nodes))

def unpack(meta, node):
    """Reverse of pack — slices node back into original parts, in original order."""
    return [Slice(node,hi,lo).wire(name) if name else Slice(node,hi,lo)
            for name, hi, lo in meta]



def decode(sel, n):
    """
    One-hot decoder — returns list of n 1-bit nodes.

    enables = decode(state, 4)
    enables[0]   →  state == 0
    enables[1]   →  state == 1
    """
    return [sel == Const(i, sel.width) for i in range(n)]
