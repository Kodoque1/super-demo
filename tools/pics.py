# pictures a second of the scene under test, from the last shots.sh run
import re,sys
R=[[int(x,16) for x in l.split(":")[1].split()] for l in open('/tmp/mem.txt') if re.match(r"^\d+: ",l)]; s=R[-1][0x10]; r=[q for q in R if q[0x10]==s and q[0x62]>0]; print("scene",s,":",r[-1][0x62],"pictures in",len(r),"frames =",round(60*r[-1][0x62]/len(r),1),"a second; dark frames at the start",sum(1 for q in R if q[0x10]==s and q[2]>0)-len(r))
