#pragma once
#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"

// All dimensions in cm. Colors in sRGB. Alpha 255 = matte, 100 = satin metal, 0 = emissive.
inline FColor C(uint32 Hex, uint8 A=255){return FColor((Hex>>16)&255,(Hex>>8)&255,Hex&255,A);}
struct FGeo
{
    TArray<FVector> P,N;
    TArray<int32> I;
    TArray<FColor> Colors;
    TArray<FVector2D> UV;
    TArray<FProcMeshTangent> T;
    int32 Vert(FVector V,FVector Normal,FColor Col,FVector2D Tex=FVector2D::ZeroVector);
    // tri/quad: normal = (B-A) cross (C-A). Winding adjusted internally for UE.
    void Tri(FVector A,FVector B,FVector D,FColor Col);
    void Quad(FVector A,FVector B,FVector D,FVector E,FColor Col);
    void Box(FVector Center,FVector FullSize,FColor Col,FRotator Rot=FRotator::ZeroRotator);
    void Beam(FVector A,FVector B,double Width,double Height,FColor Col); // Box with X along AB
    void Tube(FVector A,FVector B,double Radius,FColor Col,int32 Sides=10,double EndRadius=-1,bool bCaps=true);
    void Ball(FVector Center,FVector Radii,FColor Col,int32 Sides=10,int32 Rings=6,FRotator Rot=FRotator::ZeroRotator);
    void Append(const FGeo& Other,const FTransform& Transform=FTransform::Identity);
    void Build(UProceduralMeshComponent* Mesh,UMaterialInterface* Material,int32 Section=0,bool Collision=false) const;
};
