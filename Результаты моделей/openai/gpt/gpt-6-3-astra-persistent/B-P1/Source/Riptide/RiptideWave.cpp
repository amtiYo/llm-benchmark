#include "RiptideWave.h"
#include "TideWorld.h"
#include "Tuning.h"
#include "Components/AudioComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include <atomic>

namespace Tide
{
namespace
{
constexpr int OutputRate=32000;
constexpr int Ambients=28,VoiceCount=82,Capacity=1024;
struct FSample
{
    const int16* Data=nullptr;
    int32 Frames=0;
    int32 Channels=1;
    float Gain=1.f;
};
struct FAudioCommand
{
    int Id=0,Track=-1,Delay=0;
    float L=.0f,R0=.0f,Speed=1.f,Open=1.f;
};
struct FVoice
{
    int Id=-1,Delay=0;
    float L=0,R0=0,Left=0,Right=0,Speed=1,Target=1,Open=1,X=0,Y=0;
    double Cursor=0;
};
}
struct FBus
{
    TArray<uint8> Bank;
    TMap<FName,int32> Keys;
    TArray<FSample> Clips;
    TMap<FName,double> Played;
    FAudioCommand Queue[Capacity];
    FVoice Voices[VoiceCount];
    std::atomic<uint32> Read{0},Written{0},Blocks{0},Slow{0},PeakUs{0};
    std::atomic<uint64> TotalUs{0};
    float Master=0.0f,Goal=.8f;
    bool Load()
    {
        FString Name=FPaths::ProjectContentDir()/TEXT("Raw/sound.tide");
        if(!FFileHelper::LoadFileToArray(Bank,*Name)||Bank.Num()<8||FMemory::Memcmp(Bank.GetData(),"RTA2",4)!=0)return false;
        int64 At=4;
        auto Fetch=[&](void* To,int N){FMemory::Memcpy(To,Bank.GetData()+At,N); At+=N;};
        int32 Amount;Fetch(&Amount,4);
        if(Amount<1||Amount>256)return false;
        for(int I=0;I<Amount;++I)
        {
            if(At+40>Bank.Num())return false;
            char Label[25]={};
            int32 Rate=0;FSample Info;
            Fetch(Label,24);Fetch(&Rate,4);Fetch(&Info.Channels,4);Fetch(&Info.Frames,4);Fetch(&Info.Gain,4);
            if(Rate!=OutputRate||Info.Frames<2||Info.Frames>Rate*180||Info.Channels<1||Info.Channels>2)return false;
            Info.Data=reinterpret_cast<const int16*>(Bank.GetData()+At);
            At+=Info.Channels*Info.Frames*2;
            if(At>Bank.Num())return false;
            Keys.Add(FName(UTF8_TO_TCHAR(Label)),Clips.Add(Info));
        }
        UE_LOG(LogTemp, Display,TEXT("RIPTIDE audio %d cues, %.1f MiB"),Keys.Num(),Bank.Num()/1048576.);
        return At==Bank.Num();
    }
    void Send(FAudioCommand Cmd)
    {
        uint32 W=Written.load(std::memory_order_relaxed);
        if(W-Read.load(std::memory_order_acquire)>=Capacity)return;
        Queue[W%Capacity]=Cmd;
        Written.store(W+1,std::memory_order_release);
    }
    void Play(FName Name,float Gain,float Speed=1.f,float Pan=0.f,float Open=1.f,float Delay=0.f,int Track=-1)
    {
        if(auto* Id=Keys.Find(Name))
        {
            float Amp=Clips[*Id].Gain*Gain;
            float Left=Amp*FMath::Sqrt(1.f-Pan);
            float Right=Amp*FMath::Sqrt(1.f+Pan);
            Send({*Id,Track,FMath::RoundToInt32(Delay*OutputRate),Left,Right,Speed,Open});
        }
    }
    void Volume(float Value){Send({-1,-1,0,Value,Value,1,1});}
    void Stop()
    {
        Send({-2,-1,0,0,0,1,1});
    }
    void Apply(const FAudioCommand& Cmd)
    {
        if(Cmd.Id==-1){Goal=Cmd.L;return;}
        if(Cmd.Id==-2)
        {
            for(auto& Voice:Voices)Voice={};
            return;
        }
        int Index=Cmd.Track;
        const bool Repeat=Index>=0;
        if(!Repeat)
        {
            float Best=1.e6f;
            for(int I=Ambients;I<VoiceCount;++I)
            {
                auto& Voice=Voices[I];
                if(Voice.Id==-1){Index=I;break;}
                float Importance=(Voice.Left+Voice.Right)*float(1.-Voice.Cursor/Clips[Voice.Id].Frames);
                if(Importance<Best){Index=I;Best=Importance;}
            }
            if(Index<0)return;
        }
        FVoice& Ch=Voices[Index];
        if(!Repeat||Ch.Id!=Cmd.Id)
        {
            Ch={};Ch.Id=Cmd.Id;
            Ch.Delay=Cmd.Delay;
            Ch.L=Repeat?0:Cmd.L;Ch.R0=Repeat?0:Cmd.R0;Ch.Speed=Cmd.Speed;
        }
        Ch.Left=Cmd.L;Ch.Right=Cmd.R0;Ch.Target=Cmd.Speed;
        Ch.Open=FMath::Clamp(Cmd.Open,.02f,1.f);
    }
    void MixBlock(float* Out,int Samples)
    {
        const double Started=FPlatformTime::Seconds();
        FMemory::Memzero(Out,Samples*sizeof(float));
        uint32 W=Written.load(std::memory_order_acquire),R0=Read.load(std::memory_order_relaxed);
        while(R0!=W)
        {
            Apply(Queue[R0%Capacity]);
            ++R0;
        }
        Read.store(R0,std::memory_order_release);
        for(int I=0;I<VoiceCount;++I)
        {
            auto& Ch=Voices[I];
            if(Ch.Id<0)continue;
            const auto& Clip=Clips[Ch.Id];
            const bool Repeat=I<Ambients;
            if(Repeat&&Ch.Left+Ch.Right<.00005f&&Ch.L+Ch.R0<.00005f)
            {
                Ch.Cursor=FMath::Fmod(Ch.Cursor+double(Samples/2)*Ch.Target,double(Clip.Frames));
                Ch.Speed=Ch.Target;continue;
            }
            const float K=I<2?.000064f:I<12?.000286f:.00075f;
            int Skip=FMath::Min(Ch.Delay,Samples/2);
            Ch.Delay-=Skip;
            int Stereo=Clip.Channels==2?1:0;
            const float SpeedK=.00062f;
            for(int S=Skip*2;S+1<Samples;S+=2)
            {
                int Frame=int(Ch.Cursor);
                if(Frame>=Clip.Frames)
                {
                    if(!Repeat){Ch.Id=-1;break;}
                    Ch.Cursor-=Clip.Frames;
                    Frame=int(Ch.Cursor);
                }
                int Next=Frame+1<Clip.Frames?Frame+1:Repeat?0:Frame;
                float Frac=float(Ch.Cursor-Frame);
                const int16* A=Clip.Data+Frame*Clip.Channels;
                const int16* B=Clip.Data+Next*Clip.Channels;
                float Left=(float(A[0])+(B[0]-A[0])*Frac)*(1.f/32768.f);
                float Right=Stereo?(float(A[1])+(B[1]-A[1])*Frac)*(1.f/32768.f):Left;
                Ch.X+=Ch.Open*(Left-Ch.X);Ch.Y+=Ch.Open*(Right-Ch.Y);
                Out[S]+=Ch.X*Ch.L;Out[S+1]+=Ch.Y*Ch.R0;
                Ch.L+=K*(Ch.Left-Ch.L);Ch.R0+=K*(Ch.Right-Ch.R0);
                Ch.Speed+=SpeedK*(Ch.Target-Ch.Speed);Ch.Cursor+=Ch.Speed;
            }
        }
        for(int I=0;I<Samples;++I)
        {
            Master+=.00119f*(Goal-Master);
            float A=Master*Out[I];
            // Transparent up to the knee, with a gentle ceiling during multiple impacts.
            float Amp=FMath::Abs(A);
            if(Amp>.67f)
            {
                float Over=Amp-.67f;
                A=FMath::CopySign(.67f+Over/(1.f+Over*3.47f),A);
            }
            Out[I]=A;
        }
        uint32 Cost=static_cast<uint32>((FPlatformTime::Seconds()-Started)*1.e6);
        TotalUs.fetch_add(Cost,std::memory_order_relaxed);
        if(Cost>PeakUs.load(std::memory_order_relaxed))PeakUs.store(Cost,std::memory_order_relaxed);
        if(Cost>uint32(500000.*Samples/OutputRate))Slow.fetch_add(1,std::memory_order_relaxed);
        Blocks.fetch_add(1,std::memory_order_relaxed);
    }
};
}
void URiptideWave::Attach(const TSharedPtr<Tide::FBus,ESPMode::ThreadSafe>& InBus)
{
    Bus=InBus;
    Duration=INDEFINITELY_LOOPING_DURATION;
    NumChannels=2;
    NumSamplesToGeneratePerCallback=1024;
    SampleByteSize=sizeof(float);
    bLooping=true;bCanProcessAsync=true;
    VirtualizationMode=EVirtualizationMode::PlayWhenSilent;
    SetSampleRate(32000);
}
int32 URiptideWave::OnGeneratePCMAudio(TArray<uint8>& OutAudio,int32 NumSamples)
{
    OutAudio.SetNumUninitialized(NumSamples*sizeof(float),EAllowShrinking::No);
    Bus->MixBlock(reinterpret_cast<float*>(OutAudio.GetData()),NumSamples);
    return NumSamples;
}

namespace Tide
{
void FMatch::AudioInit()
{
    bool Probe=FParse::Param(FCommandLine::Get(),TEXT("TideAudioAudit"));
    if(!Probe&&FParse::Param(FCommandLine::Get(),TEXT("NoSound")))return;
    Bus=MakeShared<FBus,ESPMode::ThreadSafe>();
    if(!Bus->Load())
    {
        UE_LOG(LogTemp,Error,TEXT("RIPTIDE could not read sound bank"));Bus.Reset();return;
    }
    auto* Wave=NewObject<URiptideWave>(Owner);
    Wave->Attach(Bus);
    Owner->Resources.Add(Wave);
    Bus->Volume(Options.Volume);
    if(Probe)
    {
        TArray<uint8> Out;
        TArray<float> Mix;
        Mix.Reserve(42*OutputRate*2);
        Bus->Play(TEXT("crossing"),.455f,1,0,1,0,0);
        Bus->Play(TEXT("drive"),.32f,1,0,1,0,1);
        Bus->Play(TEXT("cabin"),.28f,1,0,1,0,2);
        for(int I=0;I<3170;++I)
        {
            if(I==123)Bus->Play(TEXT("launch"),.91f);
            if(I==135)Bus->Play(TEXT("cabin"),0,1,0,1,0,2);
            if(I==128)Bus->Play(TEXT("air"),.23f,1,0,1,0,3);
            if(I==254)Bus->Play(TEXT("canopy"),.91f);
            if(I==250)Bus->Play(TEXT("air"),0,1,0,1,0,3);
            if(I==292)Bus->Play(TEXT("land"),.9f);
            if(I==320)Bus->Play(TEXT("equip"),.85f);
            if(I>=350&&I<400&&I%6==0)Bus->Play(TEXT("surge"),.91f);
            if(I==425)Bus->Play(TEXT("cell"),.81f);
            if(I==539)Bus->Play(TEXT("breaker"),.94f,1.f,-.29f);
            if(I==627)Bus->Play(TEXT("prism"),.86f,1.f,.31f);
            if(I==774)Bus->Play(TEXT("vortex"),.86f);
            if(I==816)Bus->Play(TEXT("blast"),.77f);
            if(I==842)Bus->Play(TEXT("confirm"),.89f);
            if(I==913)Bus->Play(TEXT("loop"),.91f);
            if(I==934)Bus->Play(TEXT("skip"),.56f,1.08f,-.41f);
            if(I==967)Bus->Play(TEXT("flyby"),.43f,.96f,.45f);
            if(I==974)Bus->Play(TEXT("catch"),.84f,1.17f);
            if(I==997)Bus->Play(TEXT("steamloop"),.24f,.94f,.31f,1.f,0,21);
            if(I==1065)Bus->Play(TEXT("geyser"),1.23f);
            if(I==1087)Bus->Play(TEXT("air"),.23f,1.17f,0.f,1.f,0,3);
            if(I==1098)Bus->Play(TEXT("steamloop"),0,.94f,.31f,1.f,0,21);
            if(I==1239)Bus->Play(TEXT("canopy"),.85f);
            if(I==1249)Bus->Play(TEXT("air"),.02f,.9f,0.f,1.f,0,3);
            if(I==1292)Bus->Play(TEXT("victory"),.83f);
            if(I>=350&&I<400&&I%6==0)Bus->Play(TEXT("tick_surge"),.48f);
            if(I==539)Bus->Play(TEXT("tick_breaker"),.73f);
            if(I==627)Bus->Play(TEXT("tick_prism"),.73f);
            if(I==774)Bus->Play(TEXT("tick_vortex"),.73f);
            if(I==913)Bus->Play(TEXT("tick_loop"),.73f);
            if(I==1552)
            {
                Bus->Play(TEXT("crossing"),.089f,1,0,1,0,0);
                Bus->Play(TEXT("drive"),.035f,1,0,1,0,1);
                Bus->Play(TEXT("splatter"),.264f,1.047f,0,1,0,25);
                Bus->Play(TEXT("thunder"),.87f,1.08f,-.41f,1.f,.68f);
            }
            if(I>=1552&&I<=1950)
            {
                float Phase0=float(I-1552)/398.f;
                float Amplitude=FMath::Square(FMath::Sin(Phase0*UE_PI));
                Bus->Play(TEXT("whirlwind"),Amplitude*.477f,.87f+.16f*Amplitude,Phase0*1.6f-.8f,1.f,0,24);
            }
            if(I==1740)Bus->Play(TEXT("thermal"),1.01f);
            if(I==1951)Bus->Play(TEXT("splatter"),0,1,0,1,0,25);
            if(I==1984)Bus->Play(TEXT("transfer"),.81f);
            if(I==2073)Bus->Play(TEXT("lock"),.7f);
            if(I==2098)Bus->Play(TEXT("adjust"),.52f);
            if(I==2141)Bus->Play(TEXT("view_surge"),.81f);
            if(I==2203)Bus->Play(TEXT("view_breaker"),.81f);
            if(I==2265)Bus->Play(TEXT("view_prism"),.81f);
            if(I==2327)Bus->Play(TEXT("view_vortex"),.81f);
            if(I==2389)Bus->Play(TEXT("view_loop"),.81f);
            if(I==2451)Bus->Play(TEXT("settle"),.64f);
            if(I==2536)Bus->Play(TEXT("survey"),.249f,.96f,-.21f,1,0,26);
            if(I==2593)Bus->Play(TEXT("horn"),.51f,.981f,-.39f,1,.08f);
            if(I==2774)Bus->Play(TEXT("bow_spray"),.287f,1.06f,.66f,1,0,27);
            if(I==2830)Bus->Play(TEXT("survey"),0,1,0,1,0,26);
            if(I==2958)Bus->Play(TEXT("bow_spray"),0,1,0,1,0,27);
            if(I==3007)Bus->Play(TEXT("grip"),.68f,.92f);
            if(I==3011)Bus->Play(TEXT("grip"),.54f,1.14f);
            if(I==3016)Bus->Play(TEXT("pull"),.63f);
            if(I==3058)Bus->Play(TEXT("aid"),.66f,.97f);
            Wave->OnGeneratePCMAudio(Out,1024);
            Mix.Append(reinterpret_cast<const float*>(Out.GetData()),1024);
        }
        TArrayView<const uint8> Bytes(reinterpret_cast<const uint8*>(Mix.GetData()),Mix.Num()*sizeof(float));
        FString Root=FPaths::ProjectDir();
        FParse::Value(FCommandLine::Get(),TEXT("TideRoot="),Root);
        FFileHelper::SaveArrayToFile(Bytes,*(Root/TEXT("Saved/Tests/audit.f32")));
        UE_LOG(LogTemp,Display,TEXT("RIPTIDE offline audio test %d samples"),Mix.Num());
        Bus->Stop();
        return;
    }
    bool Silent=FParse::Param(FCommandLine::Get(),TEXT("TideSilentDevice"));
    Speaker=UGameplayStatics::SpawnSound2D(Owner,Wave,Silent?.00001f:1.f,1.f,.0f,nullptr,false,false);
    if(Speaker)
    {
        Owner->Resources.Add(Speaker);
        Speaker->bIsUISound=true;
    }
}
void FMatch::AudioStop()
{
    if(Speaker)
    {
        Speaker->Stop();
        Speaker=nullptr;
    }
    if(Bus)
    {
        uint32 Total=Bus->Blocks.load();
        UE_LOG(LogTemp,Display,TEXT("RIPTIDE audio rendered %u buffers mean=%.1fus peak=%uus late=%u"),Total,
            double(Bus->TotalUs.load())/FMath::Max<uint32>(1u,Total),Bus->PeakUs.load(),Bus->Slow.load());
        Bus.Reset();
    }
}
void FMatch::Sound(FName Key,V Pos,double Gain,double Speed,bool Local)
{
    if(!Bus||SkipDraw)return;
    V Offset=Pos-Look.P;
    double D=Offset.Size();
    const bool Horn=Key==TEXT("horn");
    const bool Thunder=Key==TEXT("thunder");
    const bool Ocean=Key==TEXT("breach")||Key==TEXT("spout");
    const bool Loud=Key==TEXT("blast")||Key==TEXT("collapse")||Key==TEXT("vortex")||Key==TEXT("prism");
    const bool Shot=Loud||Key==TEXT("surge")||Key==TEXT("breaker")||Key==TEXT("loop")||Key==TEXT("geyser");
    const bool Walk=Key==TEXT("step_metal")||Key==TEXT("step_dirt")||Key==TEXT("grip")||Key==TEXT("pull");
    const bool Metal=Key==TEXT("metal")||Key==TEXT("crash")||Key==TEXT("tree");
    float Pan=0.,Open=1.,Delay=0.;
    if(!Local)
    {
        double Reach=Horn?1390.:Thunder?2750.:Ocean?544.:Loud?490.:Shot?281.:Walk?29.:Metal?121.:73.;
        if(D>Reach)return;
        if(!Walk&&D>8.)
        {
            double* Last=Bus->Played.Find(Key);
            if(Last&&Real-*Last<(Metal?.079:Shot?.022:.046))return;
            Bus->Played.Add(Key,Real);
        }
        V Relative=Look.Angles.UnrotateVector(Offset.GetSafeNormal());
        Pan=float(FMath::Clamp(Relative.Y*.91,-.91,.91));
        double Decay=Horn?219.:Thunder?1290.:Ocean?106.:Loud?26.:Shot?17.:Walk?5.36:12.41;
        Gain*=Step(Reach,Reach*.64,D)*Decay/(Decay+FMath::Max(0.,D-2.));
        if(Gain<.012)return;
        Open=FMath::Clamp(1.-.73*Sat(D/(.48*Reach))-.29*FMath::Max(0.,-Relative.X),.14,1.);
        if(!Thunder&&D>4.&&D<111.&&!Clear(Look.P,Pos+Z(.29)))
        {
            Open*=.36;Gain*=.59;
        }
        Delay=Horn?D/343.:Thunder?FMath::Clamp(D/343.,.058,6.6):Ocean?D*.00181:Shot?FMath::Min(.49,D*.00177):.0;
    }
    if(Local&&Shot&&Watch().Vehicle!=-1)Gain*=.81;
    if(Local&&Key==TEXT("hit"))
    {
        auto* Last=Bus->Played.Find(Key);
        if(Last&&Real-*Last<.042)return;
        Bus->Played.Add(Key,Real);
    }
    if(Key==TEXT("hit")||Key==TEXT("confirm"))Gain*=.91;
    if(Look.P.Z<-.01&&Key!=TEXT("submerge")&&Key!=TEXT("resurface"))
    {
        Open*=Local?.29f:.081f;
        Gain*=Local?.82:.61;
    }
    Bus->Play(Key,float(Gain),float(Speed),Pan,Open,Delay);
}
void FMatch::AudioTick()
{
    if(!Bus||Real<AudioAt)return;
    AudioAt=Real+.029;
    auto& A=Watch();
    bool Cabin=A.State==EState::Flight;
    bool Air=A.State==EState::Dive||A.State==EState::Chute;
    double Altitude=FMath::Max(.0,Look.P.Z-FMath::Max(0.,Height(Look.P)));
    double Sea=Step(15.,.0,Look.P.Z);
    double Wind=Sat((A.Velocity.Size()-.5)/51.);
    double Action=FMath::Max(Step(4.5,.1,Time-A.LastShot),Step(3.9,.2,Time-A.LastHit));
    bool Result=Ended||!Player().Alive();
    double Score=Result?.052:Cabin?.78:Air?.59:Phase>=4?.34:.123;
    double Race=Result?.04:Cabin?.64:Air?.57:.04+.27*Action+(Phase>=4?.26:.0);
    double Storm=Step(-36.,.0,V::Dist2D(A.P,Center)-Radius);
    double Surface=Step(78.,11.,Altitude);
    double Damp0=(1.-Action*.34)*(UI.Paused?.22:1.);
    Bus->Volume(float(Options.Volume));
    double Wet=Step(.025,-.37,Look.P.Z);
    auto Loop=[&](int Id,const TCHAR* Cue,double Gain,double Speed=1.,double Pan=0.)
    {
        double Below=Id==19?0.:Wet;
        Bus->Play(Cue,float(Gain*(1.-Below*(Id<2?.36:.75))),float(Speed),float(Pan),float(1.-Below*.931),0.f,Id);
    };
    Loop(0,TEXT("crossing"),Score*Options.Music*Damp0);
    Loop(1,TEXT("drive"),Race*Options.Music*Damp0);
    Loop(2,TEXT("cabin"),Cabin?.238*Damp0:.0,1.0+.005*FMath::Sin(Real));
    Loop(3,TEXT("air"),(Cabin?.038:.017+Wind*.23)*(Air?1.:.65)*Damp0,.86+.31*Wind);
    Loop(4,TEXT("canopy_rush"),A.Chute*.154*Damp0,.94+.15*Wind);
    Loop(5,TEXT("wash"),Sea*(.176+Wind*.19)*Damp0);
    Loop(6,TEXT("breeze"),Surface*.071*Damp0);
    Loop(7,TEXT("storm_wind"),Storm*.235*Damp0,.84+.061*Phase);
    Loop(8,TEXT("foliage"),Surface*(1.-Sea)*.051*Damp0,.92);
    double Gains[10]={},Pans[10]={},Pitch[10]={1,1,1,1,1,1,1,1,1,1};
    for(int I=0;I<Rides.Num();++I)
    {
        auto& U=Rides[I];
        if(!U.Active||U.Driver==-1)continue;
        V Offset=U.P-Look.P;
        double Distance=Offset.Size();
        bool First=U.Driver==Focus;
        if(!First&&Distance>118.)continue;
        int Slot=int(U.Kind)+(First?0:5);
        double Speed=Sat(FMath::Abs(U.Speed)/(U.Kind==EVehicle::Jet?58.:U.Kind==EVehicle::Ray?46.:U.Kind==EVehicle::Boat?44.:U.Kind==EVehicle::Bike?51.:34.));
        double Gain=First?.241+Speed*.11:.288*Step(118.,42.,Distance)/(1.+Distance*.065);
        if(Gain*Damp0<=Gains[Slot])continue;
        Gains[Slot]=Gain*Damp0;
        Pitch[Slot]=(U.Kind==EVehicle::Ray?.79+.72*Speed+U.Bound*.094:U.Kind==EVehicle::Jet?.93+.29*Speed:U.Kind==EVehicle::Bike?.63+1.23*Speed:.69+.78*Speed)+.076*FMath::Abs(U.Thrust);
        Pans[Slot]=First?.0:Look.Angles.UnrotateVector(Offset.GetSafeNormal()).Y*.84;
    }
    const TCHAR* Engines[]={TEXT("jackal"),TEXT("manta"),TEXT("kite"),TEXT("dart"),TEXT("ray")};
    for(int Slot=0;Slot<10;++Slot)Loop(9+Slot,Engines[Slot%5],Gains[Slot],Pitch[Slot],Pans[Slot]);
    if(!Cabin&&Time<52.)
    {
        V Offset=Plane-Look.P;
        double Distance=Offset.Size();
        Loop(19,TEXT("cabin"),Damp0*Step(387.,9.,Distance)*.39,.85,Look.Angles.UnrotateVector(Offset.GetSafeNormal()).Y*.78);
    }
    else Loop(19,TEXT("cabin"),0.);
    if(Freight.InRange(Time))
    {
        V Offset=Freight.Pose(Time).GetLocation()-Look.P;
        V Next=Freight.Pose(Time+.1).GetLocation()-Look.P;
        double Distance=Offset.Size();
        double Approach=FMath::Clamp((Distance-Next.Size())*10.,-68.,68.);
        double Gain=Step(936.,87.,Distance)*.54*Damp0;
        Loop(20,TEXT("halcyon"),Gain,.96+Approach*.0026,Look.Angles.UnrotateVector(Offset.GetSafeNormal()).Y*.84);
    }
    else Loop(20,TEXT("halcyon"),0.);
    Loop(21,TEXT("deep"),.31*Wet*Damp0,.96+.057*Wind);
    double RollGain=0.,RollSpeed=1.,RollPan=0.;
    for(const auto& Line:Cables)if(Line.Working)for(const auto& Pod:Line.Car)
    {
        V D=Pod.Body.GetTranslation()+Z(3.47)-Look.P;
        double Speed=Sat(FMath::Abs(Pod.Speed)/FCableWay::Cruise);
        double Gain=Step(92.,3.,D.Size())*(.015+.166*Speed);
        if(Gain<=RollGain)continue;
        RollGain=Gain;
        RollSpeed=.65+.5*Speed;
        RollPan=Pod.Passenger==Focus?.0:Look.Angles.UnrotateVector(D.GetSafeNormal()).Y*.84;
    }
    Loop(22,TEXT("sky_rail"),RollGain*Damp0,RollSpeed,RollPan);
    if(Parts.IsValidIndex(SpringPart)&&Parts[SpringPart].Active)
    {
        V D=SpringPoint-Look.P;
        double Steam=Step(120.,6.,D.Size())*(.046+.25/(1.+.09*D.Size()));
        Loop(23,TEXT("steamloop"),Steam*Damp0,.941+.057*FMath::Cos(Time*.913),
             Look.Angles.UnrotateVector(D.GetSafeNormal()).Y*.63);
    }
    else Loop(23,TEXT("steamloop"),.0);
    V Funnel=Spout.At+Spout.Shear*Sat((Look.P.Z-Spout.At.Z)/426.)-Look.P;
    double Dist=Funnel.Size2D();
    double Spin=Spout.Strength*Step(674.,12.,Dist);
    double Core=Step(98.,9.,Dist)*Spout.Strength;
    double Pan=Look.Angles.UnrotateVector(Funnel.GetSafeNormal2D()).Y*Step(8.,48.,Dist)*.83;
    double Shift=FMath::Clamp((A.Velocity|Funnel.GetSafeNormal2D())/337.,-.09,.09);
    bool Shelter=Cabin||(UI.FirstDrive&&A.Vehicle>=0&&Rides[A.Vehicle].Kind!=EVehicle::Bike)||
        (Scene.Rain>.02&&Cast(Look.P+Z(.23),V::UpVector,25.,-2,false).Hit);
    double Occlusion=Shelter?.43:1.;
    Loop(24,TEXT("whirlwind"),Damp0*Occlusion*(.19*Spin+.294*Core),.87+.16*Core+Shift,Pan);
    Loop(25,TEXT("splatter"),Damp0*Occlusion*Scene.Rain*(.248+.12*Core),Shelter?.64:1.04+.069*Wind);
    const auto& Vessel=Helios;
    double Hum=.0,Surge=.0,EnginePan=.0,SplashPan=.0,Rate=1.;
    if(Vessel.Valid())
    {
        double Push=Sat(Vessel.Speed/Vessel.Pace);
        V ToEngine=Vessel.World(V(-16.,.0,2.34))-Look.P;
        double Range=ToEngine.Size();
        if(Range<374.)
        {
            EnginePan=Look.Angles.UnrotateVector(ToEngine.GetSafeNormal2D()).Y*Step(3.,41.,Range)*.87;
            Hum=Step(369.,29.,Range)*(.026+.13*Push)*57./(57.+Range);
            Rate=.65+.4*Push+FMath::Clamp(((A.Velocity-Vessel.Velocity)|ToEngine.GetSafeNormal())/341.,-.086,.086);
            V Nearest=ToEngine*100.;
            for(V Socket:Vessel.Foam)
            {
                V From=Vessel.World(Socket)-Look.P;
                if(From.SizeSquared()<Nearest.SizeSquared())Nearest=From;
            }
            for(V Socket:Vessel.Wake)
            {
                V From=Vessel.World(Socket)-Look.P;
                if(From.SizeSquared()<Nearest.SizeSquared())Nearest=From;
            }
            SplashPan=Look.Angles.UnrotateVector(Nearest.GetSafeNormal()).Y*.84;
            Surge=Step(81.,3.,Nearest.Size())*(.04+Push*.222)*Occlusion;
        }
    }
    Loop(26,TEXT("survey"),Hum*Damp0,Rate,EnginePan);
    Loop(27,TEXT("bow_spray"),Surge*Damp0,.87+.19*Rate,SplashPan);

}
}
