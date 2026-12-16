#include "TideWorld.h"
#include "MarinePoses.h"
#include "Math/RotationMatrix.h"

namespace Tide
{
void FMatch::Inlets()
{
    Whales.Reset();Plumes.Reset();Moorings.Reset();
    FRandomStream Survey(NoiseBits(Seed+0x9aca007du));
    auto Random=[&](double A,double B){return Mix(A,B,Survey.FRand());};
    TArray<int32> Near;
    for(const auto& S:Sites)
    {
        if(!S.Port&&S.Type!=8&&S.Type!=9&&S.Type!=10&&S.Type!=11)continue;
        V F=S.Type==11?-S.Axis:S.Port||S.Type==9?S.Axis:S.Pos.GetSafeNormal2D();
        V Outer=Flat(S.Pos)+F*(S.Port?S.Size+24.:S.Type==11?51.:S.Type==9?37.:7.);
        // Place salvage just beyond the shallows on a patch large enough for
        // a swimmer to circle. One channel should be visible from each pier.
        double Best=-1.e6;
        V Choice=V::ZeroVector;
        for(int I=0;I<76;++I)
        {
            V Q=Ground(Outer+Rot(V(Random(10.,79.),Random(-38.,38.),0.),F));
            if(Q.Z> -2.96||Q.Z< -11.9||Normal(Q).Z<.954)continue;
            if(FMath::Abs(Q.X)>1120.||FMath::Abs(Q.Y)>1120.)continue;
            Collect(Q,4.27,Near);if(!Near.IsEmpty())continue;
            bool Open=true;
            for(int Id:Moorings)if(V::Dist2D(Q,Items[Id].P)<56.)Open=false;
            if(!Open)continue;
            double Score=Random(0.,2.8)-FMath::Abs(Q.Z+5.88)*.71-V::Dist2D(Outer,Q)*.041;
            if(Score>Best){Best=Score;Choice=Q;}
        }
        if(Best>-1.e5)
        {
            int Box=PlaceBuilding(TEXT("chest"),Choice,AngleTo(F),false);
            if(Box>=0)
            {
                Moorings.Add(Items.Num());
                SpawnItem(ELoot::Case,Choice+Z(.29),Survey.RandRange(0,4),2,1);
                Items.Last().Part=Buildings[Box].Parts[0];Items.Last().Sunken=true;
            }
        }
        // Survey a swept area large enough for the nose, roll and flukes.
        // Passages are paired and staggered, so one breach never cues another.
        if(Whales.Num()>=8)continue;
        Best=-1.e6;
        V Course=V::ForwardVector;
        for(int I=0;I<118;++I)
        {
            V Out=Dir(AngleTo(F)+Random(-68.,68.));
            V Q=Outer+Out*Random(80.,275.);
            if(FMath::Abs(Q.X)>1078.||FMath::Abs(Q.Y)>1078.||Height(Q)>-15.9)continue;
            V Across=Side(Out);
            bool Open=true;
            for(const auto& Pod:Whales)
                if(V::Dist2D(Pod.Mid,Q)<212.){Open=false;break;}
            if(!Open)continue;
            for(int J=-5;J<=7&&Open;++J)
            {
                V P=Q+Across*(J*10.);
                if(Height(P)>-15.1||Height(P+Out*6.)>-14.9||Height(P-Out*6.)>-14.9||Height(P-Out*17.)>-8.5)Open=false;
            }
            if(!Open)continue;
            Collect(Q,65.,Near);if(!Near.IsEmpty())continue;
            double Score=Random(0.,21.)-V::Dist2D(Outer,Q)-.27*Q.Size2D();
            if(Score>Best){Best=Score;Choice=Q;Course=Across;}
        }
        if(Best> -1.e5)
        {
            double Side0=Survey.FRand()>.5?1.:-1.;
            FPassage& Pod=Whales.AddDefaulted_GetRef();
            Pod.Mid=Choice;Pod.Axis=Course*Side0;
            Pod.Side=-Side0;
            Pod.Start=Random(1.7,56.);Pod.Period=Random(78.,111.);
        }
    }
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE ocean %d submerged cases, %d whale passages"),Moorings.Num(),Whales.Num());
}

namespace
{
void DrawShoals(FMatch& Match)
{
    const V Eye=Match.Look.P,Forward=Match.Look.Angles.Vector();
    const double Now=Match.Time;
    const uint32 SeedBits=uint32(Match.Seed)*0x365cf961u;
    const bool Low=Match.Options.Detail==0;
    const double Range=Low?27.:41.;
    V Marker=V::ZeroVector;
    double Closest=79.;
    for(int Id:Match.Moorings)
    {
        V P=Match.Items[Id].P;
        double D=V::Dist(P,Eye);
        if(D<Closest){Closest=D;Marker=P;}
    }
    const bool Nearby=Closest<79.;
    const bool ReefReady=Match.Scene.Models.Contains(FName(MarinePoses::Reef(0)));
    TArray<int32> Near;
    auto Scatter=[&](V P,uint32 Key,double Boost)
    {
        V Offset=P-Eye;
        double D2=Offset.SizeSquared();
        if(D2>Range*Range||(Offset|Forward)<-2.7||P.Z> -1.57||P.Z< -26.)return;
        if(Nearby&&V::DistSquared2D(P,Marker)<2.35*2.35)return;
        V Normal=Match.Normal(P);
        if(Normal.Z<.78)return;
        Match.Collect(P,.7,Near);
        if(!Near.IsEmpty())return;
        double D=FMath::Sqrt(D2);
        double Scale=(.55+Hash(Key)*.77)*Boost*Step(Range,Range*.81,D)*Step(-1.57,-3.15,P.Z);
        if(Scale<.145||!ReefReady)return;
        int Variant=FMath::Min(5,int(Hash(Key+1)*6.));
        if(P.Z< -13.)Variant=4+int(Hash(Key+11)*2.);
        FQuat Pose=FRotationMatrix::MakeFromZX(Normal,Dir(Hash(Key+2)*360.)).ToQuat();
        constexpr double Heights[]={1.26,.71,1.34,.66,1.86,.81};
        double SizeZ=FMath::Min(Scale*(.82+.38*Hash(Key+3)),(-P.Z-.27)/Heights[Variant]);
        Match.Show(MarinePoses::Reef(Variant),T(Pose,P-Z(.063*Scale),V(Scale,Scale,SizeZ)));
    };
    constexpr double Size=3.24;
    int IX=FMath::RoundToInt(Eye.X/Size),IY=FMath::RoundToInt(Eye.Y/Size);
    int Half=FMath::CeilToInt(Range/Size);
    for(int J=IY-Half;J<=IY+Half;++J)for(int I=IX-Half;I<=IX+Half;++I)
    {
        uint32 S=NoiseBits(uint32(I)*0xd2162bf1u+uint32(J)*0xea431d23u+SeedBits);
        V At=Match.Ground(V((I+Hash(S))*Size,(J+Hash(S+1))*Size,0.));
        if(At.Z> -1.57||At.Z< -26.)continue;
        double Patch=.27+.24*FMath::Sin(At.Y*.29+At.X*.23)+.25*FMath::Cos(At.X*.48+At.Y*.061);
        if(Nearby&&V::DistSquared2D(At,Marker)<12.*12.)Patch+=.17;
        if(Hash(S+3)>Patch)continue;
        Scatter(At,S+11,1.14);
        if(Hash(S+4)<.37)Scatter(Match.Ground(At+Dir(S%360)*1.24),S+21,.89);
    }
    if(Nearby)
    {
        for(int I=0;I<19;++I)
        {
            uint32 S=SeedBits+I*561u;
            V At=Match.Ground(Marker+Dir(I*137.506+Hash(S)*16.)*(3.28+Hash(S+1)*6.3));
            Scatter(At,S+3,I%4==0?1.57:1.04);
        }
    }

    // Fish follow continuous curves in island space. The shared turn is
    // delayed along the shoal, and a passing swimmer parts the formation.
    auto School=[&](V At,uint32 Key,int Species,int Count,double Radius0,double Depth)
    {
        if(V::DistSquared(At,Eye)>FMath::Square(Range+Radius0))return;
        double Rate=(Species==3?1.46:.77)*(1.+.53*Hash(Key+1))/Radius0;
        double Wave=Now*Rate+Hash(Key+2)*6.283;
        V U=Dir(Hash(Key+3)*360.),W=Side(U);
        for(int I=0;I<Count;++I)
        {
            uint32 K=Key+I*131u;
            double A=Wave-(I+Hash(K+1)*1.59)*.72/Radius0;
            double Sin,Cos;FMath::SinCos(&Sin,&Cos,A);
            double Flap=Now*(9.4+4.4*Hash(K+9))+Hash(K+5)*6.28;
            double Width=Radius0+(Hash(K+4)-.5)*2.12;
            V P=At+U*(Cos*Width)+W*(Sin*Width*.682+.34*FMath::Sin(2.*A));
            V Dir0=U*(-Sin*Width)+W*(Cos*Width*.682+.68*FMath::Cos(A*2.));
            double Deep=-Match.Height(P);
            if(Deep<1.53)continue;
            double H=Depth+(Hash(K+3)-.5)*1.87+.28*FMath::Sin(.82*Now+A+I*.2);
            P.Z=-FMath::Clamp(H,.93,Deep-.51);
            V D=P-Eye;
            if((Forward|D)<-.74)continue;
            double Dist=D.Size();
            if(Dist>Range*.89)continue;
            double Avoid=Step(3.12,.16,Dist);
            if(Avoid>0.)
            {
                V Split=D.GetSafeNormal2D();
                P+=Split*(1.84*Avoid);
                Dir0+=Split*(Avoid*1.6*Radius0);
                if(Match.Height(P)>P.Z-.28)continue;
            }
            double Scale=(.83+Hash(K+7)*.64)*Step(Range*.89,Range*.63,Dist)*Step(1.54,2.4,Deep);
            if(Scale<.18)continue;
            R Attitude=Dir0.Rotation();
            Attitude.Pitch=5.*FMath::Sin(A-Now*.71)+4.*FMath::Cos(Flap*.11);
            Attitude.Roll=8.*FMath::Cos(A+I*.21);
            T Pose(Attitude,P,V(Scale));
            MarinePoses::Fish(Species,Flap,Dist,[&](const TCHAR* Name,const T& Shape){Match.Show(Name,Shape*Pose);});
        }
    };
    if(Nearby)
    {
        School(Marker,SeedBits,3,Low?12:22,6.17,-Marker.Z*.35);
        School(Marker,SeedBits+3418u,0,6,3.8,-Marker.Z*.66);
        School(Marker,SeedBits+133u,1,Low?6:9,5.6,-Marker.Z*.57);
        School(Marker,SeedBits+7562u,2,5,4.7,-Marker.Z*.81);
    }
    int TileX=FMath::RoundToInt(Eye.X/27.),TileY=FMath::RoundToInt(Eye.Y/27.);
    for(int J=TileY-2;J<=TileY+2;++J)for(int I=TileX-2;I<=TileX+2;++I)
    {
        uint32 S=NoiseBits(uint32(I)*0xcd85a415u+uint32(J)*0xd6123201u+SeedBits);
        V P=Match.Ground(V((I+Hash(S)-.5)*27.,(J+Hash(S+1)-.5)*27.,0.));
        if(P.Z> -2.54||Hash(S+5)<.29||(Nearby&&V::Dist2D(P,Marker)<14.))continue;
        School(P,S+21,S%4,7+int(Hash(S+4)*8.),6.+Hash(S+3)*6.,FMath::Min(10.,-P.Z*.49));
    }
}
}

void FMatch::DrawOceanLife()
{
    Plumes.Reset();
    const bool Under=Look.P.Z<.14;
    if(Look.P.Z<.036||(Look.P.Z<23.&&Scene.Refraction))
        DrawShoals(*this);
    for(int Id:Moorings)
    {
        const auto& Box=Items[Id];
        if(!Box.Active||V::DistSquared(Box.P,Look.P)>584.*584.)continue;
        V P=Flat(Box.P);
        double Wave=Waves(P);
        R Orientation(3.*FMath::Sin(Real*1.52+Id*.19),Id*37.,4.22*FMath::Cos(Real*1.74+Id));
        Show(TEXT("float_sonar"),T(Orientation,P+Z(Wave)));
    }
    for(int J=0;J<Whales.Num();++J)
    {
        auto& Pod=Whales[J];
        double U=Time-Pod.Start;
        if(U>0.)U=FMath::Fmod(U,Pod.Period);
        const double Previous=Pod.Age;
        Pod.Age=U;
        if(U<.0||U>=28.)continue;
        double Distance=V::Dist(Look.P,Pod.Mid);
        if(Distance>776.||(Under&&Distance>143.))continue;
        for(int N=0;N<2;++N)
        {
            bool Calf=N>0;
            const auto W=MarinePoses::Passage(U,Calf,Pod.Side,Distance);
            T Course(R(0.,AngleTo(Pod.Axis),0.),Pod.Mid+Side(Pod.Axis)*(Calf?-11.*Pod.Side:0.));
            V Root=Course.TransformPosition(W.Position);
            auto Pts=MarinePoses::Whale(W,[&](const TCHAR* Name,const T& Pose)
            {
                if(Under||Root.Z> -7.8)Show(Name,Pose*Course);
            });
            auto WorldP=[&](V Q){return Course.TransformPosition(Q);};
            V Head=WorldP(Pts.Nose);
            V Blow=WorldP(Pts.Blowhole);
            V Back=WorldP(Pts.Back);
            V Tail=WorldP(Pts.Tail);
            int Stream=J*31+N*7;
            auto Wash=[&](V P,double Age,double Strength,int Type)
            {
                if(Age<0.||Age>3.7||Strength<.01)return;
                Plumes.Add({P,Age,Strength,Type,Stream});
            };
            auto Rise=[&](V Q)
            {
                double Fade=Sat(1.-FMath::Abs(Q.Z)/1.44);
                if(Fade>.07&&Distance<320.)Wash(Flat(Q),FMath::Frac(U),W.Scale*Fade,0);
            };
            Rise(Head);Rise(Back);Rise(Tail);
            if(!Calf){Rise(WorldP(Pts.LeftFluke));Rise(WorldP(Pts.RightFluke));}
            double Crest=Calf?9.5:6.74,Impact=Calf?10.77:8.61;
            double Lift=Calf?16.63:18.47;
            if(U>Crest&&U<Crest+2.81)
            {
                auto Prior=MarinePoses::Passage(Crest,Calf,Pod.Side,Distance);
                Wash(Flat(WorldP(Prior.Position))+Pod.Axis*(W.Scale*2.9),U-Crest,W.Scale*.69,1);
            }
            if(U>Impact&&U<Impact+3.69)
            {
                auto Prior=MarinePoses::Passage(Impact,Calf,Pod.Side,Distance);
                V Splash=Flat(WorldP(Prior.Position))+Pod.Axis*(W.Scale*1.8);
                Wash(Splash,U-Impact,W.Scale,1);
                if(Previous>=0.&&Previous<Impact&&U-Previous<.36)
                    Sound(TEXT("breach"),Splash,Calf?.63:1.04,Calf?1.16:.91);
            }
            if(W.Exhale>.01)Wash(Blow,U-Lift,W.Exhale*W.Scale,2);
            if(Previous>=0.&&Previous<Lift&&U>=Lift&&U-Previous<.36)
                Sound(TEXT("spout"),Blow,Calf?.56:.78,Calf?1.06:.84);
        }
    }
}
}
