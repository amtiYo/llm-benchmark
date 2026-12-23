#pragma once
#include "GearPose.inl"

// Optional field-watch attachment in camera space, before first-person FOV projection.
// Up points to 12 o'clock. The chronograph face is already painted in Arm.png.
struct FArmDial
{
    FVector Center, Normal, Up;
    float Radius = 1.795f;
};

inline FArmDial ArmDial(const FArmPose& Pose,int32 ModelIndex)
{
    static const FArmDial Models[]={
        {{16.020840,-11.035570,-4.150030}, {-0.365332,-0.103654,0.925088}, {0.713754,0.606757,0.349859}},
        {{19.945293,-11.016009,-4.180036}, {-0.367334,-0.105493,0.924087}, {0.715221,0.603107,0.353158}},
        {{6.158414,-11.240345,-4.211895}, {-0.373608,-0.110043,0.921036}, {0.690885,0.629542,0.355466}},
        {{-13.066061,-10.150043,-6.175504}, {-0.276624,-0.048350,0.959761}, {0.808338,0.528391,0.259599}},
        {{13.348492,-14.284223,-10.769057}, {-0.368118,-0.105219,0.923806}, {0.697039,0.626317,0.349091}},
        {{17.443467,-11.506949,-4.935239}, {-0.356972,-0.091701,0.929603}, {0.663826,0.675247,0.321523}},
        {{14.450469,-11.005928,-4.812110}, {-0.383737,-0.119399,0.915691}, {0.711831,0.593429,0.375684}},
        {{20.343621,-11.102290,-4.789115}, {-0.375656,-0.112342,0.919925}, {0.704580,0.610206,0.362238}},
        {{-8.146239,-1.262777,3.548155}, {-0.123000,-0.095011,0.987848}, {0.985321,0.107043,0.132980}},
        {{-14.866809,-5.645951,-4.624097}, {-0.770983,-0.218784,0.598096}, {0.581205,0.142215,0.801233}},
        {{-10.901740,-16.358839,11.444498}, {0.463214,0.300320,0.833811}, {0.764243,0.341017,-0.547393}},
        {{-12.014597,-10.982551,-7.721585}, {-0.460749,-0.179730,0.869142}, {0.687219,0.547456,0.477517}},
        {{-11.918752,-14.543650,-5.567404}, {-0.575009,-0.280677,0.768495}, {0.581688,0.520280,0.625258}},
    };
    const FArmDial& D=Models[FMath::Clamp(ModelIndex,0,12)];
    return {Pose.Left.TransformPosition(D.Center),Pose.Left.TransformVectorNoScale(D.Normal),Pose.Left.TransformVectorNoScale(D.Up)};
}

inline FArmDial ArmDial(const FArmPose& Pose,EGearPose Mode)
{
    if (Mode==EGearPose::Radio) return ArmDial(Pose,11);
    if (Mode==EGearPose::Glasses) return ArmDial(Pose,12);
    return ArmDial(Pose,(Mode==EGearPose::Chute) ? 9 : ((Mode==EGearPose::Plate) ? 10 : 8));
}
