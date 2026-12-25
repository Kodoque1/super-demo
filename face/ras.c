#include <math.h>
// z-buffer: nearest = largest z. id and two weights per dot
void ras(const float*v,const int*t,int nt,int W,int H,float*zb,int*id,float*bc){
 for(int i=0;i<W*H;i++){zb[i]=-1e9f;id[i]=-1;}
 for(int k=0;k<nt;k++){const float*a=v+3*t[3*k],*b=v+3*t[3*k+1],*c=v+3*t[3*k+2]; float d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if(fabsf(d)<1e-12f)continue; d=1/d;
  float x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]));
  int X0=x0<0?0:(int)x0,X1=x1>W-1?W-1:(int)ceilf(x1),Y0=y0<0?0:(int)y0,Y1=y1>H-1?H-1:(int)ceilf(y1);
  for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){float px=x+.5f,py=y+.5f; float u=((px-a[0])*(c[1]-a[1])-(py-a[1])*(c[0]-a[0]))*d,w=((b[0]-a[0])*(py-a[1])-(b[1]-a[1])*(px-a[0]))*d; if(u<0||w<0||u+w>1)continue; float z=a[2]+u*(b[2]-a[2])+w*(c[2]-a[2]); int i=y*W+x; if(z>zb[i]){zb[i]=z;id[i]=k;bc[2*i]=u;bc[2*i+1]=w;}}}
}
