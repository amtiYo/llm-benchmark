#include "Geo.h"

int32 FGeo::Vert(FVector V,FVector Normal,FColor Col,FVector2D Tex)
{
    N.Add(Normal); UV.Add(Tex); Colors.Add(Col);
    const FVector TX=FMath::Abs(Normal.Z)<.99 ? (FVector::UpVector ^ Normal).GetSafeNormal() : (FVector::RightVector ^ Normal).GetSafeNormal();
    T.Emplace(TX,false);
    return P.Add(V);
}
void FGeo::Tri(FVector A,FVector B,FVector D,FColor Col)
{
    FVector Z=((B-A)^(D-A)).GetSafeNormal();
    int32 V=Vert(A,Z,Col); Vert(B,Z,Col,{1,0}); Vert(D,Z,Col,{0,1});
    I.Append({V,V+2,V+1});
}
void FGeo::Quad(FVector A,FVector B,FVector D,FVector E,FColor Col)
{
    FVector Z=((D-A)^(E-B)).GetSafeNormal();
    int32 V=Vert(A,Z,Col); Vert(B,Z,Col,{1,0}); Vert(D,Z,Col,{1,1}); Vert(E,Z,Col,{0,1});
    I.Append({V,V+2,V+1,V,V+3,V+2});
}
void FGeo::Box(FVector Center,FVector FullSize,FColor Col,FRotator Rot)
{
    FQuat Q=Rot.Quaternion();
    const FVector X=Q.GetAxisX()*FullSize.X*.5,Y=Q.GetAxisY()*FullSize.Y*.5,Z=Q.GetAxisZ()*FullSize.Z*.5;
    auto Face=[&](FVector A,FVector B,FVector D){
        Quad(Center+A-B-D,Center+A+B-D,Center+A+B+D,Center+A-B+D,Col);
        Quad(Center-A+B-D,Center-A-B-D,Center-A-B+D,Center-A+B+D,Col);
    };
    Face(X,Y,Z); Face(Y,Z,X); Face(Z,X,Y);
}
void FGeo::Beam(FVector A,FVector B,double Width,double Height,FColor Col)
{
    Box((A+B)*.5,FVector((B-A).Size(),Width,Height),Col,(B-A).Rotation());
}
void FGeo::Tube(FVector A,FVector B,double Radius,FColor Col,int32 Sides,double EndRadius,bool bCaps)
{
    if(EndRadius<0) EndRadius=Radius;
    const FVector Z=(B-A).GetSafeNormal(); FVector X,Y;
    Z.FindBestAxisVectors(X,Y); Y=Z^X;
    int32 V=P.Num();
    double Gradient=(Radius-EndRadius)/FMath::Max(.001,(B-A).Size());
    for(int j=0;j<Sides;++j)
    {
        const double U=double(j)/Sides,Theta=U*UE_TWO_PI;
        FVector R=X*FMath::Cos(Theta)+Y*FMath::Sin(Theta),No=(R+Z*Gradient).GetSafeNormal();
        Vert(A+R*Radius,No,Col,{U,0}); Vert(B+R*EndRadius,No,Col,{U,1});
        if(bCaps){ Vert(A+R*Radius,-Z,Col); Vert(B+R*EndRadius,Z,Col); }
        int K=bCaps?4:2,L=V+K*j,M=V+K*((j+1)%Sides);
        I.Append({L,M+1,M,L,L+1,M+1});
        if(bCaps && j>0 && j<Sides-1) I.Append({V+2,L+2,M+2,V+3,M+3,L+3});
    }
}
void FGeo::Ball(FVector Center,FVector Radii,FColor Col,int32 Sides,int32 Rings,FRotator Rot)
{
    FQuat Q=Rot.Quaternion();
    FVector Inv=Radii.GetSignVector()/Radii.GetAbs().ComponentMax(FVector(.00001));
    int32 Start=P.Num();
    for(int j=0;j<=Rings;++j)
    {
        double V=double(j)/Rings,Phi=(V-.5)*UE_PI;
        for(int k=0;k<Sides;++k)
        {
            double U=double(k)/Sides,Theta=U*UE_TWO_PI;
            FVector R(FMath::Cos(Phi)*FMath::Cos(Theta),FMath::Cos(Phi)*FMath::Sin(Theta),FMath::Sin(Phi));
            int32 L=Vert(Center+Q.RotateVector(Radii*R),Q.RotateVector((Inv*R).GetSafeNormal()),Col,{U,V});
            int32 M=Start+j*Sides+(k+1)%Sides;
            if(j<Rings){if(j>0) I.Append({L,M+Sides,M}); if(j+1<Rings) I.Append({L,L+Sides,M+Sides});}
        }
    }
}
void FGeo::Append(const FGeo& O,const FTransform& Transform)
{
    int32 V=P.Num();
    for(int i=0;i<O.P.Num();++i)
        Vert(Transform.TransformPosition(O.P[i]),Transform.TransformVectorNoScale(O.N[i]),O.Colors[i],O.UV[i]);
    for(int i:O.I) I.Add(i+V);
}
void FGeo::Build(UProceduralMeshComponent* Mesh,UMaterialInterface* Material,int32 Section,bool Collision) const
{
    Mesh->CreateMeshSection(Section,P,I,N,UV,Colors,T,Collision);
    Mesh->SetMaterial(Section,Material);
}
