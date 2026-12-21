"""Pin-level IC schematic in Proteus terminal-label style. Also checks the wiring."""
import sys; sys.path.insert(0, "../sim"); sys.dont_write_bytecode = True
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from netlist import G, FF

IC = {}   # ref: (part, {pin: (pin name, net, is_output)})
def add(ref, part, pin, name, net, out=False): IC.setdefault(ref, (part, {}))[1][pin] = (name, net, out)

PART = {"AND":"74HC08", "OR":"74HC32", "NOT":"74HC14"}
for g, kind, ins, o, pins, po in G:
    ref, L = g[:-1], g[-1]
    for k,(n,p) in enumerate(zip(ins,pins)): add(ref, PART[kind], p, L+("AB"[k] if kind!="NOT" else "IN"), n)
    add(ref, PART[kind], po, L+"Y", o, True)
# debounce inverters and clock
for L,i,o,a,y in zip("ABCDEF",(1,3,5,9,11,13),(2,4,6,8,10,12),
        ["SW1","SW2","SW3","SW4","SWI","OSC"],["D1","D2","D3","D4","ISS","CLK"]):
    add("U1","74HC14",i,L+"IN",a); add("U1","74HC14",o,L+"Y",y,True)
add("U2","74HC14",13,"FIN","GND")
for p,n in ((12,"GND"),(13,"GND")): add("U11","74HC32",p,"D"+("A" if p==12 else "B"),n)
# register
for p,name,net in ((1,"/MR","RESET_n"),(9,"CP","CLK"),(4,"D0","D1"),(5,"D1","D2"),(12,"D2","D3"),(13,"D3","D4")): add("U3","74HC175",p,name,net)
for p,name,net in ((2,"Q0","S1"),(7,"Q1","S2"),(10,"Q2","S3"),(15,"Q3","S4")): add("U3","74HC175",p,name,net,True)
# flip-flops
half = {"A":(1,2,3,4,5,6), "B":(13,12,11,10,9,8)}   # CLR D CLK PRE Q /Q
def ff(ref, clr,d,clk,pre,q,nq):
    r, L = ref[:-1], ref[-1]
    for p,name,net in zip(half[L], ("/CLR","D","CLK","/PRE","Q","/Q"), (clr,d,clk,pre,q,nq)):
        add(r,"74HC74",p,L+" "+name,net,name in ("Q","/Q"))
for ref,d,q,nq,_ in FF: ff(ref,"RESET_n",d,"CLK","VCC",q,nq)
ff("U5A","RESET_n","GND","GND","CLOSE_n","CLOSED","OPEN")
# counters and buffers
for i in range(4):
    c, b = f"U{12+i}", f"U{16+i}"
    for p,name,net in ((1,"CLKA",f"P{i+1}"),(2,"ENA","VCC"),(7,"RSTA","RST"),(9,"CLKB","GND"),(10,"ENB",f"C{i+1}Q3"),(15,"RSTB","RST")):
        add(c,"CD4518",p,name,net)
    for k in range(4):
        add(c,"CD4518",3+k,f"QA{k}",f"C{i+1}Q{k}",True); add(c,"CD4518",11+k,f"QB{k}",f"C{i+1}T{k}",True)
        add(b,"74HC244",(2,4,6,8)[k],f"1A{k}",f"C{i+1}Q{k}"); add(b,"74HC244",(18,16,14,12)[k],f"1Y{k}",f"N{k}","bus")
        add(b,"74HC244",(11,13,15,17)[k],f"2A{k}",f"C{i+1}T{k}"); add(b,"74HC244",(9,7,5,3)[k],f"2Y{k}",f"T{k}","bus")
    for p,name in ((1,"/1OE"),(19,"/2OE")): add(b,"74HC244",p,name,f"Y{i}")
# select and decoders
for p,name,net in ((1,"/1G","OPEN"),(2,"1A","SEL0"),(3,"1B","SEL1"),(15,"/2G","VCC"),(14,"2A","GND"),(13,"2B","GND")): add("U20","74HC139",p,name,net)
for k in range(4): add("U20","74HC139",4+k,f"1Y{k}",f"Y{k}",True)
for ref,bus,seg in (("U21","T","TEN_"),("U22","N","ONE_")):
    for p,name,net in ((7,"A",bus+"0"),(1,"B",bus+"1"),(2,"C",bus+"2"),(6,"D",bus+"3"),(3,"/LT","VCC"),(4,"/BL","CLOSED"),(5,"LE","GND")):
        add(ref,"CD4511",p,name,net)
    for p,s in zip((13,12,11,10,9,15,14),"abcdefg"): add(ref,"CD4511",p,s,seg+s,True)

# ---- wiring check: every input net has exactly one source (bus lines: four tri-state) ----
EXT = {"VCC","GND","SW1","SW2","SW3","SW4","SWI","OSC","RESET_n","CLOSE_n","SEL0","SEL1"}
drv, used = {}, set()
for ref,(part,pins) in IC.items():
    for p,(name,net,out) in pins.items():
        if out: drv.setdefault(net,[]).append(out)
        else: used.add(net)
assert not used - set(drv) - EXT, used - set(drv) - EXT
assert all(len(v)==1 or v==["bus"]*4 for v in drv.values())
print("wiring check passed:", len(IC), "ICs")

def sheet(fname, title, refs, cols=4):
    rows = (len(refs)+cols-1)//cols
    W, H = cols*5.2, rows*4.4+1
    f,a = plt.subplots(figsize=(W*.75,H*.75)); a.set(xlim=(0,W),ylim=(0,H)); a.axis("off"); f.subplots_adjust(0,0,1,1)
    a.text(W/2,H-.5,"SecureBallot-4  |  "+title,ha="center",weight="bold",fontsize=14)
    for n,ref in enumerate(refs):
        part,pins = IC[ref]; x = (n%cols)*5.2+1.7; top = H-1.4-(n//cols)*4.4
        L = sorted(p for p in pins if not pins[p][2]); R = sorted(p for p in pins if pins[p][2])
        h = max(len(L),len(R))*.34+.3
        a.add_patch(Rectangle((x,top-h),1.8,h,fc="#fff8dc",ec="#7a1f1f",lw=1.4))
        a.text(x+.9,top+.18,f"{ref}  {part}",ha="center",weight="bold",fontsize=9,color="#7a1f1f")
        for side,lst in ((-1,L),(1,R)):
            for i,p in enumerate(lst):
                name,net,_ = pins[p]; y = top-.32-i*.34; e = x if side<0 else x+1.8
                a.plot([e,e+side*.45],[y,y],c="#0a6b2b",lw=1)
                a.text(e+side*.22,y+.09,str(p),ha="center",fontsize=6,color="gray")
                a.text(e-side*.08,y,name,ha="left" if side<0 else "right",va="center",fontsize=6.5)
                a.text(e+side*.52,y,net,ha="right" if side<0 else "left",va="center",fontsize=7.5,color="#0b3d91")
    f.savefig(fname,dpi=170); plt.close(f)

sheet("A_input_register_control.png","Sheet A: inputs, register, flip-flops",["U1","U2","U3","U4","U5"],3)
sheet("B_gate_logic.png","Sheet B: voting logic",[f"U{i}" for i in range(6,12)],3)
sheet("C_counters_buffers.png","Sheet C: counters and result buffers",[f"U{i}" for i in range(12,20)],4)
sheet("D_display.png","Sheet D: result select and display decoders",["U20","U21","U22"],3)
