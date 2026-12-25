// long hair in the console's own arithmetic. every lock is a thread of 5 stiff pieces hanging from the head. in every step a point first flies on (speed, gravity), then its piece gets a new direction in
// closed form: where the point wants to go, how the piece above lies, how the hair grows out of the skull, added up and brought to the right length (after the direction step of Stable Cosserat Rods, SIGGRAPH 2025, without its twist).
// then every lock is painted as a band of dots: one step on a ramp of hair colours for the direction of the thread, plus a fixed pattern across the band
#include <string.h>
#include <stdlib.h>
#define NG 18
#define NN 5
#define NL 25
int X[NG][NN+1][3],O[NG][NN+1][3];               // places and last places, 1/32 dot, always even. x right, y down, z to the viewer
int SQ[4096],DRG[4096],MT[7][1024],F[6144],GRAV,LC[NG],RB[4],R2[4],BELOW; int bad; long hits[8];
static inline int sq(int u){u=(u+4096)>>1;if(u<0||u>4095){bad++;u=u<0?0:4095;}return SQ[u];}
static inline int fd(int u,int m){int a=(u+m+6144)>>1,b=(u-m+6144)>>1;if(a<0||b<0||a>6143||b>6143){bad++;a=a<0?0:a>6143?6143:a;b=b<0?0:b>6143?6143:b;}return F[a]-F[b];}
static inline int len(int t,int q){return q<4096?MT[t][q>>3]:MT[t][512+(q>>7)];}
static void push(int*p,const int*c,int s){int d[3];for(int k=0;k<3;k++){d[k]=p[k]-c[k];if(d[k]>=RB[s]||d[k]<-RB[s])return;}int q=sq(d[0])+sq(d[1])+sq(d[2]);if(q>=R2[s])return;hits[s]++;int m=len(4+s,q);for(int k=0;k<3;k++)p[k]=c[k]+fd(d[k],m);}
// pic: for every lock root, A1, A2 (9 numbers); sph: head, neck, two shoulders (12 numbers)
void step(const int*pic,const int*sph,int first){for(int g=0;g<NG;g++){const int*a=pic+9*g;int nx[NN+1][3],s[3]={0,0,0};for(int k=0;k<3;k++)nx[0][k]=a[k];
  for(int i=1;i<=NN;i++){int u[3];for(int k=0;k<3;k++){int v=X[g][i][k]-O[g][i][k];if(v>4094||v<-4096)bad++;u[k]=X[g][i][k]+DRG[(v+4096)>>1]+(k==1?GRAV:0)-nx[i-1][k]+(i==1?a[3+k]:((s[k]>>1)&~1)+(i==2?a[6+k]:0));}
   int m=len(LC[g],sq(u[0])+sq(u[1])+sq(u[2]));for(int k=0;k<3;k++)nx[i][k]=nx[i-1][k]+fd(u[k],m);
   push(nx[i],sph,0);if(nx[i][1]>=BELOW){push(nx[i],sph+3,1);push(nx[i],sph+6,2);push(nx[i],sph+9,2);}
   for(int k=0;k<3;k++)s[k]=nx[i][k]-nx[i-1][k];}
  for(int i=0;i<=NN;i++)for(int k=0;k<3;k++){O[g][i][k]=first?nx[i][k]:X[g][i][k];X[g][i][k]=nx[i][k];}}}
// ---- picture
int ga[NL],gb[NL],TB[2048],LM[2][1024],ZK[256],LOGT[1024],EXPT[1024],WD[NN][2][16],KA[25][128],KB[25][128],PT[2][4][20][20],NODE[8]; int CX=64*32,CY=1396+1024+7*32,ZH=31,XL=7*32,XR=121*32,ROOT=24,OFFS=20;
int BACK=0,skip[NL]; int px[NL][NN+1],py[NL][NN+1],pz[NL][NN+1],pl[NL][NN+1]; long cnt[8];
static unsigned char*im; static inline void dot(int y,int x,int v){if(y<0||y>=152){cnt[5]++;return;}if(x<0||x>=128){cnt[6]++;return;}im[y*128+x]=v;}      // rows 32..119 are seen
static void piece(int l,int i){int a=i,b=i+1,v=l&3;int dx=px[l][b]-px[l][a],dy=py[l][b]-py[l][a];int lie=abs(dx)>abs(dy);int M=lie?dx:dy,rev=0;if(M<0){a=i+1;b=i;dx=-dx;dy=-dy;M=-M;rev=1;}int S=lie?dy:dx;
 int e=M<2||S==0?0:EXPT[LOGT[abs(S)>>1]-LOGT[M>>1]+1023];int sl=S<0?-e:e;   // 1/256
 int m0=(lie?px[l][a]:py[l][a])>>5,m1=(lie?px[l][b]:py[l][b])>>5,n=m1-m0;if(lie)n>>=1;n+=1;if(n>24)bad++;int nA=(n+1)>>1,nB=n-nA;
 int wA=WD[i][rev][e>>5],wB=WD[i][1-rev][e>>5];int L0=pl[l][a],L1=pl[l][b];int u=lie?n:(n>>2)*2+((n&3)>2?2:n&3);int kA=KA[u][L1-L0+64],kB=KB[u][L1-L0+64];      // upright bands: the light moves on every second row
 int c=(lie?py[l][a]:px[l][a])*8-wA*128;if(lie)sl*=2;cnt[0]++;int p=m0,L=L0;
 for(int h=0;h<2;h++){int w=h?wB:wA,N=h?nB:nA,k=h?kB:kA;if(h)c+=(wA-wB)*128;for(int r=0;r<N;r++){cnt[1]++;cnt[2]+=lie?w:(w+1)/2;int e0=c>>8;for(int j=0;j<w;j++){int q=OFFS+L+PT[lie][v][w][j];if(lie){dot(e0+j,p,q);dot(e0+j,p+1,q);}else dot(p,e0+j,q);}p+=lie?2:1;c+=sl;if(lie||((N-r)&1))L+=k;}}}
void draw(unsigned char*out,const unsigned char*hd,int hx,int hy){im=out;
 for(int l=0;l<NL;l++)for(int i=0;i<=NN;i++){if(l<NG){int x=X[l][i][0]+CX;px[l][i]=x<XL?XL:x>XR?XR:x;py[l][i]=X[l][i][1]+CY;pz[l][i]=X[l][i][2];}else{int a=ga[l],b=gb[l];px[l][i]=(px[a][i]+px[b][i])>>1&~1;py[l][i]=(py[a][i]+py[b][i])>>1&~1;pz[l][i]=((pz[a][i]+pz[b][i])>>1&~1)-20;}}
 for(int l=0;l<NL;l++)skip[l]=l>=NG&&pz[l][2]<BACK;       // a lock in between is only needed in front
 for(int l=0;l<NL;l++)if(!skip[l])for(int i=0;i<=NN;i++){int a=i?i-1:0,b=i<NN?i+1:NN,sh=(i==0||i==NN);int tx=((px[l][b]-px[l][a])<<sh)+2048,ty=((py[l][b]-py[l][a])<<sh)+2048,tz=pz[l][b]-pz[l][a];if(tx<0||ty<0||tx>4095||ty>4095){bad++;tx=ty=2048;}int L=(LM[tz<0][TB[ty>>1]*32+TB[tx>>1]]+(i?0:ROOT))>>(i==0);int z=(pz[l][i]+2048)>>4;if(z<0||z>255)bad++;L+=ZK[z&255]+NODE[i];pl[l][i]=L<0?0:L>63?63:L;}
 static short head_[64],nxt[NL*NN];memset(head_,-1,sizeof head_);for(int l=0;l<NL;l++)if(!skip[l])for(int i=0;i<NN;i++){int b=(pz[l][i]+pz[l][i+1]+4096)>>7&63;nxt[l*NN+i]=head_[b];head_[b]=l*NN+i;}
 for(int b=0;b<64;b++){if(b==ZH)for(int y=0;y<88;y++)for(int x=0;x<128;x++){int c=hd[y*128+x];if(c)dot(y+hy+32,x+hx,c);}for(int p=head_[b];p>=0;p=nxt[p])piece(p/NN,p%NN);}}
