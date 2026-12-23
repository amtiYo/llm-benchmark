#include "Island.h"
#include "Async/ParallelFor.h"

namespace Coast
{
FORCEINLINE float CubicCurve(float V){ V=FMath::Clamp(V,0.f,1.f); return V*V*(3.f-2.f*V); }
FORCEINLINE float BlendRange(float Lo,float Hi,float V){return CubicCurve((V-Lo)/(Hi-Lo));}
FORCEINLINE float GridValue(uint32 X,uint32 Y,uint32 Salt)
{
    uint32 V=X*0x27D4EB2Du+Y*0xb5297a4du+Salt*0x68e31da4u;
    V^=V>>15;
    V*=0x1B56C4E9u;
    V^=V>>13;
    return float(int32(V))*(1.f/2147483648.f);
}
FORCEINLINE uint8 Byte(float V){return uint8(FMath::Clamp(int32(V*255+.5f),0,255));}
}
float FIsland::Noise(float X,float Y,uint32 Salt) const
{
    const int32 I=FMath::FloorToInt(X),J=FMath::FloorToInt(Y);
    const float U=Coast::CubicCurve(X-I), V=Coast::CubicCurve(Y-J);
    Salt+=uint32(Seed);
    float A=Coast::GridValue(I,J,Salt);
    float B=Coast::GridValue(I+1,J,Salt);
    float C=Coast::GridValue(I,J+1,Salt);
    float D=Coast::GridValue(I+1,J+1,Salt);
    return FMath::Lerp(FMath::Lerp(A,B,U),FMath::Lerp(C,D,U),V);
}

// Sample the actual triangles, including the moving rim of a blast crater.
float FIsland::Ground(double X,double Y) const
{
    const float U=float(X/Grid+Center), V=float(Y/Grid+Center);
    if(U<0 || U>=Cells || V<0 || V>=Cells) return -2000;
    const int32 I=int32(U),J=int32(V);
    const float X1=U-I, Y1=V-J;
    const FCell* C=Samples.GetData()+Index(I,J);
    const float A=C->H,B=C[1].H,D=C[Width].H,E=C[Width+1].H;
    return X1+Y1<=1 ? A+(B-A)*X1+(D-A)*Y1 : E+(D-E)*(1-X1)+(B-E)*(1-Y1);
}

FVector FIsland::Normal(const FVector& P) const
{
    constexpr float W=80;
    return FVector(Ground(P.X-W,P.Y)-Ground(P.X+W,P.Y),
                   Ground(P.X,P.Y-W)-Ground(P.X,P.Y+W),W*2).GetSafeNormal();
}

bool FIsland::ClearTerrain(const FVector& A,const FVector& B,float Extra) const
{
    int32 N=FMath::Max(1,FMath::CeilToInt(FVector::Dist2D(A,B)/190.));
    const FVector D=(B-A)/N;
    FVector P=A+D*.5f;
    for(int32 I=0;I<N;++I,P+=D)
        if(Ground(P)>P.Z-Extra) return false;
    return true;
}

void FIsland::Generate(int32 NewSeed)
{
    using namespace Coast;
    Seed=NewSeed;
    Random.Initialize(NewSeed);
    Samples.SetNumUninitialized(Width*Width);
    const float Turn=Random.FRandRange(-PI,PI);
    const float C=FMath::Cos(Turn), S=FMath::Sin(Turn);
    const float Height=Random.FRandRange(.88f,1.18f);
    const float Oval=Random.FRandRange(1.f,1.21f);
    const float A=Random.FRandRange(-PI,PI);
    const float B=Random.FRandRange(-PI,PI);
    const float D=Random.FRandRange(-PI,PI);
    struct FDetail { float X,Y,R; };
    TArray<FDetail> Outcrops,Channels;
    for(int32 K=0;K<11;K++)
    {
        float T=K*2*PI/11+Turn+Random.FRandRange(-.23f,.23f);
        float R=Random.FRandRange(774,1000);
        Outcrops.Add({ R*FMath::Cos(T),R*FMath::Sin(T),Random.FRandRange(51,145) });
    }
    for(int32 K=0;K<4;K++)
    {
        float T=K*2*PI/4+Turn+Random.FRandRange(-.51f,.51f);
        float R=Random.FRandRange(710,930);
        Channels.Add({ R*FMath::Cos(T),R*FMath::Sin(T),Random.FRandRange(108,251) });
    }
    // Domain-warped signed distances give us real coves, beaches, skerries and connected peninsulas.
    ParallelFor(Width,[&](int32 J){
        float Y=Coord(J)*.01f;
        for(int32 I=0;I<Width;++I)
        {
            float X=Coord(I)*.01f;
            FCell& Cell=At(I,J);
            Cell=FCell();
            if(X*X+Y*Y>1160*1160) continue;
            float U=X+Noise(X*.0055f,Y*.0068f,1)*74+Noise(X*.027f,Y*.026f,2)*13;
            float V=Y+Noise(X*.0063f,Y*.0059f,3)*73+Noise(X*.036f,Y*.022f,4)*10;
            float U0=(U*C-V*S)*Oval,V0=(U*S+V*C)/Oval;
            float T=FMath::Atan2(V0,U0);
            float Rim=756+88*FMath::Sin(3*T+A)+84*FMath::Sin(5*T+B)+49*FMath::Sin(8*T+D);
            float Dist=Rim-FMath::Sqrt(U0*U0+V0*V0);
            for(const auto& P:Channels)
            {
                float Len=FMath::Sqrt((U-P.X)*(U-P.X)+(V-P.Y)*(V-P.Y));
                Dist=FMath::Min(Dist,Len-P.R);
            }
            for(const auto& P:Outcrops)
            {
                float Len=FMath::Sqrt((U-P.X)*(U-P.X)+(V-P.Y)*(V-P.Y));
                Dist=FMath::Max(Dist,P.R-Len);
            }
            Dist=FMath::Min3(Dist,1110-FMath::Abs(X),1110-FMath::Abs(Y));
            if(Dist<-145.f) continue;
            float Broad=Noise(U*.0035f,V*.0037f,5);
            float Hills=Noise(U*.0088f,V*.0093f,6);
            float Cuts=1-FMath::Abs(Noise(U*.006f,V*.0062f,7));
            float Rock=Noise(X*.023f,Y*.022f,8);
            float Soil=Noise(X*.0501f,Y*.053f,9);
            float Ripple=Noise(X*.143f,Y*.135f,10);
            float Chip=Noise(X*.337f,Y*.289f,11);
            float Mic=Noise(X*.93f,Y*.81f,112);
            float Dry=Noise(U*.0078f,V*.0071f,12);
            float Ridge=BlendRange(.19f,.89f,Noise(U*.0034f,V*.0049f,15)*.64f+Cuts*.7f+Broad*.52f);
            float Cliff=BlendRange(-.18f,.59f,Noise(U*.0065f,V*.0064f,13)+Hills*.29f);
            float Raised=BlendRange(26,330,Dist);
            float Low=BlendRange(-21,62,Dist);
            float Summit=BlendRange(108,525,Dist);
            float Karst=FMath::Max(Cliff*Low*(1-Raised),Ridge*Raised);
            float Base=Dist*(Dist>=0?.084f:.136f);
            Base=Dist>=0?FMath::Min(Base,17.f)+FMath::Max(0.f,Base-17)*.28f:Base;
            float Z=Base+(Hills*7.f+Broad*7.f)*BlendRange(16,190,Dist);
            Z+=Cliff*(BlendRange(-10,26,Dist)*13.2f+Low*7.9f)*(1-Raised*.74f);
            Z+=Height*(Raised*(13+25*Ridge+15*Broad)+Summit*(13+25*Cuts+14*Ridge));
            Z+=(Rock*4.4f+Soil*1.52f+Ripple*.69f+Chip*.32f)*(Karst*.9f+.25f)*BlendRange(-8,38,Dist);
            Z+=(Soil*.29f+Ripple*.15f+Chip*.095f+Mic*.04f);
            Cell.H=FMath::Max(-20.f,Z)*100;
            Cell.Soil=Byte(.39f+.32f*Dry+.23f*Rock+.16f*Soil+.11f*Ripple+.13f*Ridge);
            Cell.Hay=Byte(.52f+.42f*Dry-.16f*Hills+.12f*Soil+.15f*Rock);
            Cell.Rock=Byte(.055f+.43f*Karst+.2f*Rock+.15f*Chip+.12f*Soil);
        }
    });
    Plan();
    Roadbeds();
    Coat();
}

void FIsland::Grade(FSite Site)
{
    using namespace Coast;
    const float Reach=Site.ExtentX+Site.ExtentY+21000;
    for(int32 J=Bin(Site.Center.Y-Reach);J<=Bin(Site.Center.Y+Reach);++J)
    for(int32 I=Bin(Site.Center.X-Reach);I<=Bin(Site.Center.X+Reach);++I)
    {
        FVector2D L=Site.ToLocal({Coord(I),Coord(J),0});
        float A=FMath::Abs(L.X)-Site.ExtentX;
        float B=FMath::Abs(L.Y)-Site.ExtentY;
        float D=FMath::Max3(A,B,(A+B+750)*.7071f);
        FCell& Cell=At(I,J);
        float Z=Site.Center.Z;
        float Radius=FMath::Clamp(1660.f+float(FMath::Abs(Cell.H-Z))*.97f,1770.f,7460.f);
        float Blend=1-BlendRange(82,Radius,D);
        if(Site.Coastal() && L.X>Site.ExtentX-410)
        {
            float P=L.X-Site.ExtentX+410;
            float Shore=BlendRange(0,730,P);
            Z=FMath::Lerp(Z,-543.f-BlendRange(212,9300,P)*860,Shore);
            float Side=1-BlendRange(0,3520,B);
            Blend=FMath::Max(Blend,Side*(1-BlendRange(9700,17500,P)));
        }
        // A later hamlet can be close to the end of the runway even when a
        // different settlement has the nearest centre. Preserve previous pads
        // and ease this cut into their abutments.
        if(Cell.Urban && D>0) Blend*=1.f-float(Cell.Urban)/255.f;
        if(Blend<=.001f) continue;
        Cell.H=FMath::Lerp(Cell.H,Z,Blend);
        Cell.Urban=FMath::Max(Cell.Urban,Byte(1-BlendRange(0,1220,D)));
        Cell.Soil=Byte(FMath::Lerp(Cell.Soil/255.f,.86f,Blend));
        if(Site.Type!=EPort::Farm && Site.Type!=EPort::Checkpoint && Site.Type!=EPort::Vineyard)
        {
            float Cover=Site.Type==EPort::Lighthouse?.38f:1.f;
            if(Site.Type==EPort::Town || Site.Type==EPort::Marina) Cover=1-BlendRange(2110,3960,FMath::Abs(L.Y));
            if(Site.Type==EPort::Quarry) Cover=.39f;
            Cell.Reserved=FMath::Max(Cell.Reserved,Byte(Cover*(1-BlendRange(-414,251,D))));
        }
        Cell.Rock=Byte((Cell.Rock/255.f)*(1-Blend));
    }
    Sites.Add(Site);
}

int32 FIsland::Nearest(const FVector& P,bool NamedOnly) const
{
    int32 Id=INDEX_NONE;
    double Dist=MAX_dbl;
    for(int32 I=0;I<Sites.Num();++I)
    {
        if(NamedOnly && Sites[I].Name.IsEmpty()) continue;
        double D=FVector::DistSquared2D(P,Sites[I].Center);
        if(D<Dist){ Dist=D; Id=I; }
    }
    return Id;
}

void FIsland::Plan()
{
    Sites.Reset();
    Roads.Reset();
    // Starting at the center, find four approaches to open water. The ports are built
    // perpendicular to the local shore, with a dredged channel and a graded quay.
    float Angle=Random.FRandRange(-180,180);
    const TCHAR* Ports[]={TEXT("NAVAL YARD"),TEXT("SAN VERO"),TEXT("OIL TERMINAL"),TEXT("CAPE LUCIA")};
    const int32 Shift=Random.RandRange(0,3);
    for(int32 K=0;K<4;++K)
    {
        float Heading=Angle+90*K;
        float Best=-MAX_flt;
        FSite Choice;
        for(int32 Try=0;Try<33;++Try)
        {
            FSite S;
            int32 Id=(K+Shift)%4;
            S.Heading=Heading+Random.FRandRange(-25,25);
            S.X=FRotator(0,S.Heading,0).Vector();
            S.Y=FVector(-S.X.Y,S.X.X,0);
            S.Type=EPort(Id);
            S.Name=Ports[Id];
            S.ExtentX=Id==3?3100:5550;
            S.ExtentY=Id==3?3800:(Id==1?7400:6250);
            float Rim=18000;
            for(;Rim<106000;Rim+=430)
                if(Ground(S.X*Rim)<0 && Ground(S.X*(Rim+1200))<0) break;
            S.Center=S.X*(Rim-S.ExtentX+220.f);
            S.Center.Z=245;
            float Score=Random.FRandRange(-8,8)+FMath::Clamp((Rim-42100)/2900,-90.f,9.f);
            for(float V:{-1.f,0.f,1.f})
            {
                float N=Ground(S.At(-1600,V*S.ExtentY));
                Score-=FMath::Abs(N-580)*.008f;
                if(N<50) Score-=9;
                Score-=.03f*FMath::Max(0.f,Ground(S.At(S.ExtentX+8000,V*3300)));
                Score-=.02f*FMath::Max(0.f,Ground(S.At(S.ExtentX+18000,V*3300)));
            }
            if(Rim>98000) Score-=50;
            if(Score>Best){ Best=Score; Choice=S; }
        }
        Grade(Choice);
    }
    // Estimate the usable grade between the *edges* of finished sites.
    // Elevation alone can otherwise put the radio mast on the edge of a
    // precipice directly above its only approach road.
    auto Approach=[&](const FSite& S)
    {
        float Cost=0.f;
        for(const auto& Existing:Sites)
        {
            const FVector Travel=(Existing.Center-S.Center).GetSafeNormal2D();
            auto Span=[&](const FSite& F)
            {
                return FMath::Abs(Travel|F.X)*F.ExtentX+FMath::Abs(Travel|F.Y)*F.ExtentY;
            };
            const float Run=FMath::Max(0.,FVector::Dist2D(S.Center,Existing.Center)-Span(S)-Span(Existing)-320.);
            const float Excess=FMath::Abs(S.Center.Z-Existing.Center.Z)-Run*.229f;
            Cost=FMath::Max(Cost,.070f*Excess);
        }
        return Cost;
    };
    const TCHAR* Inland[]={TEXT("FORT IRIS"),TEXT("QUARRY"),TEXT("BARO"),TEXT("RELAY"),TEXT("ESTATE")};
    // The local X axis is always the main road. Larger districts occupy only
    // gently sloping shelves; the communications post seeks high ground.
    for(int32 K=0;K<5;++K)
    {
        FSite Choice;
        float Best=-MAX_flt;
        for(int32 Try=0;Try<120;++Try)
        {
            FSite S;
            S.Type=EPort(4+K);
            S.Name=Inland[K];
            S.ExtentX=K==2?7000:(K==3?3100:4700);
            S.ExtentY=K==2?5300:(K==3?2600:4300);
            float Rot=Angle+(K+.5f)*72+Random.FRandRange(-32,32);
            float R=Random.FRandRange(29700,61900);
            S.Heading=Rot+90+Random.FRandRange(-26,26);
            S.X=FRotator(0,S.Heading,0).Vector();
            S.Y=FVector(-S.X.Y,S.X.X,0);
            S.Center=Snap(FRotator(0,Rot,0).Vector()*R);
            float Sep=FVector::Dist2D(S.Center,Sites[Nearest(S.Center)].Center);
            float Score=Random.FRandRange(-7,7)+FMath::Clamp((Sep-22000)*.013f,-880.f,14.f);
            if(S.Center.Z<1100) Score-=150;
            float Rough=0;
            for(int32 I=-1;I<=1;++I)
            for(int32 J=-1;J<=1;++J)
                Rough+=FMath::Abs(Ground(S.At(S.ExtentX*I,S.ExtentY*J))-S.Center.Z);
            Score-=Rough*.0062f;
            Score+=S.Center.Z*(K==3?.007f:(K==0?.003f:-.001f));
            S.Center.Z=FMath::Max(S.Center.Z,460.);
            Score-=Approach(S);
            if(Score>Best){ Best=Score; Choice=S; }
        }
        Grade(Choice);
    }
    {
        FSite Air;
        float Best=-MAX_flt;
        for(int32 Try=0;Try<66;++Try)
        {
            FSite S;
            S.Type=EPort::Airfield;
            S.Name=TEXT("VEGA FIELD");
            S.Heading=Random.FRandRange(-180,180);
            S.X=FRotator(0,S.Heading,0).Vector();
            S.Y=FVector(-S.X.Y,S.X.X,0);
            S.ExtentX=15100;
            S.ExtentY=5180;
            S.Center=Snap(FVector(Random.FRandRange(-8500,8500),Random.FRandRange(-8500,8500),0));
            float Rough=0;
            for(int32 I=-3;I<=3;++I)
            for(int32 J=-1;J<=1;++J)
                Rough+=FMath::Abs(Ground(S.At(S.ExtentX*I/3.f,S.ExtentY*J))-S.Center.Z);
            float Sep=FVector::Dist2D(S.Center,Sites[Nearest(S.Center)].Center);
            float Score=Random.FRandRange(-8,8)-Rough*.003f+FMath::Clamp((Sep-28000)*.01f,-1200.f,8.f);
            Score-=Approach(S);
            if(Score>Best){ Best=Score; Air=S; }
        }
        Grade(Air);
    }
    // Reserve a fifth, deep berth. Survey the whole coast so that it can
    // fill a wide gap between two towns instead of always pointing east.
    // The full ramp, hull and an approach from open water must fit, too.
    {
        FRandomStream Surveyor(Seed^0x39c59f1b);
        FSite Choice;
        float Best=-MAX_flt;
        for(int J=0;J<241;++J)
        {
            FSite S;
            S.Name=TEXT("PORTO ALBA");
            S.Type=EPort::Ferry;
            S.Heading=FRotator::NormalizeAxis(Angle+J*360.f/241+Surveyor.FRandRange(-.61,.61));
            S.X=FRotator(0,S.Heading,0).Vector();
            S.Y=FVector(-S.X.Y,S.X.X,0);
            S.ExtentX=7150.f;
            S.ExtentY=6930.f;
            float Rim=38800;
            for(;Rim<97800;Rim+=397)
                if(Ground(S.X*Rim)<0 && Ground(S.X*(Rim+2240))<-65) break;
            S.Center=S.X*(Rim-S.ExtentX+220.f);
            S.Center.Z=271.;
            float Score=Surveyor.FRandRange(-12.f,12.f);
            for(const auto& Existing:Sites)
            {
                auto Distance=FVector::Dist2D(S.Center,Existing.Center);
                const float Desired=Existing.Type==EPort::Airfield?31700.f:23400.f;
                Score-=FMath::Max(0.,Desired-Distance)*.28;
                Score-=FMath::Max(0.,25700.-Distance)*.021;
            }
            for(float Side:{-1.f,0.f,1.f})
            {
                float N=Ground(S.At(-1941,Side*5510));
                Score-=FMath::Abs(N-502)*.009f;
                if(N<50) Score-=13;
                for(float D:{8750.f,13250.f,17640.f,20650.f})
                    Score-=.037f*FMath::Max(0.f,Ground(S.At(D,Side*2110))+225.f);
                if(Ground(S.At(-9110,Side*3760))<171) Score-=22;
            }
            if(Rim>97000) Score-=49;
            if(Score>Best) {Best=Score; Choice=S;}
        }
        Grade(Choice);
    }

    Causeway(Angle);
    // Miralba's rear court looks towards the open water. Give it a shelf
    // above the beach with enough dry ground inland for both access roads.
    {
        FRandomStream Surveyor(Seed^0x785aed91);
        FSite Choice;
        float Best=-MAX_flt;
        for(int J=0;J<576;++J)
        {
            FSite S;
            S.Name=TEXT("MIRALBA");
            S.Type=EPort::Resort;
            float Bearing=Angle+J*360.f/576;
            S.Heading=FRotator::NormalizeAxis(Bearing+180+Surveyor.FRandRange(-24,24));
            S.X=FRotator(0,S.Heading,0).Vector();
            S.Y=FVector(-S.X.Y,S.X.X,0);
            S.ExtentX=5460;
            S.ExtentY=5270;
            auto Out=FRotator(0,Bearing,0).Vector();
            float Rim=41700;
            for(;Rim<98000;Rim+=623)
                if(Ground(Out*Rim)<0 && Ground(Out*(Rim+2300))<54) break;
            const auto Place=Out*(Rim-Surveyor.FRandRange(8520.f,22800.f));
            S.Center=Snap(Place);
            const float Native=S.Center.Z;
            S.Center.Z=FMath::Clamp(S.Center.Z,474.,3810.);
            float Score=Surveyor.FRandRange(-7.f,7.f);
            Score-=FMath::Abs(Native-1440.f)*.014f+FMath::Max(0.f,372.f-Native)*1.13f;
            Score-=Approach(S);
            for(const auto& Existing:Sites)
            {
                const auto Q=Existing.ToLocal(S.Center);
                const double U=FMath::Max(0.,FMath::Abs(Q.X)-Existing.ExtentX);
                const double V=FMath::Max(0.,FMath::Abs(Q.Y)-Existing.ExtentY);
                const double Gap=FMath::Sqrt(U*U+V*V);
                Score-=FMath::Max(0.,15330.-Gap)*.77+FMath::Max(0.,18280.-Gap)*.033;
                if(Existing.Coastal() && Q.X>0 && Q.X<30400 && FMath::Abs(Q.Y)<15200) Score-=1800;
            }
            auto Dist=FVector::Dist2D(S.Center,FMath::ClosestPointOnSegment(S.Center,
                Strait.At(-5810),Strait.At(Strait.Length()+FStrait::Throat)));
            Score-=FMath::Max(0.,21960.-Dist);
            for(float V:{-4250.f,0.f,4250.f})
            {
                const double Shore=Ground(S.At(-4550,V));
                const double Lane=Ground(S.At(4280,V));
                const double Shelf=Ground(S.At(264,V));
                const double View=Ground(S.At(-17100,V));
                Score-=.008*FMath::Abs(Shore-S.Center.Z)+.013*FMath::Abs(Lane-S.Center.Z)+.01*FMath::Abs(Shelf-S.Center.Z);
                Score-=FMath::Max(0.,210.-Lane)*.088+FMath::Max(0.,260.-Shore)*.024;
                Score-=FMath::Max(0.,View+46.)*.011;
            }
            if(Score>Best){ Best=Score; Choice=S; }
        }
        Grade(Choice);
    }
    for(int32 I=0;I<12;++I)
    {
        for(int32 Try=0;Try<96;++Try)
        {
            float Rot=Random.FRandRange(-180,180);
            FSite S;
            S.Type=I==1 ? EPort::Hospital : (I%3?EPort::Farm:EPort::Checkpoint);
            S.Heading=Random.FRandRange(-180,180);
            S.X=FRotator(0,S.Heading,0).Vector();
            S.Y=FVector(-S.X.Y,S.X.X,0);
            S.ExtentX=1820;
            S.ExtentY=1630;
            if(S.Type==EPort::Hospital)
            {
                S.Name=TEXT("FIELD HOSPITAL");
                S.ExtentX=3040;
                S.ExtentY=2260;
            }
            S.Center=Snap(FRotator(0,Rot,0).Vector()*Random.FRandRange(20600,80300));
            if(S.Center.Z<395 || Normal(S.Center).Z<.97) continue;
            const auto& Near=Sites[Nearest(S.Center,false)];
            if(FVector::Dist2D(S.Center,Near.Center)<FMath::Max(Near.ExtentX,Near.ExtentY)+10800) continue;
            bool Intrudes=false;
            for(const auto& Existing:Sites)
            {
                const auto Q=Existing.ToLocal(S.Center);
                const double U=FMath::Max(0.,FMath::Abs(Q.X)-Existing.ExtentX);
                const double V=FMath::Max(0.,FMath::Abs(Q.Y)-Existing.ExtentY);
                const double Margin=(S.Type==EPort::Hospital?3890.:2530.)+
                    FMath::Clamp(1520.+FMath::Abs(Existing.Center.Z-S.Center.Z)*1.14,2110.,6280.);
                if(U*U+V*V<Margin*Margin) {Intrudes=true;break;}
            }
            const auto Axis=Sites[Strait.Site].X;
            FVector Relative=S.Center-Strait.Landing;
            if((Relative|Axis)>-12390 && (Relative|Axis)<Strait.Length() && FMath::Abs(Relative|Sites[Strait.Site].Y)<11900) continue;
            if(Intrudes || Approach(S)>41.f) continue;
            if(S.Type==EPort::Hospital)
            {
                // Face the nearest large settlement. Leave a broad turnout
                // at the front for the ambulance and arriving patrols.
                S.Heading=(Near.Center-S.Center).Rotation().Yaw;
                S.X=FRotator(0,S.Heading,0).Vector();
                S.Y=FVector(-S.X.Y,S.X.X,0);
            }
            Grade(S);
            break;
        }
    }

    auto End=[&](int32 Id,const FVector& To)
    {
        const auto& S=Sites[Id];
        float Sign=S.Coastal() || ((To-S.Center)|S.X)<0 ? -1.f:1.f;
        return S.At(Sign*(S.ExtentX+480.f),0);
    };
    for(int32 I=0;I<TownRoadCount;++I)
    {
        const auto& S=Sites[I];
        Route(S.At(-S.ExtentX-460,0),S.At(S.ExtentX-(S.Coastal()?1320.f:-460.f),0),true);
    }
    auto Link=[&](int32 I,int32 J)
    {
        Route(End(I,Sites[J].Center),End(J,Sites[I].Center));
    };
    for(int32 K:{0,1,2,3,10})
    {
        int32 To=4;
        for(int32 J=5;J<9;J++)
            if(FVector::DistSquared2D(Sites[K].Center,Sites[J].Center)<FVector::DistSquared2D(Sites[K].Center,Sites[To].Center)) To=J;
        Link(K,To);
    }
    for(int32 K=4;K<9;++K)
    {
        Link(K,K==8?4:K+1);
        if(K%2==0) Link(K,9);
    }
    for(const auto& S:Sites) if(S.Type==EPort::Hospital)
    {
        FVector Apron=S.At(2410,0);
        FVector Join=Apron;
        double Best=MAX_dbl;
        for(int32 Id=TownRoadCount;Id<Roads.Num();++Id)
            for(const auto& P:Roads[Id].Path)
            {
                const FVector T=(P-Apron).GetSafeNormal2D();
                const double RoadRun=FVector::Dist2D(P,Apron);
                const double Height=FMath::Abs(P.Z-Apron.Z);
                const double Score=RoadRun+3700*(1-(T|S.X))+Height*2+FMath::Max(0.,Height-.16*RoadRun)*7.;
                if(Score<Best && (T|S.X)>.13 && Sample(P).Urban<89){ Best=Score; Join=P; }
            }
        FVector EndOfApron=S.At(S.ExtentX+480,0);
        Route(Apron,EndOfApron,true);
        if(Best<MAX_dbl && FVector::DistSquared2D(Join,EndOfApron)>509*509)
            Route(EndOfApron,Join);
        break;
    }
    LinkBattery();
    LinkResort();
}

// Resolve the actual centerline at junctions. The nearest grid cell alone
// may represent the other branch or be more than a metre off the shoulder.
float FIsland::LaneDistance(FVector P) const
{
    const int X0=FMath::Clamp(FMath::FloorToInt(P.X/Grid+Center),0,Cells-1);
    const int Y0=FMath::Clamp(FMath::FloorToInt(P.Y/Grid+Center),0,Cells-1);
    double D2=8000.*8000.;
    const FCell* Last=nullptr;
    for(int X=X0;X<=X0+1;++X) for(int Y=Y0;Y<=Y0+1;++Y)
    {
        const auto& C=At(X,Y);
        if(!Roads.IsValidIndex(C.Route) || (Last && Last->Route==C.Route && Last->Segment==C.Segment)) continue;
        Last=&C;
        const auto& Curve=Roads[C.Route].Path;
        for(int J=FMath::Max(1,int(C.Segment)-1);J<=int(C.Segment)+1 && J<Curve.Num();++J)
        {
            auto V=Curve[J]-Curve[J-1];
            V.Z=0;
            auto Diff=P-Curve[J-1];
            const double T=FMath::Clamp((V|Diff)/FMath::Max(.01,V.SizeSquared()),0.,1.);
            D2=FMath::Min(D2,(Diff-V*T).SizeSquared2D());
        }
    }
    return FMath::Sqrt(D2);
}
void FIsland::Route(FVector A,FVector B,bool Local)
{
    using namespace Coast;
    TArray<FVector> Path;
    Path.Add(A);
    if(!Local && FVector::Dist2D(A,B)>1600)
    {
        constexpr int32 Hop=8,Side=Cells/Hop+1;
        auto Project=[](FVector P)
        {
            int32 U=FMath::RoundToInt(float(Bin(P.X))/Hop);
            int32 V=FMath::RoundToInt(float(Bin(P.Y))/Hop);
            return U+V*Side;
        };
        auto Point=[&](int32 Id)
        {
            return FVector(Coord(Id%Side*Hop),Coord(Id/Side*Hop),At(Id%Side*Hop,Id/Side*Hop).H);
        };
        const int32 Start=Project(A), Goal=Project(B);
        struct FOption { float Merit; int32 Key; bool operator<(const FOption& Other) const{return Merit<Other.Merit;} };
        TArray<FOption> Queue;
        TArray<int32> Prev;
        Prev.Init(-1,Side*Side);
        TArray<float> G;
        G.Init(MAX_flt,Side*Side);
        G[Start]=0;
        Queue.HeapPush(FOption{0,Start});
        while(!Queue.IsEmpty())
        {
            FOption Cur;
            Queue.HeapPop(Cur,EAllowShrinking::No);
            if(Cur.Key==Goal) break;
            int32 X=Cur.Key%Side,Y=Cur.Key/Side;
            FVector P=Point(Cur.Key);
            for(int32 DJ=-1;DJ<=1;++DJ)
            for(int32 DI=-1;DI<=1;++DI)
            {
                if((DI==0 && DJ==0) || X+DI<1 || Y+DJ<1 || X+DI>=Side-1 || Y+DJ>=Side-1) continue;
                int32 Next=Cur.Key+DI+Side*DJ;
                float W=DI*DJ==0?1.f:1.414214f;
                if(G[Next]<G[Cur.Key]+W*.62f) continue;
                FVector Q=Point(Next);
                const auto& C=At((X+DI)*Hop,(Y+DJ)*Hop);
                float HZ=float(Q.Z-P.Z)/(Hop*Grid*W);
                float Slope=FMath::Abs(HZ);
                float Cost=1+14.f*HZ*HZ+FMath::Max(0.f,Slope-.178f)*30;
                if(Prev[Cur.Key]>=0)
                {
                    FVector Back=P-Point(Prev[Cur.Key]);
                    Cost+=.47f*(1.f-float(Back.GetSafeNormal2D()|(Q-P).GetSafeNormal2D()));
                }
                if(Q.Z<420) Cost+=1.2f;
                if(Q.Z<155) Cost+=40;
                if(C.Urban>34) Cost+=C.Urban<226?10.f:104.f;
                if(C.Road<538) Cost*=.672f;
                float Score=G[Cur.Key]+Cost*W;
                if(Score>=G[Next]) continue;
                G[Next]=Score;
                Prev[Next]=Cur.Key;
                Queue.HeapPush(FOption{Score+float(FVector::Dist2D(Q,B))/(Grid*Hop),Next});
            }
        }
        TArray<FVector> Back;
        for(int32 Id=Prev[Goal];Id!=-1 && Id!=Start;Id=Prev[Id])
            Back.Add(Point(Id));
        for(int32 K=Back.Num()-1;K>=0;--K) Path.Add(Back[K]);
    }
    Path.Add(B);
    if(!Local)
    {
        // Relax the 12 m compass grid into flowing bends. A protected band
        // keeps the path off finished buildings and out of tidal water.
        TArray<FVector> Next=Path;
        for(int Pass=0;Pass<6;++Pass)
        {
            for(int32 I=1;I<Path.Num()-1;++I)
            {
                const FVector Mid=.5*(Path[I-1]+Path[I+1]);
                const FVector Candidate=FMath::Lerp(Path[I],Mid,.54);
                const auto& Cell=Sample(Candidate);
                const auto& Here=Sample(Path[I]);
                if(Cell.Urban>82 && Cell.Urban>Here.Urban) Next[I]=Path[I];
                else if(Cell.H<185 && Cell.H<Here.H) Next[I]=Path[I];
                else if(Here.Road<195 && Cell.Road>290) Next[I]=Path[I];
                else Next[I]=Candidate;
            }
            Swap(Path,Next);
        }
    }
    for(int32 Pass=0;Pass<4;Pass++)
    {
        TArray<FVector> Smoothed;
        Smoothed.Add(Path[0]);
        for(int32 I=1;I<Path.Num();++I)
        {
            Smoothed.Add(FMath::Lerp(Path[I-1],Path[I],.25));
            Smoothed.Add(FMath::Lerp(Path[I-1],Path[I],.75));
        }
        Smoothed.Add(Path.Last());
        Path=MoveTemp(Smoothed);
    }
    FTrack Track;
    Track.Path.Add(Path[0]);
    for(int32 I=1;I<Path.Num()-1;++I)
        if(FVector::DistSquared2D(Track.Path.Last(),Path[I])>460*460 && FVector::DistSquared2D(Path[I],B)>300*300)
            Track.Path.Add(Path[I]);
    Track.Path.Add(Path.Last());
    Path=Track.Path;
    float Length=0;
    Track.Station.Add(0.f);
    constexpr float Margin=2260.f;
    for(int32 I=1;I<Path.Num();++I)
    {
        const FVector PrevP=Path[I-1],P=Path[I];
        float Len=FMath::Max(.01f,float(FVector::Dist2D(PrevP,P)));
        Track.Station.Add(Length+Len);
        const FVector Dir=(P-PrevP)/Len;
        for(int32 Y=Bin(FMath::Min(P.Y,PrevP.Y)-Margin);Y<=Bin(FMath::Max(P.Y,PrevP.Y)+Margin);++Y)
        for(int32 X=Bin(FMath::Min(P.X,PrevP.X)-Margin);X<=Bin(FMath::Max(P.X,PrevP.X)+Margin);++X)
        {
            double U=Coord(X)-PrevP.X,V=Coord(Y)-PrevP.Y;
            float T=FMath::Clamp(float(U*Dir.X+V*Dir.Y),0.f,Len);
            float D2=FMath::Square(U-Dir.X*T)+FMath::Square(V-Dir.Y*T);
            if(D2>=Margin*Margin) continue;
            FCell& C=At(X,Y);
            if(C.Road*C.Road<=D2) continue;
            C.Road=FMath::Sqrt(D2);
            C.Along=.01f*(Length+T);
            C.Side=(Dir.X*V-Dir.Y*U)<0?-C.Road:C.Road;
            C.Route=uint8(Roads.Num());
            C.Segment=uint16(I);
        }
        Length+=Len;
    }
    Roads.Add(MoveTemp(Track));
}

void FIsland::Coat()
{
    using namespace Coast;
    ParallelFor(Width,[&](int32 Y)
    {
        for(int32 X=0;X<Width;++X)
        {
            FCell& C=At(X,Y);
            if(C.H<-90) continue;
            float North=H(X+1,Y), South=H(X-1,Y), East=H(X,Y+1), West=H(X,Y-1);
            float Slope=FMath::Sqrt(FMath::Square(North-South)+FMath::Square(East-West))/(2*Grid);
            float Basin=(North+South+East+West-4*C.H)/Grid;
            if(C.Road>530)
                C.Rock=Byte(FMath::Max(C.Rock/255.f,BlendRange(.31f,.68f,Slope)));
            C.Occlusion=Byte(1-FMath::Clamp(Basin*.31f,0.f,.44f));
        }
    });
}

void FIsland::Shade(FVector P,float Radius,float Amount,bool Far)
{
    for(int32 Y=Bin(P.Y-Radius);Y<=Bin(P.Y+Radius);++Y)
    for(int32 X=Bin(P.X-Radius);X<=Bin(P.X+Radius);++X)
    {
        float D2=FMath::Square(Coord(X)-P.X)+FMath::Square(Coord(Y)-P.Y);
        if(D2>=Radius*Radius) continue;
        float K=1-D2/(Radius*Radius);
        FCell& C=At(X,Y);
        uint8& Value=Far?C.Shade:C.Occlusion;
        Value=FMath::Min(Value,Coast::Byte(1-Amount*K*K));
    }
}

void FIsland::Carve(FVector Point,float Radius,float Power)
{
    using namespace Coast;
    const float Bounds=Radius*1.35f;
    for(int32 Y=Bin(Point.Y-Bounds);Y<=Bin(Point.Y+Bounds);++Y)
    for(int32 X=Bin(Point.X-Bounds);X<=Bin(Point.X+Bounds);++X)
    {
        const float Dist=FMath::Sqrt(FMath::Square(Coord(X)-Point.X)+FMath::Square(Coord(Y)-Point.Y));
        const float T=Dist/Radius+.053f*GridValue(X,Y,Seed);
        if(T>1.3f) continue;
        FCell& C=At(X,Y);
        const float Delta=Power*(.16f*BlendRange(.65f,.91f,T)*(1-BlendRange(.93f,1.3f,T))-(1-BlendRange(.0f,.88f,T)));
        C.H=FMath::Max(C.H+Delta,-2000.f);
        C.Burn=FMath::Max(C.Burn,Byte((1-BlendRange(.64f,1.3f,T))*.92f));
        C.Occlusion=FMath::Min(C.Occlusion,Byte(.59f+.38f*T));
        C.Soil=FMath::Max(C.Soil,C.Burn);
    }
    for(int32 Y=Bin(Point.Y-Bounds-2*Grid)/TileSize;Y<=Bin(Point.Y+Bounds+2*Grid)/TileSize;++Y)
    for(int32 X=Bin(Point.X-Bounds-2*Grid)/TileSize;X<=Bin(Point.X+Bounds+2*Grid)/TileSize;++X)
        if(X<Count && Y<Count && Tiles.IsValidIndex(X+Y*Count)) Tiles[X+Y*Count].bUpdate=true;
}

float FIsland::Swell(FVector P,float T)
{
    return 9*FMath::Sin(float(P.X*.0043+P.Y*.0021)-T*1.53f)
        +5*FMath::Sin(float(P.X*-.008+P.Y*.0037)+T*2.28f)
        +3*FMath::Cos(float(P.X*.0105+P.Y*.013)+T*3.13f);
}
