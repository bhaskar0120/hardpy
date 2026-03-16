# main Node class on the AST
# Has a simple inorder build structure
class Node:
    children = []
    def __init__(self):
        pass
    def build(self):
        self._build_first()
        for i in self.children:
            i.build()
        self._build_last()
    def _build_first(self):
        pass
    def _build_last(self):
        pass

#Signal class - would build onto regs and wires 
#TODO: Complete signal class
class Signal(Node):
    def __init__(self, name):
        self.name = name
    def _build_first(self):
        pass
    def _build_last(self):
        pass

#Module class builds the module frame
class Module(Node):
    def __init__(self, name,inputs=[],outputs=[],inouts=[]):
        self.name = name
        self.inputs = inputs
        self.outputs = outputs
        self.inouts = inouts
    def _build_first(self):
        print(f"module {self.name} (")
        port_types = ["input","output","inout"]
        last_count = len(self.inputs) + len(self.outputs) + len(self.inouts)
        port_count = 0
        for port_id, ports in enumerate([self.inputs, self.outputs, self.inouts]):
            for port in ports:
                if(port_count == last_count - 1):
                    print(f"\t {port_types[port_id]} {port}")
                else:
                    print(f"\t {port_types[port_id]} {port},")
                port_count += 1
            print()
        print(");");
    def _build_last(self):
        print("endmodule")


B = Module("top_module", inputs=["a", 'clk', 'reset'] , outputs=['b','b_n'], inouts=['SDA'])
B.build()


