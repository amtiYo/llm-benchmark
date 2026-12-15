#include "Match.h"

bool FMatch::Blocked(FVector P,double Rad,double H,int* Piece)const
{
    for(int y=Cell(P.Y-Rad);y<=Cell(P.Y+Rad);y++)for(int x=Cell(P.X-Rad);x<=Cell(P.X+Rad);x++)
    for(int i:Spatial[x+y*Blocks].Pieces){
        const auto& W=Walls[i];const auto& B=W.Box;
        if(W.Life<=0 || B.Max.Z<=P.Z+40 || B.Min.Z>=P.Z+H || W.Floor)continue;
        if(P.X+Rad>B.Min.X&&P.X-Rad<B.Max.X&&P.Y+Rad>B.Min.Y&&P.Y-Rad<B.Max.Y){
            if(Piece)*Piece=i;
            return true;
        }
    }
    return false;
}

double FMatch::SurfaceZ(FVector P,double Top)const
{
    double Z=Base(P);
    for(int i:Spatial[Cell(P.X)+Cell(P.Y)*Blocks].Pieces){
        const auto& W=Walls[i];const auto& B=W.Box;
        if(W.Life>0 && B.Max.Z>Z && B.Max.Z<=Top && B.IsInsideOrOnXY(P))Z=B.Max.Z;
    }
    return Z;
}

static double BoxCast(FVector O,FVector InvD,const FBox& Box,double Len)
{
    FVector A=(Box.Min-O)*InvD,B=(Box.Max-O)*InvD;
    FVector Lo=A.ComponentMin(B),Hi=A.ComponentMax(B);
    double L=FMath::Max(0.,Lo.GetMax());
    return L<=Hi.GetMin() && L<Len?L:Len;
}
static FVector Invert(FVector D)
{
    return FVector(1./(D.X==0.?1.e-10:D.X),1./(D.Y==0.?1.e-10:D.Y),1./(D.Z==0.?1.e-10:D.Z));
}
FHit FMatch::Trace(FVector A,FVector D,double Dist,int Shooter,bool Combat)const
{
    FHit H{Dist,A+D*Dist};
    FVector Inv=Invert(D);
    if(Combat){
        for(int i=0;i<Units.Num();i++){
            auto& U=Units[i];
            if(i==Shooter||!U.Alive()||U.Ride>=0||U.Phase==Cabin)continue;
            double Height0=U.Height();
            double T=BoxCast(A,Inv,FBox(U.P-FVector(26,26,0),U.P+FVector(26,26,Height0+20)),H.Dist);
            if(T<H.Dist){
                H.Enemy=i;H.Dist=T;H.Headshot=A.Z+D.Z*T>U.P.Z+Height0-20;
            }
        }
        for(int j=0;j<Rigs.Num();j++){
            auto& V=Rigs[j];
            if(!V.Alive()||V.Driver==Shooter)continue;
            FQuat Q=V.Rotation.Quaternion();
            FVector Ext=V.Type==0?FVector(225,103,210):V.Type==1?FVector(300,126,141):FVector(258,121,285);
            double T=BoxCast(Q.UnrotateVector(A-V.P),Invert(Q.UnrotateVector(D)),FBox(-Ext*FVector(1,1,0),Ext),H.Dist);
            if(T<H.Dist){H.Enemy=-1;H.Dist=T;H.Rig=j;}
        }
    }
    double Lo=0;int Last=-1;
    for(double t=0;t<H.Dist;t+=128){
        FVector B=A+D*t;
        if(B.Z<Alt(B)|| (B.Z<0 && D.Z<0)){
            double Hi=t;
            for(int j=0;j<6;j++){
                double Middle=(Lo+Hi)*.5;
                FVector M=A+D*Middle;
                if(M.Z<FMath::Max(0.,Alt(M))) Hi=Middle;else Lo=Middle;
            }
            H.Dist=Lo;H.Enemy=H.Rig=H.Wall=-1;break;
        }
        Lo=t;
        int idx=Cell(B.X)+Blocks*Cell(B.Y);
        if(idx!=Last){
            Last=idx;
            for(int j:Spatial[idx].Pieces){
                auto& W=Walls[j]; if(W.Life<=0)continue;
                double T=BoxCast(A,Inv,W.Box,H.Dist);
                if(T<H.Dist){H.Dist=T;H.Wall=j;H.Enemy=H.Rig=-1;}
            }
        }
    }
    H.P=A+D*H.Dist;
    return H;
}
bool FMatch::Sight(FVector A,FVector B)const
{
    double L=(B-A).Size();
    return L<1||Trace(A,(B-A)/L,L,-1,false).Dist>=L-4.;
}
