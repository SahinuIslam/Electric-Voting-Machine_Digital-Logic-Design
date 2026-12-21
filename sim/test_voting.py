"""Cycle-accurate test of the control logic + BCD counters.  Run: python3 test_voting.py"""
import itertools, random
from netlist import FF, settle

class Machine:
    def __init__(self): self.reset()
    def reset(self):
        self.n = dict(S1=0,S2=0,S3=0,S4=0,ISS=0,RDY=0,IPREV=0,BLK=0,nIPREV=1,nBLK=1,
                      OPEN=1,RESET_n=1,CLK=0)
        self.count = [0]*4
        self.last = [0]*4
        self._eval(0)
    def _eval(self, clk):
        self.n["CLK"] = clk
        settle(self.n)
        for i in range(4):                      # CD4518 counts on a rising edge
            p = self.n[f"P{i+1}"]
            if p and not self.last[i]:
                self.count[i] = (self.count[i] + 1) % 100
            self.last[i] = p
    def tick(self, buttons=(0,0,0,0), issue=0):
        nxt = {q: self.n[d] for _, d, q, _, _ in FF}      # sample before the edge
        for i in range(4): self.n[f"S{i+1}"] = buttons[i]
        self.n["ISS"] = issue
        for _, _, q, nq, _ in FF:
            self.n[q], self.n[nq] = nxt[q], 1 - nxt[q]
        self._eval(1); self._eval(0)
    def idle(self, k=3):
        for _ in range(k): self.tick()
    def issue(self):
        for _ in range(5): self.tick(issue=1)
        self.idle()
    def press(self, *c, ticks=10):
        for _ in range(ticks): self.tick(tuple(int(i in c) for i in range(4)))
        self.idle()

def check(name, cond):
    print(("PASS  " if cond else "FAIL  ") + name); assert cond

m = Machine()
m.press(0);              check("no vote without officer issue", m.count == [0]*4)
m.issue(); m.press(2);   check("one ballot gives one vote", m.count == [0,0,1,0])
m.press(2);              check("second press is ignored", m.count == [0,0,1,0])
for r in (2,3,4):
    for combo in itertools.combinations(range(4), r):
        m.reset(); m.issue(); m.press(*combo)
        assert m.count == [0]*4 and m.n["RDY"] == 1, combo
check("all 11 multi-press combinations rejected", True)
m.reset(); m.issue()
m.tick((1,1,0,0)); m.tick((1,0,0,0)); m.tick((1,0,0,0))
check("releasing one of two buttons does not vote", m.count == [0]*4)
m.idle(); m.press(1);    check("voter may retry after releasing all", m.count == [0,1,0,0])
m.reset()
for _ in range(5): m.tick((1,0,0,0))
for _ in range(5): m.tick((1,0,0,0), issue=1)
check("button held before issue is not counted", m.count == [0]*4)
m.reset(); m.n["OPEN"] = 0; m.issue(); m.press(0)
check("closed poll accepts nothing", m.count == [0]*4)
m.reset(); ref = [0]*4; random.seed(1)
for _ in range(300):
    c = random.randrange(4)
    if ref[c] < 99: m.issue(); m.press(c, ticks=random.randint(1,30)); ref[c] += 1
check(f"random election tally {ref}", m.count == ref)
