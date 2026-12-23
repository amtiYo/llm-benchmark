#include "Soundscape.h"
#include "Raid.h"

using namespace BW;
void FSoundscape::EnginesAndFlight(float Dt)
{
    const auto& S=R->Subject();
    const auto& Air=R->Ship;
    const bool InHold=S.Drop==EDescent::Cabin;
    const float Distance=FVector::Dist(Air.Pose.GetTranslation(),R->Eye);
    if(InHold)
    {
        Queue(TEXT("VCabin"),.283f,1.f,0,1).Ambience=.045;
        Queue(TEXT("VAirlift"),.063f+.18f*Air.Open,.989f,-.27f,2).Filter=3100+Air.Open*8200;
    }
    else if(Distance<136000 && Last<Air.Limit+35)
    {
        FVector Bearing=(R->Eye-Air.Pose.GetTranslation()).GetSafeNormal();
        float Doppler=FMath::Clamp(1.f+float(Bearing|Air.Heading)*Air.Speed/39000,.81f,1.2f);
        Spatial(TEXT("VAirlift"),Air.Pose.GetTranslation(),.42f,136000,Doppler,.04f,2,false,false);
    }
    if(!InHold && Last<23 && Last>=2.4)
    for(int K=0;K<2;++K)
    {
        FVector P=Air.Escort[K].GetTranslation();
        float D=FVector::Dist(R->Eye,P);
        Spatial(TEXT("VJetFar"),P,.26f*Ramp(1478,6136,D),109500,.96f,.06f,3+K,false,false);
    }
    for(const auto& Flight:R->Air.Cargo)
    {
        float T=Last-Flight.Release;
        if(T>=25) continue;
        auto Plane=Flight.Aircraft(T).GetTranslation();
        float Rate=1+float(East(Flight.Heading)|(R->Eye-Plane).GetSafeNormal())*.194f;
        Spatial(TEXT("VAirlift"),Plane,.69f,142400,Rate,.09f,904+Flight.Number*2,false,false);
        if(T>.4f && Flight.GroundAt<0)
            Spatial(TEXT("FFlutter"),Flight.Position+Up(901),.28f,11100,.83,.09,905+Flight.Number*2,false,false);
    }
    for(const auto& Scout:R->Air.Scouts)
    {
        if(Scout.Strength<=0) continue;
        FVector To=(R->Eye-Scout.Position).GetSafeNormal();
        const float Shift=FMath::Clamp(1.f+float(To|Scout.Velocity)/34300,.81f,1.3f);
        float Level=Ramp(0,.88f,Last-Scout.Started)*Ramp(0,2.1,Scout.Life-Last+Scout.Started);
        Spatial(TEXT("VDrone"),Scout.Position,.44f*Level,68700,Shift,.17f,975+Scout.Serial,false,false);
    }
    for(const auto& Curtain:R->Combat.Curtains)
    {
        float T=Last-Curtain.At;
        if(T<.087f || T>13.95f) continue;
        auto K=Ramp(.087f,.38f,T)*Ramp(13.95f,10.38f,T);
        Spatial(TEXT("GSmokeHiss"),Curtain.Start,.286f*K,5250,.97f+.06f*Curtain.Seed,
            .086f,31000+Curtain.Id,false);
    }
    const auto& Draw=R->Field.Viaduct;
    if(Draw.Moving && Draw.Travel>0 && Draw.Travel<1)
    {
        const float Rise=Ramp(0,.019f,FMath::Min(Draw.Travel,1-Draw.Travel));
        Spatial(TEXT("VSpanDrive"),Draw.Span.TransformPosition({1200,0,-103}),
            Rise*.37f,16700,1,.14f,786,false);
    }
    for(auto& Entry:R->Field.RoadFleet)
    {
        const auto& V=Entry.Value;
        if(!V.Burnt || Last>=V.LostAt+42 || FVector::DistSquared(V.Smoke,R->Eye)>8800*8800) continue;
        float Blaze=1-Ramp(17,42,Last-V.LostAt);
        Spatial(TEXT("VFire"),V.Smoke,.215f*Blaze,8800,.897f+.025f*(Entry.Key%8),.05f,2000+Entry.Key,false);
    }
    for(auto& Vehicle:R->Fleet.List)
    {
        const int Kind=Vehicle.Kind();
        const int Index=Vehicle.Id;
        const int Layer=100+Index*5;
        auto& Motor=Engines[Index];
        const bool Mine=S.Vehicle==Index;
        const auto Point=Vehicle.Jet()?Vehicle.World(FVector(-448,0,31)):Vehicle.Center();
        const float Speed=FMath::Abs(Vehicle.Speed);
        const float D=FVector::Dist(Point,R->Eye);
        const bool Heli=Vehicle.Flying();
        float Range=Vehicle.Wing()?90900:Heli?65800:Vehicle.Wheeled()?(Vehicle.Armored()?39700:27800):33600;
        if(D>Range) continue;
        if(Vehicle.Wreck)
        {
            float Burn=1-Ramp(15,61,Last-Vehicle.LostAt);
            if(D<9150 && Burn>0 && Vehicle.Pos.Z>-124)
                Spatial(TEXT("VFire"),Point,.237f*Burn,9150,.937f+.025f*(Vehicle.Id%5),.05f,Layer+4,false);
            continue;
        }
        if(!Vehicle.Active() && Vehicle.Engine<.026f && Speed<124) continue;
        const float Run=FMath::Clamp(Speed/Vehicle.Data().Max,0.f,1.f);
        const float Throttle=FMath::Abs(Vehicle.Throttle);
        const float Doppler=Mine?1.f:FMath::Clamp(1.f+float((R->Eye-Point).GetSafeNormal()|(Vehicle.Velocity-S.Motion))/34900,.86f,1.18f);
        const float Load=Heli?Sat(.15f+Run*.46f+FMath::Abs(Vehicle.Vertical)*.00048f):
            Sat(.41f*Throttle+.72f*Run+.24f*Vehicle.Slip+(Vehicle.Tank()?.006f*FMath::Abs(Vehicle.YawRate):0.f));
        float Demand=Vehicle.Quad()?float((BWQuad::RPM(Vehicle.State)-1350.)/5850.):Load;
        Motor.Rev=Approach(Motor.Rev,Demand,Demand>Motor.Rev?5.8f:3.88f,Dt);
        float Amount=Vehicle.Engine*(Mine?.335f:Heli?.44f:.36f);
        const float Cross=Heli?Motor.Rev:Ramp(.18f,.48f,Motor.Rev);
        const float Spool=FMath::Lerp(Heli?.61f:.73f,1.f,Vehicle.Engine);
        const float Power=Heli?.946f+.097f*Motor.Rev:.96f+1.77f*Motor.Rev;
        auto Stem=[&](const FString& Clip,float Gain,float Pitch,int32 K)
        {
            if(Gain<.002f) return;
            if(Mine)
            {
                auto& Voice=Queue(Clip,Gain,Pitch,K==0?-.19f:.11f,Layer+K);
                Voice.Filter=Vehicle.Chase?13800:Vehicle.Exposed()?16400:Heli?8670:5980;
                Voice.Ambience=.052f;
            }
            else Spatial(Clip,Point,Gain,Range,Pitch*Doppler,.042f,Layer+K,false,K==0 && D<13300);
        };
        auto Suffix=FString::FromInt(Kind);
        if(Vehicle.Wing())
        {
            auto& Flight=Vehicle.WingState;
            if(Mine && !Vehicle.Grounded && Last>=Motor.Warning)
            {
                const bool PullUp=Last<Flight.PullUp || (Vehicle.Vertical< -567 && Vehicle.Height< -Vehicle.Vertical*2.35f);
                if(PullUp || Flight.Stall>.274f)
                {
                    Queue(PullUp?TEXT("VAltitude"):TEXT("VStall"),PullUp?.18f:.16f);
                    Motor.Warning=Last+1;
                }
            }
            const float WingPower=Vehicle.WingState.Output;
            const float RateProp=1.f+1.68116f*WingPower;
            const float Volume=Vehicle.Engine*(Mine?.281f:.522f)*Ramp(.07f,1.67f,Last-Vehicle.LastUsed);
            float Blend=Ramp(.21f,.54f,WingPower)*.5f*UE_PI;
            Stem(TEXT("VIdle5"),Volume*FMath::Cos(Blend),FMath::Clamp(RateProp,.76f,1.94f),0);
            Stem(TEXT("VDrive5"),Volume*FMath::Sin(Blend),FMath::Clamp(RateProp/2.68116f,.52f,1.11f),1);
            Stem(TEXT("VGust"),(Mine?.16f:.3f)*Ramp(.093f,.911f,Speed/12500.f),.78f+.42f*Speed/12500.f,2);
            if(Vehicle.Grounded) Stem(TEXT("VRumble"),.129f*FMath::Sqrt(Run),.72f+1.08f*Run,3);
        }
        else if(Vehicle.Quad())
        {
            // Keep at most two recorded rpm bands active, with equal power
            // across each handoff. The starter reaches ignition first.
            float P=Motor.Rev;
            float Drive=1.f+4.33333f*P;
            float Low=Ramp(.10f,.23f,P)*.5f*UE_PI;
            float High=Ramp(.47f,.73f,P)*.5f*UE_PI;
            float Volume=Amount*Ramp(.397f,1.08f,Last-Vehicle.SeatAt-(Mine?.22f:.14f));
            Stem(TEXT("VIdle7"),Volume*FMath::Cos(Low),FMath::Clamp(Drive,.8f,2.f),0);
            Stem(TEXT("VMid7"),Volume*FMath::Sin(Low)*FMath::Cos(High),FMath::Clamp(Drive/2.4f,.53f,1.88f),3);
            Stem(TEXT("VDrive7"),Volume*FMath::Sin(High),FMath::Clamp(Drive/5.33333f,.52f,1.08f),1);
        }
        else if(Vehicle.Jet())
        {
            const float Drive=1.f+2.61905f*Motor.Rev;
            const float Thrust=Ramp(.22f,.46f,Motor.Rev)*.5f*UE_PI;
            const float Fade=Ramp(0,1.06f,Last-Vehicle.LastUsed);
            float Master=Amount*Fade;
            Stem(TEXT("VIdle6"),Master*FMath::Cos(Thrust),FMath::Clamp(Drive,.85f,2.25f),0);
            Stem(TEXT("VDrive6"),Master*FMath::Sin(Thrust),FMath::Clamp(Drive/3.61905f,.48f,1.08f),1);
            const float Foam=.16f*Ramp(.028f,.82f,Motor.Rev)*Vehicle.Engine*Fade;
            if(Foam>.001f)
            {
                if(Mine) Stem(TEXT("VJetWash"),Foam,.82f+.29f*Motor.Rev,3);
                else Spatial(TEXT("VJetWash"),Vehicle.World(FVector(-666,0,3)),Foam,17310,
                    (.82f+.29f*Motor.Rev)*Doppler,.1f,Layer+3,false);
            }
        }
        else
        {
            Stem(FString(TEXT("VIdle"))+Suffix,Amount*FMath::Cos(.5f*UE_PI*Cross),
                Spool*FMath::Clamp(Power,.85f,1.82f),0);
            Stem(FString(TEXT("VDrive"))+Suffix,Amount*FMath::Sin(.5f*UE_PI*Cross),
                Spool*(Heli?Power:FMath::Clamp(Power/2.25f,.56f,1.26f)),1);
        }
        if(Vehicle.Boat()) Stem(TEXT("VWake"),.192f*Ramp(.03,.89,Run),.86f+.43f*Run,2);
        if(Vehicle.Wheeled() && Vehicle.Grounded)
        {
            Stem(TEXT("VRumble"),(Vehicle.Armored()?.128f:.167f)*FMath::Sqrt(Run),.67f+.69f*Run,2);
            if(Vehicle.Tank())
            {
                const float TrackSpeed=Speed+FMath::Abs(Vehicle.YawRate)*2.461f;
                Stem(TEXT("VTread"),.209f*Ramp(0,270,TrackSpeed),FMath::Clamp(TrackSpeed/1012.f,.48f,1.46f),3);
            }
            else if(Vehicle.Armored()) Stem(TEXT("VTrack"),.143f*Ramp(0,.52f,Run),.53f+.824f*Run,3);
        }
        float Rate=Dt>.001?(Motor.Speed-Speed)/Dt:0;
        bool Stop=Heli?(Vehicle.Grounded && Motor.Pitch>30):(Speed>312 && (Rate>835 || Vehicle.Slip>.46f));
        if(Stop && Last>Motor.Brake)
        {
            FString Key=FString(TEXT("VBrake"))+Suffix;
            if(Mine) Queue(Key,.318f,Uniform(.96,1.09));
            else Spatial(Key,Point,.33f,7400,Uniform(.93f,1.06f),.091f);
            Motor.Brake=Last+1.35;
        }
        if(!Heli || Vehicle.Grounded || Vehicle.Height>150) Motor.Pitch=Vehicle.Height;
        Motor.Speed=Speed;
        Motor.Last=Last;
    }
}

void FSoundscape::Field(float Dt)
{
    const auto& Listener=R->Subject();
    const bool Skydiving=Listener.Flying();
    const bool Ladder=Listener.Climb.Id>=0;
    const bool Chute=Listener.Drop==EDescent::Chute;
    const bool Cabin=Listener.Drop==EDescent::Cabin;
    const float Height=R->Eye.Z-R->Island.Ground(R->Eye);
    const auto& Cell=R->Island.Sample(R->Eye);
    if(!Cabin)
    {
        if(Chute)
        {
            float Open=Ramp(.12f,.62f,Listener.Deployment);
            Queue(TEXT("FFlutter"),.206f*Open,1.f+.083f*Listener.Input.Sprint,.056f,6);
        }
        if(Skydiving)
        {
            float Speed=Sat((Listener.Motion.Size()-436)/5000.);
            Queue(TEXT("AFree"),.46f*Speed,.77f+.37f*Speed,0,7);
        }
        float Outdoors=(1-.86f*Room)*(1-.74f*R->Squall.Cloud);
        float Low=1-Ramp(1276,11230,Height);
        float Edge=1-Ramp(216,2917,FMath::Max(float(R->Eye.Z),Height));
        bool Dusky=R->Sky.Dim();
        Shore=Approach(Shore,Edge,1.27f,Dt);
        Canopy=Approach(Canopy,Low*Sat(.13f+Cell.Hay*.002f+(255-Cell.Shade)*.0037f),1.25f,Dt);
        Queue(TEXT("AWind"),(.132f+.16f*(1.f-Low))*Outdoors,1,0,9);
        Queue(TEXT("AWoods"),.149f*Canopy*Outdoors*(1-Shore),1,0,10);
        Queue(TEXT("ASurf"),.231f*Shore*Outdoors,1,0,11);
        Queue(TEXT("AField"),.141f*Outdoors*Low*(1-Shore)*(Dusky?1.27f:.82f),1,0,12);
        if(Room>.005f && Listener.Vehicle<0)
            Queue(TEXT("ARoom"),.117f*Room,.96f,0,13);
        if(!Skydiving && R->Squall.Downpour<.35f && Last>NextBird && Intensity<.13f && R->Outcome==EEnding::Fighting)
        {
            FVector P=R->Eye+East(Uniform(0,359))*Uniform(1130,3180)+Up(Uniform(551,1480));
            bool Gulls=Shore>.21f;
            if(Low>.36f) Spatial(Pick(Gulls?TEXT("AGull"):TEXT("ABird"),4),P,.146,8520,Uniform(.89,1.11),.18);
            NextBird=Last+Uniform(5.41,16.9);
        }
    }
    if(!Listener.Dead)
    {
        float Effort=Listener.Run+.69f*Listener.Swimming+(Ladder?.83f:0);
        Pant=Approach(Pant,FMath::Max(Effort,1-Sat(Listener.HP/54.f)),Effort>Pant?.31f:.22f,Dt);
        if(!Skydiving && !R->Lens.Holding && Last>=NextBreath && (Pant>.31f || Listener.HP<37))
        {
            int Reps=FMath::Clamp(FMath::RoundToInt(3.f*Pant+Uniform(-.66f,.66f)),0,3);
            auto& Lungs=Queue(TEXT("FBreath")+FString::FromInt(Reps),.164f*Pant,Uniform(.968f,1.055f),-.022f);
            NextBreath=Last+(Lungs.Clip?Lungs.Clip->Seconds()/Lungs.Pitch:1.f)+Uniform(.17,.48)+(1-Pant)*.74;
        }
        if((Listener.HP<37.f || R->Lens.Holding) && Last>NextPulse)
        {
            Queue(TEXT("UBeat"),FMath::Max(.26f*Ramp(42,4,Listener.HP),R->Lens.Holding?.081f:0.f),Uniform(.96f,1.04f));
            NextPulse=Last+(Listener.HP<37.f?.6f:.89f)-.185f*Pant;
        }
        if(Listener.Handling.Shoulder>.38f && !Shouldered)
        {
            Shouldered=true;
            Queue(TEXT("GAim0"),.263f,Uniform(.95,1.05),.067);
        }
        else if(Listener.Handling.Shoulder<.24f && Shouldered)
        {
            Shouldered=false;
            Queue(TEXT("GAim1"),.215f,Uniform(.93f,1.06f),.061);
        }
    }
}
void FSoundscape::Weather()
{
    const auto& W=R->Squall;
    const auto& Listener=R->Subject();
    const bool Cabin=Listener.Drop==EDescent::Cabin;
    const bool Airborne=Listener.Flying();
    const float Open=1.f-Room;
    const float G=W.Strength;
    const float Ambient=W.Cloud*(.23f+.77f*Open);
    const float Through=Cabin?.109f:(.12f+.88f*Open);
    const float Shower=FMath::Sqrt(W.Downpour)*Through;
    const float Pan=W.Axis|Right(East(R->Look.Yaw));
    const auto& Site=R->Island.Sites[R->Island.Nearest(R->Eye)];
    const float SiteSound=1-Ramp(2800,10600,FVector::Dist2D(Site.Center,R->Eye));
    const float Cables=SiteSound*(Site.Coastal() || Site.Type==EPort::Relay?1.f:.46f);
    if(W.Serial>Thunder)
    {
        Thunder=W.Serial;
        const float Travel=FVector::Dist(W.Strike,R->Eye);
        const bool Far=Travel>101100;
        FString Report=Pick(Far?TEXT("WThunderFar"):TEXT("WThunder"),Far?3:4);
        const float Impact=FMath::Lerp(.546f,.345f,Ramp(49800,143000,Travel));
        auto& Shockwave=Queue(Report,Impact*(1.f-.34f*Room),Uniform(.96f,1.04f));
        Shockwave.StaticPan=false;
        Shockwave.Point=FVector3f(W.Strike+Up(38900));
        Shockwave.Ambience=.285f;
        Shockwave.Filter=FMath::Lerp(Far?7340.f:13810.f,2180.f,Room);
        Shockwave.Wait=Travel/34300.f;
        if(R->Testing)
            UE_LOG(LogTemp,Display,TEXT("Breakwater | %s travel %.3f s  gain %.3f"),*Report,Shockwave.Wait,Shockwave.Volume);
    }
    const float Front=Ramp(.19f,.89f,G)*.5f*UE_PI;
    const float Heavy=Ramp(.266f,.93f,W.Downpour)*.5f*UE_PI;
    const float Gusts=Ambient*(Airborne?.48f:1.f);
    Queue(TEXT("WOvercast"),.114f*Gusts*FMath::Cos(Front),.94f+.08f*G,.22f*Pan,32).Filter=3640+Open*8810;
    Queue(TEXT("WGale"),.157f*Gusts*FMath::Sin(Front),.91f+.1f*G,-.28f*Pan,33).Filter=2350+Open*13310;
    Queue(TEXT("WRain"),.14f*Shower*FMath::Cos(Heavy),1,.21f,34).Filter=3940+Open*13200;
    Queue(TEXT("WDownpour"),.192f*Shower*FMath::Sin(Heavy),.947f+.057f*W.Downpour,-.13f,35).Filter=2980+Open*14800;
    if(!Cabin && !Airborne)
    {
        Queue(TEXT("WRoof"),.149f*FMath::Sqrt(W.Downpour)*Room,Listener.Vehicle>=0?1.09f:.99f,.072f,36);
        Queue(TEXT("WLeaves"),.113f*Canopy*G*Open,.91f+G*.167f,.36f*Pan,37);
        Queue(TEXT("WLines"),.088f*FMath::Max(Shore*.61f,Cables)*G*Open,.962f+G*.13f,-.41f*Pan,38);
    }
    if(!Cabin && Last>NextGust && G>.43f)
    {
        auto& Wind=Queue(Pick(TEXT("WGust"),4),.214f*Gusts,Uniform(.93f,1.084f),-.44f*Pan);
        Wind.Ambience=.153f;
        Wind.Filter=1700.f+13278.f*Open;
        NextGust=Last+Uniform(5.4f,11.3f);
    }
}
void FSoundscape::Music(float Dt)
{
    Intensity=Dec(Intensity,Dt*.49f);
    if(R->Outcome==EEnding::Fighting)
    {
        float Hold=R->Subject().Drop==EDescent::Cabin?1.f:0.f;
        float Air=R->Subject().Flying()?1.f:0.f;
        float Opening=FMath::Max(Hold,Air*(1-Ramp(12,31,Last)));
        if(Opening>.01f)
        {
            auto& Bed=Queue(TEXT("MDepart"),Opening*.245f,1,0,19);
            Bed.Offset=0;Bed.Music=true;
        }
        if(Last>72 && R->Living<=8)
        {
            float Urgency=1-Ramp(2,9,R->Living);
            auto& Bed=Queue(TEXT("MFinal"),.137f*Urgency,1,0,20);
            Bed.Offset=0;Bed.Music=true;
        }
    }
    Frame->MusicLevel=1-.71f*Intensity;
}
