// how does every pixel answer to a small lamp at 128 places on a circle around the head? path traced: soft shadows, polish, one bounce of light
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <pthread.h>
typedef struct{float x,y,z;}V; static V v3(float a,float b,float c){V r={a,b,c};return r;}
static V add(V a,V b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);} static V sub(V a,V b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);} static V mul(V a,float s){return v3(a.x*s,a.y*s,a.z*s);} static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static V cross(V a,V b){return v3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} static V nrm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-20f));}
#define W 256
#define H 224
#define NL 128
static V*P,*N; static int*F,nv,nf; typedef struct{V lo,hi;int l,n;}B; static B*bv; static int nb,*ix; static V*ce;
static int cmpx; static int cmp(const void*a,const void*b){float p=((float*)&ce[*(int*)a])[cmpx],q=((float*)&ce[*(int*)b])[cmpx];return p<q?-1:p>q;}
static void build(int id,int a,int n){V lo=v3(1e9,1e9,1e9),hi=v3(-1e9,-1e9,-1e9),cl=lo,ch=hi;for(int i=a;i<a+n;i++){for(int k=0;k<3;k++){V p=P[F[ix[i]*3+k]];lo=v3(fminf(lo.x,p.x),fminf(lo.y,p.y),fminf(lo.z,p.z));hi=v3(fmaxf(hi.x,p.x),fmaxf(hi.y,p.y),fmaxf(hi.z,p.z));}V c=ce[ix[i]];cl=v3(fminf(cl.x,c.x),fminf(cl.y,c.y),fminf(cl.z,c.z));ch=v3(fmaxf(ch.x,c.x),fmaxf(ch.y,c.y),fmaxf(ch.z,c.z));}
 bv[id].lo=lo;bv[id].hi=hi;if(n<=4){bv[id].l=a;bv[id].n=n;return;}V e=sub(ch,cl);cmpx=e.x>e.y?(e.x>e.z?0:2):(e.y>e.z?1:2);qsort(ix+a,n,sizeof(int),cmp);int l=nb;nb+=2;bv[id].l=l;bv[id].n=0;build(l,a,n/2);build(l+1,a+n/2,n-n/2);}
static int hit(V o,V d,float*tm,int any,float*bu,float*bw){V iv=v3(1/d.x,1/d.y,1/d.z);int st[64],sp=0,r=-1;st[sp++]=0;while(sp){B*b=&bv[st[--sp]];float a=(b->lo.x-o.x)*iv.x,c=(b->hi.x-o.x)*iv.x,t0=fminf(a,c),t1=fmaxf(a,c);a=(b->lo.y-o.y)*iv.y;c=(b->hi.y-o.y)*iv.y;t0=fmaxf(t0,fminf(a,c));t1=fminf(t1,fmaxf(a,c));a=(b->lo.z-o.z)*iv.z;c=(b->hi.z-o.z)*iv.z;t0=fmaxf(t0,fminf(a,c));t1=fminf(t1,fmaxf(a,c));if(t1<fmaxf(t0,0)||t0>*tm)continue;
 if(b->n){for(int i=b->l;i<b->l+b->n;i++){int f=ix[i];V p=P[F[f*3]],e1=sub(P[F[f*3+1]],p),e2=sub(P[F[f*3+2]],p),q=cross(d,e2);float det=dot(e1,q);if(fabsf(det)<1e-12f)continue;float id=1/det;V s=sub(o,p);float u=dot(s,q)*id;if(u<0||u>1)continue;V z=cross(s,e1);float v=dot(d,z)*id;if(v<0||u+v>1)continue;float t=dot(e2,z)*id;if(t>1e-4f&&t<*tm){*tm=t;r=f;*bu=u;*bw=v;if(any)return f;}}}
 else{st[sp++]=b->l;st[sp++]=b->l+1;}}return r;}
static float WALL=-1.75f; static V L[NL]; static float*out;
static unsigned rn(unsigned*s){*s^=*s<<13;*s^=*s>>17;*s^=*s<<5;return *s;} static float rf(unsigned*s){return (rn(s)>>8)/16777216.f;}
static float nz(V p){int i=floorf(p.x),j=floorf(p.y),k=floorf(p.z);float f[3]={p.x-i,p.y-j,p.z-k},r=0;for(int a=0;a<3;a++)f[a]=f[a]*f[a]*(3-2*f[a]);for(int c=0;c<8;c++){unsigned h=(i+(c&1))*374761393u+(j+(c>>1&1))*668265263u+(k+(c>>2))*2147483647u*3;h=(h^h>>13)*1274126177u;r+=(h>>16&1023)/1023.f*((c&1)?f[0]:1-f[0])*((c&2)?f[1]:1-f[1])*((c&4)?f[2]:1-f[2]);}return r;}
static float vein(V p){float t=0,a=1;V q=mul(p,3.1f);for(int i=0;i<4;i++){t+=a*(nz(q)-.5f);a*=.55f;q=mul(q,2.1f);}float s=fabsf(sinf(p.x*4+p.y*2.6f+t*5));return 1-.42f*powf(1-s,7)-.10f*fabsf(t);}
typedef struct{V p,n;float alb;int wall;}Hh;
static int trace(V o,V d,Hh*h){float t=1e9,u=0,w=0;int f=hit(o,d,&t,0,&u,&w);float tw=(WALL-o.z)/d.z;if(d.z<0&&tw>1e-4f&&tw<t){h->p=add(o,mul(d,tw));h->n=v3(0,0,1);h->alb=.42f;h->wall=1;return 1;}if(f<0)return 0;h->p=add(o,mul(d,t));V n=add(add(mul(N[F[f*3]],1-u-w),mul(N[F[f*3+1]],u)),mul(N[F[f*3+2]],w));n=nrm(n);if(dot(n,d)>0)n=sub(n,mul(d,1.02f*dot(n,d))),n=nrm(n);h->n=n;h->alb=.86f*vein(h->p);h->wall=0;return 1;}
static float direct(Hh*h,V eye,int l,unsigned*s,int spec){V lp=add(L[l],v3((rf(s)-.5f)*.22f,(rf(s)-.5f)*.22f,(rf(s)-.5f)*.22f)),d=sub(lp,h->p);float r2=dot(d,d),r=sqrtf(r2);d=mul(d,1/r);float c=dot(h->n,d);if(c<=0)return 0;float t=r-1e-3f,u,w;if(d.z<0){float tw=(WALL-h->p.z)/d.z;if(tw>1e-3f&&tw<t)return 0;}if(hit(add(h->p,mul(h->n,2e-3f)),d,&t,1,&u,&w)>=0)return 0;float o=h->alb/3.14159f;if(spec&&!h->wall){V hv=nrm(add(d,eye));float nh=fmaxf(0,dot(h->n,hv)),vh=fmaxf(0,dot(eye,hv)),a=.10f,q=nh*nh*(a*a-1)+1;o+=(.045f+.955f*powf(1-vh,5))*a*a/(3.14159f*q*q)*.45f;}float R=o*c/r2*9.f;return spec?R:fminf(R,1.2f);}
static void px(int x,int y){unsigned s=x*7919+y*104729+12345;for(int i=0;i<8;i++)rn(&s);float*o=out+(y*W+x)*NL;float acc[NL]={0};V eye=v3(0,.05f,4.1f);
 for(int a=0;a<4;a++){float X=(x+(a&1)*.5f+.25f-128)/330.f,Y=-(y+(a>>1)*.5f+.25f-122)/330.f;V d=nrm(v3(X,Y,-1));Hh h;if(!trace(eye,d,&h))continue;V e=mul(d,-1);for(int l=0;l<NL;l++)for(int k=0;k<8;k++)acc[l]+=direct(&h,e,l,&s,1)/32;
  V t=nrm(fabsf(h.n.x)<.7f?cross(h.n,v3(1,0,0)):cross(h.n,v3(0,1,0))),b=cross(h.n,t);for(int k=0;k<26;k++){float u=rf(&s),v=6.28318f*rf(&s),r=sqrtf(u);V w=add(add(mul(t,r*cosf(v)),mul(b,r*sinf(v))),mul(h.n,sqrtf(1-u)));Hh g;if(!trace(add(h.p,mul(h.n,2e-3f)),w,&g))continue;for(int l=0;l<NL;l++)acc[l]+=h.alb*direct(&g,e,l,&s,0)/104;}}
 memcpy(o,acc,sizeof acc);}
static int nxt; static pthread_mutex_t mx=PTHREAD_MUTEX_INITIALIZER; static void*wk(void*q){for(;;){pthread_mutex_lock(&mx);int y=nxt++;pthread_mutex_unlock(&mx);if(y>=H)return 0;for(int x=0;x<W;x++)px(x,y);}}
int main(int c,char**v){FILE*f=fopen(v[1],"rb");int hd[2];if(fread(hd,4,2,f)!=2)return 1;nv=hd[0];nf=hd[1];P=malloc(nv*12);F=malloc(nf*12);if(!fread(P,12,nv,f)||!fread(F,12,nf,f))return 1;fclose(f);N=calloc(nv,12);ce=malloc(nf*12);ix=malloc(nf*4);bv=malloc(nf*2*sizeof(B));for(int i=0;i<nf;i++){V a=P[F[i*3]],b=P[F[i*3+1]],d=P[F[i*3+2]],n=cross(sub(b,a),sub(d,a));for(int k=0;k<3;k++)N[F[i*3+k]]=add(N[F[i*3+k]],n);ce[i]=mul(add(add(a,b),d),1/3.f);ix[i]=i;}for(int i=0;i<nv;i++)N[i]=nrm(N[i]);nb=1;build(0,0,nf);
 for(int l=0;l<NL;l++){float a=6.28318f*l/NL;L[l]=v3(1.62f*sinf(a),.90f+.12f*cosf(a),(cosf(a)>0?1.95f:1.38f)*cosf(a));} out=calloc(W*H*NL,4);pthread_t t[4];for(int i=0;i<4;i++)pthread_create(t+i,0,wk,0);for(int i=0;i<4;i++)pthread_join(t[i],0);f=fopen(v[2],"wb");fwrite(out,4,(size_t)W*H*NL,f);fclose(f);unsigned char*m=malloc(W*H);for(int y=0;y<H;y++)for(int x=0;x<W;x++){Hh h;m[y*W+x]=trace(v3(0,.05f,4.1f),nrm(v3((x+.5f-128)/330.f,-(y+.5f-122)/330.f,-1)),&h)&&!h.wall;}f=fopen(v[3],"wb");fwrite(m,1,W*H,f);fclose(f);return 0;}
