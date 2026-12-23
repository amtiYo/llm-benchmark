#include "Effects.h"
#include "Raid.h"
#include "RHITypes.h"

using namespace BW;

// A local, world-aligned field is shaded inside the ocean material. The
// record of each turn stays in the water after the rudder returns to centre.
// R prop turbulence, G pressure ridges, B local shadow, A trapped air.
namespace Keel
{
    constexpr int Size=448;
    constexpr float Step=38.f;
    constexpr float Width=Size*Step;
    constexpr float Radius=Width*.5f;
    struct FChart
    {
        FVector Origin;
        FColor* Texels=nullptr;
        void Allocate(FVector Eye)
        {
            Origin={FMath::GridSnap(Eye.X,Step*12.)-Radius,FMath::GridSnap(Eye.Y,Step*12.)-Radius,0};
        }
        // Draw an oriented pressure ellipse, optionally hollow, clipped
        // to the current tile. Max compositing keeps foam from accumulating
        // into hard-edged overexposed disks in tight turns.
        void Oval(FVector P,FVector Axis,float Span,float Beam,float R,float G,float B,float A,float Inner=0)
        {
            float U=(P.X-Origin.X)/Step-.5f;
            float V=(P.Y-Origin.Y)/Step-.5f;
            float W=Span/Step,H=Beam/Step;
            float CX=Axis.X,CY=Axis.Y;
            float RX=FMath::Abs(CX*W)+FMath::Abs(CY*H);
            float RY=FMath::Abs(CY*W)+FMath::Abs(CX*H);
            if(U+RX<0 || U-RX>Size || V+RY<0 || V-RY>Size) return;
            int X0=FMath::Max(0,int(U-RX)),Y0=FMath::Max(0,int(V-RY));
            int X1=FMath::Min(Size-1,int(U+RX+1)),Y1=FMath::Min(Size-1,int(V+RY+1));
            if(!Texels)
            {
                Texels=static_cast<FColor*>(FMemory::Malloc(Size*Size*sizeof(FColor),64));
                FMemory::Memzero(Texels,Size*Size*sizeof(FColor));
            }
            float DX=CX/W,DY=CY/W,UX=-CY/H,UY=CX/H;
            R=Sat(R)*255; G=Sat(G)*255; B=Sat(B)*255; A=Sat(A)*255;
            const float Peak=.5f*(Inner+1);
            const float Band=2.f/(1-Inner);
            for(int Y=Y0;Y<=Y1;++Y)
            {
                FColor* Row=Texels+Y*Size;
                float T=(Y-V)*DY+(X0-U)*DX,Q=(Y-V)*UY+(X0-U)*UX;
                for(int X=X0;X<=X1;++X,T+=DX,Q+=UX)
                {
                    float D=T*T+Q*Q;
                    if(D>=1 || D<Inner) continue;
                    float Value=Inner<=0?1-D:1-FMath::Abs(D-Peak)*Band;
                    float K=Value*Value*(3.f-2.f*Value);
                    auto& C=Row[X];
                    C.R=FMath::Max(C.R,uint8(R*K));
                    C.G=FMath::Max(C.G,uint8(G*K));
                    C.B=FMath::Max(C.B,uint8(B*K));
                    C.A=FMath::Max(C.A,uint8(A*K));
                }
            }
        }
        void Hull(FVector P,FVector Axis,float Length,float Beam,float Weight)
        {
            // Extend a little past the waterline into the direct reflection.
            Oval(P,Axis,Length*1.41f,Beam*1.72f,0,0,.79f*Weight,.0f);
            Oval(P,Axis,Length*1.04f,Beam*1.33f,0,.31f*Weight,0,.02f,.51f);
        }
    };
}

void FCombatVisuals::Wash()
{
    bool Stamp=Time>=NextSwirl;
    if(Stamp)
    {
        NextSwirl=Time+.052f;
        for(const auto& V:R->Fleet.List)
        {
            if(!V.Boat() || V.Wreck || FMath::Abs(V.Speed)<166) continue;
            if(FVector::DistSquared2D(Eye,V.Pos)>24600.*24600.) continue;
            const FVector X=V.Axis();
            const auto Axis=V.Velocity.GetSafeNormal2D();
            const float Speed=FMath::Abs(V.Speed);
            const float Drift=FMath::Clamp(float(V.Velocity|Right(X))*.44f,-231.f,231.f);
            Swirls.Add(FFoamLine{V.Pos-X*V.Data().Length*.77,Axis.IsNearlyZero()?X:Axis,Time,
                V.Jet()?1.37f:1.f,Speed,(V.Steering*.73f+(V.YawRate*.005f))*FMath::Sign(V.Speed),Drift});
        }
        Swirls.RemoveAllSwap([&](const FFoamLine& It){return Time-It.Born>9.75f;},EAllowShrinking::No);
        Rings.RemoveAllSwap([&](const FSeaRing& It){return Time-It.Born>1.8f+It.Scale*4.f;},EAllowShrinking::No);
    }
    if(Time<NextWaves && HasWater) return;
    if(Eye.Z>16100 && !HasWater) return;
    Keel::FChart M;
    M.Allocate(Eye);
    bool Dynamic=false;
    for(const auto& V:R->Fleet.List)
    {
        if(FVector::DistSquared2D(Eye,V.Pos)>14700.*14700. || V.Pos.Z>3260 || V.Pos.Z< -146) continue;
        if(!V.Boat())
        {
            if(V.Kind()==MotorHeli && V.Engine>.23 && R->Island.Ground(V.Pos)<-5)
            {
                float Size=684+V.Pos.Z*.54;
                float Power=Ramp(3120,210,V.Pos.Z)*V.Engine;
                if(Power>.034f)
                {
                    M.Oval(V.Pos,V.Axis(),Size,Size*1.14f,.22f*Power,.92f*Power,0,.87f*Power,.43f);
                    M.Oval(V.Pos,V.Axis(),Size*1.37f,Size*1.37f,0,0,.16f*Power,.5f*Power);
                    Dynamic=true;
                }
            }
            continue;
        }
        const float Speed=FMath::Abs(V.Speed);
        const auto X=V.Axis();
        const auto Y=Right(X);
        float Weight=Ramp(-135,-12,V.Pos.Z);
        float Thrust=Ramp(80,1770,Speed);
        float Size=V.Jet()?1.36f:1.f;
        M.Hull(V.Pos-X*42,X,V.Data().Length,V.Data().Width+22,Weight);
        if(Thrust<.03f) continue;
        Dynamic=true;
        const auto Stern=V.Pos-X*(V.Data().Length*.97f);
        M.Oval(Stern-X*Size*183,X,364*Size,172*Size,Thrust*.83f,.12f*Thrust,0,Thrust*.68f);
        for(int Side:{-1,1})
        {
            auto Edge=V.Pos+X*(V.Data().Length*.27f)+Y*V.Data().Width*Side*.98f;
            auto Direction=(X-Y*(Side*.34f)).GetSafeNormal2D();
            M.Oval(Edge,Direction,371*Size,123*Size,Thrust*.42f,Thrust,0,Thrust*.8f);
        }
    }
    // Long hulls break up the reflection of the sky at a grazing angle.
    const auto& Ship=R->Field.Escort;
    if(Ship.Hull>=0 && FVector::DistSquared2D(Eye,Ship.Berth.GetLocation())<19500.*19500.)
        M.Hull(Ship.Berth.GetLocation(),Ship.Berth.GetUnitAxis(EAxis::X),4780,681,1);
    const auto& Ferry=R->Island.Sites[10];
    const auto Roller=Ferry.At(11668,0);
    if(FVector::DistSquared2D(Eye,Roller)<20100.*20100.)
    {
        M.Hull(Roller,Ferry.X,4400,1336,.98f);
        M.Hull(Ferry.At(9452,0),Ferry.X,2157,1187,.74f);
    }
    const auto& P=R->Island.Strait;
    if(P.Site>=0 && FVector::Dist2D(Eye,P.At(.5f*P.Length()))<.5f*P.Length()+15100)
    {
        const auto& Str=R->Island.Sites[P.Site];
        for(float X=1200;X<P.Length();X+=2400)
        {
            for(int Side:{-1,1})
            {
                auto Q=P.At(X,Side*268);
                M.Hull(Q,Str.X,182,137,.76f);
            }
            if(FMath::Abs(X-P.Hinge())>121 || !R->Field.Viaduct.Open)
                M.Oval(P.At(X+733,-17),Str.X,2190,952,0,0,.41f,0);
        }
    }
    for(const auto& Line:Swirls)
    {
        float Age=Time-Line.Born;
        if(Age>9.72 || FVector::DistSquared2D(Line.Point,Eye)>17900.*17900.) continue;
        Dynamic=true;
        float Size=Line.Size;
        float Power=Ramp(110,1612,Line.Speed);
        float K=Power*(1-Ramp(.2,7.3,Age))*FMath::Exp(-.34f*Age);
        const FVector X=Line.Axis,Y=Right(X);
        float Shift=(1-FMath::Exp(-Age*1.92f));
        auto P0=Line.Point-X*(122*Size*Shift)+Y*(Line.Drift+Line.Throw*118)*Shift;
        float Wide=Size*(156+79*Age+142*Shift);
        float Retain=Power*(1-Ramp(.34f,9.72f,Age));
        M.Oval(P0,X,228+48*Age,Wide,.94f*K,.08f*K,0,Retain*.94f);
        if(Age<2.1 && Line.Speed>947)
            M.Oval(P0+Y*(Line.Throw*94),X,215,Wide*.51f,K,.28f*K,0,Retain);
        // Diverging pressure ridges propagate along each deposit's own
        // transverse axis. This fans them apart on the outside of a turn.
        for(int Side:{-1,1})
        {
            float Frontage=FMath::Cos(Line.Born*20.8f+Side*1.14f);
            float Radius=(219+.134f*Line.Speed*Age+132*Shift+Frontage*14*Shift)*Size;
            float Width=(126+Age*56+34*Shift)*Size;
            float Slope=1.f-FMath::Clamp(Line.Throw*Side,-.84f,.84f)*.32f;
            auto Edge=Line.Point+X*(266*Size)+Y*(Side*Radius+Line.Drift*Shift);
            float Wave=K*(.95f-.35f*Shift+Frontage*.249f*Shift);
            M.Oval(Edge,X,266+37*Age,Width,.16f*Wave,Wave*Slope,0,Retain*.31f);
            if(Age>.35f && Age<6.68f)
            {
                auto Second=Edge-Y*Side*Width*1.14;
                M.Oval(Second,X,242+25*Age,Width*.68f,0,.43f*Wave*Ramp(.35f,.86f,Age),0,.19f*Retain);
            }
        }
    }
    for(const auto& Ring:Rings)
    {
        const float Age=Time-Ring.Born;
        const float Width=(112+Age*413)*FMath::Sqrt(Ring.Scale);
        float Strength=Ramp(1.8f+Ring.Scale*4,.02f,Age);
        const FVector X=FVector::ForwardVector;
        M.Oval(Ring.Point,X,Width,Width,.38f*Strength,Strength,0,.62f*Strength,.543f);
        M.Oval(Ring.Point,X,Width*.9f,Width*.9f,.3f*Strength,.13f*Strength,0,.54f*Strength);
        Dynamic=true;
    }
    NextWaves=Time+(Dynamic?.0215f:.118f);
    if(!M.Texels)
    {
        if(HasWater) R->Island.Water->SetVectorParameterValue(TEXT("Swirl"),FLinearColor::Black);
        HasWater=false;
        return;
    }
    HasWater=true;
    if(!WaterFilm)
    {
        WaterFilm=R->Keep(UTexture2D::CreateTransient(Keel::Size,Keel::Size,PF_B8G8R8A8));
        WaterFilm->SRGB=false;
        WaterFilm->NeverStream=true;
        WaterFilm->Filter=TF_Bilinear;
        WaterFilm->AddressX=WaterFilm->AddressY=TA_Clamp;
        WaterFilm->UpdateResource();
        R->Island.Water->SetTextureParameterValue(TEXT("Wash"),WaterFilm);
    }
    auto Region=new FUpdateTextureRegion2D(0,0,0,0,Keel::Size,Keel::Size);
    WaterFilm->UpdateTextureRegions(0,1,Region,4*Keel::Size,4,reinterpret_cast<uint8*>(M.Texels),
        [](uint8* Bytes,const FUpdateTextureRegion2D* A){FMemory::Free(Bytes);delete A;});
    R->Island.Water->SetVectorParameterValue(TEXT("Swirl"),
        FLinearColor(M.Origin.X+Keel::Radius,M.Origin.Y+Keel::Radius,1.f/Keel::Width));
}
