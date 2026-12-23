#include "Raid.h"
#include "RenderTimer.h"
#include "DynamicRHI.h"
#include "RHIStats.h"
#include "Misc/FileHelper.h"

// The recording path skips screenshot readbacks, records the clocks of the
// last finished render frame and defers all disk writes until the run ends.
void FRaid::CaptureFrame(double Start,double Played,double Streamed,double LastFX,float Delta)
{
    const double Done=FPlatformTime::Seconds();
    auto& Tick=Samples.AddDefaulted_GetRef();
    Tick.SimTime=Time;
    Tick.Wall=WallClock>0?(Start-WallClock)*1000:0;
    WallClock=Start;
    Tick.Delta=Delta*1000;
    Tick.Match=(Played-Start)*1000;
    Tick.World=(Streamed-Played)*1000;
    Tick.FX=(LastFX-Streamed)*1000;
    Tick.Audio=(Done-LastFX)*1000;
    Tick.Game=FPlatformTime::ToMilliseconds(GGameThreadTime);
    Tick.Render=FPlatformTime::ToMilliseconds(GRenderThreadTime);
    Tick.Present=FPlatformTime::ToMilliseconds(GSwapBufferTime);
    Tick.RHI=FPlatformTime::ToMilliseconds(GRHIThreadTime);
    Tick.Graphics=FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles());
    Tick.Draws=GNumDrawCallsRHI[0];
    Tick.Primitives=GNumPrimitivesDrawnRHI[0];
    Tick.Parts=Built.Num();
    Tick.Living=Living;
    Tick.Mode=Troops.IsValidIndex(Watching)?(Subject().Vehicle<0?int(Subject().Drop):4+int(Fleet[Subject().Vehicle].Kind())):-1;
    Tick.X=Eye.X*.01f;
    Tick.Y=Eye.Y*.01f;
    Tick.Z=Eye.Z*.01f;
    if(Samples.Num()%60==1)
    {
        auto Usage=FPlatformMemory::GetStats();
        Tick.Memory=Usage.UsedPhysical/1048576.;
        Tick.Peak=Usage.PeakUsedPhysical/1048576.;
    }
}
void FRaid::SaveMetrics()
{
    if(!Samples.Num()) return;
    FString Listing=TEXT("Frame,Time,Wall,DT,Game,Render,GPU,RHI,Swap,Play,World,FX,Audio,Draws,Tris,Parts,Alive,Mode,X,Y,Z,Memory,Peak\n");
    Listing.Reserve(153*Samples.Num()+200);
    int Seq=0;
    for(const auto& Tick:Samples)
    {
        Listing+=FString::Printf(TEXT("%d,%.4f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%d,%d,%d,%d,%d,%.2f,%.2f,%.2f,%.0f,%.0f\n"),
            ++Seq,Tick.SimTime,Tick.Wall,Tick.Delta,Tick.Game,Tick.Render,Tick.Graphics,Tick.RHI,Tick.Present,Tick.Match,
            Tick.World,Tick.FX,Tick.Audio,Tick.Draws,Tick.Primitives,Tick.Parts,Tick.Living,Tick.Mode,Tick.X,Tick.Y,Tick.Z,Tick.Memory,Tick.Peak);
    }
    const auto File=CaptureDir/(FPaths::MakeValidFileName(Test)+TEXT(".csv"));
    FFileHelper::SaveStringToFile(Listing,*File,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Profiled %d frames. %s"),Samples.Num(),*File);
}
