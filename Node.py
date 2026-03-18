# The main Node structure

class Node:
    def __init__(self):
        self.dependencies = []
        self.width = None
        self.module = None

    #Operator overloading
    def __add__(self, other)        :   return Binary_op(self, other, '+')
    def __sub__(self, other)        :   return Binary_op(self, other, '-')
    def __mul__(self, other)        :   return Binary_op(self, other, '*')
    def __truediv__(self, other)    :   return Binary_op(self, other, '/')
    def __mod__(self, other)        :   return Binary_op(self, other, '%')
    def __and__(self, other)        :   return Binary_op(self, other, '&')
    def __or__(self, other)         :   return Binary_op(self, other, '|')
    def __xor__(self, other)        :   return Binary_op(self, other, '^')
    def __lshift__(self, other)     :   return Binary_op(self, other, '<<')
    def __rshift__(self, other)     :   return Binary_op(self, other, '>>')
    def __invert__(self)            :   return Unary_op(self, '~')
    def __eq__(self, other)         :   return Binary_op(self, other, '==')
    def __ne__(self, other)         :   return Binary_op(self, other, '!=')
    def __lt__(self, other)         :   return Binary_op(self, other, '<')
    def __le__(self, other)         :   return Binary_op(self, other, '<=')
    def __gt__(self, other)         :   return Binary_op(self, other, '>')
    def __ge__(self, other)         :   return Binary_op(self, other, '>=')

    def reduce_and(self, other)     :   return Unary_op(self, '&')
    def reduce_not(self, other)     :   return Unary_op(self, '!')
    def reduce_or(self, other)      :   return Unary_op(self, '|')
    def reduce_xor(self, other)     :   return Unary_op(self, '^')
    
    __hash__ = object.__hash__

    def ref(self):
        raise NotImplementedError(f"Must not inherit Node class, Use Singal or *_Op class")

    def decl(self):
        raise NotImplementedError(f"Decl function called on non signal class {self}")

    def assign(self):
        raise NotImplementedError("Assign function called on non signal class {self}")

    def wire(self, name):
        t = Wire(name, self.width)
        t.dependencies = [self]
        return t;

    def stage(self, name, clk=None, rst=None, init=0):
        if not clk:
            if isinstance(self, Reg):
                clk = self._clk
        if not rst:
            if isinstance(self, Reg):
                rst = self._rst
        t = Reg(name, self.width, clk, rst, init)
        t.dependencies = [self]
        return t;

    def msb(self):
        return self[self.width - 1]

    def lsb(self):
        return self[0]

    def repeat(self, n):
        from Helpers import cat
        return cat(*[self] * n)

    def zero_ext(self, new_width):
        if new_width <= self.width:
            raise ValueError(f"zero_ext: new_width ({new_width}) must be > current ({self.width})")
        padding = Const(0, new_width - self.width)
        from Helpers import cat
        return cat(padding, self)

    def sign_ext(self, new_width):
        if new_width <= self.width:
            raise ValueError(f"sign_ext: new_width ({new_width}) must be > current ({self.width})")
        n = new_width - self.width
        sign_bits = self.msb().repeat(n)
        from Helpers import cat
        return cat(sign_bits, self)

    def resize(self, new_width):
        if new_width >= self.width:
            return self.zero_ext(new_width)
        return Slice(self,new_width - 1, 0) # truncate

    def when(self, cond):
        """cond ? self : 0  — gate a signal"""
        from Helpers import mux
        return mux(cond, self, Const(0, self.width))

    def hold(self, en):
        """en ? self : prev  — hold last value when en low"""
        from Helpers import mux
        # prev is resolved at stage time — placeholder wire
        prev = Wire(f"_hold_prev_{id(self)}", self.width)
        return mux(en, self, prev)

    def delay(self, n, clk=None, rst=None):
        """Chain n registers — pipeline delay"""
        if not clk:
            if isinstance(self, Reg):
                clk = self._clk
        if not rst:
            if isinstance(self, Reg):
                rst = self._rst
        node = self
        for i in range(n):
            node = node.stage(f"_delay_{id(self)}_{i}", clk=clk, rst=rst)
        return node

    def _set_module(self, module):
        self.module = module 
        for node in self.dependencies:
            node._set_module(module)


class Const(Node):
    def __init__(self, value, width):
        super().__init__()
        self.value = value
        self.width = width

    def ref(self):
        return f"{self.width}'d{self.value}"

class Binary_op(Node):
    _width_rules = {
        '+' : lambda a, b: max(a, b) + 1,
        '-' : lambda a, b: max(a, b),
        '*' : lambda a, b: a + b,
        '/' : lambda a, b: a,
        '%' : lambda a, b: b,
        '&' : lambda a, b: max(a, b),
        '|' : lambda a, b: max(a, b),
        '^' : lambda a, b: max(a, b),
        '<<': lambda a, b: a,
        '>>': lambda a, b: a,
        '==': lambda a, b: 1,
        '!=': lambda a, b: 1,
        '<' : lambda a, b: 1,
        '<=': lambda a, b: 1,
        '>' : lambda a, b: 1,
        '>=': lambda a, b: 1,
    }

    def __init__(self, a, b, op):
        super().__init__()
        self.dependencies = [a,b]
        self.op = op
        self.width = self._width_rules[op](a.width,b.width)

    def ref(self):
        [a,b] = self.dependencies
        return f"({a.ref()} {self.op} {b.ref()})"

class Unary_op(Node):
    def __init__(self, a, op):
        super().__init__()
        self.dependencies = [a]
        self.width = a.width
        self.op = op

    def ref(self):
        [a] = self.dependencies
        return f"{self.op}{a.ref()}" 

class Mux(Node):
    def __init__(self, sel, on_true, on_false):
        super().__init__()
        if on_true.width != on_false.width:
            raise ValueError(
                f"mux branches must have equal widths, "
                f"got {on_true.width} and {on_false.width}"
            )
        self.dependencies = [sel, on_true, on_false]
        self.width = on_true.width

    def ref(self):
        sel, t, f = self.dependencies
        return f"({sel.ref()} ? {t.ref()} : {f.ref()})"

# Mixin - Declarable: Structs that are actually synthesized into Verilog
class Declarable:
    pass

class Reg(Node, Declarable):
    def __init__(self, name, width=1, clk=None, rst=None, init=0):
        super().__init__()
        self.name = name
        self.width = width
        self._clk = clk
        self._rst = rst
        self.init = init

    def _resolve_clk(self):
        if self._clk:
            return self._clk
        if self.module and self.module.clk:
            return self.module.clk
        raise RuntimeError(
            f"Reg '{self.name}' has no clock — "
            f"pass clk= to stage() or set it on the Module"
            )

    def _resolve_rst(self):
        if self._rst:
            return self._rst
        if self.module and self.module.rst:
            return self.module.rst
        raise RuntimeError(
            f"Reg '{self.name}' has no reset — "
            f"pass rst= to stage() or set it on the Module"
            )

    def ref(self):
        return self.name

    def decl(self):
        if self.width == 1:
            return f"reg {self.name}"
        else:
            return f"reg [{self.width - 1}:0] {self.name}"

    def assign(self):
        clk  = self._resolve_clk().ref()
        rst  = self._resolve_rst().ref()
        dep  = self.dependencies[0].ref()
        return (
            f"always @(posedge {clk} or posedge {rst}) begin\n"
            f"    if ({rst}) {self.name} <= {self.init};\n"
            f"    else {self.name} <= {dep};\n"
            f"end"
            )


class Wire(Node, Declarable):
    def __init__(self, name, width=1):
        super().__init__()
        self.name = name
        self.width = width

    def decl(self):
        if self.width == 1:
            return f"wire {self.name}"
        else:
            return f"wire [{self.width - 1}:0] {self.name}"

    def assign(self):
        if(len(self.dependencies) == 0): 
            raise ValueError(f"{self.name} does not have a driver")
        driver = self.dependencies[0].ref()
        return f"assign {self.name} = {driver};"

    def ref(self):
        return self.name

class VectorIndex(Node):
    def __init__(self, vector, index):
        super().__init__()
        self.vector = vector
        self.index  = index
        self.width  = vector.element_width
        self.dependencies = [vector] if isinstance(index, Node) else []

    def ref(self):
        idx = self.index.ref() if isinstance(self.index, Node) else self.index
        return f"{self.vector.name}[{idx}]"


class Vector(Node, Declarable):
    def __init__(self, name, element_width, size, kind="reg"):
        super().__init__()
        self.name          = name
        self.element_width = element_width
        self.size          = size
        self.kind          = kind

    def __getitem__(self, index):
        if not isinstance(index, (int, Node)):
            raise TypeError(
                f"Vector index must be int or Node, got {type(index).__name__}"
            )
        if isinstance(index, int) and not (0 <= index < self.size):
            raise IndexError(
                f"Vector '{self.name}': index {index} out of range (size={self.size})"
            )
        return VectorIndex(self, index)

    def ref(self):
        return self.name

    def decl(self):
        if self.element_width == 1:
            return f"{self.kind} {self.name} [{self.size - 1}:0];"
        return f"{self.kind} [{self.element_width - 1}:0] {self.name} [{self.size - 1}:0];"

    def assign(self):
        if not self.dependencies:
            return ""
        return f"assign {self.name} = {self.dependencies[0].ref()};"

class Cat(Node):
    def __init__(self, *nodes):
        super().__init__()
        self.dependencies = list(nodes)
        self.width = sum(n.width for n in nodes)

    def ref(self):
        parts = ", ".join(n.ref() for n in self.dependencies)
        return "{" + parts + "}"
    
class Slice(Node):
    def __init__(self, source, high, low):
        super().__init__()
        self.dependencies = [source]
        if high >= source.width or low >= source.width or high < 0 or low < 0 or high < low:
            raise ValueError("Incorrect indexing in {self.ref()}")
        self.high  = high
        self.low   = low
        self.width = high - low + 1

    def ref(self):
        if self.high == self.low:
            return f"{self.dependencies[0].ref()}[{self.high}]"
        return f"{self.dependencies[0].ref()}[{self.high}:{self.low}]"
