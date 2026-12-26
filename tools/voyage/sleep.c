// 빛 계산: 벽에 번진 폰 빛, 일식 둘레의 빛, 이불(지평선)에 걸린 빛, 꿈. gcc -O3 -march=native -ffast-math -shared -fPIC sleep.c -o sleep.so -lm
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
static inline float cl(float v){return v<0?0:v>1?1:v;}
// p: 0 crest 1 R 2 gain 3 lx 4 spread 5 air 6 wall 7 wx 8 wy 9 corona 10 cx 11 cy 12 lit 13 dream 14 bloom반지름 15 이불바탕 16 wall크기 17 rot
void compose(uint8_t*out,int W,int H,const float*p,const uint8_t*bird,const float*dist,const float*ra,const float*rb,int n,const uint8_t*dr,const float*noise,int shift){
  float cy=p[0]+p[1];float *sd=malloc(W*sizeof(float)*4);
  for(int x=0;x<W;x++){float s=-(x-p[3])*(x-p[3])/(p[4]*p[4]);sd[x]=expf(s*1.2f);sd[W+x]=expf(s);sd[2*W+x]=expf(s*.8f);sd[3*W+x]=expf(s*.6f);}
  for(int y=0;y<H;y++){
    float L[3][1080];
    for(int x=0;x<W;x++){float dx=(x-p[7])/(430*p[16]),dy=(y-p[8])/(400*p[16]);float g=p[6]*expf(-dx*dx-dy*dy);L[0][x]=2.5f+42*g;L[1][x]=3.5f+54*g;L[2][x]=8.5f+86*g;}
    if(p[13]>0.002f){for(int x=0;x<W;x++){float ddx=x-p[10],ddy=y-(p[11]-120);float r=sqrtf(ddx*ddx+ddy*ddy);float m=cl((p[14]-r)/260.f);m=m*m*(3-2*m)*p[13];const uint8_t*d=dr+3*(y*W+x);L[0][x]+=(d[0]-L[0][x])*m;L[1][x]+=(d[1]-L[1][x])*m;L[2][x]+=(d[2]-L[2][x])*m;}}
    if(p[9]>0.002f&&y<p[0]+500){const float*D=dist+y*W;for(int x=0;x<W;x++){float d=D[x];float th=(atan2f(y-p[11],x-p[10])+3.14159265f)/6.2831853f*n;
        float a=th+p[17];if(a<0)a+=n;if(a>=n)a-=n;float b=th-p[17]*.7f;if(b<0)b+=n;if(b>=n)b-=n;int ia=(int)a%n,ib=(int)b%n;float fa=a-(int)a,fb=b-(int)b;
        float lr=ra[ia]*(1-fa)+ra[(ia+1)%n]*fa+rb[ib]*(1-fb)+rb[(ib+1)%n]*fb;float k=p[9]*(.74f+.26f*cosf(th*6.2831853f/n-3.14159265f+2.2f));
        float e0=expf(-d/2.4f)*k,e1=expf(-d/14.f+.5f*lr)*k,e2=expf(-d/60.f+1.4f*lr)*k,e3=expf(-d/185.f+1.8f*lr)*k;
        L[0][x]+=255*e0+148*e1+58*e2+13*e3;L[1][x]+=250*e0+166*e1+80*e2+21*e3;L[2][x]+=242*e0+206*e1+130*e2+43*e3;}}
    const uint8_t*b=bird+4*y*W;for(int x=0;x<W;x++){float a=1-b[4*x+3]/255.f;L[0][x]=L[0][x]*a+b[4*x+2]*p[12];L[1][x]=L[1][x]*a+b[4*x+1]*p[12];L[2][x]=L[2][x]*a+b[4*x]*p[12];}
    if(y>p[0]-420)for(int x=0;x<W;x++){float dx=x-540,dy=y-cy;float d=p[1]-sqrtf(dx*dx+dy*dy);float in=cl(d+.5f),z=d>0?d:0,o=d<0?-d:0;
        float h=expf(-z/3.2f)*sd[x],m=expf(-z/17)*sd[W+x],e=expf(-z/95)*sd[2*W+x],v=expf(-z/330)*sd[3*W+x],G=p[2];
        float A0=G*(235*h+64*m+13*e+4*v)+p[15]*.35f,A1=G*(238*h+104*m+30*e+8*v)+p[15]*.5f,A2=G*(240*h+160*m+66*e+20*v)+p[15]*1.2f;
        float s=sd[W+x]*sd[3*W+x]*(1-in)*p[5]*G,o1=expf(-o/5)*s,o2=expf(-o/26)*s,o3=expf(-o/120)*s;
        L[0][x]=L[0][x]*(1-in)+A0*in+90*o1+20*o2+4*o3;L[1][x]=L[1][x]*(1-in)+A1*in+130*o1+40*o2+8*o3;L[2][x]=L[2][x]*(1-in)+A2*in+190*o1+82*o2+20*o3;}
    uint8_t*q=out+3*y*W;const float*N=noise+((y*W+shift)%(W*H-W));
    for(int x=0;x<W;x++)for(int c=0;c<3;c++){float v=L[c][x]+N[x];q[3*x+c]=v<0?0:v>255?255:(uint8_t)v;}
  }
  free(sd);
}
