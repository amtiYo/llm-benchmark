#pragma once
// Include after Quad.inl and ManPose.inl. Compose each part with the vehicle
// root. Use ManMesh(..., 6 + gear) for the fingers curled around the bars.
namespace BWQuad
{
    static inline BWInfantry::V Vec(const FVector& C)
    {
        return BWInfantry::V(C.X,C.Y,C.Z);
    }
    static inline BWInfantry::Q Basis(const FQuat& Q)
    {
        return BWInfantry::Bone(Vec(Q.RotateVector(FVector(0,0,-1))),Vec(Q.RotateVector(FVector(0,1,0))));
    }
    static inline FManPose Rider(const FMotorState& S,const FRide& Ride={})
    {
        using namespace BWInfantry;
        const auto R=Seat(S,Ride);
        FManPose P;
        P.Part[ManPelvis]=FTransform(R.Pelvis,R.Hips);
        P.Part[ManVest]=FTransform(R.Torso,R.Waist);
        P.Part[ManHead]=FTransform(R.Head,R.Neck);
        P.Eye=P.Muzzle=R.Eye;
        P.Hips=R.Hips;
        P.Head=R.Neck+R.Head.RotateVector(FVector(.9,0,13.));
        P.Chest=R.Waist+R.Torso.RotateVector(FVector(1.7,0,29.));
        P.Rifle=P.Chute=FTransform(FQuat(0.,0.,0.,1.),FVector(0.,0.,0.));
        for(int J=-1;J<=1;J+=2)
        {
            const auto L=Leg(J,R);
            const auto Hip=Vec(L.Hip),Knee=Vec(L.Knee),Ankle=Vec(L.Ankle);
            const auto Bend=(Knee-Hip).Cross(Ankle-Knee).Unit();
            const auto Hinge=Lerp(Basis(R.Pelvis)*Yaw(J*15.)*V(0.,1.,0.),Bend,.51);
            const int A=J>0?ManThighR:ManThighL;
            P.Part[A]=Bone(Knee-Hip,Hinge).At(Hip);
            P.Part[A+1]=Bone(Ankle-Knee,Hinge).At(Knee);
            P.Part[A+2]=Yaw(J*9.).At(Ankle);
            const auto Glove=Basis(HandFrame(J,S));
            const auto Wrist=Vec(Hand(J,S))-Glove*V(8.7,0.,-4.13);
            auto Root=Vec(R.Shoulder(J));
            const auto Reach=Wrist-Root;
            Root=Root+Reach.Unit()*Clamp(Reach.Len()-59.4,0.,10.);
            const auto Pole=Basis(R.Torso)*V(-.61,J*1.26,-1.03);
            const auto Elbow=Joint(Root,Wrist,Pole,32.2,27.8);
            const auto N=(Wrist-Elbow).Cross(Elbow-Root).Unit();
            const int B=J>0?ManArmR:ManArmL;
            P.Part[B]=Bone(Elbow-Root,N).At(Root);
            P.Part[B+1]=Bone(Wrist-Elbow,N).At(Elbow);
            P.Part[B+2]=Glove.At(Wrist);
        }
        return P;
    }
}

