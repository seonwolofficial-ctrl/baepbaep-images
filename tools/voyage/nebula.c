// 은하 속 풍경: 별이 태어나는 구름(기둥), 별이 잠드는 고리 성운. 입체로 계산해 그 사이를 날아간다
// gcc -O3 -march=native -ffast-math -shared -fPIC nebula.c -o nebula.so -lm
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#define N 128
#define CL(v) ((v)<0?0:(v)>1?1:(v))
static float V[N*N*N];
static inline float ss(float a,float b,float x){x=CL((x-a)/(b-a));return x*x*(3-2*x);}
static inline float hh(int x,int y,int z,int p,int s){x=((x%p)+p)%p;y=((y%p)+p)%p;z=((z%p)+p)%p;uint32_t h=x*374761393u+y*668265263u+z*2147483647u+s*1013904223u;h=(h^(h>>13))*1274126177u;h^=h>>16;return (h&0xffffff)/16777215.f*2-1;}
static float n3(float x,float y,float z,int p,int s){int a=floorf(x),b=floorf(y),c=floorf(z);float u=x-a,v=y-b,w=z-c;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);w=w*w*w*(w*(w*6-15)+10);
#define L(p,q,t) ((p)+((q)-(p))*(t))
#define K(i,j,k) hh(a+i,b+j,c+k,p,s)
  return L(L(L(K(0,0,0),K(1,0,0),u),L(K(0,1,0),K(1,1,0),u),v),L(L(K(0,0,1),K(1,0,1),u),L(K(0,1,1),K(1,1,1),u),v),w);}
void init(int seed){for(int k=0;k<N;k++)for(int j=0;j<N;j++)for(int i=0;i<N;i++){float s=0,a=.55f;int p=4;for(int o=0;o<5;o++){float f=p/(float)N;s+=a*n3(i*f,j*f,k*f,p,seed+o);a*=.55f;p*=2;}V[(k*N+j)*N+i]=s;}}
static inline float vol(float x,float y,float z){x*=N/4.f;y*=N/4.f;z*=N/4.f;float fx=floorf(x),fy=floorf(y),fz=floorf(z);int i=(int)fx&(N-1),j=(int)fy&(N-1),k=(int)fz&(N-1),i1=(i+1)&(N-1),j1=(j+1)&(N-1),k1=(k+1)&(N-1);x-=fx;y-=fy;z-=fz;
  const float*A=V+(k*N+j)*N,*B=V+(k*N+j1)*N,*C=V+(k1*N+j)*N,*D=V+(k1*N+j1)*N;return L(L(L(A[i],A[i1],x),L(B[i],B[i1],x),y),L(L(C[i],C[i1],x),L(D[i],D[i1],x),y),z);}
// 구름의 큰 모양: 아래에서 솟은 기둥 + 양옆 벽. 날아가는 길은 비워 둔다
static inline float big(float x,float y,float z,float zend){
  float w=vol(x*.55f+3,y*.55f,z*.55f)*.5f;float px=x+w*.55f,pz=z+w*.5f;
  float wall=.55f*(fabsf(x)-1.55f)-.10f*y;                       // 양옆
  float fl=-(y+1.42f)*.62f;                                      // 바닥
  float b=fmaxf(wall,fl);
  static const float P[7][4]={{-1.15f,3.1f,.36f,1.05f},{1.25f,4.5f,.42f,1.35f},{-1.0f,6.2f,.50f,1.75f},{.95f,7.6f,.34f,.75f},{-1.7f,8.4f,.55f,1.6f},{1.75f,9.6f,.5f,1.4f},{-.75f,10.6f,.30f,.35f}};
  for(int k=0;k<7;k++){float dx=px-P[k][0]-.22f*sinf(y*1.3f+k),dz=pz-P[k][1];float r=P[k][2]*(1+.35f*CL((P[k][3]-1.f-y)*.5f));float d=1-sqrtf(dx*dx+dz*dz)/r;float top=(P[k][3]-y)*1.7f;d=fminf(d,top)*.85f;if(d>b)b=d;}
  b-=.9f*ss(zend-2.6f,zend,z);
  return b;}
static inline float dens(float x,float y,float z,int o,float zend){
  float b=big(x,y,z,zend);if(b<-.80f)return 0;
  float n=vol(x*.8f,y*.52f,z*.8f)*.95f;if(o>0)n+=vol(x*2.3f+1.3f,y*1.7f,z*2.3f)*.42f;if(o>1)n+=vol(x*6.7f,y*5.6f,z*6.7f+2)*.20f;
  return CL((b+n-.02f)*2.6f);}
// 고리 성운: 양끝이 뚫린 통. 안은 청록, 밖으로 갈수록 금빛과 분홍
static inline void ringn(float x,float y,float z,float R,float*e,float*a){
  float r=sqrtf(x*x+y*y)/R,zz=z/(R*1.25f);if(r>2.1f||fabsf(zz)>1.3f){*a=0;e[0]=e[1]=e[2]=0;return;}
  float th=vol(x*.9f/R+5,y*.9f/R,z*.6f/R),f=vol(x*2.6f/R,y*2.6f/R,z*1.3f/R+3),g=vol(x*7.f/R,y*7.f/R,z*3.f/R);float rr=r*(1+.10f*th+.06f*f)/(1-.22f*zz*zz);
  float ang=atan2f(y,x),sp_=vol(ang*1.9099f*2,rr*.25f+.3f,zz*.3f)+.6f*vol(ang*1.9099f*11,rr*.5f,1.7f);      // 바깥으로 뻗은 가는 결
  float knot=CL(1.9f*vol(ang*1.9099f*7,2.2f,zz*.8f)-.12f)*ss(.86f,1.02f,rr);float fil=(1-.55f*knot)*CL(.50f+1.5f*f+1.3f*g+.35f*th);float w=expf(-zz*zz*2.4f);
  float m=expf(-powf((rr-.98f)/.13f,2)),o=expf(-powf((rr-1.28f)/.22f,2)),in=ss(1.02f,.30f,rr),hal=expf(-powf((rr-1.55f)/.26f,2))*CL(.30f+1.0f*sp_);
  float A=m*(.18f+1.0f*fil),B=o*(.12f+1.1f*fil*fil+.35f*CL(sp_)),Cc=in*(.05f+.13f*CL(.45f+1.3f*f+.7f*g));
  float q=expf(-powf((rr-1.10f)/.10f,2))*(.15f+fil);
  e[0]=w*(A*.10f+B*.98f+Cc*.05f+q*.95f+hal*.20f);e[1]=w*(A*.62f+B*.20f+Cc*.55f+q*.50f+hal*.035f);e[2]=w*(A*.60f+B*.24f+Cc*1.15f+q*.10f+hal*.055f);*a=w*(.30f*B+.2f*A);}
// out: 빛 3 + 투과율 1
void render(float*out,int w,int h,float cx,float cy,float cz,float yaw,float pit,float roll,float foc,int fr,float zend,float rz,float R,float gk,float rk){
  float sy=sinf(yaw),cY=cosf(yaw),sp=sinf(pit),cp=cosf(pit),sr=sinf(roll),cr=cosf(roll);
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){
    float u=(i+.5f-w*.5f)/(h*.5f),v=-(j+.5f-h*.5f)/(h*.5f);float a=u*cr-v*sr,b=u*sr+v*cr;float dx=a,dy=b*cp-foc*sp*0+foc*sp,dz=foc*cp-b*sp;float x_=dx*cY+dz*sy,z_=-dx*sy+dz*cY;dx=x_;dz=z_;float il=1/sqrtf(dx*dx+dy*dy+dz*dz);dx*=il;dy*=il;dz*=il;
    float T=1,c[3]={0,0,0};uint32_t hs=(i*1664525u+j*1013904223u+fr*69069u);hs=(hs^(hs>>15))*2246822519u;hs^=hs>>13;float jt=(hs&0xffff)/65536.f;
    float s=.22f,ds;
    float pv=-9;
    for(int k=0;k<120&&T>.015f;k++){ds=(pv<-1.0f?.085f:.030f)+s*(pv<-1.0f?.034f:.017f);if(gk<=0)ds=.04f+s*.02f;float d=s+ds*jt;s+=ds;if(s>13)break;float x=cx+dx*d,y=cy+dy*d,z=cz+dz*d;pv=gk>0?big(x,y,z,zend):-9;
      if(gk>0&&z<zend){float nf=ss(.25f,1.1f,d),rho=pv<-.80f?0:dens(x,y,z,2,zend)*nf;
        // 빛나는 어린 별 무리: 앞쪽 위
        float lx=.15f-x,ly=1.35f-y,lz=7.2f-z;float ld=sqrtf(lx*lx+ly*ly+lz*lz);
        float haze=.0125f*expf(-ld*.26f)*(1+.9f*vol(x*.5f,y*.5f,z*.5f+1));      // 옅은 바탕 빛
        float g=ds*T*gk;float hz=expf(-ld*.55f);c[0]+=g*haze*(1.1f+2.2f*hz);c[1]+=g*haze*(2.2f+5.5f*hz);c[2]+=g*haze*(5.8f+4.2f*hz);
        if(rho>.004f){float il2=1/(ld+1e-4f),q=0,st=.07f;for(int m=0;m<4;m++){q+=dens(x+lx*il2*st,y+ly*il2*st,z+lz*il2*st,m<2,zend)*(m==0?.07f:st*.5f);st*=1.95f;}
          float li=expf(-q*9.5f),li2=expf(-q*2.6f);float fall=4.6f*expf(-ld*.58f)+.05f;fall=fall/(1+.62f*fall);
          float rim=li*fall,am=li2*fall;
          float cool=ss(.35f,1.9f,y+.7f);                          // 위쪽은 별빛에 푸르게 바랜다
          float r0=2.10f-1.45f*cool,r1=.70f+.20f*cool,r2=.44f+1.12f*cool;   // 아래: 수소가 붉게 빛남, 위: 먼지가 푸른 별빛을 흩뿌림
          float e0=rim*r0+am*.30f+.007f,e1=rim*r1+am*.075f+.006f,e2=rim*r2+am*.085f+.020f;
          float al=1-expf(-rho*ds*8.5f);al*=gk;c[0]+=T*al*e0;c[1]+=T*al*e1;c[2]+=T*al*e2;T*=1-al;}}
      if(rk>0&&fabsf(z-rz)<R*1.8f){float e[3],al;ringn(x,y,z-rz,R,e,&al);float nf=ss(.1f,.9f,d);float g=ds*T*rk*nf*1.25f/R;c[0]+=g*e[0];c[1]+=g*e[1];c[2]+=g*e[2];T*=1-CL(al*ds*.55f*rk*nf);}
    }
    float*o=out+4*(j*w+i);o[0]=c[0];o[1]=c[1];o[2]=c[2];o[3]=T;}}
