// the wine in the console's own arithmetic: 11 upright planes of 11 water columns, 8 dots apart. in every step the higher of two neighbours
// speeds up the stream between them (inside a plane, and from plane to plane), then every stream carries wine across. what leaves one column
// arrives in the next, so no wine is ever lost. numbers are stored doubled: they index tables of words
#include <string.h>
#define N 11
int h[N][N],U[N][N],W[N][N],b[N][N],in[N][N];     // h: depth, 1/16 dot. U: stream from i-1 to i, 1/T1 of a column per step. b: floor, up is positive
int UM=358,FRN=62,T1=1430;
int tf(int v){v>>=1;v=v*FRN>=0?v*FRN/64:-((-v*FRN)/64);if(v>UM)v=UM;if(v<-UM)v=-UM;return 2*v;}
int S2(int a){a>>=1;return 2*((a*a+2*T1)/(4*T1));}
static int vel(int ha,int hb,int v,int db,int ac){v=tf(v+ha-hb+db+ac);return (v>=0?ha:hb)<=0?0:v;}
static void flow(int*ha,int*hb,int v){if(!v)return;int x=v>=0?*ha:*hb,p=v>=0?v:-v,f=S2(x+p)-S2(x-p);if(v>=0){*ha-=f;*hb+=f;}else{*hb-=f;*ha+=f;}}
#define ALL for(int k=0;k<N;k++)for(int i=0;i<N;i++)if(in[k][i])
void step(int ax,int az){
 ALL{if(i&&in[k][i-1])U[k][i]=vel(h[k][i-1],h[k][i],U[k][i],b[k][i-1]-b[k][i],ax);if(k&&in[k-1][i])W[k][i]=vel(h[k-1][i],h[k][i],W[k][i],b[k-1][i]-b[k][i],az);}
 ALL{if(i&&in[k][i-1])flow(&h[k][i-1],&h[k][i],U[k][i]);if(k&&in[k-1][i])flow(&h[k-1][i],&h[k][i],W[k][i]);}}
