"""
Module - Holds the build function
    1. IO ports 
    2. CLK
    3. RST

Signal - Node
    1. dependency list
        a. Dual dependency
        b. single dependency
        c. null dependecy
"""

import strings

class Node:

    def __init__(self):
        self.dependencies = []
        self.module = None

    def ref(self):
        return self.name

    #Magic functions
    def __add__(self,other):
        return Binary_infix(self, other, max(self.width, other.width), "+")

    def __sub__(self,other):
        return Binary_infix(self, other, max(self.width, other.width), "-")

    def __mul__(self,other):
        return Binary_infix(self, other, max(self.width, other.width), "*")

    def __truediv__(self,other):
        return Binary_infix(self, other, max(self.width, other.width), "/")

    def __and__(self,other):
        return Binary_infix(self, other, max(self.width, other.width), "&")

    def __or__(self,other):
        return Binary_infix(self, other, max(self.width, other.width), "|")

    def __xor__(self,other):
        return Binary_infix(self, other, max(self.width, other.width), "^")

    def __lshift__(self,other):
        return Binary_infix(self, other, max(self.width, other.width), "<<")

    def __rshift__(self,other):
        return Binary_infix(self, other, max(self.width, other.width), ">>")
    
    def __mod__(self,other):
        return Binary_infix(self, other, max(self.width, other.width), "%")

    def build(self):
        pass

    def set_module(self,module):
        self.module = module
        for node in self.dependencies:
            node.set_module(module);

    def wire(self, name):
        t = Wire(name, self.width)
        t.dependencies = [self]
        return t

    def stage(self, name):
        t = Reg(name, self.width)
        t.dependencies = [self]
        return t

class Value(Node):
    def __init__(self, value):
        super().__init__()
        if "'" in value:
            [size, t] = value.split("'")
            if size:
                self.width = int(size)
            if t[0] == 'b': self.value = int(t[1:],2)
            elif t[0] == 'h': self.value = int(t[1:],16)
            elif t[0] == 'd': self.value = int(t[1:])
            else: ValueError(f"Unknown format: {t[0]}")
        else:
            # TODO:warning
            self.width = 32
            self.value = int(value)

    def ref(self):
        return strings.VALUE_INIT.format(self.width,self.value)


class Binary_infix(Node):
    def __init__(self, a, b, width, op):
        super().__init__()
        self.dependencies = [a,b]
        self.op = op
        self.width = width

    def ref(self):
        return strings.BINARY_OP.format(self.dependencies[0].ref(), self.op, self.dependencies[1].ref())
    
    def build(self):
        for node in self.dependencies:
            node.build()

class Struct(Node):
    def __init__(self, name, width):
        super().__init__()
        self.name = name
        self.width = width
        self.is_declared = False
        self.is_assigned = False

    def assignment(self):
        pass

    def build(self):
        assert len(self.dependencies) <= 1
        if not self.is_declared:
            print(strings.DECL.format(self.decl()))
            self.is_declared = True
        if len(self.dependencies) == 1:
            self.dependencies[0].build()
            if not self.is_assigned:
                print(self.assign())
                self.is_assigned = True


        
class Wire(Struct):
    def decl(self):
        if self.width == 1:
            return strings.DECL_WIRE.format(self.name)
        else:
            return strings.DECL_WIRE_WIDTH.format(self.width-1, self.name)

    def assign(self):
        return strings.ASSIGN_WIRE.format(self.name,self.dependencies[0].ref())
    
class Reg(Struct):
    def decl(self):
        if self.width == 1:
            return strings.DECL_REG.format(self.name)
        else:
            return strings.DECL_REG_WIDTH.format(self.width-1,self.name)

    def assign(self,init=0):
        return strings.ASSIGN_REG.format(
                clk=self.module.clk.ref(), 
                rst=self.module.rst.ref(), 
                name=self.name, 
                init=init,
                dependency=self.dependencies[0].ref())



class Module:
    def __init__(self, name, inputs=[], outputs=[], inouts=[],clk=None,rst=None):
        self.name = name
        self.inputs = inputs
        if clk:
            self.inputs.append(clk)
        if rst:
            self.inputs.append(rst)
        self.outputs = outputs
        self.inouts = inouts
        self.clk = clk
        self.rst = rst

        for node in outputs:
            node.set_module(self)


    def build(self):
        print(strings.MODULE_HEAD.format(self.name))
        all_ports = [self.inputs,self.outputs,self.inouts]
        total_ports = sum(map(len,all_ports))
        port_count = 0
        for port_id, port_group in enumerate(all_ports):
            for port in port_group:
                port.is_declared = True
                port_count += 1
                if port_count == total_ports:
                    print(strings.PORT_PREFIX[port_id],port.decl())
                else:
                    print(strings.PORT_PREFIX[port_id],port.decl(),',')
            print()
        print(strings.MODULE_HEAD_END)
        for output in self.outputs:
            output.build()
        print(strings.MODULE_FOOT)


op = Wire("op",3)
a = Wire("add_a",8)
b = Wire("add_a",8)
out = (a+b).wire("out")

Module("top_module",
       inputs=[a,b,op],
       outputs=[out]
       ).build()
