#include "TideWorld.h"
#include "RoadBuilder.h"
#include "Async/ParallelFor.h"
#include "Engine/Texture2D.h"

namespace Tide
{
namespace
{
inline double Noise(double X,double Y,uint32 Salt)
{
    const int32 I=FMath::FloorToInt(X),J=FMath::FloorToInt(Y);
    const uint32 H=uint32(I)*0xa341316cu+uint32(J)*0xc8013ea4u+Salt;
    double U=Smooth(X-I),W=Smooth(Y-J);
    return 2.*Mix(Mix(Hash(H),Hash(H+0xa341316cu),U),Mix(Hash(H+0xc8013ea4u),Hash(H+0xa341316cu+0xc8013ea4u),U),W)-1.;
}
inline double At(int32 Pos){return Pos*Cell-SeaExtent;}
inline int32 Id(double X){return FMath::Clamp(FMath::RoundToInt((X+SeaExtent)/Cell),0,Cells);}
}
namespace
{
inline double PlaneSample(double A,double B,double H00,double H10,double H01,double H11)
{
    if(A>=B)return (1.-A)*H00+(A-B)*H10+B*H11;
    return (1.-B)*H00+(B-A)*H01+A*H11;
}
inline double Bowl(V P,double Size,double X,double Y,uint32 Salt)
{
    double U=(X-P.X)/Size,W=(Y-P.Y)/Size;
    if(U*U+W*W>2.25)return .0;
    double Dist=FMath::Sqrt(U*U+W*W);
    double Long=Noise(X*.68,Y*.68,Salt);
    double Short=Noise(X*1.77,Y*1.77,Salt+451u);
    double D=Dist*(1.+.081*Long+.044*Short);
    double Basin=1.-Smooth(D);
    double Lip=(.049+.014*Long+.009*Short)*Step(.64,1.,D)*Step(1.43,1.,D);
    double Fissure=(.017*Long+.011*Short)*Step(1.24,.67,D);
    return Size*(Lip-.419*Basin+Fissure)*Step(1.5,1.31,Dist);
}
}
double FMatch::Height(double X,double Y)const
{
    const double GX=(X+SeaExtent)/Cell,GY=(Y+SeaExtent)/Cell;
    int32 I=FMath::FloorToInt(GX),J=FMath::FloorToInt(GY);
    if(uint32(I)>=Cells||uint32(J)>=Cells)return -48.;
    const double A=GX-I,B=GY-J;
    const auto* H=Grid.GetData()+J*Stride+I;
    double SurfaceZ=PlaneSample(A,B,H[0].H,H[1].H,H[Stride].H,H[Stride+1].H);
    if(H[0].Detail<0)return SurfaceZ;
    constexpr int N=FRelief::Count,R0=N+1;
    double U=A*N,W=B*N;
    int X0=FMath::Min(N-1,int(U)),Y0=FMath::Min(N-1,int(W));
    const auto* Z0=Relief[H[0].Detail].H+Y0*R0+X0;
    return SurfaceZ+PlaneSample(U-X0,W-Y0,Z0[0],Z0[1],Z0[R0],Z0[R0+1]);
}
V FMatch::Normal(V P)const
{
    double D=Relief.Num()>0&&G(Id(P.X),Id(P.Y)).Detail>=0?Cell/FRelief::Count:Cell;
    return V(Height(P.X-D,P.Y)-Height(P.X+D,P.Y),
             Height(P.X,P.Y-D)-Height(P.X,P.Y+D),D*2.).GetSafeNormal();
}
double FMatch::Waves(V P)const
{
    const double Swell=FMath::Sin(P.X*.38+P.Y*.17+Real*1.52)*.103+FMath::Sin(P.X*.41-P.Y*.49+Real*2.09)*.058;
    double WindWave=.0;
    if(Spout.Active)
    {
        V DeltaP=Flat(P-Spout.At);
        double Range=DeltaP.Size2D();
        V Out=DeltaP/FMath::Max(.1,Range);
        double Swirl=FMath::Sin(.814*Range-Real*3.1+Out.X*2.31+Out.Y*.84);
        double Crest=FMath::Sin(.373*Range-Real*2.1-Out.X*1.32+Out.Y*2.34);
        WindWave=(Swirl*.207+Crest*.286)*Spout.Strength*Step(71.,6.,Range);
    }
    return (Swell+WindWave)*Sat(.34-.23*Height(P));
}

void FMatch::Generate()
{
    static const TCHAR* Prefix[]={TEXT("KORU"),TEXT("PALAU"),TEXT("TAKOA"),TEXT("KAIRO"),TEXT("OROA"),TEXT("NAVAI"),TEXT("MERU"),TEXT("TAU"),TEXT("VALOA"),TEXT("TAMU")};
    static const TCHAR* Ending[]={TEXT("REACH"),TEXT("BREAK"),TEXT("KEYS"),TEXT("ARCHIPELAGO"),TEXT("ISLAND"),TEXT("STRAIT")};
    IslandName=FString(Prefix[RNG.RandRange(0,9)])+TEXT(" ")+Ending[RNG.RandRange(0,5)];
    Grid.SetNumUninitialized(Stride*Stride);
    const uint32 Salt=NoiseBits(Seed);
    const double Axis=Rand(0,360),Ang0=Rand(0,6.28),Ang1=Rand(0,6.28),Ang2=Rand(0,6.28);
    const V Main=Dir(Axis);
    TArray<V> Cays;
    const int32 PeakCount=RNG.RandRange(3,5);
    for(int32 I=0;I<PeakCount;++I)
    {
        V CenterP=Dir(Axis+360.*I/PeakCount+Rand(-26,26))*Rand(160,512);
        CenterP.Z=Rand(42,93);
        Peaks.Add(CenterP);
    }
    Peaks.Add(Z(Rand(14,48)));
    for(int32 I=0;I<10;++I)
    {
        V P=Dir(Axis+36.*I+Rand(-9.,9.))*Rand(851.,1018.);
        P.Z=Rand(57,147);
        Cays.Add(P);
    }
    const double Wide=Rand(.92,1.08),Long=Rand(.87,1.06);
    const double BayLen=Rand(165,360);
    ParallelFor(Stride,[&](int32 J)
    {
        double Y=At(J);
        for(int32 I=0;I<=Cells;++I)
        {
            double X=At(I);
            auto n=[&](double Scale,int SideKey){return Noise(X/Scale,Y/Scale,Salt+SideKey);};
            double Hill=n(179,170), Hummock=n(59,5),Ridge=n(101,14);
            double Kink=n(25,301),Fine=n(8,709),Crag=n(14,51);
            double Xw=X+n(220,0)*90.+Ridge*24.+Kink*6.;
            double Yw=Y+n(245,10)*94.+Hummock*22.+Crag*5.;
            V W=Local(V(Xw*Wide,Yw*Long,0),Main);
            double A=FMath::Atan2(W.Y,W.X);
            double Coast=761.+89.*FMath::Cos(3.*A+Ang0)+53.*FMath::Sin(5.*A+Ang1)+41.*FMath::Cos(7.*A+Ang2);
            double Inland=Coast-W.Size2D()+Hill*37+Kink*7.+Fine*2.;
            // A twisting fjord and tidal pool cut a natural boat approach into the island.
            double Channel=FMath::Abs(W.Y-FMath::Sin(W.X*.009+Ang0)*68.-Ridge*25.)-(67.+Hummock*18.);
            double Cut=FMath::Max(Channel,BayLen-W.X);
            Inland=FMath::Min(Inland,Cut);
            double Mountain=0.;
            for(const V& Peak:Peaks)
            {
                double Dist2=FMath::Square(Xw-Peak.X)+FMath::Square(Yw-Peak.Y);
                double Summit=Sat(1.-Dist2/(320.*320.));
                Mountain=FMath::Max(Mountain,Peak.Z*Summit*Summit);
            }
            double Isle=-1200.;
            for(const V& Cay:Cays)
            {
                double DX=X-Cay.X,DY=Y-Cay.Y;
                if(DX*DX+DY*DY>610.*610.) continue;
                double Up=Cay.Z-FMath::Sqrt(DX*DX+DY*DY*1.22)+Ridge*36+Hummock*16.+Crag*4.;
                Isle=FMath::Max(Isle,Up);
            }
            bool Secondary=Isle>Inland;
            double Edge=FMath::Max(Inland,Isle);
            Edge=FMath::Min(Edge,1118.-FMath::Max(FMath::Abs(X),FMath::Abs(Y)));
            double Cliffs=Step(.25,.76,n(212,304)+Hummock*.38);
            double H=Edge*.082;
            if(Edge<0)
            {
                H=Edge*(.104+.082*Cliffs)+Step(0,65,-Edge)*Hummock*2.;
                H=FMath::Max(-54.,H);
            }
            else
            {
                double Lift=13.+Hill*9.+Hummock*3.1+Ridge*4.;
                double Stone=Mountain*(.93+.18*Ridge+.09*Hill);
                double High=Step(15.,140.,Edge);
                double Crest=FMath::Max(0.,1.0-FMath::Abs(Ridge+Kink*.19));
                double Rugged=(Kink*1.31+Fine*.25+Crag*.53)*(1.+Cliffs*1.05+Mountain*.016);
                H=FMath::Min(H,9.)+High*(Lift+Stone+Crest*Crest*Crest*8.6);
                if(Secondary) H=FMath::Min(Edge*.119,12.)+Step(5.,128.,Edge)*(8.+11.*Crest+Cliffs*13.);
                H+=Step(2,31.,Edge)*Cliffs*15.+Step(7.,54.,Edge)*Rugged;
            }
            FGround L;
            L.H=H;
            L.Forest=Sat(.48+Hill*.46+n(69,498)*.48+Fine*.11);
            L.Variation=Sat(.72+.13*Hill+.09*Crag+.24*Kink);
            L.Sand=Sat(1.-Step(1.7,7.4,H+.66*Crag+2*Hummock+Cliffs*5.2));
            L.Rock=Sat(Cliffs*.57+Step(58.,128.,H)*.67+n(42,371)*.23);
            L.Soil=Sat((.24-L.Forest)*1.76+Hummock*.17)*Step(3.,7.,H);
            G(I,J)=L;
        }
    });
    PlanTowns();
    PlanCrossings();
    Highways::Build(*this);
    ParallelFor(Stride,[this](int32 J)
    {
        for(int32 I=0;I<=Cells;++I)
        {
            FGround& Tile=G(I,J);
            if(Tile.H<-.1f) continue;
            const double Slope=Normal(V(At(I),At(J),0)).Z;
            Tile.Rock=Sat(Tile.Rock+Step(.982,.851,Slope));
            Tile.Sand*=1.-Step(.975,.87,Slope);
            if(Tile.Pad>.3f)Tile.Rock*=1.-Tile.Pad;
        }
    });
}

void FMatch::PlanTowns()
{
    static const TCHAR* Names[]={TEXT("PORT CINDER"),TEXT("KITE BAY"),TEXT("THE SLIP"),TEXT("CORAL QUAY"),TEXT("LANTERN"),TEXT("TIDEMILL"),TEXT("APEX"),TEXT("SUNDIAL"),TEXT("HIGHLINE"),TEXT("MISTRAL"),TEXT("THE WORKS"),TEXT("WINDWARD"),TEXT("MAGNET"),TEXT("MIRAGE")};
    static const TCHAR* TypeNames[]={TEXT("FISHING PORT"),TEXT("FREIGHT DOCK"),TEXT("LIGHT STATION"),TEXT("OBSERVATORY"),TEXT("TOWNSHIP"),TEXT("AIRFIELD"),TEXT("RELAY"),TEXT("PROCESSING PLANT")};
    const double Offset=Rand(0,360);
    for(int32 K=0;K<14;++K)
    {
        const bool Port=K<6;
        int32 Type=Port?K%3:K==6?3:K==7?4:K==8?5:K==9?6:K==10?7:K==11?4:6;
        double Size=Type==2?38:Type==3?43:Type==6?39:Type==5?67:Type==4?62:54;
        V Best=V::ZeroVector;double Score=-1.e6,Heading=0;
        for(int32 Trial=0;Trial<135;++Trial)
        {
            double Yaw=Offset+60.*K+Rand(-22,22);
            V P=Dir(Yaw), D=Dir(Yaw);
            if(Port)
            {
                double Dist=1030.;
                while(Dist>290.&&Height(D*Dist)<.12)Dist-=4.;
                if(Dist<300)continue;
                P*=Dist-Size-9.;
            }
            else
            {
                P=Dir(Rand(0,360))*Rand(33.,656.);
                Yaw=Rand(0,360);
            }
            P=Ground(P);
            if(P.Z<1.)continue;
            double Nearest=1950.;
            for(const auto& S:Sites)Nearest=FMath::Min(Nearest,V::Dist2D(P,S.Pos)-S.Size-Size);
            if(Nearest<50.)continue;
            double Deviate=0.;
            for(int32 H=0;H<8;++H) Deviate+=FMath::Abs(Height(P+Dir(H*45.)*Size*.97)-P.Z);
            double Rating=Rand(-5,5)+FMath::Min(Nearest,285.)*.21-Deviate*.32;
            if(Port) Rating+=-FMath::Abs(P.Z-4.)*2-Height(P+D*(Size+43.));
            if(Type==3||Type==6) Rating+=P.Z*(Type==3?1.7:.69);
            if(Rating>Score){Score=Rating;Best=P;Heading=Yaw;}
        }
        if(Score< -1.e5)continue;
        FSite Site;
        Site.Name=Names[K]; Site.Category=TypeNames[Type];
        Site.Pos=Best; Site.Direction=Heading; Site.Axis=Dir(Heading);
        Site.Size=Size; Site.Type=Type; Site.Port=Port;
        if(Port)Site.Pos.Z=2.3;
        Sites.Add(Site);
    }
    auto Stamp=[&](V P,double Reach,auto&& Paint)
    {
        for(int32 J=Id(P.Y-Reach);J<=Id(P.Y+Reach);++J)
            for(int32 I=Id(P.X-Reach);I<=Id(P.X+Reach);++I)
            {
                V D(At(I)-P.X,At(J)-P.Y,0);
                if(D.SizeSquared2D()>Reach*Reach)continue;
                Paint(G(I,J),D);
            }
    };
    for(const auto& S:Sites)
    {
        double Ext=S.Size+(S.Port?25.:48.);
        Stamp(S.Pos,Ext,[&](FGround& L,V Shift)
        {
            double Dist=Shift.Size2D();
            double W=Step(Ext,S.Size,Dist);
            if(S.Port && (Shift|S.Axis)>S.Size)
            {
                double U=Shift|S.Axis;
                W=FMath::Min(W,Step(S.Size+13.,S.Size,U));
                if(U>S.Size+9.)L.H=FMath::Min<double>(L.H,(S.Size+10.-U)*.15);
            }
            L.H=Mix(L.H,S.Pos.Z,W);
            L.Pad=Step(S.Size+5.,S.Size-4.,Dist);
            L.Soil=Mix(L.Soil,Sat(.24+.27*L.Variation+(S.Type==5?.34:.0)),L.Pad);
            L.Sand=Mix(L.Sand,S.Port?.44:.0,L.Pad);
        });
    }
    // Dredge the moorings before looking for road and bridge alignments.
    // Leaving this cut until after the road pass could sever a shoreline bend.
    for(const auto& S:Sites)if(S.Port)
    {
        const V Mid=S.Pos+S.Axis*(S.Size+33.);
        Stamp(Mid,51.,[&](FGround& L,V Shift)
        {
            V P=Local(Shift,S.Axis);
            double U=P.X+33.;
            if(U< -7.||U>73.||FMath::Abs(P.Y)>29.)return;
            double Weight=Step(-7.,-1.,U)*Step(73.,47.,U)*Step(29.,12.,FMath::Abs(P.Y));
            L.H=Mix(L.H,FMath::Min(2.3,2.3-.35*FMath::Max(0.,U-2.)),Weight);
            L.Sand=Mix(L.Sand,.97,Weight);
        });
    }
}
}

namespace Tide
{
void FMatch::MakeTile(int32 X,int32 Y,int32 Level)
{
    auto& Tile=Scene.Tileset[Y*Tiles+X];
    Tile.Level=Level;
    Tile.Dirty=false;
    const int32 StepSize=1<<Level, Span=TileRes/StepSize, Row=Span+1;
    const int32 Col=X*TileRes,Line=Y*TileRes;
    if(!Tile.Geo)Tile.Geo=Surface(Scene.Land,true);
    FMesh Data;
    Data.Reserve(Row*(Row+4));
    for(int32 J=0;J<=Span;++J)for(int32 I=0;I<=Span;++I)
    {
        int32 IX=Col+I*StepSize,IY=Line+J*StepSize;
        const FGround& L=G(IX,IY);
        V P(At(IX),At(IY),L.H), N=Normal(P);
        double AO=Sat((.67+.34*L.Variation)*(1.-L.Shadow*.175)*(1.-L.Burn*.85));
        double Wet=1.-Step(.01,1.35,L.H);
        C Color(AO,AO*(.88+.12*L.Forest),AO*(.89+.10*L.Forest),L.Burn);
        int32 VId=Data.Add(P,N,V2(P.X,P.Y),Color,V2(L.Sand,L.Rock),V2(L.Soil,Wet));
        if(I&&J&&(Level!=0||G(IX-1,IY-1).Detail<0))Data.Quad(VId-Row-1,VId-Row,VId,VId-1);
    }
    if(Level==0)
    {
        // Only impact cells need the dense lattice. Their edges share the
        // exact corner heights and unmodified edges remain on the old plane.
        constexpr int N=FRelief::Count,R0=N+1;
        for(int J=0;J<Span;++J)for(int I=0;I<Span;++I)
        {
            int IX=Col+I,IY=Line+J;
            if(G(IX,IY).Detail<0)continue;
            const auto* Land=&G(IX,IY);
            for(int Y0=0;Y0<=N;++Y0)for(int X0=0;X0<=N;++X0)
            {
                double A=double(X0)/N,B=double(Y0)/N;
                auto Sample=[&](float FGround::* Field)
                {
                    return PlaneSample(A,B,Land[0].*Field,Land[1].*Field,Land[Stride].*Field,Land[Stride+1].*Field);
                };
                V P=Ground(V(At(IX)+Cell*A,At(IY)+Cell*B,.0));
                double Burn=Sample(&FGround::Burn);
                double AO=Sat((.67+.34*Sample(&FGround::Variation))*(1.-Sample(&FGround::Shadow)*.175)*(1.-Burn*.85));
                double Wet=1.-Step(.01,1.35,P.Z);
                double Rough=Sample(&FGround::Forest);
                C Color(AO,AO*(.88+.12*Rough),AO*(.89+.10*Rough),Burn);
                int32 Q=Data.Add(P,Normal(P),V2(P.X,P.Y),Color,V2(Sample(&FGround::Sand),Sample(&FGround::Rock)),V2(Sample(&FGround::Soil),Wet));
                if(X0&&Y0)Data.Quad(Q-R0-1,Q-R0,Q,Q-1);
            }
        }
    }
    // Skirts avoid cracks when neighboring patches change subdivision independently.
    for(int32 Edge=0;Edge<4;++Edge)
    {
        int32 Prev=-1;
        for(int32 K=0;K<=Span;++K)
        {
            int32 Q=Edge==0?K:Edge==1?K*Row+Span:Edge==2?Span*Row+Span-K:(Span-K)*Row;
            int32 B=Data.Add(Data.P[Q]*.01-Z(5.5),Data.N[Q],Data.UV[Q],Data.Colors[Q].ReinterpretAsLinear(),Data.A[Q],Data.B[Q]);
            if(Prev>=0)Data.Quad(Prev,B-1,B,Q);
            Prev=Q;
        }
    }
    Data.Submit(Tile.Geo);
}

void FMatch::StreamTiles(bool Force)
{
    if(Force)Scene.Tileset.SetNum(Tiles*Tiles);
    int Budget=3;
    for(int32 Y=0;Y<Tiles;++Y)for(int32 X=0;X<Tiles;++X)
    {
        FTile& Tile=Scene.Tileset[Y*Tiles+X];
        if(Force)
        {
            for(int J=0;J<=TileRes;J+=3)for(int I=0;I<=TileRes;I+=3)
                Tile.High=FMath::Max(Tile.High,G(X*TileRes+I,Y*TileRes+J).H);
        }
        if(Tile.High<-2.4)continue;
        V Mid((X+.5)*TileWidth-SeaExtent,(Y+.5)*TileWidth-SeaExtent,Tile.High);
        double D=V::Distance(Mid,Look.P);
        const double Scale=Options.Detail==2?1.26:Options.Detail==0?.79:1.;
        int32 Level=D<(Tile.Level==0?208.:178.)*Scale?0:D<(Tile.Level==1?540.:490.)*Scale?1:2;
        if(!Force&&Level==Tile.Level&&!Tile.Dirty)continue;
        if(!Force&&!Tile.Dirty&&Budget<=0)continue;
        --Budget;
        MakeTile(X,Y,Level);
    }
}

void FMatch::Crater(V P,double Size)
{
    double Reach=Size*1.52;
    const uint32 Salt=NoiseBits(Seed+uint32(FMath::FloorToInt32(P.X*17.))*4127u+uint32(FMath::FloorToInt32(P.Y*17.))*901u);
    // Keep detail as a residual over each existing triangle. Overlapping cuts
    // accumulate at full resolution and never change terrain outside the rim.
    constexpr int N=FRelief::Count;
    for(int J=FMath::Max(0,Id(P.Y-Reach)-1);J<=FMath::Min(Cells-1,Id(P.Y+Reach));++J)
    for(int I=FMath::Max(0,Id(P.X-Reach)-1);I<=FMath::Min(Cells-1,Id(P.X+Reach));++I)
    {
        double X=At(I),Y=At(J);
        if(FMath::Square(X+Cell*.5-P.X)+FMath::Square(Y+Cell*.5-P.Y)>FMath::Square(Reach+.72*Cell))continue;
        int32& Patch=G(I,J).Detail;
        if(Patch<0)Patch=Relief.AddDefaulted();
        auto& Adjust=Relief[Patch];
        double H00=Bowl(P,Size,X,Y,Salt),H10=Bowl(P,Size,X+Cell,Y,Salt);
        double H01=Bowl(P,Size,X,Y+Cell,Salt),H11=Bowl(P,Size,X+Cell,Y+Cell,Salt);
        for(int T0=0;T0<=N;++T0)for(int S=0;S<=N;++S)
        {
            double A=double(S)/N,B=double(T0)/N;
            double Displacement=Bowl(P,Size,X+A*Cell,Y+B*Cell,Salt);
            Adjust.H[T0*(N+1)+S]+=float(Displacement-PlaneSample(A,B,H00,H10,H01,H11));
        }
        if(!SkipDraw)Scene.Tileset[(J/TileRes)*Tiles+I/TileRes].Dirty=true;
    }
    for(int Y=Id(P.Y-Reach);Y<=Id(P.Y+Reach);++Y)for(int X=Id(P.X-Reach);X<=Id(P.X+Reach);++X)
    {
        double D=FMath::Sqrt(FMath::Square(At(X)-P.X)+FMath::Square(At(Y)-P.Y))/Size;
        if(D>1.5)continue;
        auto& L=G(X,Y);
        double Core=1.-Smooth(D);
        L.H+=Bowl(P,Size,At(X),At(Y),Salt);
        L.Burn=FMath::Max<double>(L.Burn,.9*Step(1.39,.21,D));
        L.Soil=FMath::Max<double>(L.Soil,Step(1.4,.74,D));
        L.Sand*=1.-Core;
        L.Road*=1.-Core;
        if(!SkipDraw)
        {
            for(int32 TY=FMath::Max(0,(Y-2)/TileRes);TY<=FMath::Min(Tiles-1,(Y+2)/TileRes);++TY)
                for(int32 TX=FMath::Max(0,(X-2)/TileRes);TX<=FMath::Min(Tiles-1,(X+2)/TileRes);++TX)
                    Scene.Tileset[TY*Tiles+TX].Dirty=true;
        }
    }
    ClearCover(P,Size);
    if(!SkipDraw)
    {
        if(V::DistSquared2D(P,Look.P)<243.*243.)for(int J=0;J<19;++J)
        {
            uint32 Key=NoiseBits(Salt+J*971u);
            double Yaw=Hash(Key)*360.;
            V Q=Ground(P+Dir(Yaw)*(Size*(.68+Hash(Key+2)*.49)));
            if(Q.Z<-.19||Floor(Q,Q.Z+1.24,.17)>Q.Z+.16)continue;
            double Span=(.106+.319*FMath::Square(Hash(Key+3)))*Size/5.75;
            FName Mesh(*FString::Printf(TEXT("wild_crag%d"),int(Key%6)));
            Plant(Mesh,T(R(0,Yaw+98.,0),Q-Z(.032),V(Span,Span*.72,Span*(.33+.36*Hash(Key+6)))));
        }
        WaterCut(Id(P.X-Reach),Id(P.X+Reach),Id(P.Y-Reach),Id(P.Y+Reach));
        if(Height(P)<.03)SurfaceRipple(Flat(P),FMath::Max(1.,Size*.63),-3.1,.94);
    }
}

void FMatch::SeaMesh()
{
    FMesh Water;
    WaterTextures();
    constexpr int32 Half=169,Row=Half*2+1;
    Water.Reserve(Row*Row);
    auto Coord=[](int32 I)
    {
        double U=FMath::Abs(I);
        // Put the small triangles under the camera and send wider bands out
        // to the horizon. The shader receives the actual world coordinates.
        double X=U<=56?U*.8:U<=79?44.8+(U-56)*1.6:U<=98?81.6+(U-79)*3.2:
                 U<=116?142.4+(U-98)*6.4:U<=137?257.6+(U-116)*15.2:
                 U<=155?576.8+(U-137)*40.:1296.8+(U-155)*(U-155)*52.;
        return (I>=0?1.:-1.)*X;
    };
    for(int J=-Half;J<=Half;++J)for(int I=-Half;I<=Half;++I)
    {
        V P(Coord(I),Coord(J),0);
        int32 Q=Water.Add(P,V::UpVector,V2(P.X,P.Y),C::White);
        if(I>-Half&&J>-Half)
        {
            // Even buried sea cells stay present. A breach can uncover them.
            Water.Quad(Q-Row-1,Q-Row,Q,Q-1);
        }
    }
    Water.Submit(Scene.Sea);
}

void FMatch::MakeMap()
{
    constexpr int SideLen=768;
    TArray<FColor> Texels;
    Texels.SetNumUninitialized(SideLen*SideLen);
    ParallelFor(SideLen,[&](int Y)
    {
        for(int X=0;X<SideLen;++X)
        {
            V P((.5-(Y+.5)/SideLen)*SeaExtent*2,((X+.5)/SideLen-.5)*SeaExtent*2,0);
            auto& L=G(Id(P.X),Id(P.Y));
            C Color;
            if(L.H<0)
            {
                Color=FMath::Lerp(RGB(0x1e6d7f),RGB(0x0c2434),float(Step(1.,38.,-L.H)));
                if(L.H>-.47)Color=RGB(0x75b8b0);
            }
            else
            {
                V N=Normal(P);
                float S=FMath::Clamp(float(N|V(.37,-.59,.67)),.23f,1.f);
                Color=FMath::Lerp(RGB(0x81987a),RGB(0x2e574b),L.Forest);
                Color=FMath::Lerp(Color,RGB(0x958975),L.Rock);
                Color=FMath::Lerp(Color,RGB(0xc8be9d),L.Sand);
                Color=FMath::Lerp(Color,RGB(0xa6a090),L.Pad*.8f);
                Color=FMath::Lerp(Color,RGB(0xe4cc9d),L.Road);
                Color*=S+.2f;
                if(FMath::Fmod(L.H,14.f)<.75f)Color*=.84f;
                Color.A=1.f;
            }
            Texels[Y*SideLen+X]=Color.ToFColor(true);
        }
    });
    for(const auto& Building:Buildings)
    {
        if(auto* Proto=Prefabs.Find(Building.Name))
        {
            V F=Dir(Building.Heading);
            bool Ship=Building.Name.StartsWith(TEXT("fleet_wreck"));
            V Mid0=Building.P;
            V Size0=Proto->Size;
            if(Ship)
            {
                Mid0+=F*(Building.Name.EndsWith(TEXT("bow"))?31.:-31.);
                Size0=V(61.,22.,17.);
            }
            int32 Extent=FMath::CeilToInt(Size0.Size2D()/6.);
            for(int Y=-Extent;Y<=Extent;++Y)for(int X=-Extent;X<=Extent;++X)
            {
                V LocalP=Local(V(-Y*3.,X*3.,0),F);
                if(Building.Name==TEXT("arch")&&FMath::Abs(LocalP.X)<17.&&FMath::Abs(LocalP.Y)>2.3) continue;
                if(FMath::Abs(LocalP.X)>Size0.X*.5||FMath::Abs(LocalP.Y)>Size0.Y*.5)continue;
                int I=FMath::RoundToInt(SideLen*.5+Mid0.Y/3)+X;
                int J=FMath::RoundToInt(SideLen*.5-Mid0.X/3)+Y;
                if(I>=0&&I<SideLen&&J>=0&&J<SideLen)Texels[J*SideLen+I]=(Ship||Building.Name==TEXT("fleet_station"))?FColor(202,160,103):FColor(69,76,70);
            }
        }
    }
    Chart=UTexture2D::CreateTransient(SideLen,SideLen,PF_B8G8R8A8);
    auto& Data=Chart->GetPlatformData()->Mips[0].BulkData;
    void* Ptr=Data.Lock(LOCK_READ_WRITE);
    FMemory::Memcpy(Ptr,Texels.GetData(),Texels.Num()*sizeof(FColor));
    Data.Unlock();
    Chart->SRGB=true;
    Chart->NeverStream=true;
    Chart->UpdateResource();
    Owner->Resources.Add(Chart);
}
}
