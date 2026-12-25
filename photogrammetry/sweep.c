// cylinder sweep: for each (angle, height) on the object, try radii and keep the one where the photos agree
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <pthread.h>
#define NV 67
#define NA 384
#define NY 288
#define NR 48
static int IW,IH; static unsigned char*im[NV]; static double P[NV][12],C[NV][3]; static float r0[NY][NA],nn[NY][NA][3],step; static double O[3],AX[3],BX[3],UP[3],yb,dy; static float (*cost)[NA][NR]; 
static inline int proj(int v,const double*X,float*u,float*w){double*p=P[v];double z=p[8]*X[0]+p[9]*X[1]+p[10]*X[2]+p[11];*u=(p[0]*X[0]+p[1]*X[1]+p[2]*X[2]+p[3])/z*.5-.25;*w=(p[4]*X[0]+p[5]*X[1]+p[6]*X[2]+p[7])/z*.5-.25;return *u>1&&*w>1&&*u<IW-3&&*w<IH-3;}
static inline float smp(int v,float u,float w){int x=u,y=w;float a=u-x,b=w-y;unsigned char*q=im[v]+y*IW+x;return (q[0]*(1-a)+q[1]*a)*(1-b)+(q[IW]*(1-a)+q[IW+1]*a)*b;}
static int nx; static pthread_mutex_t mx=PTHREAD_MUTEX_INITIALIZER;
static void row(int y){for(int a=0;a<NA;a++){double f=2*M_PI*a/NA,D[3],B[3];for(int k=0;k<3;k++){D[k]=cos(f)*AX[k]+sin(f)*BX[k];B[k]=O[k]+UP[k]*(yb+y*dy);}float*n=nn[y][a];double t1[3],t2[3],l;
 t1[0]=n[1]*UP[2]-n[2]*UP[1];t1[1]=n[2]*UP[0]-n[0]*UP[2];t1[2]=n[0]*UP[1]-n[1]*UP[0];l=sqrt(t1[0]*t1[0]+t1[1]*t1[1]+t1[2]*t1[2])+1e-9;for(int k=0;k<3;k++)t1[k]/=l;t2[0]=n[1]*t1[2]-n[2]*t1[1];t2[1]=n[2]*t1[0]-n[0]*t1[2];t2[2]=n[0]*t1[1]-n[1]*t1[0];
 double X0[3];for(int k=0;k<3;k++)X0[k]=B[k]+D[k]*r0[y][a];int vs[8],m=0;float sc[8];for(int v=0;v<NV;v++){double d[3],q=0,c=0;for(int k=0;k<3;k++){d[k]=C[v][k]-X0[k];q+=d[k]*d[k];}q=sqrt(q);for(int k=0;k<3;k++)c+=d[k]/q*n[k];float u,w;if(c<.5||!proj(v,X0,&u,&w))continue;float s=c;if(m<8){vs[m]=v;sc[m++]=s;}else{int b=0;for(int k=1;k<8;k++)if(sc[k]<sc[b])b=k;if(s>sc[b]){sc[b]=s;vs[b]=v;}}}
 for(int r=0;r<NR;r++){float R=r0[y][a]+(r-NR/2)*step;float bst=1;if(m>=3&&R>.02){float pt[8][25];int g=0;for(int i=0;i<m;i++){int ok=1;float mu=0,ss=0;for(int j=0;j<25&&ok;j++){double X[3];float e1=(j%5-2)*.011f,e2=(j/5-2)*.011f;for(int k=0;k<3;k++)X[k]=B[k]+D[k]*R+t1[k]*e1+t2[k]*e2;float u,w;ok=proj(vs[i],X,&u,&w);if(ok){pt[g][j]=smp(vs[i],u,w);mu+=pt[g][j];}}if(!ok)continue;mu/=25;for(int j=0;j<25;j++){pt[g][j]-=mu;ss+=pt[g][j]*pt[g][j];}ss=1/sqrtf(ss+60);for(int j=0;j<25;j++)pt[g][j]*=ss;g++;}
   if(g>=3){float pr[28];int np=0;for(int i=0;i<g;i++)for(int k=i+1;k<g;k++){float d=0;for(int j=0;j<25;j++)d+=pt[i][j]*pt[k][j];pr[np++]=d;}for(int i=1;i<np;i++)for(int k=i;k&&pr[k]>pr[k-1];k--){float t=pr[k];pr[k]=pr[k-1];pr[k-1]=t;}int h=(np+1)/2;float s=0;for(int i=0;i<h;i++)s+=pr[i];bst=1-s/h;}}
  cost[y][a][r]=bst;}}}
static void*wk(void*q){for(;;){pthread_mutex_lock(&mx);int y=nx++;pthread_mutex_unlock(&mx);if(y>=NY)return 0;row(y);}}
int main(int c,char**v){FILE*f=fopen(v[1],"rb");int h[2];double g[15];size_t z=0;z+=fread(h,4,2,f);IW=h[0];IH=h[1];z+=fread(g,8,15,f);memcpy(O,g,24);memcpy(AX,g+3,24);memcpy(BX,g+6,24);memcpy(UP,g+9,24);yb=g[12];dy=g[13];step=g[14];z+=fread(P,8,NV*12,f);z+=fread(C,8,NV*3,f);z+=fread(r0,4,NY*NA,f);z+=fread(nn,4,NY*NA*3,f);for(int i=0;i<NV;i++){im[i]=malloc(IW*IH);z+=fread(im[i],1,IW*IH,f);}fclose(f);cost=malloc(sizeof(float)*NY*NA*NR);
 pthread_t t[2];for(int i=0;i<2;i++)pthread_create(t+i,0,wk,0);for(int i=0;i<2;i++)pthread_join(t[i],0);
 // semi-global smoothing: 8 directions
 float(*S)[NA][NR]=calloc(NY,sizeof*S);int dd[8][2]={{1,0},{-1,0},{0,1},{0,-1},{1,1},{-1,-1},{1,-1},{-1,1}};float P1=.05,P2=.35;
 for(int d=0;d<8;d++){float(*L)[NA][NR]=malloc(sizeof(float)*NY*NA*NR);int sy=dd[d][0],sx=dd[d][1];for(int pass=0;pass<(sy==0?2:1);pass++)for(int i=0;i<NY;i++){int y=sy<0?NY-1-i:i;for(int j=0;j<NA;j++){int a=sx<0?NA-1-j:j;int py=y-sy,pa=(a-sx+NA)%NA;if(py<0||py>=NY||(sy==0&&pass==0&&j==0)){memcpy(L[y][a],cost[y][a],sizeof L[y][a]);continue;}float*q=L[py][pa],mn=1e9;for(int r=0;r<NR;r++)if(q[r]<mn)mn=q[r];int sh=(int)roundf((r0[y][a]-r0[py][pa])/step);for(int r=0;r<NR;r++){float b=mn+P2;for(int k=-2;k<=2;k++){int s=r+sh+k;if(s>=0&&s<NR){float t=q[s]+(k==0?0:abs(k)==1?P1:P1*2.5f);if(t<b)b=t;}}L[y][a][r]=cost[y][a][r]+b-mn;}}}for(int i=0;i<NY*NA*NR;i++)((float*)S)[i]+=((float*)L)[i];free(L);}
 float*o=malloc(4*NY*NA*2);for(int y=0;y<NY;y++)for(int a=0;a<NA;a++){int b=0;float*s=S[y][a];for(int r=1;r<NR;r++)if(s[r]<s[b])b=r;float e=0;if(b>0&&b<NR-1){float A=s[b-1],Q=s[b+1],M=s[b];e=.5f*(A-Q)/(A+Q-2*M+1e-6f);}o[(y*NA+a)*2]=r0[y][a]+(b+e-NR/2)*step;o[(y*NA+a)*2+1]=cost[y][a][b];}f=fopen(v[2],"wb");fwrite(o,4,NY*NA*2,f);fclose(f);return 0;}
