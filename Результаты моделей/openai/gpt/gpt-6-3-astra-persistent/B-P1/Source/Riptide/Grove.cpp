#include "TideWorld.h"
#include "Math/RotationMatrix.h"

namespace Tide
{
namespace
{
int GridCoord(double X){return FMath::Clamp(FMath::RoundToInt((X+SeaExtent)/Cell),0,Cells);}
const TCHAR* Palms[]={TEXT("leaf_palm0"),TEXT("leaf_palm1")};
const TCHAR* Crowns[]={TEXT("leaf_crown0"),TEXT("leaf_crown1"),TEXT("leaf_crown2")};
const TCHAR* Crags[]={TEXT("wild_crag0"),TEXT("wild_crag1"),TEXT("wild_crag2"),TEXT("wild_crag3"),TEXT("wild_crag4"),TEXT("wild_crag5")};
const TCHAR* Bushes[]={TEXT("leaf_shrub0"),TEXT("leaf_shrub1"),TEXT("leaf_shrub2")};
const TCHAR* Grasses[]={TEXT("leaf_grass0"),TEXT("leaf_grass1"),TEXT("leaf_grass2"),TEXT("leaf_grass3")};
}

// Only low props without collision need this index. The foliage collision
// index already locates destructible trunks and outcrops.
static int CoverCell(double X)
{
    return FMath::Clamp(int((X+SeaExtent)/Bucket),0,Buckets-1);
}
void FMatch::Plant(FName Key,const T& At)
{
    if(SkipDraw)return;
    V P=At.GetTranslation();
    Loose[CoverCell(P.X)+CoverCell(P.Y)*Buckets].Add({P,Place(Key,At)});
}
void FMatch::ClearCover(V P,double Size)
{
    const double Range=Size*1.24;
    if(!SkipDraw)
    {
        if(V::DistSquared2D(Look.P,P)<FMath::Square(Range+104.)&&Scene.GrassOrigin.X<8900.)
            Scene.GrassOrigin=Look.P+Z(101.);
        for(int J=CoverCell(P.Y-Range);J<=CoverCell(P.Y+Range);++J)
            for(int I=CoverCell(P.X-Range);I<=CoverCell(P.X+Range);++I)
            {
                auto& Bin=Loose[I+J*Buckets];
                for(int N=Bin.Num()-1;N>=0;--N)
                {
                    if(V::DistSquared2D(Bin[N].P,P)>Range*Range)continue;
                    Erase(Bin[N].Slot);
                    Bin.RemoveAtSwap(N,1,EAllowShrinking::No);
                }
            }
    }
    TArray<int32> Nearby;
    Collect(P,Range,Nearby);
    for(int K:Nearby)
    {
        int Id=Boxes[K].Part;
        auto& Piece=Parts[Id];
        if(!Piece.Active||Piece.Structure>=0)continue;
        if(Piece.Kind!=EPart::Tree&&Piece.Kind!=EPart::Rock&&Piece.Kind!=EPart::Prop)continue;
        if(Piece.Kind==EPart::Prop&&Piece.Slot.Key!=TEXT("wild_coastwood0")&&Piece.Slot.Key!=TEXT("wild_coastwood1"))continue;
        if(Piece.Kind==EPart::Rock&&Boxes[Piece.Shapes[0]].Ext.Z>1.8)continue;
        if(V::DistSquared2D(Piece.Pos,P)<Size*Size&&Piece.Pos.Z-Height(Piece.Pos)>.23)
            Shatter(Id,P);
    }
}
void FMatch::Occlude(V P,double Reach,double Strength)
{
    for(int J=GridCoord(P.Y-Reach);J<=GridCoord(P.Y+Reach);++J)
    for(int I=GridCoord(P.X-Reach);I<=GridCoord(P.X+Reach);++I)
    {
        double D=FMath::Square(P.X-(I*Cell-SeaExtent))+FMath::Square(P.Y-(J*Cell-SeaExtent));
        double Amount=Strength*Sat(1.-D/(Reach*Reach));
        auto& Value=G(I,J).Shadow;
        Value=FMath::Max<float>(Value,Amount);
    }
}
void FMatch::GroundCover()
{
    V Light=Scene.SunDirection;
    V Shade=Flat(-Light)/FMath::Max(.33,Light.Z);
    auto Body=[&](FName Name,V P,double Yaw,V Scale,V Box,V CenterBias,EPart Kind)
    {
        int32 Index=Parts.AddDefaulted();
        auto& Piece=Parts[Index];
        Piece.Slot=Place(Name,T(R(0,Yaw,0),P,Scale));
        Piece.Kind=Kind;Piece.HP=Kind==EPart::Rock?FMath::Max(80.,Box.Size()*78.):95.;
        Piece.Pos=P;
        V F=Dir(Yaw);
        AddShape({P+Rot(CenterBias,F),Box,F,Index},Index);
    };
    TArray<int32> Near;
    auto Blocked=[&](V P,double Rad)
    {
        if(ReserveClearance(P,Rad+3.,18.))return true;
        for(const auto& S:Sites)if(S.Type==5&&V::DistSquared2D(S.Pos,P)<166.*166.)
        {
            V Offset=Local(P-S.Pos,S.Axis);
            if(FMath::Abs(Offset.Y)<12.+Rad&&FMath::Abs(Offset.X)<94.+Rad)return true;
        }
        Collect(P,Rad,Near);
        if(!Near.IsEmpty())return true;
        for(auto& Ride:Rides)if(V::DistSquared2D(P,Ride.P)<FMath::Square(Rad+3.5))return true;
        return false;
    };
    // A wide outcrop can straddle a road even when its centre and ends
    // are both on the bank. Test its rotated footprint against the ribbon.
    auto InRoad=[&](V P,V Along,double HalfX,double HalfY)
    {
        double Reach=FMath::Sqrt(HalfX*HalfX+HalfY*HalfY)+1.6;
        for(int Y=GridCoord(P.Y-Reach);Y<=GridCoord(P.Y+Reach);++Y)
        for(int X=GridCoord(P.X-Reach);X<=GridCoord(P.X+Reach);++X)
        {
            if(G(X,Y).Road<.28f)continue;
            V Q=Local(V(X*Cell-SeaExtent,Y*Cell-SeaExtent,0)-P,Along);
            if(FMath::Abs(Q.X)<HalfX+.91&&FMath::Abs(Q.Y)<HalfY+.91)return true;
        }
        return false;
    };
    // The steepest ribbons expose long, broken bedding planes. Clustered
    // talus sits below their outcrops and continues into the shallows.
    int Primary=0,Satellite=0;
    for(int I=0;I<21500;++I)
    {
        V P=Ground(V(Rand(-1104.,1104.),Rand(-1104.,1104.),0));
        if(P.Z< -3.1)continue;
        const auto& L=G(GridCoord(P.X),GridCoord(P.Y));
        if(L.Pad>.04||L.Road>.12)continue;
        V N=Normal(P);
        double Grade=Step(.973,.68,N.Z);
        double Rocky=Step(.43,.91,L.Rock);
        double Rake=.48+.18*FMath::Sin(.028*P.X+.012*P.Y)
            +.23*FMath::Cos(.047*P.Y-.021*P.X)+.17*FMath::Cos(.056*P.X+.075*P.Y);
        double Shoal=Step(3.9,.8,FMath::Abs(P.Z));
        double Odds=FMath::Max(Grade*.97,Rocky*.35)*(.06+1.24*Step(.29,.81,Rake));
        Odds=FMath::Max(Odds,Shoal*(.018+.49*Step(.65,.91,Rake)));
        if(Rand()>Odds+.009)continue;
        bool Ledge=Grade>.27||Rocky>.67;
        double Size=(Ledge?Rand(3.35,12.7):Rand(1.34,4.87))*(.86+.44*Grade);
        if(Ledge&&Rake>.59&&Rand()<.17)Size*=1.33;
        V Scale(Size,Size*Rand(.43,.88),Size*(Ledge?Rand(.34,.69):Rand(.33,.56)));
        if(Blocked(P,Size*.79))continue;
        double Angle=AngleTo(N)+90.+Rand(-17.,17.);
        if(N.Size2D()<.017)Angle=Rand(0,360);
        V Axis=Dir(Angle);
        bool ClearShape=true;
        for(int J=-2;J<=2&&ClearShape;++J)
        {
            V Q=P+Axis*(J*Size*.49);
            auto& Lane=G(GridCoord(Q.X),GridCoord(Q.Y));
            if(Lane.Pad>.09||Lane.Road>.1||Blocked(Q,.37*Size+2.25))ClearShape=false;
        }
        if(!ClearShape||InRoad(P,Axis,Size*.926,Scale.Y*.76))continue;
        int Variant=RNG.RandRange(0,5);
        // Long bodies have narrower ends so a character can skirt them.
        double H=Scale.Z;
        V Origin=P-Z(H*(Ledge?.09:.18));
        Body(Crags[Variant],Origin,Angle,Scale,Scale*V(.59,.68,.57),Z(.11*H),EPart::Rock);
        int Part=Parts.Num()-1;
        for(int J:{-1,1})
        {
            V End=Origin+Axis*(J*Scale.X*.696);
            AddShape({End+Z(H*.04),Scale*V(.19,.46,.43),Axis,Part},Part);
        }
        Parts[Part].HP=FMath::Min(660.f,Parts[Part].HP);
        ++Primary;
        Occlude(P+Shade*H*.26,Size*1.14,.86);
        V Down=N.GetSafeNormal2D();
        for(int J=0;J<6;++J)
        {
            V Q=Ground(P+Axis*Rand(-1.18,1.18)*Size+Down*Scale.Y*Rand(.43,1.68));
            if(Q.Z< -1.73||FMath::Abs(Q.Z-P.Z)>Size*.81)continue;
            const auto& GroundTile=G(GridCoord(Q.X),GridCoord(Q.Y));
            if(GroundTile.Pad>.08||GroundTile.Road>.12)continue;
            double Spare=Size*Rand(.065,.38);
            if(Spare<.14||Blocked(Q,Spare*.72))continue;
            V Sub(Spare,Spare*Rand(.5,.91),Spare*Rand(.43,.88));
            int Model=(Variant+J+1)%6;
            if(Spare>.55&&InRoad(Q,Axis,Spare*.87,Sub.Y*.87))continue;
            if(Spare>1.05)
                Body(Crags[Model],Q,Angle+Rand(-34.,34.),Sub,Sub*V(.73,.65,.49),Z(.16*Sub.Z),EPart::Rock);
            else
                Plant(Crags[Model],T(R(0,Angle+Rand(-48.,48.),0),Q,Sub));
            ++Satellite;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE basalt %d primary %d talus"),Primary,Satellite);
    // Reserve room for old banyans on gentle inland benches. The prop
    // roots on the east bough are independent bits of the same trunk.
    int Ancients=0;
    for(int I=0;I<5100&&Ancients<84;++I)
    {
        auto Sample=[&](int Key){return Hash(Seed+I*3381+Key);};
        V P=Ground(V((Sample(1)-.5)*1840.,(Sample(2)-.5)*1840.,0));
        if(P.Z<4.2||Normal(P).Z<.985)continue;
        const auto& Land=G(GridCoord(P.X),GridCoord(P.Y));
        if(Land.Pad>.17||Land.Road>.036||Land.Rock>.45||Land.Forest<.14||Blocked(P,10.8))continue;
        double A=Sample(3)*360.,Size=.79+.35*Sample(4);
        V Axis=Dir(A);
        bool ClearRoots=true;
        for(int J=0;J<8;++J)
        {
            V T0=P+Dir(A+45.*J)*4.71;
            const auto& Tile=G(GridCoord(T0.X),GridCoord(T0.Y));
            if(FMath::Abs(Height(T0)-P.Z)>.68||Tile.Road>.11||Tile.Pad>.93){ClearRoots=false;break;}
        }
        if(!ClearRoots)continue;
        Body(Sample(5)<.51?TEXT("leaf_banyan0"):TEXT("leaf_banyan1"),P,A,V(Size),
            V(.92,.98,2.55)*Size,V(.08,.05,2.45)*Size,EPart::Tree);
        int Part=Parts.Num()-1;
        AddShape({P+Rot(V(3.61,-.45,2.15)*Size,Axis),V(.33,.34,2.2)*Size,Axis,Part},Part);
        AddShape({P+Rot(V(0,.08,.31)*Size,Axis),V(1.33,1.40,.38)*Size,Axis,Part},Part);
        Parts[Part].HP=290.;
        Occlude(P,7.44*Size,.87);
        Occlude(P+Shade*(10.4*Size),10.32*Size,.78);
        ++Ancients;
    }
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE banyans %d"),Ancients);
    auto Tree=[&](V P,bool Palm,double Size)
    {
        double A=Rand(0,360);
        int Variant=Palm?RNG.RandRange(0,1):RNG.RandRange(0,2);
        V Scale(Size);
        V Trunk=Palm?V(.25,.23,2.1):V(.41,.36,2.1);
        V Bias=V(Palm?.14:.24,.05,1.98);
        Body(Palm?Palms[Variant]:Crowns[Variant],P,A,Scale,Trunk*Scale,Scale*Bias,EPart::Tree);
        Occlude(P,(Palm?3.2:5.7)*Size,.76);
        double H=(Palm?8.8:8.1)*Size;
        Occlude(P+Shade*H,(Palm?4.1:5.3)*Size,.84);
        Occlude(P+Shade*H*.6,2.85*Size,.57);
    };
    for(int32 I=0;I<34900;++I)
    {
        V P=Ground(V(Rand(-1102,1102),Rand(-1102,1102),0));
        if(P.Z<.73)continue;
        auto& L=G(GridCoord(P.X),GridCoord(P.Y));
        if(L.Pad>.17||L.Road>.12||L.Rock>.82)continue;
        bool Palm=P.Z<7.9||(P.Z<23&&Rand()<.52);
        double Stand=Step(.25,.85,L.Forest);
        double Probability=Palm?.33+.64*Stand:.033+.98*Stand;
        if(Rand()>Probability||Normal(P).Z<.858||Blocked(P,2.4))continue;
        double Size=Rand(.62,1.39)*(.87+L.Forest*.35);
        Tree(P,Palm,Size);
        if(Rand()<.16+Stand*.45)
        {
            V Pair=Ground(P+Dir(Rand(0,360))*Rand(2.4,6.6));
            auto& L2=G(GridCoord(Pair.X),GridCoord(Pair.Y));
            if(Pair.Z>.6&&L2.Pad<.2&&L2.Road<.2&&!Blocked(Pair,1.76))Tree(Pair,Palm,Size*Rand(.53,.87));
        }
    }
    for(const auto& S:Sites)
    {
        if(S.Type==11)
        {
            for(int Sign:{-1,1})
            {
                for(int J=0;J<6;++J)
                {
                    V P=Ground(S.Pos+Rot(V(-35.+J*9.72,Sign*(26.17+1.62*FMath::Sin(J*2.7)),0.),S.Axis));
                    if(P.Z>.61&&!Blocked(P,2.4))Tree(P,true,Rand(.83,1.14));
                }
                for(double Y:{7.5,18.3})
                {
                    V P=Ground(S.Pos+Rot(V(-34.5,Sign*Y,0.),S.Axis));
                    if(P.Z>.61&&!Blocked(P,2.4))Tree(P,true,Rand(.72,.89));
                }
            }
        }
        if(S.Type>=8)continue;
        for(int I=0;I<65;++I)
        {
            V Off(Rand(-S.Size,S.Size),Rand(-S.Size,S.Size),0);
            if(S.Type==5&&(FMath::Abs(Off.Y)<21.||FMath::Abs(Off.X)<24.))continue;
            if(Off.Size2D()>S.Size+1.5||FMath::Abs(Off.Y)<6.6||FMath::Abs(Off.X)<4.)continue;
            V P=Ground(S.Pos+Rot(Off,S.Axis));
            if(P.Z<.6||Blocked(P,3.8))continue;
            Tree(P,S.Port||Rand()<.56,Rand(.68,1.21));
        }
    }
    // The trade winds comb the exposed sand in one direction. Sheltered
    // pockets grow mangrove thickets, leaving wide runs of beach open.
    FRandomStream SaltStream(Seed^0x5319CA);
    auto Salt=[&](double Low=.0,double High=1.){return Low+(High-Low)*SaltStream.FRand();};
    double Wind=-68.+Hash(Seed+4511)*157.;
    V Breeze=Dir(Wind);
    struct FBeachSample {V P;double Shelter,Thicket;};
    TArray<FBeachSample> Strand;
    for(int J=11;J<Cells-11;J+=2)for(int I=11;I<Cells-11;I+=2)
    {
        const auto& Point=G(I,J);
        if(Point.H<-.98||Point.H>5.3||Point.Pad>.14||Point.Road>.12||Point.Rock>.61)continue;
        V P=Ground(V((I+Salt(-.83,.83))*Cell-SeaExtent,(J+Salt(-.83,.83))*Cell-SeaExtent,0.));
        if(P.Z<-.32||P.Z>4.1)continue;
        const auto& L=G(GridCoord(P.X),GridCoord(P.Y));
        if(L.Pad>.13||L.Road>.14||L.Rock>.69)continue;
        V N=Normal(P);
        if(N.Z<.956)continue;
        double Shelter=.5+.46*(N.GetSafeNormal2D()|Breeze);
        double Patch=.48+.22*FMath::Cos(.036*P.X-.017*P.Y)
            +.24*FMath::Sin(.024*P.Y+.013*P.X)+.17*FMath::Cos(.081*P.X+.056*P.Y);
        Strand.Add({P,Shelter,Patch});
    }
    int Mangroves=0,Pandanus=0,Drifts=0,Dunes=0;
    double Density=FMath::Clamp(Strand.Num()/11900.,.71,1.12);
    int WetLimit=int(Salt(208.,307.)*Density),DryLimit=int(Salt(301.,382.)*Density);
    int LogLimit=int(Salt(124.,166.)*Density),DuneLimit=int(Salt(1371.,1724.)*Density);
    for(int I=Strand.Num()-1;I>0;--I)Strand.Swap(I,SaltStream.RandRange(0,I));
    for(auto& Point:Strand)
    {
        V P=Point.P;
        bool Mud=P.Z<.54;
        double Stand=Point.Thicket*.79+Point.Shelter*.21;
        if(Mud?(Mangroves>=WetLimit||Salt()>.013+.93*Step(.54,.79,Stand)):
            (Pandanus>=DryLimit||Salt()>.018+.24*Step(.35,.8,Stand)))continue;
        double Size=Salt(.69,1.29)*(Mud?.92+.16*Stand:1.);
        if(Blocked(P,(Mud?2.36:1.93)*Size))continue;
        const double A=Wind+Salt(-37.,37.)+FMath::Sin(P.Y*.052)*24.;
        V D=Dir(A);
        bool Alternate=Salt()<.49;
        if(Mud)
        {
            Body(Alternate?TEXT("leaf_coastmangrove1"):TEXT("leaf_coastmangrove0"),P,A,V(Size),
                V(.36,.32,1.10)*Size,V(.06,0,.98)*Size,EPart::Tree);
            int Part=Parts.Num()-1;
            AddShape({P+Rot(V(.06,0,.49)*Size,D),V(.71,.68,.59)*Size,D,Part},Part);
            Parts[Part].HP=86.f;
            Occlude(P,Size*2.7,.76);
            Occlude(P+(Shade*3.15+D*.7)*Size,Size*3.75,.74);
            ++Mangroves;
        }
        else
        {
            Body(Alternate?TEXT("leaf_coastpandanus1"):TEXT("leaf_coastpandanus0"),P,A,V(Size),
                V(.31,.23,.90)*Size,V(.10,0,.78)*Size,EPart::Tree);
            int Part=Parts.Num()-1;
            AddShape({P+Rot(V(.10,0,.39)*Size,D),V(.52,.51,.48)*Size,D,Part},Part);
            if(Alternate)AddShape({P+Rot(V(.99,.1,1.87)*Size,D),V(.56,.23,.32)*Size,D,Part},Part);
            Parts[Part].HP=64.f;
            Occlude(P,Size*2.3,.76);
            Occlude(P+(Shade*3.22+D*1.38)*Size,Size*2.59,.66);
            ++Pandanus;
        }
    }
    for(auto& Point:Strand)
    {
        if(Drifts>=LogLimit)break;
        V P=Point.P;
        if(P.Z<.016||P.Z>1.61||Salt()>.17||Blocked(P,2.1))continue;
        bool Short=Salt()<.41;
        double Size=Salt(.71,1.27),A=AngleTo(Normal(P))+90.+Salt(-32.,32.);
        V D=Dir(A);
        if(FMath::Abs(Height(P+D*1.34)-Height(P-D*1.34))>.31||InRoad(P,D,Size*1.75,Size*.41))continue;
        P.Z-=Short?.025:.03;
        Body(Short?TEXT("wild_coastwood1"):TEXT("wild_coastwood0"),P,A,V(Size),
             (Short?V(.84,.25,.24):V(1.48,.21,.23))*Size,V(-.08,Short?.03:.0,.24)*Size,EPart::Prop);
        int Part=Parts.Num()-1;
        V Root=Short?V(.48,.03,.41):V(1.32,-.04,.34);
        AddShape({P+Rot(Root*Size,D),(Short?V(.28,.40,.37):V(.32,.38,.35))*Size,D,Part},Part);
        Parts[Part].HP=41.f;
        Occlude(P,1.7*Size,.69);
        ++Drifts;
    }
    if(!SkipDraw)
    {
        for(auto& Point:Strand)
        {
            if(Dunes>=DuneLimit)break;
            V P=Point.P;
            if(P.Z<.45||P.Z>3.41||Point.Thicket>.83||Salt()>.23)continue;
            if(Blocked(P,.72))continue;
            int Count=Salt()<.46?5:3;
            V Along=Side(Normal(P).GetSafeNormal2D());
            for(int N=0;N<Count;++N)
            {
                V Q=Ground(P+Along*(N-.5*(Count-1))*Salt(.84,1.27)+Breeze*Salt(-.7,.7));
                const auto& L=G(GridCoord(Q.X),GridCoord(Q.Y));
                if(Q.Z<.36||L.Road>.14||L.Pad>.21||L.Rock>.69||Normal(Q).Z<.94||Blocked(Q,.37))continue;
                double Size=Salt(.74,1.37);
                auto Foliage=FRotationMatrix::MakeFromZX(Normal(Q),Dir(Wind+Salt(-23.,23.))).ToQuat();
                double Dice=Salt();
                Plant(Dice<.43?TEXT("leaf_coastdune0"):Dice<.69?TEXT("leaf_coastdune1"):TEXT("leaf_coastdune2"),
                     T(Foliage,Q-Z(.026),V(Size)));
                Occlude(Q,Size*1.48,.45);
                ++Dunes;
            }
        }
    }
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE coast %d samples %d mangroves %d pandanus %d windfalls %d dunes"),Strand.Num(),Mangroves,Pandanus,Drifts,Dunes);
    if(!SkipDraw)
    {
        for(int I=0;I<34500;++I)
        {
            V P=Ground(V(Rand(-1048,1048),Rand(-1048,1048),0));
            if(P.Z<1.)continue;
            auto& Tile=G(GridCoord(P.X),GridCoord(P.Y));
            if(Tile.Road>.17||Tile.Pad>.26||Tile.Rock>.74||Rand()>.17+Tile.Forest*.64+Tile.Shadow*.42)continue;
            int Type=RNG.RandRange(0,2);
            double Size=Rand(.59,1.29);
            Plant(Bushes[Type],T(R(0,Rand(0,360),0),P,V(Size)));
            Occlude(P,Size*2.15,.42);
        }
    }
}

void FMatch::StreamGrove()
{
    if(V::DistSquared(Look.P,Scene.GrassOrigin)<14.*14.)return;
    if(Look.P.Z-Height(Look.P)>61.)
    {
        if(Scene.GrassOrigin.X>8900)return;
        for(auto* Key:Grasses)if(auto** I=Scene.Permanent.Find(Key))(*I)->ClearInstances();
        Scene.GrassOrigin=V(9000.,0.,0.);
        return;
    }
    Scene.GrassOrigin=Look.P;
    TArray<T> Trans[4];
    double Spacing=Options.Detail==0?2.33:Options.Detail==1?1.67:1.41;
    int IX=FMath::RoundToInt(Look.P.X/Spacing),IY=FMath::RoundToInt(Look.P.Y/Spacing);
    int Half=FMath::CeilToInt(88./Spacing);
    for(int J=IY-Half;J<=IY+Half;++J)for(int I=IX-Half;I<=IX+Half;++I)
    {
        uint32 S=NoiseBits(uint32(I)*0xea431d23u+uint32(J)*0xd2162bf1u+uint32(Seed));
        V P=Ground(V((I+Hash(S))*Spacing,(J+Hash(S+1))*Spacing,0));
        if(P.Z<.72||V::DistSquared2D(P,Look.P)>87.*87.)continue;
        auto& Land=G(GridCoord(P.X),GridCoord(P.Y));
        if(Land.Soil>.72||Land.Sand>.89||Land.Road>.25||Land.Rock>.62||Land.Burn>.19)continue;
        const double Town=Step(.42,.93,Land.Pad);
        const double Dry=Sat((Land.Sand-.22)*1.6+Land.Soil*.36+(1.-Land.Forest)*.41);
        const double WindRow=FMath::Sin(.48*P.X+.26*P.Y)+FMath::Cos(.61*P.Y-.038*P.X)+FMath::Sin(.23*P.X-.59*P.Y)*.54;
        double Meadow=.81+.47*Land.Forest-.29*Dry+.17*WindRow;
        if(Hash(S+3)>Meadow*(1.-.39*Town))continue;
        if(Town>.5)
        {
            if(Land.Road>.016||Land.Shadow>.56||Land.Soil>.48||Height(P)<1.07)continue;
            if(Floor(P,P.Z+1.23,.56)>P.Z+.04)continue;
        }
        int Variant=Hash(S+4)<.042+WindRow*.012?3:(Hash(S+7)<.68*Dry-.16?1:(Hash(S+6)>.46?2:0));
        V N=Normal(P);
        V F=Dir(360.*Hash(S+5));
        FQuat A=FRotationMatrix::MakeFromZX(N,F).ToQuat();
        double Scale=(.81+Hash(S+9)*.54)*(1.-.23*Town);
        double Stalk=Scale*(.92+.19*Land.Forest+.12*WindRow)*(1.-.48*Town);
        Trans[Variant].Add(Cm(T(A,P,V(Scale,Scale,Stalk))));
    }
    for(int I=0;I<4;++I)
    {
        if(auto* BatchMesh=Batch(Grasses[I],false))
        {
            BatchMesh->ClearInstances();
            if(!Trans[I].IsEmpty()) BatchMesh->AddInstances(Trans[I],false,false,false);
        }
    }
}
}
