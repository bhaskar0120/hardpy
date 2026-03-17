# The main Node structure

class Node:
    _plugins = dict()
    def __init__(self):
        self.dependencies = []
        self.width = None

    #Operator overloading
    def __add__(self, other):
        return Binary_op(self, other, '+')
    
    def ref(self):
        raise NotImplementedError(f"Must not inherit Node class, Use Singal or *_Op class")

    def decl(self):
        raise NotImplementedError(f"Decl function called on non signal class {self}")

    def assign(self):
        raise NotImplementedError("Assign function called on non signal class {self}")

class Binary_op(Node):
    def __init__(self, a, b, op):
        super().__init__()
        self.dependencies = [a,b]
        self.op = op

    def ref(self):
        [a,b] = self.dependencies
        return f"({a.ref()} {self.op} {b.ref()})"

class Unary_op(Node):
    def __init__(self, a, op):
        super().__init__()
        self.dependencies = [a]
        self.op = op

    def ref(self):
        [a] = self.dependencies
        return f"{self.op}{a.ref()}" 

class Signal(Node):
    def __init__(self, name):
        super().__init__()
        self.name = name

    def ref(self):
        return self.name;

    def assign(self):
        raise NotImplementedError(f"The assign function of {type(self)} class is not implemented")

    def decl(self):
        raise NotImplementedError(f"The decl function of {type(self)} class is not implemented")
    

class Module:
    def __init__(self, name, inputs=[], outputs=[], inouts=[], clk=None, rst=None):
        self.clk = clk
        self.rst = rst
        self.ctx = {
                "module_name"   : name,
                "inputs"        : [],               # decl String
                "outputs"       : [],               # decl String
                "inouts"        : [],               # decl String
                "decls"         : [],               # Node
                "assigns"       : [],               # Node
                "built"         : set(),            # Node
                "input_set"     : set(inputs),      # Node
                "output_set"    : set(outputs),     # Node
                "inout_set"     : set(inouts),      # Node
                }

    def _priority_ordering(self, node):
        if (node in self.ctx["built"]):
            return

        if (node in self.ctx["input_set"]):            # Only port declaration for inputs
            self.ctx["inputs"].append(node.decl());
        elif (node in self.ctx["inout_set"]):          # Port declaration + assignment for inouts
            self.ctx["inouts"].append(node.decl());  
            self.ctx["assigns"].append(node.assign());
        elif (node in self.ctx["output_set"]):         # Port declaration + assignment for outputs
            self.ctx["outputs"].append(node.decl());    
            self.ctx["assigns"].append(node.assign());
        else:
            for dependency in node.dependencies:
                self._priority_ordering(dependency)
            if isinstance(node, Signal):
                self.ctx["decls"].append(node.decl());
                self.ctx["assigns"].append(node.assign());
            else:
                # Name-less signals are always inlined
                pass



    def build(self):
        #TODO: Check for loops
        for node in self.ctx["output_set"]:
            self._priority_ordering(node)
        for node in self.ctx["inout_set"]:
            self._priority_ordering(node)

        for key,val in self.ctx:
            print(key,":", val)

    def ref(self):
        if self.name:
            return self.name
        return self.op.join(["(", *self.dependencies, ")"])


