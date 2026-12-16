#include "TideWorld.h"

namespace Tide
{
namespace
{
inline int Bin(double Value){return FMath::Clamp(FMath::FloorToInt((Value+SeaExtent)/Bucket),0,Buckets-1);}
inline bool Slab(V P,V D,V Half,double& Max,V& Normal)
{
    double Near=0.,Far=Max;
    int SideId=-1;
    double Sign=1.;
    for(int A=0;A<3;++A)
    {
        if(FMath::Abs(D[A])<1.e-7)
        {
            if(FMath::Abs(P[A])>Half[A])return false;
            continue;
        }
        double Mul=1./D[A],Lo=(-P[A]-Half[A])*Mul,Hi=(-P[A]+Half[A])*Mul;
        if(Lo>Hi)Swap(Lo,Hi);
        if(Lo>Near){Near=Lo;SideId=A;Sign=D[A]>0?-1.:1.;}
        Far=FMath::Min(Hi,Far);
        if(Far<Near)return false;
    }
    if(Far<.0005||Near>Max)return false;
    Normal=V::ZeroVector;
    if(SideId!=-1)Normal[SideId]=Sign;
    else Normal=-D.GetSafeNormal();
    Max=Near;
    return true;
}
inline bool Overlaps(V P,V B,double Radius)
{
    double DX=FMath::Max(0.,FMath::Abs(P.X)-B.X);
    double DY=FMath::Max(0.,FMath::Abs(P.Y)-B.Y);
    return DX*DX+DY*DY<=Radius*Radius;
}
}

int32 FMatch::AddShape(FBoxShape Box,int32 Part)
{
    Box.Part=Part;
    int32 Id=Boxes.Add(Box);
    Parts[Part].Shapes.Add(Id);
    double DX=FMath::Abs(Box.Axis.X)*Box.Ext.X+FMath::Abs(Box.Axis.Y)*Box.Ext.Y;
    double DY=FMath::Abs(Box.Axis.Y)*Box.Ext.X+FMath::Abs(Box.Axis.X)*Box.Ext.Y;
    for(int Y=Bin(Box.Center.Y-DY);Y<=Bin(Box.Center.Y+DY);++Y)
        for(int X=Bin(Box.Center.X-DX);X<=Bin(Box.Center.X+DX);++X)
            Spatial[Y*Buckets+X].Add(Id);
    return Id;
}

// Update a moving oriented shape without rebuilding any static portions
// of the island grid. Most frames cross no cell boundary at all.
void FMatch::MoveShape(int32 Id,V CenterP,V Axis)
{
    struct FSpan
    {
        int X0,X1,Y0,Y1;
        FSpan(V Mid,V F,V Extent)
        {
            double Rx=FMath::Abs(F.X)*Extent.X+FMath::Abs(F.Y)*Extent.Y;
            double Ry=FMath::Abs(F.Y)*Extent.X+FMath::Abs(F.X)*Extent.Y;
            X0=Bin(Mid.X-Rx);X1=Bin(Mid.X+Rx);Y0=Bin(Mid.Y-Ry);Y1=Bin(Mid.Y+Ry);
        }
        bool Includes(int X,int Y)const{return X>=X0&&X<=X1&&Y>=Y0&&Y<=Y1;}
    };
    FBoxShape& B=Boxes[Id];
    FSpan Old(B.Center,B.Axis,B.Ext);
    FSpan Next(CenterP,Axis,B.Ext);
    B.Center=CenterP;B.Axis=Axis;
    if(Old.X0==Next.X0&&Old.X1==Next.X1&&Old.Y0==Next.Y0&&Old.Y1==Next.Y1)return;
    for(int Y=Old.Y0;Y<=Old.Y1;++Y)for(int X=Old.X0;X<=Old.X1;++X)
        if(!Next.Includes(X,Y))Spatial[Y*Buckets+X].RemoveSingleSwap(Id,EAllowShrinking::No);
    for(int Y=Next.Y0;Y<=Next.Y1;++Y)for(int X=Next.X0;X<=Next.X1;++X)
        if(!Old.Includes(X,Y))Spatial[Y*Buckets+X].Add(Id);
}

void FMatch::Collect(V P,double Reach,TArray<int32>& Out)const
{
    Out.Reset();
    for(int Y=Bin(P.Y-Reach);Y<=Bin(P.Y+Reach);++Y)
        for(int X=Bin(P.X-Reach);X<=Bin(P.X+Reach);++X)
            for(int32 I:Spatial[Y*Buckets+X])
            {
                const auto& Box=Boxes[I];
                if(!Parts[Box.Part].Active)continue;
                if(Overlaps(Local(P-Box.Center,Box.Axis),Box.Ext,Reach))Out.AddUnique(I);
            }
}

double FMatch::Floor(V P,double Limit,double Rad)const
{
    double Value=Height(P);
    for(int Y=Bin(P.Y-Rad);Y<=Bin(P.Y+Rad);++Y)for(int X=Bin(P.X-Rad);X<=Bin(P.X+Rad);++X)
        for(int32 Id:Spatial[Y*Buckets+X])
        {
            const auto& Box=Boxes[Id];
            double Top=Box.Center.Z+Box.Ext.Z;
            if(Top<=Value||Top>Limit||!Parts[Box.Part].Active)continue;
            if(Overlaps(Local(P-Box.Center,Box.Axis),Box.Ext,Rad))Value=Top;
        }
    return Value;
}

double FMatch::Overhead(V P,double Rad)const
{
    double Bottom=1.e7;
    // Test the whole capsule under the overhang. A centre-line ray can miss
    // the lip when the player's shoulder is already beneath it.
    for(int Y=Bin(P.Y-Rad);Y<=Bin(P.Y+Rad);++Y)for(int X=Bin(P.X-Rad);X<=Bin(P.X+Rad);++X)
        for(int32 Id:Spatial[Y*Buckets+X])
        {
            const auto& Box=Boxes[Id];
            double Z0=Box.Center.Z-Box.Ext.Z;
            if(Z0>=Bottom||Z0<P.Z+.52||!Parts[Box.Part].Active)continue;
            if(Overlaps(Local(P-Box.Center,Box.Axis),Box.Ext,Rad))Bottom=Z0;
        }
    return Bottom;
}

// A compound rock can have intersecting core and tip boxes. Walking is a
// sequence of small horizontal sweeps, but an overhead collision or a newly
// fallen wall can also start a frame already inside several volumes. Find the
// nearest unobstructed face of their union, without bouncing between boxes.
static bool FreeFromOverlap(const FMatch& M,V& Point,double Rad,double Tall,double StepH,int32 Ignore)
{
    TArray<int32> Near;
    M.Collect(Point,Rad,Near);
    auto Blocks=[&](const FBoxShape& B)
    {
        return B.Part!=Ignore&&B.Center.Z+B.Ext.Z>=Point.Z+StepH+.003&&B.Center.Z-B.Ext.Z<=Point.Z+Tall-.01;
    };
    bool Within=false;
    for(int I:Near)
    {
        const auto& Box=M.Boxes[I];
        if(Blocks(Box)&&Overlaps(Local(Point-Box.Center,Box.Axis),Box.Ext,Rad-.005))
        {Within=true;break;}
    }
    if(!Within)return false;
    M.Collect(Point,15.+Rad,Near);
    V Best=Point;
    double Measure=1.e7;
    // Test the faces of the obstacles we touch. When two cross, also test
    // projections to the next face. Unrelated geometry is always respected.
    auto Candidate=[&](V Q)
    {
        double Cost=V::DistSquared2D(Q,Point);
        if(Cost>=Measure||Cost>14.*14.)return;
        double Up=M.Height(Q)-Point.Z;
        if(Up>.45)Cost+=Up*Up*2.+3.;
        if(Cost>=Measure)return;
        for(int I:Near)
        {
            const auto& B=M.Boxes[I];
            if(Blocks(B)&&Overlaps(Local(Q-B.Center,B.Axis),B.Ext,Rad))return;
        }
        Best=Q;Measure=Cost;
    };
    for(int I:Near)
    {
        const auto& Box=M.Boxes[I];
        if(!Blocks(Box))continue;
        V LocalP=Local(Point-Box.Center,Box.Axis);
        if(!Overlaps(LocalP,Box.Ext,Rad+.1))continue;
        for(int Side0:{-1,1})
        {
            Candidate(Point+Box.Axis*(Side0*(Box.Ext.X+Rad+.004)-LocalP.X));
            Candidate(Point+Side(Box.Axis)*(Side0*(Box.Ext.Y+Rad+.004)-LocalP.Y));
        }
    }
    if(Measure>1.e6)
    {
        for(int J=0;J<16;++J)
        {
            V D=Dir(22.5*J);
            for(double R0=.19;R0<9.3&&R0*R0<Measure;R0*=1.32)Candidate(Point+D*R0);
        }
    }
    if(Measure>1.e6)return false;
    Point=Best;
    return true;
}

bool FMatch::Sweep(V& P,V Move,double Rad,double Tall,double StepHeight,int32 Ignore)const
{
    bool Touched=false;
    V Intended=Flat(Move);
    int Count=FMath::Clamp(FMath::CeilToInt(Intended.Size2D()/FMath::Max(.16,Rad*.54)),1,16);
    for(int It=0;It<Count;++It)
    {
        V Want=P+Intended/Count;
        bool Deep=false;
        V Contact=V::ZeroVector;
        int Yi=Bin(Want.Y-Rad),Yf=Bin(Want.Y+Rad);
        int Xi=Bin(Want.X-Rad),Xf=Bin(Want.X+Rad);
        for(int Y=Yi;Y<=Yf;++Y)for(int X=Xi;X<=Xf;++X)
            for(int32 Id:Spatial[Y*Buckets+X])
            {
                const FBoxShape& Box=Boxes[Id];
                if(Box.Part==Ignore||!Parts[Box.Part].Active)continue;
                if(Box.Center.Z+Box.Ext.Z<P.Z+StepHeight+.003||Box.Center.Z-Box.Ext.Z>P.Z+Tall-.01)continue;
                V Q=Local(Want-Box.Center,Box.Axis);
                if(FMath::Abs(Q.X)>=Box.Ext.X+Rad||FMath::Abs(Q.Y)>=Box.Ext.Y+Rad)continue;
                V Closest(FMath::Clamp(Q.X,-Box.Ext.X,Box.Ext.X),FMath::Clamp(Q.Y,-Box.Ext.Y,Box.Ext.Y),Q.Z);
                V Normal2=Q-Closest;
                double Dist=Normal2.Size2D();
                if(Dist>=Rad)continue;
                if(Dist<.000001)
                {
                    Deep=true;
                    const double AX=Box.Ext.X-FMath::Abs(Q.X),AY=Box.Ext.Y-FMath::Abs(Q.Y);
                    if(AX<AY){Normal2=V(Q.X>=0?1:-1,0,0);Dist=-AX;}
                    else{Normal2=V(0,Q.Y>=0?1:-1,0);Dist=-AY;}
                }
                else Normal2/=Dist;
                V Face=Rot(Normal2,Box.Axis);
                // Opposing shallow contacts can also wedge a capsule. This
                // happens at windows and inside the rings of fallen airframes.
                if((Contact|Face)<-.06)Deep=true;
                Contact=Face;
                Want+=Face*(Rad-Dist+.001);
                Touched=true;
            }
        if(Deep)FreeFromOverlap(*this,Want,Rad,Tall,StepHeight,Ignore);
        Want.X=FMath::Clamp(Want.X,-SeaExtent+3,SeaExtent-3);
        Want.Y=FMath::Clamp(Want.Y,-SeaExtent+3,SeaExtent-3);
        P=Want;
    }
    return Touched;
}

FTrace FMatch::Cast(V From,V D,double Max,int32 Ignore,bool Targets,bool Water,uint64 AlreadyHit,double Margin)const
{
    FTrace Hit;Hit.D=Max;
    if(D.IsNearlyZero()){Hit.Point=From;return Hit;}
    D.Normalize();
    V N;
    if(Targets)
    {
        for(int32 i=0;i<Agents.Num();++i)
        {
            const FPilot& Person=Agents[i];
            if(i==Ignore||(AlreadyHit&(uint64(1)<<i))||!Person.Alive()||Person.State==EState::Flight||Person.Vehicle!=-1)continue;
            V Base=Person.P;
            const double HeightNow=Person.Eye+.19;
            V To=Base+Z(HeightNow*.52)-From;
            double Along=To|D;
            if(Along< -1.||Along>Hit.D+1.5|| (To-D*Along).SizeSquared()>2.2)continue;
            for(int32 J=0;J<4;++J)
            {
                double Size=(J==3?.237:J==0?.305:.37)+Margin;
                V Q=Base+Z(HeightNow*(.17+.24*J));
                V Diff=Q-From;
                double Ax=Diff|D;
                double Near=Size*Size-Diff.SizeSquared()+Ax*Ax;
                if(Near<0)continue;
                double B=Ax-FMath::Sqrt(Near);
                if(B<=0||B>=Hit.D)continue;
                Hit.D=B;Hit.Actor=i;Hit.Normal=(From+D*B-Q).GetSafeNormal();Hit.Hit=true;
            }
        }
        for(int32 I=0;I<Rides.Num();++I)
        {
            const auto& Unit=Rides[I];
            if(!Unit.Active||(Ignore>=0&&Unit.Driver==Ignore))continue;
            V Axis=Dir(Unit.Yaw);
            V Ext=Unit.Kind==EVehicle::Ray?V(2.54,1.54,.91):Unit.Kind==EVehicle::Bike?V(1.13,.436,Unit.Driver<0?.65:.93):Unit.Kind==EVehicle::Jet?V(3.42,1.66,1.35):Unit.Kind==EVehicle::Boat?V(3.37,1.35,1.08):V(2.29,1.01,.92);
            V Body=Unit.P+Z(Ext.Z-(Unit.Kind==EVehicle::Boat?.51:.0));
            if(Slab(Local(From-Body,Axis),Local(D,Axis),Ext,Hit.D,N))
            {
                Hit.Hit=true; Hit.Actor=-1;Hit.Hull=I; Hit.Normal=Rot(N,Axis);
            }
        }
    }
    int BX=Bin(From.X),BY=Bin(From.Y),SX=D.X>=0.?1:-1,SY=D.Y>=0.?1:-1;
    const double DX=FMath::Abs(D.X)>.0000001?FMath::Abs(Bucket/D.X):1.e9;
    const double DY=FMath::Abs(D.Y)>.0000001?FMath::Abs(Bucket/D.Y):1.e9;
    double TX=DX*FMath::Abs(((BX+(SX>0))*Bucket-SeaExtent-From.X)/Bucket);
    double TY=DY*FMath::Abs(((BY+(SY>0))*Bucket-SeaExtent-From.Y)/Bucket);
    for(int32 Walked=0;Walked<Buckets*2&&uint32(BX)<Buckets&&uint32(BY)<Buckets;++Walked)
    {
        for(int32 Id:Spatial[BY*Buckets+BX])
        {
            const auto& Shape=Boxes[Id];
            if(!Parts[Shape.Part].Active)continue;
            if(Slab(Local(From-Shape.Center,Shape.Axis),Local(D,Shape.Axis),Shape.Ext,Hit.D,N))
            {
                Hit.Hit=true; Hit.Actor=Hit.Hull=-1;
                Hit.Shape=Id; Hit.Normal=Rot(N,Shape.Axis);
            }
        }
        if(FMath::Min(TX,TY)>Hit.D)break;
        if(TX<TY){TX+=DX;BX+=SX;}else{TY+=DY;BY+=SY;}
    }
    // March over the same triangular height field the player stands on. Narrow
    // the first sign change, including the water surface for visual impacts.
    double Last=0,Dist=.02;
    while(Dist<=Hit.D+.0001)
    {
        V Q=From+D*Dist;
        double H=Height(Q);if(Water)H=FMath::Max(H,0.);
        double Clearance=Q.Z-H;
        if(Clearance<=0.)
        {
            double Upper=Dist;
            for(int Iter=0;Iter<8;++Iter)
            {
                double Mid=(Upper+Last)*.5;
                V P=From+D*Mid;
                double GZ=Height(P);
                if(P.Z<=GZ||(Water&&P.Z<=0)) Upper=Mid;
                else Last=Mid;
            }
            Hit.D=Upper;
            Hit.Hit=true; Hit.Actor=Hit.Hull=Hit.Shape=-1;
            Hit.Water=Water&&Height(From+D*Upper)<0;
            Hit.Normal=Hit.Water?V::UpVector:Normal(From+D*Upper);
            break;
        }
        if(Dist>=Hit.D)break;
        Last=Dist;
        Dist=FMath::Min(Hit.D,Dist+FMath::Clamp(Clearance*.4,.65,9.5));
    }
    Hit.Point=From+D*Hit.D;
    return Hit;
}

bool FMatch::Clear(V A,V B)const
{
    return !Cast(A,B-A,FMath::Max(.01,V::Distance(A,B)-.08),-2,false).Hit;
}
}
