# asar sizes immediates by digit count, so give every one an explicit width: follow sep/rep through the text, and follow every branch to its label
import re,sys
FILES=("main","balls","statue","sea","head","silk","man","man2","cv","blast","wine","wine2","wall","fire","fire2","hair","hair2","face","face2")
def conv(src,at={}):
    out=[];m=8;rev=[];jumped=False;g="";sites={}
    for n,l in enumerate(src.split("\n"),1):
        s=l.split(";")[0]
        L=re.match(r"^([A-Za-z_]\w*):",s)
        if L: g=L.group(1); m=8
        d=re.match(r"^(\.\w+)\b",s)
        if d and jumped:
            w=at.get((g,d.group(1)))
            if w and len(w)==1: m=min(w)
            elif w and not re.search(r";m(8|16)\b",l): rev.append((n,"both widths reach "+d.group(1)))
        k=re.search(r";m(8|16)\b",l)
        if k: m=int(k.group(1))
        if s.strip(): jumped=bool(re.search(r"\b(rts|rtl|jmp|jml|bra|brl)\b",s)) or (jumped and not re.search(r"^\s*\S|^[.+\-]\S*\s+\S",s))
        def f(k):
            op=k.group(1)
            if op in("ldx","ldy","cpx","cpy"): return op+".w #"
            return op+(".b #" if m==8 else ".w #")
        pre=m
        if re.search(r"%a8\(\)|sep #\$[23]0|%probe\(|jsr (Ground|Late)\b",s): m=8
        if re.search(r"%a16\(\)|rep #\$(20|21|30|38)",s): m=16
        l=re.sub(r"\b(lda|sta|cmp|adc|sbc|and|ora|eor|bit|ldx|ldy|cpx|cpy) #",f,l); out.append(l)
        for b in re.findall(r"\b(?:bra|brl|jmp|beq|bne|bcc|bcs|bmi|bpl|bvc|bvs)\s+(\.\w+)",s): sites.setdefault((g,b),set()).add(m)
    return "\n".join(out),rev,sites
if __name__=="__main__":
    bad=0
    for f in FILES:
        src=open(f"src/{f}.asm").read(); at={}
        for _ in range(4): o,r,at=conv(src,at)
        o=re.sub(r"incsrc (\w+)\.asm",lambda k:"incsrc %s_w.asm"%k.group(1) if k.group(1) in FILES else k.group(0),o); open(f"src/{f}_w.asm","w").write(o)
        for x in r: print("widths:",f,*x,"error"); bad=1
    sys.exit(bad)
