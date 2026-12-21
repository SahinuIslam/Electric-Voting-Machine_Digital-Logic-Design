"""Gate-level netlist of the control logic. Used by the test bench AND the schematic."""
# (reference, type, inputs, output, input pins, output pin)
AP = [((1,2),3), ((4,5),6), ((9,10),8), ((12,13),11)]   # 7408 / 7432 pinout
G = []
def quad(kind, first, items):
    for i, (ins, out) in enumerate(items):
        pins, po = AP[i % 4]
        G.append((f"U{first+i//4}{'ABCD'[i%4]}", kind, ins, out, pins, po))
def inv(ref, a, y, pa, py): G.append((ref, "NOT", (a,), y, (pa,), py))

# Ballot validation
quad("OR", 10, [(("S1","S2"),"A"), (("S3","S4"),"B"), (("A","B"),"ANY"),
                (("M12","M34"),"M1"), (("M1","MAB"),"MULTI"), (("MULTI","BLK"),"MB"),
                (("ARM","HOLD"),"X")])
quad("AND", 6, [(("S1","S2"),"M12"), (("S3","S4"),"M34"), (("A","B"),"MAB"),
                (("ANY","nMULTI"),"VALID"),
                (("RDY","VALID"),"F1"), (("F1","nBLK"),"FIRE"), (("FIRE","nCLK"),"GATE"),
                (("GATE","S1"),"P1"), (("GATE","S2"),"P2"), (("GATE","S3"),"P3"), (("GATE","S4"),"P4"),
                (("ANY","MB"),"DB"), (("ISS","nIPREV"),"E1"), (("E1","nANY"),"ARM"),
                (("RDY","nFIRE"),"HOLD"), (("X","OPEN"),"DR")])
inv("U2A","MULTI","nMULTI",1,2); inv("U2B","ANY","nANY",3,4); inv("U2C","FIRE","nFIRE",5,6)
inv("U2D","CLK","nCLK",9,8);     inv("U2E","RESET_n","RST",11,10)

# D flip-flops: (reference, D, Q, /Q, pins D,CLK,Q,/Q)
FF = [("U4A","DR","RDY","nRDY",(2,3,5,6)),
      ("U4B","ISS","IPREV","nIPREV",(12,11,9,8)),
      ("U5B","DB","BLK","nBLK",(12,11,9,8))]
# U5A is the poll-closed latch (set/clear pins only): Q=CLOSED, /Q=OPEN

OPS = {"AND": lambda v: int(all(v)), "OR": lambda v: int(any(v)), "NOT": lambda v: 1-v[0]}

def settle(n):
    for _ in range(20):
        changed = False
        for _, k, ins, out, _, _ in G:
            val = OPS[k]([n.get(i, 0) for i in ins])
            if n.get(out) != val:
                n[out], changed = val, True
        if not changed:
            return n
    raise RuntimeError("logic did not settle")
