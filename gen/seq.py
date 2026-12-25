# the tune, as a tracker module: 37 patterns of 16 rows, 6 frames a row (150 bpm)
import re
OUT="../build/"; N={n:i for i,n in enumerate(["C","C#","D","D#","E","F","F#","G","G#","A","A#","B"])}
def nt(s): return 0 if s=="." else N[s[:-1]]+12*int(s[-1])
CH={"":(0,0),"m":(1,0)}
def pat(lead,chord,bass,drum,pl="x"):
    L=[nt(x) for x in lead.split()]; assert len(L)==16,(len(L),lead)
    c=chord.split(); A=[0]*16;T=[0]*16;P=[0]*16
    for k,q in enumerate(c):
        r,m=re.match(r"([A-G]#?)(m?)",q).groups(); s=k*16//len(c); ln=16//len(c); base=N[r]+48; third=3 if m else 4
        for st in range(0,ln,4): A[s+st]=base if base<56 else base-12; T[s+st]=1 if m else 0
        for i,st in enumerate(range(s+2,s+ln,4)):
            if pl=="x": P[st]=base+[0,7,12,third+12][i%4]
        if pl=="r":
            for i,st in enumerate(range(s,s+ln,2)): P[st]=base+12+[0,third,7,12][i%4]
    B=[nt(x) for x in bass.split()]; assert len(B)==16,bass
    D=[{"k":1,"s":2,"h":3,"c":4,"-":0}[x] for x in drum]; assert len(D)==16,drum
    return [v for r in zip(L,A,T,P,B,D) for v in r]
def b8(r,o="8"):   # driving bass on a root
    f=N[r[:-1]]+12*int(r[-1]); inv={v:k for k,v in N.items()}; n=lambda v:inv[v%12]+str(v//12)
    return {"8":f"{r} . {r} . {n(f+12)} . {r} . {r} . {r} . {n(f+12)} . {n(f+7)} .","g":f"{r} . . {r} . . {n(f+12)} . {r} . . {r} . {n(f+7)} {n(f+12)} .","s":f"{r} . . . . . {n(f+7)} . {r} . . . {n(f+12)} . . .","t":f"{r} . . {n(f+12)} . . {r} . . {n(f+12)} . . {r} . {n(f+7)} ."}[o]
K="k-hhc-hhk-khc-hh"; K2="k-hhc-h-kkh-c-cc"; F_="k-c-k-c-kkccssss"
S=[pat("A5 . E5 . C6 . E5 . B5 . E5 . A5 . E5 .","Am",b8("A1"),K,"r"), pat("A5 . C6 . F5 . C6 . G5 . C6 . F5 . E5 .","F",b8("F1"),K2,"r"),
 pat("E6 . . D6 . . C6 . . . D6 . E6 . G6 .","C",b8("C2","g"),K,"r"), pat("D6 . . B5 . . G5 . . . A5 . B5 . D6 .","G",b8("G1","g"),K2,"r"),
 pat("E6 . . D6 . . C6 . . . B5 . C6 . E6 .","Am",b8("A1","g"),K,"r"), pat("A6 . . G6 . . E6 . F6 . E6 . C6 . E6 .","F G",b8("F1"),F_,"r"), pat("A5 C6 E6 A6 C6 E6 A6 C7 E6 A6 C7 E7 A6 . . .","Am",b8("A1"),K2,"r"),
 pat("D5 . . . . . F5 . A5 . . . G5 . F5 .","Dm",b8("D2","s"),"k-------s-------","x"), pat("E5 . G#5 . B5 . E6 . . D6 . C6 . B5 . G#5","E",b8("E2","g"),K,"r"), pat("A5 . . C6 . . E6 . . . D6 . C6 . B5 .","Am",b8("A1","g"),F_,"r"),
 pat("A5 . . . E6 . . . D6 . . . C6 . B5 .","Am",b8("A1","t"),K,"r"), pat("C6 . . . A5 . . . G5 . F5 . A5 . . .","F",b8("F1","t"),K,"r"), pat("G5 . . . E6 . . . D6 . . . E6 . G6 .","C G",b8("C2","t"),K,"r"), pat("E6 . D6 . B5 . . . G#5 . . . B5 . E6 .","E",b8("E2","t"),F_,"r"),
 pat("A5 . C6 . E6 . . A5 . . C6 . E6 . G6 .","Am",b8("A1"),K,"r"), pat("F6 . E6 . C6 . . A5 . . C6 . D6 . E6 .","F",b8("F1"),K2,"r"), pat("G6 . E6 . C6 . . G5 . . C6 . E6 . G6 .","C",b8("C2"),K,"r"), pat("D6 . . B5 . . G5 . B5 . D6 . G6 . F6 .","G",b8("G1"),F_,"r"),
 pat("A5 . . . . . E6 . . . . . D6 . C6 .","Am",b8("A1","s"),"k-------s-------","x"), pat("F5 . . . . . C6 . . . . . B5 . A5 .","F",b8("F1","s"),"k---h---s---h-hh","x"), pat("C6 . E6 . G6 . . E6 . . D6 . E6 . . .","C G",b8("C2","g"),K,"r"), pat("E6 . D6 . C6 . B5 . G#5 . B5 . E6 . G#6 .","E",b8("E2","g"),F_,"r"),
 pat("A5 . A5 . C6 . E6 . D6 . C6 . A5 . G5 .","Am",b8("A1"),K,"r"), pat("F5 . F5 . A5 . C6 . B5 . A5 . F5 . E5 .","F",b8("F1"),K2,"r"), pat("C6 . E6 . G6 . E6 . D6 . B5 . G5 . B5 .","C G",b8("C2"),K,"r"), pat("A5 . C6 . E6 . A6 . G6 . E6 . C6 . A5 .","Am",b8("A1"),F_,"r"),
 pat("A6 . . G6 . . E6 . . . C6 . E6 . G6 .","F",b8("F1"),K,"r"), pat("B6 . . A6 . . G6 . . . D6 . G6 . B6 .","G",b8("G1"),F_,"r"), pat("A6 E6 C6 A5 A6 E6 C6 A5 A6 . . . . . . .","Am","A1 . . . A1 . . . A1 . . . . . . .","k---k---c-------","x"),
 pat("D6 . . F6 . . A6 . . F6 . . D6 . E6 .","Dm",b8("D2","t"),K,"r"), pat("G5 . . B5 . . D6 . . F6 . . E6 . D6 .","G",b8("G1","t"),K2,"r"), pat("C6 . . E6 . . G6 . E6 . D6 . C6 . B5 .","C E",b8("C2","t"),F_,"r"),
 pat("E6 . . . C6 . . . A5 . . . B5 . C6 .","Am",b8("A1","s"),"k-------s-------","x"), pat("D6 . . . A5 . . . F5 . . . G5 . A5 .","Dm",b8("D2","s"),"k---h---s---h-hh","x"), pat("B5 . . . G#5 . . . E6 . . D6 . C6 B5 .","E",b8("E2","g"),F_,"r"),
 pat("A5 . . . A5 . . . A5 . A5 . A5 A5 A5 A5","Am",b8("A1"),"k---k---k-k-kkss","x"), pat("A5 . . . . . . . E6 D6 C6 B5 A5 G5 F5 E5","Am","A1 . . . . . . . A1 . . . A1 . A1 .","k-------c-c-ssss","x")]
open(OUT+"songs.bin","wb").write(bytes(v for p in S for v in p))
# running order: effect, length in frames, where its own clock starts, caption. 24 frames a beat
IDS=dict(hero=0,three=1,glass=2,statue=3,sea=4,head=5,silk=6,run=7,blast=8,wine=9,wall=10,fire=11,hair=12,face=13)
SC=[("hero",144,0,"LIVE REFLECTIONS"),("three",144,0,"60 FPS"),("statue",288,0,"RELIT 60 TIMES A SECOND"),("face",288,0,"NINE MUSCLES MIXED LIVE"),("fire",288,0,"LIVE FLUID SIMULATION"),("sea",288,0,"3D WAVES DRAWN LIVE"),("hair",288,0,"LONG HAIR. LIVE PHYSICS"),
 ("wine",288,0,"11 SLICES OF LIVE LIQUID"),("silk",288,0,"SILK MOVED BY A NEURAL NET"),("wall",288,0,"20 BLOCKS. LIVE PHYSICS"),("run",288,0,"LIVE PHYSICS. LEARNED MOVES"),("head",288,0,"REAL OBJECT FROM 67 PHOTOS"),("blast",384,0,"NO EXTRA CHIP")]
O=[0,1,3, 7,8,9, 18,19,21, 22,23,25, 10,11,13, 2,12,17, 29,30,31, 32,33,34, 35,4,5, 14,15,16, 20,24,8, 36,26,27,28]; S=[S[i] for i in O]
open(OUT+"songs.bin","wb").write(bytes(v for p in S for v in p)); ms=[]; F=0
for nm,n,t0,line in SC: ms.append(F//6); F+=n
ms.append(F//6); assert F==96*len(S),(F,96*len(S)); print("total frames",F,"seconds %.1f"%(F/60.1))
import math
with open(OUT+"text.inc","w") as f:
    open(OUT+"slots.inc","w").write("!SLOTS = %d\n"%len(SC)); f.write("Words: dw "+",".join(f"word{i}" for i in range(len(SC)))+"\n"+"".join(f"word{i}: db {128-4*len(l)},"+"".join(str(ord(c)-32)+"," for c in l)+"$ff\n" for i,(_,_,_,l) in enumerate(SC)))
    f.write("SceneLen: dw "+",".join(str(t+n) for _,n,t,_ in SC)+"\nSlotT0: dw "+",".join(str(t) for _,_,t,_ in SC)+"\nSlotSc: db "+",".join(str(IDS[n]) for n,*_ in SC)+"\nSceneMs: dw "+",".join(map(str,ms))+"\n")
    f.write("sin4: db "+",".join(str(round(2.2*math.sin(i*math.pi/32))&255) for i in range(64))+"\n")
