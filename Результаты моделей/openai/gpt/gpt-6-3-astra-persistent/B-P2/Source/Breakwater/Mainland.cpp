#include "Island.h"
#include "Raid.h"
#include "ProceduralMeshComponent.h"
#include "Async/ParallelFor.h"

// The headlands sit kilometres outside the navigable strait. These are actual
// folds of land so the nearer islands separate from the spine during a bank.
void FIsland::Mainland(FRaid& Match)
{
    auto* Skin=Match.Surface(TEXT("Mainland"));
    Skin->SetVectorParameterValue(TEXT("SunDir"),FLinearColor(Match.Sky.Sun.X,Match.Sky.Sun.Y,Match.Sky.Sun.Z));
    Skin->SetVectorParameterValue(TEXT("SunHue"),Match.Sky.Hue);
    Skin->SetScalarParameterValue(TEXT("Radiance"),Match.Sky.Radiance*(Match.Sky.Night()?.243f:1.f));
    auto* Ring=Match.MakePart<UProceduralMeshComponent>();
    Match.Configure(Ring,false);
    Ring->SetMaterial(0,Skin);
    FProcMeshSection Land;
    auto& Vertices=Land.ProcVertexBuffer;
    auto& Indices=Land.ProcIndexBuffer;
    constexpr int Length=1428,Depth=32;
    Vertices.SetNumUninitialized(Length*(Depth+1)*2);
    Indices.Reserve(Length*Depth*9);
    const double Heading=Noise(15.44f,6.17f,29)*UE_PI;
    for(int L=0;L<2;++L)
    {
        const int32 First=L*Length*(Depth+1);
        const auto At=[&](int32 U,int32 V)
            { return First+FMath::Clamp(V,0,Depth)*Length+(U+Length)%Length; };
        ParallelFor(Length,[&](int32 U)
        {
            double Angle=U*(2.*UE_PI/Length);
            double X=FMath::Cos(Angle),Y=FMath::Sin(Angle);
            float Drift=Noise(X*3.1,Y*3.5,422+L);
            float Sector=FMath::Cos(Angle-Heading+L*1.54);
            float Span=BW::Ramp(-.77f,.25f,Sector+Drift*.64f);
            float Delta=Noise(X*1.94,Y*1.94,240+L);
            float Inner=(L==0?276800:518400)+Delta*(L==0?53100:60800);
            float Width=L==0?214500:628300;
            float Peaks=L==0?32400:111000;
            float Arm=BW::Ramp(-.31f,.57f,Drift*.82+Sector*.64f+Noise(X*6.8,Y*6.8,L+804)*.68);
            for(int V=0;V<=Depth;++V)
            {
                float T=float(V)/Depth;
                float R=Inner+Width*T;
                float S=R/(L==0?71550.f:173910.f);
                float A=S*X,B=S*Y;
                A+=Noise(B*1.8,A*1.5,180)*.166;
                B+=Noise(A*1.2,B*1.4,181)*.189;
                float Fold=1.-FMath::Abs(Noise(A*1.27,B*1.51,182));
                float Ridge=1.-FMath::Abs(Noise(A*4.85,B*4.11,183));
                float Detail=Noise(A*16,B*16,184)+.42*Noise(A*38,B*38,185);
                float Max=Span*(.42+.69*Arm);
                float RidgeLine=.47f+.12*Noise(X*3,Y*3,186)+.083*Noise(X*8.6,Y*8.6,187);
                float Edge=FMath::Max(0.f,1.f-FMath::Abs(T-RidgeLine)/(T<RidgeLine?RidgeLine:1-RidgeLine));
                float Height=Max*FMath::Pow(Edge,1.12f)*(.261f+.54f*Fold+.205f*Ridge+.042f*Detail);
                Height+=.26f*Noise(A,B,211)*Edge*(.34+Span*.66);
                auto& Vertex=Vertices[At(U,V)];
                Vertex=FProcMeshVertex();
                Vertex.Position=FVector(R*X,R*Y,Peaks*(Height-(L==0?.171:.115)));
                Vertex.UV0=FVector2D(L,T);
            }
        });
        for(int V=0;V<=Depth;++V)
        for(int U=0;U<Length;++U)
        {
            int A=At(U,V),B=At(U+1,V),D=At(U,V+1),E=At(U+1,V+1);
            auto& Vertex=Vertices[A];
            FVector Across=Vertices[B].Position-Vertices[At(U-1,V)].Position;
            FVector Away=Vertices[D].Position-Vertices[At(U,V-1)].Position;
            Vertex.Normal=(Away^Across).GetSafeNormal();
            Vertex.Tangent=FProcMeshTangent(Away.GetSafeNormal(),false);
            if(V==Depth) continue;
            if(Vertex.Position.Z<-1000 && Vertices[B].Position.Z<-1000 && Vertices[D].Position.Z<-1000 && Vertices[E].Position.Z<-1000) continue;
            Indices.Append({uint32(A),uint32(B),uint32(D),uint32(B),uint32(E),uint32(D)});
        }
    }
    Land.SectionLocalBox=FBox(FVector(-1220000,-1220000,-60000),FVector(1220000,1220000,228000));
    Ring->SetProcMeshSection(0,Land);
    Ring->RegisterComponent();
}
