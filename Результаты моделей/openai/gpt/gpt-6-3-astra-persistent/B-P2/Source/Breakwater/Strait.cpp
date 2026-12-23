#include "Island.h"

// Pick a section of coast by depth, aspect, distance to other development
// and the maximum rise of the approach. No land or pier is allowed past
// the edge of the high detail bathymetry.
void FIsland::Causeway(float Angle)
{
    FRandomStream Surveyor(Seed^0x7d268041);
    FSite Bank;
    FStrait Choice;
    float Best=-MAX_flt;
    for(int J=0;J<487;++J)
    {
        FSite S;
        S.Name=TEXT("SCOGLIO ALTO");
        S.Type=EPort::Bastion;
        float Bearing=Angle+J*360.f/487+Surveyor.FRandRange(-.3f,.3f);
        S.Heading=FRotator::NormalizeAxis(Bearing+Surveyor.FRandRange(-20.f,20.f));
        S.X=FRotator(0,S.Heading,0).Vector();
        S.Y=FVector(-S.X.Y,S.X.X,0);
        S.ExtentX=3160.f;
        S.ExtentY=3210.f;
        FStrait Candidate;
        Candidate.Heading=S.Heading;
        Candidate.Before=Surveyor.RandRange(1,3);
        Candidate.After=Surveyor.RandRange(1,3);
        const FVector Axis=FRotator(0,Bearing,0).Vector();
        float Rim=39200;
        while(Rim<92300 && (Ground(Axis*Rim)>23 || Ground(Axis*(Rim+1760))>-39)) Rim+=443.f;
        const float Height=Surveyor.FRandRange(758,831);
        Candidate.Landing=Axis*(Rim-912);
        Candidate.Landing.Z=Height;
        S.Center=Candidate.Landing+S.X*(Candidate.Length()+FStrait::Throat);
        if(S.Center.Size2D()>106800) continue;
        float Score=Surveyor.FRandRange(-16.f,16.f);
        // Favor irregular coves with a backbone of dry ground. Avoid
        // dredged lanes in front of the five other coastal districts.
        for(const auto& Existing:Sites)
        {
            FVector Relative=Existing.Center-Candidate.Landing;
            float Station=FMath::Clamp(float(Relative|S.X),-3200.f,Candidate.Length()+FStrait::Throat);
            float Distance=(Relative-S.X*Station).Size2D();
            Score-=FMath::Max(0.f,23100-Distance)*.14f;
            Score-=FMath::Max(0.f,27600-Distance)*.004f;
        }
        for(float Side:{-1.f,0.f,1.f})
        {
            FVector Q=Candidate.Landing+S.Y*(Side*2490);
            float Foot=Ground(Q-S.X*1730);
            float Approach=Ground(Q-S.X*7660);
            Score-=FMath::Abs(Foot-632)*.012f+FMath::Abs(Approach-1320)*.009f;
            if(Foot<43) Score-=46;
            if(Approach<304) Score-=51;
            for(float U=2140;U<Candidate.Length()-500;U+=2260)
            {
                const float Sea=Ground(Q+S.X*U);
                Score-=FMath::Max(0.f,Sea+213)*.032f;
            }
            // Natural reefs make a good foundation for the battery.
            Score-=FMath::Abs(Ground(S.At(1250,Side*1590))-135)*.0018f;
            Score-=FMath::Max(0.f,Ground(S.At(9470,Side*4240))+220)*.018f;
        }
        if(Score>Best){Best=Score; Bank=S; Choice=Candidate;}
    }
    check(Best>-MAX_flt);
    Strait=Choice;
    Strait.Site=Sites.Add(Bank);
    auto Ease=[](float A,float B,float T){
        float F=FMath::Clamp((T-A)/(B-A),0.f,1.f);
        return F*F*(3.f-2.f*F);
    };
    float L=Strait.Length();
    const float R=L*.5f+17400;
    FVector Mid=Strait.Landing+Bank.X*(L*.5f);
    // The abutments hide the transition into the sea bed. A lee beach on
    // either flank gives swimmers a path even after the roadway collapses.
    for(int Y=Bin(Mid.Y-R);Y<=Bin(Mid.Y+R);++Y)
    for(int X=Bin(Mid.X-R);X<=Bin(Mid.X+R);++X)
    {
        const auto Point=FVector(Coord(X),Coord(Y),0);
        const FVector Diff=Point-Strait.Landing;
        float U=Diff|Bank.X, V=Diff|Bank.Y;
        const float Side=FMath::Abs(V);
        const float A=U-L-FStrait::Throat;
        if(U<-10700 || Side>13200 || A>12600) continue;
        auto& C=At(X,Y);
        if(C.Urban>192) continue;
        float CoastNoise=Noise(A*.00078f,V*.00061f,260)*502+Noise(A*.0028f,V*.0027f,261)*145;
        float Pebbles=Noise(A*.0021f,V*.0032f,262)*38+Noise(A*.0061f,V*.0055f,263)*17;
        const float Level=Strait.Landing.Z-8.f;
        // Level forecourt and a road apron behind the toll hut.
        float Fore=FMath::Max3(-U-4210,U-248,Side-1880);
        const float Lead=1-Ease(0,4230,Fore);
        float Tide=U-265-CoastNoise*Ease(826,3320,Side);
        float Depth=-291+Pebbles*.62f;
        float H=FMath::Lerp(Level,Depth+.78f*Pebbles,Ease(0,1000+Ease(898,2310,Side)*1640,Tide));
        H=FMath::Lerp(C.H,H,Lead);
        // Leave the entire draw clear of the cartographic shallows.
        float Lane=Ease(555,1325,U)*(1-Ease(6300,11310,Side))*(1-Ease(L-1272,L-502,U));
        float Scour=Ease(899,3100,Side);
        float Dredge=Depth-164*Scour-340*(1-Ease(531,1045,FMath::Abs(U-Strait.Hinge()-1200)));
        H=FMath::Lerp(H,FMath::Lerp(Dredge,FMath::Min(H,Dredge),Scour),Lane);
        // Broken limestone headland out to sea, with two small landing
        // coves aligned to the postern and the service gate. Keep a safe
        // setback around the irregular perimeter of the old battery.
        float Ax=FMath::Abs(A);
        float Shoulder=FMath::Max3(Ax-3190,Side-3360,(Ax+Side-5820)*.7071f);
        float Seat=FMath::Max3(Ax-3341,Side-3540,(Ax+Side-6110)*.7071f);
        float Road=FMath::Max3(L-253-U,U-L-1667,Side-761);
        float Cut=FMath::Min(Seat,Road);
        const float Harbor=1-Ease(514,2240,FMath::Abs(A+406));
        const float Launch=(1-Ease(450,1610,Side))*Ease(1800,2880,A);
        float Shore=FMath::Max(Harbor,Launch);
        float Grade=Ease(0,685,Cut);
        float Distance=Cut+Grade*CoastNoise*(1-Shore*.77f)*Ease(823,1980,Side);
        float Dip=Ease(0,1160+2410*Shore+Ease(1770,2950,A)*190,Distance);
        float Head=FMath::Lerp(Level,Depth-192*Ease(760,2300,Cut)+Pebbles*.52f,Dip);
        Head+=Grade*Pebbles*(1-.83f*Shore)*(1-Ease(1460,3100,Cut));
        float Strength=1-Ease(3200,6540,Cut);
        if(U<L) Strength=FMath::Max(Strength,1-Ease(800,1710,Side))*Ease(L-2060,L-1240,U);
        H=FMath::Lerp(H,Head,Strength);
        // Undisturbed sill at the edge, with water under the first pier.
        if(Side<2000)
        {
            float Edge=FMath::Min(U,L-U);
            if(Edge>0 && Edge<2340)
            {
                float Footing=FMath::Lerp(Level,Depth,Ease(258,1092,Edge));
                H=FMath::Lerp(H,Footing,(1-Ease(780,1920,Side))*(1-Ease(1240,2100,Edge)));
            }
        }
        float Works=FMath::Max3(Lead,Strength,Lane);
        if(Works<=.001f) continue;
        C.H=H;
        float Keep=FMath::Max(1-Ease(0,690,Fore),1-Ease(-65,322,FMath::Min(Shoulder,Road)));
        if(U>0 && U<L) Keep=FMath::Max(Keep,1-Ease(983,1288,Side));
        C.Urban=FMath::Max(C.Urban,uint8(255*Keep));
        C.Soil=FMath::Max(C.Soil,uint8(Works*(152+58*Keep)));
        C.Hay=FMath::Max(C.Hay,uint8(Works*81));
        C.Rock=uint8(FMath::Lerp(C.Rock/255.f,.44f*(1-.67f*Shore)*(1-Keep),Works)*255);
        float Paving=FMath::Max(1-Ease(-230,80,Fore),1-Ease(-380,80,Shoulder));
        C.Reserved=FMath::Max(C.Reserved,uint8(176*Paving));
    }
}

void FIsland::LinkBattery()
{
    const FSite& S=Sites[Strait.Site];
    FVector Source=Strait.At(-4760,0,-8);
    FVector Join=Source;
    double Best=MAX_dbl;
    for(int Id=TownRoadCount;Id<Roads.Num();++Id)
        for(const auto& P:Roads[Id].Path)
        {
            double D=FVector::Dist2D(P,Source);
            double Ht=FMath::Abs(P.Z-Source.Z);
            const auto Dir=(P-Source).GetSafeNormal2D();
            double Score=D+Ht*1.72+FMath::Max(0.,Ht-D*.16)*10+5660*(1+(Dir|S.X));
            if(Score<Best && (Dir|S.X)<.28 && Sample(P).Urban<88) { Best=Score; Join=P; }
        }
    Route(Source,Strait.At(51,0,-8),true);
    if(Best<MAX_dbl && FVector::DistSquared2D(Join,Source)>490*490) Route(Source,Join);
}
