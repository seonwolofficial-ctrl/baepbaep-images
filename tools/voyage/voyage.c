// 우주 산책: 행성·고리·은하를 직접 계산한다. gcc -O3 -march=native -ffast-math -shared -fPIC voyage.c -o voyage_c.so -lm
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#define CL(v) ((v)<0?0:(v)>1?1:(v))
static inline float sst(float a,float b,float x){x=CL((x-a)/(b-a));return x*x*(3-2*x);}
static inline float hs(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;h^=h>>16;return (h&0xffffff)/16777215.f*2-1;}
static float n3(float x,float y,float z){int a=floorf(x),b=floorf(y),c=floorf(z);float u=x-a,v=y-b,w=z-c;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);w=w*w*w*(w*(w*6-15)+10);
  #define L(p,q,t) ((p)+((q)-(p))*(t))
  return L(L(L(hs(a,b,c),hs(a+1,b,c),u),L(hs(a,b+1,c),hs(a+1,b+1,c),u),v),L(L(hs(a,b,c+1),hs(a+1,b,c+1),u),L(hs(a,b+1,c+1),hs(a+1,b+1,c+1),u),v),w);}
static float fbm(float x,float y,float z,int o){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*n3(x,y,z);x=x*2.03f+7.1f;y=y*2.03f+3.7f;z=z*2.03f+1.3f;a*=.52f;}return s;}
static inline uint8_t U(float v){return v<0?0:v>255?255:(uint8_t)(v+.5f);}
#define DIR(i,j) float la=(.5f-(j+.5f)/h)*3.14159265f,lo=((i+.5f)/w-.5f)*6.2831853f,X=cosf(la)*cosf(lo),Y=cosf(la)*sinf(lo),Z=sinf(la);
// 지구: land=땅 마스크(0~255). 색은 위도와 습도로 만든다. 알파에 바다 반짝임
void tex_earth(uint8_t*o,int w,int h,const uint8_t*land,const uint8_t*coast,const uint8_t*dry_){
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){DIR(i,j);float al=fabsf(la)*57.2958f,n=fbm(X*5,Y*5,Z*5,6),m=fbm(X*2.1f+9,Y*2.1f,Z*2.1f,5),d=fbm(X*22,Y*22,Z*22,4);float L=land[j*w+i]/255.f,C=coast[j*w+i]/255.f;
    float r=10+16*C+4*n,g=36+50*C+8*n,b=92+58*C+10*n;                                    // 바다: 얕은 곳은 밝은 청록
    float dry=CL(sst(.22f,.72f,dry_[j*w+i]/255.f+.55f*m+.25f*n));
    float trop=1-sst(12,30,al);float lr=74-26*trop+92*dry+26*d,lg=100-14*trop+38*dry+24*d,lb=56-14*trop+42*dry+16*d;float cold=sst(46,68,al+8*n);lr+=(112-lr)*cold*.7f;lg+=(122-lg)*cold*.7f;lb+=(104-lb)*cold*.7f;
    float hi=sst(.12f,.42f,fbm(X*9+3,Y*9,Z*9,5))*.5f;lr+=(150-lr)*hi;lg+=(134-lg)*hi;lb+=(108-lb)*hi;
    r+=(lr-r)*L;g+=(lg-g)*L;b+=(lb-b)*L;float ice=sst(66,74,al+7*n)*(la>0?.35f+.65f*L:1);if(la<0)ice=sst(64,70,al+4*n);r+=(236-r)*ice;g+=(242-g)*ice;b+=(248-b)*ice;
    uint8_t*q=o+4*(j*w+i);q[0]=U(r);q[1]=U(g);q[2]=U(b);q[3]=U(255*(1-L)*(1-ice));}}
void tex_cloud(uint8_t*o,int w,int h){
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){DIR(i,j);float al=fabsf(la)*57.2958f;float a=fbm(X*1.7f,Y*1.7f,Z*1.7f+4,4),b=fbm(X*1.7f+8,Y*1.7f+2,Z*1.7f,4);
    float wv=.9f;float x=X+wv*a*.7f,y=Y+wv*b*.7f,z=Z+.35f*a;float c=fbm(x*3.2f,y*3.2f,z*6.4f,7),f=fbm(x*11,y*11,z*17,5);float bias=.10f*cosf(la*6.f)+.10f*sst(38,58,al)-.05f;
    float v=sst(.02f,.42f,c+.30f*f+bias);o[j*w+i]=U(255*powf(v,.9f));}}
typedef struct{float x,y,z,r,d;}Cr;
void tex_moon(uint8_t*o,int w,int h){
  int N=2600;Cr*c=malloc(N*sizeof(Cr));srand(7);for(int k=0;k<N;k++){float u=rand()/(float)RAND_MAX*2-1,t=rand()/(float)RAND_MAX*6.2831853f,s=sqrtf(1-u*u);float q=rand()/(float)RAND_MAX;c[k]=(Cr){s*cosf(t),s*sinf(t),u,.0065f*powf(q+.004f,-.52f),.5f+.5f*rand()/(float)RAND_MAX};if(c[k].r>.13f)c[k].r=.13f;}
  float*H=calloc(w*h,4),*A=calloc(w*h,4);
  for(int k=0;k<N;k++){float la=asinf(c[k].z),lo=atan2f(c[k].y,c[k].x);float R=c[k].r*2.6f;int j0=(.5f-(la+R)/3.14159265f)*h,j1=(.5f-(la-R)/3.14159265f)*h;float cl_=cosf(la);float dl=cl_>.1f?R/cl_:3.2f;if(dl>3.14f)dl=3.14f;int i0=((lo-dl)/6.2831853f+.5f)*w,i1=((lo+dl)/6.2831853f+.5f)*w;
    for(int j=j0<0?0:j0;j<=j1&&j<h;j++)for(int ii=i0;ii<=i1;ii++){int i=((ii%w)+w)%w;DIR(i,j);float dt=X*c[k].x+Y*c[k].y+Z*c[k].z;float d=acosf(dt>1?1:dt)/c[k].r;if(d>2.6f)continue;
      float hh=d<1?(-.62f+1.05f*d*d*d):.43f*expf(-(d-1)*3.2f);H[j*w+i]+=hh*c[k].r*c[k].d;A[j*w+i]+=(d<1?-.05f:.10f*expf(-(d-1)*2.0f))*(c[k].r>.03f);}}
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){DIR(i,j);float m=sst(.02f,.26f,fbm(X*1.5f+2,Y*1.5f+1,Z*1.5f,4)+.10f*fbm(X*7,Y*7,Z*7,4));float n=fbm(X*14,Y*14,Z*14,5);H[j*w+i]=H[j*w+i]*(1-.55f*m)+.006f*n;A[j*w+i]+=.68f-.24f*m+.10f*n;}
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){int jp=j<h-1?j+1:j,jm=j>0?j-1:j;float cs=fmaxf(.2f,cosf((.5f-(j+.5f)/h)*3.14159265f));float dx=(H[j*w+(i+1)%w]-H[j*w+(i+w-1)%w])*w/(12.566f*cs),dy=(H[jm*w+i]-H[jp*w+i])*h/6.283f;uint8_t*q=o+4*(j*w+i);q[0]=U(127+dx*62);q[1]=U(127+dy*62);q[2]=U(255*CL(A[j*w+i]));q[3]=255;}
  free(H);free(A);free(c);}
static void mix(float*c,const float*a,const float*b,float t){for(int k=0;k<3;k++)c[k]=a[k]+(b[k]-a[k])*t;}
void tex_jup(uint8_t*o,int w,int h){
  static const float P[9][3]={{118,104,96},{176,150,126},{226,212,190},{168,112,78},{238,226,206},{246,238,222},{176,108,70},{220,200,172},{128,112,104}};static const float Q[9]={-90,-58,-34,-19,-7,4,16,32,60};
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){DIR(i,j);float ld=la*57.2958f;float sx=X*3.2f,sy=Y*3.2f;float t1=fbm(sx*1.5f,sy*1.5f,Z*16,6),t2=fbm(sx*4+t1*1.7f,sy*4,Z*34+t1*2.2f,6);
    float dlo=lo-.55f,dla=ld+21;float e=sqrtf(dlo*dlo*57.3f*57.3f/(13*13.f)+dla*dla/(6.6f*6.6f));float sw=expf(-e*e*.8f);float ang=4.2f*sw;float ex=dlo*cosf(ang)-dla*.035f*sinf(ang),ey=dla*.035f*cosf(ang)+dlo*sinf(ang);t2+=sw*fbm(ex*14,ey*22,3,4)*1.2f;
    float l=ld+3.4f*t1+2.4f*t2+5.5f*sw*(dla>0?1:-1)*(1-CL(e));int k=0;while(k<7&&l>Q[k+1])k++;float c[3];mix(c,P[k],P[k+1],sst(.12f,.88f,CL((l-Q[k])/((k<8?Q[k+1]:90)-Q[k]))));
    float v=1+.26f*t2+.12f*n3(X*2,Y*2,Z*60);float red=sst(1.08f,.72f,e);static const float R[3]={196,92,58};mix(c,c,R,red*.85f);float ed=expf(-(e-1.12f)*(e-1.12f)*22)*.35f;for(int q=0;q<3;q++)c[q]+=(244-c[q])*ed;
    uint8_t*q=o+4*(j*w+i);q[0]=U(c[0]*v);q[1]=U(c[1]*v);q[2]=U(c[2]*v);q[3]=0;}}
void tex_sat(uint8_t*o,int w,int h){for(int j=0;j<h;j++)for(int i=0;i<w;i++){DIR(i,j);float t=fbm(X*3,Y*3,Z*22,5),b=.5f+.5f*sinf(Z*17+1.2f*t)*.6f+.25f*sinf(Z*41+t);float v=1+.05f*t;uint8_t*q=o+4*(j*w+i);q[0]=U((206+34*b)*v);q[1]=U((178+34*b)*v);q[2]=U((132+34*b)*v);q[3]=0;}}
static inline void samp(const uint8_t*t,int w,int h,int nc,float u,float v,float*c){u-=floorf(u);u=u*w-.5f;v=v*h-.5f;int i=floorf(u),j=floorf(v);float a=u-i,b=v-j;int i0=(i+w)%w,i1=(i+1)%w,j0=j<0?0:j,j1=j+1>h-1?h-1:j+1;for(int k=0;k<nc;k++)c[k]=(t[nc*(j0*w+i0)+k]*(1-a)+t[nc*(j0*w+i1)+k]*a)*(1-b)+(t[nc*(j1*w+i0)+k]*(1-a)+t[nc*(j1*w+i1)+k]*a)*b;}
// 구 하나. kind 0 지구 1 달 2 목성 3 토성. M=화면→행성 회전(3x3), Lg=빛 방향(화면 좌표, z는 보는 쪽)
void sphere(float*im,int W,int H,int kind,float cx,float cy,float r,const float*M,const float*Lg,const uint8_t*tx,int w,int h,const uint8_t*cl,int cw,int ch,float clo,float gain,float amb,const float*ring){
  float ex=kind==0?r*.16f+8:3;int y0=fmaxf(0,cy-r-ex),y1=fminf(H-1,cy+r+ex);
  #pragma GCC ivdep
  for(int y=y0;y<=y1;y++)for(int x=(int)fmaxf(0,cx-r-ex);x<=(int)fminf(W-1,cx+r+ex);x++){float dx=(x-cx)/r,dy=(cy-y)/r,d2=dx*dx+dy*dy,d=sqrtf(d2);float*q=im+3*(y*W+x);
    if(kind==0&&d>1-1.5f/r){float o=(d-1)*r;float n=(dx*Lg[0]+dy*Lg[1])/d;float s=sst(-.55f,.65f,n);if(o>0){float a=(expf(-o/(r*.0075f))*.95f+expf(-o/(r*.030f))*.42f)*s*gain;q[0]+=78*a;q[1]+=146*a;q[2]+=235*a;}}
    float cov=CL((1-d)*r+.5f);if(cov<=0)continue;float dd=fminf(d2,.9999f);float dz=sqrtf(1-dd);float n=dx*Lg[0]+dy*Lg[1]+dz*Lg[2];
    float X=M[0]*dx+M[1]*dy+M[2]*dz,Y=M[3]*dx+M[4]*dy+M[5]*dz,Z=M[6]*dx+M[7]*dy+M[8]*dz;float u=atan2f(Y,X)/6.2831853f+.5f,v=.5f-asinf(Z<-1?-1:Z>1?1:Z)/3.14159265f;float c[4];samp(tx,w,h,4,u,v,c);float R,G,B;
    if(kind==1){float hx=(c[0]-127)/62,hy=(c[1]-127)/62;   // 울퉁불퉁: 동쪽·북쪽 기울기를 화면 방향으로
        float s=sqrtf(X*X+Y*Y)+1e-4f;float ex_=-Y/s,ey_=X/s;float nx=-Z*X/s,ny=-Z*Y/s,nz=s;float gx=ex_*hx+nx*hy,gy=ey_*hx+ny*hy,gz=nz*hy;float px=M[0]*gx+M[3]*gy+M[6]*gz,py=M[1]*gx+M[4]*gy+M[7]*gz,pz=M[2]*gx+M[5]*gy+M[8]*gz;
        float qx=dx-px,qy=dy-py,qz=dz-pz,l=1/sqrtf(qx*qx+qy*qy+qz*qz);float nn=(qx*Lg[0]+qy*Lg[1]+qz*Lg[2])*l;float li=CL(nn)*sst(-.02f,.10f,n)+amb;float a=c[2]*li*1.12f;R=a*.97f;G=a*.975f;B=a*1.02f;}
    else{float li=sst(-.12f,1.f,n)*1.10f+amb;R=c[0];G=c[1];B=c[2];
      if(kind==0){float k[1],k2[1];samp(cl,cw,ch,1,u+clo,v,k);samp(cl,cw,ch,1,u+clo-.0016f,v-.0012f,k2);float a=k[0]/255.f,sh=1-.42f*k2[0]/255.f*(1-a);
          float hx=Lg[0],hy=Lg[1],hz=Lg[2]+1,hl=1/sqrtf(hx*hx+hy*hy+hz*hz);float sp=powf(CL((dx*hx+dy*hy+dz*hz)*hl),42)*c[3]/255.f;R=R*sh+120*sp;G=G*sh+140*sp;B=B*sh+150*sp;R+=(246-R)*a;G+=(249-G)*a;B+=(254-B)*a;
          float f=powf(1-dz,2.6f);R=R*li;G=G*li;B=B*li;float s=sst(-.35f,.6f,n)*f*1.05f;R+=(120-R)*s*.75f;G+=(178-G)*s*.8f;B+=(248-B)*s*.85f;}
      else{float lb=.52f+.48f*powf(dz,.55f);R*=li*lb;G*=li*lb;B*=li*lb;
        if(ring){float t=ring[0];/*고리 그림자*/float zz=dy*ring[2]+dz*ring[3];float ly=Lg[1]*ring[2]+Lg[2]*ring[3];if(fabsf(ly)>1e-3f){float s=-zz/ly;if(s>0){float a=dx+s*Lg[0],b=dy+s*Lg[1],e=dz+s*Lg[2];float rr=sqrtf(a*a+b*b+e*e);float k=sst(1.24f,1.3f,rr)*(1-sst(2.2f,2.27f,rr))*(1-.8f*sst(1.94f,1.96f,rr)*(1-sst(2.02f,2.04f,rr)));float z_=1-.62f*k*t;R*=z_;G*=z_;B*=z_;}}}}}
    q[0]+=(R*gain-q[0])*cov;q[1]+=(G*gain-q[1])*cov;q[2]+=(B*gain-q[2])*cov;}}
static float rdens(float r,float*w){float a=sst(1.235f,1.26f,r)*(1-sst(2.262f,2.275f,r));if(a<=0)return 0;float n=.5f+.5f*n3(r*46,1.5f,2.5f),m=.5f+.5f*n3(r*150,7.5f,2.5f),l=.5f+.5f*n3(r*15,3.3f,9.1f);float c=.20f+.10f*n;/*C*/float b=.80f+.22f*l*n-.10f*m;/*B*/float A=.60f+.12f*n-.08f*m;
  float v=c+(b-c)*sst(1.50f,1.545f,r);v+=(.05f-v)*sst(1.945f,1.955f,r);v+=(A-v)*sst(2.02f,2.03f,r);v*=1-.85f*expf(-powf((r-2.215f)/.006f,2));*w=.80f+.24f*n;return a*CL(v);}
// 고리: part -1 뒤쪽 절반, 1 앞쪽 절반. (cx,cy,r) 토성, tl 화면 기울기, sB=눌린 정도(sin)
void ring(float*im,int W,int H,float cx,float cy,float r,float tl,float sB,const float*Lg,float gain,int part){
  float ct=cosf(tl),st=sinf(tl),R=r*2.3f,cB=sqrtf(1-sB*sB);
  for(int y=(int)fmaxf(0,cy-R);y<=(int)fminf(H-1,cy+R);y++)for(int x=(int)fmaxf(0,cx-R);x<=(int)fminf(W-1,cx+R);x++){float a=0,wt=0;float px=(x-cx),py=(cy-y);float u=(px*ct+py*st)/r,v0=(-px*st+py*ct)/r,v=v0/sB;if(part*v0>0)continue;float rr=sqrtf(u*u+v*v);if(rr<1.2f||rr>2.3f)continue;
      float w=0,w2;a=rdens(rr,&w);if(a<=0)continue;float zz=v0*cB/sB;/*평면 위 점의 깊이(앞이 +)*/float X=px/r,Y=py/r,Z=-zz;float t=X*Lg[0]+Y*Lg[1]+Z*Lg[2];float e=X*X+Y*Y+Z*Z-t*t;float sh=t<0?1-.93f*(1-sst(.93f,1.03f,sqrtf(fmaxf(e,0)))):1;
      float*q=im+3*(y*W+x);float k=gain*w*sh;q[0]+=(232*k-q[0])*a;q[1]+=(210*k-q[1])*a;q[2]+=(172*k-q[2])*a;(void)w2;(void)wt;}}
// 은하: 별 n개를 나선팔에 뿌린다(위에서 본 그림, float RGB)
static uint32_t S_=1;static float rn(){S_^=S_<<13;S_^=S_>>17;S_^=S_<<5;return (S_>>8)/16777216.f;}
static float gs(){float a=sqrtf(-2*logf(rn()+1e-9f));return a*cosf(6.2831853f*rn());}
void galaxy(float*o,int N,int n,int arms,float pitch,uint32_t seed,float bar){S_=seed;float c=N/2.f,R=N*.47f;
  for(int k=0;k<n;k++){float t=rn();float r,x,y,cr,cg,cb,b;
    if(t<.13f){r=fabsf(gs())*.075f*R+fabsf(gs())*.03f*R;float a=6.2831853f*rn();x=r*cosf(a)*(1+bar);y=r*sinf(a);float q=.5f;x=x;cr=1.f;cg=.80f;cb=.54f;b=.80f;(void)q;}
    else{r=R*(-.33f)*logf(1-rn()*.955f);if(r<.05f*R||r>R)continue;float a0=logf(r/(.055f*R))/tanf(pitch);int arm=rn()*arms;float inarm=t<.72f;float w=inarm?(.20f+.05f*r/R):3.f;float dv=gs()*w;float a=a0+6.2831853f*arm/arms+dv;float jx=gs()*.011f*R,jy=gs()*.011f*R;x=r*cosf(a)+jx;y=r*sinf(a)+jy;
      float g=n3(x*.012f*2200/N,y*.012f*2200/N,3.3f+seed)+.6f*n3(x*.04f*2200/N,y*.04f*2200/N,8.1f);if(inarm&&rn()>.62f+.75f*g)continue;float f=r/R;if(inarm){cr=.46f+.40f*(1-f)*(1-f);cg=.64f+.12f*(1-f);cb=1.f;b=.72f;if(rn()<.045f&&f>.14f){cr=1;cg=.40f;cb=.62f;b=1.25f;}}else{cr=.92f;cg=.80f;cb=.72f;b=.34f;}}
    int i=c+x,j=c+y;if(i<0||j<0||i>=N||j>=N)continue;float*q=o+3*(j*N+i);q[0]+=cr*b;q[1]+=cg*b;q[2]+=cb*b;}}
// 먼지 띠: 팔 안쪽을 따라 어둡게
void dust(float*o,int N,int arms,float pitch,uint32_t seed){float c=N/2.f,R=N*.47f;for(int j=0;j<N;j++)for(int i=0;i<N;i++){float x=i-c,y=j-c,r=sqrtf(x*x+y*y);if(r<.06f*R||r>R)continue;float a=atan2f(y,x)-logf(r/(.055f*R))/tanf(pitch)+.24f;float q=a*arms/6.2831853f;q-=floorf(q+.5f);q*=6.2831853f/arms;float s=2200.f/N;float n=fbm(x*.009f*s,y*.009f*s,4+seed,5),m=fbm(x*.030f*s,y*.030f*s,9,4);float w=.12f+.05f*n;float d=expf(-(q+.22f*n)*(q+.22f*n)/(w*w))*CL(.72f+1.1f*m)*sst(.06f,.13f,r/R)*(1-.75f*r/R);float k=1-.80f*d;o[3*(j*N+i)]*=1-.66f*d;o[3*(j*N+i)+1]*=k;o[3*(j*N+i)+2]*=1-.88f*d;}}
// 마무리: float RGB + 새(BGRA 곱해진 알파) + 입자 → uint8
void finish(uint8_t*out,const float*im,const uint8_t*b,const float*noise,int W,int H,int sh,float fade){for(int y=0;y<H;y++){const float*N=noise+((y*W+sh)%(W*H-W));for(int x=0;x<W;x++){int k=y*W+x;float a=1-b[4*k+3]/255.f;for(int c=0;c<3;c++){float v=im[3*k+c];v=v>238?238+17*(1-expf(-(v-238)/17)):v;out[3*k+c]=U((v*a+b[4*k+2-c])*fade+N[x]-.5f);}}}}
