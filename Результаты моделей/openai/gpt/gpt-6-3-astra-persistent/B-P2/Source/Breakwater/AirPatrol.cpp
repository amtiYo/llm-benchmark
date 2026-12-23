#include "Raid.h"

using namespace BW;

void FCombatVisuals::AirPatrol(float Dt)
{
    CargoPlanes(Dt);
    using namespace BWTactical;
    const auto& Body=Spec(Drone);
    for(auto& Scout:R->Air.Scouts)
    {
        float Distance=FVector::Distance(Scout.Position,Eye);
        if(Distance>149000) continue;
        auto Base=Scout.Pose();
        bool Far=Distance>37900;
        auto* Metal=R->Equipment(TEXT("Mot"));
        Place(Far?Body.Low:Body.Body,Metal,Base,true);
        if(!Far) Place(Body.Prop,Metal,Prop(Time*92.)*Base);
        auto Tail=Base.TransformPosition(FVector(-420,0,180));
        if(Scout.Strength>0)
        {
            for(int K:{-1,1})
            {
                auto Q=Base.TransformPosition({-45.,K*976.,197});
                float Flash=FMath::Fmod(Time+Scout.Serial*.39f,1.31f);
                const auto Tint=K<0?FColor(255,32,8):FColor(55,255,124);
                float Diameter=FMath::Max(109.f,Distance*.0062f);
                Sprite(ESheet::Sparks,Q,Diameter,Diameter,0,1,Tint,Flash<.073f?.94f:.23f,4.7f);
            }
            continue;
        }
        Sprite(ESheet::Flame,Tail,382,686,.018,FMath::Fmod(Time*23,32.f),FColor::White,.76,1.63f,1.f,.5f,.898);
        if(Time<=Scout.TrailAt) continue;
        Scout.TrailAt=Time+.038f;
        auto& Gas=Puff(ESheet::Fleck,Tail,Range(421,614),Range(2.16f,3.8f),.86f);
        Gas.Expand=826;
        Gas.Hue=FColor(54,48,38);
        Gas.Light=.21;
        Gas.Motion=Scout.Velocity*.084f+Toss()*119;
        Gas.Damping=1.5;
        Gas.Soft=1.4;
    }
}
