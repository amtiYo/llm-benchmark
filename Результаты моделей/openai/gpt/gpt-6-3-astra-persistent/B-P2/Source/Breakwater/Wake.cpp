#include "Effects.h"
#include "Raid.h"

using namespace BW;
void FCombatVisuals::Motors(float Dt)
{
    for(auto& Entry:R->Field.RoadFleet)
    {
        auto& V=Entry.Value;
        bool Wrecked=V.Burnt;
        const float Stage=R->Field.Pieces[Entry.Key].Health/V.Capacity;
        float Age=Time-V.LostAt;
        if(Wrecked?Age>57:Stage>.64) continue;
        const float Distance=FVector::Dist(Eye,V.Smoke);
        if(Distance>94100) continue;
        const float Color=Wrecked?Ramp(0,.69,Age)*(1-Ramp(29,57,Age)):Ramp(.64,.19,Stage)*.54f;
        const float Flame=Wrecked?Ramp(0,.39,Age)*(1-Ramp(16,42,Age)):0;
        const float Phase=Entry.Key%32;
        const float Width=Wrecked?FMath::Lerp(941.f,1539.f,Sat((V.Capacity-300.f)/257.f)):564;
        float Lean=-.165f*(FVector(1,-.2,0)|Across);
        Sprite(ESheet::Smoke,V.Smoke,Width,Width*1.41f,Lean,FMath::Fmod(Time*16+Phase,32.f),
            FColor::White,Color,.73f,1.31f,.5,.9);
        if(!Wrecked) continue;
        Sprite(ESheet::Smoke,V.Smoke+Up(782),-Width*1.43f,Width*2.35,.17f+Lean*.4f,
            FMath::Fmod(Time*10+Phase,32.f),FColor(196,191,187),Color*.5f,.61f,.9,.5,.9);
        Sprite(ESheet::Flame,V.Smoke,Width*.47f,Width*.49f,Lean,FMath::Fmod(Time*23+Phase,32.f),
            FColor::White,Flame,1.17f,1.98,.5,.898);
        Sprite(ESheet::Flame,V.Heat,-Width*.31f,Width*.38f,Lean,FMath::Fmod(Time*22-32+Phase+47,32.f),
            FColor::White,Flame*.85f,1.06f,1.98,.5,.898);
        if(Distance<3693 && Flame>.13 && Time>=V.LastFlame+.107f)
        {
            Pulse(V.Smoke+Up(68),.31f,Flame*Range(1.37,3.8),596);
            V.LastFlame=Time;
        }
    }
    for(auto& V:R->Fleet.List)
    {
        const float Distance=FVector::Dist(Eye,V.Center());
        const auto& Wreck=V.Tipped?BWInterceptor::Wreck(true):FleetWreck(V.Kind());
        const float Age=Time-V.LostAt;
        const float Stage=V.Condition();
        const int32 Slot=V.Id;
        if(!V.Wreck && V.Engine<.02f && Stage>=.48f && FMath::Abs(V.Speed)<80) continue;
        if(Distance>149000 || V.Pos.Z< -186) continue;
        const FVector X=V.Axis();
        const FVector Y=Right(X);
        float Speed=FMath::Abs(V.Speed);
        const float Run=FMath::Min(1.f,Speed/V.Data().Max);
        const float Plane=R->Island.Ground(V.Pos);
        const bool Water=Plane< -27;
        float Frame=FMath::Fmod(Slot*6+Time*22.8f,32.f);
        if(V.Wreck || Stage<.48f)
        {
            if(V.Wreck && Age>72) continue;
            const float Burning=V.Wreck?Ramp(0,.71,Age)*(1-Ramp(17,62,Age)):Ramp(.49,.03,Stage)*.4f;
            const float Char=V.Wreck?Ramp(.02,.84,Age)*(1-Ramp(41,72,Age)):Ramp(.53,.04,Stage)*.8f;
            auto Point=V.World(Wreck.Smoke);
            const float Size=V.Wreck?(V.Armored()?1335.f:1164.f):764.f;
            const float Tail=FMath::Clamp(V.Speed*.00047f,-.5f,.83f);
            float Lean=(X|Across)*Tail-.13*(FVector(1,-.2,0)|Across);
            Sprite(ESheet::Smoke,Point,Size,Size*1.52,Lean,
                FMath::Fmod(Time*16+Slot*4,32.f),FColor::White,Char,.71,1,.5,.9);
            if(V.Wreck)
            {
                Sprite(ESheet::Smoke,Point+Up(901),-Size*1.51f,Size*2.35,.17f+Lean*.4f,
                    FMath::Fmod(Time*10+Slot*4,32.f),FColor(196,191,187),Char*.5f,.61f,.9,.5,.9);
            }
            Sprite(ESheet::Flame,Point,Size*.49f,Size*.61f,Lean*.44f,Frame,FColor::White,Burning,1.08f,2.4,.5,.898);
            auto P=V.World(Wreck.Heat);
            if(V.Wreck)
                Sprite(ESheet::Flame,P,-Size*.38f,Size*.44f,-.13f,FMath::Fmod(Frame+15.2f,32.f),FColor::White,.76f*Burning,1.18,2.5,.5,.898);
            if(Distance<3693 && Burning>.13 && Time>=V.Wake+.107f)
            {
                Pulse(Point+Up(66),.263f,Burning*Range(1.37,3.8),596);
                V.Wake=Time;
            }
            if(V.Wreck || Dice.FRand()<FMath::Min(1.f,Dt*16.f))
            {
                if(Distance<23600 && Char>.2f && Dice.FRand()<Dt*11)
                {
                    auto& Soot=Puff(ESheet::Fleck,Point+Up(90),Range(264,426),2.86,Char*.28f);
                    Soot.Hue=FColor(62,62,61);
                    Soot.Light=.27;
                    Soot.Motion=FVector(169,-37,318)+Toss()*49;
                    Soot.Expand=521;
                }
            }
        }
        if(Distance>52600 || V.Wreck) continue;
        if(V.Boat())
        {
            if(V.Jet() && R->Sky.Dim() && V.Engine>.12f)
            {
                for(int Side:{-1,1})
                {
                    auto P=V.World(BWInterceptor::NavLight(Side));
                    Sprite(ESheet::Sparks,P,48,48,0,1,Side<0?FColor(255,17,5):FColor(30,255,140),.89f,8.5f);
                }
                float Blink=Ramp(.81f,1.f,FMath::Sin((Time*1.12f+Slot)*2*PI));
                auto NavBeacon=V.World(BWInterceptor::Beacon());
                Sprite(ESheet::Sparks,NavBeacon,89,89,0,3,FColor(255,26,6),.2f+.8f*Blink,7.63f);
            }
            if(Run<.04f) continue;
            FVector Stern=V.Pos-X*(V.Jet()?625:391);
            Stern.Z=17;
            const float Froth=Ramp(.04,.51,Run);
            const float Size=V.Jet()?1730+596*Run:1287+399*Run;
            Quad(ESheet::Wake,Stern,Y*Size,-X*(Size*(1.17+.54*Run))+Y*V.Steering*361.f,
                Frame,FColor(196,223,236),Froth*(.23f+.71f*Ramp(6800,10700,Distance)),1.28f,0,.5,.08);
            for(int Side:{-1,1})
            {
                FVector A=V.Jet()?V.World(BWInterceptor::Spray(Side)):V.Pos+X*283+Y*74*Side;
                A.Z=14;
                if(V.Jet())
                {
                    FVector Jet=V.World(BWInterceptor::Wake(Side));
                    Jet.Z=FIsland::Swell(Jet,Time)+12;
                    FVector Thrust=(-X+Y*(V.Steering*.42+Side*.102)).GetSafeNormal2D();
                    Quad(ESheet::Wake,Jet,Right(Thrust)*(-416-162*Run),Thrust*(664+1248*Run),
                         FMath::Fmod(Frame+Side*4+32,32.f),FColor(188,214,224),Froth*(.41f+.43f*Ramp(6800,10700,Distance)),1.48f,0,.5,.082);
                }
                FVector B=A+Y*Side*(178+233*Run)-X*((V.Jet()?1243:801)+369*Run);
                Quad(ESheet::Fleck,(A+B)*.5,B-A,Y*(230+46*Run),1,FColor(191,216,236),Froth*(.28f+.65f*Ramp(6800,11100,Distance)),.97f);
                if(Distance>24000 || Dice.FRand()>Dt*(4+24*Run)) continue;
                auto& Spray=Puff(ESheet::Fleck,A-X*Range(93,331)+Y*Side*64,Range(76,174),.38,Froth*.78);
                Spray.Height*=.57;
                Spray.Expand=126;
                Spray.Motion=V.Velocity*.45+Y*Side*Range(227,474)+Up(164+112*Run);
                Spray.Gravity=1620;
                Spray.Soft=7;
                Spray.Hue=FColor(207,227,233);
                Spray.Light=1.6;
            }
        }
        else if(V.Wing())
        {
            auto& A=V.WingState;
            bool Recent=Time-A.Touch<.75f;
            for(int Side:{-1,1})
            {
                auto WingTip=V.World(BWAviation::Tip(Side));
                const bool Starboard=Side>0;
                if(Distance<84000 && V.Engine>.61f)
                {
                    const bool Strobe=FMath::Fmod(Time+V.Id*.173f,1.17f)<.059f;
                    auto Hue=Strobe?FColor::White:Starboard?FColor(56,255,124):FColor(255,60,30);
                    Sprite(ESheet::Sparks,WingTip,Strobe?147:49,Strobe?147:49,0,3,Hue,.56f,Strobe?5.4f:2.f);
                }
                if(Recent && V.Grounded && Dice.FRand()<Dt*16)
                {
                    FVector Touch=V.World(BWAviation::Main(Side));
                    auto& Rubber=Puff(ESheet::Fleck,Touch,64,.77f,.3f*(1.f-Ramp(0,.74f,Time-A.Touch)));
                    Rubber.Light=.82;
                    Rubber.Motion=V.Velocity*.037+Up(93);
                    Rubber.Expand=187;
                    Rubber.Hue=FColor(164,166,171);
                    Rubber.Soft=7.f;
                }
                float HighG=Ramp(1.59f,3.8f,FMath::Abs(A.GForce))*(.46f+.54f*R->Squall.Wet);
                if(HighG>.03 && Distance<27000 && V.Height>649 && V.Speed>3610)
                {
                    FVector Trail=WingTip-V.Velocity*Dt*.49;
                    auto& Vapor=Puff(ESheet::Fleck,Trail,41,.63f,.41f*HighG);
                    Vapor.Hue=FColor(206,220,232);
                    Vapor.Motion=V.Velocity*.057+Up(-86);
                    Vapor.Expand=167;
                    Vapor.Light=.89f;
                }
            }
        }
        else if(V.Flying() && V.Engine>.21f && V.Height<3250 && Distance<39700)
        {
            const float Wash=(1-Ramp(341,3060,V.Height))*Ramp(.21,.89,V.Engine);
            const float Size=1106+V.Height*.561;
            FVector Center=V.Pos;
            Center.Z=FMath::Max(Plane,0.f)+24;
            if(Water)
                Quad(ESheet::Fleck,Center,X*Size*2.2,Y*Size*2.2,10,FColor(182,226,250),Wash*.72,.87f);
            for(int K=0;K<3;++K)
            {
                if(Dice.FRand()>Dt*22*Wash) continue;
                auto D=East(Range(-180,180));
                FVector Origin=Center+D*Size*Range(.47f,.92f);
                if(!Water) Origin.Z=R->Island.Ground(Origin)+Range(21,51);
                auto& Dust=Puff(ESheet::Fleck,Origin,Range(186,336),Range(.53,1.17),Wash*Range(.33,.56));
                Dust.Motion=D*Range(289,831)+Up(Range(57,266));
                Dust.Expand=418;
                Dust.Height*=.71;
                Dust.Light=Water?1.32f:.61f;
                Dust.Hue=Water?FColor(187,218,238):FColor(194,167,128);
                Dust.Soft=1.31f;
            }
        }
        else if(V.Wheeled() && V.Grounded && Distance<29600)
        {
            const bool Asphalt=R->Island.Sample(V.Pos).Road<331;
            const float Spin=FMath::Max(V.Slip,Ramp(.051f,.47f,Run));
            if(Spin>.015f)
            for(int Side:{-1,1})
            {
                if(Dice.FRand()>Dt*(8+18*Run)*Spin) continue;
                FVector A=V.World(FVector(-V.Data().Length*.69f,Side*V.Data().Width*.83f,24));
                auto& Puff1=Puff(ESheet::Fleck,A,Range(60,163),Range(.57f,1.46f),FMath::Min(.8f,Spin*(Asphalt?.18f:.52f)));
                Puff1.Motion=V.Velocity*.21+Y*Side*Range(18,126)+Up(Range(24,118));
                Puff1.Expand=Range(115,272);
                Puff1.Damping=2.2;
                Puff1.Hue=Asphalt?FColor(179,175,161):FColor(182,154,116);
                Puff1.Light=.74;
            }
            if(V.Engine>.19f && Dice.FRand()<Dt*5)
            {
                auto T=V.World(V.Quad()?BWQuad::Exhaust():FVector(-V.Data().Length,73,V.Armored()?126:28));
                auto& Smog=Puff(ESheet::Fleck,T,44,.68,V.Armored()?.29f:.13f);
                Smog.Expand=108;
                Smog.Motion=-X*133+Up(47);
                Smog.Light=.26;
                Smog.Hue=FColor(137,127,116);
            }
        }
    }
}
