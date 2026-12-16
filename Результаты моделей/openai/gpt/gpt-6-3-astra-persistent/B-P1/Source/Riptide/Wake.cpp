#include "TideWorld.h"
#include "Engine/Texture2D.h"
#include "Async/ParallelFor.h"
#include "Math/Float16.h"

namespace Tide
{
namespace WaterModel
{
constexpr int SideLen=256,Area=SideLen*SideLen;
constexpr double Dx=.4,Span=SideLen*Dx;
constexpr double Tick=.025;
struct FBed
{
    FFloat16 Depth,Char;
};
static_assert(sizeof(FBed)==4);

inline FBed Encode(const FGround& Point)
{
    // Store height relative to sea level. The shallowest centimetres
    // receive the greatest precision even on half-float Metal samplers.
    return {FFloat16(-Point.H),FFloat16(Point.Burn)};
}

template<class Texel>
static void Send(UTexture2D* Target,int X,int Y,int Width,int Height,Texel* Pixels)
{
    auto* AreaToRefresh=new FUpdateTextureRegion2D(X,Y,0,0,Width,Height);
    auto Cleanup=[](uint8* Ptr,const FUpdateTextureRegion2D* Location)
    {
        delete[] reinterpret_cast<Texel*>(Ptr);
        delete Location;
    };
    Target->UpdateTextureRegions(0,1,AreaToRefresh,Width*sizeof(Texel),sizeof(Texel),reinterpret_cast<uint8*>(Pixels),Cleanup);
}

static void MovePatch(FWaterField& Field,V Origin)
{
    V D=Origin-Field.Corner;
    int X=FMath::RoundToInt32(D.X/Dx),Y=FMath::RoundToInt32(D.Y/Dx);
    if(X==0&&Y==0)return;
    Field.Corner=Origin;
    auto Shift=[&](TArray<float>& Values)
    {
        int Row=SideLen-FMath::Abs(X),Lines=SideLen-FMath::Abs(Y);
        if(Lines<1||Row<1)
        {
            FMemory::Memzero(Values.GetData(),Area*sizeof(float));
            return;
        }
        FMemory::Memzero(Field.Buffer.GetData(),Area*sizeof(float));
        int From=FMath::Max(0,X)+SideLen*FMath::Max(0,Y);
        int To=FMath::Max(0,-X)+SideLen*FMath::Max(0,-Y);
        for(int I=0;I<Lines;++I)
            FMemory::Memcpy(Field.Buffer.GetData()+To+I*SideLen,Values.GetData()+From+I*SideLen,Row*sizeof(float));
        Swap(Values,Field.Buffer);
    };
    Shift(Field.Height);Shift(Field.Speed);Shift(Field.Froth);
    Field.Uploaded=false;
}
static void Impulse(FWaterField& Field,V P,float Size,float Speed,float Foam)
{
    V UV=(P-Field.Corner)/Dx;
    float Radius=FMath::Max(1.47f,Size/float(Dx)),R2=1.f/(Radius*Radius);
    int J0=FMath::Max(1,FMath::FloorToInt32(UV.Y-Radius)),J1=FMath::Min(SideLen-2,FMath::CeilToInt32(UV.Y+Radius));
    int I0=FMath::Max(1,FMath::FloorToInt32(UV.X-Radius)),I1=FMath::Min(SideLen-2,FMath::CeilToInt32(UV.X+Radius));
    if(J0>J1||I0>I1)return;
    for(int J=J0;J<=J1;++J)
        for(int I=I0;I<=I1;++I)
        {
            int K=J*SideLen+I;
            float Square=R2*(FMath::Square(float(I-UV.X))+FMath::Square(float(J-UV.Y)));
            if(Square>=1.f)continue;
            // A central depression and a raised rim launch a free wave.
            float W=1.f-Square;
            Field.Speed[K]=FMath::Clamp(Field.Speed[K]+Speed*W*W*(1.f-4.f*Square),-5.8f,5.8f);
            Field.Froth[K]=FMath::Min(1.1f,Field.Froth[K]+W*Foam);
        }
    Field.Remaining=3.28;
}
static void Solve(FWaterField& Field)
{
    // Damped wave equation, c = 4.38 m/s. Courant number .274 at 40 Hz.
    float* RESTRICT H=Field.Height.GetData();
    float* RESTRICT V0=Field.Speed.GetData();
    float* RESTRICT Bubble=Field.Froth.GetData();
    for(int J=1;J<SideLen-1;++J)
    {
        for(int I=1;I<SideLen-1;++I)
        {
            int K=J*SideLen+I;
            float Laplace=H[K-1]+H[K+1]+H[K-SideLen]+H[K+SideLen]-4.f*H[K];
            V0[K]=(V0[K]+Laplace*2.9975f-H[K]*.158f)*.965f;
        }
    }
    for(int K=0;K<Area;++K)
    {
        H[K]=FMath::Clamp(H[K]+V0[K]*.025f,-.27f,.27f);
        Bubble[K]*=.972f;
    }
    Field.Remaining-=Tick;
    Field.Uploaded=false;
}
static void Paint(FWaterField& Field)
{
    auto* Pixels=new FColor[Area];
    const float* H=Field.Height.GetData();
    auto Channel=[](float X){return uint8(FMath::Clamp(int(128.5f+X*537.f),0,255));};
    for(int I=0;I<SideLen;++I)
    {
        Pixels[I]=Pixels[Area-I-1]=Pixels[SideLen*I]=Pixels[SideLen*I+SideLen-1]=FColor(128,128,0,128);
    }
    for(int J=1;J<SideLen-1;++J)
        for(int I=1;I<SideLen-1;++I)
        {
            int K=J*SideLen+I;
            Pixels[K]=FColor(Channel(H[K-1]-H[K+1]),Channel(H[K-SideLen]-H[K+SideLen]),
                uint8(FMath::Min(255.f,Field.Froth[K]*255.f)),Channel(H[K]));
        }
    Send(Field.Motion,0,0,SideLen,SideLen,Pixels);
    Field.Uploaded=true;
}
} // namespace WaterModel

void FMatch::WaterTextures()
{
    auto& Field=Scene.Water;
    auto Create=[&](int Width,bool Depth)
    {
        UTexture2D* Texture=UTexture2D::CreateTransient(Width,Width,Depth?PF_G16R16F:PF_B8G8R8A8);
        Texture->SRGB=false;Texture->NeverStream=true;
        Texture->AddressX=TA_Clamp;Texture->AddressY=TA_Clamp;
        Texture->Filter=TF_Bilinear;Texture->CompressionSettings=TC_Masks;
        Owner->Resources.Add(Texture);
        auto& Bulk=Texture->GetPlatformData()->Mips[0].BulkData;
        void* Storage=Bulk.Lock(LOCK_READ_WRITE);
        if(Depth)
        {
            auto* Texels=static_cast<WaterModel::FBed*>(Storage);
            ParallelFor(Width,[&](int Y)
            {
                for(int X=0;X<Width;++X)Texels[Y*Width+X]=WaterModel::Encode(G(X,Y));
            });
        }
        else for(int I=0;I<Width*Width;++I)static_cast<FColor*>(Storage)[I]=FColor(128,128,0,128);
        Bulk.Unlock();Texture->UpdateResource();
        return Texture;
    };
    Field.Depth=Create(Stride,true);
    Field.Motion=Create(WaterModel::SideLen,false);
    Scene.Ocean->SetTextureParameterValue(TEXT("DepthMap"),Field.Depth);
    Scene.Ocean->SetTextureParameterValue(TEXT("MotionMap"),Field.Motion);
    for(auto* Buffer:{&Field.Height,&Field.Speed,&Field.Froth,&Field.Buffer})Buffer->SetNumZeroed(WaterModel::Area);
}

void FMatch::WaterCut(int X0,int X1,int Y0,int Y1)
{
    if(!Scene.Water.Depth)return;
    const int Width=X1-X0+1,Rows=Y1-Y0+1;
    auto* Pixels=new WaterModel::FBed[Width*Rows];
    for(int J=0;J<Rows;++J)for(int I=0;I<Width;++I)
        Pixels[J*Width+I]=WaterModel::Encode(G(X0+I,Y0+J));
    WaterModel::Send(Scene.Water.Depth,X0,Y0,Width,Rows,Pixels);
}

void FMatch::SurfaceRipple(V At,double Size,double Velocity,double Bubbles)
{
    auto& Field=Scene.Water;
    if(!Field.Motion||Field.Pending.Num()>124||V::DistSquared2D(At,Look.P)>69.*69.)return;
    Field.Pending.Add({At,float(Size),float(Velocity),float(Bubbles)});
}

void FMatch::UpdateWater(bool Upload)
{
    auto& Field=Scene.Water;
    if(!Field.Motion)return;
    const V Hub(3.2*FMath::RoundToDouble(Look.P.X/3.2),3.2*FMath::RoundToDouble(Look.P.Y/3.2),.0);
    if(Upload)
    {
        Scene.Sea->SetWorldLocation(Hub*100.);
        Scene.Ocean->SetVectorParameterValue(TEXT("V_Hub"),C(Hub.X,Hub.Y,0));
        Scene.Ocean->SetScalarParameterValue(TEXT("S_Tide"),Real);
    }
    const double Advance=Field.Last<0.?0.:FMath::Clamp(Real-Field.Last,.0,.076);
    Field.Last=Real;
    Field.Accum+=Advance;
    if(Field.Accum>=WaterModel::Tick)
    {
        V Base(8.*FMath::FloorToDouble(Look.P.X/8.+.5)-WaterModel::Span*.5,
               8.*FMath::FloorToDouble(Look.P.Y/8.+.5)-WaterModel::Span*.5,0.);
        WaterModel::MovePatch(Field,Base);
        auto Press=[&](V At,float Size,float Speed,float Bubbles){WaterModel::Impulse(Field,At,Size,Speed,Bubbles);};
        if(!Field.Pending.IsEmpty())
        {
            for(const auto& P:Field.Pending)Press(P.At,P.Size,P.Speed,P.Froth);
            Field.Pending.Reset();
        }
        while(Field.Accum>=WaterModel::Tick)
        {
            Field.Accum-=WaterModel::Tick;
            if(FMath::Abs(Look.P.Z)<105.)
            {
                if(Helios.Valid()&&Helios.Speed>.084&&V::DistSquared2D(Helios.At,Look.P)<125.*125.)
                {
                    float Power=float(Sat(Helios.Speed/Helios.Pace));
                    for(auto Socket:Helios.Foam)
                    {
                        V P=Helios.World(Socket)-Helios.Velocity*Field.Accum;
                        Press(P,2.1f,1.48f*Power,.28f*Power);
                        Press(P-Helios.Axis*2.41,1.6f,-.92f*Power,.23f*Power);
                    }
                    for(auto Socket:Helios.Wake)
                    {
                        V P=Helios.World(Socket)-Helios.Velocity*Field.Accum;
                        Press(P,2.91f,-1.47f*Power,.71f*Power);
                        Press(P-Helios.Axis*3.96,2.54f,1.18f*Power,.51f*Power);
                    }
                }
                for(const auto& Unit:Rides)
                {
                    if(!Unit.Active||V::DistSquared2D(Unit.P,Look.P)>63.*63.)continue;
                    if(Unit.P.Z>1.17||Unit.P.Z<-.65||Height(Unit.P)>.15)continue;
                    V D=Dir(Unit.Yaw),S=Side(D);
                    const bool Foil=Unit.Kind==EVehicle::Ray;
                    const bool Boat=Unit.Kind==EVehicle::Boat;
                    float Strength=float(Sat(Unit.Vel.Size2D()/27.));
                    if(Strength<.036f)continue;
                    if(Boat||Foil)
                    {
                        if(Unit.P.Z>.49)continue;
                        for(int Sign:{-1,1})
                        {
                            V P=Unit.P+S*(Sign*(Foil?1.19:.93))-Unit.Vel*Field.Accum;
                            Press(P+D*(Foil?1.96:2.86),.91f,-1.47f*Strength,.29f*Strength);
                            Press(P-D*(Foil?2.16:3.26),1.68f,1.14f*Strength,.46f*Strength);
                            Press(P-D*.3,1.17f,-.89f*Strength,.167f*Strength);
                        }
                    }
                    else Press(Unit.P,1.69f,-.73f*Strength,.29f*Strength);
                }
                for(const auto& A:Agents)
                {
                    if(A.State!=EState::Ground||A.P.Z>.19||A.P.Z< -1.32||
                        V::DistSquared2D(A.P,Look.P)>63.*63.)continue;
                    float Travel=float(Sat(A.Velocity.Size2D()/5.1));
                    if(Travel<.032f)continue;
                    Press(A.P,.98f,-.93f*Travel,.107f*Travel);
                }
            }
            if(Field.Remaining>0.)WaterModel::Solve(Field);
        }
    }
    if(!Upload)return;
    double Visibility=Step(0.,.78,Field.Remaining)*Step(118.,76.,FMath::Abs(Look.P.Z));
    if(!Field.Uploaded&&Visibility>0.)WaterModel::Paint(Field);
    Scene.Ocean->SetVectorParameterValue(TEXT("V_Field"),C(Field.Corner.X,Field.Corner.Y,Visibility));
}
}
