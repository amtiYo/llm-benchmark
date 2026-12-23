#define main working_pose_entry
#include "pose.cpp"
#undef main
int main(){
    double line[44];
    while(fread(line,sizeof(line),1,stdin)==1){
        FManState s;
        s.Time=line[1];
        s.Seed=line[3];
        s.Mode=EManMode::Seated;
        s.Armed=false;
        auto p=ManPose(s);
        for(const auto& part:p.Part){
            double v[]={part.V.X,part.V.Y,part.V.Z};
            if(fwrite(v,sizeof(v),1,stdout)!=1)return 1;
        }
    }
}
