# is the fire computed while it plays? two checks on an emulator core (needs numpy and a snes9x libretro core)
#   python3 check_fire.py [core.so] [-p pictures.png]      the picture needs pillow
# 1. change it: alter one thing in the cartridge or in memory and see whether the fire follows. a recording would not
# 2. blocks: every 8 x 8 block of a new picture must be a block of the picture before, moved as the stream in memory says; with the stream of half a second earlier most must not fit
# the core can be built from the snes9x sources, or taken out of the PyPI wheel stable-retro (stable_retro/cores/snes9x_libretro.so)
import ctypes as C,sys,os,tempfile,subprocess,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROM=os.path.join(HERE,"impossible.sfc"); CORE=os.path.join(HERE,"tools/snes9x/libretro/snes9x_libretro.so")
CHANGE=70; LAST=290; LOOK=(110,150,200,280)            # frames, counted from the start of the scene
CLOCK,RANDOM,DONE,NEXT,BALLX,BALLY=0x74,0x76,0x78,0x7a,0x80,0x82; STREAM,PUSH,PICTURES=0x0800,0x0c60,0x10000    # work memory, see src/fire.asm
TESTS=[("shipped","as shipped"),("again","as shipped, second run"),("bit","one bit of the random number flipped"),("push","push of the hot gas reversed"),("away","ball parked beside the fire"),("inside","ball held in the fire")]

def push_table():      # the same numbers as in gen/fire.py
    gx=(np.arange(18)-1)*8.; jet=1100*np.exp(-((gx-60)/26.)**2); return np.round((-np.gradient(jet)*.5*.5)[1:17]).astype("<i2")
def path_table(x,y):
    Z=256/108.; return np.array([v for a,b in zip(x,y) for v in(round(a*256),round(b*256),(round(128+(a-64)*Z-32)&255)|((round(128+(b-44)*Z-32)&255)<<8),0)],"<u2").tobytes()
def cartridge(test):
    d=open(ROM,"rb").read()
    if test not in("away","inside"): return d
    t=np.arange(330)/60.; x=64+27*np.cos(2*np.pi*t/3.1+.25); y=47-9*((x-64)/27)**2; old=path_table(x,y); i=d.find(old); assert i>0 and d.find(old,i+1)<0,"the ball's path is not in this cartridge"
    a,b=(20,40) if test=="away" else (60,44); return d[:i]+path_table([a]*330,[b]*330)+d[i+len(old):]

def play(core,test,out):     # run up to the fire, save its memory and screen frame by frame
    L=C.CDLL(core); fmt=[0]; img=[None]; P=C.CFUNCTYPE
    @P(C.c_bool,C.c_uint,C.c_void_p)
    def env(c,d):
        if c==10: fmt[0]=C.cast(d,C.POINTER(C.c_int))[0]; return True
        if c in(9,31): C.cast(d,C.POINTER(C.c_char_p))[0]=tempfile.gettempdir().encode(); return True
        return False
    @P(None,C.c_void_p,C.c_uint,C.c_uint,C.c_size_t)
    def video(p,w,h,pitch):
        if not p: return
        b=np.frombuffer(C.string_at(p,pitch*h),np.uint8).reshape(h,pitch)
        if fmt[0]==1: img[0]=b[:,:w*4].reshape(h,w,4)[:,:,2::-1].copy(); return
        v=b[:,:w*2].copy().view("<u2").astype(int); img[0]=np.stack([v>>11,v>>6&31,v&31] if fmt[0]==2 else [v>>10&31,v>>5&31,v&31],-1).astype(np.uint8)*8
    keep=[env,video,P(None,C.c_int16,C.c_int16)(lambda l,r:None),P(C.c_size_t,C.c_void_p,C.c_size_t)(lambda d,n:n),P(None)(lambda:None),P(C.c_int16,C.c_uint,C.c_uint,C.c_uint,C.c_uint)(lambda *a:0)]
    for f,n in zip(keep,"environment video_refresh audio_sample audio_sample_batch input_poll input_state".split()): getattr(L,"retro_set_"+n)(f)
    class Game(C.Structure): _fields_=[("path",C.c_char_p),("data",C.c_char_p),("size",C.c_size_t),("meta",C.c_char_p)]
    d=cartridge(test); L.retro_init(); assert L.retro_load_game(C.byref(Game(ROM.encode(),d,len(d),None))),"the core does not take the cartridge"
    L.retro_get_memory_data.restype=C.c_void_p; R=np.ctypeslib.as_array((C.c_uint8*131072).from_address(L.retro_get_memory_data(2)))
    push=push_table(); t=None; F=[]; M=[]
    for f in range(3000):
        L.retro_run()
        if t is None and np.array_equal(R[PUSH:PUSH+32].view("<i2"),push): t=0     # the scene has just laid out its tables
        if t is None: continue
        if t==CHANGE and test=="bit": R[RANDOM]^=1
        if t==CHANGE and test=="push": R[PUSH:PUSH+32]=(-push).astype("<i2").view(np.uint8)
        F.append(img[0]); M.append(R.copy()); t+=1
        if t==LAST: break
    assert len(M)==LAST,"the fire never started"; np.savez(out,F=np.array(F),M=np.array(M))

word=lambda M,t,a:int(M[t,a])|int(M[t,a+1])<<8
def picture(M,t): b=PICTURES+word(M,t,DONE); return M[t,b:b+88*128]       # the last finished one, as the times its dots were lit
def fit(M,t,ts,new,old):       # how many blocks of the new picture are blocks of the old one, moved along the stream of frame ts
    mem=M[t,PICTURES:]; s=M[ts,STREAM:STREAM+468].copy().view("<i2").reshape(13,18).astype(int); bx,by=word(M,t,BALLX),word(M,t,BALLY); ok=n=0
    block=lambda b,y,x:mem[(b+(y+np.arange(8))*128+x)[:,None]+np.arange(8)]
    for r in range(9):                                  # the rows below are new flame
        for c in range(16):
            y,x=8*r,8*c; new_=block(new,y,x)
            if (abs(x+4-bx)<22 and abs(y+4-by)<22) or not new_.any(): continue     # beside the ball the gas is cooled as well
            up=max(0,128+s[r+1,c+2]-s[r+1,c]); side=s[r+2,c+1]-s[r,c+1]; n+=1; where={(min((up+d)>>8&15,9),((side+d)>>8)) for d in range(256)}    # rounding is up to chance
            ok+=any(((new_==(o:=block(old,y+dy,x-dx)))|(new_==0)).all() for dy,dx in where)     # 0: burnt out and wiped since
    return ok,n
def blocks(M):
    ok=n=wrong=wn=pics=0
    for t in range(80,LAST-5):
        if word(M,t,CLOCK)==word(M,t-1,CLOCK): continue
        a,b=word(M,t,NEXT),word(M,t,DONE); pairs=((a,b),(b,a)); r=max((fit(M,t,t,*p) for p in pairs),key=lambda z:z[0]/max(z[1],1)); q=max((fit(M,t,t-30,*p) for p in pairs),key=lambda z:z[0]/max(z[1],1))   # the two may have changed places within the frame
        ok+=r[0]; n+=r[1]; wrong+=q[0]; wn+=q[1]; pics+=1
    return ok,n,wrong,wn,pics

if __name__=="__main__":
    a=sys.argv[1:]
    if a[:1]==["--play"]: play(*a[1:]); sys.exit()
    png=None
    if "-p" in a: i=a.index("-p"); png=a[i+1]; del a[i:i+2]
    core=os.path.abspath(a[0]) if a else CORE
    if not os.path.exists(core): sys.exit("no emulator core at "+core)
    bad=0
    def say(good,text):
        global bad
        bad+=not good; print("ok  " if good else "BAD ",text)
    with tempfile.TemporaryDirectory() as d:
        ps=[]                                           # two at a time, each core in its own process
        for i in range(0,len(TESTS),2):
            ps=[subprocess.Popen([sys.executable,os.path.abspath(__file__),"--play",core,k,os.path.join(d,k+".npz")]) for k,_ in TESTS[i:i+2]]
            if any([p.wait() for p in ps]): sys.exit("the emulator run failed")
        run=lambda k:np.load(os.path.join(d,k+".npz")); base=run("shipped"); M0,F0=base["M"],base["F"]; rows=[F0]
        for k,name in TESTS[1:]:
            z=run(k); M,F=z["M"],z["F"]; rows.append(F); lit0=np.mean([(picture(M0,t)>0).sum() for t in LOOK]); lit=np.mean([(picture(M,t)>0).sum() for t in LOOK])
            diff=np.mean([((picture(M,t)>0)!=(picture(M0,t)>0)).sum()/max(((picture(M,t)>0)|(picture(M0,t)>0)).sum(),1) for t in LOOK])   # shape only: ages would differ everywhere, they are partly up to chance
            text=f"{name}: {100*diff:.0f} % of the dots lit in either run are lit in only one, {100*lit/lit0:.0f} % as many lit"
            same=np.array_equal(F[:CHANGE],F0[:CHANGE])
            if k=="again": say(np.array_equal(F,F0),text+", same screen in every frame")
            elif k in("bit","push"): say(same and diff>.1 and (k=="bit" or lit<.6*lit0),text+(", same screen up to the change" if same else ", BUT the screen differs before the change"))
            else: say(diff>.1,text)
        ok,n,w,wn,p=blocks(M0); say(n>0 and ok==n,f"{ok} of {n} blocks in {p} pictures are the picture before, moved along the stream"); say(w<.5*wn,f"with the stream of half a second earlier: {w} of {wn}")
        if png:
            from PIL import Image
            Image.fromarray(np.concatenate([np.concatenate([F[t][:224] for t in LOOK],1) for F in [rows[0]]+rows[2:]])).save(png); print("wrote",png,"| rows:",", ".join(n for k,n in TESTS if k!="again"),"| frames",LOOK)
    sys.exit(bad>0)
