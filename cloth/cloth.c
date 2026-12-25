// silk over a moving ball: 37x37 points, position-based dynamics with many small steps. writes ball-relative positions at 15 pictures a second
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <pthread.h>
#define N 37
#define T 150
#define SUB 40
typedef struct{float x,y,z;}V; static int NS; static float*out,*ctl;
static float rf(unsigned*s){*s^=*s<<13;*s^=*s>>17;*s^=*s<<5;return (*s>>8)/16777216.f;}
static inline void con(V*a,V*b,float L,float k){float dx=b->x-a->x,dy=b->y-a->y,dz=b->z-a->z,d=sqrtf(dx*dx+dy*dy+dz*dz)+1e-9f,s=k*(d-L)/d*.5f;a->x+=dx*s;a->y+=dy*s;a->z+=dz*s;b->x-=dx*s;b->y-=dy*s;b->z-=dz*s;}
static void sim(int q){unsigned s=q*7919+13;for(int i=0;i<9;i++)rf(&s);static __thread V p[N][N],o[N][N];float S=4.0f/(N-1),dt=1.f/15/SUB;float bx=0,by=0,vx=0,vy=0,tx=0,ty=0;float a0=.16f+(rf(&s)-.5f)*.01f,ox=.06f+(rf(&s)-.5f)*.006f,oz=-.05f+(rf(&s)-.5f)*.006f,h0=1.55f;
 for(int j=0;j<N;j++)for(int i=0;i<N;i++){float x=(i-(N-1)/2.f)*S,z=(j-(N-1)/2.f)*S;V v={x*cosf(a0)-z*sinf(a0)+ox,h0+.03f*sinf(x*2.6f+1)+.03f*cosf(z*3.1f+2)+.02f*sinf((x+z)*4),x*sinf(a0)+z*cosf(a0)+oz};p[j][i]=o[j][i]=v;}
 int hold=20+(int)(rf(&s)*16),next=hold;float sp=0;for(int t=0;t<T;t++){if(t>=next){tx=(rf(&s)-.5f)*2.4f;ty=(rf(&s)-.5f)*1.3f;sp=4.f+rf(&s)*7;next=t+4+(int)(rf(&s)*12);}
  float x0=bx,y0=by;for(int u=0;u<SUB;u++){float ax=(tx-bx)*sp*2-vx*5.f,ay=(ty-by)*sp*2-vy*5.f;vx+=ax*dt;vy+=ay*dt;float mx=vx*dt,my=vy*dt;bx+=mx;by+=my;
   // aerodynamic drag along the normal, gravity
   for(int j=0;j<N;j++)for(int i=0;i<N;i++){V*a=&p[j][i],*b=&o[j][i];int l=i?i-1:i,r=i<N-1?i+1:i,m=j?j-1:j,w=j<N-1?j+1:j;V e={p[j][r].x-p[j][l].x,p[j][r].y-p[j][l].y,p[j][r].z-p[j][l].z},f={p[w][i].x-p[m][i].x,p[w][i].y-p[m][i].y,p[w][i].z-p[m][i].z};V n={e.y*f.z-e.z*f.y,e.z*f.x-e.x*f.z,e.x*f.y-e.y*f.x};float d=1/sqrtf(n.x*n.x+n.y*n.y+n.z*n.z+1e-12f);n.x*=d;n.y*=d;n.z*=d;V v={a->x-b->x,a->y-b->y,a->z-b->z};float k=(v.x*n.x+v.y*n.y+v.z*n.z)*(1-expf(-7.f*dt));float g=expf(-.5f*dt);V c=*a;a->x+=(v.x-k*n.x)*g;a->y+=(v.y-k*n.y)*g-7.5f*dt*dt;a->z+=(v.z-k*n.z)*g;*b=c;}
   for(int it=0;it<3;it++){for(int j=0;j<N;j++)for(int i=0;i+1<N;i++)con(&p[j][i],&p[j][i+1],S,1);for(int j=0;j+1<N;j++)for(int i=0;i<N;i++)con(&p[j][i],&p[j+1][i],S,1);for(int j=0;j+1<N;j++)for(int i=0;i+1<N;i++){con(&p[j][i],&p[j+1][i+1],S*1.41421f,.35f);con(&p[j][i+1],&p[j+1][i],S*1.41421f,.35f);}
    if(it==0){for(int j=0;j<N;j++)for(int i=0;i+3<N;i++)con(&p[j][i],&p[j][i+3],S*3,.02f);for(int j=0;j+3<N;j++)for(int i=0;i<N;i++)con(&p[j][i],&p[j+3][i],S*3,.02f);}
    for(int j=0;j<N;j++)for(int i=0;i<N;i++){V*a=&p[j][i];float x=a->x-bx,y=a->y-by,z=a->z,d=sqrtf(x*x+y*y+z*z);if(d<1.03f){float k=1.03f/d;V b0=o[j][i];a->x=bx+x*k;a->y=by+y*k;a->z=z*k;float fr=.55f;float rx=a->x-b0.x-mx,ry=a->y-b0.y-my,rz=a->z-b0.z;float nx=x/d,ny=y/d,nz=z/d,q_=rx*nx+ry*ny+rz*nz;a->x-=(rx-q_*nx)*fr;a->y-=(ry-q_*ny)*fr;a->z-=(rz-q_*nz)*fr;}}}}
  float*O=out+(size_t)(q*T+t)*N*N*3;for(int j=0;j<N;j++)for(int i=0;i<N;i++){*O++=p[j][i].x-bx;*O++=p[j][i].y-by;*O++=p[j][i].z;}float*c=ctl+(q*T+t)*4;c[0]=bx;c[1]=by;c[2]=(bx-x0)*15;c[3]=(by-y0)*15;}}
static int nx; static pthread_mutex_t mx=PTHREAD_MUTEX_INITIALIZER;static void*wk(void*a){for(;;){pthread_mutex_lock(&mx);int q=nx++;pthread_mutex_unlock(&mx);if(q>=NS)return 0;sim(q);}}
int main(int c,char**v){NS=atoi(v[1]);out=malloc((size_t)NS*T*N*N*12);ctl=malloc(NS*T*16);pthread_t t[2];for(int i=0;i<2;i++)pthread_create(t+i,0,wk,0);for(int i=0;i<2;i++)pthread_join(t[i],0);FILE*f=fopen(v[2],"wb");fwrite(out,12,(size_t)NS*T*N*N,f);fclose(f);f=fopen(v[3],"wb");fwrite(ctl,16,NS*T,f);fclose(f);return 0;}
