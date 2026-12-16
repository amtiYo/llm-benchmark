#include "TideWorld.h"
#include "Signage.h"
#include "Engine/Texture2D.h"
#include "Async/ParallelFor.h"

namespace Tide
{
namespace
{
// 75 cm per pixel, divided into small independent update regions. A collapsing
// structure only invalidates the regions its sections actually touch.
constexpr int RegionWidth=96,RegionCount=32,TexSize=RegionCount*RegionWidth;
constexpr double Pixel=(SeaExtent*2.)/TexSize;
constexpr double RegionSize=Pixel*RegionWidth;
enum EStamp:uint8 {Halo,Leaf,Wall,Shadow,Route,Gravel,Meeting,StopBar};
inline int BinIndex(double Pos){return FMath::Clamp(FMath::FloorToInt32((SeaExtent+Pos)/RegionSize),0,RegionCount-1);}
}

void FMatch::PrepareShades()
{
    double Started=FPlatformTime::Seconds();
    V Sun=Scene.SunDirection,Offset=Flat(-Sun)/FMath::Max(.25,Sun.Z);
    const V SunAxis=Offset.GetSafeNormal2D();
    auto& Layout=Scene.Prints;
    Layout.Reserve(96000);
    Scene.Blocks.SetNum(RegionCount*RegionCount);
    auto Stamp=[&](V P,V Axis,double Length,double Width,int32 Part,uint8 Mode,double Power,double Paving=1.)
    {
        if(Length<.015||Width<.015)return;
        double DX=FMath::Abs(Axis.X)*Length+FMath::Abs(Axis.Y)*Width+Pixel*2.15;
        double DY=FMath::Abs(Axis.X)*Width+FMath::Abs(Axis.Y)*Length+Pixel*2.15;
        int32 Index=Layout.Add({FVector2f(P.X,P.Y),FVector2f(Length,Width),FVector2f(Axis.X,Axis.Y),Part,float(Power),Mode,float(Paving)});
        for(int Y=BinIndex(P.Y-DY);Y<=BinIndex(P.Y+DY);++Y)
            for(int X=BinIndex(P.X-DX);X<=BinIndex(P.X+DX);++X)
            {
                int Key=Y*RegionCount+X;
                Scene.Blocks[Key].Add(Index);
                if(Part>=0) Parts[Part].ShadowTiles.AddUnique(Key);
            }
    };
    for(int I=0;I<Parts.Num();++I)
    {
        auto& Part=Parts[I];
        if(!Part.Active||Part.Shapes.IsEmpty())continue;
        if(Part.Kind==EPart::Tree)
        {
            auto& Box=Boxes[Part.Shapes[0]];
            if(Part.Shapes.Num()>=2&&Box.Ext.Z<1.6)
            {
                bool WetTree=Part.Slot.Key==TEXT("leaf_coastmangrove0")||Part.Slot.Key==TEXT("leaf_coastmangrove1");
                double Factor=Box.Ext.Z/(WetTree?1.10:.9),Size=Factor*(WetTree?3.75:2.59);
                V ShadowPoint=Part.Pos+(Box.Axis*(WetTree?.70:1.38)+Offset*(WetTree?3.15:3.22))*Factor;
                Stamp(Part.Pos,Box.Axis,Size*.88,Size*.94,I,Halo,.82);
                Stamp((Part.Pos+ShadowPoint)*.5,(ShadowPoint-Part.Pos).GetSafeNormal2D(),
                    V::Dist2D(Part.Pos,ShadowPoint)*.55,.38*Factor,I,Leaf,.76);
                Stamp(ShadowPoint,Box.Axis,Size*.86,Size*.82,I,Leaf,.97);
                for(int N=0;N<6;++N)
                {
                    V D=Dir(60.*N+I*33.);
                    Stamp(ShadowPoint+D*(Size*.61),D,Size*.49,Size*(WetTree?.39:.18),I,Leaf,.93);
                }
                continue;
            }
            bool Palm=Box.Ext.X/Box.Ext.Z<.155;
            bool Banyan=Part.Shapes.Num()>=2;
            double Scale=Box.Ext.Z/(Banyan?2.55:2.1);
            double Size=Scale*(Banyan?9.32:Palm?4.1:5.7);
            double H=Scale*(Banyan?11.2:Palm?9.5:8.1);
            V P=Part.Pos+Box.Axis*(Palm?2.45:.26)*Scale;
            V Q=P+Offset*H;
            Q+=Offset*FMath::Clamp(P.Z-Height(Q),-.7*H,.72*H);
            Stamp(Part.Pos,Box.Axis,Size,Size,I,Halo,.83);
            Stamp((Part.Pos+Q)*.5,(Q-Part.Pos).GetSafeNormal2D(),V::Dist2D(Part.Pos,Q)*.52,.41*Scale,I,Leaf,.76);
            if(Palm)
            {
                for(int J=0;J<9;++J)
                {
                    V D=Dir(J*40.+I*71.);
                    double Radius0=Size*(.72+.37*Hash(I*684+J*3141));
                    Stamp(Q+D*(Radius0*.46),D,Radius0*.64,.73*Scale,I,Leaf,.96);
                }
            }
            else
            {
                Stamp(Q,Box.Axis,Size*.95,Size*.92,I,Leaf,1.);
                for(int J=0;J<4;++J)
                {
                    V D=Dir(90.*J+I);
                    Stamp(Q+D*(Scale*2.7),D,Scale*3.1,Scale*2.26,I,Leaf,.922);
                }
            }
            continue;
        }
        if(Part.Kind==EPart::Rock)
        {
            auto& Box=Boxes[Part.Shapes[0]];
            V P=Part.Pos,Q=P+Offset*Box.Ext.Z;
            Stamp(P,Box.Axis,Box.Ext.X*2.19,Box.Ext.Y*1.92,I,Halo,.94);
            Stamp(Q,Box.Axis,Box.Ext.X*1.86,Box.Ext.Y*1.73,I,Leaf,.97);
            continue;
        }
        for(int Index:Part.Shapes)
        {
            auto& Box=Boxes[Index];
            V Ext=Box.Ext;
            V C0=Box.Center;
            if(Ext.SizeSquared()<.12)continue;
            double Base=FMath::Max(0.,Height(C0)),Height0=C0.Z+Ext.Z-Base;
            if(Height0<=.14)continue;
            V D=Box.Axis;
            double Low=FMath::Max(.0,Height0-Ext.Z*2.);
            if(Low<.54)
                Stamp(C0,D,Ext.X+.55,Ext.Y+.51,I,Wall,.84);
            V Move=Offset*(Height0-Low);
            if(Ext.Size2D()<.79&&Move.Size2D()>3.)
            {
                Stamp(C0+Offset*((Low+Height0)*.5),SunAxis,Move.Size2D()*.54,Ext.Size2D()+.164,I,Shadow,.86);
                continue;
            }
            int Steps=FMath::Clamp(FMath::CeilToInt32(Move.Size2D()/FMath::Max(.45,FMath::Min(Ext.X,Ext.Y))),1,17);
            for(int J=0;J<=Steps;++J)
            {
                V Q=C0+Offset*Low+Move*(double(J)/Steps);
                Stamp(Q,D,Ext.X+.117,Ext.Y+.117,I,Shadow,.93);
            }
        }
    }
    // Rasterize absolute cross-road distance and a signed coordinate for the
    // worn center stripe. The actual road surface remains part of the ground.
    for(const auto& Road:Roads)
    {
        if(Road.Points.Num()<2)continue;
        auto AtTown=[&](V P)
        {
            for(const auto& S:Sites)
                if(S.Type<8&&V::DistSquared2D(P,S.Pos)<FMath::Square(S.Size+.21))return true;
            return false;
        };
        bool Begin0=AtTown(Road.Points[0]),End0=AtTown(Road.Points.Last());
        double Along=0.,Total=0.;
        for(int I=1;I<Road.Points.Num();++I)Total+=V::Dist2D(Road.Points[I-1],Road.Points[I]);
        for(int I=1;I<Road.Points.Num();++I)
        {
            V A=Road.Points[I-1],B=Road.Points[I];
            V Mid=(A+B)*.5;
            V F=(B-A).GetSafeNormal2D();
            double Length=V::Dist2D(A,B);
            if(Mid.Z>.48)
            {
                auto& Tile=G(FMath::Clamp(FMath::RoundToInt32((Mid.X+SeaExtent)/Cell),0,Cells),FMath::Clamp(FMath::RoundToInt32((Mid.Y+SeaExtent)/Cell),0,Cells));
                double Setback=FMath::Min(Begin0?Along+Length*.5:42.,End0?Total-Along-Length*.5:42.);
                double Paving=Step(5.,17.,Setback)*Step(.97,.00,Tile.Pad);
                if(Tile.Pad<.99f&&Tile.H>.11f)
                    Stamp(Mid,F,Length*.5+.56,Road.Width*.625,-1,Route,Along+Length*.5,Paving);
            }
            Along+=Length;
        }
    }
    for(const auto& Site:Sites)
    {
        if(Site.Type==11)
        {
            Stamp(Site.Pos+Site.Axis*19.,Side(Site.Axis),23.,5.1,-1,Gravel,40.);
            for(int SideId:{-1,1})
                Stamp(Site.Pos-Site.Axis*26.+Side(Site.Axis)*(13.84*SideId),Site.Axis,12.,1.47,-1,Gravel,18.);
        }
        if(Site.Type>=8)continue;
        bool Busy=Site.Type==5||Site.Type==1||Site.Type==7;
        V Mid=Site.Pos-(Site.Port?Site.Axis*(.08*Site.Size):V::ZeroVector);
        bool Paved=Busy||Site.Type==4||Site.Type==0||Site.Type==6;
        Stamp(Mid,Site.Axis,Site.Size*(Site.Port?.983:1.063),Paved?6.79:5.71,-1,Paved?Route:Gravel,105.);
        if(Busy)
        {
            for(int I:{-1,1})
                Stamp(Site.Pos+Site.Axis*(I*Site.Size*.73),Side(Site.Axis),Site.Size*.44,4.,-1,Gravel,40.);
        }
    }
    // Only the union of the roads is paved at a crossing. Remove internal
    // stripes here and soften the returns into the turn on each corner.
    for(const auto& J:Street::Junctions(*this))
    {
        // A negative width denotes a spur that stops at the junction.
        V F=J.Direction[0]*(J.Arm[0]<0?-1.:1.);
        V G=J.Direction[1]*(J.Arm[1]<0?-1.:1.);
        double A=FMath::DegreesToRadians(AngleTo(G)-AngleTo(F));
        Stamp(J.P,F,14.,14.,-1,Meeting,J.Width[0]*(J.Arm[0]?-.625:.625),J.Width[1]*(J.Arm[1]?-.625:.625));
        Layout.Last().Turn=A;
    }
    // Adjacent exits can share a sign, but every branch needs a gap in the
    // paint. Cut stamps after rendering all the road ribbons and returns.
    for(const auto& J:Street::Junctions(*this,true))
        Stamp(J.P,J.Direction[0],10.,10.,-1,StopBar,10.);
    for(const auto& Road:Roads)if(!Road.Points.IsEmpty())
        for(const V& P:{Road.Points[0],Road.Points.Last()})
            Stamp(P,V::ForwardVector,7.,7.,-1,StopBar,7.);
    Scene.Density=UTexture2D::CreateTransient(TexSize,TexSize,PF_B8G8R8A8);
    auto* Img=Scene.Density;
    Img->SRGB=false;Img->NeverStream=true;
    Img->Filter=TF_Bilinear;
    Img->AddressX=TA_Clamp;Img->AddressY=TA_Clamp;
    Img->CompressionSettings=TC_Masks;
    Owner->Resources.Add(Img);
    auto& Data=Img->GetPlatformData()->Mips[0].BulkData;
    auto* Base=static_cast<FColor*>(Data.Lock(LOCK_READ_WRITE));
    ParallelFor(Scene.Blocks.Num(),[&](int Key)
    {
        int Row=RegionWidth*(Key/RegionCount),Col=RegionWidth*(Key%RegionCount);
        Repaint(Key,Base+Row*TexSize+Col,TexSize);
    });
    Data.Unlock();
    Img->UpdateResource();
    Scene.Land->SetTextureParameterValue(TEXT("DensityMap"),Img);
    Scene.Ocean->SetTextureParameterValue(TEXT("DensityMap"),Img);
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE ground %.3fs  /  %d prints"),FPlatformTime::Seconds()-Started,Layout.Num());
}
void FMatch::Repaint(int32 Block,FColor* Pixels,int32 Row)
{
    const float X0=float((Block%RegionCount)*RegionSize-SeaExtent+Pixel*.5);
    const float Y0=float((Block/RegionCount)*RegionSize-SeaExtent+Pixel*.5);
    for(int J=0;J<RegionWidth;++J)FMemory::Memzero(Pixels+J*Row,RegionWidth*sizeof(FColor));
    for(int Id:Scene.Blocks[Block])
    {
        const FPrint& A=Scene.Prints[Id];
        if(A.Part>=0&&!Parts[A.Part].Active)continue;
        float Cx=A.P.X-X0,Cy=A.P.Y-Y0;
        float Ax=A.Axis.X,Ay=A.Axis.Y,Dx=A.Ext.X,Dy=A.Ext.Y;
        float Cos=1.f,Sin=0.f;
        if(A.Type==Meeting)
        {
            FMath::SinCos(&Sin,&Cos,A.Turn);
        }
        float Padding=A.Type==Route||A.Type==Gravel?1.49f:.65f;
        float Length=FMath::Abs(Ax)*Dx+FMath::Abs(Ay)*Dy+Padding;
        float Width=FMath::Abs(Ay)*Dx+FMath::Abs(Ax)*Dy+Padding;
        int X1=FMath::Max(0,FMath::FloorToInt32((Cx-Length)/Pixel));
        int X2=FMath::Min(RegionWidth-1,FMath::CeilToInt32((Cx+Length)/Pixel));
        int Y1=FMath::Max(0,FMath::FloorToInt32((Cy-Width)/Pixel));
        int Y2=FMath::Min(RegionWidth-1,FMath::CeilToInt32((Cy+Width)/Pixel));
        for(int J=Y1;J<=Y2;++J)
        {
            for(int I=X1;I<=X2;++I)
            {
                float X=I*float(Pixel)-Cx,Y=J*float(Pixel)-Cy;
                float U=X*Ax+Y*Ay,V0=Y*Ax-X*Ay;
                auto& Pixel0=Pixels[J*Row+I];
                if(A.Type==StopBar)
                {
                    if(X*X+Y*Y<=A.Value*A.Value&&Pixel0.A>136)Pixel0.A=136;
                    continue;
                }
                if(A.Type==Meeting)
                {
                    float D=FMath::Sqrt(U*U+V0*V0);
                    if(D>13.f)continue;
                    float Strength=Step(13.,6.61,D);
                    float X1a=V0*Cos-U*Sin;
                    float End0=A.Value<0.f?FMath::Min(U,.0f):.0f;
                    float End1=A.Paved<0.f?FMath::Min(U*Cos+V0*Sin,.0f):.0f;
                    float One=FMath::Sqrt(V0*V0+End0*End0)/FMath::Abs(A.Value);
                    float Two=FMath::Sqrt(X1a*X1a+End1*End1)/FMath::Abs(A.Paved);
                    float Difference=FMath::Max(.0f,1.f-FMath::Abs(One-Two)/.76f);
                    float UnionEdge=FMath::Max(.0f,FMath::Min(One,Two)-Difference*Difference*.19f);
                    if(UnionEdge>1.17f)continue;
                    float Old=Pixel0.A>0?FMath::Abs(Pixel0.B/127.5f-1.f):1.f;
                    float Amount=FMath::Clamp(UnionEdge,.0f,1.f);
                    float Radius0=FMath::Lerp(Old,Amount,Strength);
                    float Sign0=Pixel0.B<128&&Radius0<.397f?-1.f:1.f;
                    Pixel0.B=FMath::RoundToInt32((1.f+Sign0*Radius0)*127.5f);
                    Pixel0.A=FMath::RoundToInt32(FMath::Lerp(float(Pixel0.A),136.f,Strength));
                    if(D<12.15f&&Pixel0.A>136)Pixel0.A=136;
                    continue;
                }
                if(A.Type==Route||A.Type==Gravel)
                {
                    if(FMath::Abs(U)>Dx||FMath::Abs(V0)>Dy)
                    {
                        if(!Pixel0.A&&FMath::Abs(U)<Dx+1.1f&&FMath::Abs(V0)<Dy+1.1f)
                            Pixel0.B=255;
                        continue;
                    }
                    float Fraction=V0/Dy;
                    float Edge=FMath::Abs(Fraction);
                    float Fade=Dx>5.?float(Step(0.,8.,Dx-FMath::Abs(U))):1.f;
                    float Paving=A.Type==Route?Fade*A.Paved:0.f;
                    float Inner=.32f*float(Step(.0,.54,Fade))+.214f*Paving;
                    if(Pixel0.A>0&&FMath::Abs(Pixel0.B/127.5f-1.f)<Edge)continue;
                    // Keep the sign at the centre for a sub-pixel stripe. Use
                    // a single sign at all outer edges so joining opposing
                    // spline directions cannot interpolate through zero there.
                    if(Paving>.94f&&Edge<.22f&&FMath::Fmod(A.Value+U+18.f,8.f)>4.85f)
                        Inner+=.419f*Step(.218f,.146f,Edge);
                    Pixel0.B=FMath::RoundToInt32((1.f+(Edge<.397f?Fraction:Edge))*127.5f);
                    Pixel0.A=int(255.f*Inner);
                    continue;
                }
                float Weight;
                if(A.Type==Halo||A.Type==Leaf)
                {
                    float Q=1.f-U*U/(Dx*Dx)-V0*V0/(Dy*Dy);
                    Weight=FMath::Clamp(Q*(A.Type==Leaf?2.23f:1.04f),0.f,1.f);
                }
                else Weight=FMath::Clamp(.57f+FMath::Min(Dx-FMath::Abs(U),Dy-FMath::Abs(V0)),0.f,1.f);
                uint8 Amount=uint8(Weight*A.Value*255.f);
                auto& Channel=A.Type==Halo||A.Type==Wall?Pixel0.R:Pixel0.G;
                Channel=FMath::Max(Channel,Amount);
            }
        }
    }
}
void FMatch::RefreshShades()
{
    if(!Scene.Density||Scene.Changed.IsEmpty())return;
    int Limit=4;
    for(auto It=Scene.Changed.CreateIterator();It&&Limit>0;++It,--Limit)
    {
        int Key=*It;
        auto* Patch=new FColor[RegionWidth*RegionWidth];
        Repaint(Key,Patch,RegionWidth);
        auto* AreaToRefresh=new FUpdateTextureRegion2D((Key%RegionCount)*RegionWidth,(Key/RegionCount)*RegionWidth,0,0,RegionWidth,RegionWidth);
        auto Cleanup=[](uint8* Ptr,const FUpdateTextureRegion2D* Area)
        {
            delete[] reinterpret_cast<FColor*>(Ptr);
            delete Area;
        };
        Scene.Density->UpdateTextureRegions(0,1,AreaToRefresh,RegionWidth*4,4,reinterpret_cast<uint8*>(Patch),Cleanup);
        It.RemoveCurrent();
    }
}
}
