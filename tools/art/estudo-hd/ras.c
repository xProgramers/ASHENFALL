#include <math.h>
/* V: n x 3 (x, y em pixels, z: menor = mais perto); saída: triângulo, baricêntricas, z */
void ras(int W,int H,const float*V,int nt,const int*T,int*I,float*B,float*Z){
 for(int t=0;t<nt;t++){const float*a=V+3*T[3*t],*b=V+3*T[3*t+1],*c=V+3*T[3*t+2];
  float A=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]); if(fabsf(A)<1e-9f)continue; float iA=1/A;
  int x0=ceilf(fminf(a[0],fminf(b[0],c[0]))-.5f),x1=floorf(fmaxf(a[0],fmaxf(b[0],c[0]))-.5f),y0=ceilf(fminf(a[1],fminf(b[1],c[1]))-.5f),y1=floorf(fmaxf(a[1],fmaxf(b[1],c[1]))-.5f);
  if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=H)y1=H-1;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;
   float u=((px-a[0])*(c[1]-a[1])-(c[0]-a[0])*(py-a[1]))*iA,v=((b[0]-a[0])*(py-a[1])-(px-a[0])*(b[1]-a[1]))*iA;
   if(u<-1e-4f||v<-1e-4f||u+v>1.0001f)continue; float z=a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);int o=y*W+x;
   if(z<Z[o]){Z[o]=z;I[o]=t;B[2*o]=u;B[2*o+1]=v;}}}}
