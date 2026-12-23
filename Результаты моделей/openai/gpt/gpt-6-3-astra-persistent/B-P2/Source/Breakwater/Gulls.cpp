#include "Effects.h"
#include "Raid.h"
#include "../../Art/Gulls/Gull.inl"
using namespace BW;

void FCombatVisuals::CoastBirds()
{
    for(int K=0;K<BWGull::Models;++K) R->Model(BWGull::Mesh(K));
    R->Equipment(TEXT("Gull"));
    FRandomStream Wind(R->Seed^0x592ece1a);
    auto Post=[&](FVector Point,float Heading,int Count,bool Aloft,bool Beach)
    {
        FRoost Flock;
        Flock.Point=Point;
        Flock.Flying=Flock.Persistent=Aloft;
        if(Aloft) Flock.Started=Wind.FRandRange(-80,-9);
        float Gap=Wind.FRandRange(86,125);
        for(int I=0;I<Count;++I)
        {
            FVector P=Point+Right(East(Heading))*(Gap*(I-.5f*(Count-1))+Wind.FRandRange(-16,16));
            if(Aloft) P+=East(Heading)*Wind.FRandRange(-1250,1220)+Up(Wind.FRandRange(-275,350));
            else
            {
                P-=East(Heading)*Wind.FRandRange(4,51);
                if(Beach)
                {
                    P=R->Island.Snap(P,1.3f);
                    if(P.Z<76 || R->Island.Normal(P).Z<.965 || R->Island.Sample(P).Urban>29) continue;
                }
                if(!R->Field.Room(P+Up(4),33,57)) continue;
            }
            float Angle=Heading+Wind.FRandRange(-17,17);
            FTransform Stand(FRotator(0,Angle,0),P,FVector(Wind.FRandRange(.886,1.067)));
            Flock.Birds.Add({Stand,Wind.FRandRange(7,267),Wind.FRandRange(0,.27f)+.031f*I,0});
        }
        if(!Flock.Birds.IsEmpty()) ShoreLife.Add(MoveTemp(Flock));
    };
    for(const auto& Site:R->Island.Sites)
    {
        if(!Site.Coastal()) continue;
        bool Naval=Site.Type==EPort::Arsenal;
        float Edge=Site.ExtentX-83;
        for(int Sign:{1,-1})
        {
            if(!Naval)
                Post(Site.At(Edge,Sign*(Site.Type==EPort::Lighthouse?1744:3754),10),Site.Heading,Wind.RandRange(4,7),false,false);
            else
                Post(Site.At(Edge,Sign*4214,10),Site.Heading+Sign*17,4,false,false);
        }
        Post(Site.At(Edge+(Naval?7850:4700),Wind.FRandRange(-2351,2350),116),
            Site.Heading,Wind.RandRange(5,9),true,false);
    }
    // Smaller groups use unobstructed sections of natural coastline.
    for(int I=0;I<18;++I)
    {
        float Heading=20*I+Wind.FRandRange(0,14);
        FVector Dir=East(Heading);
        for(float D=47500;D<107000;D+=243)
        {
            FVector P=R->Island.Snap(Dir*D);
            if(P.Z<90 || P.Z>238 || R->Island.Ground(P+Dir*2551)>-40) continue;
            if(R->Island.Sample(P).Urban>10 || R->Island.Normal(P).Z<.973) continue;
            if(!R->Field.Room(P+Up(4),138,54) || !R->Field.Sight(P+Up(51),P+Dir*2250+Up(630))) continue;
            Post(P,Heading,Wind.RandRange(4,7),false,true);
            break;
        }
    }
}

void FCombatVisuals::Flocks(float Dt)
{
    UMaterialInterface* Skin=nullptr;
    for(auto& Flock:ShoreLife)
    {
        const auto& P=Flock.Point;
        float Distance=FVector::Dist(P,Eye);
        if(Distance>58100) continue;
        if(!Flock.Persistent && Flock.Flying && Time-Flock.Started>96 && Distance>22800)
            Flock.Flying=false;
        if(!R->Survey && !Flock.Flying)
        {
            bool Scatter=false;
            if(Time>Flock.Check)
            {
                Flock.Check=Time+.084f;
                for(auto& Sold:R->Troops)
                {
                    if(Sold.Dead || Sold.Drop==EDescent::Cabin) continue;
                    float Sensitivity=Sold.Vehicle>=0?2210:626+Sold.Speed*404+Sold.Run*479-Sold.Crouch*211;
                    if(FVector::DistSquared(P,Sold.Feet)<Sensitivity*Sensitivity) {Scatter=true;break;}
                }
            }
            for(const auto& Act:R->Cues)
            {
                float Limit=Act.Kind==EBeat::Explosion?13000.f:Act.Kind==EBeat::Shot?(Act.Surface==1?1820.f:7140.f):Act.Kind==EBeat::Impact?1100.f:0;
                if(Limit>0 && FVector::DistSquared(Act.Pos,P)<Limit*Limit){ Scatter=true;break; }
            }
            if(Scatter)
            {
                Flock.Started=Time;
                Flock.Flying=true;
                R->Cue(EBeat::Scatter,P,Flock.Birds[0].Perch.GetUnitAxis(EAxis::Y));
                if(R->Test==TEXT("Roost")) UE_LOG(LogTemp,Display,TEXT("Breakwater | Startled %d gulls %.2f sec at %.1f m"),
                    Flock.Birds.Num(),Time,Distance*.01f);
            }
        }
        if(Distance>(Flock.Flying?48900:18200)) continue;
        for(auto& Bird:Flock.Birds)
        {
            float Age=Flock.Flying?Time-Flock.Started-Bird.Delay:-1.f;
            FTransform Root=BWGull::Flock(Time,Age,Bird.Seed)*Bird.Perch;
            if(Age>1.3f)
            {
                auto Q=Root.GetTranslation();
                auto Ahead=Root.GetUnitAxis(EAxis::X)*735;
                float Target=FMath::Max(R->Island.Ground(Q+Ahead)+483-Q.Z,0.);
                float Avoid=FMath::Max(R->Island.Ground(Q)+346-Q.Z,0.);
                if(Distance<18900 && Age>3.1)
                    Target=FMath::Max(double(Target),R->Field.Floor(Q+Ahead,81,Q.Z+1380)+370-Q.Z);
                Bird.Rise=FMath::Max(Avoid,Approach(Bird.Rise,Target,Target>Bird.Rise?4.8f:1.04f,Dt));
                Root.AddToTranslation(Up(Bird.Rise));
            }
            const FVector Offset=Root.GetTranslation()-Eye;
            if((Forward|Offset)<-370.) continue;
            float D=Offset.Size();
            float Max=Age>0?42100:14900;
            if(D>=Max) continue;
            Root.SetScale3D(Root.GetScale3D()*(1.f-Ramp(Max*.83f,Max,D)));
            auto Rig=BWGull::Pose(Time,Age,Bird.Seed,D>4300*FMath::Clamp(Focal/762.f,1.f,2.4f));
            if(!Skin) Skin=R->Equipment(TEXT("Gull"));
            for(int K=0;K<Rig.Num;++K)
                Place(Rig.Part[K].Name,Skin,Rig.Part[K].Pose*Root,D<5800);
        }
    }
}
