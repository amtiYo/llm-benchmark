#include "FieldMix.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

bool FAudioPass::Load()
{
    const auto File=FPaths::ProjectContentDir()/TEXT("Soundbank/Breakwater.bwa");
    if(!FFileHelper::LoadFileToArray(Samples,*File) || Samples.Num()<16) return false;
    auto ReadNumber=[&](int32 Byte)
    {
        uint32 Value=0;
        FMemory::Memcpy(&Value,&Samples[Byte],4);
        return Value;
    };
    if(FMemory::Memcmp(Samples.GetData(),"BWA2",4)!=0 || ReadNumber(8)!=64) return false;
    const int32 Count=int32(ReadNumber(4));
    if(Count<1 || Count>8192 || Samples.Num()<16+Count*64) return false;
    Takes.Reserve(Count);
    for(int32 I=0;I<Count;++I)
    {
        int32 At=16+I*64;
        if(Samples[At+47]!=0) return false;
        int32 Offset=int32(ReadNumber(At+48));
        int32 Length=int32(ReadNumber(At+52));
        int32 N=int32(ReadNumber(At+56));
        int32 Frequency=int32(ReadNumber(At+60));
        if(Offset<16+Count*64 || (Offset&1) || Length<2 || N<1 || N>2 || Frequency<8000 ||
           Frequency>96000 || Offset+2ll*Length*N>Samples.Num()) return false;
        FName Name(ANSI_TO_TCHAR(reinterpret_cast<const char*>(Samples.GetData()+At)));
        Takes.Add(Name,{reinterpret_cast<const int16*>(Samples.GetData()+Offset),Length,N,float(Frequency)});
    }
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Soundbank %d clips, %.2f MiB"),Takes.Num(),Samples.Num()/1048576.);
    return true;
}

UFieldMixComponent::UFieldMixComponent(const FObjectInitializer& Init):Super(Init)
{
    NumChannels=2;
    PreferredBufferLength=1024;
    bAllowSpatialization=false;
    bOverrideAttenuation=false;
    bIsUISound=true;
    bStopWhenOwnerDestroyed=true;
    bAutoActivate=false;
}
ISoundGeneratorPtr UFieldMixComponent::CreateSoundGenerator(const FSoundGeneratorInitParams& InParams)
{
    if(!Channel) return MakeShared<FSoundGeneratorNull,ESPMode::ThreadSafe>();
    return MakeShared<FFieldMixer,ESPMode::ThreadSafe>(Channel,InParams.SampleRate);
}
float FVoiceHead::Cost() const
{
    if(!Emit.Clip) return -1;
    const float Hold=Emit.Loop>=0?(Wanted?.7f:.05f):0;
    const float Age=Cursor/Emit.Clip->Frames;
    return Hold+(Emit.Menu?.28f:0.f)+Emit.Volume*(Emit.Loop>=0?1.f:FMath::Pow(1-Age,3.f))*(Delay>0?.47f:1.f);
}
FFieldMixer::FFieldMixer(FAudioPassRef SourceChannel,float Frequency)
    : Channel(MoveTemp(SourceChannel)),Rate(Frequency>7999?Frequency:48000)
{
    const int Sizes[]={1307,1721,2377,3257};
    for(int32 K=0;K<4;++K) Chamber[K].Length=FMath::Clamp(FMath::RoundToInt(Sizes[K]*Rate/48000),273,4103);
}

void FFieldMixer::Dispatch(const FAudioFrame& Frame)
{
    Ear=Frame.Ear;
    RightAxis=Frame.Right;
    Sight=Frame.Look;
    Room=Frame.Room;
    Shock=Frame.Shock;
    Music=Frame.MusicLevel;
    Level=Frame.Volume;
    Paused=Frame.Paused;
    for(auto& Voice:Voices) Voice.Wanted=false;
    for(int32 I=0;I<Frame.Count;++I)
    {
        const auto& Event=Frame.Events[I];
        if(!Event.Clip || Event.Volume<.0005f) continue;
        FVoiceHead* Slot=nullptr;
        if(Event.Loop>=0)
        {
            for(auto& V:Voices)
                if(V.Emit.Loop==Event.Loop && V.Emit.Clip==Event.Clip) { Slot=&V;break; }
            if(Slot)
            {
                Slot->Wanted=true;
                Slot->Emit=Event;
                continue;
            }
        }
        else ++Shots;
        for(auto& V:Voices) if(!V.Emit.Clip) {Slot=&V;break;}
        if(!Slot)
        {
            float Lowest=(Event.Loop>=0 || Event.Menu)?1.f:Event.Volume;
            for(auto& V:Voices)
            {
                const float Priority=V.Cost();
                if(Priority<Lowest){Lowest=Priority;Slot=&V;}
            }
            ++Dropped;
            if(!Slot) continue;
        }
        *Slot=FVoiceHead();
        Slot->Emit=Event;
        Slot->Wanted=true;
        Slot->Cursor=Event.Offset*Event.Clip->Frames;
        Slot->Delay=FMath::Max(0,FMath::RoundToInt(Event.Wait*Rate));
        Slot->Rate=Event.Pitch*Event.Clip->Frequency/Rate;
    }
}

namespace MixMath
{
inline float ReadPCM(const FSoundTake& Clip,double P,int32 Side,bool Repeat)
{
    if(P<0)
    {
        if(!Repeat) return 0;
        P+=Clip.Frames;
        if(P<0) return 0;
    }
    const int32 K=int32(P);
    const int32 To=(K+1==Clip.Frames)?(Repeat?0:K):K+1;
    const float A=Clip.Samples[K*Clip.Channels+Side];
    const float B=Clip.Samples[To*Clip.Channels+Side];
    return (A+float(P-K)*(B-A))*(1.f/32768.f);
}
inline float Limit(float V)
{
    // Transparent to isolated shots. The knee only catches stacked impulses.
    float A=FMath::Abs(V);
    if(A<.72f) return V;
    A=.72f+.25f*(A-.72f)/(A-.47f);
    return V>0?A:-A;
}
}

void FFieldMixer::Source(FVoiceHead& V,float* Stereo,float* Echo,int32 Frames)
{
    const FAudioEvent& E=V.Emit;
    const auto& Clip=*E.Clip;
    const bool Repeat=E.Loop>=0;
    const bool StereoTake=Clip.Channels==2;
    const int32 Start=FMath::Min(Frames,V.Delay);
    V.Delay-=Start;
    if(Start>=Frames) return;
    float Pan=E.Balance,Back=0;
    if(!E.StaticPan)
    {
        const auto Toward=(E.Point-Ear).GetSafeNormal();
        Pan=FMath::Clamp((Toward|RightAxis)+Pan,-1.f,1.f);
        Back=FMath::Max(0.f,-(Sight|Toward));
    }
    const float TargetGain=(!Repeat || V.Wanted)?E.Volume*(E.Music?Music:1.f)*(E.Menu?1.f:Duck):0;
    const float Left=TargetGain*FMath::Sqrt((StereoTake?1.f:.64f)*FMath::Max(.067f,1.f-.932f*Pan));
    const float Right=TargetGain*FMath::Sqrt((StereoTake?1.f:.64f)*FMath::Max(.067f,1.f+.932f*Pan));
    const double Speed=FMath::Clamp(E.Pitch,.33f,2.1f)*Clip.Frequency/Rate;
    // Head shadow grows on the opposite ear. A fractional propagation
    // delay tracks head rotation and remains continuous across audio blocks.
    float Diff=E.StaticPan?0.f:.000594f*Pan*Rate;
    float Cutoff=FMath::Max(700.f,E.Filter*(1-.69f*Back));
    float FilterL=1.f-FMath::Exp((-2.f*UE_PI/Rate)*Cutoff*(1.f-.77f*FMath::Max(Pan,0.f)));
    float FilterR=1.f-FMath::Exp((-2.f*UE_PI/Rate)*Cutoff*(1.f+.77f*FMath::Min(Pan,0.f)));
    if(!V.Armed)
    {
        V.TimeDiff=Diff;
        V.AirL=FilterL;V.AirR=FilterR;
        if(!Repeat) {V.Left=Left;V.Right=Right;}
        V.Armed=true;
    }
    float Weight=1.f/(Frames-Start);
    float Ramp=Repeat?1.f-FMath::Exp(-float(Frames-Start)/(Rate*(E.Music?.14f:.039f))):1.f;
    float LStep=(Left-V.Left)*Weight*Ramp;
    float RStep=(Right-V.Right)*Weight*Ramp;
    float AirStepL=(FilterL-V.AirL)*Weight;
    float AirStepR=(FilterR-V.AirR)*Weight;
    float StepDiff=(Diff-V.TimeDiff)*Weight;
    double RateStep=(Speed-V.Rate)*Weight*(Repeat?.12:1.);
    for(int32 I=Start;I<Frames;++I)
    {
        if(V.Cursor>=Clip.Frames)
        {
            if(Repeat) V.Cursor=FMath::Fmod(V.Cursor,double(Clip.Frames));
            else
            {
                V.Emit.Clip=nullptr;
                break;
            }
        }
        const float A=MixMath::ReadPCM(Clip,V.Cursor-FMath::Max(0.f,V.TimeDiff)*V.Rate,0,Repeat);
        const float B=MixMath::ReadPCM(Clip,V.Cursor+FMath::Min(0.f,V.TimeDiff)*V.Rate,StereoTake?1:0,Repeat);
        V.HistoryL+=V.AirL*(A-V.HistoryL);
        V.HistoryR+=V.AirR*(B-V.HistoryR);
        const float OutL=V.HistoryL*V.Left,OutR=V.HistoryR*V.Right;
        Stereo[I*2]+=OutL;
        Stereo[I*2+1]+=OutR;
        Echo[I]+=(OutL+OutR)*E.Ambience*.5f;
        V.AirL+=AirStepL;
        V.AirR+=AirStepR;
        V.Left+=LStep;V.Right+=RStep;
        V.TimeDiff+=StepDiff;
        V.Cursor+=V.Rate;
        V.Rate+=RateStep;
    }
    if(Repeat && !V.Wanted && V.Left+V.Right<.00017f) V.Emit.Clip=nullptr;
}

void FFieldMixer::RenderBlock(float* Stereo,int32 Frames)
{
    float Echo[256]{};
    int32 Count=0;
    Duck=FMath::Lerp(Duck,Paused?.083f:1.f,1.f-FMath::Exp(-Frames/(Rate*.046f)));
    for(auto& Voice:Voices) if(Voice.Emit.Clip)
    {
        Source(Voice,Stereo,Echo,Frames);
        ++Count;
    }
    Maximum=FMath::Max(Count,Maximum);
    const float Filter=1.f-FMath::Exp(-2*UE_PI/Rate*FMath::Lerp(19400.f,1082.f,FMath::Sqrt(Shock)));
    const float Decay=FMath::Exp(-1.f/(Rate*.142f));
    const float HP=FMath::Exp(-2.f*UE_PI*19.f/Rate);
    for(int32 I=0;I<Frames;++I)
    {
        float Reflected=0;
        // A damped orthogonal feedback network. Concrete interiors and the
        // open sea have different early return levels and decay times.
        for(auto& Tube:Chamber)
        {
            Tube.Damp+=(Tube.Line[Tube.Index]-Tube.Damp)*(.36f+Room*.36f);
            Reflected+=Tube.Damp;
        }
        for(auto& Tube:Chamber)
        {
            Tube.Line[Tube.Index]=Echo[I]+(Tube.Damp-.5f*Reflected)*(.333f+.27f*Room);
            if(++Tube.Index>=Tube.Length) Tube.Index=0;
        }
        float Space=.41f+Room*.59f;
        float L=Stereo[2*I]+Space*(Chamber[0].Damp*.81f+Chamber[2].Damp*.39f-Chamber[3].Damp*.27f);
        float R=Stereo[2*I+1]+Space*(Chamber[1].Damp*.76f+Chamber[3].Damp*.47f-Chamber[2].Damp*.24f);
        HighPassL=L-PreviousL+HighPassL*HP;
        HighPassR=R-PreviousR+HighPassR*HP;
        PreviousL=L;PreviousR=R;
        float Power=FMath::Max(FMath::Abs(HighPassL),FMath::Abs(HighPassR));
        Peak=Power>Peak?Power:Peak*Decay;
        float Gain=Level*1.38f/FMath::Max(1.f,.566f+Peak*.72f);
        Resonance+=(Filter-Resonance)*.0019;
        DampL+=Resonance*(HighPassL-DampL);
        DampR+=Resonance*(HighPassR-DampR);
        Stereo[2*I]=MixMath::Limit(DampL*Gain);
        Stereo[2*I+1]=MixMath::Limit(DampR*Gain);
    }
}
int32 FFieldMixer::OnGenerateAudio(float* OutAudio,int32 NumSamples)
{
    FMemory::Memzero(OutAudio,NumSamples*sizeof(float));
    while(const auto* New=Channel->Read())
    {
        Dispatch(*New);
        Channel->Release();
    }
    for(int32 At=0;At<NumSamples/2;At+=256)
        RenderBlock(OutAudio+At*2,FMath::Min(256,NumSamples/2-At));
    return NumSamples;
}
