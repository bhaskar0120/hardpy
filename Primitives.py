from Node import Mux, Cat, Const, Node, Slice

def mux(sel, a, b):
    return Mux(sel,a,b)

def cat(*nodes):
    return Cat(*nodes)

def priority(op, cases, default):
    t = default 
    for value, load in reversed(cases):
        value = value if isinstance(value, Node) else Const(value, op.width)
        e = (op == value)
        t = mux(e, load, t)
    return t

def pack(*nodes):
    meta = []
    last = 0
    for node in reversed(nodes):
        meta.append((node.name, last + node.width - 1, last))
        last += node.width
    return (meta, cat(*nodes))

def unpack(meta, pd):
    return [Slice(pd, hi, lo).wire(name) for name, hi, lo in meta]
        
