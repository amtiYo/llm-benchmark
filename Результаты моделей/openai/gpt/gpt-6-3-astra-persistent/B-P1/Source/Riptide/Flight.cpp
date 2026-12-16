#include "TideWorld.h"
#include "Highline.h"
#include "Components/PointLightComponent.h"
#include "SuitPoses.h"
#include "Dart.h"
#include "Ray.h"
#include "SuitRider.h"
#include "SuitRay.h"
#include "Tuning.h"
#include "InstrumentPoses.h"
#include "SuitCockpit.h"
#include "HalcyonPoses.h"

namespace Tide
{
void FMatch::DrawFleet()
{
    DrawWorks();
    DrawHelios();
    bool InPlane=!Photo.Free&&(Watch().State==EState::Flight||Time-Watch().Launch<.48);
    T FramePose(R(0,PlaneYaw,0),Plane);
    if(InPlane)Show(TEXT("fleet_cabin"),FramePose);
    else if(Time<76&&Plane.Size2D()<1870.)Show(TEXT("fleet_plane"),FramePose);
    if(Freight.InRange(Time))
    {
        const T Carrier=Freight.Pose(Time);
        HalcyonPoses::FState Delivery;
        Delivery.Time=Time;Delivery.Relative=Time-Freight.Release;Delivery.Bank=Carrier.Rotator().Roll;
        Delivery.Target=Carrier.InverseTransformPosition(Freight.Destination);
        HalcyonPoses::Draw(Delivery,[&](const TCHAR* Name,const T& Pose){Show(Name,Pose*Carrier);});
    }
    const V Locations[]={V(-1.1,0.,3.15),V(-3.65,2.05,2.4),V(-3.65,-2.05,2.4),V(-5.,0,2.),V(2.,0,2.9)};
    const C Colors[]={C(1,.79,.55),C(1,.09,.024),C(1,.09,.024),C(.46,.79,1.),C(.73,.88,1.)};
    const double Sizes[]={5.,2.4,2.4,5.5,4.5};
    const double Intensities[]={3.8,2.5,2.5,7.,3.6};
    for(int32 I=0;I<5;I++)
    {
        auto* Lamp=Scene.Lamps[I];
        if(InPlane)
        {
            Lamp->SetWorldLocation(FramePose.TransformPosition(Locations[I])*100.);
            Lamp->SetLightColor(Colors[I]);
            Lamp->SetAttenuationRadius(Sizes[I]*100.);
        }
        Lamp->SetIntensity(InPlane?Intensities[I]:0.);
    }
    for(auto& Line:Wires)
        if(Parts[Line.Start].Active&&Parts[Line.End].Active)Show(TEXT("town_wires"),Line.Pose);
    Airfield::Draw(*this);
    DrawObservatory();
    for(auto& Turbine:Rotors)
    {
        R Rotation=Turbine.Rot;
        Rotation.Roll=FMath::Fmod((Real+Turbine.P.X*.15)*Turbine.Rate,360.);
        Show(TEXT("town_rotor"),T(Rotation,Turbine.P));
    }
    for(const auto& S:Sites)if(S.Type==10)
    {
        R Rotation(0.,S.Direction+FMath::Fmod(Real*12.,360.)+45.,0.);
        Show(TEXT("fleet_dish"),T(Rotation,S.Pos+S.Axis*23.5+Z(21.6)));
    }
    const int32 Current=Watch().Vehicle;
    for(int32 I=0;I<Rides.Num();++I)
    {
        const auto& Unit=Rides[I];
        if(!Unit.Active||V::DistSquared(Unit.P,Look.P)>1075.*1075.)continue;
        bool Cockpit=I==Current&&UI.FirstDrive;
        T Body(R(Unit.Pitch,Unit.Yaw,Unit.Roll),Unit.P);
        if(Unit.Kind==EVehicle::Ray)
        {
            auto State=RayFrame(Unit,Cockpit);
            const T Craft=RayPoses::Mount(State,Body);
            auto Emit=[&](const TCHAR* Name,const T& Pose){Show(Name,Pose*Craft);};
            RayPoses::Draw(State,Emit);
            if(Unit.Driver>=0)
            {
                const auto& A=Agents[Unit.Driver];
                SuitPoses::FRider Pilot;
                Pilot.Variant=Unit.Driver;Pilot.Time=Real;
                Pilot.Distance=V::Distance(Unit.P,Look.P);Pilot.Brake=Unit.Brake;
                Pilot.LookYaw=R::NormalizeAxis(A.Yaw-Unit.Yaw);Pilot.LookPitch=A.Pitch;
                SuitPoses::RayDriver(State,Pilot,Emit);
                if(Cockpit)
                {
                    State.Cockpit=false;Pilot.Distance=32.;
                    SuitPoses::RayDriver(State,Pilot,[&](const TCHAR* Name,const T& Pose)
                    {
                        Show(FName(*(FString(TEXT("shade_"))+Name)),Pose*Craft);
                    });
                }
            }
            if(!Cockpit&&Unit.Driver>=0&&Unit.P.Z<.61&&Unit.Speed>3.&&V::DistSquared(Unit.P,Look.P)<190.*190.)
            {
                V Wash=Unit.P-Dir(Unit.Yaw)*2.8;
                Wash.Z=Waves(Wash)+.094;
                double Strength=Sat(Unit.Speed/37.);
                Show(TEXT("fleet_vfx_wash"),T(R(0,Unit.Yaw,0),Wash,V(.68+.24*Strength,.95+.36*Strength,.16+Strength)));
            }
            continue;
        }
        if(Unit.Kind==EVehicle::Bike)
        {
            auto State=BikeFrame(Unit,Cockpit);
            const T Bike=DartPoses::Mount(State,Body);
            auto Emit=[&](const TCHAR* Name,const T& Pose){Show(Name,Pose*Bike);};
            DartPoses::Draw(State,Emit);
            if(Unit.Driver>=0)
            {
                const auto& A=Agents[Unit.Driver];
                SuitPoses::FRider Pilot;
                Pilot.Variant=Unit.Driver;Pilot.Time=Real;
                Pilot.Distance=V::Distance(Unit.P,Look.P);Pilot.Brake=Unit.Brake;
                Pilot.LookYaw=R::NormalizeAxis(A.Yaw-Unit.Yaw);Pilot.LookPitch=A.Pitch;
                SuitPoses::Rider(State,Pilot,Emit);
                if(Cockpit)
                {
                    State.Cockpit=false;Pilot.Distance=32.;
                    SuitPoses::Rider(State,Pilot,[&](const TCHAR* Name,const T& Pose)
                    {
                        Show(FName(*(FString(TEXT("shade_"))+Name)),Pose*Bike);
                    });
                }
            }
            continue;
        }
        auto LocalPart=[&](const TCHAR* Name,V Position,R Angles)
        {
            Show(Name,T(Angles,Position)*Body);
        };
        const bool Fly=Unit.Kind==EVehicle::Jet,Sea=Unit.Kind==EVehicle::Boat;
        const double Travel=Sat(FMath::Abs(Unit.Speed)/(Fly?68.62:Sea?51.392:40.88));
        const double ViewDistSq=V::DistSquared(Unit.P,Look.P);
        if(Cockpit||ViewDistSq<110.*110.)
        {
            InstrumentPoses::FState State;
            State.Kind=int32(Unit.Kind);State.Steer=Unit.Steer;State.Thrust=Unit.Thrust;
            State.Speed=Unit.Speed;State.Charge=Unit.Boost;
            State.Hull=Unit.Hull/MaxHull(Unit.Kind);State.Pitch=Unit.Pitch;
            State.Roll=Unit.Roll;State.Climb=Unit.Vel.Z;State.Altitude=Unit.P.Z;
            State.Boosting=Unit.Boosting;State.Heading=Unit.Yaw;
            auto Emit=[&](const TCHAR* Name,const T& Pose){Show(Name,Pose*Body);};
            if(Cockpit)
            {
                InstrumentPoses::Draw(State,Emit);
                SuitPoses::Cockpit(State,Emit);
            }
            else InstrumentPoses::Trim(State,Emit,ViewDistSq);
        }
        if(!Cockpit&&Unit.Driver>=0&&ViewDistSq<190.*190.)
        {
            const double Pulse=FMath::Sin(Real*36.+I*5.);
            if(Sea&&Unit.Speed>3.)
            {
                V Wash=Unit.P-Dir(Unit.Yaw)*3.68; Wash.Z=Waves(Wash)+.072;
                Show(TEXT("fleet_vfx_wash"),T(R(0,Unit.Yaw,0),Wash,V(.79+.31*Travel,.82+.23*Travel,.11+Travel*(1.4+.16*Pulse))));
            }
            else if(Fly||(!Sea&&Unit.Boosting))
            {
                for(int S:{-1,1})
                {
                    V Port=Fly?V(-3.64,.247*S,1.597):V(-2.349,.562*S,.678);
                    double Length=Fly?.09+Travel*(Unit.Boosting?1.27:.66):.31;
                    Show(TEXT("fleet_vfx_plume"),T(R(0,0,0),Port,V(Length*(1.+.055*Pulse*S),Fly?1.:.77,Fly?1.:.31))*Body);
                }
            }
        }
        if(Unit.Kind==EVehicle::Rover)
        {
            if(!Cockpit)Show(TEXT("fleet_rover"),Body);
            for(int X:{-1,1})for(int Y:{-1,1})
            {
                double Yaw=Y<0?180.:0.;
                if(X>0)Yaw+=Unit.Steer*26.;
                LocalPart(TEXT("fleet_wheel"),V(X*1.52,Y*.95,.49),R(Unit.Spin*Y,Yaw,0));
            }
        }
        else if(Unit.Kind==EVehicle::Boat)
        {
            if(!Cockpit)Show(TEXT("fleet_boat"),Body);
        }
        else
        {
            if(!Cockpit)Show(TEXT("fleet_vtol"),Body);
            for(int Y:{-1,1})
                LocalPart(TEXT("fleet_rotor"),V(0,Y*3.05,1.89),R(0,Y*Unit.Spin,0));
        }
    }
    if(!InPlane&&UI.FirstDrive&&Rides.IsValidIndex(Current))
    {
        auto* Lamp=Scene.Lamps[0];
        Lamp->SetAttenuationRadius(251.);
        Lamp->SetWorldLocation(Look.P*100.+Z(8.));
        Lamp->SetLightColor(C(.71,.85,1.));
        Lamp->SetIntensity(.82f);
    }
}
}
