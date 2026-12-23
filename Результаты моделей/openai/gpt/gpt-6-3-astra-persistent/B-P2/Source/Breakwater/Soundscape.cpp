#include "Soundscape.h"
#include "Raid.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/CommandLine.h"
#include "Engine/World.h"

using namespace BW;
void FSoundscape::Begin(FRaid& Match)
{
    if(Channel) return;
    R=&Match;
    const bool Offline=R->Testing && FParse::Param(FCommandLine::Get(),TEXT("BWRenderSound"));
    if(!Offline && (R->Testing || FParse::Param(FCommandLine::Get(),TEXT("nosound")))) return;
    Channel=MakeShared<FAudioPass,ESPMode::ThreadSafe>();
    if(!Channel->Load())
    {
        UE_LOG(LogTemp,Error,TEXT("Breakwater | Cannot load audio bank from Content/Soundbank"));
        Channel.Reset();
        return;
    }
    Dice.Initialize(R->Seed^0x449a172);
    Engines.SetNum(R->Fleet.List.Num());
    LastReport.Init(-12.f,R->Troops.Num());
    if(Offline)
    {
        Silent=MakeUnique<FFieldMixer>(Channel,48000);
        TestBuffer.Reserve(80*48000*2);
        return;
    }
    Output=R->MakePart<UFieldMixComponent>();
    Output->Channel=Channel;
    Output->RegisterComponent();
    Output->Start();
}

void FSoundscape::Render(float Dt)
{
    if(!Silent || TestBuffer.Num()>191*96000) return;
    Fraction+=Dt*48000.;
    int32 Frames=int32(Fraction);
    Fraction-=Frames;
    const double At=FPlatformTime::Seconds();
    while(Frames>0)
    {
        float Buffer[1024];
        int32 Amount=FMath::Min(Frames,512);
        Silent->OnGenerateAudio(Buffer,2*Amount);
        for(int I=0;I<2*Amount;++I)
            TestBuffer.Add(int16(FMath::RoundToInt(FMath::Clamp(Buffer[I],-1.f,1.f)*32767.f)));
        Frames-=Amount;
    }
    Rendering+=FPlatformTime::Seconds()-At;
}
void FSoundscape::End()
{
    if(Output && IsValid(Output)) Output->Stop();
    if(Silent)
    {
        TArray<uint8> Wave;
        int32 Bytes=TestBuffer.Num()*2;
        Wave.Reserve(Bytes+44);
        auto Append=[&](uint32 Data,int32 Count=4){Wave.Append(reinterpret_cast<const uint8*>(&Data),Count);};
        auto Label4=[&](const char* Name){Wave.Append(reinterpret_cast<const uint8*>(Name),4);};
        Label4("RIFF"); Append(Bytes+36); Label4("WAVE"); Label4("fmt "); Append(16);
        Append(1,2); Append(2,2); Append(48000); Append(192000); Append(4,2); Append(16,2);
        Label4("data"); Append(Bytes); Wave.Append(reinterpret_cast<uint8*>(TestBuffer.GetData()),Bytes);
        FFileHelper::SaveArrayToFile(Wave,*(R->CaptureDir/(R->Test+TEXT(".wav"))));
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Offline mix %.2f sec actual %.3f sec, %d oneshots max %d voices %d drops, %d missing"),
            Bytes/192000.,Rendering,Silent->Shots,Silent->Maximum,Silent->Dropped,Unknown.Num());
    }
    Silent.Reset();
    Channel.Reset();
    Output=nullptr;
}

FString FSoundscape::Pick(const FString& Group,int32 Variants)
{
    auto& Previous=Recent.FindOrAdd(FName(*Group),-1);
    int32 Chosen=Dice.RandRange(0,Variants-1);
    if(Chosen==Previous && Variants>1) Chosen=(Chosen+Dice.RandRange(1,Variants-1))%Variants;
    Previous=Chosen;
    return Group+FString::FromInt(Chosen);
}
FAudioEvent& FSoundscape::Queue(const FString& Key,float Gain,float Pitch,float Pan,int32 Loop,bool UI)
{
    if(Gain<.00091f || Frame->Count>=Frame->Capacity) return NullEvent;
    FName Id(*Key);
    auto* Clip=Channel->Takes.Find(Id);
    if(!Clip)
    {
        if(!Unknown.Contains(Id))
        {
            UE_LOG(LogTemp,Warning,TEXT("Breakwater | Unavailable sound cue %s"),*Key);
            Unknown.Add(Id);
        }
        return NullEvent;
    }
    auto& E=Frame->Events[Frame->Count++];
    E=FAudioEvent();
    E.Clip=Clip;
    E.Volume=Gain;
    E.Pitch=Pitch;
    E.Balance=Pan;
    E.StaticPan=true;
    E.Loop=Loop;
    E.Offset=Loop>=0?FMath::Fmod(Loop*.78134f+.14f,1.f):0.f;
    E.Menu=UI;
    return E;
}

FAudioEvent& FSoundscape::Spatial(const FString& Key,FVector At,float Gain,float Range,float Pitch,
    float Spread,int32 Loop,bool Delay,bool Test)
{
    float Distance=FVector::Dist(At,R->Eye);
    if(Distance>Range || Gain<.001f) return NullEvent;
    float T=Distance/Range;
    float Near=FMath::Clamp(Range*.061f,297.f,2281.f);
    float Factor=(1-Ramp(.56f,1.f,T))/FMath::Pow(1+FMath::Max(0.f,Distance-Near)/Near,.87f);
    if(Gain*Factor<.003f) return NullEvent;
    // Test the propagation path slightly off the surface that caused the
    // impulse. A blocked shot retains its low frequencies and diffuse return.
    bool Occluded=Test && Distance>330 && !R->Field.Sight(R->Eye,At+(R->Eye-At).GetSafeNormal()*17);
    float Interior=(R->Subject().Vehicle>=0?Roof:0);
    float Muffle=Sat((Occluded?.81f:0.f)+Interior*.36f);
    auto& E=Queue(Key,Gain*Factor*(1-Muffle*.58f),Pitch,0,Loop);
    E.StaticPan=false;
    E.Ambience=.12f+.17f*Muffle+Spread;
    E.Filter=FMath::Lerp(19100.f,3250.f,Ramp(124,34100,Distance))*(1-.83f*Muffle);
    E.Wait=Delay && Loop<0?FMath::Max(0.f,(Distance-316.f)/34300.f):0.f;
    E.Point=FVector3f(At);
    return E;
}

void FSoundscape::Update(float Delta)
{
    if(!Channel) return;
    Frame=Channel->Write();
    if(!Frame) return;
    float Dt=FMath::Clamp(R->Time-Last,0.f,.099f);
    Last=R->Time;
    Frame->Count=Parts=Impacts=0;
    Frame->Ear=FVector3f(R->Eye);
    Frame->Right=FVector3f(R->Look.RotateVector(FVector::RightVector));
    Frame->Look=FVector3f(R->Look.Vector());
    Frame->Paused=R->Paused;
    Frame->Volume=1;
    Shock=Dec(Shock,Dt*.92f);
    const auto& S=R->Subject();
    const float Gap=R->Time-LastWorld;
    if(Gap>.145f || LastWorld==0)
    {
        LastWorld=R->Time;
        bool Under=false;
        if(S.Vehicle>=0) Under=!R->Fleet[S.Vehicle].Exposed() && !R->Fleet[S.Vehicle].Chase;
        if(S.Drop==EDescent::Cabin) Under=true;
        if(S.Drop==EDescent::Ground && S.Vehicle<0)
        {
            FSurfaceHit Barrier;
            Under=R->Field.Sweep(R->Eye,R->Eye+Up(792),Barrier) && Barrier.Type!=EStuff::Tree;
        }
        Roof=Under?1.f:0.f;
    }
    Room=Approach(Room,Roof,9,Dt);
    Frame->Room=Room;
    for(const auto& Event:R->Cues) Respond(Event);
    EnginesAndFlight(Dt);
    Field(Dt);
    if(R->Squall.Active) Weather();
    Music(Dt);
    Frame->Shock=Sat(Shock);
    Channel->Publish();
    Render(R->Paused?FMath::Min(Delta,.1f):Dt);
}
