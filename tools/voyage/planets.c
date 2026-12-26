// 화성·천왕성·해왕성 겉모습. gcc -O3 -march=native -ffast-math -shared -fPIC planets.c -o planets.so -lm
#include "voyage.c"
void tex_mars(uint8_t*o,int w,int h){for(int j=0;j<h;j++)for(int i=0;i<w;i++){DIR(i,j);float ld=la*57.2958f,lon=lo*57.2958f;float a=fbm(X*1.9f+4,Y*1.9f+1,Z*2.4f,5),b=fbm(X*6,Y*6,Z*7,5),d=fbm(X*24,Y*24,Z*24,5),e=fbm(X*70,Y*70,Z*70,3);
  float dk=sst(.02f,.30f,a+.35f*b-.10f*fabsf(ld-(-12))/40.f+.06f);               // 어두운 현무암 땅
  float r=206+26*b+26*d+14*e,g=124+26*b+20*d+11*e,bl=78+20*b+14*d+8*e;float k=.82f*dk;r+=(104+22*d-r)*k;g+=(66+16*d-g)*k;bl+=(52+12*d-bl)*k;
  float cy=-8+4.5f*sinf(lon*.055f)+5*fbm(X*7+3,Y*7,Z*7,4),q=(ld-cy)/(1.5f+1.1f*fabsf(b)*3);float ends=sst(-95,-84,lon)*(1-sst(-42,-28,lon));float v=expf(-q*q)*ends;r*=1-.52f*v;g*=1-.56f*v;bl*=1-.52f*v;   // 매리너 협곡
  static const float T4[4][3]={{-134,18,5.2f},{-113,1,3.f},{-121,-9,3.f},{-104,11,3.f}};for(int m=0;m<4;m++){float dx=(lon-T4[m][0])*cosf(la),dy=ld-T4[m][1],rr=sqrtf(dx*dx+dy*dy)/T4[m][2];float c=expf(-rr*rr*1.4f)*.20f-expf(-rr*rr*40)*.35f;r*=1+c;g*=1+c;bl*=1+c;}   // 큰 화산 넷
  float ic=sst(78.5f,81.5f,ld+4.5f*b+3*d)+sst(83,85,-ld+4*b);float sw=.5f+.5f*sinf(lo*3+(90-ld)*.55f);ic*=1-.34f*sw*sst(89,80,ld)*sst(.0f,.3f,b+.2f);if(ic>1)ic=1;r+=(240-r)*ic;g+=(238-g)*ic;bl+=(236-bl)*ic;   // 극지방 얼음과 소용돌이 골
  float hz=.16f*sst(50,76,ld)*(.6f+b);r+=(224-r)*hz;g+=(206-g)*hz;bl+=(192-bl)*hz;uint8_t*p=o+4*(j*w+i);p[0]=U(r);p[1]=U(g);p[2]=U(bl);p[3]=255;}}
// 천왕성과 해왕성은 실제로 둘 다 옅은 청록이고, 해왕성이 조금 더 푸르다
void tex_ice(uint8_t*o,int w,int h,int nep){for(int j=0;j<h;j++)for(int i=0;i<w;i++){DIR(i,j);float ld=la*57.2958f;float wv=fbm(X*2.2f,Y*2.2f,Z*9,4),f=fbm(X*4,Y*4,Z*34,4);float r,g,b;
  if(!nep){float pole=sst(35,70,ld);r=164+20*pole+3*wv;g=212+10*pole+3*wv;b=219+6*pole+2*wv;float bd=sinf(ld*.16f+wv*.5f)*2.2f;r+=bd;g+=bd;b+=bd*.6f;}
  else{float bd=sinf(ld*.13f+wv*.9f)*6+f*9;r=122+bd;g=176+bd;b=222+bd*.6f;float c=sst(.24f,.60f,fbm(X*2.2f+7,Y*2.2f,Z*13,4)-.010f*fabsf(fabsf(ld)-34))*.62f;r+=(240-r)*c*.75f;g+=(246-g)*c*.75f;b+=(252-b)*c*.75f;float dx=remainderf(lo*57.3f-20,360)*cosf(la)/13,dy=(ld+21)/6.5f;float s=expf(-powf(dx*dx+dy*dy,1.6f));r*=1-.30f*s;g*=1-.24f*s;b*=1-.13f*s;}
  uint8_t*p=o+4*(j*w+i);p[0]=U(r);p[1]=U(g);p[2]=U(b);p[3]=255;}}
