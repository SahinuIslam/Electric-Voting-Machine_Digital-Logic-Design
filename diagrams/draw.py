"""Regenerates the diagrams.  Run from this folder: python3 draw.py  (needs matplotlib)"""
import sys; sys.path.insert(0, "../sim"); sys.dont_write_bytecode = True
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, Polygon, Rectangle
from netlist import G, FF

def canvas(w, h, title):
    f, a = plt.subplots(figsize=(w/10, h/10)); a.set(xlim=(0,w), ylim=(0,h)); a.axis("off")
    a.set_aspect("equal"); f.subplots_adjust(0,0,1,1); f.patch.set_facecolor("white")
    a.text(w/2, h-3, title, ha="center", fontsize=15, weight="bold"); return f, a
def line(a, *p, c="k"): a.plot(*zip(*p), c=c, lw=1.2)
def text(a, x, y, s, ha="center", fs=8, **k): a.text(x, y, s, ha=ha, va="center", fontsize=fs, **k)
def box(a, x, y, w, h, s, fs=9, fc="#eef3fb"):
    a.add_patch(Rectangle((x,y), w, h, fc=fc, ec="k", lw=1.2)); text(a, x+w/2, y+h/2, s, fs=fs)
def arrow(a, p, q, s=""):
    a.annotate("", q, p, arrowprops=dict(arrowstyle="->", lw=1.3))
    if s: text(a, (p[0]+q[0])/2, (p[1]+q[1])/2+1.6, s, fs=7.5, color="#0b4f9c")

def gate(a, x, y, g):
    ref, kind, ins, out, pins, po = g
    ys = [y+2, y-2] if len(ins) == 2 else [y]
    for n, p, yy in zip(ins, pins, ys):
        line(a, (x-5,yy), (x+(1 if kind=="OR" else 0),yy)); text(a, x-5.5, yy, n, "right")
        text(a, x-2.5, yy+1, str(p), fs=6, color="gray")
    if kind == "AND":
        line(a, (x+4,y+4), (x,y+4), (x,y-4), (x+4,y-4))
        a.add_patch(Arc((x+4,y), 8, 8, theta1=-90, theta2=90, lw=1.2)); end = x+8
    elif kind == "OR":
        a.add_patch(Arc((x-3,y), 8, 8, theta1=-90, theta2=90, lw=1.2))
        for s in (1,-1): line(a, (x-3,y+4*s), (x+3,y+3.6*s), (x+6,y+2*s), (x+8,y))
        end = x+8
    else:
        a.add_patch(Polygon([(x,y+3),(x,y-3),(x+6,y)], fc="white", ec="k", lw=1.2))
        a.add_patch(Circle((x+7,y), 1, fc="white", ec="k")); end = x+8
    line(a, (end,y), (x+13,y)); text(a, x+13.5, y, out, "left", weight="bold")
    text(a, x+10.5, y+1, str(po), fs=6, color="gray"); text(a, x+4, y-5.3, ref, fs=7, color="#a33")

# Sheet 1: every gate, with chip reference and pin numbers
f, a = canvas(200, 180, "Sheet 2 - Control logic (same names = same wire)")
cols = [("Invalid-press detection", [o for o in "A B ANY M12 M34 MAB M1 MULTI".split()]),
        ("Vote decision", "nMULTI VALID F1 FIRE nFIRE nCLK GATE RST".split()),
        ("Counter clock pulses", "P1 P2 P3 P4 MB DB".split()),
        ("Ballot-issue control", "nANY E1 ARM HOLD X DR".split())]
by = {g[3]: g for g in G}
for i, (head, outs) in enumerate(cols):
    x = 17 + i*50; text(a, x+2, 170, head, fs=10, weight="bold")
    for j, o in enumerate(outs): gate(a, x, 158 - j*19, by[o])
assert sum(len(c[1]) for c in cols) == len(G)
f.savefig("02_control_logic.png", dpi=170); plt.close(f)

# Sheet 1: inputs and flip-flops
f, a = canvas(200, 150, "Sheet 1 - Inputs, clock, vote register and flip-flops")
for i, (name, raw, y) in enumerate([("Candidate 1","D1",130),("Candidate 2","D2",108),
        ("Candidate 3","D3",86),("Candidate 4","D4",64),("ISSUE BALLOT","ISS",42)]):
    text(a, 2, y+6, name, "left", weight="bold")
    text(a, 8, y+10, "+5V"); line(a,(8,y+9),(8,y+7)); box(a,6.8,y+2,2.4,5,"",fc="white"); text(a,12.5,y+4.5,"10k")
    line(a,(8,y+2),(8,y),(28,y))
    for x, lab in ((8,"button"), (20,"100nF")):
        if x == 8: line(a,(8,y),(8,y-2),(10,y-4)); line(a,(8,y-5),(8,y-6.5)); text(a,13,y-3.5,"SW",fs=6.5)
        else: line(a,(x,y),(x,y-2.5)); line(a,(x-2,y-2.5),(x+2,y-2.5)); line(a,(x-2,y-4),(x+2,y-4)); line(a,(x,y-4),(x,y-6.5)); text(a,x+6,y-3.5,lab,fs=6.5)
        line(a,(x-2,y-6.5),(x+2,y-6.5))
    a.add_patch(Polygon([(28,y+3),(28,y-3),(34,y)], fc="white", ec="k")); a.add_patch(Circle((35,y),1,fc="white",ec="k"))
    text(a,31,y+4,"U1"+"ABCDE"[i]+f"  {(1,3,5,9,11)[i]}>{(2,4,6,8,10)[i]}",fs=6.5,color="#a33")
    line(a,(36,y),(44,y)); text(a,45,y,raw,"left",weight="bold")
box(a,62,76,30,58,"U3  74HC175\n4-bit register\n\nCP = CLK (pin 9)\n/MR = RESET_n (pin 1)")
for i,(d,q) in enumerate([(4,2),(5,7),(12,10),(13,15)]):
    y=128-i*14; line(a,(52,y),(62,y)); text(a,51,y,f"D{i+1}","right"); text(a,59,y+1.3,str(d),fs=6.5)
    line(a,(92,y),(100,y)); text(a,101,y,f"S{i+1}","left",weight="bold"); text(a,95,y+1.3,str(q),fs=6.5)
def ff(x,y,ref,d,q,nq,clk,pre,clr,pins):
    box(a,x,y,20,24,ref+"\n74HC74",fs=8)
    for dx,yy,s,p in ((-1,18,d,pins[0]),(-1,6,clk,pins[1]),(1,18,q,pins[2]),(1,6,nq,pins[3])):
        x0 = x if dx<0 else x+20; line(a,(x0,y+yy),(x0+6*dx,y+yy)); text(a,x0+3*dx,y+yy+1.3,str(p),fs=6.5)
        text(a,x0+6.5*dx,y+yy,s,"right" if dx<0 else "left",weight="bold")
    text(a,x+10,y+26,"/PRE: "+pre,fs=7); text(a,x+10,y-2.5,"/CLR: "+clr,fs=7)
for k,(ref,d,q,nq,p) in enumerate(FF):
    ff(125+0*k, 105-k*38 if k<2 else 29, ref+("  Ready" if ref=="U4A" else "  Edge" if ref=="U4B" else "  Block"), d,q,nq,"CLK","+5V","RESET_n",p)
ff(70,29,"U5A  Closed","GND","CLOSED","OPEN","GND","CLOSE_n","RESET_n",(2,3,5,6))
box(a,165,100,30,24,"Clock ~125 Hz\nU1F (13>12)\n100k from 12 to 13\n100nF from 13 to GND\noutput = CLK",fs=8,fc="#fff6e0")
text(a,100,10,"CLOSE and RESET buttons: 10k pull-up to +5V, button to GND (nodes CLOSE_n, RESET_n). RST = inverted RESET_n (Sheet 2).",fs=9)
f.savefig("01_inputs_and_memory.png", dpi=170); plt.close(f)

# Sheet 3: counters and result readout
f, a = canvas(200, 170, "Sheet 3 - BCD counters, result bus and display")
for i in range(4):
    y = 128 - i*34
    box(a,22,y,34,26,f"U{12+i}  CD4518\nunits + tens\nCandidate {i+1}")
    box(a,80,y,30,26,f"U{16+i}  74HC244\ntri-state buffer\n/OE = Y{i}")
    arrow(a,(5,y+19),(22,y+19),f"P{i+1} (pin 1)"); arrow(a,(5,y+6),(22,y+6),"RST (7,15)")
    arrow(a,(56,y+13),(80,y+13),"8 bits BCD"); line(a,(110,y+13),(126,y+13),c="#0b4f9c")
    arrow(a,(95,y-5),(95,y),""); text(a,103,y-3.5,f"Y{i}  (U20 pin {4+i})",fs=7.5)
line(a,(126,39),(126,141),c="#0b4f9c"); text(a,128,28,"8-bit bus\n10k pull-down\non each line",fs=8)
box(a,146,108,26,22,"U21 CD4511\ntens decoder"); box(a,146,68,26,22,"U22 CD4511\nunits decoder")
arrow(a,(126,119),(146,119),"high 4 bits"); arrow(a,(126,79),(146,79),"low 4 bits")
for y in (108,68):
    box(a,182,y,14,22,"8.\nCC",fs=14,fc="#fbeaea"); arrow(a,(172,y+11),(182,y+11),"7x330R")
    arrow(a,(159,y-7),(159,y),""); text(a,159,y-9,"/BL (4) = CLOSED",fs=7.5)
box(a,146,20,36,26,"U20  74HC139\nA (2) = SEL0\nB (3) = SEL1\n/G (1) = OPEN",fc="#eaf7ea")
text(a,164,14,"Result-select switches\nY0..Y3 enable one buffer",fs=8)
f.savefig("03_counters_display.png", dpi=170); plt.close(f)

f, a = canvas(200, 70, "Block diagram")
B = [(3,28,"Voter\nbuttons"),(32,28,"Debounce\n74HC14"),(61,28,"Vote register\n74HC175"),
     (90,28,"One-hot check\n+ gating"),(119,28,"BCD counters\n4 x CD4518"),(148,28,"Tri-state bus\n4 x 74HC244"),(177,28,"2-digit\ndisplay")]
for x,y,s in B: box(a,x,y,21,16,s,fs=8)
for x,y,_ in B[:-1]: arrow(a,(x+21,36),(x+29,36))
box(a,90,6,21,14,"Ready / Block\n74HC74",fs=8,fc="#fff6e0"); box(a,32,6,21,14,"Officer:\nISSUE",fs=8,fc="#eaf7ea")
box(a,148,6,21,14,"CLOSE latch +\nselect 74HC139",fs=8,fc="#eaf7ea")
arrow(a,(53,13),(90,13)); arrow(a,(100.5,20),(100.5,28)); arrow(a,(158.5,20),(158.5,28))
box(a,61,50,21,11,"Clock ~125 Hz",fs=8,fc="#fff6e0"); arrow(a,(71.5,50),(71.5,44))
f.savefig("00_block_diagram.png", dpi=170); plt.close(f)
