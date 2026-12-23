#include "Soundscape.h"
#include "Raid.h"

using namespace BW;
namespace BreakwaterMix
{
static const TCHAR* Guns[]={TEXT("Carbine"),TEXT("DMR"),TEXT("SMG"),TEXT("Pistol"),TEXT("Tube"),
    TEXT("LMG"),TEXT("Shotgun"),TEXT("Bolt"),TEXT("MG"),TEXT("Cannon"),TEXT("Pod"),TEXT("Coax"),TEXT("Frag"),TEXT("Tank")};
static_assert(UE_ARRAY_COUNT(Guns)==BWGun::Count);
static const TCHAR* Hits[]={TEXT("Soil"),TEXT("Rock"),TEXT("Tree"),TEXT("Shrub"),TEXT("Timber"),TEXT("Plaster"),
    TEXT("Concrete"),TEXT("Roof"),TEXT("Metal"),TEXT("Cloth"),TEXT("Glass"),TEXT("Fuel"),TEXT("Plank"),TEXT("Stone"),
    TEXT("Pavement"),TEXT("Sandbag"),TEXT("Wheel")};
static_assert(UE_ARRAY_COUNT(Hits)==int(EStuff::Wheel)+1);
}
void FSoundscape::Steps(const FImpulse& Cue)
{
    if(!R->Troops.IsValidIndex(Cue.Who)) return;
    auto& S=R->Troops[Cue.Who];
    bool Local=Cue.Who==R->Watching;
    float Distance=FVector::Dist(Cue.Pos,R->Eye);
    if(!Local && Distance>5920) return;
    float Gain=Cue.Strength;
    const bool Landing=Cue.Kind==EBeat::Land;
    bool Water=Cue.Type==1;
    const auto& Cell=R->Island.Sample(Cue.Pos);
    auto Surface=EStuff::Soil;
    if(Cue.Type==2 || Cue.Type==3) Surface=EStuff::Metal;
    else if(R->Field.Pieces.IsValidIndex(Cue.Surface)) Surface=R->Field.Pieces[Cue.Surface].Type;
    else if(Cell.Road<365 && Cell.Burn<66) Surface=EStuff::Pavement;
    else if(Cell.Rock>144) Surface=EStuff::Stone;
    const TCHAR* SurfaceKey=TEXT("Soil");
    if(Surface==EStuff::Metal || Surface==EStuff::Fuel) SurfaceKey=TEXT("Metal");
    else if(Surface==EStuff::Pavement || Surface==EStuff::Concrete || Surface==EStuff::Plaster) SurfaceKey=TEXT("Hard");
    else if(Surface==EStuff::Plank || Surface==EStuff::Timber) SurfaceKey=TEXT("Wood");
    else if(Surface==EStuff::Stone || Surface==EStuff::Rock || Surface==EStuff::Roof) SurfaceKey=TEXT("Stone");
    else if(Cue.Pos.Z<19) SurfaceKey=TEXT("Water");
    else if(Cue.Pos.Z<294) SurfaceKey=TEXT("Sand");
    if(Cue.Type>=4)
    {
        FString Name;
        float Level;
        float Pan=0, Rate=1, Range=1840;
        if(Cue.Type==4 || Cue.Type==5)
        {
            Name=Cue.Type==4?TEXT("FProneDown"):TEXT("FProneUp");
            Level=Cue.Type==4?.34f:.29f;
        }
        else
        {
            const bool Crawl=Cue.Type==6;
            const bool Hard=Surface==EStuff::Metal || Surface==EStuff::Pavement || Surface==EStuff::Plaster ||
                Surface==EStuff::Plank || Surface==EStuff::Timber || Surface==EStuff::Concrete || Surface==EStuff::Roof;
            const TCHAR* Face=Hard?TEXT("Hard"):Cell.Hay>74?TEXT("Grass"):TEXT("Grit");
            const int Elbow=FMath::FloorToInt(S.Posture.Stride/PI)&1;
            Name=FString(Crawl?TEXT("FCrawl"):TEXT("FSlide"))+Face+FString::FromInt(Crawl?Elbow:int(Uniform(0.f,1.999f)));
            if(Crawl)
            {
                Rate=Uniform(.963f,1.04f);
                Pan=Elbow?-.239f:.239f;
            }
            Range=Crawl?993:3290;
            Level=Crawl?.235f:.41f;
        }
        if(Local) Queue(Name,Level,Rate,Pan).Ambience=.083f;
        else Spatial(Name,Cue.Pos+Up(34),Level*1.14f,Range,Rate,.15f);
        return;
    }
    float Pan=FMath::Cos(S.Step)*.19f;
    float Pitch=Uniform(.95f,1.05f);
    FString Key=Cue.Type==3?Pick(TEXT("FLadder"),4):Water?Pick(TEXT("FSwim"),4):
        Pick(FString(TEXT("FStep"))+SurfaceKey,6);
    if(Local)
    {
        Queue(Key,.318f*Gain,Pitch,Pan).Ambience=.094;
        if(!Water)
        {
            auto& Kit=Queue(Pick(TEXT("FKit"),4),.135f*Gain,Uniform(.96f,1.05f),-Pan);
            Kit.Wait=Uniform(.018f,.062f);
        }
        if(Landing) Queue(Pick(TEXT("FLand"),3),.42f*Gain,Pitch);
        if(!Water && Cue.Type==0 && Cue.Surface<0 && Cell.Hay>103 && Last>NextFoley)
        {
            Queue(Pick(TEXT("FLeaf"),4),.17f*Gain,Uniform(.86f,1.05f),-Pan);
            NextFoley=Last+Uniform(.28f,.61f);
        }
    }
    else
    {
        // Nearby opponents should be discernible through doors and separated
        // from the wearer's own kit. Reduce concealment when sprinting.
        float Range=Water?4290.f:Landing?5690.f:(2970.f+1940.f*S.Run)*(1.f-.54f*S.Crouch);
        Spatial(Key,Cue.Pos+Up(29),.44f*Gain,Range,Pitch,.13);
        if(Landing) Spatial(Pick(TEXT("FLand"),3),Cue.Pos+Up(58),.42f*Gain,Range,Pitch,.06f);
    }
}
void FSoundscape::Contacts(const FImpulse& Cue)
{
    const FVector P=Cue.Pos;
    const float Distance=FVector::Dist(R->Eye,P);
    if(Cue.Kind==EBeat::Impact || (Cue.Kind==EBeat::Splash && Cue.Strength<.8f))
    {
        if(++Impacts>9 || Distance>8540) return;
        FString Key=Cue.Kind==EBeat::Splash?TEXT("Water"):BreakwaterMix::Hits[FMath::Clamp(Cue.Type,0,16)];
        auto Variant=Pick(TEXT("GI")+Key,3);
        Spatial(Variant,P+Cue.Normal*6,.42f*Cue.Strength,8410,Uniform(.89,1.12),.11);
        return;
    }
    if(Cue.Kind==EBeat::Debris)
    {
        if(++Parts>6 || Distance>18700) return;
        EStuff Kind=EStuff(Cue.Type);
        const TCHAR* Family=Kind==EStuff::Glass?TEXT("DGlass"):
            Kind==EStuff::Metal || Kind==EStuff::Wheel?TEXT("DSteel"):
            Kind==EStuff::Plank || Kind==EStuff::Tree || Kind==EStuff::Timber?TEXT("DWood"):
            Kind==EStuff::Shrub || Kind==EStuff::Cloth?TEXT("DEarth"):TEXT("DStone");
        auto& E=Spatial(Pick(Family,3),P,Uniform(.26f,.39f)/FMath::Sqrt(float(Parts)),17600,Uniform(.88f,1.13f),.15f);
        E.Wait+=Uniform(0,.14f);
        return;
    }
    if(Cue.Kind==EBeat::Collapse)
    {
        if(R->Field.Buildings.IsValidIndex(Cue.Type) && R->Field.Buildings[Cue.Type].Fabric)
        {
            Spatial(Pick(TEXT("DSteel"),3),P,.4f,27600,.79f,.14f);
            return;
        }
        FString Name=Distance<15600?Pick(TEXT("DCave"),3):Pick(TEXT("DDistant"),2);
        Spatial(Name,P,.66f,82700,Uniform(.92f,1.07f),.16f);
        return;
    }
    bool Water=Cue.Kind==EBeat::Splash;
    if(Cue.Type==BWGun::Frag && Water && Cue.Strength==1)
    {
        Spatial(Pick(TEXT("GIWater"),3),P,.52,7410);
        return;
    }
    EDeath Cause=EDeath(Cue.Type);
    bool Frag=Cause==EDeath::Grenade;
    float Power=FMath::Clamp(Cue.Strength,.69f,1.52f);
    float Near=1-Ramp(9350,16400,Distance);
    if(Near>.02f)
    {
        FString Key=Water?Pick(TEXT("DWater"),3):Frag?Pick(TEXT("GFrag"),3):
            Cause==EDeath::Crash || Cause==EDeath::Blast?Pick(TEXT("DWreck"),3):
            Cause==EDeath::Zone?Pick(TEXT("DShell"),4):Pick(TEXT("DBlast"),4);
        Spatial(Key,P,.65f*FMath::Sqrt(Power*Near),35400,Uniform(.936f,1.05f),.21);
        if(!Water && R->Island.Ground(P)>P.Z-272 && !Frag)
        {
            auto& Dust=Spatial(Pick(TEXT("DEarth"),3),P,.38f*Near,12400,Uniform(.88f,1.14f),.07f);
            Dust.Wait+=.096f;
        }
    }
    if(Near<.97f)
        Spatial(Pick(TEXT("DFar"),4),P,.5f*FMath::Sqrt((1-Near)*Power),102500,Uniform(.876f,1.09f),.11);
    if(Distance<1070*Power)
    {
        Shock=FMath::Max(Shock,.86f*(1.f-Ramp(240,1070*Power,Distance)));
        Queue(TEXT("URing"),.15f*Shock,Uniform(.9f,1.04f));
    }
}

void FSoundscape::Respond(const FImpulse& Event)
{
    const FVector At=Event.Pos;
    const float D=FVector::Dist(R->Eye,At);
    const int K=Event.Type;
    const auto Owner=Event.Who;
    const bool Mine=Owner==R->Watching;
    const float Fade=Event.Strength;
    const float Drift=Uniform(.951f,1.051f);
    const auto& Actor=R->Troops.IsValidIndex(Owner)?R->Troops[Owner]:R->Subject();
    auto Fidget=[&](const FString& Clip,float Gain,float Pitch=1.f,float Pan=.0f)->FAudioEvent&
    {
        if(!Mine) return Spatial(Clip,At,Gain,3840,Pitch,.08);
        auto& Sound=Queue(Clip,Gain,Pitch,Pan);
        Sound.Ambience=.096;
        return Sound;
    };
    switch(Event.Kind)
    {
        case EBeat::Shot:
        {
            bool Quiet=Event.Surface==1 && K<BWGun::HandheldCount;
            if(D>(Quiet?15000:71300)) break;
            bool Heavy=K>=BWGun::Shotgun || K==4 || K==1;
            const auto* Weapon=BreakwaterMix::Guns[FMath::Clamp(K,0,int32(BWGun::Count)-1)];
            float Pitch=Uniform(.983,1.016);
            if(Quiet)
            {
                const bool Empty=K==BWGun::Bolt && Actor.Bag.Key()==K && !Actor.Bag.Hand().Rounds;
                auto Clip=Empty?Pick(TEXT("GQuietBoltLast"),2):Pick(FString(TEXT("GQuiet"))+Weapon,4);
                if(Mine)
                {
                    auto& Voice=Queue(Clip,.42f,Pitch,.06f);
                    Voice.Ambience=.086f+Room*.147f;
                    Intensity=FMath::Max(Intensity,.59f);
                }
                else
                {
                    const float Part=Ramp(2460,5130,D);
                    if(Part<.99f) Spatial(Clip,At,.39f*FMath::Sqrt(1-Part),8520,Pitch,.14f);
                    if(Part>.01f) Spatial(Pick(TEXT("GQFar"),3),At,.29f*FMath::Sqrt(Part),15000,Pitch,.058f,-1,true);
                }
                break;
            }
            if(Mine)
            {
                const bool Open=K==BWGun::Bolt && Actor.Bag.Key()==K && !Actor.Bag.Hand().Rounds;
                auto& Voice=Queue(Open?Pick(TEXT("GBoltLast"),2):Pick(FString(TEXT("G"))+Weapon,4),K>=BWGun::HandheldCount?.58f:.635f,Pitch,.065);
                Voice.Ambience=.15f+Room*.156f;
                if(Roof>.7f && K>=BWGun::HandheldCount) Voice.Filter=12860;
                Intensity=1;
                break;
            }
            if(R->Troops.IsValidIndex(Owner))
            {
                if(D>17650 && Last-LastReport[Owner]<.116f) break;
                LastReport[Owner]=Last;
            }
            float Blend=Ramp(3880,6880,D);
            if(Blend<.99f)
                Spatial(Pick(FString(TEXT("G"))+Weapon,4),At,.58f*FMath::Sqrt(1-Blend),Heavy?25100:16600,Pitch,.145f);
            if(Blend>.01f)
                Spatial(Pick(FString(TEXT("GF"))+Weapon,2),At,.46f*FMath::Sqrt(Blend),
                    Heavy?71300:(K==2 || K==3?28700:48800),Pitch,.068f,-1,true,D<16000);
            break;
        }
        case EBeat::Step: case EBeat::Land: Steps(Event); break;
        case EBeat::Drone:
            if(K==4) Fidget(Pick(TEXT("GDry"),3),.15f,1.66f,-.21f);
            if(K==0) Fidget(TEXT("FRadioIn"),.26f);
            if(K==1) Fidget(TEXT("FRadioOut"),.23f);
            if(K==2 && Mine) Queue(TEXT("UWarning"),.23f,.86f);
            if(K==3 && Mine) Queue(TEXT("FRadioOut"),.42f,.69f);
            break;
        case EBeat::Scatter:
            if(D<11200)
            {
                Spatial(Pick(TEXT("AGull"),4),At,.319f,11200,Drift,.22);
                auto& Response=Spatial(Pick(TEXT("AGull"),4),At+Event.Normal*505+Up(317),.199f,8600,Drift*1.103,.081);
                Response.Wait+=Uniform(.277f,.73f);
                NextBird=Last+Uniform(9.2,17.4);
            }
            break;
        case EBeat::Focus:
            if(K==0) Fidget(TEXT("FBreath0"),.086f,1.22f);
            else if(K==1) Fidget(TEXT("FBreath1"),.117f,.95f);
            else if(K>3) Fidget(Pick(TEXT("FKit"),4),.256f,Drift); 
            else Fidget(Pick(TEXT("GDry"),3),.17f,K==3?1.52f:1.32f,.107f);
            break;
        case EBeat::Scan:
            if(Mine) Queue(TEXT("UTrack"),K?.237f:.138f,K?1.073f:.86f);
            break;
        case EBeat::Airdrop:
            if(K==0)
            {
                Queue(TEXT("FRadioIn"),.17f,.91f);
                Queue(TEXT("UMap"),.19f,1.05f).Wait=.32f;
            }
            if(K==1) Spatial(TEXT("FChute"),At,.69f,31200,.79,.19);
            if(K==2)
            {
                Spatial(Pick(TEXT("DWood"),3),At+Up(42),.63f,21800,.74f,.12);
                Spatial(Pick(TEXT("FLand"),3),At+Up(72),.54f,13300,.74f,.21);
            }
            if(K==3) Spatial(Pick(TEXT("DSteel"),3),At+Up(34),.28f,7600,1.12f);
            break;
        case EBeat::Trail:
            // The recording ends at impact. Propagate its delay by the same
            // air path as the blast so the tone leads into the strike.
            if(D<20100)
                Spatial(Pick(TEXT("DPass"),4),At+Up(792),.32f,20100,1,.21f);
            break;
        case EBeat::Broadside:
            if(D<15100)
                Spatial(Pick(TEXT("GCannon"),4),At,.64f,17200,.76f,.27f);
            Spatial(Pick(TEXT("DFar"),4),At,.59f,136000,.92f,.26f);
            break;
        case EBeat::Impact: case EBeat::Debris: case EBeat::Explosion:
        case EBeat::Collapse: case EBeat::Splash: Contacts(Event);break;
        case EBeat::Flyby:
        {
            int Sign=(((At-R->Eye)|R->Look.RotateVector(FVector::RightVector))>0)?1:-1;
            bool Big=BWGun::Heavy(K) || K==BWGun::Bolt;
            Queue(Big?Pick(TEXT("GWhiz"),3):Pick(TEXT("GSnap"),6),Uniform(.31,.49),Drift,Sign*Uniform(.51,.91)).Ambience=.19;
            break;
        }
        case EBeat::Casing:
            Spatial(Event.Surface==BWGun::Shotgun?Pick(TEXT("GHull"),3):Pick(TEXT("GCase"),4),At,.189f,1780,Drift,.069);break;
        case EBeat::Reload:
            Fidget(FString(TEXT("GR"))+BreakwaterMix::Guns[FMath::Clamp(Actor.Bag.Key(),0,int32(BWGun::HandheldCount)-1)]+FString::FromInt(K),.38f,Drift,-.176);break;
        case EBeat::Dry: Fidget(Pick(TEXT("GDry"),3),.39f,Drift,.13);break;
        case EBeat::Switch: Fidget(FString(TEXT("GS"))+BreakwaterMix::Guns[FMath::Clamp(K,0,int32(BWGun::HandheldCount)-1)],.35f,Drift,.09);break;
        case EBeat::Pin: Fidget(TEXT("GPin"),.41f,Drift,-.22f);break;
        case EBeat::Throw: Fidget(TEXT("GThrow"),.34f,Drift,.21f);break;
        case EBeat::Bounce: Spatial(Pick(TEXT("GBounce"),4),At,Fade*.39f,5290,Drift,.16);break;
        case EBeat::Jump: Fidget(K?Pick(TEXT("FVault"),2):Pick(TEXT("FJump"),3),.35f,Drift);break;
        case EBeat::Tool:
            if(K<0) Fidget(Pick(TEXT("FKit"),4),.27f,.917f,-.21f);
            else if(K<=4) Fidget(K==1?TEXT("GFitCan"):K==2?TEXT("GFitMX"):TEXT("GFitLamp"),.36f,1,-.12f);
            else if(K<=6) Fidget(K==5?TEXT("GFlipUp"):TEXT("GFlipDown"),.37f,1,.047f);
            else if(K>=9) Fidget(K==9?TEXT("GNVDown"):TEXT("GNVUp"),.34f,1,-.06f);
            else Fidget(K==7?TEXT("GLampOn"):TEXT("GLampOff"),.32f,Drift,-.067f);
            break;
        case EBeat::Start:
            if(K==int(EManipulation::Heal)) Fidget(TEXT("FHeal"),.31f);
            if(K==int(EManipulation::Plate)) Fidget(TEXT("FPlate"),.35f);
            if(K==int(EManipulation::Inspect)) Fidget(Pick(TEXT("FKit"),4),.23f,Drift);
            if(K==int(EManipulation::Melee)) Fidget(Pick(TEXT("GShove"),2),.39f,Drift);
            break;
        case EBeat::Med: Fidget(TEXT("FHealSet"),.34f);break;
        case EBeat::Plate: Fidget(TEXT("FPlateSet"),.37f);break;
        case EBeat::Chute: Fidget(K?TEXT("GThrow"):TEXT("FChute"),K?.19f:.48f,Drift);break;
        case EBeat::Supply:
            Fidget(TEXT("FChest"),.4f,Drift);
            if(Mine) Queue(TEXT("UPickup"),.18f).Wait=.24f;
            break;
        case EBeat::Pickup:
            Fidget(Pick(TEXT("FKit"),4),.28f,Drift);
            if(Mine) Queue(TEXT("UPickup"),.17f,1.16f);
            break;
        case EBeat::Undercarriage:
            Fidget(K?TEXT("VGearDown"):TEXT("VGearUp"),.33f,Drift);
            break;
        case EBeat::Board:
            Fidget(FString(TEXT("VBoard"))+FString::FromInt(K),.38f,Drift);
            if(Mine) Queue(FString(TEXT("VStart"))+FString::FromInt(K),.37f).Wait=.22f;
            else Spatial(FString(TEXT("VStart"))+FString::FromInt(K),At,.38f,14700,Drift).Wait+=.14f;
            break;
        case EBeat::Door: Fidget(FString(TEXT("VDoor"))+FString::FromInt(K),.36f,Drift);break;
        case EBeat::Belt: Fidget(K==BWGun::Coax || K==BWGun::Pod?TEXT("VBelt1"):TEXT("VBelt0"),.32f);break;
        case EBeat::Crash:
            Spatial(FString(TEXT("VCrash"))+FString::FromInt(K),At,.51f*FMath::Clamp(Fade,.19f,1.07f),19300,Drift,.19f);
            break;
        case EBeat::VehicleHit:
            Spatial(FString(TEXT("VHit"))+FString::FromInt(K),At,.4f*FMath::Min(Fade,1.35f),11000,Drift,.08);break;
        case EBeat::Jet:
            Queue(K==1?TEXT("VJet1"):TEXT("VJet0"),.52f*(1-Ramp(4200,36000,D)),1,K?.51f:-.51f).Ambience=.23;
            break;
        case EBeat::Green: Queue(TEXT("VGreen"),.37).Ambience=.21;break;
        case EBeat::Utility:
            switch(K)
            {
            case BWKit::Draw: Fidget(TEXT("GSmokeDraw"),.35f,Drift,-.22f); break;
            case BWKit::Throw: Fidget(TEXT("GSmokeThrow"),.36f,Drift,.22f); break;
            case BWKit::Bounce: Spatial(Pick(TEXT("GSmokeBounce"),2),At,.405f,4770,Drift,.12f); break;
            case BWKit::Pop: Spatial(TEXT("GSmokePop"),At,.51f,9280,Drift,.17f); break;
            case BWKit::Plant: Fidget(TEXT("GPackPlant"),.36f); break;
            case BWKit::Toss: Fidget(TEXT("GPackToss"),.36f); break;
            case BWKit::Click: Fidget(TEXT("GPackClick"),.367f); break;
            case BWKit::Stick: Spatial(TEXT("GPackStick"),At,.48f,5260,Drift,.08f); break;
            }
            break;
        case EBeat::Bridge:
            switch(K)
            {
            case 0: Fidget(TEXT("VSpanRelay"),.31f); break;
            case 1: Spatial(TEXT("VSpanBell"),At,.4f,22950,1,.21f); break;
            case 2: Spatial(TEXT("VSpanGate"),At,.38f,13400,1,.115f); break;
            case 3: Spatial(TEXT("VSpanHigh"),At,.54f,29500,1,.249f); break;
            case 4: Spatial(TEXT("VSpanLow"),At,.6f,32700,1,.27f); break;
            }
            break;
        case EBeat::Ramp: Queue(TEXT("VRamp"),.46,1,.04).Ambience=.21;break;
        case EBeat::Hit:
            if(Last>=NextHit)
            {
                Queue(K==2?TEXT("UHead"):K==1?TEXT("UArmor"):TEXT("UHit"),.21f,Drift);
                NextHit=Last+.044;
            }
            break;
        case EBeat::Hurt:
            if(Last>=NextPing)
            {
                Queue(Pick(TEXT("FPain"),4),.36f,Drift);
                NextPing=Last+.44f;
            }
            break;
        case EBeat::Death: Queue(TEXT("UKill"),.24f,Drift);break;
        case EBeat::Ping: Queue(TEXT("UPing"),.23f,1,0,-1,true);break;
        case EBeat::Select: Queue(TEXT("UClick"),.19f*Fade,Drift,0,-1,true);break;
        case EBeat::Warning:
            if(Mine) Queue(K==4?TEXT("UHull"):K==5?TEXT("VStall"):K==6?TEXT("VAltitude"):TEXT("UWarning"),
                K>=5?.28f:.29f,K==2?1.14f:1.f);
            break;
        case EBeat::Lost: Queue(TEXT("UOut"),.37f);break;
        case EBeat::Won: Queue(TEXT("UWin"),.42f);break;
        default: break;
    }
}
