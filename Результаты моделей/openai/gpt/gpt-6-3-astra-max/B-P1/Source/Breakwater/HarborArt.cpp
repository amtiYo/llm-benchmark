#include "HarborArt.h"

namespace HarborArt
{
FVector2D Size(int32 Type)
{
    static const FVector2D Footprints[] = {
        {800,1050}, {950,1300}, {1240,1440}, {880,1120}, {680,680},
        {540,540}, {610,245}, {80,440}, {1420,550}, {165,125}, {670,670}
    };
    static_assert(UE_ARRAY_COUNT(Footprints)==Count);
    return Footprints[FMath::Clamp(Type,0,int32(Count)-1)];
}

namespace Detail
{
using V = FVector;
static constexpr double Tau = 6.283185307179586;
static V Polar(double Radius, double Angle, double Z)
{
    return V(Radius*FMath::Cos(Angle),Radius*FMath::Sin(Angle),Z);
}

static FColor Shade(FColor Col, double Value)
{
    auto Ch = [Value](uint8 X){ return uint8(FMath::Clamp(X*Value,0.,255.)); };
    return FColor(Ch(Col.R),Ch(Col.G),Ch(Col.B),Col.A);
}

// A construction plane. S runs along a facade, D is positive toward the street.
// Keeping this frame on a single wall also keeps its dressings on the correct
// destructible section when the wall is blown out.
struct FFace
{
    V O, N, U;
    FFace(V Base,V Normal) : O(Base),N(Normal),U(-Normal.Y,Normal.X,0) {}
    V Pt(double S,double Z,double D=0) const { return O + U*S + N*D + V(0,0,Z); }
    void Box(FGeo& G, double S,double Z,double D,double W,double H,double Depth,FColor Col) const
    {
        G.Box(Pt(S,Z,D),V(Depth,W,H),Col,N.Rotation());
    }
    void Patch(FGeo& G,double S,double Z,double D,double W,double H,FColor Col) const
    {
        G.Quad(Pt(S-W*.5,Z-H*.5,D),Pt(S+W*.5,Z-H*.5,D),
               Pt(S+W*.5,Z+H*.5,D),Pt(S-W*.5,Z+H*.5,D),Col);
    }
    void Stripe(FGeo& G,double S,double Z,double D,double W,double H,double Skew,FColor Col) const
    {
        G.Quad(Pt(S-W*.5-Skew*.5,Z-H*.5,D),Pt(S+W*.5-Skew*.5,Z-H*.5,D),
               Pt(S+W*.5+Skew*.5,Z+H*.5,D),Pt(S-W*.5+Skew*.5,Z+H*.5,D),Col);
    }
    void Digit(FGeo& G,int32 DigitValue,double S,double Z,double D,double H,FColor Col) const
    {
        static constexpr uint8 Segments[]={0x3f,0x06,0x5b,0x4f,0x66,0x6d,0x7d,0x07,0x7f,0x6f};
        const int32 Mask=Segments[DigitValue%10];
        const double T=H*.125;
        if(Mask&1)  Patch(G,S,Z+H*.4375,D,.54*H,T,Col);
        if(Mask&2)  Patch(G,S+H*.2075,Z+H*.215,D,T,.292*H,Col);
        if(Mask&4)  Patch(G,S+H*.2075,Z-H*.215,D,T,.292*H,Col);
        if(Mask&8)  Patch(G,S,Z-H*.4375,D,.54*H,T,Col);
        if(Mask&16) Patch(G,S-H*.2075,Z-H*.215,D,T,.292*H,Col);
        if(Mask&32) Patch(G,S-H*.2075,Z+H*.215,D,T,.292*H,Col);
        if(Mask&64) Patch(G,S,Z,D,.54*H,T,Col);
    }
    void Label(FGeo& G,double S,double Z,double D,double Scale=1.) const
    {
        Patch(G,S,Z,D,32*Scale,19*Scale,C(0xdcd3bb));
        Patch(G,S,Z+6*Scale,D+.22,32*Scale,5*Scale,C(0xeb9022));
        for(int32 I=0;I<3;++I)
            Patch(G,S-3*Scale,Z-I*2.7*Scale,D+.25,(I%2?14.:20.)*Scale,Scale,C(0x282e2a));
        Patch(G,S+10*Scale,Z-2.7*Scale,D+.25,4*Scale,7*Scale,C(0x282e2a));
    }
    void Lamp(FGeo& G,double S,double Z,double D=0) const
    {
        Box(G,S,Z,D+5,35,16,10,C(0x283336,145));
        Box(G,S,Z-1,D+11,26,8,4,C(0xffcf85,0));
        Box(G,S,Z+7,D+11,38,2,14,C(0x41494b,130));
    }
};

struct FBuilder
{
    int32 Kind;
    double X,Y,H;
    FRandomStream Rand;
    TArray<FHarborPart>& Parts;
    FColor Paint,Trim,Cornice,Skirt,Plinth,Roof;
    int32 Lot;
    bool bCivil;
    static constexpr double Thick=22;
    static constexpr double Deck=10;
    static constexpr double Sill=110;

    FBuilder(int32 Type,int32 Seed,TArray<FHarborPart>& Out)
        : Kind(Type), X(Size(Type).X*.5), Y(Size(Type).Y*.5),
          H(Type==Depot?515.:Type==Station?352.:338.), Rand(Seed), Parts(Out),
          Lot(Rand.RandRange(10,98)), bCivil(Type==Villa||Type==Taverna)
    {
        static constexpr uint32 Render[]={0xdbcdb0,0xd4a170,0xe7dabe,0xd5bca4,0xc38971,0xe5cc98,0xbec5ba};
        static constexpr uint32 Shutters[]={0x345754,0x315e70,0x616d57,0x4a776f,0x3b545f,0x8c5348};
        static constexpr uint32 Clay[]={0xb6603c,0xa65a38,0xc07450,0x925039,0xb5754f};
        static constexpr uint32 Warehouses[]={0x788782,0x687983,0x9e9c85,0x986552,0x80919c};
        int32 Tint=Rand.RandRange(0,4);
        Paint=C(Render[Rand.RandRange(0,6)]);
        Trim=C(Shutters[Rand.RandRange(0,5)]);
        Cornice=C(0xe4d8bd);
        Skirt=Shade(Paint,.73);
        Plinth=C(0x978e7a);
        Roof=C(Clay[Tint]);
        if(Kind==Taverna)
        {
            Paint=C(0xe4decc);
            Skirt=Shade(Trim,1.3);
        }
        else if(Kind==Depot)
        {
            Paint=C(Warehouses[Tint],185);
            Cornice=C(0x363f44,148);
            Trim=C(0x47535a,140);
            Plinth=C(0x89887f);
            Skirt=C(0x747673);
            Roof=C(Tint%2?0x696d6c:0x848682,174);
        }
        else if(Kind==Station)
        {
            Paint=C(Tint%2?0xaca99a:0xbab9ad);
            Cornice=C(0x616359);
            Trim=C(0x454d48,190);
            Skirt=C(0x656c5c);
            Plinth=C(0x77756a);
        }
        Parts.Reset();
        Parts.Reserve(24);
    }

    FGeo& Part(V A, V B, float HP, bool bFloor=false, bool bRoof=false)
    {
        FHarborPart& P=Parts.AddDefaulted_GetRef();
        P.Bounds=FBox(ForceInit);
        P.Bounds+=A;
        P.Bounds+=B;
        P.HP=HP;
        P.bFloor=bFloor;
        P.bRoof=bRoof;
        return P.Geo;
    }

    double R(double A,double B) { return Rand.FRandRange(float(A),float(B)); }

    // Long tapered rust and rain deposits below exposed edges.
    void Stains(FGeo& G,const FFace& F,double Start,double End,double Top,double Height,
                double D,FColor Ground,int32 N)
    {
        if(End-Start<8) return;
        for(int32 I=0;I<N;++I)
        {
            const double W=FMath::Min(R(1.6,12.),(End-Start)*.29);
            const double S=R(Start+W,End-W);
            const double L=R(.2,1.)*Height;
            const FColor Tone=Shade(Ground,R(.78,.93));
            G.Tri(F.Pt(S-W,Top,D),F.Pt(S-W*.7,Top-L,D),F.Pt(S+W,Top,D),Tone);
            G.Tri(F.Pt(S-W*.5,Top,D+.08),F.Pt(S+W*.8,Top-L*.53,D+.08),F.Pt(S+W,Top,D+.08),Tone);
        }
    }

    void Floor();
    void Wall(const FFace& F,double A,double B,double Bottom,double Top,
              bool bSill=false,bool bHeader=false,bool bCorner=false);
    void Face(const FFace& F,double Extent,int32 Mode);
    void Shutter(FGeo& G,const FFace& F,double S,double W,double Ledge,double Top);
    void Cover();
    void Pitched(FGeo& G);
    void Terrace(FGeo& G);
    void Ceiling(FGeo& G);
    void FrontDetails(FGeo& G,const FFace& F,double HalfDoor,double HeaderZ);
    void House();
    void Lighthouse();
    void Radio();
    void Cargo();
    void Jersey();
    void Dock();
    void Pallet();
    void Cistern();
};

void FBuilder::Floor()
{
    FGeo& G=Part(V(-X,-Y,-120),V(X,Y,Deck),10000,true);
    G.Box(V(0,0,-55),V(X*2,Y*2,130),Plinth);
    const double DX=X-Thick,DY=Y-Thick;
    const FColor Base=bCivil?C(0xa89880):C(0x787970);
    G.Box(V(0,0,9),V(DX*2,DY*2,2.4),Shade(Base,.76));
    const int32 NX=FMath::RoundToInt(2*DX/(bCivil?66.:198.));
    const int32 NY=FMath::RoundToInt(2*DY/(bCivil?66.:198.));
    for(int32 I=0;I<NX;++I)
    for(int32 J=0;J<NY;++J)
    {
        double L=DX*(2.*I/NX-1.)+.48;
        double B=DY*(2.*J/NY-1.)+.48;
        double D=L+2*DX/NX-.96,T=B+2*DY/NY-.96;
        const double Fade=(I==0 || J==0 || I==NX-1 || J==NY-1)?.91:1.;
        G.Quad(V(L,B,10.4),V(D,B,10.4),V(D,T,10.4),V(L,T,10.4),Shade(Base,Fade*R(.93,1.07)));
    }
    if(!bCivil)
    {
        double Entry=Kind==Depot?240.:100.;
        for(int32 Sign : {-1,1})
        {
            double VY=Sign*(Entry+18);
            G.Box(V(0,VY,10.5),V(2*DX,7,.4),C(0xc89134));
            for(int32 I=0;I<7;++I)
                G.Box(V((I-3)*DX*.29,VY+Sign*14,10.6),V(44,4,.4),C(0xc4bda9));
        }
    }
    else
    {
        // Geometric knotted runner just inside the entrance.
        double RX=X-181;
        G.Box(V(RX,0,10.9),V(247,157,.9),C(0x86463a));
        G.Box(V(RX,0,11.4),V(236,146,.6),C(0xc19265));
        G.Box(V(RX,0,11.8),V(228,138,.5),C(0x683733));
        for(int32 I=-1;I<=1;++I)
        {
            const double CX=RX+I*73;
            G.Quad(V(CX-34,0,12.3),V(CX,-60,12.3),V(CX+34,0,12.3),V(CX,60,12.3),C(0xa8593f));
            G.Quad(V(CX-15,0,12.6),V(CX,-31,12.6),V(CX+15,0,12.6),V(CX,31,12.6),C(0xb58a5b));
        }
    }
}

void FBuilder::Shutter(FGeo& G,const FFace& F,double S,double W,double Ledge,double Top)
{
    double Z=(Top+Ledge)*.5,Height=Top-Ledge;
    F.Box(G,S,Z,5,W,Height,6,Shade(Trim,.8));
    for(int32 Sign : {-1,1})
    {
        F.Box(G,S+(W*.5-3.5)*Sign,Z,9,7,Height,3,Trim);
        F.Box(G,S,Z+Sign*(Height*.5-5),9,W-14,10,3,Trim);
    }
    F.Box(G,S,Z,9,W-14,8,3,Trim);
    for(int32 I=0;I<16;++I)
    {
        double Z1=Ledge+10+I*(Height-20)/16.;
        double Z2=Z1+(Height-20)/16.-.9;
        FColor Tone=Shade(Trim,R(.9,1.07));
        G.Quad(F.Pt(S-W*.5+7,Z1,10.3),F.Pt(S+W*.5-7,Z1,10.3),
               F.Pt(S+W*.5-7,Z2,8.1),F.Pt(S-W*.5+7,Z2,8.1),Tone);
    }
    for(int32 Sign : {-1,1})
        F.Patch(G,S,Z+Sign*(Height*.5-17),11,W-5,3,C(0x343936,135));
}

void FBuilder::Wall(const FFace& F,double A,double B,double Bottom,double Top,
                    bool bSill,bool bHeader,bool bCorner)
{
    const double W=B-A, Height=Top-Bottom, S=(B+A)*.5,Z=(Top+Bottom)*.5;
    FGeo& G=Part(F.Pt(A,Bottom,-Thick),F.Pt(B,Top),Kind==Depot?110.f:Kind==Station?195.f:135.f);
    F.Box(G,S,Z,-Thick*.5,W,Height,Thick,Paint);
    const bool Tall=!bHeader&&!bSill;
    const double Waist=Kind==Station?98.:Kind==Depot?100.:51.;
    const FColor Inside=bCivil?C(0xd1c4ad):C(0x9e9e94);
    // Warm lime plaster behind the wall, darker skirting where the floor meets it.
    FFace In(F.Pt(0,0,-Thick),-F.N);
    In.Patch(G,-S,Z,.18,W,Height,Inside);
    if(!bHeader)
    {
        In.Box(G,-S,Deck+7,1.4,W,14,2.8,bCivil?C(0x584439):C(0x52574f));
        In.Patch(G,-S,Deck+16,.24,W,4,Shade(Inside,.76));
        F.Box(G,S,(Waist+Deck)*.5,1.2,W,Waist-Deck,2.5,Skirt);
        F.Box(G,S,Waist+2,1.2,W,4,3.8,Shade(Skirt,1.25));
        F.Patch(G,S,Deck+3,2.62,W,6,Shade(Skirt,.7));
        if(bCivil)
        {
            for(int32 I=0;I<2;++I)
            {
                double A0=A;
                while(A0<B-3)
                {
                    const double B0=FMath::Min(B,A0+R(26,79));
                    F.Patch(G,(A0+B0)*.5,20.5+I*19.,2.8,B0-A0-1.6,17.4,Shade(Skirt,R(.89,1.15)));
                    A0=B0;
                }
            }
        }
        else if(Kind==Station)
        {
            F.Patch(G,S,Waist+10,.27,W,6,C(0xb0914f));
            F.Patch(G,S,Waist+17,.27,W,4,C(0x55584f));
        }
    }
    if(bSill)
    {
        F.Box(G,S,Top-4,-9,W+14,8,Thick+16,bCivil?Cornice:Trim);
        F.Box(G,S,Top-10.5,4,W+8,5,7,Shade(Cornice,.72));
        if(Kind==Station) F.Box(G,S,Top-15,6,W+24,6,10,Trim);
        Stains(G,F,A,B,Top-15,Top-Waist-20,.35,Paint,4);
    }
    if(Tall)
    {
        if(bCivil && bCorner)
        {
            const double Edge=S>0?B-10:A+10;
            for(int32 I=0;I<7;++I)
            {
                const double QW=I%2?19.:27.;
                F.Box(G,Edge+(S>0?-1.:1.)*(QW*.5-10),Deck+21.5+I*43,2,QW,41,5.7,
                      Shade(Cornice,R(.85,.96)));
            }
        }
        else if(Kind==Station)
        {
            for(double AZ=133;AZ<239;AZ+=90)
                F.Patch(G,S,AZ,.19,W,1.2,Shade(Paint,.65));
            for(double U=A+22; U<B-9; U+=108)
            {
                F.Patch(G,U,(Top+113)*.5,.19,1.,Top-113,Shade(Paint,.76));
                F.Patch(G,U+7,208,.35,2.8,2.8,C(0x6f6a61));
            }
        }
        if(W>50 && !bCorner && bCivil && F.N.X>0 && S<0)
        {
            F.Box(G,S,176,3.8,39,26,7,Trim);
            F.Digit(G,Lot/10,S-7,176,7.7,17,C(0xefddb7));
            F.Digit(G,Lot%10,S+7,176,7.7,17,C(0xefddb7));
        }
        Stains(G,F,A,B,Top-2,84,.42,Paint,FMath::Max(2,int32(W/31)));
    }
    if(bHeader)
    {
        F.Box(G,S,H-13,3,W,12,8,Cornice);
        F.Box(G,S,H-22,2,W,6,5,Shade(Cornice,.71));
        F.Box(G,S,H-4,6,W,8,14,Cornice);
        In.Patch(G,-S,H-6,.4,W,12,Shade(Inside,.68));
        Stains(G,F,A,B,H-26,FMath::Min(74.,H-Top+Height-28),.3,Paint,int32(W/51));
    }

    if(Kind==Depot && !bSill)
    {
        // Corrugated panels. Folded trapezoids keep the highlights at grazing angles.
        const double Z0=FMath::Max(Bottom,Waist+5), Z1=Top-(bHeader?25:0);
        const int32 N=FMath::Max(1,int32(W/24));
        for(int32 I=0;I<N;++I)
        {
            double R0=A+W*(I+.5)/N;
            G.Quad(F.Pt(R0-5,Z0),F.Pt(R0-3,Z0,3),F.Pt(R0-3,Z1,3),F.Pt(R0-5,Z1),Shade(Paint,.83));
            F.Patch(G,R0,(Z0+Z1)*.5,3,6,Z1-Z0,Shade(Paint,1.06));
            G.Quad(F.Pt(R0+3,Z0,3),F.Pt(R0+5,Z0),F.Pt(R0+5,Z1),F.Pt(R0+3,Z1,3),Paint);
        }
        if(Tall)
        {
            for(double U=A+6;U<B-7;U+=191)
            {
                F.Box(G,U,Z,5,12,Height,10,Trim);
                In.Box(G,-U,Z,5,12,Height,10,Trim);
            }
            if(F.N.X!=0 && W>210)
            {
                F.Box(G,S,222,6,174,113,5,Shade(Trim,.84));
                F.Digit(G,Lot/10,S-30,222,9,90,C(0xe4d9b8));
                F.Digit(G,Lot%10,S+30,222,9,90,C(0xe4d9b8));
                F.Label(G,S,137,6,1.5);
            }
        }
    }
}

void FBuilder::FrontDetails(FGeo& G,const FFace& F,double HalfDoor,double HeaderZ)
{
    if(Kind==Depot)
    {
        F.Box(G,0,HeaderZ+42,30,HalfDoor*2+34,80,68,C(0x424e54,150));
        F.Box(G,0,HeaderZ+43,63,HalfDoor*2+21,66,8,C(0x707778,153));
        for(int32 I=0;I<5;++I)
            F.Patch(G,0,HeaderZ+15+I*14,67.5,HalfDoor*2+20,3,C(0x4f5657,162));
        F.Lamp(G,0,HeaderZ+98,6);
    }
    else if(Kind==Taverna && F.N.X>0)
    {
        // Raised enamel lettering bends the light against the stucco.
        F.Box(G,0,HeaderZ+21,4,162,36,9,Trim);
        F.Patch(G,0,HeaderZ+21,8.75,154,31,C(0xe4cf99));
        F.Patch(G,0,HeaderZ+21,8.96,151,28,Trim);
        static constexpr uint8 Letters[4][7]={
            {15,16,16,16,16,16,15}, {14,17,17,31,17,17,17},
            {31,16,16,30,16,16,16}, {31,16,16,30,16,16,31}
        };
        for(int32 I=0;I<4;++I)
        for(int32 J=0;J<7;++J)
        for(int32 K=0;K<5;++K)
            if(Letters[I][J]&(16>>K))
                F.Patch(G,(I-1.5)*26+(K-2)*3.6,HeaderZ+21+(3-J)*3.2,9.3,3.67,3.24,C(0xf6e9c2));
        for(int32 Sign : {-1,1})
        {
            F.Patch(G,Sign*59,HeaderZ+21,9.4,17,2,C(0xd0a557));
            F.Patch(G,Sign*59,HeaderZ+21,9.4,2,11,C(0xd0a557));
        }
    }
    else if(Kind==Station && F.N.X>0)
    {
        F.Box(G,0,HeaderZ+39,13,310,64,18,Trim);
        F.Patch(G,-103,HeaderZ+39,22.4,56,48,C(0xa04331));
        F.Patch(G,-103,HeaderZ+39,22.7,34,11,C(0xf3eed9));
        F.Patch(G,-103,HeaderZ+39,22.8,11,34,C(0xf3eed9));
        F.Digit(G,Lot/10,72,HeaderZ+39,22.7,42,C(0xd3c5a6));
        F.Digit(G,Lot%10,106,HeaderZ+39,22.7,42,C(0xd3c5a6));
        for(int32 I=0;I<4;++I)
            F.Stripe(G,-47+I*23,HeaderZ+39,22.7,12,25,11,C(0xdfad56));
        F.Lamp(G,0,HeaderZ+6);
    }
    else
    {
        F.Lamp(G,0,HeaderZ+27,1.);
        if(Kind==Villa)
        {
            F.Box(G,0,H-52,51,HalfDoor*2+64,11,105,Trim);
            for(int32 Sign : {-1,1})
                G.Beam(F.Pt(Sign*(HalfDoor+18),HeaderZ,12),F.Pt(Sign*(HalfDoor+18),H-57,96),
                       5,7,C(0x563e31));
        }
    }
}

// 0 faces the street, 1 faces away, 2 is the shorter side elevation.
void FBuilder::Face(const FFace& F,double Extent,int32 Mode)
{
    constexpr double DoorHalves[]={87.,120.,240.,100.};
    const double Door=DoorHalves[Kind];
    const bool bIndustry=Kind==Depot;
    const bool OpenDoor=Mode!=2;
    const double Lintel=bIndustry?(OpenDoor?364.:330.):Kind==Station?244.:247.;
    const double Ledge=bIndustry?184.:Kind==Station?119.:Sill;
    const bool Windows=Mode==2||(Mode==0 && !bIndustry);
    const double Opening=Mode==2 ? (bIndustry?490.:Kind==Station?354.:203.)
                                 : (Kind==Taverna?194.:Kind==Station?163.:129.);
    const double Centre=Mode==2 ? 0. : (Extent+Door)*.5;
    const double Inner=Centre-Opening*.5,Outer=Centre+Opening*.5;
    for(int32 I : {-1,1})
    {
        const double Edge=Windows ? Outer : Door;
        Wall(F,(I<0?-Extent:Edge),(I<0?-Edge:Extent),Deck,Lintel,false,false,true);
        FGeo& Corner=Parts.Last().Geo;
        const double WindWidth=Edge-(OpenDoor?Door:0.);
        if(Windows)
        {
            const double Width=FMath::Min(Opening*.5-1,Extent-Edge-30.);
            if(bCivil)
                Shutter(Corner,F,I*(Edge+12+Width*.5),Width,Ledge,Lintel);
            F.Box(Corner,I*(Edge+4),(.5*(Lintel+Ledge)),0.,9,Lintel-Ledge,8,Cornice);
        }
        // Exposed zinc rainwater pipes are carried on one facade only.
        if(I==1 && Mode<2 && !bIndustry)
        {
            const double S=Extent-31;
            FColor Pipe=C(0x716b58,155);
            Corner.Tube(F.Pt(S,25,11),F.Pt(S,Lintel,11),5,Pipe,8);
            Corner.Tube(F.Pt(S,25,11),F.Pt(S,13,33),5,Pipe,8);
            for(int32 J=0;J<3;++J)
                F.Box(Corner,S,64+J*76,9,13,4,16,C(0x59554b,132));
        }
        if(OpenDoor)
        {
            if(Windows)
            {
                Wall(F,I<0?-Inner:Door,I<0?-Door:Inner,Deck,Lintel);
                FGeo& Mullion=Parts.Last().Geo;
                const double Width=FMath::Min(Opening*.5-1,WindWidth-Opening-38.);
                if(bCivil)
                    Shutter(Mullion,F,I*(Inner-12-Width*.5),Width,Ledge,Lintel);
                F.Box(Mullion,I*(Inner-4),(.5*(Lintel+Ledge)),0,9,Lintel-Ledge,8,Cornice);
            }
            FGeo& Jamb=Parts.Last().Geo;
            F.Box(Jamb,I*(Door+8),(Deck+Lintel)*.5,-8,16,Lintel-Deck,36,Cornice);
            F.Box(Jamb,I*(Door+2),(Deck+Lintel)*.5,-11,5,Lintel-Deck,27,Trim);
            if(!bCivil)
            {
                F.Box(Jamb,I*(Door+10),72,11,19,122,11,C(0x302d28));
                for(int32 J=0;J<5;++J)
                   F.Stripe(Jamb,I*(Door+10),24+J*24,16.9,10,16,8*I,C(0xe4a02e));
            }
            if(I==1 && Mode!=0)
            {
                const double Panel=Door+50;
                F.Box(Jamb,Panel,138,10,42,61,17,C(0x717470,151));
                F.Label(Jamb,Panel,144,19);
                F.Box(Jamb,Panel+11,124,21,6,6,6,C(0xff5d29,0));
                Jamb.Tube(F.Pt(Panel+8,Deck,6),F.Pt(Panel+8,110,6),2.1,Trim,6);
            }
            if(!Windows && bCivil && I<0)
            {
                FFace Inside(F.Pt(0,0,-Thick),-F.N);
                double Q=(Door+Extent)*.5;
                Inside.Box(Jamb,Q,161,3,111,85,6,C(0x564537));
                Inside.Patch(Jamb,Q,161,6.3,101,75,C(0xb69b77));
                for(int32 J=0;J<7;++J)
                {
                    Inside.Patch(Jamb,Q+R(-38,38),161+R(-22,22),6.6+J*.06,15,21,C(J%2?0xead8b8:0xbdb9a2));
                }
            }
        }
        if(Windows && (OpenDoor||I==1))
            Wall(F,I<0?-Outer:Inner,I<0?-Inner:Outer,Deck,Ledge,true);
    }
    Wall(F,-Extent,Extent,Lintel,H,false,true);
    FGeo& Header=Parts.Last().Geo;
    if(OpenDoor)
    {
        F.Box(Header,0,Lintel+7,-7,Door*2+32,14,39,Cornice);
        F.Box(Header,0,Lintel+2,-10,Door*2+8,5,28,Trim);
        FrontDetails(Header,F,Door,Lintel);
        if(!bIndustry)
            Header.Tube(F.Pt(Extent-31,Lintel,11),F.Pt(Extent-31,H,11),5,C(0x716b58,155),8);
    }
    if(Windows)
    {
        for(int32 I : {-1,1})
        {
            F.Box(Header,I*Centre,Lintel+4,-6,Opening+24,10,38,Cornice);
            if(bCivil)
             F.Box(Header,I*Centre,Lintel+10,5,Opening+33,4,10,Shade(Cornice,.9));
            if(!OpenDoor) break;
        }
    }
    if(Kind==Taverna && Mode==0)
    {
        const double Side=Extent-58.;
        const FColor StripeColor=(Lot%2==0?C(0xa94635):Trim);
        F.Box(Header,0,298,11,Side*2+25,21,21,Shade(Trim,.71));
        for(int32 I=0;I<35;++I)
        {
            const double A=Side*(I*2./35.-1.), B=Side*((I+1)*2./35.-1.);
            FColor Tone=I%2?C(0xe6d7b6):StripeColor;
            Header.Quad(F.Pt(A,299,14),F.Pt(A,253,158),F.Pt(B,253,158),F.Pt(B,299,14),Tone);
            Header.Quad(F.Pt(B,298,14),F.Pt(B,252,158),F.Pt(A,252,158),F.Pt(A,298,14),Shade(Tone,.84));
            F.Patch(Header,(A+B)*.5,246,158,B-A,14,Tone);
            Header.Tri(F.Pt(A,239,158),F.Pt((A+B)*.5,233,158),F.Pt(B,239,158),Tone);
            FFace In(F.Pt(0,0,158),-F.N);
            In.Patch(Header,-(A+B)*.5,246,.3,B-A,14,Shade(Tone,.84));
        }
        for(int32 I : {-1,1})
            Header.Beam(F.Pt(I*Side,242,5),F.Pt(I*Side,251,156),4,4,C(0x4b5148,129));
    }
}

void FBuilder::House()
{
    Floor();
    Face(FFace(V(X,0,0),V(1,0,0)),Y,0);
    Face(FFace(V(-X,0,0),V(-1,0,0)),Y,1);
    Face(FFace(V(0,Y,0),V(0,1,0)),X-Thick,2);
    Face(FFace(V(0,-Y,0),V(0,-1,0)),X-Thick,2);
    Cover();
    FGeo& G=Part(V(-X-23,-Y-23,H),V(X+23,Y+23,H+(Kind==Villa||Kind==Depot?89.:25.)),245,false,true);
    G.Box(V(0,0,H+9),V(2*X+28,2*Y+28,18),bCivil?C(0xb3a389):C(0x75766e));
    Ceiling(G);
    if(Kind==Villa||Kind==Depot) Pitched(G);
    else Terrace(G);
}

void FBuilder::Cover()
{
    const double Depth=Kind==Depot?155.:84.;
    const double Width=Kind==Depot?346.:Kind==Taverna?420.:244.;
    const double Top=Kind==Depot?190.:106.;
    const double Side=Lot%2?1.:-1.;
    const double Start=Y-Thick-1.;
    const double CX=Kind==Taverna?0.:-X+Thick+16+Width*.5;
    const FFace FaceIn(V(CX,Side*(Start-Depth),0),V(0,-Side,0));
    FGeo& G=Part(FaceIn.Pt(-Width*.5,Deck,-Depth),FaceIn.Pt(Width*.5,Top),95);
    if(Kind==Depot)
    {
        for(int32 I : {-1,1})
        {
            double S=I*Width*.25,W=Width*.5-6.;
            FColor Timber=C(I==1?0x917455:0xab8961);
            FaceIn.Box(G,S,100,-Depth*.5,W,180,Depth,Shade(Timber,.83));
            for(int32 J=0;J<8;++J)
                FaceIn.Patch(G,S-W*.5+W*(J+.5)/8.,100,.42,W/8.-1,180,Shade(Timber,R(.91,1.08)));
            for(int32 J : {-1,1})
            {
                FaceIn.Box(G,S+J*(W*.5-7),100,1,14,180,10,Timber);
                FaceIn.Box(G,S,100+J*83,1,W-28,14,10,Timber);
                FaceIn.Box(G,S+J*40,100,-Depth*.5,6,181,Depth+14,C(0x424746,128));
            }
            G.Beam(FaceIn.Pt(S-W*.5+14,24,2),FaceIn.Pt(S+W*.5-14,176,2),6,14,Timber);
            FaceIn.Label(G,S-11,146,6,1.24);
        }
        return;
    }

    FColor Cabinet=bCivil?C(0x77533b):C(0x505b5b,183);
    FaceIn.Box(G,0,57,-Depth*.5,Width-6,94,Depth-6,Shade(Cabinet,.76));
    FaceIn.Box(G,0,101,-Depth*.5,Width,10,Depth,Kind==Taverna?C(0xc8b79c):Shade(Cabinet,1.24));
    FaceIn.Box(G,0,17,-Depth*.5,Width-3,13,Depth-4,Shade(Cabinet,.95));
    int32 Panels=Kind==Taverna?7:4;
    for(int32 I=0;I<Panels;++I)
    {
        double S=(Width-12)*((I+.5)/Panels-.5),W=(Width-12)/Panels-3;
        FaceIn.Box(G,S,59,-2,W,69,4,Cabinet);
        FaceIn.Patch(G,S,59,.3,W-12,54,Shade(Cabinet,.91));
        FaceIn.Box(G,S,83,2,18,3,4,C(0xb9a686,107));
    }
    if(Kind==Station)
    {
        for(int32 I=0;I<2;++I)
        {
            const double S=I*83-62;
            FaceIn.Box(G,S,121,-46,5,30,7,C(0x242a2d));
            FaceIn.Box(G,S,147,-46,76,45,9,C(0x2a3435));
            FaceIn.Patch(G,S,147,-41,70,39,C(0x465b56,115));
            for(int32 J=0;J<12;++J)
                FaceIn.Patch(G,S+R(-23,23),147+R(-16,16),-40.7+J*.02,R(3,18),.75,C(0x71a39e));
            FaceIn.Box(G,S,107,-17,46,3,16,C(0x333632));
        }
    }
    else
    {
        const int32 Bottles=Kind==Taverna?8:3;
        for(int32 I=0;I<Bottles;++I)
        {
            const double S=Width*.5-18.-I*15.,D=R(-58,-36);
            const double Z=R(124.,131.);
            FColor Glass=I%3?C(0x435035,130):C(0x764126,122);
            G.Tube(FaceIn.Pt(S,106,D),FaceIn.Pt(S,Z,D),5,Glass,6,4.7,false);
            G.Tube(FaceIn.Pt(S,Z,D),FaceIn.Pt(S,Z+4,D),4.7,Glass,6,1.8,false);
            G.Tube(FaceIn.Pt(S,Z+4,D),FaceIn.Pt(S,Z+11,D),1.8,Glass,6);
            FaceIn.Patch(G,S,114,D+5,7,9,C(0xd0bf8a));
        }
        FaceIn.Box(G,-Width*.33,108,-34,32,3.8,24,C(0xb6a382));
        FaceIn.Box(G,-Width*.33,111,-34,33,2,25,Trim);
    }
}

void FBuilder::Ceiling(FGeo& G)
{
    const FColor Timber=bCivil?C(0x6a4833):Trim;
    const int32 Beams=bCivil?6:5;
    for(int32 I=0;I<Beams;++I)
    {
        double DY=(Y-Thick)*(2.*I/(Beams-1)-1.);
        G.Box(V(0,DY,H-9),V(X*2-2*Thick,14,18),Timber);
        if(Kind==Depot)
        {
            G.Box(V(0,DY,H-16),V(X*2-2*Thick,31,5),Shade(Timber,.85));
            for(int32 J : {-1,1})
                G.Beam(V(J*(X-Thick),DY,H-121),V(J*(X-Thick-155.),DY,H-17),11,11,Timber);
        }
    }
    G.Box(V(0,0,H-22),V(9,(Y-Thick)*2,9),Shade(Timber,1.2));
    for(int32 I : {-1,1})
    {
        const double DY=Y*.39*I;
        if(bCivil)
        {
            G.Tube(V(0,DY,H-24),V(0,DY,H-53),1.3,C(0x39362e),6,1.3,false);
            G.Tube(V(0,DY,H-59),V(0,DY,H-49),19,Trim,10,5);
            G.Tube(V(0,DY,H-60),V(0,DY,H-59),15,C(0xffdb9c,0),10);
        }
        else
        {
            G.Box(V(0,DY,H-30),V(167,27,11),C(0x393d3b));
            for(int32 J : {-1,1})
                G.Box(V(0,DY+J*6,H-36),V(151,6,6),C(0xd3eedc,0));
        }
    }
}

void FBuilder::Pitched(FGeo& G)
{
    const bool Tiles=Kind==Villa;
    const double Edge=X+40,Span=Y+35;
    const double Low=H+22, Peak=H+(Tiles?124.:130.);
    const FColor Dark=Shade(Roof,.67);
    const FColor Border=Tiles?C(0x73503e):C(0x454d4f,136);
    // Thin triangular gables beneath the pitched sheets.
    for(int32 I : {-1,1})
    {
        FFace Gable(V(0,I*Y,0),V(0,I,0));
        G.Tri(Gable.Pt(-X,H+14),Gable.Pt(X,H+14),Gable.Pt(0,Peak),Paint);
        for(int32 J=-1;J<=1;++J)
        {
            Gable.Box(G,0,H+47+J*8,3,75,7,5,Trim);
            Gable.Patch(G,0,H+45+J*8,6,65,3,Shade(Trim,.42));
        }
    }
    for(int32 I : {-1,1})
    {
        auto OnRoof=[I,Edge,Peak,Low](double T,double S,double Z)
        {
            return V(I*Edge*(1.-T),I*S,Low+(Peak-Low)*T+Z);
        };
        G.Beam(OnRoof(0,0,0),OnRoof(1,0,0),Span*2,15,Dark);
        int32 Courses=Tiles?13:5;
        int32 Columns=Tiles?7:12;
        for(int32 J=0;J<Courses;++J)
        {
            const double T=J/double(Courses),Next=(J+1.)/Courses;
            for(int32 K=0;K<Columns;++K)
            {
                double L=Span*(2.*K/Columns-1.),D=Span*(2.*(K+1)/Columns-1.);
                G.Quad(OnRoof(T,L,11),OnRoof(T,D,11),OnRoof(Next,D,8),OnRoof(Next,L,8),Shade(Roof,R(.88,1.1)));
            }
            G.Quad(OnRoof(T,-Span,7),OnRoof(T,Span,7),OnRoof(T,Span,11),OnRoof(T,-Span,11),Dark);
        }
        int32 Runs=FMath::RoundToInt(2*Span/(Tiles?23.:38.));
        for(int32 J=0;J<=Runs;++J)
        {
            double S=Span*(2.*J/Runs-1.);
            const double W=Tiles?6.:3.;
            const FColor Tone=Shade(Roof,R(.97,1.18));
            G.Quad(OnRoof(0,S-W,8),OnRoof(0,S,15),OnRoof(1,S,15),OnRoof(1,S-W,8),Tone);
            G.Quad(OnRoof(0,S,15),OnRoof(0,S+W,8),OnRoof(1,S+W,8),OnRoof(1,S,15),Shade(Tone,.91));
            G.Tri(OnRoof(0,S-W,8),OnRoof(0,S+W,8),OnRoof(0,S,15),Tone);
        }
        for(int32 J : {-1,1}) G.Beam(OnRoof(0,J*Span,5),OnRoof(1,J*Span,5),11,24,Border);
        G.Box(V(I*Edge,0,Low-4),V(11,2*Span+16,20),Border);
        G.Box(V(I*(Edge+10),0,Low-3),V(14,2*Span,10),C(0x666762,145));
        if(Tiles)
        {
            for(double S=-Y+10;S<Y;S+=84)
                G.Box(V(I*(X+17),S,H+5),V(43,11,19),Border);
        }
    }
    G.Tube(V(0,-Span-6,Peak+6),V(0,Span+6,Peak+6),18,Shade(Roof,1.1),10);
    if(Tiles)
    {
        const double DX=-X*.47,DY=Y*(Lot%2?-.67:.67);
        G.Box(V(DX,DY,Peak+34),V(76,99,199),Shade(Paint,.9));
        G.Box(V(DX,DY,Peak+129),V(88,111,12),Cornice);
        G.Box(V(DX,DY,Peak+151),V(65,85,32),C(0x353330));
        for(int32 I : {-1,1})
        for(int32 J : {-1,1})
            G.Box(V(DX+I*33,DY+J*44,Peak+151),V(12,12,32),Paint);
        G.Box(V(DX,DY,Peak+173),V(98,118,12),Roof);
    }
    else
    {
        for(int32 I : {-1,1})
        {
            G.Box(V(0,I*Y*.53,Peak+29),V(178,332,48),Trim);
            G.Box(V(0,I*Y*.53,Peak+55),V(202,356,9),Shade(Roof,1.2));
            for(int32 J : {-1,1})
                G.Box(V(J*90,I*Y*.53,Peak+36),V(5,310,18),C(0x303838));
        }
    }
}

void FBuilder::Terrace(FGeo& G)
{
    const double Z=H+21;
    G.Box(V(0,0,Z),V(2*X+32,2*Y+32,6),C(0xb7af9c));
    for(int32 I : {-1,1})
    {
        G.Box(V(I*X,0,Z+14),V(22,2*Y+22,27),Paint);
        G.Box(V(0,I*Y,Z+14),V(2*X-22,22,27),Paint);
        G.Box(V(I*X,0,Z+29),V(29,2*Y+29,5),Cornice);
        G.Box(V(0,I*Y,Z+29),V(2*X-29,29,5),Cornice);
    }
    if(Kind==Taverna)
    {
        // Solar water heater on an aluminium A-frame.
        const V Base(-X+89.,Y-180.,Z+3.);
        for(int32 I : {-1,1})
        {
            G.Beam(Base+V(0,I*95,0),Base+V(0,I*95,137),7,8,C(0x8c918a,157));
            G.Beam(Base+V(155,I*95,0),Base+V(0,I*95,137),7,8,C(0x8c918a,157));
        }
        const V TankA=Base+V(0,-125,151),TankB=Base+V(0,125,151);
        G.Tube(TankA,TankB,34,C(0xd1d2c8,156),14);
        for(int32 I=-1;I<=1;++I)
            G.Tube(Base+V(0,I*95-3,151),Base+V(0,I*95+3,151),35,C(0x777e81,145),14);
        G.Beam(Base+V(21,0,123),Base+V(158,0,3),220,11,C(0x909597,155));
        for(int32 I=0;I<10;++I)
            G.Beam(Base+V(24,(I-4.5)*21,125),Base+V(159,(I-4.5)*21,7),19,7,C(0x293d49,105));
    }
    else
    {
        const V B(-X+110.,Y-109.,Z+3.);
        G.Box(B+V(0,0,56),V(118,141,112),C(0x5d665f));
        G.Tube(B+V(0,0,110),B+V(0,0,425),7,Trim,8,2.);
        G.Tube(B+V(0,0,419),B+V(0,0,430),5,C(0xfa4933,0),8);
        for(int32 I : {-1,1})
        {
            const V End=B+V(I*55,0,247+I*54);
            G.Beam(B+V(0,0,247+I*54),End,4,4,Trim);
            G.Tube(End-V(0,0,47),End+V(0,0,47),3,C(0xb8b3a5,162),8);
        }
    }
}
static void Handrail(FGeo& G,double Radius,double Z,double Height,int32 Segments,FColor Metal)
{
    for(int32 I=0;I<Segments;++I)
    {
        double U=Tau*I/Segments,V1=Tau*(I+1)/Segments;
        G.Beam(Polar(Radius,U,Z),Polar(Radius,U,Z+Height),4,4,Metal);
        for(double Level : {.48,1.})
        {
            double RZ=Z+Height*Level;
            G.Beam(Polar(Radius,U,RZ),Polar(Radius,V1,RZ),5,5,Metal);
        }
    }
}

void FBuilder::Lighthouse()
{
    const FColor Iron=C(0x30383a,163),White=C(0xe4ddca),Red=C(0xac4835);
    FGeo& Shaft=Part(V(-288,-288,-125),V(288,288,1800),760);
    auto Form=[&Shaft](double Z0,double Z1,double R0,double R1,FColor Tone)
    {
        Shaft.Tube(V(0,0,Z0),V(0,0,Z1),R0,Tone,24,R1,false);
    };
    Shaft.Tube(V(0,0,-125),V(0,0,38),340,C(0x847b6d),24);
    Form(38,72,329,318,C(0xaca294));
    Form(72,119,318,306,C(0x776b5d));
    Form(119,134,306,286,C(0xaf9e87));
    Form(134,391,286,286,White);
    Form(391,410,286,298,C(0xc3bbaa));
    Form(410,426,298,298,C(0x9b9082));
    Form(426,438,298,263,White);
    constexpr int32 Bands=5;
    for(int32 I=0;I<Bands;++I)
    {
        double Z0=438.+I*260.,R0=263.-I*15.;
        const FColor PaintTone=(I%2?Red:White);
        Form(Z0,Z0+260,R0,R0-15.,PaintTone);
        for(int32 J=0;J<2;++J)
        {
            const double A=(I+J*2)*Tau*.25;
            const V Normal=Polar(1,A,0);
            FFace Pane(Polar(R0-8,A,0),Normal);
            Pane.Box(Shaft,0,Z0+130,0,65,136,18,C(0xbcb19c));
            Pane.Patch(Shaft,0,Z0+130,9.3,49,119,Iron);
            Pane.Patch(Shaft,0,Z0+130,9.6,38,109,C(0x3e555a,107));
            Pane.Box(Shaft,0,Z0+130,10,5,115,3,C(0x75786d));
            Pane.Box(Shaft,0,Z0+130,10,46,5,3,C(0x75786d));
            Pane.Box(Shaft,0,Z0+61,4,78,10,21,C(0xe7dabe));
        }
        for(int32 J=0;J<24;++J)
        {
            // Streaks follow the taper of each facet, including its seam.
            const double A=J*Tau/24.,B=A+Tau/24.;
            const double T=R(.13,.5),L=R(.05,.4);
            const V Left=Polar(R0-14,A,Z0+259),Right=Polar(R0-14,B,Z0+259);
            const V Below=Polar(R0+1,A,Z0);
            Shaft.Tri(FMath::Lerp(Left,Right,T),
                      FMath::Lerp(FMath::Lerp(Left,Right,T),Below,L),
                      FMath::Lerp(Left,Right,T+.23),Shade(PaintTone,R(.86,.95)));
        }
    }
    Form(1738,1786,188,253,Red);
    Shaft.Tube(V(0,0,1786),V(0,0,1800),258,Iron,24);
    FFace Entry(V(285,0,0),V(1,0,0));
    Entry.Box(Shaft,0,180,-2,185,276,24,C(0xa19783));
    Entry.Box(Shaft,0,171,10,157,256,7,Iron);
    for(int32 I=-3;I<=3;++I)
        Entry.Patch(Shaft,I*20,169,14,18,241,C(0x495a56));
    for(int32 I : {-1,1})
        Entry.Box(Shaft,0,166+I*94,18,152,11,8,Iron);
    Entry.Label(Shaft,0,206,15,2.);
    Entry.Box(Shaft,0,238,19,51,3,7,C(0xd4a948,165));
    Entry.Lamp(Shaft,0,355);
    for(int32 I=0;I<3;++I)
        Entry.Box(Shaft,0,23-I*13.,41+I*32.,212,27,34,C(0xa59c8d));

    FGeo& Light=Part(V(-233,-233,1800),V(233,233,2381),365,false,true);
    Handrail(Light,243,1800,102,24,Iron);
    Light.Tube(V(0,0,1800),V(0,0,1958),151,White,16);
    Light.Tube(V(0,0,1958),V(0,0,1983),181,Iron,16);
    Light.Tube(V(0,0,1983),V(0,0,2175),162,C(0x5c777d,102),16);
    // Warm bands around the Fresnel lens, interrupted by dark mullions.
    for(int32 I=0;I<7;++I)
        Light.Tube(V(0,0,2015+I*19),V(0,0,2031+I*19),165,C(0xffcd6b,0),16,165,false);
    for(int32 I=0;I<16;++I)
    {
        const double A=I*Tau/16;
        Light.Beam(Polar(166,A,1983),Polar(166,A,2175),11,11,Iron);
    }
    Light.Tube(V(0,0,2175),V(0,0,2197),195,Iron,20);
    Light.Tube(V(0,0,2197),V(0,0,2307),190,Red,20,45);
    Light.Tube(V(0,0,2307),V(0,0,2342),36,Iron,16);
    Light.Tube(V(0,0,2342),V(0,0,2365),47,Red,16,5);
    Light.Tube(V(0,0,2365),V(0,0,2518),4,Iron,6);
    Light.Ball(V(0,0,2508),V(8,8,12),C(0xff4b23,0),8,4);
}

void FBuilder::Radio()
{
    FColor White=C(0xd5cfbf,196),Red=C(0xb54733,196),Zinc=C(0x6a7377,153),Black=C(0x353c3e,144);
    FGeo& Base=Part(V(-241,-241,-130),V(241,241,373),610);
    Base.Box(V(0,0,-48),V(540,540,164),C(0x908e84));
    Base.Box(V(0,0,195),V(474,474,322),C(0x9f9b88));
    Base.Box(V(0,0,359),V(513,513,31),C(0x77756b));
    for(int32 I=0;I<4;++I)
    {
        V Normal=Polar(1,I*Tau*.25,0);
        FFace F(Normal*237,Normal);
        F.Box(Base,0,80,2,474,88,5,C(0x797972));
        if(I==0)
        {
            F.Box(Base,0,168,4,222,266,10,Black);
            for(int32 J : {-1,1})
            {
                F.Box(Base,J*54,168,9,106,261,8,Zinc);
                F.Box(Base,J*9,155,17,5,31,9,Black);
                F.Label(Base,J*53,197,14,1.6);
            }
            F.Lamp(Base,0,320);
        }
        else
        {
            F.Box(Base,0,218,3,288,109,9,Black);
            for(int32 J=0;J<8;++J)
                F.Box(Base,0,172+J*13,9,275,7,11,Zinc);
        }
    }

    FGeo& Antenna=Part(V(-102,-102,373),V(102,102,3210),390,false,true);
    constexpr double Root=373,Pitch=224;
    for(int32 Tier=0;Tier<12;++Tier)
    {
        const double Z=Root+Tier*Pitch,Spread=174-Tier*10.;
        auto Leg=[Spread,Z](int32 Side,int32 Level)
        {
            double B=Spread-10*Level;
            return V((Side%4<2?B:-B),(Side%4==0||Side%4==3?-B:B),Z+Level*Pitch);
        };
        const FColor Tone=Tier%4<2?White:Red;
        for(int32 I=0;I<4;++I)
        {
            Antenna.Beam(Leg(I,0),Leg(I,1),16,16,Tone);
            Antenna.Beam(Leg(I,0),Leg(I+1,0),11,11,Tone);
            Antenna.Beam(Leg(I,0),Leg(I+1,1),7,8,Tone);
            Antenna.Beam(Leg(I,1),Leg(I+1,0),7,8,Tone);
        }
        if(Tier%4==2)
        {
            Antenna.Box(V(0,0,Z),V(2*Spread+130,2*Spread+130,17),Black);
            for(int32 I=0;I<4;++I)
            {
                V Dir=Polar(1,I*Tau*.25,0);
                FFace Panel(Dir*(Spread+55),Dir);
                Panel.Box(Antenna,0,Z+49,0,2*Spread+117,4,4,Zinc);
                Panel.Box(Antenna,0,Z+89,0,2*Spread+117,6,6,Zinc);
                for(int32 J : {-1,1})
                    Panel.Box(Antenna,J*(Spread+55),Z+46,0,5,92,5,Zinc);
            }
        }
    }
    for(int32 I=0;I<3;++I)
    {
        const V Direction=Polar(1,I*Tau*.25,.22).GetSafeNormal();
        const V A=V(0,0,1720+I*415),B=A+Direction*182;
        Antenna.Tube(A,B,13,Zinc,8);
        Antenna.Tube(B,B+Direction*48,52,White,14,114);
        Antenna.Tube(B+Direction*48,B+Direction*56,114,Zinc,14);
        Antenna.Tube(B+Direction*56,B+Direction*59,108,White,14);
        Antenna.Tube(B+Direction*59,B+Direction*111,9,Black,6);
    }
    Antenna.Box(V(0,0,3062),V(162,162,20),Zinc);
    for(int32 I=0;I<4;++I)
    {
        double A=Tau*.25*I;
        Antenna.Beam(Polar(7,A,3118),Polar(84,A,3118),8,8,Zinc);
        Antenna.Tube(Polar(88,A,3070),Polar(88,A,3234),11,White,8);
    }
    Antenna.Tube(V(0,0,3067),V(0,0,3313),9,Red,8,5);
    Antenna.Ball(V(0,0,3318),V(14,14,17),C(0xff371d,0),8,4);
}
void FBuilder::Cargo()
{
    static constexpr uint32 Freight[]={0x8e4632,0x386069,0xa6583d,0x455664,0xb48345,0x57644e,0x929585};
    FColor Shell=C(Freight[Lot%7],186),Frame=Shade(Shell,.76);
    FColor Iron=C(0x9d9f9b,138),Rubber=C(0x343737),Mark=C(0xdad7c3);
    FGeo& G=Part(V(-X,-Y,-6),V(X,Y,260),248);
    G.Box(V(0,0,130),V(X*2-18,Y*2-16,252),Shell);
    for(int32 I : {-1,1})
    {
        FFace Side(V(0,I*(Y-8),0),V(0,I,0));
        Side.Box(G,0,8,2,X*2,16,12,Frame);
        Side.Box(G,0,251,2,X*2,14,12,Frame);
        for(int32 J=-11;J<=11;++J)
        {
            double S=J*24.;
            Side.Patch(G,S,130,6,9,228,Shade(Shell,R(.96,1.08)));
            G.Quad(Side.Pt(S-9,16),Side.Pt(S-4.5,16,6),Side.Pt(S-4.5,244,6),Side.Pt(S-9,244),Shell);
            G.Quad(Side.Pt(S+4.5,16,6),Side.Pt(S+9,16),Side.Pt(S+9,244),Side.Pt(S+4.5,244,6),Shell);
        }
        for(int32 J : {-1,1})
        {
            Side.Patch(G,J*108,9,8.5,28,8,Rubber);
            Side.Box(G,J*(X-10),130,2,20,256,12,Frame);
            for(double Level : {8.,252.})
            {
                Side.Box(G,J*(X-9),Level,1,18,16,14,Iron);
                Side.Patch(G,J*(X-9),Level,8.4,8,6,Rubber);
            }
        }
        Stains(G,Side,-260,260,244,62,.45,Shell,21);
        Side.Box(G,-131,152,6,177,73,3,Frame);
        for(int32 J=0;J<3;++J)
            Side.Stripe(G,-195+J*19,152,8,12,43,17,Mark);
        Side.Digit(G,Lot/10,-119,152,8,41,Mark);
        Side.Digit(G,Lot%10,-84,152,8,41,Mark);
        Side.Patch(G,236,215,7,44,22,Mark);
        for(int32 J=0;J<3;++J)
            Side.Patch(G,236,220-J*5,7.3,34,2,Rubber);

        FFace End(V(I*(X-9),0,0),V(I,0,0));
        End.Box(G,0,8,3,2*Y-28,16,12,Frame);
        End.Box(G,0,251,3,2*Y-28,14,12,Frame);
        if(I==1)
        {
            for(int32 J : {-1,1})
            {
                End.Box(G,J*54,130,1,105,227,2,Frame);
                for(int32 K=0;K<4;++K)
                {
                    End.Box(G,J*54,44+K*57,3,97,48,3,Shell);
                    End.Box(G,J*107,39+K*60,5,16,11,7,Iron);
                }
                for(int32 K=0;K<2;++K)
                {
                    double S=J*(21.+62*K);
                    G.Tube(End.Pt(S,18,7),End.Pt(S,242,7),2.6,Iron,6);
                    End.Box(G,S,87,8,11,10,6,Rubber);
                    End.Box(G,S+J*(K?-11:11),87,12,29,4,4,Iron);
                    for(double Level : {32.,135.,226.}) End.Box(G,S,Level,8,9,6,6,Iron);
                }
            }
            End.Label(G,54,164,5.2,1.31);
            End.Patch(G,-51,204,5.1,43,19,Mark);
            End.Digit(G,Lot/10,-57,204,5.5,14,Rubber);
            End.Digit(G,Lot%10,-46,204,5.5,14,Rubber);
        }
        else
            for(int32 J=0;J<9;++J)
                End.Box(G,(J-4)*23.,130,3,12,228,6,Shell);
    }
    for(int32 I=-11;I<=11;++I)
        G.Box(V(I*24.,0,257.),V(10,2*Y-26,3),Shade(Shell,R(.87,1.09)));
}

void FBuilder::Jersey()
{
    FGeo& G=Part(V(-X,-Y,-12),V(X,Y,115),210);
    const FColor Stone=C(0x9b9b8e),Steel=C(0x746357,158);
    G.Box(V(0,0,7),V(80,2*Y,38),Shade(Stone,.83));
    G.Box(V(0,0,86),V(30,2*Y,58),Stone);
    G.Box(V(0,0,41.5),V(30,2*Y,31),Stone);
    for(int32 I : {-1,1})
    {
        const FFace FaceX(V(0,0,0),V(I,0,0));
        G.Quad(FaceX.Pt(-Y,26,40),FaceX.Pt(Y,26,40),FaceX.Pt(Y,57,15),FaceX.Pt(-Y,57,15),Stone);
        FFace End(V(0,I*Y,0),V(0,I,0));
        G.Tri(End.Pt(-40,26),End.Pt(-15,26),End.Pt(-15,57),Stone);
        G.Tri(End.Pt(15,26),End.Pt(40,26),End.Pt(15,57),Stone);
        FaceX.Patch(G,0,87,15.4,2*Y-10,42,C(0x373a35));
        for(int32 J=-4;J<=4;++J)
            FaceX.Stripe(G,J*44,87,15.7,23,42,29,C(0xe4a336));
        for(int32 J : {-1,1})
        {
            FaceX.Patch(G,J*99,4,40.5,28,16,C(0x3e403d));
            FaceX.Box(G,J*201,87,17,8,20,4,C(0xf46234,0));
        }
        Stains(G,FaceX,-Y,Y,25,24,40.3,Stone,13);
        G.Tube(V(0,I*120,115),V(0,I*120,124),2,Steel,5);
        G.Tube(V(0,I*138,115),V(0,I*138,124),2,Steel,5);
        G.Tube(V(0,I*120,124),V(0,I*138,124),2,Steel,5);
    }
}

void FBuilder::Dock()
{
    FGeo& G=Part(V(-X,-Y,-400),V(X,Y,0),520);
    FColor Wood=C(0x947b61),Pile=C(0x654e3b),Iron=C(0x484742,167),Zinc=C(0x848682,146);
    for(int32 I=-2;I<=2;++I)
        G.Box(V(0,I*(Y-49)*.5,-25),V(2*X,29,29),Pile);
    for(int32 I=0;I<43;++I)
    {
        const double S=X*(2.*(I+.5)/43.-1.);
        const double W=X*2/43.-R(.65,1.7);
        const double Z=R(-.68,.22);
        G.Box(V(S,0,Z-5.5),V(W,Y*2+R(-2.2,2.2),11),Shade(Wood,R(.81,1.19)));
        for(int32 J : {-1,1})
        {
            double DY=J*(Y-48.);
            G.Quad(V(S-1.6,DY-1.6,Z+.2),V(S+1.6,DY-1.6,Z+.2),
                   V(S+1.6,DY+1.6,Z+.2),V(S-1.6,DY+1.6,Z+.2),Iron);
        }
        if(I%2==0)
        {
            double DX=S+R(-12,10),DY=R(-Y*.75,Y*.75);
            G.Tri(V(DX,DY-48,Z+.15),V(DX+1.8,DY-17,Z+.15),V(DX+2.2,DY+56,Z+.15),Shade(Pile,.91));
        }
    }
    for(int32 I=-3;I<=3;++I)
    {
        const double DX=I*(X-40)/3.;
        G.Box(V(DX,0,-53),V(29,2*Y+16,29),Pile);
        for(int32 J : {-1,1})
        {
            const double DY=J*(Y-9.);
            G.Tube(V(DX,DY,-400),V(DX,DY,31),19,Pile,8,17);
            G.Tube(V(DX,DY,29),V(DX,DY,35),18,Zinc,8);
            G.Tube(V(DX,DY,13),V(DX,DY,20),18,Iron,8,18,false);
            if(I>-3)
                G.Beam(V(DX,DY,-66),V(DX-(X-40)/3.,DY,-211),17,14,Pile);
        }
    }
    for(int32 I : {-1,1})
    {
        FFace F(V(0,I*Y,0),V(0,I,0));
        F.Box(G,0,-27,10,2*X,31,16,Shade(Wood,.82));
        for(int32 J=-1;J<=1;++J)
        {
            // Rubber fenders held on two short lanyards.
            const double DX=J*442+101;
            G.Beam(F.Pt(DX-24,-5,13),F.Pt(DX-16,-33,34),4,4,Wood);
            G.Beam(F.Pt(DX+24,-5,13),F.Pt(DX+16,-33,34),4,4,Wood);
            G.Tube(F.Pt(DX,-49,19),F.Pt(DX,-49,39),36,C(0x292d2d),12);
            G.Tube(F.Pt(DX,-49,39),F.Pt(DX,-49,44),36,C(0x343635),12,29);
            G.Tube(F.Pt(DX,-49,44),F.Pt(DX,-49,44.7),19,C(0x171f20),12);
        }
        for(int32 J : {-1,1})
        {
            F.Box(G,J*585,3,-49,58,8,39,Iron);
            G.Tube(F.Pt(J*585,5,-49),F.Pt(J*585,29,-49),11,Iron,8);
            F.Box(G,J*585,31,-49,51,9,21,Zinc);
        }
    }
}

void FBuilder::Pallet()
{
    FGeo& G=Part(V(-X,-Y,-5),V(X,Y,140),80);
    FColor Timber=C(0x9a7958),Lid=C(0x68725c),Band=C(0x353931,158),Hardware=C(0xa4a798,133);
    for(int32 I=-1;I<=1;++I)
        G.Box(V(I*69,0,6),V(21,Y*2,16),Shade(Timber,.78));
    for(int32 I=-3;I<=3;++I)
        G.Box(V(0,I*18.,16),V(2*X,15.,5),Shade(Timber,R(.86,1.12)));
    for(int32 I=0;I<2;++I)
    for(int32 J : {-1,1})
    {
        V B(0,J*30,19+I*60);
        FColor Skin=Shade(Lid,R(.79,1.08));
        G.Box(B+V(0,0,26),V(152,55,52),Skin);
        G.Box(B+V(0,0,55),V(156,58,8),Shade(Skin,1.22));
        FFace Side(B+V(0,J*28,0),V(0,J,0));
        Side.Label(G,4,29,0,1.27);
        for(int32 Sign : {-1,1})
        {
            G.Box(B+V(Sign*53,0,29),V(7,60,60),Band);
            Side.Box(G,Sign*53,47,3,11,17,4,Hardware);
            G.Box(B+V(Sign*77,0,32),V(6,24,9),Band);
            G.Box(B+V(Sign*81,0,31),V(4,21,5),Hardware);
        }
    }
}

void FBuilder::Cistern()
{
    FGeo& G=Part(V(-317,-317,-100),V(317,317,710),420);
    FColor Shell=C(Lot%2?0xa9a89a:0xb6b8ae,202),Dark=C(0x555b58,163);
    FColor Safety=C(0xcb8828,166),Red=C(0x994836,182),Iron=C(0x797e7a,145);
    G.Tube(V(0,0,-100),V(0,0,41),335,C(0x7d7a71),24);
    G.Tube(V(0,0,41),V(0,0,648),306,Shell,24);
    for(int32 Level=0;Level<6;++Level)
    {
        double Z=48+Level*119.;
        G.Tube(V(0,0,Z),V(0,0,Z+6),311,Level==0||Level==5?Dark:Iron,24,311,false);
    }
    G.Tube(V(0,0,485),V(0,0,549),308,Red,24,308,false);
    G.Tube(V(0,0,554),V(0,0,565),308,Red,24,308,false);
    G.Tube(V(0,0,648),V(0,0,688),311,Shade(Shell,.94),24,65);
    G.Tube(V(0,0,687),V(0,0,703),53,Dark,14);
    G.Tube(V(0,0,703),V(0,0,709),61,Safety,14);
    Handrail(G,298,648,105,20,Safety);
    for(int32 I : {-1,1})
    {
        FFace Sign(V(306*I,0,0),V(I,0,0));
        Sign.Box(G,0,346,-4,197,124,21,Dark);
        Sign.Digit(G,Lot/10,-36,346,7,86,C(0xddd8bc));
        Sign.Digit(G,Lot%10,36,346,7,86,C(0xddd8bc));
        G.Tube(V(I*31,329,41),V(I*31,329,752),4,Safety,6);
        for(int32 J=0;J<6;++J)
            G.Beam(V(I*31.,329,63.+J*115.),V(I*31.,295,63.+J*115.),7,6,Dark);
    }
    for(int32 I=0;I<20;++I)
        G.Beam(V(-31,329,64.+I*31),V(31,329,64.+I*31),5,5,Iron);
    G.Tube(V(0,-316,39),V(0,-316,716),17,Dark,10);
    G.Tube(V(0,-331,710),V(0,-198,710),17,Dark,10);
    G.Tube(V(0,-210,710),V(0,-210,651),17,Dark,10);
    for(int32 I=0;I<5;++I)
        G.Tube(V(0,-316,83.+I*133),V(0,-316,93.+I*133),20,Iron,10);
}

} // namespace Detail

void Make(int32 Type,int32 Seed,TArray<FHarborPart>& Out)
{
    Detail::FBuilder B(Type,Seed,Out);
    switch(Type)
    {
    case Beacon:    B.Lighthouse(); break;
    case Mast:      B.Radio(); break;
    case Container: B.Cargo(); break;
    case Barrier:   B.Jersey(); break;
    case Pier:      B.Dock(); break;
    case Crates:    B.Pallet(); break;
    case Tank:      B.Cistern(); break;
    default: B.House(); break;
    }
}
}
