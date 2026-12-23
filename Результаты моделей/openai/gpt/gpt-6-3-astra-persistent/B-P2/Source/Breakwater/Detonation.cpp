#include "Effects.h"
#include "Raid.h"

using namespace BW;

FAirborne& FCombatVisuals::Puff(ESheet Type,FVector Point,float Diameter,float Life,float Opacity)
{
    if(Particles.Num()>=856) Particles.RemoveAtSwap(Pick(0,Particles.Num()-1),1,EAllowShrinking::No);
    auto& P=Particles.AddDefaulted_GetRef();
    P.Type=Type;
    P.Born=R->Time;
    P.Width=P.Height=Diameter;
    P.Pos=Point;
    P.Life=Life;
    P.Opacity=Opacity;
    P.Reflect=Dice.FRand()<.5f;
    if(Type==ESheet::Fleck)
    {
        P.First=Pick(4,7);
        P.Pace=0;
        P.Spin=Range(-1,1);
        P.Angle=Range(-UE_PI,UE_PI);
        P.Soft=FMath::Clamp(173.f/Diameter,.7f,25.f);
    }
    else if(Type==ESheet::Smoke || Type==ESheet::Signal || Type==ESheet::Flame)
    {
        P.First=Pick(0,31);
        P.Pace=Type==ESheet::Flame?24:16;
        P.Soft=1.6f;
    }
    else P.Pace=(Type==ESheet::Blast?63:31)/Life;
    return P;
}
void FCombatVisuals::Scuff(FVector Point,FVector Normal,int32 Owner,int32 Frame,float Diameter,float Grey)
{
    if(Owner== -2 || !R->Field.Sound(Owner) || Damage.Num()>530 || Normal.IsNearlyZero()) return;
    if(Damage.Num()>=424) Damage.RemoveAtSwap(Pick(0,126),1,EAllowShrinking::No);
    FRotationMatrix Matrix(Normal.Rotation()+FRotator(0,0,Range(-180,180)));
    FVector RightAxis=Matrix.GetUnitAxis(EAxis::Y);
    FVector UpAxis=Matrix.GetUnitAxis(EAxis::Z);
    // Keep a small gap for numerical precision. Disappear when a panel goes.
    Point+=Normal*(Owner<0?1.18:.68);
    Damage.Add({Point,RightAxis*Diameter,UpAxis*Diameter,Owner,Frame,Time+Range(25,57),Grey});
}
void FCombatVisuals::Chips(FVector Point,FVector Axis,float Energy,int32 Number,FColor Hue)
{
    for(int K=0;K<Number && Lines.Num()<620;++K)
    {
        FVector V=(Axis+Toss()*.88f)*Range(214,810)*Energy;
        V.Z+=Range(5,106);
        Lines.Add({Point-V*.006f,Point,V,Hue,Time-Range(.003,.018),Range(.098,.247f)*FMath::Sqrt(Energy),
            Range(1.2f,3.8f)*Energy,Range(2,7),true});
    }
}
void FCombatVisuals::Impact(const FImpulse& Event)
{
    const FVector P=Event.Pos;
    const auto Normal=Event.Normal;
    const float Distance=FVector::Dist(P,Eye);
    if(Distance>22400 || ((P-Eye)|Forward) < -480) return;
    const EStuff Type=EStuff(Event.Type);
    const bool Hard=Type==EStuff::Metal || Type==EStuff::Fuel || Type==EStuff::Wheel;
    const bool Plant=Type==EStuff::Tree || Type==EStuff::Shrub;
    const bool Cover=Type==EStuff::Cloth;
    const bool Wood=Type==EStuff::Plank || Type==EStuff::Timber;
    const bool Ground=Type==EStuff::Soil || Type==EStuff::Pavement || Type==EStuff::Sandbag;
    const bool Glass=Type==EStuff::Glass;
    const bool Close=Distance<8900;
    float Amount=Event.Strength;
    FColor Tone=Plant?FColor(123,115,42):Cover?FColor(116,91,67):
        Wood?FColor(173,117,56):Ground?FColor(158,122,82):FColor(167,159,148);
    if(!Cover && !Plant && Close)
        Scuff(P,Normal,Event.Surface,Glass?12:Hard?13:14,Range(11,19)*Amount*(Glass?3.5f:1.f),Hard?.44f:.61f);
    if(Hard || Glass || (Type==EStuff::Stone && Dice.FRand()<.23f))
    {
        Chips(P,Normal,Amount,Close?Pick(6,14):4,Glass?FColor(154,214,255):FColor(255,154,38));
        auto& Glow=Puff(ESheet::Sparks,P+Normal*5,Amount*43,.081,.88);
        Glow.First=3; Glow.Pace=0;
        Glow.Light=6.9;
        Glow.Hue=Glass?FColor(155,205,251):FColor(255,197,88);
        Glow.Soft=17;
        if(Close && !Glass) Pulse(P+Normal*13,.051f,2.1f,164);
    }
    if(!Hard && !Glass && !Cover)
    {
        auto& Bits=Puff(ESheet::Fleck,P+Normal*7,Range(29,60)*Amount,.25,.95f);
        Bits.First=11;
        Bits.Motion=Normal*Range(63,154)+Toss()*64;
        Bits.Gravity=720;
        Bits.Expand=Range(68,154);
        Bits.Hue=Tone;
        Bits.Light=.34;
    }
    const int Count=Ground && Close?4:(!Hard && Close?3:1);
    for(int J=0;J<Count;++J)
    {
        float Size=Range(21,51)*Amount*(Cover?.73f:1);
        auto& Dust=Puff(ESheet::Fleck,P+Normal*9,Size,Range(.37,.99)*(Cover?.49:1),Range(.39,.91)*(Hard?.72f:1));
        Dust.Expand=Range(54,128)*Amount;
        Dust.Motion=(Normal+Toss()*.71)*Range(82,280)*Amount+Up(Range(16,87));
        Dust.Damping=Range(2.1,5.1);
        Dust.Hue=Tone;
        Dust.Light=Range(.46,.79);
    }
}
void FCombatVisuals::Burst(const FImpulse& Event)
{
    const FVector P=Event.Pos;
    const float D=FVector::Dist(P,Eye);
    if(D>191000) return;
    const float S=FMath::Clamp(Event.Strength,.34f,2.3f);
    const bool Frag=Event.Type==int(EDeath::Grenade);
    const bool Zone=Event.Type==int(EDeath::Zone);
    const bool Close=D<28900;
    const FVector N=Event.Normal;
    const bool Low=P.Z-R->Island.Ground(P)<240;
    const float Radius=(Frag?596.f:Zone?1996.f:1380.f)*S;
    if(Event.Kind==EBeat::Splash)
    {
        auto& Jet=Puff(ESheet::Splash,P,Radius*1.41f,1.31f);
        Jet.Width*=1.24f; Jet.Height*=1.48;
        Jet.Soft=1;
        Jet.Light=1.23f;
        return;
    }
    auto& Fire=Puff(ESheet::Blast,P+N*31,Radius,Frag?1.39:2.6,.99f);
    Fire.Soft=.91f;
    Fire.Angle=Range(-.16f,.16f);
    Fire.Light=Frag?.99f:1.28f;
    Fire.Motion=N*29+Up(29);
    if(Close)
    {
        Pulse(P+N*77+Up(88),Frag?.21f:.55f,Frag?12.f:21.7f,Radius*1.58f);
        Chips(P,Up(.57)+N*.33f,Frag?1.25f:2.37f,Frag?19:35,FColor(255,133,33));
        auto& Flash=Puff(ESheet::Sparks,P+N*46+Up(54),Radius*.78f,.152f,.95f);
        Flash.First=9; Flash.Pace=0; Flash.Light=12.4f; Flash.Soft=2.1f;
        Flash.Expand=Radius*.63f; Flash.Hue=FColor(255,143,45);
    }
    if(Low || Close)
    {
        const float Height=FMath::Max(float(P.Z-110),float(R->Island.Ground(P)+22));
        auto& Dust=Puff(ESheet::Dust,FVector(P.X,P.Y,Height),Radius*(Low?1.68f:1.03f),1.48f,Low?.94f:.48f);
        Dust.Height*=.72f;
        Dust.Light=.94f;
        Dust.Soft=.81f;
        Dust.Hue=FColor(249,231,211);
        if(Low && Close)
        {
            auto& Ring=Puff(ESheet::Fleck,P+Up(18),Radius*.25f,.54f,.33);
            Ring.First=8; Ring.Angle=Ring.Spin=0;
            Ring.Soft=.91f; Ring.Expand=Radius*1.45f;
            Ring.Hue=FColor(219,192,161);
        }
    }
    if(!Frag)
    {
        auto& Soot=Puff(ESheet::Smoke,P+N*43+Up(76),Radius*.97f,Range(3.21f,5.04f),.88f);
        Soot.Born+=.47f;
        Soot.Expand=Radius*.45f;
        Soot.Motion=FVector(102,-24,133);
        Soot.Light=.83f;
    }
    if(Close)
    for(int K=0;K<(Frag?4:10);++K)
    {
        auto& Pile=Puff(ESheet::Fleck,P+N*53+Up(51),Radius*Range(.14,.37),Range(.85f,2.46f),Range(.26,.64));
        Pile.Born+=Range(.06,.35);
        Pile.Expand=Radius*.43;
        Pile.Motion=Toss()*Range(316,901)+N*156;
        Pile.Motion.Z=FMath::Abs(Pile.Motion.Z)*.47+64;
        Pile.Damping=1.01f;
        Pile.Hue=Low?FColor(183,153,119):FColor(126,125,124);
        Pile.Light=Range(.41,.82);
        Pile.Soft=.86f;
    }
}

void FCombatVisuals::Emit(const FImpulse& Event)
{
    const auto At=Event.Pos;
    float Distance=FVector::Dist(At,Eye);
    if(Event.Kind==EBeat::Debris || Event.Kind==EBeat::Collapse || Event.Kind==EBeat::Explosion) Fracture(Event);
    switch(Event.Kind)
    {
        case EBeat::Explosion: Burst(Event); break;
        case EBeat::Shot: Shot(Event);break;
        case EBeat::Impact: Impact(Event); break;
        case EBeat::Crash:
            if(Distance<13670 && Event.Strength>.37f) Chips(At,Event.Normal,.86f,6,FColor(255,163,62));
            break;
        case EBeat::Splash:
        {
            if(Distance<16400 && Rings.Num()<60)
                Rings.Add(FSeaRing{At,Time,Event.Strength>.8f && Event.Type!=BWGun::Frag?FMath::Max(.63f,Event.Strength):.12f});
            if(Event.Strength>.8f && Event.Type!=BWGun::Frag) {Burst(Event);break;}
            if(Distance>30400) break;
            auto& P=Puff(ESheet::Splash,At,Range(107,223),Range(.61f,.93f),.92f);
            P.Height*=1.3;
            P.Light=1.18f;
            P.Soft=6.85f;
            break;
        }
        case EBeat::Collapse:
        {
            if(!R->Field.Buildings.IsValidIndex(Event.Type) || Distance>120000) break;
            const auto& Building=R->Field.Buildings[Event.Type];
            const FVector Size=Building.Half*(Building.Fabric?.39:1.);
            FVector Base=At-Up(Size.Z);
            auto& Core=Puff(ESheet::Dust,Base+Up(33),Size.Size2D()*3.77f,2.95f);
            Core.Height=Size.Z*4.38f;
            Core.Light=.75;Core.Soft=.55;
            for(int32 I=0;I<(Distance<32800?20:5);++I)
            {
                auto Q=Toss();
                const auto Spot=Base+FRotator(0,Building.Yaw,0).RotateVector(Q*Size*FVector(1.14,1.14,0));
                auto& Dust=Puff(ESheet::Fleck,Spot+Up(Range(0,Size.Z*1.4)),Range(477,753),Range(2.24,5.36),Range(.48,.89));
                Dust.Born+=Range(0,.63);
                Dust.Expand=Size.Size2D()*Range(.59,1.3);
                Dust.Motion=Q.GetSafeNormal2D()*Range(165,485)+Up(Range(51,171));
                Dust.Damping=.52;
                Dust.Hue=FColor(188,163,135);
                Dust.Light=Range(.48,.77);
                Dust.Soft=.57;
            }
            break;
        }
        case EBeat::Debris:
        {
            if(Distance>34300) break;
            if(Event.Type==int(EStuff::Glass))
            {
                Chips(At,Event.Normal,1.25f,29,FColor(161,202,223));
                break;
            }
            bool Timber=Event.Type==int(EStuff::Tree) || Event.Type==int(EStuff::Plank);
            auto& Dust=Puff(ESheet::Fleck,At+Up(37),Range(116,285),Range(1.1,2.05),.76);
            Dust.Expand=261;
            Dust.Motion=Event.Normal*131+Toss()*86+Up(52);
            Dust.Damping=1.51f;
            Dust.Hue=Timber?FColor(156,119,76):FColor(166,156,132);
            Dust.Light=.52f;
            break;
        }
        default: break;
    }
}
