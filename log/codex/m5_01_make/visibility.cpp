// Project the visible skin samples through each version of the wardrobe.
// Center sample per pixel. Projective barycentric depth. All dancers in front
// of the keyed camera in this shot. This checks geometry only, without blur.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
struct V { float x,y,z; };
struct Face { int a,b,c; };
extern "C" void depth(int width,int height,int nv,int nf,V *p, Face *f,
                      float* M, float* z, int* id, int* label) {
    vector<V> proj(nv);
    for(int i=0; i<nv; ++i) {
        V v=p[i];
        auto row=[&](int j){
            return M[j]*v.x+M[j+1]*v.y+M[j+2]*v.z+M[j+3];
        };
        float w=1.f/row(12);
        proj[i]={(row(0)*w+1)*.5f*width-.5f, (row(4)*w+1)*.5f*height-.5f, w};
    }
    for(int i=0; i<nf; ++i) {
        const V a=proj[f[i].a], b=proj[f[i].b], c=proj[f[i].c];
        if(min({a.z,b.z,c.z})<=0)continue;
        int x0=max(0,(int)ceil(min({a.x,b.x,c.x})));
        int y0=max(0,(int)ceil(min({a.y,b.y,c.y})));
        int x1=min(width-1,(int)floor(max({a.x,b.x,c.x})));
        int y1=min(height-1,(int)floor(max({a.y,b.y,c.y})));
        if(x0>x1 || y0>y1)continue;
        float bx=b.x-a.x, by=b.y-a.y, cx=c.x-a.x, cy=c.y-a.y;
        float area=bx*cy-by*cx;
        if(fabs(area)<1e-8f)continue;
        for(int y=y0; y<=y1; ++y)for(int x=x0; x<=x1; ++x) {
            float u=((x-a.x)*cy-(y-a.y)*cx)/area;
            float v=(bx*(y-a.y)-by*(x-a.x))/area;
            if(u<0 || v<0 || u+v>1)continue;
            float d=a.z+u*(b.z-a.z)+v*(c.z-a.z);
            int j=y*width+x;
            if(d>z[j]) {
                z[j]=d;
                id[j]=label?label[i]:0;
            }
        }
    }
}
