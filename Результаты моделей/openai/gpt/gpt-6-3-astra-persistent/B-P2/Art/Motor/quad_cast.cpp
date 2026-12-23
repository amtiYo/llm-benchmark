// Standalone geometric contact checks against the actual triangulated hull.
#define main offline_inspector_main
#include "inspect.cpp"
#undef main
int main(int argc,char** argv){
    if(argc!=2)return 1;
    Scene body;
    body.load(argv[1]);
    body.prepare();
    string mode;
    while(cin>>mode) {
        if(mode=="contact"){
            string path;cin>>quoted(path);
            Scene part;part.load(path);
            Vec center,a,b,c,k;
            for(Vec* v:{&center,&a,&b,&c,&k})cin>>v->x>>v->y>>v->z;
            for(auto& q:part.vv)q.p=center+a*(k.x*q.p.x)+b*(k.y*q.p.y)+c*(k.z*q.p.z);
            vector<Vec> collisions;
            for(size_t j=0;j<part.ii.size();j+=3)for(size_t m=0;m<3;m++){
                auto p=part.vv[part.ii[j+m]].p,q=part.vv[part.ii[j+(m+1)%3]].p,d=q-p;
                auto h=body.cast(p,d.unit(),d.length()-.001f);
                if(h.tri>=0)collisions.push_back(p+d.unit()*h.t);
            }
            cout<<collisions.size();
            for(auto p:collisions)cout<<' '<<p.x<<' '<<p.y<<' '<<p.z;
            cout<<'\n'<<flush;
            continue;
        }
        size_t n;cin>>n;
        vector<uint32_t> blocked;
        for(size_t k=0;k<n;k++){
            Vec a,b;
            cin>>a.x>>a.y>>a.z>>b.x>>b.y>>b.z;
            auto d=b-a;
            if(body.cast(a,d.unit(),d.length()-.001,true,mode=="sight").tri>=0)blocked.push_back(k);
        }
        cout<<blocked.size();
        for(auto index:blocked)cout<<' '<<index;
        cout<<'\n'<<flush;
    }
}
