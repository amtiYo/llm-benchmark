// Paint four foliage cutouts using tapered strokes in a branching system.
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include <algorithm>
using namespace std;
struct P {unsigned char b,g,r,a;};
P img[1024][1024]; int cell;
double ur(){return rand()/double(RAND_MAX);}
double rr(double a,double b){return a+(b-a)*ur();}
void mark(double x,double y,double rad,double c){
  for(int j=int(y-rad);j<=y+rad;j++)for(int i=int(x-rad);i<=x+rad;i++)
    if(i>2&&i<509&&j>2&&j<509&&hypot(i-x,j-y)<rad) {
       unsigned char k=clamp(c*rr(.956,1.05),1.,254.);
       img[j+512*(cell>>1)][i+512*(cell%2)]={k,k,k,255};
    }
}
void stroke(double x,double y,double a,double l,double w,double curve,double light,bool leaf){
 for(double t=0;t<1;t+=.65/l){
  double r=leaf?pow(sin(t*3.14159),.74):(1.-t*.83);
  mark(x,y,.51+w*r,light*(1.-.33*(1.-t)));
  x+=.65*sin(a+curve*t); y-=.65*cos(a+curve*t);
 }
}
void limb(double x,double y,double a,double l,double w,int n){
 stroke(x,y,a,l,w,0,105,false);
 for(int j=0;j<11;j++){
   double t=.24+j*.075;
   double X=x+sin(a)*l*t,Y=y-cos(a)*l*t;
   double q=a+(j%2?-1:1)*rr(.28,1.05);
   if(n>0&&j%2==0){
      limb(X,Y,q,l*rr(.30,.545),w*.63,n-1);
   }else if(n==0){
      if(cell==0)for(int k=0;k<3;k++) stroke(X,Y,q+rr(-1.,1.),rr(11,30),rr(2.4,6.8),rr(-.5,.5),rr(100,256),true);
      if(cell==1)for(int k=0;k<6;k++) stroke(X,Y,q+rr(-.83,.83),rr(12,40),rr(.7,1.9),rr(-.31,.31),rr(106,249),false);
   }
 }
}
int main(){
 srand(2027);
 for(cell=0;cell<4;cell++){
  if(cell<2){
    for(int j=-2;j<=2;j++) limb(256,505,j*.41,j==0?281:205,5.,2);
  } else if(cell==2){
    for(int i=0;i<143;i++){
     double x=rr(39,471),a=(x-256)*.0015+rr(-.3,.3);
     stroke(x,508,a,rr(91,464)*(1.-abs(a)*.56),rr(1.7,4.6),a*rr(.35,2.6),rr(100,256),false);
    }
  } else {
    stroke(256,509,0,492,9,0,182,false);
    for(int i=0;i<115;i++){
      double t=(i+1)/116.,len=216*pow(sin(t*3.14159),.53)*rr(.76,1.24);
      double d=i%2?1.:-1.;
      stroke(256,502-t*476,d*(1.46-t*.9+rr(-.12,.12)),len,rr(4,8),d*rr(.41,1.4),rr(94,235),false);
    }
  }
 }
 FILE* f=fopen("Tools/Art/leaflets.tga","wb");
 unsigned char h[18]={0,0,2,0,0,0,0,0,0,0,0,0,0,4,0,4,32,40}; fwrite(h,1,18,f);fwrite(img,1,sizeof(img),f);fclose(f);
}
