#include "TideWorld.h"

namespace Tide
{
void FMatch::BreakAway(int32 Index,V Impact)
{
    auto& Part=Parts[Index];
    if(!Part.Active)return;
    Part.Active=false;
    FSlot Detail;
    if(Fixtures.RemoveAndCopyValue(Index,Detail))Erase(Detail);
    for(int Tile:Part.ShadowTiles)Scene.Changed.Add(Tile);
    if(SkipDraw||Part.Slot.Index<0)return;
    auto* List=Scene.InstanceData.Find(Part.Slot.Key);
    if(List&&List->IsValidIndex(Part.Slot.Index)&&Falls.Num()<48&&!Part.Shapes.IsEmpty()
        &&V::DistSquared(Part.Pos,Look.P)<413.*413.)
    {
        T Base=(*List)[Part.Slot.Index];
        Base.ScaleTranslation(.01);
        const auto* Building=Buildings.IsValidIndex(Part.Structure)?&Buildings[Part.Structure]:nullptr;
        bool Tree=Part.Kind==EPart::Tree;
        bool Rock=Part.Kind==EPart::Rock;
        bool Wall=Part.Kind==EPart::Wall;
        bool Roof=Part.Kind==EPart::Roof;
        bool Deck=Building&&(Building->Name==TEXT("bridge")||Building->Name==TEXT("span")||Building->Name==TEXT("pier")||Building->Name==TEXT("arch"));
        bool Mast=Building&&(Building->Name==TEXT("lamp")||Building->Name==TEXT("pole")||Building->Name==TEXT("turbine"));
        bool Large=Tree||Mast||Roof||Wall||Deck;
        const auto& Box=Boxes[Part.Shapes[0]];
        V Pivot=Tree||Mast?Part.Pos:Box.Center;
        if(Wall)Pivot.Z=Part.Pos.Z;
        if(Roof)Pivot=Part.Pos+Z(FMath::Max(.87,Box.Center.Z-Part.Pos.Z));
        if(Deck&&Building->Name!=TEXT("pier"))Pivot=Part.Pos;
        if(Deck&&Building->Name==TEXT("arch"))Pivot+=Z(22.);
        double H=FMath::Max(.58,Box.Center.Z+Box.Ext.Z-Height(Pivot));
        V Push=Flat(Pivot-Impact);
        if(Push.Size2D()<.18)Push=Dir(Hash(Index*291+Seed)*360.);
        Push.Normalize();
        if(Wall)Push=-(Pivot-Part.Pos).GetSafeNormal2D(1.e-6,Push);
        double Flip=Hash(Index+385)<.5?-1.:1.;
        double Jitter=.84+.32*Hash(Index*82+Seed);
        V Axis=Side(Push);
        if(!(Tree||Mast||Wall))Axis=(Axis+Z(Flip*.27)).GetSafeNormal();
        if(Part.Kind!=EPart::Cache&&Part.Kind!=EPart::Base)
        {
            FCollapse& Event=Falls.AddDefaulted_GetRef();
            Event.Mesh=Part.Slot.Key;Event.Original=Base;Event.Pivot=Pivot;
            Event.Hinge=Axis;Event.Age=0.;Event.Wet=Deck&&Height(Pivot)<.04;
            Event.Angle=(Wall?1.39:Tree||Mast?1.66:Roof?.27:Deck?.47:Rock?.45:2.47)*Jitter;
            Event.Length=Jitter*(Tree?1.24:Mast?1.41:Wall?.76:Deck?1.36:Roof?FMath::Clamp(FMath::Sqrt(2.*H/17.6),.61,1.71):Rock?.37:.56);
            Event.Speed=Large?Push*(Roof?.56:Deck?.47:.09):Push*(Rock?1.52:3.26)+Z(Rock?.63:2.49);
            Event.Acceleration=Tree||Mast?1.3:Wall?3.7:Deck?21.:Roof?17.6:19.2;
            Event.Strength=Tree?1.23:Roof?2.45:Deck?2.98:Wall?1.18:.57;
            Event.At=Pivot;
            if(Tree||Mast)Event.At+=Push*(FMath::Min(11.,H)*.87);
            Event.At.Z=FMath::Max(0.,Height(Event.At));
            Event.Branch=Tree;
            Event.Heavy=Roof||Deck;
            if(Spout.Scouring&&!Tree&&!Mast&&!Deck)
            {
                V Wind=CurrentWind(Pivot);
                Event.Hinge=(Side(Wind.GetSafeNormal2D())+Z(1.43*Flip)).GetSafeNormal();
                Event.Speed=Wind*(Roof?.76:1.04)+Z((Roof?11.8:15.6)*Jitter);
                Event.Angle=(Roof?5.4:10.1)*Jitter;
                Event.Acceleration=14.;
                double Height0=FMath::Max(.0,Pivot.Z-Height(Pivot));
                double Air=(Event.Speed.Z+FMath::Sqrt(Event.Speed.Z*Event.Speed.Z+28.*Height0))/14.;
                Event.Length=Air*1.19;
                Event.At=Ground(Pivot+Flat(Event.Speed)*Air);
                Event.Wet=Event.At.Z<.0;
                Event.At.Z=FMath::Max(.0,Event.At.Z);
            }
        }
    }
    Erase(Part.Slot);
}

void FMatch::DrawFalls()
{
    for(int I=Falls.Num()-1;I>=0;--I)
    {
        auto& A=Falls[I];
        if(!Photo.Open&&!UI.Paused)A.Age+=Delta;
        double U=Sat(A.Age/A.Length);
        if(U>=1.)
        {
            Falls.RemoveAtSwap(I);
            continue;
        }
        double Seconds=U*A.Length;
        V Move=A.Speed*Seconds-Z(.5*Seconds*Seconds*A.Acceleration);
        double Scale=1.;
        if(!A.Wet)
        {
            Move.Z-=Step(.77,1.,U)*(A.Heavy?1.4:A.Branch?1.03:.78);
            Scale-=Step(.87,1.,U)*.15;
        }
        const FQuat Fall(A.Hinge,A.Angle*(.15*U+.85*U*U));
        V Loc=A.Pivot+Move+Fall.RotateVector(A.Original.GetLocation()-A.Pivot)*Scale;
        Show(A.Mesh,T(Fall*A.Original.GetRotation(),Loc,A.Original.GetScale3D()*Scale));
        if(!A.Landed&&U>(A.Wet?.52:.79))
        {
            A.Landed=true;
            if(A.Wet)
            {
                for(int J=0;J<6;++J)Burst(A.At+Dir(J*60.)*3.,RGB(0x9fe0ed),5,1.73);
                Sound(TEXT("splash"),A.At,1.3,.67);
            }
            else
            {
                Burst(A.At+Z(.41),A.Branch?RGB(0x899f5d):RGB(0xbfb39b),A.Heavy?4:1,A.Strength);
                if(A.Heavy||A.Branch)Sound(A.Branch?TEXT("tree"):TEXT("crash"),A.At,.94,.71);
            }
            if(A.Heavy) Look.Shake=FMath::Max(Look.Shake,.55*Step(37.,5.,V::Distance(A.At,Look.P)));
        }
    }
}

// The spatial hash is two-dimensional. A vertical drop keeps the same bin
// memberships, but every transform and collider still has to follow it.
void FMatch::ItemHeight(FItem& L,double Level)
{
    const double Change=Level-L.P.Z;
    L.P.Z=Level;
    if(L.Type!=ELoot::Case||!Parts.IsValidIndex(L.Part))return;
    FPart& Piece=Parts[L.Part];
    if(!Piece.Active)return;
    Piece.Pos.Z+=Change;
    if(Buildings.IsValidIndex(Piece.Structure))Buildings[Piece.Structure].P.Z+=Change;
    for(int Shape:Piece.Shapes)Boxes[Shape].Center.Z+=Change;
    FSlot Slot=Piece.Slot;
    if(SkipDraw||Slot.Index<0)return;
    if(auto* BatchData=Scene.InstanceData.Find(Slot.Key))
    {
        if(!BatchData->IsValidIndex(Slot.Index))return;
        T& Pose=(*BatchData)[Slot.Index];
        Pose.AddToTranslation(Z(Change*100.));
        if(ISM** I=Scene.Permanent.Find(Slot.Key))
            (*I)->UpdateInstanceTransform(Slot.Index,Pose,false,true,true);
    }
}

void FMatch::DropItem(FItem& L)
{
    L.DropSpeed+=16.2*Dt;
    const double EndPoint=L.DropZ;
    ItemHeight(L,FMath::Max(EndPoint,L.P.Z-L.DropSpeed*Dt));
    if(L.P.Z<=EndPoint)
    {
        L.DropZ=-1.;L.DropSpeed=0.;
        if(L.Type==ELoot::Case||L.Type==ELoot::Supply)
        {
            Sound(TEXT("land"),L.P,.48,1.08);
            Burst(L.P,RGB(0xdbc699),1,.59);
        }
    }
}

void FMatch::SettleLoot(V P,double Reach)
{
    for(FItem& L:Items)
    {
        if(!L.Active||L.Sunken||L.Fall>0||V::DistSquared2D(P,L.P)>Reach*Reach)continue;
        const bool Case=L.Type==ELoot::Case;
        double Clearance=Case?.29:L.Type==ELoot::Supply?.32:.17;
        // A supply case's own lid is above this probe. Never snap to a
        // ceiling in a neighbouring storey after its supporting wall falls.
        double NewZ=FMath::Max(0.,Floor(L.P,L.P.Z+.15,Case?.26:.11))+Clearance;
        if(NewZ<L.P.Z-.04)L.DropZ=NewZ;
        else if(NewZ>L.P.Z+.076||L.DropZ>=0.)
        {
            L.DropZ=-1.;L.DropSpeed=0.;
            ItemHeight(L,NewZ);
        }
    }
}

// A heavy object landing on top of a low pickup must leave it accessible.
// This test is intentionally local to the newly created support volume.
void FMatch::UncoverItems(int32 Id)
{
    const auto& Part=Parts[Id];
    for(auto& L:Items)
    {
        if(!L.Active||L.Fall>0.||L.Sunken||L.Part==Id||V::DistSquared2D(Part.Pos,L.P)>144.)continue;
        for(int Shape:Part.Shapes)
        {
            const auto& Box=Boxes[Shape];
            V Diff=Local(L.P-Box.Center,Box.Axis);
            if(FMath::Abs(Diff.X)>Box.Ext.X+.10||FMath::Abs(Diff.Y)>Box.Ext.Y+.10)continue;
            double Top=Box.Center.Z+Box.Ext.Z;
            double Rise=L.Type==ELoot::Case?.29:L.Type==ELoot::Supply?.32:.17;
            if(L.P.Z<Top+Rise-.01&&L.P.Z>Box.Center.Z-Box.Ext.Z-.34)
            {
                ItemHeight(L,Top+Rise);
                L.DropZ=-1.;L.DropSpeed=0.;
            }
        }
    }
}
}
