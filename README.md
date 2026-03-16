# HardPy

*A slightly irresponsible way to design hardware.*

HardPy is a small experimental toolkit where you **describe digital circuits in Python** and generate **clean, synthesizable Verilog**.

Instead of writing repetitive RTL by hand, you construct hardware using Python objects like signals and modules. HardPy quietly builds a **graph of hardware operations** behind the scenes and then emits the Verilog needed for synthesis.

Think of it as:

- writing hardware with Python syntax  
- building circuits as composable objects  
- letting the tool handle the boring RTL boilerplate  

HardPy does not try to replace Verilog. It simply lets you **build hardware structures faster**, especially the repetitive patterns that appear everywhere in real designs.

If Verilog sometimes feels like carving a sculpture with a butter knife, HardPy hands you a small power tool.
