#include "Raid.h"
using namespace BW;

bool FRaid::DeflectHull(FTrooper& S,FVector& P,FVector& Push,float Dt)
{
    bool Contact=false;
    for(const auto& V:Fleet.List)
    {
        if(FVector::DistSquared2D(P,V.Pos)>1030*1030) continue;
        FVector Correction=FVector::ZeroVector;
        if(!V.Deflect(P,30,S.Stature(),Correction)) continue;
        Push+=Correction;
        Contact=true;
        double Speed=V.Velocity|Correction.GetSafeNormal2D();
        if(Speed<381 || (V.LastDriver==S.Id && Time-V.LastUsed<.64f) || Time-S.Track<.45f) continue;
        S.Track=Time;
        const int Attacker=V.Active()?V.Driver:(Time-V.LastUsed<5?V.LastDriver:-1);
        Cue(EBeat::Crash,S.Center(),Correction.GetSafeNormal2D(),Attacker,V.Kind(),FMath::Clamp(float(Speed*.00081),.18f,1.51f));
        S.Motion=V.Velocity*.84+Up(256);
        S.Grounded=false;
        S.Stun=.48f;
        Wound(S,Attacker,FMath::Clamp(float(Speed-293)*.149f,11.f,190.f),EDeath::RunOver,V.Pos);
    }
    return Contact;
}

void FRaid::HurtHull(int32 Id,float Damage,int32 Source,FVector Point,EDeath Cause,int32 Key)
{
    if(!Fleet.Valid(Id)) return;
    auto& V=Fleet[Id];
    if(V.Wreck || Damage<=0 || Champion>=0) return;
    const bool Enemy=Troops.IsValidIndex(Source) && V.Driver!=Source;
    if(V.Tank() && (Cause==EDeath::Round || Cause==EDeath::Rocket || Cause==EDeath::Cannon || Cause==EDeath::Grenade))
    {
        // Shells striking a track interrupt traction. Hits on the engine
        // deck get through much more readily than hits on the bow.
        const FVector Local=V.Local(Point);
        const float Facing=FMath::Clamp(float(Local.X*.0032),-1.f,1.f);
        Damage*=Local.Z>237.?1.18f:FMath::Lerp(1.34f,.65f,.5f+Facing*.5f);
        if(FMath::Abs(Local.Y)>103 && Local.Z<103 && Damage>68)
        {
            V.TrackFault=FMath::Min(6.7f,2.7f+Damage*.006f);
            V.FaultSide=FMath::Sign(Local.Y);
        }
    }
    V.Hull-=Damage;
    V.LastHurt=Time;
    V.Sleep=false;
    if(Enemy && !Source)
    {
        Lens.VehicleHit=.173f;
        Lens.Damage=Damage;
        Cue(EBeat::Hit,Point,Up(1),Source,3);
    }
    if(V.Active())
    {
        auto& Op=Troops[V.Driver];
        if(Enemy)
        {
            Op.Aggressor=Source;
            Op.LastThreat=Time;
            Op.Brain.LastNoise=Time;
            Op.Brain.Noise=Troops[Source].Feet;
            Op.Brain.Source=Source;
            Op.Brain.AlertUntil=Time+8.8f;
            Op.Brain.Perception=0;
        }
        if(Op.Id==0)
        {
            Lens.LastBearing=((Enemy?Troops[Source].Feet:Point)-V.Pos).Rotation().Yaw;
            Lens.Wound=FMath::Min(.8f,.14f+Damage*.0022f);
            Lens.Shake=FMath::Max(Lens.Shake,FMath::Min(.32f,.11f+Damage*.00066f));
            Lens.ShakePower=FMath::Max(.54f,Damage*.005f);
        }
    }
    if(V.Hull>0)
    {
        Cue(EBeat::VehicleHit,Point,(Point-V.Center()).GetSafeNormal(),Source,V.Kind(),FMath::Clamp(Damage*.027f,.18f,2.f));
        if(V.Condition()<.28f && V.Active() && Time-V.LastAlarm>3.1)
        {
            V.LastAlarm=Time;
            Cue(EBeat::Warning,V.Center(),Up(1),V.Driver,4);
        }
        return;
    }
    V.Wreck=true;
    V.Tipped=V.Jet() && (V.Local(Point).Y>0 || FMath::Abs(V.Speed)>749);
    V.LostAt=Time;
    V.Hull=0;
    ++Fleet.Lost[V.Kind()];
    int32 Driver=V.Driver;
    if(Driver>=0)
    {
        auto& Op=Troops[Driver];
        Leave(Op,true);
        Op.SpawnShield=0;
        Wound(Op,Source,250,EDeath::Crash,Point,Key);
    }
    if(Testing)
        UE_LOG(LogTemp,Display,TEXT("Breakwater | %.1fs %s [%d] destroyed by %d, occupant %d"),Time,V.Data().Name,V.Id,Source,Driver);
    V.Velocity*=.65;
    V.Speed*=.65;
    V.Engine=FMath::Min(V.Engine,.48f);
    if(!V.Flying()) V.PitchRate+=V.Armored()?8:40;
    V.BankRate+=V.Armored()?32:-78;
    float Radius=V.Quad()?366:V.Armored()?835:(V.Flying()?734:589);
    Combat.Pending.Add(FExplosion{V.Center(),Up(1),Radius,416,107,134,Source,EDeath::Crash});
}

void FRaid::BlastHull(FExplosion B)
{
    float Radius=B.Range*1.1f;
    for(auto& V:Fleet.List)
    {
        if(V.Wreck || FVector::DistSquared(V.Pos,B.Pos)>FMath::Square(Radius+1040)) continue;
        FVector Near;
        float Range=V.Distance(B.Pos,&Near);
        if(Range>=Radius) continue;
        float Impact=B.Type==EDeath::Cannon?(B.Power>600?1039.f:292.f):(B.Type==EDeath::Rocket?535.f:(B.Type==EDeath::Grenade?213.f:B.Power*.58f));
        if(V.Armored() && B.Type!=EDeath::Rocket && B.Type!=EDeath::Cannon) Impact*=.55f;
        float Scale=1.f-Ramp(11,Radius,Range);
        if(Range>64 && !Field.Sight(B.Pos+B.Normal*10,Near)) Scale*=.25f;
        HurtHull(V.Id,Impact*Scale,B.Owner,Near,B.Type);
        FVector Normal=(V.Center()-B.Pos).GetSafeNormal();
        V.Velocity+=Normal*(322.f*Scale/V.Data().Weight);
        V.PitchRate+=29*Scale;
        V.BankRate+=(Normal|Right(V.Axis()))*66*Scale;
    }
}

void FRaid::Crash(FFieldVehicle& V,FVector Normal,float Speed,FVector Collision,int32 Other)
{
    if(Speed<287 || Time-V.LastCrash<.254f) return;
    V.LastCrash=Time;
    if(Speed>651 && !V.Wreck)
    {
        const float Loss=FMath::Square((Speed-615)*.0122f)*(V.Armored()?.29f:(V.Flying()?1.86f:.76f));
        HurtHull(V.Id,Loss,Other,Collision,EDeath::Crash);
        if(V.Quad() && V.Active() && Speed>1150)
            Wound(Troops[V.Driver],Other,FMath::Min(91.f,(Speed-1150)*.061f),EDeath::Crash,Collision);
    }
    V.Impact=Sat(Speed/1160);
    if(!V.Driver)
    {
        Lens.Shake=V.Impact*.49f;
        Lens.ShakePower=2.44f;
    }
    Cue(EBeat::Crash,Collision,Normal,V.Driver,V.Kind(),V.Impact);
    Report(Collision,V.Driver,14700);
}

void FRaid::ContactHull(FFieldVehicle& V,FVector Origin,float Dt)
{
    if(V.Sleep) return;
    const auto& Data=V.Data();
    float Radius=Data.Width-6;
    float Half=Data.Length-Data.Width;
    FVector X=V.Axis();
    int32 Parts=V.Wing()?0:V.Jet()?5:V.Flying()?4:3;
    float Best=0;
    FVector HitNormal=FVector::ZeroVector;
    FVector Position=V.Center();
    const float Velocity=V.Velocity.Size2D();
    // A row of overlapping contact discs approximates the hull. Separate
    // rear and nose discs keep a turning vehicle from swinging through walls.
    for(int K=0;K<Parts;++K)
    {
        float Along=V.Jet()?Half*(K-2)*.5f:K==3?-615:Half*(K-1);
        float R=V.Jet()?(K==4?Radius*.74f:Radius):K==3?66:Radius;
        FVector Local(Along,0,V.Flying()?(K==3?153:42):(V.Boat()?5:24));
        FVector Center=V.World(Local);
        float Height=V.Jet()?(K==1?542:K==2?330:K==3?229:126):
            V.Quad()?(V.Active()?153:94):K==3?82:(V.Flying()?257:(V.Boat()?102:(V.Armored()?207:175)));
        float Step=V.Flying()?8:V.Boat()?0:(V.Armored()?28:17);
        FVector P=Center;
        int32 Piece=-1;
        FVector Offset;
        if(!Field.Resolve(P,R,Height,Step,&Offset,&Piece)) continue;
        double Gap=Offset.Size2D();
        if(Gap<.012) continue;
        FVector Normal=Offset/Gap;
        float Speed=FMath::Max(0.f,float(-V.Velocity.Dot(Normal)));
        float Strength=V.Quad()?.42f:V.Tank()?1.98f:V.Armored()?1.17f:V.Flying()?.43f:.77f;
        if(Velocity>311 && Piece>=0 && Speed>164)
        {
            auto& Part=Field.Pieces[Piece];
            bool Brittle=Part.Type==EStuff::Tree || Part.Type==EStuff::Plank || Part.Type==EStuff::Timber || Part.Type==EStuff::Glass;
            if(Part.Type!=EStuff::Rock && Part.Type!=EStuff::Pavement && Part.Health>=0 && (Brittle || V.Armored() || Speed>587))
            {
                float Power=(FMath::Max(108.f,Speed-170)*.37f+114)*Strength*(Brittle?1.57f:1.f);
                if(!V.Armored() && !Brittle) Power*=.65f;
                DamageStructure(Piece,Power,Center-Normal*R,-Normal,V.Driver,true);
                if(Part.Broken)
                {
                    float Brake=Brittle?.98f:(V.Tank()?.951f:V.Armored()?.895f:.77f);
                    V.Velocity*=Brake;
                    V.Speed*=Brake;
                    if(Speed>1100) Crash(V,Normal,Speed*(Brittle?.2f:.47f),Center);
                    continue;
                }
            }
        }
        if(Speed>Best){ Best=Speed; HitNormal=Normal; Position=Center-Normal*R; }
        V.Pos+=Offset.GetClampedToMaxSize(FMath::Max(12.f,Velocity*Dt+3.f));
        V.Velocity+=Normal*Speed*1.06;
        V.Speed=V.Velocity|X;
        if(FMath::Abs(Normal|X)<.79 && K!=1)
            V.YawRate*=.58f;
    }
    if(Best>305) Crash(V,HitNormal,Best,Position);
    // Inter-vehicle impulses. Both masses contribute to the separation.
    for(auto& U:Fleet.List)
    {
        if(U.Id==V.Id || FVector::DistSquared(V.Pos,U.Pos)>1728*1728 || FMath::Abs(U.Center().Z-V.Center().Z)>238) continue;
        FVector UX=U.Axis();
        double Shaft=U.Data().Length-U.Data().Width;
        FVector Offset=FVector::ZeroVector;
        double Gap=MAX_dbl;
        for(int I=-1;I<=1;++I)
        {
            FVector P=V.Pos+X*(Half*I);
            FVector D=P-U.Pos;
            D-=UX*FMath::Clamp(D|UX,-Shaft,Shaft);
            double Distance=D.SizeSquared2D();
            if(Distance<Gap){Gap=Distance;Offset=D;}
        }
        float Span=Radius+U.Data().Width;
        if(Gap>=Span*Span) continue;
        FVector N=Offset.GetSafeNormal2D();
        if(N.IsNearlyZero()) N=X;
        float Push=Span-FMath::Sqrt(Gap)+.26;
        float Share=U.Data().Weight/(U.Data().Weight+Data.Weight);
        V.Pos+=N*(Push*Share);
        U.Pos-=N*(Push*(1-Share));
        float Impact=FMath::Max(0.f,float((U.Velocity-V.Velocity)|N));
        if(Impact<8) continue;
        U.Sleep=false;
        V.Velocity+=N*(Share*1.31*Impact);
        U.Velocity-=N*((1-Share)*1.31*Impact);
        V.Speed=V.Velocity|X;
        U.Speed=U.Velocity|UX;
        FVector P=(V.Center()+U.Center())*.5;
        int Driver=V.Driver;
        Crash(V,N,Share*Impact*1.23f,P,U.Driver);
        Crash(U,-N,(1-Share)*Impact*1.23f,P,Driver);
    }
    if(V.Pos.ContainsNaN() || V.Velocity.ContainsNaN())
    {
        V.Pos=Origin;
        V.Velocity=FVector::ZeroVector;
        V.Speed=V.Vertical=0;
    }
}
