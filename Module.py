from Node import Declarable

class Module:
    def __init__(self, name, inputs=[], outputs=[], inouts=[], clk=None, rst=None):
        self.clk = clk
        self.rst = rst
        
        #All context Nodes
        self.ctx = {  
                "module_name"   : name,
                "inputs"        : [],               
                "outputs"       : [],               
                "inouts"        : [],               
                "decls"         : [],               
                "assigns"       : [],               
                "built"         : set(),            
                "input_set"     : set(inputs),      
                "output_set"    : set(outputs),     
                "inout_set"     : set(inouts),      
                }

    def _priority_ordering(self, node):
        if (node in self.ctx["built"]):
            return
        self.ctx["built"].add(node)

        if (node in self.ctx["input_set"]):             # Only port declaration for inputs
            self.ctx["inputs"].append(node);
            return

        if (node in self.ctx["inout_set"]):             # Port declaration + assignment for inouts
            assert isinstance(node, Declarable)
            self.ctx["inouts"].append(node);  
        elif (node in self.ctx["output_set"]):          # Port declaration + assignment for outputs
            assert isinstance(node, Declarable)
            self.ctx["outputs"].append(node);    

        for dependency in node.dependencies:
            self._priority_ordering(dependency)

        if isinstance(node, Declarable):
            self.ctx["decls"].append(node);
            self.ctx["assigns"].append(node);

    def build(self):
        #TODO: Check for loops

        self.ctx["built"] = set()
        for node in self.ctx["output_set"]:
            node._set_module(self)
            self._priority_ordering(node)

        for node in self.ctx["inout_set"]:
            node._set_module(self)
            self._priority_ordering(node)

        print(self.render())


    def render(self): 
        ctx = self.ctx
        lines = []

        # --- module header ---
        lines.append(f"module {ctx['module_name']} (")

        # --- ports ---
        all_ports = []
        for node in ctx["inputs"]:
            all_ports.append(f"    input  {node.decl()}")
        for node in ctx["outputs"]:
            all_ports.append(f"    output {node.decl()}")
        for node in ctx["inouts"]:
            all_ports.append(f"    inout  {node.decl()}")

        # ports are comma separated, last one has no comma
        for i, port in enumerate(all_ports):
            if i < len(all_ports) - 1:
                lines.append(port + ",")
            else:
                lines.append(port)

        lines.append(");")
        lines.append("")

        # --- internal declarations ---
        for node in ctx["decls"]:
            lines.append(f"    {node.decl()};")
        
        if ctx["decls"]:
            lines.append("")

        # --- assignments ---
        for node in ctx["assigns"]:
            # indent every line of multiline assigns (e.g. always blocks)
            assign_str = node.assign()
            for line in assign_str.splitlines():
                lines.append(f"    {line}")
            lines.append("")

        lines.append("endmodule")

        return "\n".join(lines)


