# assemble, and wherever a branch cannot reach, turn it into its opposite over a jmp. repeat until it fits
import subprocess,re,sys
INV=dict(bne="beq",beq="bne",bcc="bcs",bcs="bcc",bpl="bmi",bmi="bpl",bvs="bvc",bvc="bvs"); n=0
for it in range(12):
    r=subprocess.run(sys.argv[1:],capture_output=True,text=True); t=r.stdout+r.stderr
    e=re.findall(r"^(\S+?)\.asm:(\d+): error: \(Erelative_branch_out_of_bounds\).*?\[(\w+) (\S+)\]",t,re.M)
    if not e: break
    F={}
    for f,l,op,tg in e: F.setdefault(f,[]).append((int(l),op,tg))
    for f,v in F.items():
        L=open(f+".asm").read().split("\n")
        for l,op,tg in sorted(set(v),reverse=True):
            s=L[l-1]; k=re.search(r"\b"+op+r"\s+"+re.escape(tg)+r"\s*(;.*)?$",s); n+=1
            if op=="bra": L[l-1]=s[:k.start()]+"jmp "+tg
            else: L[l-1]=s[:k.start()]+f"{INV[op]} .lb{n}\n jmp {tg}\n.lb{n}"
        open(f+".asm","w").write("\n".join(L))
print("\n".join(x for x in t.split("\n") if "DEPREC" not in x and "assume_16" not in x)); print("long branches fixed:",n)
