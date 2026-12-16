#pragma once
#include "TideWorld.h"

namespace Tide::Approach
{
// Variation belongs to the island, not to an index in the passenger list.
// One or two districts draw an extra crowd. An already crowded approach
// becomes less attractive to late arrivals, especially cautious pilots.
struct FPlan
{
    TArray<double> Appeal;
    TArray<int> Arrivals;
    int32 Main=-1,Second=-1;
    explicit FPlan(const FMatch& M)
    {
        Arrivals.SetNumZeroed(M.Sites.Num());
        for(int I=0;I<M.Sites.Num();++I)
        {
            const auto& S=M.Sites[I];
            V Near=M.FlightDir*FMath::Clamp(S.Pos|M.FlightDir,-149.,677.);
            double Detour=V::Distance(S.Pos,Near);
            double DistanceScore=Step(938.,36.,Detour);
            double Notice=Hash(uint32(M.Seed)*12819u+I*79943u);
            double P=.49+.46*DistanceScore+.52*Notice;
            if(S.Type==8||S.Type==11||S.Type==12||S.Type==5)P+=.096;
            Appeal.Add(P);
            if(Main==-1||P>Appeal[Main]){Second=Main;Main=I;}
            else if(Second==-1||P>Appeal[Second])Second=I;
        }
    }

    int District(int Who,int Style,uint32 Seed)
    {
        double Best=1.e7;
        int Pick=0;
        for(int I=0;I<Appeal.Num();++I)
        {
            double Desire=Appeal[I];
            if(I==Main)Desire*=Style==1?1.12:2.44;
            if(I==Second)Desire*=Style==2?2.36:1.75;
            int Busy=Arrivals[I];
            double Crowd=1.+Busy*(Style==1?.46:.19)+FMath::Square(FMath::Max(0,Busy-2))*.64;
            double Chance=Hash(Seed*173389u+I*10613u+Who*86717u+923u);
            double Draw=-FMath::Loge(FMath::Max(.000001,Chance))*Crowd/Desire;
            if(Draw<Best){Best=Draw;Pick=I;}
        }
        ++Arrivals[Pick];
        return Pick;
    }
};

// Doors, open deck and unattended gear are all useful visual references.
// On cluttered roofs, the walkable surface under the canopy matters more
// than the destination at street level.
inline V Target(const FMatch& M,int Who,const FSite& S,V Fallback)
{
    const FPilot& Agent=M.Agents[Who];
    const uint32 Salt=uint32(M.Seed)*29587u+Who*4817u;
    V At=Fallback;
    double Best=-1.e6;
    auto Score=[&](V Spot,double Quality,uint32 Key)
    {
        Spot.Z=M.Floor(Spot,500.,.51);
        if(Spot.Z<.14||Spot.Z-S.Pos.Z>(S.Type==9?32.:24.))return;
        double Near=1.e4;
        for(int I=0;I<Who;++I)Near=FMath::Min(Near,V::DistSquared2D(Spot,M.Agents[I].Goal));
        double Value=Quality+Hash(Key)*.83-Step(31.*31.,.0,Near)*(Agent.Style==0?.79:1.37);
        if(Near<6.*6.)Value-=1.4;
        if(Value>Best){Best=Value;At=Spot;}
    };
    if(S.Type==9)
    {
        // A drop directly above the cave lands on bare rock. The opening
        // is on the landward face, in front of the foot of the stairs.
        Score(S.Pos+Rot(V(-45.2,-4.1,2.3),S.Axis),1.01,Salt);
        Score(S.Pos+Rot(V(-42.4,11.8,2.3),S.Axis),.92,Salt+2);
        Score(S.Pos+Rot(V(-16.4,.51,27.2),S.Axis),1.06,Salt+3);
    }
    else Score(Fallback,.54,Salt);
    for(int I=0;I<S.Entries.Num();++I)
        Score(S.Entries[I],S.Type>=8?.85:.64,Salt+437u*I+37u);
    for(int I=0;I<M.Items.Num();++I)
    {
        const auto& Loot=M.Items[I];
        if(!Loot.Active||Loot.Sunken||Loot.Fall>.0||Loot.P.Z<.3)continue;
        if(Loot.Type!=ELoot::Blaster&&Loot.Type!=ELoot::Case&&Loot.Type!=ELoot::Supply)continue;
        if(V::DistSquared2D(S.Pos,Loot.P)>FMath::Square(S.Size+6.))continue;
        if(M.Floor(Loot.P,500.,.35)>Loot.P.Z+.79)continue;
        const uint32 Key=Salt+I*3661u;
        V P=Loot.P+Dir(360.*Hash(Key+13))*(3.25+3.45*Hash(Key+141));
        double Top=M.Floor(P,500.,.49);
        if(FMath::Abs(Loot.P.Z-Top)>1.51)continue;
        P.Z=Top;
        if(!M.Clear(P+Z(1.7),Loot.P+Z(.41)))continue;
        Score(P,.71+.06*Loot.Quality+.11*Agent.Skill,Key);
    }
    return At;
}
}
