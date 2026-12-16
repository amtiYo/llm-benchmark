#pragma once
#include "TideWorld.h"
#include "Misc/FileHelper.h"

namespace Tide
{
// Additional measurements for unattended full matches. A stalled pilot is
// one that is neither moving out of a three-metre circle nor in a fight.
// Report both this pessimistic measure and the time without a single shot.
struct FTrialData
{
    struct FRow
    {
        V Center=V::ZeroVector,Landing=V::ZeroVector,Stick=V::ZeroVector;
        double Land=-1.,KitAt=-1.,Fired=-1.,LastAction=0.,LastProgress=0.;
        double Slow=0.,Longest=0.,NoAction=0.,Out=0.,InsideRide=0.,OnStairs=0.,Seek=0.;
        int32 Gear=-1,Victims=0,Seen=0,LastEnemy=-1,UnitMask=0,Stalls=0,BadItem=-1;
        int32 OnDeck=0;double Boarded=.0,Nearest=1.e7;
        FString Site;
        void Observe(const FMatch& M,const FPilot& P,int Index,bool Verbose)
        {
            if(!P.Alive()||P.State==EState::Flight)return;
            if(P.Held().Id!=-1&&KitAt<0.){KitAt=M.Time;Gear=P.Held().Id;}
            if(P.Shots>0&&Fired<0.)Fired=M.Time;
            if(P.Tram>=0){UnitMask|=32;InsideRide+=M.Dt;}
            if(P.Vehicle>=0)
            {
                UnitMask|=1<<int(M.Rides[P.Vehicle].Kind);
                InsideRide+=M.Dt;
            }
            if(P.State!=EState::Ground&&P.Vehicle==-1)return;
            if(Land<0.)
            {
                Land=LastProgress=LastAction=M.Time;
                Center=Landing=P.P;
                double Dist=1.e7;
                for(const auto& S:M.Sites)
                {
                    double D=V::DistSquared2D(P.P,S.Pos);
                    if(D<Dist){Site=S.Name;Dist=D;}
                }
            }
            if(M.Helios.Valid())
            {
                const auto& H=M.Helios;
                V Relative=H.OnBoard(P.P);
                Nearest=FMath::Min(Nearest,V::Dist2D(H.At,P.P));
                if(Relative.Z>3.9&&FHelios::AboveDeck(Relative))
                {
                    if(M.Time-Land<.1)OnDeck=1;
                    Boarded+=M.Dt;
                }
            }
            if(P.Enemy>=0&&M.Time-P.Seen<.34)
            {
                ++Seen;
                if(P.Enemy!=LastEnemy){LastEnemy=P.Enemy;++Victims;}
            }
            if(P.OnStair)OnStairs+=M.Dt;
            if(P.Interest>=0)Seek+=M.Dt;
            if(V::DistSquared2D(P.P,M.Center)>M.Radius*M.Radius)Out+=M.Dt;
            if(M.Time-P.LastShot<.2||M.Time-P.LastHit<.2)LastAction=M.Time;
            NoAction=FMath::Max(NoAction,M.Time-LastAction);
            if(V::DistSquared(P.P,Center)>9.||M.Time-LastAction<1.5||P.Med>0.)
            {
                Center=P.P;LastProgress=M.Time;
            }
            double Stopped=M.Time-LastProgress;
            if(Stopped>3.)Slow+=M.Dt;
            if(Stopped>=8.&&Stopped<8.+M.Dt)++Stalls;
            if(Verbose&&Stopped>=8.&&Stopped<8.+M.Dt)
            {
                FString Obstacles;
                TArray<int32> Close;
                M.Collect(P.P,1.51,Close);
                for(int B:Close)
                {
                    const auto& Box=M.Boxes[B];
                    const auto& Piece=M.Parts[Box.Part];
                    double H=Box.Center.Z+Box.Ext.Z-P.P.Z;
                    if(H<-.6||Box.Center.Z-Box.Ext.Z>P.P.Z+2.01)continue;
                    V D=Local(P.P-Box.Center,Box.Axis);
                    Obstacles+=FString::Printf(TEXT(" %s@(%.1f,%.1f,h%.2f)%.1fx%.1f"),*Piece.Slot.Key.ToString(),D.X,D.Y,H,Box.Ext.X,Box.Ext.Y);
                }
                V Way=P.Route.IsEmpty()?P.Goal:P.Route.Last();
                V G=P.Goal-P.P;
                UE_LOG(LogTemp,Display,TEXT("STALL %d/%d %.1f xyz %.2f %.2f %.2f aim %.2f %.2f %.2f path(%d) %.2f %.2f held %d score %.1f item %d vehicle %d/%d stairs %d wet %d %s"),
                    M.Seed,Index,M.Time,P.P.X,P.P.Y,P.P.Z,G.X,G.Y,G.Z,P.Route.Num(),Way.X-P.P.X,Way.Y-P.P.Y,
                    P.Held().Id,P.Stuck,P.Interest,P.SeekVehicle,P.Vehicle,P.Stair,P.Wet,*Obstacles);
            }
            if(Stopped>Longest)
            {
                Longest=Stopped;Stick=Center;BadItem=P.Interest;
            }
        }
    };
    FRow Rows[Pilots];
    void Observe(const FMatch& M,bool Verbose)
    {
        for(int I=0;I<M.Agents.Num();++I)Rows[I].Observe(M,M.Agents[I],I,Verbose);
    }
    void Report(const FMatch& M,FString& Out)const
    {
        if(Out.IsEmpty())Out=TEXT("seed,id,style,skill,site,lx,ly,land,end,rank,kills,hits,damage,shots,caches,first,delay,fired,travel,victims,sight,slow,longest,stalls,quiet,out,ride,types,steps,seek,down,x,y,z,item,road,deck,boarded,nearship\n");
        for(int I=0;I<M.Agents.Num();++I)
        {
            const auto& P=M.Agents[I];
            const auto& D=Rows[I];
            Out+=FString::Printf(TEXT("%d,%d,%d,%.3f,%s,%.1f,%.1f,%.2f,%.2f,%d,%d,%d,%.2f,%d,%d,%d,%.2f,%.2f,%.1f,%d,%.2f,%.2f,%.2f,%d,%.2f,%.2f,%.2f,%d,%.2f,%.2f,%d,%.1f,%.1f,%.1f,%d,%.1f,%d,%.2f,%.1f\n"),
                M.Seed,I,P.Style,P.Skill,*D.Site,D.Landing.X,D.Landing.Y,D.Land,P.Alive()?M.Time:P.Down,P.Rank,
                P.Kills,P.Hits,P.Damage,P.Shots,P.Caches,D.Gear,D.KitAt>=0.?D.KitAt-D.Land:-1.,
                D.Fired>=0.?D.Fired-D.Land:-1.,P.Travel,D.Victims,D.Seen*M.Dt,D.Slow,D.Longest,D.Stalls,D.NoAction,
                D.Out,D.InsideRide,D.UnitMask,D.OnStairs,D.Seek,P.Alive()?-2:P.LostTo,D.Stick.X,D.Stick.Y,D.Stick.Z,D.BadItem,P.DistanceOnRoad,D.OnDeck,D.Boarded,D.Nearest);
        }
    }
};
}
