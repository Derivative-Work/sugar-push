// Geometric wrinkle fields on a transported cut. Distances below in mm.
// At a fold the cloth rises in a soft lip with a narrower hollow beside it.
#include <cmath>
#include <vector>
#include <algorithm>
using namespace std;
struct V{
 float x,y,z;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(float s)const{return{x*s,y*s,z*s};}
 V& operator+=(V b){return *this=*this+b;}
 float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 float len()const{return sqrtf(dot(*this));}
 V unit()const{return *this*(1/max(.0000001f,len()));}
};
struct Quad{int a,b,c,d;};
struct Edge{int a,b;};
float sat(float x){return clamp(x,0.f,1.f);}
float mix(float a,float b,float x){return a+(b-a)*x;}
float sm(float a,float b,float x){float u=sat((x-a)/(b-a));return u*u*(3-2*u);}
float G(float x){return fabsf(x)<3?expf(-x*x):0;}
float bell(float x,float w){return G(x/w);}
float roll(float x,float width=12){
 x/=width;
 return .91f*G(x)-.78f*G((x+1.16f)*1.41f)-.22f*G((x-1.6f)*.78f);
}
float tuck(float x,float width=12){
 x/=width;
 return .5f*G((x-1.17f)*.82f)+.34f*G((x+1.23f)*.91f)-G(x*1.28f);
}
struct Param{float cut,arm,side,crook,edge;};
struct Driver{float flex,raise,knee,step,foot,sway,twist;};
struct Force{Driver left,right;V lag,turn,jerk,rightAxis,backAxis;};
struct Offset{float d,free,hem;};
// Sleeve coordinates from the continuous bisector of the elbow.
// u is length from elbow, v across outer sleeve, c faces inner elbow.
float sleeve(Param t, Driver h, int k,float sign){
 float u=t.arm,v=t.side,c=t.crook;
 float b=h.flex, l=h.raise;
 float warp=2.1f*sinf(.061f*u+.045f*v+sign)+1.6f*cosf(.132f*v-.029f*u+1.3f*sign);
 float s=u+warp+4*h.sway+sign*3;
 float outside=sm(-51,24,v);
 float inner=sm(-42,38,c);
 float compressed=.44f+.65f*b;
 // fans converging on the crook, and offshoots across the outside
 float F= (8.5f+2*b)*roll(s-1+.51f*v+.28f*c-6*b,11+2*k)*(.35f+.65f*inner)
       + (6.7f+1.5f*b)*roll(-s-28+.39f*v-.39f*c+5*b,10+2*k)*(.42f+.58f*outside)
       + 6.8f*tuck(s+52+.68f*v-.66f*c+6*b,11+3*k)*sm(-28,25,c+v*.31f)
       + 5.2f*roll(s-38-.46f*v-.28f*c+10*b,10+2*k)*(.15f+.85f*inner)
       + 4.9f*tuck(s-57+.31f*v+.62f*c-4*b,9+2*k)*(.92f-.5f*inner)
       + 5.f*roll(-s-78+.94f*v-.13f*c,12+2*k)*(.2f+.8f*outside);
 // smaller branches across the side; keep the olecranon under tension
 float sidefan=6.4f*roll(s+16+.66f*c+.32f*v-8*b,8.6f)
     +6.3f*tuck(s+29-.72f*c-.08f*v+7*b,9)
     +5.6f*roll(-s+14-.27f*v-.55f*c+7*b,9)
     +3.2f*tuck(s-68+.55f*v-.34f*c,8);
 F=(F*1.14f+sidefan*outside*sm(-50,-5,c))*compressed*(k?.96f:1.02f);
 // drag from the front of the shoulder, hung lengths, cloth caught at cuff
 float P=.72f+.27f*cosf(v*.096f-1.f+sign*.7f);
 float U=u+136.f+17.f*l+4*sign;
 float D=6.5f*roll(U+v*.27f+c*.68f+warp*.75f,14+3*k)*(.4f+.6f*l)*P
       + 5.8f*tuck(U-37-v*.51f+.71f*c,13+3*k)*sm(-35,40,c)
       + 4.2f*tuck(c+.24f*U+14+4*l+warp,10+3*k)*outside*bell(U-24,92)
       + 4.3f*roll(c-.34f*U-14+warp,13+3*k)*outside*bell(U,72);
 float Q= (k?3.8f:6.2f)*roll(c-9+.148f*(u-75)+.055f*v+warp,9+4*k)*outside*bell(s-98,66)
       +(k?3.6f:6.7f)*tuck(s-137+.65f*c+.34f*v-6*h.sway,11+4*k)*sm(-34,26,v-c)
       +(k?1.6f:5.1f)*roll(-s+163+.39f*c-.49f*v,9+2*k)
       +(k?1.3f:3.5f)*tuck(c+27-.51f*(s-139)+warp,10)*outside*bell(s-141,48);
 float w=sm(-206,-147,u)*sm(k?202:197,k?140:166,u);
 float cuff=k?0:1.6f*tuck(u-179-.14f*c+.06f*v,4);
 // The visible outside of the sleeve crosses the bias near the elbow;
 // unfold the angular coordinate to carry the crease round the arm.
 float angle=k ? .04f+.29f*sm(-24,107,u) : -.37f-1.15f*sm(-83,34,u);
 float across=c*cosf(angle)-v*sinf(angle),facing=v*cosf(angle)+c*sinf(angle);
 float along=u+.36f*warp-3.2f*h.sway+2.4f*sign;
 float a=across;
 float zig= 8.4f*roll(along+57-.67f*a-9*b,10.5f+1.5f*k)*sm(-50,12,a)
           +10.9f*roll(along+16+.52f*a+.27f*v-8*b,10.6f)*sm(-44,19,a)
           +8.6f*tuck(along-17-.52f*a+4*b,9.2f)*sm(-50,9,a)
           +6.6f*roll(-along+52-.82f*a+9*b,9.5f)*sm(-50,20,a)
           +4.6f*tuck(along-94-.54f*a-3*b,9.7f)*sm(-32,18,a);
 float fade=sm(-18,32,facing);
 F=mix(F,zig*compressed,fade*.95f);
 if(!k)F*=1-.31f*sm(12,37,v)*bell(s+6,46);
 D*=.82f;
 float fore=(3.5f+2.7f*(1-k))*tuck(s-92+.64f*c+.66f*v+7*h.sway,9.3f)*outside
             +(4.2f+1.9f*(1-k))*roll(c+16+.29f*s-29+warp,10)*bell(s-106,58)*outside;
 fore=fore*.4f+fade*(4.5f*tuck(along-137+.85f*a-7*h.sway,10)*sm(-40,24,a)
     +3.3f*roll(a+12+.24f*(along-95),11)*bell(along-127,52));
 return w*(F+D+Q*.86f+fore+(k?5.1f:6.1f)+1.12f*b*inner)+cuff;
}
float leg(V p, Driver h,int k,float sign) {
 float z=p.z, a=fabs(p.x),x=a-(k?151:134)+.11f*(z-(k?516:453));
 float y=p.y+(k?29:48),K=z-(k?516:453);
 float b=h.knee, step=h.step;
 float front=sm(37,-38,y),back=1-front,side=sm(-41,49,x);
 float warp=3.1f*sinf(.038f*z+.037f*x+sign)+1.9f*sinf(.056f*y+.076f*x+.02f*z);
 float s=K+warp+6*sign+9*(b-.5f);
 float crease=sm(22,70,fabs(y))*tuck(x+warp-7+5*step,10);
 float A=8.2f*roll(s+.36f*x-.42f*y+16,13+4*k)
        +6.2f*tuck(s-50-.64f*x+.16f*y+7*b,13+2*k)
        +5.6f*roll(-s-46+.22f*x+.62f*y+4*b,11+4*k)
        +5.3f*tuck(s-81-.44f*y-.14f*x,16+2*k);
 A*= (.2f+.8f*back)*(.39f+.82f*b);
 float B=5.3f*tuck(s+60+.43f*x-.39f*y,13+4*k)*side
        +4.7f*roll(-s-99+.32f*x+.65f*y,17)*front
        +4.6f*roll(s-43+.57f*x+.27f*y+7*step,14+5*k)*front*sm(2,52,fabs(x))
        +3.2f*tuck(x+30+.32f*s+warp,15)*front*bell(K-110,95);
 float H=z-(k?837:742)+warp+13*step+4*sign;
 float hips=front*(7.5f*roll(H+.31f*x+.24f*y,13+4*k)*bell(x+23,88)
        +5.7f*tuck(H+41-.38f*x-.25f*y,14+5*k)*bell(x+49,75)
        +4.9f*roll(H-54-.26f*x-.36f*y,11+4*k)*bell(x-14,80))
        +back*(5.3f*roll(-H-36+.46f*x+.3f*y,14+6*k)+3.8f*tuck(H+82-.56f*x,13));
 hips*=sm(0,54,a)*(.75f+.31f*step);
 // ankle stack and diagonal break
 float q=z-122+warp+6*sign+12*h.foot;
 float lower=8.1f*roll(q-.38f*x+.21f*y,14+4*k)*(.52f+.5f*front)
      +(k?4.9f:7.f)*tuck(q-44+.5f*x+.51f*y,12+5*k)
      +(k?3.1f:6.2f)*roll(-q+79+.27f*x-.8f*y,13+5*k)*side
      +4.4f*roll(x-26+.23f*q+warp,13)*front*bell(q-119,110)
      +4.5f*tuck(q+25-.4f*y+.14f*x,10);
 float drape= (k?-3.7f:-1.3f)*crease+1.65f*sinf(.073f*y+.017f*z+.021f*x+sign)*side;
 return sm(65,99,z)*sm(k?905:901,k?840:842,z)*(1.41f*A+1.48f*B+hips*1.19f+lower*1.17f+drape+2.1f+1.75f*k);
}
float blouse(V p, Driver h,float sign){
 float x=p.x,a=fabs(x),y=p.y,z=p.z,f=sm(23,-68,y),b=1-f;
 float t=h.twist,up=h.raise;
 float w=2.3f*sinf(y*.057f+x*.043f+z*.036f)+2*sinf(z*.019f-.061f*x+sign);
 float s=z-1000+w+10*h.sway+8*t;
 float wa=s+.27f*y+.11f*x;
 float gather=(6.2f*roll(wa+11+.24f*a+5*up,14)
    +6.6f*roll(-s+23-.49f*y-.31f*a+12*t,13)
    +4.3f*tuck(s-63+.17f*x+.45f*y,12)*sm(14,122,a)
    +4.6f*tuck(a-96-.33f*s+.06f*y+w,15)*bell(s-32,88)
    +5.4f*roll(a-48+.31f*s-.22f*y+w,12)*bell(s-3,65)
    +3.6f*tuck(a-120-.41f*s+.34f*y+w,13)*bell(s-57,58));
 float arm=z-1204+9*up+w;
 float ax=6.1f*tuck(arm-.47f*y-.74f*(a-125)+13*t,14)
    +6.4f*roll(-arm+43+.61f*y+.29f*a,14)
    +4.1f*tuck(arm+69+.13f*x-.41f*y,12);
 float back=6.3f*roll(arm-18-.67f*(a-46)+x*.09f,17)*sm(1,67,a)
    +4.5f*tuck(arm+58-.81f*(a-63)-18*t,17)
    +3.7f*roll(x-16+.24f*arm+w,17)*bell(arm+64,129);
 float front=4.2f*tuck(a-79-.38f*arm+w,13)*bell(arm-31,94)
    +4.4f*roll(arm+72-.26f*a-.32f*y,13)*sm(5,70,a)
    +4.6f*roll(a-49+.49f*arm+w,16)*bell(arm-47,83);
 float placket=f*sm(910,957,z)*sm(1330,1296,z)*(2.7f*sm(17,12,a)-1.2f*bell(a-18,4));
 float puckers=(4.8f*roll(s-11-.6f*y+.2f*x,9.5f)+4.6f*tuck(s+24+.36f*y+.23f*x,9.5f))*sm(44,125,a);
 float shoulder=sm(130,191,a)*sm(1197,1287,z);
 return placket+sm(905,973,z)*sm(1384,1298,z)*(1-.86f*shoulder)*
   (3.1f+1.15f*gather+puckers+1.06f*ax*sm(49,140,a)+b*back+f*front)*(.34f+.66f*sm(0,42,a+100*b));
}
float jacket(V p, Driver h,float sign){
 float z=p.z, x=p.x, a=fabs(x),y=p.y,front=sm(31,-83,y);
 float w=2.6f*sinf(y*.049f+x*.031f+z*.03f)+2.1f*sinf(z*.027f-.044f*x+sign);
 float s=z-1290+6*h.raise+w+6*h.sway;
 float ax=6.5f*tuck(s-.64f*y-.58f*(a-127)+14,17)
        +5.2f*roll(-s+48+.52f*y+.19f*a,20)
        +3.3f*tuck(s+78+.41f*y,17);
 float yoke=5.5f*roll(s+32-.58f*(a-53)+x*.076f,24)*sm(0,108,a)
          +3.6f*tuck(a-114-.31f*s+w,21)*bell(s+24,145);
 float chest=4.4f*roll(s+106-.74f*a,22)*sm(0,90,a)+4.3f*tuck(a-116-.17f*s+w,18)*bell(s-19,91);
 float t=z-1090+w+9*h.sway;
 float close=front*sm(4,67,a)*(5.4f*roll(t-.39f*a-.28f*y,16)
           +3.7f*tuck(t+.42f*a+.16f*y,19));
 float slack=4.8f*roll(t+5+.26f*x-.3f*y,23)+3.9f*tuck(t-55-.36f*y+.26f*x,21);
 float tails=4.5f*tuck(a-116-.14f*t+w,18)+3.2f*roll(a-71+.16f*t+w,23)
          +2.8f*tuck(x+.17f*t+w,17);
 float side=sm(92,183,a);
 return sm(1475,1382,z)*(3.7f+mix(yoke,chest,front)+ax*side+close+
  slack*(1-.76f*front)+tails*sm(1146,932,z)+1.3f*sinf(.059f*y+.012f*z+.002f*x)*side);
}
void smooth(vector<V>&q,int count,int ne,Edge *E,const vector<float>&deg,float blend){
 vector<V> sum(q.size());
 for(int j=0;j<count;j++){
  fill(sum.begin(),sum.end(),V{});
  for(int l=0;l<ne;l++){
   auto [a,b]=E[l]; sum[a]+=q[b];sum[b]+=q[a];
  }
  for(int i=0;i<q.size();i++)q[i]=q[i]*(1-blend)+sum[i]*(blend*deg[i]);
 }
}
extern "C" void drape(int k,int T,int N,int nf,int ne,V*rest,Param*pa,Quad*F,Edge*E,Force*tr,V*frames,V*out,int threads){
 vector<float>deg(N);
 for(int i=0;i<ne;i++){deg[E[i].a]++;deg[E[i].b]++;}
 for(float &a:deg)a=1/max(a,1.f);
 // Use rest areas to fade crumple at collapsed quads. This avoids
 // introducing a normal reversal as two sides of a bent joint meet.
 vector<V> ref(N);
 for (int i=0;i<nf;i++){
   auto [a,b,c,d]=F[i];
   float area=(rest[c]-rest[a]).cross(rest[d]-rest[b]).len();
   for(int j:{a,b,c,d})ref[j].x+=area;
 }
 smooth(ref,4,ne,E,deg,.77f);
 #pragma omp parallel for num_threads(threads) schedule(dynamic)
 for(int f=0;f<T;f++){
  V* q=frames+f*N; V* dest=out+f*N; Force h=tr[f];
  vector<V> n(N),dp(N);
  for(int i=0;i<nf;i++){
   auto [a,b,c,d]=F[i];
   V normal=(q[c]-q[a]).cross(q[d]-q[b]);
   n[a]+=normal;n[b]+=normal;n[c]+=normal;n[d]+=normal;
  }
  smooth(n,4,ne,E,deg,.77);
  for(int i=0;i<N;i++){
   V p=rest[i]*1000.f;
   float x=p.x,z=p.z,y=p.y;
   float sign=x<0?-1:1;
   Driver driver=x<0?h.right:h.left;
   auto t=pa[i];
   float d,free=0,hem=0;
   if (t.cut==1) {
    d=leg(p,driver,k,sign);
    free=sm(70,206,z)*sm(760,450,z);
   }else if(t.cut==2){
    d=sleeve(t,driver,k,sign);
    free=sm(-221,-146,t.arm)*sm(195,126,t.arm);
   }else if(t.cut==3){
    d=0;
   }else if(k){
    d=jacket(p,driver,sign);
    hem=sm(1170,850,z);
    d+=hem*(12+8*sm(-138,105,y)+2*driver.sway);
   }else{
    d=blouse(p,driver,sign);
    free=sm(903,996,z)*sm(1372,1152,z);
   }
   // small-scale bias cut, puckering along joining seams
   float warp=sinf(.051f*y+.077f*x+.037f*z)+sinf(.082f*z-.042f*x+.053f*y);
   float noise=warp+.53f*sinf(.13f*z+.112f*x-.087f*y+.7f*warp);
   float seam= -2.07f*bell(t.edge,3.6f)+1.41f*bell(t.edge-6,4.8f);
   float linen=(t.cut==3?.12f:k?.39f:.63f);
   float active=t.cut==1?sm(63,108,z)*sm(911,848,z):t.cut==2?sm(214,154,t.arm):sm(k?1480:1380,k?1410:1320,z);
   d+=active*(linen*noise+seam*(.92f+.15f*warp));
   // filter the displacement, not the base, preserving lapels & cuffs
   float size=n[i].len();
   V add=n[i]*(d/max(size,max(.00000002f,ref[i].x*.86f)));
   if(hem>0){
    // Keep the lining and the shell together, even at the vent returns.
    float ease=sm(1070,864,z);
    V rad=(h.rightAxis*(x*.67f)+h.backAxis*(y+20)).unit();
    add=add*(1-ease)+rad*(d*ease);
    add+= (h.lag+h.turn*(x*.005f))*hem;
    add.z-=hem*9;
   }
   if(free>0){
    add+=h.jerk*free;
    add.z-=free*(t.cut==2?3.7f:1.9f);
   }
   dp[i]=add*.001f;
  }
  smooth(dp,1,ne,E,deg,.58f);
  for(int i=0;i<N;i++)dest[i]=dp[i];
 }
 // Keep sub-frame changes of direction from exciting a buzz in the cloth.
 #pragma omp parallel for num_threads(threads) schedule(static)
 for(int i=0;i<N;i++){
  vector<V> series(T);
  for(int f=0;f<T;f++)series[f]=out[f*N+i];
  for(int f=0;f<T;f++){
   V sum={};
   for(int j=-3;j<=3;j++){
    float w[4]={20,15,6,1};
    sum+=series[clamp(f+j,0,T-1)]*w[abs(j)];
   }
   out[f*N+i]=frames[f*N+i]+sum*(1.f/64);
  }
 }
}
