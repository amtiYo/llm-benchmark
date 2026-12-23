#include "Raid.h"

bool FBarrier::Intersect(FVector A,FVector D,double Radius,double& Time,FVector& N) const
{
    A=Local(A);
    D=Unrotate(D);
    A.Z-=A.X*RampZ;
    D.Z-=D.X*RampZ;
    const FVector R=Half+FVector(Radius,Radius,Radius*(RampZ!=0.f?1.18:1.));
    double In=0, Out=Time;
    int32 Axis=-1;
    double Side=1;
    for(int32 I=0;I<3;++I)
    {
        if(FMath::Abs(D[I])<1.e-7)
        {
            if(FMath::Abs(A[I])>R[I]) return false;
            continue;
        }
        double Sign=D[I]>0?-1.:1.;
        double Start=(Sign*R[I]-A[I])/D[I];
        double End=(-Sign*R[I]-A[I])/D[I];
        if(Start>In){ In=Start; Axis=I; Side=Sign; }
        Out=FMath::Min(End,Out);
        if(Out<In) return false;
    }
    if(In>=Time || Out<=0) return false;
    Time=In;
    N=FVector::ZeroVector;
    if(Axis<0) N=-D.GetSafeNormal();
    else N[Axis]=Side;
    if(Axis==2 && RampZ!=0.f)
    {
        N.X=-RampZ*Side;
        N.Normalize();
    }
    N=Rotate(N);
    return true;
}

void FStageSet::Gather(const FVector& Pos,float Radius,TArray<int32>& Out) const
{
    Out.Reset();
    Nearby(Pos,Radius,[&](int32 Id,const FBarrier& Shape)
    {
        FVector Local=Shape.Local(Pos);
        Local.Z-=Local.X*Shape.RampZ;
        FVector Distance=(Local.GetAbs()-Shape.Half).ComponentMax(FVector::ZeroVector);
        if(Distance.SizeSquared()<Radius*Radius) Out.AddUnique(Shape.Piece);
    });
}

namespace
{
// Walk the broad phase in order. Swept spheres include the neighbouring row
// at a grid crossing, so a thin upright post stays solid at driving speed.
template<class Callback>
bool Traverse(const FStageSet& Set,const FVector& A,const FVector& D,float Radius,double& Until,Callback Test)
{
    int32 X=Set.Cell(A.X),Y=Set.Cell(A.Y);
    int32 StepX=D.X>=0?1:-1, StepY=D.Y>=0?1:-1;
    const double CX=(X+(StepX>0?1:0))*Set.Width-Set.Half;
    const double CY=(Y+(StepY>0?1:0))*Set.Width-Set.Half;
    const double DX=FMath::Abs(D.X)>1.e-6?Set.Width/FMath::Abs(D.X):1.e18;
    const double DY=FMath::Abs(D.Y)>1.e-6?Set.Width/FMath::Abs(D.Y):1.e18;
    double TX=DX>1.e16?1.e18:(CX-A.X)/D.X;
    double TY=DY>1.e16?1.e18:(CY-A.Y)/D.Y;
    double Entry=0;
    for(int32 K=0;K<Set.Bins*2+2;++K)
    {
        // Only visit adjacent cells when the swept radius actually
        // crosses their edge. Small rounds usually touch one bin.
        int LX=X,HX=X,LY=Y,HY=Y;
        const double Exit=FMath::Min3(TX,TY,Until);
        if(Radius>0)
        {
            const double X1=A.X+D.X*Entry,X2=A.X+D.X*Exit;
            const double Y1=A.Y+D.Y*Entry,Y2=A.Y+D.Y*Exit;
            LX=Set.Cell(FMath::Min(X1,X2)-Radius);
            HX=Set.Cell(FMath::Max(X1,X2)+Radius);
            LY=Set.Cell(FMath::Min(Y1,Y2)-Radius);
            HY=Set.Cell(FMath::Max(Y1,Y2)+Radius);
        }
        Entry=Exit;
        for(int32 V=LY;V<=HY;++V)
        for(int32 U=LX;U<=HX;++U)
        for(int32 Id:Set.Hash[Set.GridId(U,V)])
        {
            const FBarrier& B=Set.Barriers[Id];
            const FPiece& P=Set.Pieces[B.Piece];
            if(!P.Broken && P.Type!=EStuff::Shrub && Test(Id,B,P)) return true;
        }
        if(FMath::Min(TX,TY)>Until) break;
        if(TX<TY){ TX+=DX; X+=StepX; } else { TY+=DY; Y+=StepY; }
        if(X<0||Y<0||X>=Set.Bins||Y>=Set.Bins) break;
    }
    return false;
}
}

bool FStageSet::Sweep(const FVector& A,const FVector& B,FSurfaceHit& Hit,float Radius,int32 Ignore) const
{
    const FIsland& I=Raid->Island;
    const FVector D=B-A;
    double Limit=Hit.Fraction;
    bool Found=false;
    Traverse(*this,A,D,Radius,Limit,[&](int32 Id,const FBarrier& Shape,const FPiece& P)
    {
        if(Shape.Piece==Ignore) return false;
        FVector N;
        if(Shape.Intersect(A,D,Radius,Limit,N))
        {
            Found=true;
            Hit.Normal=N;
            Hit.Volume=Id;
            Hit.Piece=Shape.Piece;
            Hit.Type=P.Type;
        }
        return false;
    });
    if(FMath::Min(A.Z,B.Z)-Radius<19100)
    {
        const int32 Steps=FMath::Max(1,FMath::CeilToInt(D.Size2D()*Limit/64.));
        const double Step=Limit/Steps;
        for(int32 K=0;K<=Steps;++K)
        {
            double T=K*Step;
            const FVector Q=A+D*T;
            if(Q.Z-Radius>I.Ground(Q)) continue;
            double Lo=FMath::Max(0.,T-Step),Hi=T;
            for(int32 J=0;J<8;++J)
            {
                double M=(Lo+Hi)*.5;
                const FVector Test=A+D*M;
                if(Test.Z-Radius>I.Ground(Test)) Lo=M;
                else Hi=M;
            }
            Found=true;
            Limit=Hi;
            Hit.Piece=Hit.Volume=-1;
            FVector P=A+D*Limit;
            Hit.Normal=I.Normal(P);
            const auto& CellData=I.Sample(P);
            Hit.Type=(CellData.Road<355 && CellData.Burn<94)?EStuff::Pavement:(CellData.Rock>165?EStuff::Rock:EStuff::Soil);
            break;
        }
    }
    if(Found)
    {
        Hit.Fraction=Limit;
        Hit.Point=A+D*Limit;
    }
    return Found;
}

bool FStageSet::Sight(const FVector& A,const FVector& B,int32 Ignore) const
{
    if(!Raid->Island.ClearTerrain(A,B)) return false;
    const FVector D=B-A;
    double End=.99997;
    return !Traverse(*this,A,D,0,End,[&](int32 Id,const FBarrier& Shape,const FPiece& P)
    {
        if(Shape.Piece==Ignore || P.Type==EStuff::Glass) return false;
        FVector Normal;
        return Shape.Intersect(A,D,0,End,Normal);
    });
}

double FStageSet::Floor(const FVector& P,float Radius,float Ceiling,int32* Part) const
{
    double Z=Raid->Island.Ground(P);
    int32 Found=-1;
    Nearby(P,Radius,[&](int32 Id,const FBarrier& S)
    {
        if(Pieces[S.Piece].Type==EStuff::Shrub) return;
        FVector Q=S.Local(P);
        double H=S.High(Q.X);
        if(H<=Z || H>Ceiling) return;
        double X=FMath::Max(0.,FMath::Abs(Q.X)-S.Half.X),Y=FMath::Max(0.,FMath::Abs(Q.Y)-S.Half.Y);
        if(X*X+Y*Y<=Radius*Radius)
        {
            Z=H;
            Found=S.Piece;
        }
    });
    if(Part) *Part=Found;
    return Z;
}

bool FStageSet::Room(const FVector& P,float Radius,float Height,int32 Ignore) const
{
    bool Clear=true;
    Nearby(P,Radius,[&](int32 Id,const FBarrier& S)
    {
        if(!Clear || S.Piece==Ignore || Pieces[S.Piece].Type==EStuff::Shrub) return;
        FVector Q=S.Local(P);
        if(P.Z>=S.High(Q.X)-.25 || P.Z+Height<=S.Low(Q.X)+.25) return;
        double X=FMath::Max(0.,FMath::Abs(Q.X)-S.Half.X),Y=FMath::Max(0.,FMath::Abs(Q.Y)-S.Half.Y);
        if(X*X+Y*Y<Radius*Radius) Clear=false;
    });
    return Clear;
}

bool FStageSet::Resolve(FVector& P,float Radius,float Height,float Step,FVector* Impulse,int32* Part) const
{
    FVector Start=P;
    int32 Found=-1;
    for(int32 Pass=0;Pass<3;++Pass)
    {
        bool Moved=false;
        Nearby(P,Radius,[&](int32 Id,const FBarrier& S)
        {
            if(Pieces[S.Piece].Type==EStuff::Shrub) return;
            FVector Q=S.Local(P);
            if(P.Z+Step>=S.High(Q.X)-.25 || P.Z+Height<=S.Low(Q.X)+.25) return;
            FVector Overlap(Q.X-FMath::Clamp(Q.X,-S.Half.X,S.Half.X),Q.Y-FMath::Clamp(Q.Y,-S.Half.Y,S.Half.Y),0);
            const double R2=Overlap.SizeSquared();
            if(R2>=Radius*Radius) return;
            if(R2<.00001)
            {
                double DX=S.Half.X-FMath::Abs(Q.X),DY=S.Half.Y-FMath::Abs(Q.Y);
                if(DX<DY) Overlap.X=(Q.X>0?1.:-1.)*(DX+Radius+.01);
                else Overlap.Y=(Q.Y>0?1.:-1.)*(DY+Radius+.01);
            }
            else Overlap*=(Radius+.01)/FMath::Sqrt(R2)-1.;
            P+=S.Rotate(Overlap);
            Found=S.Piece;
            Moved=true;
        });
        if(!Moved) break;
    }
    if(Impulse) *Impulse=P-Start;
    if(Part) *Part=Found;
    return Found!=-1;
}
