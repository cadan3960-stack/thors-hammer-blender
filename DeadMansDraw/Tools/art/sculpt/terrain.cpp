// Ray-marched landscapes that tile horizontally: mesas, canyon walls, snowy ranges, dunes. Output is a shade value plus masks;
// colour is applied in terrain.py so that every band keeps a tight palette.
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <vector>
using std::min;using std::max;
static inline uint32_t hh(int x,int y,int s){uint32_t h=x*374761393u+y*668265263u+s*2246822519u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}static inline float rn(int x,int y,int s){return(hh(x,y,s)&0xffffff)/16777215.f;}
static inline float cl(float v,float a=0,float b=1){return v<a?a:v>b?b:v;}static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}static inline float mx(float a,float b,float t){return a+(b-a)*t;}
// value noise periodic in x with the given period (in cells)
static float vn(float x,float y,int per,int s){int X=(int)floorf(x),Y=(int)floorf(y);float fx=x-X,fy=y-Y;fx=fx*fx*fx*(fx*(fx*6-15)+10);fy=fy*fy*fy*(fy*(fy*6-15)+10);auto w=[&](int i){i%=per;return i<0?i+per:i;};return mx(mx(rn(w(X),Y,s),rn(w(X+1),Y,s),fx),mx(rn(w(X),Y+1,s),rn(w(X+1),Y+1,s),fx),fy);}
static float fb(float x,float y,int per,int s,int o,float g=.5f){float v=0,a=1,n=0;for(int i=0;i<o;i++){v+=a*vn(x,y,per,s+i*17);n+=a;a*=g;x*=2;y*=2;per*=2;}return v/n;}
static float rg(float x,float y,int per,int s,int o){float v=0,a=1,n=0,pr=1;for(int i=0;i<o;i++){float q=1-fabsf(2*vn(x,y,per,s+i*17)-1);q*=q;v+=a*q*pr;n+=a;pr=cl(q*1.6f);a*=.52f;x*=2;y*=2;per*=2;}return v/n;}
struct T{int kind,W,seed;float h,cover,step,rough,zfar,zs;};
static float height0(const T&t,float x,float z);
// land fades in behind the near edge, so no cliff is ever cut by the picture plane
static inline float height(const T&t,float x,float z){float f=ss(0,t.kind==1?150.f:46.f+26*vn(x/t.W*24,1.5f,24,t.seed+77),z-t.zs);return height0(t,x,z)*f;}
static float height0(const T&t,float x,float z){float W=t.W;int s=t.seed;
 if(t.kind==0){ // buttes and mesas: thresholded noise -> terraces with talus
  int p=max(1,(int)(W/ (t.step*110)));float u=x/W*p;float v=z/(t.step*110);float n=fb(u,v,p,s,4,.42f);float wr=(fb(x/W*64,z/16,64,s+5,3)-.5f)*.05f*t.rough+(fb(x/W*160,z/6.4f,160,s+7,2)-.5f)*.030f*t.rough;n+=wr;float e=n-(1-t.cover);float tal=ss(-.15f,.02f,e);float cliff=ss(.0f,.022f,e);float cl2=ss(.055f,.075f,e);float cl3=ss(.13f,.15f,e);float hv=rn((int)floorf(u+.5f),(int)floorf(v+.5f),s+3);(void)hv;float y=tal*tal*.30f+cliff*.34f+cl2*.22f+cl3*.14f;y*=.72f+.28f*fb(u*.7f+3,v*.7f,max(1,p),s+9,2)*1.6f;y+=.012f*fb(x/W*96,z/12,96,s+2,3);return y*t.h;}
 if(t.kind==1){ // alpine range
  int p=max(1,(int)(W/260));float r=rg(x/W*p,z/260,p,s,7);float b=fb(x/W*p,z/260,p,s+40,3);return t.h*(r*.95f*(.45f+.75f*b)+.05f*fb(x/W*128,z/10,128,s+3,3));}
 if(t.kind==2){ // badlands and dunes: low rolling ground with outcrops
  int p=max(1,(int)(W/170));float n=fb(x/W*p,z/170,p,s,5);float o=ss(.56f,.62f,n+(fb(x/W*80,z/14,80,s+4,2)-.5f)*.08f);return t.h*(n*.62f+o*.38f);}
 return 0;}
extern "C" void land(int kind,int W,int H,int seed,const float*q,float*val,float*dep,float*hgt,float*slope){
 // q: 0 height 1 cover 2 step 3 rough 4 zfar 5 camera height 6 horizon px (from the bottom) 7 focal scale 8..10 light 11 near z 12 strata 13 units per px
 T t{kind,W,seed,q[0],q[1],q[2],q[3],q[4],q[11]};float ch=q[5],hz=q[6],upp=q[13];float L[3]={q[8],q[9],q[10]};float l=sqrtf(L[0]*L[0]+L[1]*L[1]+L[2]*L[2]);for(float&v:L)v/=l;
 #pragma omp parallel for schedule(dynamic,8)
 for(int i=0;i<W;i++){float x=i+.5f;float best=-1e9f;int y=H-1;float zs=q[11];float dz=1.1f;
  // orthographic in x, perspective only in y: layers must tile, so columns march straight into the scene
  for(float z=zs;z<t.zfar&&y>=0;z+=dz){float hv=height(t,x,z);float sc=q[7]/(q[7]+z);float py=(hv-ch)*sc*upp+hz;dz=.55f+z*.0016f;if(py<=best)continue;int y1=H-1-(int)floorf(py);if(y1<=y){float pz=z-dz,ph=height(t,x,pz);const float e=.9f;float hx=(height(t,x+e,z)-height(t,x-e,z))/(2*e),hzd=(height(t,x,z+e)-height(t,x,z-e))/(2*e);
    for(;y>=max(y1,0);y--){float Y=H-1-y+.5f;float wy=(Y-hz)/(sc*upp)+ch;float wh=min(wy,hv);
     float nx=-hx,ny=1,nz=hzd;float ln=sqrtf(nx*nx+ny*ny+nz*nz);nx/=ln;ny/=ln;nz/=ln;float st=1-ny;
     // vertical faces: break them up with strata and flutes in wall space
     float wx=x+9*(fb(x/W*34,wh*.03f,34,seed+23,3)-.5f);float fl=fb(wx/W*210,wh*.030f+3.3f,210,seed+21,4,.55f)-.5f;float ph=wh*q[12]+(fb(x/W*26,wh*.02f+z*.01f,26,seed+8,3)-.5f)*5.5f;float sr=(sinf(ph)+.6f*sinf(ph*2.7f+1.3f))*(.35f+.9f*vn(x/W*48,wh*.05f,48,seed+12));float wallm=ss(.25f,.6f,st);
     nx+=wallm*fl*1.5f;ny+=wallm*sr*.20f;float d=max(0.f,(nx*L[0]+ny*L[1]+nz*L[2])/sqrtf(nx*nx+ny*ny+nz*nz));
     float sh=1;float tt=2;for(int k=0;k<34;k++){float sx=x+L[0]*tt,sz=z-L[2]*tt,sy=wh+1.2f+L[1]*tt;float hb=height(t,sx,sz);if(hb>sy){sh=0;break;}sh=min(sh,.25f+(sy-hb)/(tt*.10f+1e-3f)*.2f);if(sy>t.h*1.3f)break;tt*=1.18f;tt+=.8f;}sh=cl(sh);
     float ao=1;{float s2=0;for(int k=0;k<6;k++){float a=k*1.0472f;float r=7;s2+=max(0.f,height(t,x+cosf(a)*r,z+sinf(a)*r)-wh);}ao=cl(1-s2/(6*t.h*.16f+4)*.7f,.25f,1);}
     float v=.20f+.26f*ao*(.6f+.4f*ny)+d*sh*.56f*(.6f+.4f*ao)+wallm*(sr*.045f+fl*.13f)+(vn(x*.9f,wh*.9f+z*.7f,1<<20,seed+30)-.5f)*.05f+wallm*(1-sh)*(fl*.34f+(fb(x/W*96,wh*.07f,96,seed+31,3)-.5f)*.16f);
     size_t o=(size_t)y*W+i;val[o]=v;dep[o]=z;hgt[o]=wh/t.h;slope[o]=st;}
   (void)ph;(void)pz;}best=py;}
 }}
