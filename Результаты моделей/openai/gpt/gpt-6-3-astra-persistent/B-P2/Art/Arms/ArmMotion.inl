#pragma once
#include "ArmPose.inl"

// Additional character actions. Apply after ArmPose and before BWFit::Animate.
// Input times are normalized except for Stride. FArmState still owns breathing,
// recoil, equipment and the transition between the shoulder and the sight.
namespace BWMotion
{
    constexpr float BashSeconds=.568f, ImpactPhase=.34f, SlideSeconds=.78f;
    struct FState
    {
        float Bash=0;     // phase over BashSeconds, zero when inactive
        float Wall=0;     // smoothed proximity, 0 free to 1 at obstruction
        float Slide=0;    // phase over SlideSeconds, zero when inactive
        float Prone=0;    // eased stance weight
        float Crawl=0;    // normalized prone speed
        float Stride=0;   // radians, one revolution per alternating elbow pair
        float Lean=0;     // -1 left, +1 right
        bool bContact=false; // confirmed contact after ImpactPhase for a short rebound
    };

    inline void Shift(FArmPose& P,const FTransform& Move)
    {
        P.Body=P.Body*Move;
        P.Mag=P.Mag*Move;
        P.Bolt=P.Bolt*Move;
        P.Left=P.Left*Move;
        P.Right=P.Right*Move;
        P.Sight=Move.TransformPosition(P.Sight);
        P.Eject=Move.TransformPosition(P.Eject);
        P.Muzzle=Move.TransformPosition(P.Muzzle);
    }

    struct FStrike
    {
        FVector Point;      // contact on the held prop
        FVector Location;   // camera-local arc at the hit frame
        FRotator Rotation;
    };
    inline const FStrike& Strike(int32 Weapon)
    {
        static const FStrike Frames[]={
            {{19.7,0,0},{47.73,-.84,-1.23},{6.71,-79.2,9.73}},
            {{23.1,0,0},{49.41,-.92,-1.53},{5.87,-82.3,12.41}},
            {{14.7,0,0},{46.14,-1.08,-1.16},{5.17,-74.7,10.12}},
            {{5.31,0,0},{49.17,-.37,-.73},{14.1,-43.1,4.71}},
            {{27.,0,-2.61},{52.31,-.26,-2.54},{5.18,-73.6,7.07}},
            {{22.14,0,.91},{49.21,-.51,-1.94},{8.01,-83.3,11.38}},
            {{18.91,0,.14},{48.54,-1.01,-1.37},{7.26,-77.7,9.7}},
            {{24.7,0,0},{50.73,-.79,-1.48},{4.63,-84.1,13.41}}
        };
        return Frames[FMath::Clamp(Weapon,0,7)];
    }

    inline void Shove(const FArmState& S,FArmPose& P,const FState& M)
    {
        using namespace BWArmAnim;
        const float T=M.Bash;
        if(T<=0.f || T>=1.f) return;
        const FHandling& H=Handling(S.Weapon);
        const FStrike& Hit=Strike(S.Weapon);
        const bool Pistol=S.Weapon==3;
        const bool Heavy=S.Weapon==1 || S.Weapon>=4;
        const float Prep=Arc(T,.0f,.121f,.312f);
        const float A=FMath::Clamp((T-.107f)/(ImpactPhase-.107f),0.f,1.f);
        // Keep velocity through the final approach. A confirmed collision
        // folds the elbows much earlier than a free swing.
        const float Drive=A*A*(2.f-A);
        const float Stop=M.bContact ? 1.f : 0.f;
        const float Hold=Drive*(1.f-Ease(T,.375f,.837f));
        const float Release=Arc(T,ImpactPhase,.452f,.696f);
        const float Check=Arc(T,ImpactPhase,.394f,.597f)*Stop;
        const float Follow=Arc(T,ImpactPhase,.436f,.667f)*(1.f-Stop);
        const float Lift=Arc(T,.111f,.243f,ImpactPhase);
        const float Tuck=Arc(T,.483f,.688f,.961f);
        const float Settle=Arc(T,.689f,.864f,1.f);
        const float Aim=FMath::Clamp(S.Aim,0.f,1.f);
        const float Run=S.Sprint*(1.f-Aim);
        const FVector Current=P.Body.TransformPosition(Hit.Point);
        const FVector Wind=Pistol ? FVector(-4.37,5.63,-2.47) : FVector(-4.74,5.81,-2.88);
        const FVector Out=FMath::Lerp(Current,Hit.Location,Hold)
            +Wind*Prep+FVector(-.83,1.34,2.38)*Lift
            +FVector(.62,-1.81,-.27)*Release+FVector(-6.19,1.76,-1.18)*Check
            +FVector(.81,-2.91,-2.83)*Follow+FVector(-4.27,-3.58,-4.71)*Tuck
            +FVector(.674,.81,.53)*Settle;
        const FRotator WindAngle=Pistol ? FRotator(-6.47,12.13,11.31) : FRotator(-7.21,6.83,13.93);
        // Both forearms stiffen through contact. Dampen the turn and side-step
        // roll at full extension so the shoulder remains outside the view.
        const float Brace=(3.23f*S.Side-2.45f*S.LookX+4.1f*S.Air)*(1.f-Aim)*H.Mass;
        const FRotator ToHit=Hit.Rotation-H.Angles*(1.f-Aim)+FRotator(11.5,22.3,15.8)*Run
            +FRotator(0,0,.81*Brace);
        const FRotator R=WindAngle*Prep+ToHit*Hold+FRotator(4.31,-7.23,-4.37)*Lift
            +FRotator(-1.87,-2.41,.63)*Release+FRotator(4.73,2.51,7.24)*Check
            +FRotator(-2.17,-2.37,5.971)*Follow
            +FRotator(-5.42,Heavy ? -9.61 : -6.31,-12.1)*Tuck+FRotator(1.86,1.97,2.71)*Settle;
        Shift(P,Align(Current,Out,R));
    }

    inline void Animate(const FArmState& S,FArmPose& P,const FState& M)
    {
        using namespace BWArmAnim;
        const bool Bashing=M.Bash>0.f && M.Bash<1.f;
        if(!Bashing && M.Wall<=0.f && M.Slide<=0.f && M.Prone<=0.f && M.Lean==0.f) return;
        const bool Sidearm=S.Weapon==3;
        const bool Tube=S.Weapon==4;
        const FHandling& H=Handling(S.Weapon);
        const float Aim=FMath::Clamp(S.Aim,0.f,1.f);
        const float Free=1.f-Aim;
        const float Exclude=Bashing ? Ease(M.Bash,.0f,.176f)-Ease(M.Bash,.623f,1.f) : 0.f;
        const float Unloaded=Ease(S.Lower,.016f,.482f);
        const float Busy=FMath::Max(Ease(S.Inspect,0.f,.183f)-Ease(S.Inspect,.817f,1.f),
                                    Ease(S.Reload,0.f,.193f)-Ease(S.Reload,.817f,1.f));
        const float Cycle=S.Weapon==7 ? Ease(S.Shot,.111f,.282f)-Ease(S.Shot,.741f,.969f) : 0.f;
        const float Available=(1.f-Exclude)*(1.f-Unloaded)*(1.f-.87f*Busy)*(1.f-.813f*Cycle);
        const float Load=FMath::Clamp(H.Mass,.83f,1.41f);
        const float Wall=Ease(M.Wall,.0f,.492f);
        const float Close=Ease(M.Wall,.37f,1.f);
        const float Floor=FMath::Clamp(M.Prone,0.f,1.f);
        const float T=M.Slide;
        const float Skid=Ease(T,.0f,.281f)-Ease(T,.701f,1.f);
        const float Knee=Arc(T,.037f,.16f,.357f);
        const float Rise=Arc(T,.667f,.831f,1.f);
        const float Travel=Skid*FMath::Sin(17.67f*T+.22f);
        const float Grit=Skid*(FMath::Sin(56.13f*T-.67f)+.53f*FMath::Sin(89.14f*T+.38f));
        const float Elbow=FMath::Clamp(M.Crawl,0.f,1.f)*Floor;
        const float Left=FMath::Sin(M.Stride)*Elbow;
        const float Pull=FMath::Cos(2.f*M.Stride-.33f)*Elbow;
        const float Lift=FMath::Sin(2.f*M.Stride-.67f)*Elbow;
        const float Plant=Ease(FMath::Sin(2.f*M.Stride-.731f),.346f,1.f)*Elbow;
        const float Lean=FMath::Clamp(M.Lean,-1.f,1.f);
        const float Allowed=1.f-.763f*Close;
        const float Stance=Allowed*(1.f-.891f*Skid);

        // These offsets travel with the hands. The two-stage wall reaction
        // first shortens the visible reach, then tucks the muzzle across
        // the chest. Long weapons clear farther to the side.
        const float Short=Sidearm ? .614f : Tube ? .81f : 1.f;
        const float Sprint=S.Sprint;
        FVector ShiftHip=FVector(-5.29*Short,2.17,-.527)*Wall
            +FVector(-1.41*Short,1.84,Tube ? -4.87 : -2.275)*Close;
        FRotator Cant=FRotator(-3.38,-8.81*Short,14.4)*Wall
            +FRotator(-11.7+6.84*Floor,-35.93*Short,11.67)*Close
            +FRotator(8.17,16.3,9.12)*(Sprint*Close);
        float EyeRoll=Wall*1.94f+Close*2.311f;
        // A fast knee drop, vibration under load and a small rise as the
        // player regains a foot. Firing and sight alignment stay independent.
        ShiftHip+=(FVector(-2.17,1.63,-1.17)*Skid+FVector(-.93,.74,-1.36)*Knee
            +FVector(.617,-.44,.741)*Rise+FVector(.17,.22,.21)*Travel
            +FVector(-.061,.04,.085)*Grit)*(Allowed*Load);
        Cant+=(FRotator(3.43,-4.51,-23.7)*Skid+FRotator(-4.26,-4.03,-5.16)*Knee
            +FRotator(2.63,1.34,3.83)*Rise+FRotator(.461,.737,1.43)*Travel
            +FRotator(.12,.081,.29)*Grit)*Allowed;
        EyeRoll+=(-6.41f*Skid-1.53f*Knee+1.23f*Rise+.23f*Travel)*Allowed;
        // Alternating elbow plants are driven by ground distance. Stop the
        // weight transfer as speed tends to zero without resetting the phase.
        ShiftHip+=(FVector(.92,-1.96,-1.33)*Floor+FVector(-2.14*Pull,2.23*Left,
            .613*Lift-.948*Plant))*Stance;
        Cant+=(FRotator(1.61,1.97,-7.23)*Floor+FRotator(.79*Lift-.77*Plant,
            2.45*Left-.89*Pull,6.81*Left-1.14*Lift))*Stance;
        EyeRoll+=(-1.18f*Floor+1.82f*Left-.17f*Plant)*Stance;
        ShiftHip+=FVector(-.164,1.18,-.21)*(Lean*Allowed);
        Cant+=FRotator(-.14,-1.83,3.48)*(Lean*Allowed);
        EyeRoll+=1.17f*Lean*Allowed;

        // As the eye meets the sight, the pivot follows it exactly. Aiming
        // retains the roll of the posture and the base pose's full recoil.
        const FVector Grip=P.Body.TransformPosition(FVector(0,0,Sidearm ? -4.11 : -2.91));
        const FVector Pivot=FMath::Lerp(Grip,P.Sight,Aim);
        const FRotator Tilt=Cant*(Available*Free)+FRotator(0,0,EyeRoll)*(Available*Aim);
        const FVector Offset=ShiftHip*(Available*Free);
        if(Available>0.f) Shift(P,Align(Pivot,Pivot+Offset,Tilt));
        if(Bashing) Shove(S,P,M);
    }
}
