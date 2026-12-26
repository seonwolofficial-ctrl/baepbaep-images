// 은하 원반을 원근으로 본다. gcc -O3 -march=native -ffast-math -shared -fPIC galview.c -o galview.so -lm
#include <math.h>
#include <stdint.h>
static inline float ss_(float e){e=(e-3.0f)/2.0f;e=e<0?0:e>1?1:e;return e*e*(3-2*e);}
static inline void bl(const uint8_t*a,int n,float u,float v,float*o){u=u*n-.5f;v=v*n-.5f;int i=floorf(u),j=floorf(v);if(i<0||j<0||i>=n-1||j>=n-1){o[0]=o[1]=o[2]=0;return;}u-=i;v-=j;const uint8_t*p=a+3*(j*n+i),*q=p+3*n;for(int c=0;c<3;c++){float x=p[c]+(p[c+3]-p[c])*u,y=q[c]+(q[c+3]-q[c])*u;o[c]=x+(y-x)*v;}}
// A: 카메라 자리3, 오른쪽3, 위3, 앞3, 초점, 화면 가운데 x, y
void view(float*im,int W,int H,const float*A,const uint8_t**M,const int*S,int nm,float k){const float*C=A,*R=A+3,*U=A+6,*F=A+9;float f=A[12];
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float a=(x+.5f-A[13])/f,b=-(y+.5f-A[14])/f;float dx=F[0]+a*R[0]+b*U[0],dy=F[1]+a*R[1]+b*U[1],dz=F[2]+a*R[2]+b*U[2];if(dz>-1e-4f)continue;float t=-C[2]/dz,u=C[0]+t*dx,v=C[1]+t*dy;if(u*u+v*v>1.1f)continue;
    // 화면 1px이 덮는 원반 위 크기(긴 쪽은 여러 번 읽어 평균)
    float ux=t*(R[0]-dx*R[2]/dz)/f,vx=t*(R[1]-dy*R[2]/dz)/f,uy=-t*(U[0]-dx*U[2]/dz)/f,vy=-t*(U[1]-dy*U[2]/dz)/f;float l1=sqrtf(ux*ux+vx*vx),l2=sqrtf(uy*uy+vy*vy);float mn=fminf(l1,l2),mx=fmaxf(l1,l2);float ax=l1>l2?ux:uy,ay=l1>l2?vx:vy;int n=(int)ceilf(mx/(mn+1e-9f));n=n<1?1:n>6?6:n;mn=fmaxf(mn,mx/n);
    float lv=log2f(fmaxf(1.f,mn*.47f*S[0]*1.05f));int L=(int)lv;float w=lv-L;if(L>nm-2){L=nm-2;w=1;}float s[3]={0,0,0},p[3],q[3];
    for(int i=0;i<n;i++){float e=(i+.5f)/n-.5f;float uu=.5f+.47f*(u+ax*e),vv=.5f+.47f*(v+ay*e);bl(M[L],S[L],uu,vv,p);if(w>.01f)bl(M[L+1],S[L+1],uu,vv,q);else q[0]=q[1]=q[2]=0;for(int c=0;c<3;c++)s[c]+=p[c]+(q[c]-p[c])*w;}
    float*o=im+3*(y*W+x);for(int c=0;c<3;c++)o[c]+=s[c]/n*k;}
  // 가운데 부푼 곳: 늙은 별들의 노란 빛
  float d[3]={-C[0],-C[1],-C[2]};float z=d[0]*F[0]+d[1]*F[1]+d[2]*F[2];if(z>.05f){float X=A[13]+f*(d[0]*R[0]+d[1]*R[1]+d[2]*R[2])/z,Y=A[14]-f*(d[0]*U[0]+d[1]*U[1]+d[2]*U[2])/z,r=f/z*.105f;float nx=R[2],ny=U[2],nl=sqrtf(nx*nx+ny*ny)+1e-6f;nx/=nl;ny/=nl;float sl=fabsf(F[2]);float fl=sqrtf(.62f*.62f*(1-sl*sl)+sl*sl);
    int x0=X-r*5,x1=X+r*5,y0=Y-r*5,y1=Y+r*5;x0=x0<0?0:x0;y0=y0<0?0:y0;x1=x1>W?W:x1;y1=y1>H?H:y1;for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){float a=(x-X)/r,b=-(y-Y)/r;float p=a*nx+b*ny,q=-a*ny+b*nx;p/=fl;float e=sqrtf(p*p+q*q);float g=expf(-e*1.55f)*150*k,h=expf(-e*e*3.5f)*60*k;g*=1-ss_(e);float*o=im+3*(y*W+x);o[0]+=g+h;o[1]+=g*.80f+h*.92f;o[2]+=g*.52f+h*.72f;}}}
void stars(float*im,int W,int H,const float*A,const float*s,int n,float k){const float*C=A,*R=A+3,*U=A+6,*F=A+9;for(int i=0;i<n;i++,s+=7){float d[3]={s[0]-C[0],s[1]-C[1],s[2]-C[2]};float z=d[0]*F[0]+d[1]*F[1]+d[2]*F[2];if(z<.03f)continue;float X=A[13]+A[12]*(d[0]*R[0]+d[1]*R[1]+d[2]*R[2])/z,Y=A[14]-A[12]*(d[0]*U[0]+d[1]*U[1]+d[2]*U[2])/z;if(X<4||Y<4||X>W-5||Y>H-5)continue;
    float b=s[3]*k*fminf(1.6f,.75f/z)*fminf(1,(z-.03f)/.12f);if(b<.004f)continue;float r=.62f+.95f*sqrtf(s[3])*fminf(1.8f,.8f/z);int m=(int)(r*2.6f)+1,x0=X,y0=Y;for(int y=y0-m;y<=y0+m;y++)for(int x=x0-m;x<=x0+m;x++){if(x<0||y<0||x>=W||y>=H)continue;float e=((x+.5f-X)*(x+.5f-X)+(y+.5f-Y)*(y+.5f-Y))/(r*r);float g=expf(-e*1.3f)*b*235;float*o=im+3*(y*W+x);o[0]+=g*s[4];o[1]+=g*s[5];o[2]+=g*s[6];}}}
