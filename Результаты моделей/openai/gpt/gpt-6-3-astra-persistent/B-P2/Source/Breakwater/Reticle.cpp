#include "Display.h"
using namespace Instrument;
using namespace BW;

void FOverlay::Scope()
{
    const bool Binocular=R.Lens.Glass>=.83f;
    const bool Tube=S.Bag.Key()==4 && !Binocular;
    const bool Bolt=S.Bag.Key()==BWGun::Bolt && !Binocular;
    const auto& State=R.Lens;
    const float Exit=BWGun::EyeRelief(S.Bag.Key());
    const float Relief=Binocular?1.f:Ramp(Exit,.97f,S.Handling.Shoulder);
    const float Radius=FMath::Min(H*.553f,W*.432f)*(.762f+.238f*Relief);
    const float Half=Binocular?FMath::Min(H*.722f,W*.462f):Radius;
    const float Ring=Half*(Binocular?.616f:.822f);
    Ink Dark(.004f,.005f,.006f,1);
    const V2 Ratio(X/Half,Y/Half);
    Texture(Binocular?D.Glass:D.Scope,0,0,W,H,White,(V2(1,1)-Ratio)*.5,Ratio);
    Ink Needle=Tone(Dark,.965f);
    Ink Etch(.014f,.02f,.017f,.94f);
    float Unit=Ring*.052f;
    if(Binocular)
    {
        for(int I=-14;I<=14;++I)
        {
            float High=I%5?7:13;
            if(I) Rect(X+I*Unit*.81f,Y-High*.5f,1,High,Etch);
        }
        Rect(X-Unit*12,Y,Unit*11,1,Etch);
        Rect(X+Unit,Y,Unit*11,1,Etch);
        Rect(X-7,Y,14,1.1f,Needle);
        Rect(X,Y-7,1.1f,14,Needle);
    }
    else if(!Tube)
    {
        for(int Axis=0;Axis<4;++Axis)
        {
            V2 Dir=Forward(Axis*90.f);
            V2 Across2D(-Dir.Y,Dir.X);
            float End=Axis==2?Unit*12:Unit*9;
            Line(V2(X,Y)+Dir*(Bolt?10.3f:4.7f),V2(X,Y)+Dir*End,Bolt?.91f:1.04f,Needle);
            if(Bolt) Line(V2(X,Y)+Dir*4.9f,V2(X,Y)+Dir*9.3f,1.03f,Ink(.89f,.065f,.018f,.84f));
            Line(V2(X,Y)+Dir*End,V2(X,Y)+Dir*Ring,Axis==0?1.22f:5.75f,Needle);
            for(int I=1;I<=(Axis==2?10:7);++I)
            {
                V2 Pos=V2(X,Y)+Dir*Unit*I;
                float Lip=(I%2?2.36f:5.1f);
                Line(Pos+Across2D*Lip,Pos-Across2D*Lip,1,Needle);
                if(Axis==2 && !(I%2))
                {
                    Text(Digits(I),X+10,Y+I*Unit,10,Etch,Mono,0,false);
                    for(int J=1;J<=I/2;++J)
                    {
                        float Delta=J*Unit*1.41f;
                        Rect(X-Delta-1,Y+I*Unit-.7f,1.75f,1.6f,Etch);
                        if(J>1) Rect(X+Delta-1,Y+I*Unit-.7f,1.75f,1.6f,Etch);
                    }
                }
            }
        }
        Icon(0,X,Y,5.1f,Needle);
        Icon(0,X,Y,3.2f,Orange);
        Icon(0,X,Y,1.47f,Gold);
        if(Bolt)
        {
            FContact Contact=R.Trace(R.Eye,R.Eye+R.Look.Vector()*145000,0,S.Id);
            float Range=FVector::Dist(R.Eye,Contact.Pos);
            auto Reading=Contact.Blocked?Meter(Range).ToUpper():TEXT("---- M");
            const auto Lum=Ink(.96f,.133f,.043f,.94f*Relief);
            Text(Reading,X-Ring*.49f,Y+Ring*.35f,14,Lum,Mono,.5f);
            float Level=FMath::Clamp(float(R.Look.Roll)*-2.85f,-33.f,33.f);
            V2 AxisX=Forward(90-Level);
            V2 Origin{X+Ring*.483f,Y+Ring*.35f};
            Line(Origin-AxisX*22,Origin-AxisX*4,1.3f,Lum);
            Line(Origin+AxisX*22,Origin+AxisX*4,1.3f,Lum);
            Line(Origin-V2(0,4),Origin+V2(0,4),1.4f,Lum);
            for(int Sign:{-1,1})
                Line(Origin+V2(Sign*26,0),Origin+V2(Sign*32,0),1.35f,Needle);
        }
        if(!S.Id)
        {
            const bool Low=State.LowPower[Bolt?1:0];
            float U=X+Radius*1.04f;
            float V=Y+13;
            if(U+139>W) {U=W-153; V=H-140;}
            Ink Faint=Tone(Mist,.79f*Relief);
            if(R.Options.ShowHints) Keycap(TEXT("V"),U+9,V,19,19,Faint);
            Text(Bolt?(Low?TEXT("4×"):TEXT("8×")):(Low?TEXT("2.5×"):TEXT("4×")),
                U+29,V,22,Tone(Frost,Relief),Heavy);
            if(R.Options.ShowHints || State.Breath<.99f)
            {
                auto Mark=Tone(State.Spent?Gold:(State.Holding?Sea:Mist),.89f*Relief);
                Rect(U,V+58,114,2,Tone(Smoke,Relief));
                Rect(U,V+58,114*State.Breath,2,Mark);
                if(R.Options.ShowHints)
                {
                    Keycap(TEXT("SHIFT"),U+20,V+37,40,19,Mark,State.Holding);
                    Text(State.Spent?TEXT("RECOVER"):State.Holding?TEXT("STEADIED"):TEXT("STEADY"),U+49,V+37,13,Mark,Label);
                }
            }
        }
    }
    else
    {
        for(int I=-10;I<=10;++I) if(I)
        {
            float Lip=(I%2?4.f:9.f);
            Rect(X+I*Unit,Y-Lip*.5f,1.6f,Lip,Needle);
        }
        Rect(X-Unit*10,Y,Unit*9.5f,1.7f,Needle);
        Rect(X+Unit*.5f,Y,Unit*9.5f,1.7f,Needle);
        for(int I=0;I<6;++I)
        {
            float Drop=Y+FMath::Square(float(I)*.66f)*Unit;
            Ink LineColor=I?Needle:Orange;
            Line({X-7,Drop+7},{X,Drop},2,LineColor);
            Line({X+7,Drop+7},{X,Drop},2,LineColor);
            if(I>1) Text(Digits(I),X+13,Drop+3,12,Needle,Mono,0,false);
        }
        Arc(X,Y,Unit*3.8f,202,136,2,Etch);
    }
    if(Binocular || Tube)
    {
        auto Contact=R.Trace(R.Eye,R.Eye+R.Look.Vector()*178000,0,S.Id);
        float Distance=FVector::Dist(R.Eye,Contact.Pos);
        FString Measured=Contact.Blocked?Meter(Distance).ToUpper():TEXT("---- M");
        Text(Measured,X,Y+Ring*.69f,16,Gold,Mono,.5f);
        Text(FString::Printf(TEXT("AZ   %03d"),int32(FMath::RoundToInt(FRotator::ClampAxis(R.Look.Yaw))%360)),
            X,Y-Ring*.68f,16,Gold,Mono,.5f);
        if(Binocular)
        {
            bool Set=R.HasPin && FVector::DistSquared(R.Pin,Contact.Pos)<175*175;
            Text(Set?TEXT("WAYPOINT SET"):TEXT("LMB   SET WAYPOINT"),X,H-42,14,Set?Teal:Mist,Label,.5f);
            V2 Dot;
            if(R.HasPin && !Set && Project(R.Pin,Dot,26) && FVector2D::Distance(Dot,V2(X,Y))<Ring*.85f)
                Icon(28,Dot.X,Dot.Y,16,Gold,0,true);
        }
    }
}
void FOverlay::Sight()
{
    const auto& Act=S.Handling;
    const float Aim=Ease(Act.Shoulder);
    int Gun=S.Bag.Key();
    if(S.Ready() && R.Lens.Glass<.082f && Act.Free())
    {
        if(Aim>.72f && (Gun==0 || Gun==2 || Gun==5 || Gun==BWGun::Shotgun))
        {
            const float Flip=S.Bag.Hand().Flip;
            float Alpha=Ramp(Flip>.87f?.845f:.72f,.98f,Aim);
            Alpha*=1.f-Ramp(.48f,.54f,Flip)+Ramp(.63f,.71f,Flip);
            float Aperture=R.Grip.SightRadius*X/(FMath::Tan(FMath::DegreesToRadians(R.View->FirstPersonFieldOfView*.5f))*FMath::Max(7.,R.Grip.Sight.X));
            float Radius=FMath::Clamp(Aperture*.056f,3.8f,5.1f);
            Icon(1,X,Y,Radius*5.f,Tone(Alert,.7f*Alpha));
            Icon(0,X,Y,Radius+1.f,Ink(1,.018f,.006f,Alpha));
            Icon(0,X,Y,Radius*.55f,Ink(1,.331f,.108f,Alpha));
            if(Gun==BWGun::Shotgun)
            {
                const float Size=FMath::Clamp(Aperture*.28f,13.4f,22.1f);
                for(int Q=0;Q<4;++Q)
                {
                    Arc(X,Y,Size,Q*90+11,68,1.42f,Tone(Alert,.86f*Alpha));
                    V2 Dir=Forward(Q*90);
                    Line(V2(X,Y)+Dir*(Size-1),V2(X,Y)+Dir*(Size+3.4f),1.6f,Tone(Alert,Alpha));
                }
            }
            if(Gun==2)
            {
                Arc(X,Y,14,18,144,1.1f,Tone(Alert,.84f*Alpha));
                Arc(X,Y,14,198,144,1.1f,Tone(Alert,.84f*Alpha));
            }
        }
        float Opacity=(1.f-Ramp(.0f,.59f,Aim))*(1-Ramp(.25f,.9f,S.Run))*(1-Sat(Act.Raise*2));
        if(Opacity>.01f)
        {
            const float Precision=RoundsFor(Gun).Hip*(1-.32f*S.Crouch-.2f*S.Posture.Prone)+.72f*S.Posture.Skid;
            const float Gap=(Gun==BWGun::Shotgun?15.6f:3.1f)+Precision*4.1f+6.6f*Act.Spread+4*S.Speed+(S.Grounded?0:8);
            for(int I=0;I<4;++I)
            {
                V2 Dir=Forward(90.f*I);
                V2 P=V2(X,Y)+Dir*Gap;
                V2 Q=P+Dir*(Gun==4?10.5f:6.5f);
                Line(P-Dir*.6f,Q+Dir*.6f,2.6f,Tone(Coal,.49f*Opacity));
                Line(P,Q,1.35f,Tone(White,.9f*Opacity));
            }
            Icon(0,X,Y,3.4f,Tone(Coal,.65f*Opacity));
            Icon(0,X,Y,2.1f,Tone(White,Opacity));
        }
    }
    const auto& Lens=R.Lens;
    float Mark=FMath::Max3(Lens.Hit,Lens.HitKill,Lens.VehicleHit);
    if(Mark>0)
    {
        const bool Final=Lens.HitKill>0;
        float Pulse=Ramp(0,.15f,Mark);
        float Inside=(Final?6.f:4.7f)+4.f*Pulse;
        Ink Hue=Final?Alert:(Lens.HitHead>0?Gold:(Lens.VehicleHit>0?Teal:White));
        for(int I=0;I<4;++I)
        {
            V2 Dir=Forward(45+I*90.f);
            V2 P=V2(X,Y)+Dir*Inside,Q=P+Dir*(Final?10:7);
            Line(P-Dir,Q+Dir,3.6f,Tone(Coal,.84f*Pulse));
            Line(P,Q,Final?2.6f:1.75f,Tone(Hue,Pulse));
        }
    }
}
void FOverlay::Bleed()
{
    auto& Lens=R.Lens;
    const float Pulse=.75f+.21f*FMath::Cos(T*8.46f)+.04f*FMath::Sin(T*16.92f);
    const float Low=Ramp(46,8,S.HP)*Pulse;
    if(Lens.Fear>.01f) Texture(D.Veil,0,0,W,H,Tone(Coal,Lens.Fear*.64f));
    const float Damage=FMath::Max(Low,Lens.Wound);
    if(Damage>.01f)
        Texture(D.Veil,0,0,W,H,Ink(.42f,.009f,.003f,.79f*Damage));
    if(Lens.Wound>.07f && S.Aggressor>=0 && T-S.LastThreat<1.46f)
    {
        float Relative=Angle(R.Look.Yaw,Lens.LastBearing);
        float Ratio=Ramp(.025f,.37f,Lens.Wound);
        Arc(X,Y,124,Relative-24,48,4.4f,Tone(Alert,Ratio));
        Arc(X,Y,126,Relative-31,62,2.9f,Tone(Alert,.54f*Ratio));
        V2 Pos=V2(X,Y)+Forward(Relative)*137;
        Icon(18,Pos.X,Pos.Y,14,Tone(Alert,Ratio),Relative+180);
    }
}

void FOverlay::Grenades()
{
    const auto& Act=S.Handling;
    if(!S.Id && S.Ready() && Act.Shoulder<.66f)
    {
        if(auto* Charge=R.PackOf(S.Id))
        {
            float U=W-140,V=H-199;
            Grad(U-169,V-17,122,34,Tone(Coal,.73f),true);
            Rect(U-47,V-17,146,34,Tone(Coal,.73f));
            Keycap(TEXT("6"),U-79,V,19,20,Gold);
            Text(TEXT("DETONATE"),U-58,V,17,Gold,Heavy);
            const auto World=Charge->Pose.GetTranslation();
            Text(Meter(FVector::Dist(S.Eye(),World)),U+83,V,14,Frost,Label,1);
            V2 Hint;
            if(Charge->Stuck && Project(World,Hint,31))
                Icon(61,Hint.X,Hint.Y-31,20,Tone(Gold,.91),0,true);
        }
    }
    const bool Soft=Act.Target==0;
    const bool Hold=Act.Action==EManipulation::Throw && !S.Id && (Soft?S.Input.HoldSmoke:S.Input.HoldFrag) && Act.Phase()>.24f && Act.Phase()<.34f;
    if(Hold)
    {
        TArray<FVector> Path;
        Path.Reserve(64);
        int First=999;
        const auto Speed=FragPhysics::Velocity(S.Facing.Vector(),S.Motion,Act.Roll);
        const auto End=R.FragPath(S.Eye(),Speed,&Path,&First,Soft);
        V2 Previous(-199,-199),Here(0,0);
        const float Travel=FVector::Dist2D(S.Feet,End);
        Ink Paint=Soft?Teal:Travel<551?Alert:Gold;
        const float Stage=Ramp(.24f,.294f,Act.Phase());
        if(R.Options.ShowHints)
        {
            for(int K=0;K<Path.Num();++K)
            {
                if(!Project(Path[K],Here,14)) continue;
                if((Here-Previous).SizeSquared()<4.84*4.84 && K!=First) continue;
                if(K==First)
                {
                    Icon(57,Here.X,Here.Y,10,Tone(Paint,Stage),0,true);
                }
                else
                {
                    const float Alpha=Stage*(K<First?.86f:.54f);
                    Icon(0,Here.X,Here.Y,K<First?5.4f:4.2f,Tone(Coal,.6f*Alpha));
                    Icon(0,Here.X,Here.Y,K<First?3.7f:2.9f,Tone(K<First?White:Paint,Alpha));
                }
                Previous=Here;
            }
        }
        if(Project(End,Here,47))
        {
            auto U=Here.X,V=Here.Y;
            if(R.Options.ShowHints)
            {
                Arc(U,V,10,0,360,3,Tone(Coal,.61f*Stage));
                Arc(U,V,10,0,360,1.5f,Tone(Paint,Stage));
                Text(Meter(Travel),U+18,V-1,15,Tone(Frost,Stage),Label);
            }
        }
        const float U=X,V=H-140;
        Grad(U-158,V-17,158,35,Tone(Coal,.74f*Stage),true);
        Grad(U,V-17,158,35,Tone(Coal,.74f*Stage));
        Icon(Soft?60:10,U-73,V,20,Tone(Paint,Stage),0,true);
        Text(Act.Roll?TEXT("SHORT THROW"):TEXT("LONG THROW"),U-53,V,19,Tone(White,Stage),Heavy,0,true,.72f);
        if(R.Options.ShowHints)
            Text(Soft?TEXT("RELEASE 5    SMOKE        RMB    SHORT        F    CANCEL"):TEXT("RELEASE G    THROW        RMB    SHORT        F    CANCEL"),U,V+32,14,Tone(White,Stage),Label,.5f);
    }
    if(S.Vehicle>=0 && !R.Fleet[S.Vehicle].Exposed()) return;
    for(const auto& Round:R.Combat.Shots)
    {
        if(Round.Kind!=BWGun::Frag || Round.Smoke || (Round.From==S.Id && Round.Life<.54)) continue;
        auto P=Round.Pos+Up(19);
        auto Delta=P-S.Feet;
        const float Length=Delta.Size();
        if(Length>886 || R.Obscured(S.Eye(),P) || !R.Field.Sight(S.Eye(),P)) continue;
        const float Bearing=Angle(R.Look.Yaw,Delta.Rotation().Yaw);
        V2 Anchor=V2(X,Y)+Forward(Bearing)*125;
        V2 Fix;
        if(Project(P,Fix,67) && (Fix-V2(X,Y)).Size()<262)
            Anchor=Fix+V2(0,-29);
        const float Life=Ramp(0,FragPhysics::Fuse,Round.Life);
        const float Alpha=Ramp(886,565,Length)*(.85f+.14f*FMath::Sin(T*12));
        Icon(0,Anchor.X,Anchor.Y,42,Tone(Coal,.83f*Alpha));
        Icon(10,Anchor.X,Anchor.Y,23,Tone(White,Alpha),0,true);
        Arc(Anchor.X,Anchor.Y,19,-90,360*(1-Life),3,Tone(Length<511?Alert:Orange,Alpha));
        auto Arrow=Anchor+Forward(Bearing)*27;
        Icon(18,Arrow.X,Arrow.Y,14,Tone(Alert,Alpha),Bearing,true);
    }
}
