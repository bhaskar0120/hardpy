VALUE_INIT = "{}'d{}"
BINARY_OP = "({} {} {})"
DECL = "{};"
DECL_WIRE = "wire {}"
DECL_WIRE_WIDTH = "wire [{} : 0] {}"
ASSIGN_WIRE = "assign {} = {};"
DECL_REG = "reg {}"
DECL_REG_WIDTH = "reg [{} : 0] {}"
ASSIGN_REG = """
always @(posedge {clk}) begin
    if({rst}) begin
        {name} <= {init};
    end
    else begin
        {name} <= {dependency};
    end
end"""
MODULE_HEAD = "module {} ("
MODULE_HEAD_END = ");"
MODULE_FOOT = "endmodule"
PORT_PREFIX = ["input", "output", "inout"]
