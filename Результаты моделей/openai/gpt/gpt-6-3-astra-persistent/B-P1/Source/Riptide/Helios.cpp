#include "TideWorld.h"
#include "HeliosPoses.h"

namespace Tide
{
void FMatch::DrawHelios()
{
    const FHelios& H=Helios;
    if(!H.Valid())return;
    T FramePose(R(0.,H.Bearing,0.),H.At);
    HeliosPoses::Draw(Time,V::DistSquared(H.At,Look.P),[&](const TCHAR* Name,const T& Pose)
    {
        Show(Name,Pose*FramePose);
    });
}

void FMatch::AdvanceHelios()
{
    auto& H=Helios;
    if(!H.Valid())return;
    const V Previous=H.At,PreviousAxis=H.Axis;
    double PriorBearing=H.Bearing;
    double Travel=H.TravelAt(Time);
    H.At=H.Along(Travel,H.Axis);
    auto TideHeight=[&](double Clock){return .079*FMath::Sin(Clock*.882+H.Swell)+.049*FMath::Sin(Clock*1.49-H.Swell);};
    H.At.Z=TideHeight(Time)*Step(0.,1.35,Time);
    H.Bearing=AngleTo(H.Axis);
    double Yaw=R::NormalizeAxis(H.Bearing-PriorBearing);
    H.Speed=H.Pace*Sat(FMath::Min(Time-H.Start,H.End()-Time)/5.4);
    H.Velocity=H.Axis*H.Speed;
    H.MovedAt=Time;H.Distance=Travel;
    if(H.Whistle>.0&&Time>=H.Whistle)
    {
        if(Time-H.Whistle<.5)Sound(TEXT("horn"),H.World(V(.0,.0,18.3)),.78,H.Whistle<H.Start?.996:.946);
        H.Whistle=H.Whistle<H.Start?H.End()-4.87:-1.;
    }
    const double DZ=H.At.Z-Previous.Z;
    const V Relative=Local(H.Axis,PreviousAxis);
    auto Shift=[&](V Point){return H.At+Rot(Point-Previous,Relative);};
    auto OldSpace=[&](V Point){return Local(Point-Previous,PreviousAxis);};
    auto Near=[](V Point,V Mid){return V::DistSquared2D(Point,Mid)<59.*59.;};

    FSite& IslandSite=Sites[H.Site];
    IslandSite.Pos=H.At;IslandSite.Direction=H.Bearing;IslandSite.Axis=H.Axis;
    for(int I=0;I<H.Entries.Num();++I)IslandSite.Entries[I]=H.World(H.Entries[I]);
    for(int I=0;I<2;++I)
    {
        auto& Path=Stairs[H.StairBase+I];
        Path.Base=H.At;Path.Axis=H.Axis;
        for(int J=0;J<4;++J)Path.Landings[J].P=H.World(H.Passages[I][(I==0?1:2)+J]);
    }
    auto& Part=Parts[H.Body];Part.Pos=H.At;
    const bool Underway=V::DistSquared2D(H.At,Previous)>1.e-13;
    if(Underway)
    {
        for(int I=0;I<H.LocalBoxes.Num();++I)
        {
            const auto& B=H.LocalBoxes[I];
            MoveShape(Part.Shapes[I],H.World(B.Center),Rot(B.Axis,H.Axis));
        }
    }
    else for(int I=0;I<H.LocalBoxes.Num();++I)
        Boxes[Part.Shapes[I]].Center.Z=H.At.Z+H.LocalBoxes[I].Center.Z;

    if(UI.Pinged&&UI.Marker.Z>2.&&Near(UI.Marker,Previous)&&FHelios::AboveDeck(OldSpace(UI.Marker)))
        UI.Marker=Shift(UI.Marker);
    for(auto& L:Items)
    {
        if(!L.Active||L.Sunken||L.Fall>.0||L.P.Z<4.2||!Near(L.P,Previous))continue;
        if(!FHelios::AboveDeck(OldSpace(L.P)))continue;
        L.P=Shift(L.P);L.Yaw+=Yaw;
        if(L.DropZ>.0)L.DropZ+=DZ;
    }
    // A wreck left aboard is still physical cover. Move the collision hull
    // and its mesh together, even after the driver has left the match.
    for(auto& W:Debris)
    {
        if(!W.Grounded||W.P.Z<4.2||!Near(W.P,Previous)||!FHelios::AboveDeck(OldSpace(W.P)))continue;
        W.P=Shift(W.P);W.Angle.Yaw+=Yaw;
        if(!Parts.IsValidIndex(W.Support))continue;
        auto& Hull=Parts[W.Support];Hull.Pos=W.P;
        for(int Id:Hull.Shapes)MoveShape(Id,Shift(Boxes[Id].Center),Rot(Boxes[Id].Axis,Relative));
    }
    for(auto& U:Rides)
    {
        if(!U.Active||!Near(U.P,Previous))continue;
        V P=OldSpace(U.P);
        if(P.Z<4.35)
        {
            if(Underway&&(U.Kind==EVehicle::Boat||U.Kind==EVehicle::Ray))
            {
                V Waterline=U.P;
                if(Sweep(Waterline,V::ZeroVector,U.Kind==EVehicle::Boat?1.18:1.55,1.96,.21))
                {
                    U.P=Waterline;
                    if(U.Driver>=0)Agents[U.Driver].P=U.P;
                }
            }
            continue;
        }
        if(!FHelios::AboveDeck(P))continue;
        // The box cache has already moved. Probe support in that same frame
        // even on long time steps when the old berth is over open water.
        const V Next=H.World(P);
        if(Next.Z>Floor(Next,Next.Z+.42,.72)+(U.Kind==EVehicle::Ray?1.06:.45))continue;
        U.P=Next;U.Yaw+=Yaw;U.Vel=Rot(U.Vel,Relative);
        if(U.Driver>=0)
        {
            auto& A=Agents[U.Driver];
            A.P=U.P;A.Yaw+=Yaw;A.Velocity=U.Vel;
        }
    }
    for(auto& A:Agents)
    {
        if(!A.Alive()&&Time-A.Down>1.2)continue;
        if(Near(A.Goal,Previous)&&A.Goal.Z>2.&&FHelios::AboveDeck(OldSpace(A.Goal)))A.Goal=Shift(A.Goal);
        if(A.Vehicle!=-1||A.Tram!=-1||A.State==EState::Flight||A.State==EState::Chute||A.State==EState::Dive)continue;
        if(!Near(A.P,Previous))continue;
        const V Offset=OldSpace(A.P);
        if(A.Rail>=0){A.P=H.World(Offset);continue;}
        if(!FHelios::AboveDeck(Offset))continue;
        if(A.Mantle.Active()&&Boxes[A.Mantle.Shape].Part==H.Body)
        {
            A.Mantle.Lip=Shift(A.Mantle.Lip);A.Mantle.Axis=Rot(A.Mantle.Axis,Relative);
            A.DeckUntil=Time+.45;
        }
        if(A.Standing&&!A.Wet&&Offset.Z>-.72)A.DeckUntil=Time+.83;
        if(Time>A.DeckUntil||A.Wet||A.Submerging)continue;
        A.P=H.World(Offset);A.Yaw=R::NormalizeAxis(A.Yaw+Yaw);
        A.Velocity=Rot(A.Velocity,Relative);
        A.Progress=Shift(A.Progress);A.LastP=Shift(A.LastP);A.Edge=Shift(A.Edge);
        for(V& Q:A.Route)Q=Shift(Q);
        if(Time-A.InteractAt<.6)A.ReachItem=Shift(A.ReachItem);
    }
}
}
