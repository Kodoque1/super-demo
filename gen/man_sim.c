// the flat man exactly as the console computes him. 13 points, 12 sticks, 11 joints, 120 steps a second. places in 1/256 dot, 65536 angle units a turn, everything in 16-bit words;
// products and divisions come out of tables: a*b/128 = S[a+b] - S[a-b]
#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdio.h>
#define HZ 120
#define NP 13
#define NS 12
#define NJ 11
typedef int16_t i16; typedef uint16_t u16; typedef int32_t i32;
const int SA[NS]={0,1,0,3,4,0,6,7,1,9,1,11},SB[NS]={1,2,3,4,5,6,7,8,9,10,11,12},LN[NS]={24,12,19,19,9,19,19,9,13,12,13,12};
const float MS[NP]={25.6f,16,4,6.4f,3.2f,1.6f,6.4f,3.2f,1.6f,2,1,2,1}; const int RAD[NP]={6*256,6*256,5*256,896,4*256,384,896,4*256,384,512,512,512,512};
const int RS[NS]={0,2,2,1,1,2,1,1,3,1,3,1};      // far mass / near mass = 1/2^RS. 0: the trunk, 5/8
const int JA[NJ]={0,2,3,0,5,6,0,0,8,0,10},JB[NJ]={2,3,4,5,6,7,1,8,9,10,11},JT[NJ]={0,1,2,0,1,2,3,4,5,4,5}; const float KP[6]={600,600,300,200,120,60},TM[6]={260,260,170,80,80,50};
#define NM 1992.f
#define PW 1.6f
#define BE 8
#define SM 768
const int LL[5]={24,19,13,12,9},RG[5]={830,690,560,520,440},RT[5]={620,500,380,350,320};      // sticks, and how far their tables reach (1/32 dot)
 const int LCL[NS]={0,3,1,1,4,1,1,4,2,3,2,3}; const int KT[NS]={0,1,2,3,4,2,3,4,5,6,5,6};   // 7 kinds of stick
i16 TH[5][2048],NN[5][2048]; u16 SQ[2048]; i16 S_[2*SM+1]; i16 DT_[6][1024],TT[7][769],EE[7][1024]; int L2[5]; int GR; i16 GRi; static int loaded=0; static float U0;
#define S(x) S_[(x)+SM]
void binit(void);
void init(void){ if(loaded)return; loaded=1;binit();
 for(int c=0;c<5;c++){for(int i=0;i<2048;i++){double s=(i-1023.5)/32./LL[c];double t=s>1?1:s<-1?-1:s;TH[c][i]=(i16)lround(asin(t)/(2*M_PI)*65536);double n=127*s;NN[c][i]=(i16)lround(n>144?144:n<-144?-144:n);}L2[c]=LL[c]*LL[c]*64;}
 for(int i=0;i<2048;i++){double x=i-1023.5;SQ[i]=(u16)lround(x*x/16);}
 for(int i=-SM;i<=SM;i++)S(i)=(i16)lround(i*(double)i/512.);
 double DT=1./HZ; GRi=GR=(int)lround(9.81*44.6*DT*DT*256); U0=260*PW*NM*DT*DT/127;
 static const int J0[6]={0,1,2,6,7,8};static const double GA[6]={1.15,1.15,1.7,1,1,1};static const double PH[6]={.35,1.0,1.9,.0,.3,1.0};      // usual bend at each joint
 for(int j=0;j<6;j++){int A=JA[J0[j]],B=JB[J0[j]],chain=SA[B]==SB[A];double la=LN[A],lb=LN[B],ma=MS[chain?SA[A]:SB[A]],mc=MS[SB[B]],mb=MS[SA[B]],al=1/(KP[j]*NM*DT*DT),w=1/(lb*lb*mc)+1/(la*la*ma)+(1/(la*la)+1/(lb*lb)+(chain?2:-2)*cos(PH[j]+(chain?0:j==3?M_PI:0))/(la*lb))/mb,g=GA[j]/((1+BE)*w+al)/U0*(2*M_PI/65536);
  int mx=(int)lround(TM[j]*127./260);for(int i=0;i<1024;i++){double x=(i-511.5)*64;int d=(int)lround(-x*g);DT_[j][i]=d>mx?mx:d<-mx?-mx:d;}}
 for(int k=0;k<NS;k++){double M=MS[SB[k]],r=MS[SB[k]]/MS[SA[k]];int c=KT[k];
  for(int i=-384;i<=384;i++){double t=i*(double)U0/(LN[k]*M)*256*128/127;int v=(int)lround(t);TT[c][i+384]=v>620?620:v<-620?-620:v;}
  for(int i=0;i<1024;i++){double e=(i-511.5)*64,l=LN[k]*(double)LN[k]+e/64;l=l>0?sqrt(l):0;int v=(int)lround((l-LN[k])/(1+r)*256*128/127);EE[c][i]=v>620?620:v<-620?-620:v;}}
}
#define IX(d) ((((u16)((d)+0x2000))>>3)&2047)
static int far=0;
static inline int ang(int c,int ix,int iy){int lim=LL[c]*23;int a;if(ix>=1024-lim&&ix<1024+lim){a=TH[c][ix];if(iy>=1024)a=32768-a;}else{if(abs(iy-1024)>RT[c]-2)far=1;a=TH[c][iy]+16384;if(ix<1024)a=-a;}return (i16)a;}
static inline int cl(int v,int m){return v>m?m:v<-m?-m:v;}
static inline int mul(int a,int b){return S(a+b)-S(a-b);}
typedef struct{i16 q[26],o[26];i16 th[NS],om[NS];int bad,di;}Man;       // q now, o one step ago
int mansize(void){return sizeof(Man);}
static inline int sh(int v,int r,int di){return r?(v+((1<<r)-1+di)/2)>>r:((v+di)>>1)+((v+3+di)>>3);}
// ---- balls: heavy things that fly in, bounce and push. they meet the trunk, the head, the thighs and the shins (the arms are beside their path)
#define NK 3
const float BM[NK]={7,7,40}; const int BR[NK]={7*16,7*16,13*16};   // kg, radius in 1/16 dot
const int BS[6]={0,1,2,5,3,6},SR16[6]={88,88,72,72,56,56},EX[6]={8,72,8,8,8,8}; int BW[NK][6][13][3]; static int bl=0;
void binit(void){if(bl)return;bl=1;for(int b=0;b<NK;b++)for(int j=0;j<6;j++)for(int a=0;a<13;a++){int k=BS[j];double t=(a*32+16)/(16.*LN[k]);if(t>1)t=1;double wa=1/MS[SA[k]],wb=1/MS[SB[k]],w=1/BM[b],l=1.45/(wa*(1-t)*(1-t)+wb*t*t+w);BW[b][j][a][0]=(int)lround(l*wa*(1-t)*128/16*16);BW[b][j][a][1]=(int)lround(l*wb*t*128);BW[b][j][a][2]=(int)lround(l*w*128);for(int c=0;c<3;c++)if(BW[b][j][a][c]>255)BW[b][j][a][c]=255;}}
typedef struct{i16 x,y,ox,oy;int kind,on,hit;}Ball;
static void ball(Ball*b,i16*n){int x=(i16)(2*b->x-b->ox),y=(i16)(2*b->y-b->oy-GR);
 for(int j=0;j<6;j++){int k=BS[j],A=SA[k],B=SB[k];int rx=(i16)(x-n[2*A]),ry=(i16)(y-n[2*A+1]);if((u16)(rx+9600)>=19200||(u16)(ry+9600)>=19200)continue;int u=rx>>4,v=ry>>4,c=LCL[k];int nx=NN[c][IX(n[2*B]-n[2*A])],ny=NN[c][IX(n[2*B+1]-n[2*A+1])];
  int al=mul(u,nx)+mul(v,ny);if(al<-EX[j]||al>LN[k]*16+EX[j])continue;int sd=mul(u,ny)-mul(v,nx),pen=BR[b->kind]+SR16[j]-abs(sd);if(pen<=0)continue;if(pen>255)pen=255;b->hit++;al=al<0?0:al>=LN[k]*16?LN[k]*16-1:al;const int*w=BW[b->kind][j][al>>5];int c3[3];for(int z=0;z<3;z++){c3[z]=(pen*w[z])>>3;if(c3[z]>620)c3[z]=620;}
  if(sd<0)for(int z=0;z<3;z++)c3[z]=-c3[z];
  n[2*A]-=mul(c3[0],ny);n[2*A+1]+=mul(c3[0],nx);n[2*B]-=mul(c3[1],ny);n[2*B+1]+=mul(c3[1],nx);x+=mul(c3[2],ny);y-=mul(c3[2],nx);}
 int r=BR[b->kind]*16;b->ox=b->x;b->oy=b->y;if(y<r){int vy=(i16)(y-b->y);y=r;b->oy=r+(vy>>1);}b->x=x;b->y=y;}
static void angles(const i16*q,i16*th){for(int k=0;k<NS;k++){int A=SA[k],B=SB[k];th[k]=ang(LCL[k],IX(q[2*B]-q[2*A]),IX(q[2*B+1]-q[2*A+1]));}}
static inline void stick(i16*n,int k,int La,int di,int*bad){int A=SA[k],B=SB[k],c=LCL[k],ix=IX(n[2*B]-n[2*A]),iy=IX(n[2*B+1]-n[2*A+1]);int nx=NN[c][ix],ny=NN[c][iy];u16 e=(u16)(SQ[ix]+SQ[iy]-L2[c]+32768);int d=EE[KT[k]][e>>6];int mx=mul(d,nx),my=mul(d,ny);
 if(La){int t=TT[KT[k]][La+384];mx+=mul(t,ny);my-=mul(t,nx);}
 if(abs(ix-1024)>RG[c]||abs(iy-1024)>RG[c])*bad|=2;
 n[2*A]+=sh(mx,RS[k],di);n[2*A+1]+=sh(my,RS[k],di);n[2*B]-=mx;n[2*B+1]-=my;}
void substepb(Man*m,const i16*tg,int limp,int*con,Ball*BL,int NBL){i16 n[26],tp[NS];int La[NS]={0};m->di^=1;int di=m->di;
 for(int i=0;i<26;i++)n[i]=(i16)(2*m->q[i]-m->o[i]-((i&1)?GR:0));
 angles(n,tp);for(int k=0;k<NS;k++)m->om[k]=(i16)(tp[k]-m->th[k]);
 for(int j=0;j<NJ;j++){int A=JA[j],B=JB[j];int ph=(i16)(tp[B]-tp[A]);int x=limp?0:cl((i16)(ph-tg[j]),16000);x+=cl((i16)(m->om[B]-m->om[A]),2000)*BE;int D=DT_[JT[j]][(u16)(x+32768)>>6];
  if(j==1||j==4){int C=(i16)(ph-313);if(C>0){C>>=5;D-=C>40?40:C;}}if(j==8||j==10){int C=(i16)(-522-ph);if(C>0){C>>=5;D+=C>40?40:C;}}La[B]+=D;La[A]-=D;}
 for(int k=0;k<NS;k++)stick(n,k,La[k],di,&m->bad);
 for(int i=0;i<NP;i++){int d=RAD[i]-n[2*i+1];con[i]=0;if(d>0){n[2*i+1]+=d;con[i]=d;int s=(i16)(n[2*i]-m->q[2*i]),f=d-(d>>4);n[2*i]-=cl(s,f);}}
 stick(n,3,0,di,&m->bad);stick(n,2,0,di,&m->bad);stick(n,6,0,di,&m->bad);stick(n,5,0,di,&m->bad);
 for(int i=0;i<NBL;i++)if(BL[i].on)ball(BL+i,n);
 memcpy(m->o,m->q,52);memcpy(m->q,n,52);angles(n,m->th);
}
void substep(Man*m,const i16*tg,int limp,int*con){substepb(m,tg,limp,con,0,0);}
// ---- what the controller sees, 19 bytes
#define NA 8
#define NF 19
const int AJ[NA]={0,1,2,3,4,5,7,9};
static inline int c8(int v){return v>127?127:v<-128?-128:v;}
void feats(const Man*m,const i16*o,int*f){const i16*p=m->q,*q=m->o;f[0]=c8((i16)(m->th[0]-o[0])>>7);f[1]=c8((i16)(m->om[0]-o[1])>>4);f[2]=c8((i16)(p[1]-o[2])>>6);f[3]=c8((i16)(p[0]-q[0]-o[3])>>3);f[4]=c8((i16)(p[1]-q[1]-o[4])>>3);
 for(int z=0;z<6;z++){int A=JA[z],B=JB[z];f[5+z]=(i16)(m->th[B]-m->th[A]-o[5+z])>>8;f[11+z]=c8((i16)(m->om[B]-m->om[A]-o[11+z])>>5);}
 f[17]=c8((i16)(p[8]-p[0]-o[17])>>7);f[18]=c8((i16)(p[14]-p[0]-o[18])>>7);}
void control(Man*m,const i16*tg,int limp,int*con){int c[NP];memset(con,0,NP*sizeof(int));for(int s=0;s<4;s++){substep(m,tg,limp,c);for(int i=0;i<NP;i++)con[i]+=c[i];}}
// ------------- the whole scene, frame by frame, as the console plays it. throws: step, dx from the neck, y, vx, vy (1/256 dot a step), kind. out: per frame 26 places, 3 balls x y on hit, limp
int film(const float*R,int TN,const int*KI,const i16*TG,int steps,const int*thr,int nb,i16*out,int stopfall,Man*save){extern void refint(const float*,i16*,i16*);extern void place(const float*,Man*);Man m;far=0;place(R,&m);Ball b[4];memset(b,0,sizeof b);int limp=0,lt=-1;int f[NF];i16 o[19],d[NJ];int con[NP];
 static __thread Ball*sv;(void)sv;
 for(int t=0;t<steps;t++){refint(R+28*t,o,d);feats(&m,o,f);i16 tg[NJ];memcpy(tg,TG+NJ*t,sizeof tg);for(int z=0;z<NA;z++){int a=0;for(int i=0;i<NF;i++)a+=KI[(t*NA+z)*NF+i]*f[i];tg[AJ[z]]=(i16)(tg[AJ[z]]+4*a);}
  for(int i=0;i<nb;i++)if(thr[6*i]==t){Ball*q=b+i;q->on=1;q->hit=0;q->x=m.q[2]+thr[6*i+1];q->y=thr[6*i+2];q->ox=q->x-thr[6*i+3];q->oy=q->y-thr[6*i+4];q->kind=thr[6*i+5];}
  for(int h=0;h<2;h++){for(int s=0;s<2;s++){extern void substepb(Man*,const i16*,int,int*,Ball*,int);substepb(&m,tg,limp,con,b,nb);}
   for(int i=0;i<nb;i++)if(b[i].on&&(u16)((i16)(b[i].x-m.q[0])+31500)>=63001)b[i].on=0;
   if(!limp&&(m.q[3]<20*256||m.q[1]<12*256)){limp=1;lt=2*t+h;if(stopfall)return lt;}
   if(out){i16*w=out+(2*t+h)*40;memcpy(w,m.q,52);for(int i=0;i<4;i++){w[26+3*i]=b[i].x;w[27+3*i]=b[i].y;w[28+3*i]=b[i].on?1+b[i].hit:0;}w[38]=limp;w[39]=m.bad|4*far;}}}
 if(save)*save=m;return lt;}
// ------------- learning side
#define NR 28
static float RI(float a){return a*10430.378f;}
static unsigned rs=12345; static float rnd(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return (rs>>8)/16777216.f;} void seed(unsigned s){rs=s*2654435761u|1;}
static float wrapf(float a){while(a>3.14159265f)a-=6.2831853f;while(a<-3.14159265f)a+=6.2831853f;return a;}
void refint(const float*r,i16*o,i16*tg){float W=65536.f/(2*M_PI)/HZ;o[0]=(i16)lroundf(RI(wrapf(r[0])));o[1]=(i16)lroundf(r[12]*W);o[2]=(i16)lroundf(r[24]*256);o[3]=(i16)lroundf(r[25]*256/HZ);o[4]=(i16)lroundf(r[26]*256/HZ);
 for(int z=0;z<6;z++){int A=JA[z],B=JB[z];o[5+z]=(i16)(int)lroundf(RI(wrapf(r[B]-r[A])));o[11+z]=(i16)lroundf((r[12+B]-r[12+A])*W);}
 o[17]=(i16)lroundf(256*(LN[2]*sinf(r[2])+LN[3]*sinf(r[3])));o[18]=(i16)lroundf(256*(LN[5]*sinf(r[5])+LN[6]*sinf(r[6])));for(int j=0;j<NJ;j++)tg[j]=(i16)(int)lroundf(RI(wrapf(r[JB[j]]-r[JA[j]])));}
void place(const float*r,Man*m){memset(m,0,sizeof*m);float P[26],V[26];P[0]=0;P[1]=r[24];V[0]=r[25];V[1]=r[26];for(int k=0;k<NS;k++){int a=SA[k],b=SB[k];P[2*b]=P[2*a]+LN[k]*sinf(r[k]);P[2*b+1]=P[2*a+1]-LN[k]*cosf(r[k]);V[2*b]=V[2*a]+LN[k]*r[12+k]*cosf(r[k]);V[2*b+1]=V[2*a+1]+LN[k]*r[12+k]*sinf(r[k]);m->om[k]=(i16)lroundf(r[12+k]*65536.f/(2*M_PI)/HZ);}
 for(int i=0;i<26;i++){m->q[i]=lroundf(P[i]*256);m->o[i]=lroundf((P[i]-V[i]/HZ)*256);}angles(m->q,m->th);}
void envstep(int N,Man*S0,int*T,const float*act,const float*R,int TN,float hitp,float hitm,const float*zone,float*F,float*rew,float*done,int reset,float noise){
#pragma omp parallel for schedule(static)
 for(int n=0;n<N;n++){Man*m=S0+n;int t=T[n];const float*r1=R+NR*(t+1);unsigned l=n*7919u+t*104729u+rs;l^=l<<13;l^=l>>17;l^=l<<5;
#define RN ((l^=l<<13,l^=l>>17,l^=l<<5),(l>>8)/16777216.f)
  RN;RN; if(RN<hitp*zone[t]){float mm=(.35f+.65f*RN)*hitm*(RN<.5f?-1:1)*44.6f*256/HZ;float up=(RN-.4f)*.3f*mm;int w=RN<.75f?1:0;m->o[2*w]-=mm/(MS[w]+9);m->o[2*w+1]-=fabsf(up)/(MS[w]+9);int w2=w?0:1;m->o[2*w2]-=.25f*mm/MS[w2];}
  i16 o[19],tg[NJ];int con[NP],f[NF];refint(r1,o,tg);float ac=0;for(int z=0;z<NA;z++){float a=act[n*NA+z];ac+=a*a;a=a>2.2f?2.2f:a<-2.2f?-2.2f:a;tg[AJ[z]]=(i16)(tg[AJ[z]]+(int)lroundf(a*10430.378f/4)*4);}
  control(m,tg,0,con);feats(m,o,f);
  float e=0,ev=0;static const float wj[NS]={2,.3f,1,1,.6f,1,1,.6f,.4f,.2f,.4f,.2f};float a0=0;for(int k=0;k<NS;k++){float d=(i16)(m->th[k]-(int)lroundf(RI(wrapf(r1[k]))))/10430.378f;if(!k)a0=d;e+=wj[k]*d*d;}for(int z=11;z<17;z++)ev+=f[z]*f[z]/1024.f;ev+=f[1]*f[1]/1024.f;
  float hy=m->q[1]/256.f-r1[24],hv=(i16)(m->q[0]-m->o[0])*HZ/256.f-r1[25],hw=(i16)(m->q[1]-m->o[1])*HZ/256.f-r1[26];float rw=.55f*expf(-1.1f*e)+.10f*expf(-.6f*ev)+.20f*expf(-.02f*hy*hy)+.15f*expf(-.0003f*(hv*hv+hw*hw))-.01f*ac;
  int bad=fabsf(a0)>1.5f||m->q[3]<14*256||m->q[1]<12*256||fabsf(hy)>28||con[0]+con[1]+con[2]>128;T[n]=t+1;int end=T[n]>=TN-1;rew[n]=bad?0:rw;done[n]=bad?1:end?2:0;
  if((bad||end)&&reset){int k=(int)(RN*(TN-8));if(RN<.4f)k=(int)noise+(int)(RN*39);T[n]=k;const float*q=R+NR*k;place(q,m);for(int i=0;i<26;i++)m->o[i]-=12*(RN-.5f)*256/HZ;i16 tg2[NJ];refint(q,o,tg2);feats(m,o,f);}
  for(int z=0;z<NF;z++)F[n*NF+z]=f[z]/32.f;}
 rs=rs*1664525u+1013904223u;}
void resetall(int N,Man*S0,int*T,const float*R,int TN,float*F){for(int n=0;n<N;n++){int k=(int)(rnd()*(TN-8));T[n]=k;place(R+NR*k,S0+n);i16 o[19],tg[NJ];int f[NF];refint(R+NR*k,o,tg);feats(S0+n,o,f);for(int z=0;z<NF;z++)F[n*NF+z]=f[z]/32.f;}}
