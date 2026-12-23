#pragma once
// Breakwater infantry. Root is on the ground under the hips (+X front). In
// Swim mode root is the surface of the water. All transforms relative to root.
#include <cmath>

enum class EManMode { Ground, Seated, AtEase, Freefall, Canopy, Fallen, Swim, Ladder, Downed };

struct FManState
{
    EManMode Mode = EManMode::Ground;
    double Time = 0;                    // continuous seconds, for breathing and minor motion
    double Phase = 0;                   // radians, one cycle per 150 cm walking / 222 running
    double Seed = 0;                    // stable variant index
    double Forward = 0, Right = 0;       // local cm/s
    double Aim = 0;                     // zero low ready, one shouldered
    double Pitch = 0;                   // degrees, positive up
    double Crouch = 0;                  // blend 0..1
    double Fire = 0;                    // one on shot, decay over 0.1s
    double Reload = 0;                  // progress 0..1, zero for inactive
    double Death = 0;                   // progress 0..1, keep 1 for corpse
    bool Armed = true;                  // Ground, Fallen
    int Weapon = 0;                     // ArmSpec index, 0..7
    double Lean = 0;                    // signed peek, -1 left, +1 right
    double Hit = 0;                     // one on impact, decay over 0.38 s
    double HitYaw = 0;                  // local bearing to the source, degrees
    double Rise = -1;                   // 0..1 from seated to running in Ground
    double Push = 0;                    // 0..1 over last 0.27 s on the ramp
    double Exit = 1;                    // Freefall progress over first 0.84 s
    double Deploy = 1;                  // Canopy progress over first 0.68 s
    double Vault = 0;                   // normalized progress over an obstacle
    double Climb = 0;                   // cm above ladder bottom, facing +X
    double Reach = 60;                  // distance to the plane of the rungs
    double Dismount = 0;                // 0..1 while stepping onto the deck
    double Rung = 30.5;                 // rung interval in cm
    double ClimbTop = 100000;          // total ladder rise to the deck
    double Signal = 0;                 // 0..1 crew ready signal
    double Prone = 0;                  // eased stance, zero upright or crouched
    double Crawl = 0;                  // 0..1 speed, one pair of elbow pulls per Phase cycle
    double Slide = 0;                  // 0..1 progress over .78 s
    double Bash = 0;                   // 0..1 progress over .568 s, impact at .34
    double Wall = 0;                   // proximity smoothed by the caller
    bool bContact = false;             // confirmed shove impact
    double Night = -1;                 // negative absent, 0 stowed .. 1 raised to eyes
    double Throw = 0;                  // normalized action, releasing at .62
    bool ShortThrow = false;           // compact underhand arc
};

enum EManPart : int
{
    ManPelvis, ManVest, ManHead,
    ManArmL, ManSleeveL, ManGloveL, ManArmR, ManSleeveR, ManGloveR,
    ManThighL, ManCalfL, ManBootL, ManThighR, ManCalfR, ManBootR, ManParts
};

struct FManPose
{
    FTransform Part[ManParts];
    FTransform Rifle;                   // active world weapon. Use when Armed in Ground or Fallen
    FTransform Chute;                   // ManChute. Only visible for Canopy
    FTransform Grenade;                 // ArmFragLow or ArmSmokeLow, relative to root
    bool bGrenade = false;
    FVector Eye, Muzzle;
    FVector Head, Chest, Hips;         // local centers of the helmet, vest and pelvis
};

// One interchangeable vest, head and hand set per rig. No extra components.
enum : int
{
    ManKits=9, ManStandardStyles=ManKits*2,
    ManLoadouts=ManStandardStyles*3, ManStyles=ManLoadouts*3
};
constexpr double ManDrawTime=.061, ManReleaseTime=.62, ManReturnTime=.879;
static inline int ManStyle(const FManState& S)
{
    static const int Kits[]={0,1,2,0,0,2,0,1,0,2,2,0,1,0,2,1};
    static const int Portraits[]={0,0,0,1,0,1,1,2,1,0,0,1,2,0,0,2};
    const int Id=static_cast<int>(std::fmod(std::abs(S.Seed),16.0));
    int Gear=Kits[Id];
    if (S.Night>=0) Gear+=ManKits;
    else Gear+=Portraits[Id]*ManLoadouts;
    if (S.Mode==EManMode::Ground && S.Throw>=ManDrawTime && S.Throw<ManReturnTime)
        Gear+=ManStandardStyles*(S.Throw<ManReleaseTime?1:2);
    if (S.Mode==EManMode::Ladder || S.Mode==EManMode::Canopy) return Gear+6;
    if (!S.Armed || (S.Mode!=EManMode::Ground && S.Mode!=EManMode::Fallen)) return Gear+3;
    return Gear;
}
static inline const TCHAR* ManMesh(int Index, bool Low = false, int Style = 0)
{
    static const TCHAR* const NearNames[] = {
        TEXT("ManPelvis"), TEXT("ManVest"), TEXT("ManHead"),
        TEXT("ManArmL"), TEXT("ManSleeveL"), TEXT("ManGloveL"), TEXT("ManArmR"), TEXT("ManSleeveR"), TEXT("ManGloveR"),
        TEXT("ManThighL"), TEXT("ManCalfL"), TEXT("ManBootL"), TEXT("ManThighR"), TEXT("ManCalfR"), TEXT("ManBootR")
    };
    static const TCHAR* const FarNames[] = {
        TEXT("ManPelvisLow"), TEXT("ManVestLow"), TEXT("ManHeadLow"),
        TEXT("ManArmLLow"), TEXT("ManSleeveLLow"), TEXT("ManGloveLLow"), TEXT("ManArmRLow"), TEXT("ManSleeveRLow"), TEXT("ManGloveRLow"),
        TEXT("ManThighLLow"), TEXT("ManCalfLLow"), TEXT("ManBootLLow"), TEXT("ManThighRLow"), TEXT("ManCalfRLow"), TEXT("ManBootRLow")
    };
    if (Style>=ManLoadouts && Style<ManStyles)
    {
        if (Index==ManHead)
        {
            if (Style<2*ManLoadouts) return Low?TEXT("ManHeadMareLow"):TEXT("ManHeadMare");
            return Low?TEXT("ManHeadRidgeLow"):TEXT("ManHeadRidge");
        }
        Style%=ManLoadouts;
    }
    if (Style>=ManStandardStyles && Style<ManLoadouts)
    {
        if (Index==ManGloveR)
        {
            if (Style<2*ManStandardStyles) return Low?TEXT("ManTossRLow"):TEXT("ManTossR");
            return Low?TEXT("ManFlickRLow"):TEXT("ManFlickR");
        }
        Style%=ManStandardStyles;
    }
    if (Style>=ManKits && Style<ManStandardStyles)
    {
        if (Index==ManHead) return Low?FarNames[Index]:NearNames[Index];
        Style-=ManKits;
    }
    if (Style>0 && Style<ManKits)
    {
        if (Index==ManHead && Style%3==1) return Low?TEXT("ManHeadScoutLow"):TEXT("ManHeadScout");
        if (Index==ManHead && Style%3==2) return Low?TEXT("ManHeadSignalLow"):TEXT("ManHeadSignal");
        if (Index==ManVest && Style%3==1) return Low?TEXT("ManVestScoutLow"):TEXT("ManVestScout");
        if (Index==ManVest && Style%3==2) return Low?TEXT("ManVestSignalLow"):TEXT("ManVestSignal");
        if (Style>=6)
        {
            if (Index==ManGloveL) return Low?TEXT("ManGripLLow"):TEXT("ManGripL");
            if (Index==ManGloveR) return Low?TEXT("ManGripRLow"):TEXT("ManGripR");
        }
        else if (Style>=3)
        {
            if (Index==ManGloveL) return Low?TEXT("ManRestLLow"):TEXT("ManRestL");
            if (Index==ManGloveR) return Low?TEXT("ManRestRLow"):TEXT("ManRestR");
        }
    }
    return (Low ? FarNames : NearNames)[Index];
}

// Keep these functions independent of actor/component state so the same
// kinematics can be used to pose and inspect exported meshes offline.
namespace BWInfantry
{
    constexpr double Circle = 6.283185307179586;
    constexpr double Deg = Circle / 360.0;
    static inline double Sat(double x) { return x < 0 ? 0 : (x > 1 ? 1 : x); }
    static inline double Smooth(double x)
    {
        x = Sat(x);
        return x*x*(3-2*x);
    }
    static inline double Clamp(double x, double a, double b) { return x < a ? a : x > b ? b : x; }
    static inline double Min(double x, double y) { return x < y ? x : y; }

    struct V
    {
        double X, Y, Z;
        V(double x=0, double y=0, double z=0) : X(x), Y(y), Z(z) {}
        V operator+(V b) const { return V(X+b.X, Y+b.Y, Z+b.Z); }
        V operator-(V b) const { return V(X-b.X, Y-b.Y, Z-b.Z); }
        V operator*(double k) const { return V(X*k,Y*k,Z*k); }
        double Dot(V b) const { return X*b.X + Y*b.Y + Z*b.Z; }
        V Cross(V b) const { return V(Y*b.Z-Z*b.Y, Z*b.X-X*b.Z, X*b.Y-Y*b.X); }
        double Len() const { return std::sqrt(Dot(*this)); }
        V Unit() const { double d = Len(); return d < 1e-8 ? V() : *this * (1/d); }
        FVector UE() const { return FVector(X,Y,Z); }
    };

    static inline V Lerp(V a, V b, double x) { return a+(b-a)*x; }

    struct Q
    {
        double W;
        V U;
        Q(double w=1, V u={}) : W(w), U(u) {}
        V operator*(V b) const { return b + U.Cross(b*W+U.Cross(b))*2.0; }
        Q operator*(Q b) const { return Q(W*b.W-U.Dot(b.U), b.U*W+U*b.W+U.Cross(b.U)); }
        Q Unit() const
        {
            double d = std::sqrt(W*W+U.Dot(U));
            return d < 1e-8 ? Q() : Q(W/d,U*(1/d));
        }
        FTransform At(V p) const
        {
            return FTransform(FQuat(U.X,U.Y,U.Z,W), p.UE());
        }
    };

    static inline Q Axis(V axis, double angle) { return Q(std::cos(angle*Deg*0.5), axis*std::sin(angle*Deg*0.5)); }
    static inline Q Pitch(double d) { return Axis(V(0,-1,0),d); }
    static inline Q Yaw(double d) { return Axis(V(0,0,1),d); }
    static inline Q Bank(double d) { return Axis(V(1,0,0),d); }   // +raises right
    static inline Q Mix(Q a, Q b, double k)
    {
        double j = 1-k;
        k = (a.W*b.W+a.U.Dot(b.U) < 0) ? -k : k;
        return Q(a.W*j+b.W*k,a.U*j+b.U*k).Unit();
    }

    // Orthogonal frame mapping local -Z down the bone, with +Y along
    // the joint hinge. Avoids roll flips near straight knees and elbows.
    static inline Q Bone(V down, V hinge)
    {
        V z = down.Unit()*-1;
        V x = hinge.Cross(z);
        if (x.Dot(x) < 1e-10) x = V(1,0,0).Cross(z);
        if (x.Dot(x) < 1e-10) x = V(0,1,0).Cross(z);
        x = x.Unit();
        V y = z.Cross(x);
        double t = 1+x.X+y.Y+z.Z;
        if (t > .01) return Q(t,V(y.Z-z.Y,z.X-x.Z,x.Y-y.X)).Unit();
        if (x.X >= y.Y && x.X >= z.Z)
            return Q(y.Z-z.Y,V(1+x.X-y.Y-z.Z,x.Y+y.X,x.Z+z.X)).Unit();
        if (y.Y > z.Z)
            return Q(z.X-x.Z,V(x.Y+y.X,1-x.X+y.Y-z.Z,y.Z+z.Y)).Unit();
        return Q(x.Y-y.X,V(x.Z+z.X,y.Z+z.Y,1-x.X-y.Y+z.Z)).Unit();
    }

    static inline Q Hand(V along,V dorsal)
    {
        V x=along.Unit(), y=dorsal.Cross(x).Unit();
        if (y.Dot(y)<.1) y=V(0,0,1).Cross(x).Unit();
        return Bone(y.Cross(x),y);
    }

    static inline V Reach(V p,V q,double near,double far)
    {
        V arm=q-p;
        double d=arm.Len();
        if (d<1.e-6) return p+V(0,0,-near);
        return (d<near || d>far) ? p+arm*(Clamp(d,near,far)/d) : q;
    }

    static inline V Joint(V root, V end, V pole, double a, double b, double ground=-1000)
    {
        V delta = end-root;
        double d = Clamp(delta.Len(),std::abs(a-b)+.02,a+b-.02);
        V along = delta.Unit();
        V off = pole-along*along.Dot(pole);
        if (off.Dot(off) < 1e-8) off = V(1,0,0)-along*along.X;
        if (off.Dot(off) < 1e-8) off = V(0,1,0)-along*along.Y;
        double reach = (d*d+a*a-b*b)/(2*d);
        V center=root+along*reach;
        double radius=std::sqrt(a*a-reach*reach);
        V result=center+off.Unit()*radius;
        // Settle a sprawling knee or elbow by rotating it about its IK
        // circle, preserving the limb lengths as it meets the ground.
        if (result.Z<ground)
        {
            V up=(V(0,0,1)-along*along.Z).Unit();
            if (up.Z>.0001 && radius>.0001)
            {
                V across=along.Cross(up);
                double h=Clamp((ground-center.Z)/(up.Z*radius),-1,1);
                result=center+up*(radius*h)+across*((off.Dot(across)<0?-1:1)*radius*std::sqrt(1-h*h));
            }
        }
        return result;
    }
}

namespace BWInfantry
{
    // Contacts measured from the eight original world weapon meshes.
    struct Mount
    {
        V Butt,Trigger,Support;
        double Length, Sight=8;
    };
    static inline const Mount& Mounts(int weapon)
    {
        static const Mount data[]={
            {{-30.5,0,-4.25},{-6.73,3.54,-10.65},{23.2,-5.89,-5.74},56},
            {{-33.85,0,-4.25},{-6.73,3.54,-10.65},{27.145,-5.89,-5.74},78},
            {{-25,0,-4.25},{-6.73,3.54,-10.65},{13.2,-5.89,-5.74},44,7},
            {{0,0,0},{-6.73,3.54,-7.34},{-5.57,-5.86,-8.62},17,2.4},
            {{-19.33,0,-8.52},{-6.73,3.54,-14.885},{20.412,-8.981,-12.359},65,3},
            {{-35.1,0,-4.25},{-6.73,3.54,-12.265},{24.2,-5.89,-6.76},69,9},
            {{-31.4,0,-4.25},{-6.73,3.54,-10.65},{21.7,-5.89,-6.16},60},
            {{-35.2,0,-4.25},{-6.73,3.54,-10.65},{27.5,-5.89,-6.26},92.5,8.7}
        };
        return data[weapon>=0 && weapon<8 ? weapon:0];
    }
    static inline double Blend(double a,double b,double k) { return a+(b-a)*k; }
    static inline double Pulse(double k) { return std::sin(Sat(k)*Circle*.5); }
    static inline double Fraction(double k) { return k-std::floor(k); }
    static inline double Window(double x,double start,double peak,double finish)
    {
        return Smooth((x-start)/(peak-start))*Smooth((finish-x)/(finish-peak));
    }
    static inline double ClimbCycle(double above,double spacing,int i)
    {
        // Each grip remains planted for slightly more than half of a stride.
        return Fraction(above/(2*spacing)+i*.5);
    }
    static inline double RungAdvance(double cycle)
    {
        return Smooth((cycle-.545)/.455);
    }
}

#include "ManGround.inl"
#include "ManCast.inl"
#include "ManCabin.inl"

static inline FManPose ManPose(const FManState& S)
{
    using namespace BWInfantry;
    FManPose P;
    const bool Ground=S.Mode==EManMode::Ground;
    const bool Sit=S.Mode==EManMode::Seated;
    const bool Guard=S.Mode==EManMode::AtEase;
    const bool Fly=S.Mode==EManMode::Freefall;
    const bool Glide=S.Mode==EManMode::Canopy;
    const bool Swim=S.Mode==EManMode::Swim;
    const bool Fall=S.Mode==EManMode::Fallen;
    const bool Climbing=S.Mode==EManMode::Ladder;
    const bool Hurt=S.Mode==EManMode::Downed;
    const bool Fight=S.Armed && (Ground || Fall);
    const double d=Fall ? Sat(S.Death):0;
    const GroundMotion action(S,Ground || Fall,d);
    const CastMotion cast(S,Ground,action.Low);
    const double s=S.Seed*2.39996323;
    const double t=S.Time+s;
    const int style=static_cast<int>(std::fmod(std::abs(S.Seed)+.25,10.));
    const double size=std::sin(s*1.72+.3);
    const double glance=std::cos(s*.73+.22);
    const double sign=std::sin(s*1.36+.63)<0 ? -1:1;
    const double breath=std::sin(t*1.59+.47*std::sin(.46*t));
    const double scan=Smooth(.5+.69*std::sin(.71*t+.39*glance))*2-1;
    const double speed=std::sqrt(S.Forward*S.Forward+S.Right*S.Right);
    const double a=S.Phase;
    const double wave=std::cos(a),step=std::sin(a);
    const double collapse=Smooth((d-.04)/.64);
    const double move=Smooth(speed/142)*(1-collapse);
    const double aim=Fight ? Sat(S.Aim)*(1-collapse):0;
    const double duck=Sat(S.Crouch);
    const double run=Smooth((speed-221)/365)*(1-duck);
    const double dive=Sat(S.Forward/2400.0);
    const double peek=Clamp(S.Lean,-1,1)*(1-collapse);
    const double look=Clamp(S.Pitch,-68,74);
    const double reload=Fight ? Smooth(S.Reload/.20)*Smooth((1-S.Reload)/.18):0;
    const double kick=Fight ? Sat(S.Fire)*(1-collapse):0;
    const double sit=Sit ? 1:(Ground && S.Rise>=0 ? 1-Smooth(S.Rise/.94):0);
    const double rising=Ground && S.Rise>=0 ? Window(S.Rise,0,.33,.79):0;
    const double push=Ground ? Smooth(S.Push):0;
    const double out=Fly ? 1-Smooth(S.Exit):0;
    const double open=Glide ? Smooth((S.Deploy-.02)/.70):0;
    const double jerk=Glide ? Window(S.Deploy,.14,.51,.98):0;
    const double vault=Ground ? Window(S.Vault,.02,.43,.98):0;
    const double rungs=Clamp(S.Rung,22.,39.);
    const double depth=Clamp(S.Reach,36.,91.);
    const double stepOff=Climbing ? Smooth(S.Dismount):0;
    const double deck=S.ClimbTop-S.Climb;
    const double climb=S.ClimbTop<99000 ? S.Climb-S.ClimbTop:S.Climb;
    const double railHalf=depth<55?48:(depth<58?44:(depth<61?42:(depth<65?39.6:34)));
    const double railHeight=depth<55?84:(depth<58?76:(depth<65?103:78));
    const double signal=Guard ? Smooth(S.Signal):0;
    const double signalSide=style==1?-1:1;
    const CabinMotion cabin(S,Guard,style,sit,size,glance,signal);
    const double hit=Sat(S.Hit);
    const double flinch=(Ground || Fall || Hurt) ? hit*(.46+.54*Smooth((1-hit)/.17))*(1-collapse):0;
    const double hitX=std::cos(S.HitYaw*Deg)*flinch,hitY=std::sin(S.HitYaw*Deg)*flinch;
    const V direction=V(S.Forward,S.Right,0).Unit();

    // Pick a stable tumble family and starting shoulder. A fall continues to
    // settle after impact without letting the breathing or walk cycle restart.
    const int tumble=static_cast<int>(std::fmod(std::abs(S.Seed)+.25,6.));
    const bool sideFall=tumble==2 || tumble==5;
    const bool backFall=tumble==0 || tumble==3;
    const double tip=backFall ? 1:-1;
    const double land=Smooth((d-.23)/(.47+.04*size));
    const double skid=Smooth((d-.56)/.42);
    const double bounce=Window(d,.66,.742,.85)-Window(d,.79,.86,1)*.31;
    const Q fallYaw=Yaw(27*size+11*sign);
    const Q flat=sideFall ? fallYaw*Bank(sign*(84-6*bounce))*Pitch(-13+6*size):
        fallYaw*Pitch(tip*(87+4*bounce))*Bank(11*size+9*sign);
    const double leanSeat=(style==1 || style==4 || style==7) ? 1:((style==9 || style==2)?.12:.53);

    // Low-ready breathing, lookout and weight transfer. The motion fades
    // out with deliberate actions and alert sight alignment.
    double alert=0, check=0, rock=0;
    if (Fight && speed<104 && aim<1 && S.Time>0)
    {
        alert=(1-Smooth(speed/104.))*(1-aim)*(1-reload)*(1-vault)*(1-flinch)*(1-kick)*
            (1-action.Low)*(1-action.Skid)*(1-action.Hold)*(1-action.Fold)*(1-cast.Live)*
            (1-collapse)*Smooth(S.Time/.91);
        if (alert>0)
        {
            double period=8.71+size*.87;
            check=alert*sign*(Cue(t,period,.43,.339,.69,.531)-.87*Cue(t,period,4.37,.432,.87,.61));
            rock=alert*(.84*std::sin(.894*t+.31*glance)+.32*std::cos(.51*t+.18*size));
        }
    }

    V hips(0,0,93);
    Q pelvis;
    V foot[2],knees[2];
    Q boot[2];
    const V leapHip(4,sign*1.8,94);
    const Q leap=Yaw(sign*7)*Pitch(-19)*Bank(-sign*4);
    auto leapLeg=[&](double side)
    {
        return side==sign ? V(37,side*14,-51):V(-17,side*16,-79);
    };
    if (Fly || Glide)
    {
        const double turn=std::sin(t*1.36)*5+Clamp(S.Right*.012,-11.,11.);
        const Q free=Yaw(3*std::sin(t))*Pitch(-72-55*dive)*Bank(turn);
        const Q hang=Pitch(7+2*std::sin(2*t)+21*jerk)*Bank(turn*.51);
        pelvis=Mix(Mix(free,leap,out),hang,open);
        hips=Lerp(hips,leapHip,out)+V(-4*jerk,0,4.7*jerk);
        for (int i=0;i<2;++i)
        {
            double side=i?1:-1;
            V loose(-27+13*dive+5*std::sin(3*t+side),side*(37-19*dive),-48-29*dive+5*side*glance);
            V hanging(14+9*side*size+4*std::sin(t*2+side)+13*jerk,side*18,-69+5*side*size+17*jerk);
            foot[i]=hips+pelvis*Lerp(Lerp(loose,leapLeg(side),out),hanging,open);
            Q airBoot=pelvis*Yaw(19*side)*Pitch(-52-10*std::sin(4*t+side));
            boot[i]=Mix(Mix(airBoot,leap*Pitch(side==sign?-19:-35),out),Yaw(side*9)*Pitch(-29+size*5),open);
        }
    }
    else if (Swim)
    {
        hips.Z=-24+2.6*std::sin(a*2);
        pelvis=Pitch(-74-3.1*std::sin(a*2))*Bank(9*step);
        for (int i=0;i<2;++i)
        {
            double side=i?1:-1;
            foot[i]=hips+pelvis*V(6+side*13*std::cos(a*3),side*12,-78+3*std::sin(a*3));
            boot[i]=pelvis*Pitch(-50);
        }
    }
    else if (Climbing)
    {
        const double cycle=climb*Circle/(2*rungs);
        pelvis=Bank(3.2*std::sin(cycle))*Yaw(4.1*std::cos(cycle));
        hips=Lerp(V(depth-42,2.1*std::cos(cycle),83.1+1.6*std::sin(2*cycle)),V(0,0,92),stepOff);
        for (int i=0;i<2;++i)
        {
            double side=i?1:-1;
            double f=ClimbCycle(climb,rungs,i);
            double j=RungAdvance(f);
            double floatOff=Pulse(j);
            double height=rungs*(1+2*(j-f));
            V contact(depth-14-12*floatOff,side*(15+2*floatOff),14.7+Min(height,deck)+4*floatOff);
            foot[i]=Lerp(contact,V(8*side,side*14,10),stepOff);
            boot[i]=Yaw(6*side)*Pitch((-8-28*floatOff)*(1-stepOff));
        }
    }
    else if (Hurt)
    {
        hips=V(-39,sign*7.1,28.7+1.4*step);
        pelvis=Yaw(sign*8)*Pitch(-14)*Bank(11*sign);
        for (int i=0;i<2;++i)
        {
            double side=i?1:-1;
            foot[i]=hips+V(-23+side*6,side*27,-20.4);
            boot[i]=Yaw(side*131)*Bank(side*77)*Pitch(-6);
        }
    }
    else
    {
        // The leg cycle follows distance, so feet planted in the contact
        // phase move backward at the same speed as the actor moves forward.
        double stride=150+72*run;
        double contact=.565-.19*run-.075*duck;
        double hipYaw=direction.X*wave*move*(7+4*run);
        pelvis=Yaw(hipYaw+(Fight?8:0)*(1-move))*Bank(2.7*step*move-3*peek);
        hips.X=-12.1*duck+1.9*move*direction.X-1.6*hitX;
        hips.Y=-2.8*step*move+6.1*peek-1.7*hitY+1.87*rock*(1.-.49*duck);
        hips.Z=91.9-48.4*duck+.22*breath-3.7*flinch-
               move*(2.1+2.7*run+(1.75+1.6*run)*std::cos(2*a-.64-1.42*run));
        double maxZ=hips.Z;
        for (int i=0;i<2;++i)
        {
            double side=i?1:-1;
            double f=Fraction(a/Circle+.5*i);
            double u=Sat((f-contact)/(1-contact));
            double swing=Pulse(u);
            double tr=f<=contact ? contact*.5-f:contact*(Smooth(u)-.5)-.066*std::sin(u*Circle);
            tr-=.021+.014*run;
            double roll=f<=contact
                ? 11*Smooth(1-f/.14)-(30+17*run)*Smooth(1-(contact-f)/.15)
                : -(30+17*run)*(1-Smooth(u/.8))+11*Smooth((u-.62)/.38);
            roll*=move*(1-.63*std::abs(direction.Y));
            if (i) roll-=(1-move)*duck*28;
            double pivot=roll<0 ? 19:-6.8;
            Q rotor=Pitch(roll);
            V lever=V(pivot,0,-10);
            V rest(-side*(Fight?13:7)+side*size*3-side*11*duck-(i?7:0)*duck,side*(16+5*duck),10);
            if (Guard) rest=V(-side*(7+4*size),side*18,10);
            double lateral=std::abs(direction.Y);
            V moving=V(0,side*(12+6*lateral+5*duck),10);
            moving.X+=direction.X*tr*stride*(1+.21*Min(direction.X,0))-side*direction.Y*swing*7;
            moving.Y+=direction.Y*tr*stride*.37+side*lateral*swing*2.5;
            V target=Lerp(rest,moving,move)+(lever-rotor*lever);
            target.Z+=move*swing*(8+19*run)*(1-.32*duck)*(1+.87*std::cos(u*3.14))*(1-.52*lateral);
            foot[i]=target;
            boot[i]=Yaw(side*(13-8*move+9*duck))*rotor;
            V hk=hips+pelvis*V(0,side*9.5,0);
            V r=hk-foot[i];
            maxZ=Min(maxZ,foot[i].Z+std::sqrt(Clamp(83.8*83.8-r.X*r.X-r.Y*r.Y,32,7100))-(hk.Z-hips.Z));
        }
        hips.Z=maxZ;
        if (sit>0 || rising>0)
        {
            V seatedHip(1.17*leanSeat+.47*cabin.Shift,1.07*glance+.41*cabin.Rock,55.8+.14*breath+.16*cabin.Rattle);
            hips=Lerp(hips,seatedHip,sit)+V(7.7*rising,0,6.1*rising);
            pelvis=Mix(pelvis,Yaw(size*4)*Bank(1.6*glance),sit);
            for (int i=0;i<2;++i)
            {
                double side=i?1:-1;
                V resting(45+side*size*9.1+4*glance+side*3*leanSeat,side*(18+3*size),10);
                Q relaxed;
                cabin.Foot(resting,relaxed,side,size,leanSeat);
                foot[i]=Lerp(foot[i],resting,sit);
                boot[i]=Mix(boot[i],relaxed,sit);
            }
        }
        if (push>0)
        {
            hips=Lerp(hips,leapHip,push)-V(0,0,7*Pulse(push));
            pelvis=Mix(pelvis,leap,push);
            for (int i=0;i<2;++i)
            {
                double side=i?1:-1;
                foot[i]=Lerp(foot[i],leapHip+leap*leapLeg(side),push);
                boot[i]=Mix(boot[i],leap*Pitch(side==sign?-19:-35),push);
            }
        }
        if (vault>0)
        {
            hips.Z+=11*run*vault;
            pelvis=pelvis*Bank(17*sign*vault);
            for(int i=0;i<2;++i)
            {
                double side=i?1:-1;
                V high=hips+V(side==sign?29:-32,side*22,-33);
                foot[i]=Lerp(foot[i],high,vault);
                boot[i]=Mix(boot[i],Pitch(-41)*Yaw(side*29),vault);
            }
        }
        if (Fall)
        {
            const double buckle=Smooth((d-.035)/.37);
            const double sink=Smooth((d-.13)/.59);
            const double restZ=sideFall?24.7:(backFall?24.8:19.8);
            hips.Z=Blend(hips.Z,Min(hips.Z,51-3*size),buckle);
            hips.Z=Blend(hips.Z,restZ+5*bounce,sink);
            V drift=sideFall ? V(7*size,-sign*(26+8*skid),0):V(-tip*(32+9*skid),sign*16,0);
            hips=hips+drift*collapse+V(-3*hitX,-3*hitY,0);
            pelvis=Mix(pelvis,Yaw(13*sign)*Pitch(tip*15-8)*Bank(-7*size),buckle);
            pelvis=Mix(pelvis,flat,land);
            for (int i=0;i<2;++i)
            {
                double side=i?1:-1;
                double tuck=side==sign ? 1:0;
                V target=hips+flat*V(2*size,side*(21+8*tuck+5*size),-77+(tumble>=3?21:8)*tuck);
                if (sideFall) target=hips+flat*V(tuck?4:-23,side*11,-64+22*tuck);
                target.Z=6.87+(sideFall?8*tuck:1.3*tuck);
                foot[i]=Lerp(foot[i],target,Smooth((d-.16-.08*tuck)/.68));
                Q resting=fallYaw*Yaw((sideFall?89*sign:(backFall?0:180))+side*(58+15*size))*Bank(side*85);
                boot[i]=Mix(boot[i],resting,Smooth((d-.34)/.51));
            }
        }
    }
    if (action.Active)
        action.Legs(hips,pelvis,foot,boot,breath,glance,peek,hitX,hitY,flinch,collapse);
    if (cast.Live>0) cast.Pelvis(hips,pelvis);
    P.Part[ManPelvis]=pelvis.At(hips);
    for (int i=0;i<2;++i)
    {
        double side=i?1:-1;
        V hip=hips+pelvis*V(0,side*9.5,0);
        V pole=pelvis*V(1,side*(.18+sit*.17+duck*.43*(1-sit)),0);
        if (Climbing) pole=V(.69,side*.88,-.1);
        if (Hurt) pole=V(1,side*.37,-.7);
        if (Fall)
        {
            V rest=sideFall ? fallYaw*V(1,side*.17,.19) : V(.11,side,backFall?.81:-.07);
            pole=Lerp(pole,rest,collapse);
        }
        if (action.Active) action.KneePole(pole,side);
        foot[i]=Reach(hip,foot[i],.1,83.97);
        V knee=Joint(hip,foot[i],pole,42,42,Fly||Glide||Swim ? -300:(Hurt?9.05:6.7+2.35*(action.Low+action.Skid)));
        knees[i]=knee;
        V hinge=pelvis*Yaw(side*(11+duck*12*(1-sit)+sit*6))*V(0,1,0);
        V actual=(knee-hip).Cross(foot[i]-knee).Unit();
        // When sprawling, the knee can pass outside the hip with the
        // thigh nearly parallel to +Y. Preserve its bend through the turn.
        if (action.Low<=0 && hinge.Dot(actual)<0) actual=actual*-1;
        hinge=Lerp(hinge,actual,.42+.27*duck*(1-sit));
        int base=i?ManThighR:ManThighL;
        P.Part[base]=Bone(knee-hip,hinge).At(hip);
        P.Part[base+1]=Bone(foot[i]-knee,hinge).At(knee);
        P.Part[base+2]=boot[i].At(foot[i]);
    }

    // Pelvis, rib cage, neck and eyes each follow a different fraction
    // of the motion. During the exit the two neighboring states meet on
    // the same extended lead knee, arm and line of sight.
    V waist=hips+pelvis*V(0,0,9);
    const Q leapChest=Yaw(-sign*12)*Pitch(-33)*Bank(sign*7);
    const Q leapHead=Yaw(sign*7)*Pitch(-13)*Bank(sign*6);
    Q torso,skull;
    if (Fly || Glide)
    {
        const double turn=Clamp(S.Right*.012,-10.,10.);
        Q air=pelvis*Pitch(14-9*dive)*Bank(4*std::sin(t*1.67));
        Q hang=Yaw(4*std::cos(t*1.8))*Pitch(3+17*jerk+3*std::sin(t*2))*Bank(turn*.46);
        torso=Mix(Mix(air,leapChest,out),hang,open);
        Q observe=torso*Yaw(9*scan)*Pitch(37-19*dive+3*std::sin(t*2.7));
        Q search=Yaw(17*scan+turn)*Pitch(-18+7*std::sin(t*.82)-17*jerk)*Bank(3*size);
        skull=Mix(Mix(observe,leapHead,out),search,open);
    }
    else if (Climbing)
    {
        const double cycle=climb*Circle/(2*rungs);
        const double sweep=std::sin(cycle+.31);
        torso=Mix(Bank(7*sweep)*Yaw(-5*std::cos(cycle))*Pitch(-13.6+2.7*std::sin(2*cycle)),
                  Yaw(5*sign)*Pitch(-21),stepOff);
        skull=Yaw(5*glance+4*std::cos(cycle))*Pitch(16+4*breath-37*stepOff)*Bank(3*sweep);
    }
    else if (Hurt)
    {
        torso=Bank(11*sign+4*hitY)*Pitch(-61+2.4*breath+4*hitX)*Yaw(-3*sign);
        skull=Yaw(13*sign+13*scan)*Pitch(-39+9*breath-8*flinch)*Bank(13*sign);
    }
    else if (Swim)
    {
        torso=Pitch(-61+3*std::sin(a*2))*Bank(23*step);
        skull=Yaw(28*step)*Pitch(-13+3*std::sin(a*2))*Bank(16*step);
    }
    else if (Guard)
    {
        cabin.Crew(torso,skull,size,glance,breath,scan,signal,signalSide);
    }
    else
    {
        const double flex=-4-8*aim-move*(4+9*run)-12*duck+.57*breath+1.9*kick+
            (Fight?.26*look:0)+10*hitX-5*flinch-11*vault+.47*rock+.37*alert*breath;
        const double bank=-19.8*peek+3*aim+2.4*move*step-6.4*move*direction.Y+
            12*hitY+20*sign*vault-1.93*rock;
        const double turn=(Fight?21+6*aim:0)-wave*move*(Fight?6:14)+2*kick+
            9*hitX*sign-13*hitY+4*reload+1.3*(1-move)*glance+3.1*check+.71*rock;
        torso=Bank(bank)*Yaw(turn)*Pitch(flex);
        skull=Yaw((1-aim)*(size*3+scan*7+2*step*move)-15*hitY+17.1*check-1.1*rock)*
            Pitch(look*(.72+.1*aim)-4-5*duck+.58*breath+.8*move*step-4*run-12*flinch+6*hitX-9*vault+
                2.71*std::abs(check)-1.81*rock)*
            Bank(-7*aim-12*peek+8*hitY+5*sign*vault-1.33*check+.83*rock);
        if (sit>0 || rising>0)
        {
            cabin.Passenger(torso,skull,size,glance,breath,scan,leanSeat,rising,style);
        }
        if (push>0)
        {
            torso=Mix(torso,leapChest,push);
            skull=Mix(skull,leapHead,push);
        }
        if (Fall)
        {
            const double curl=Window(d,.05,.28,.59);
            waist.Z+=collapse*(sideFall?2.3:1.9);
            Q brace=pelvis*Yaw(sign*(9+14*curl))*Pitch(-21*curl-6)*Bank(sign*11*curl);
            Q settle=flat*Yaw(9*sign)*Pitch(backFall?9:-3)*Bank(7*size);
            if (sideFall) settle=fallYaw*Bank(sign*(91-3*bounce))*Pitch(-8+4*size)*Yaw(sign*5);
            torso=Mix(Mix(torso,brace,Smooth((d-.07)/.27)),settle,land);
            Q loose=torso*Yaw((backFall?44:62)*sign+16*size)*Pitch((backFall?14:-8)+16*bounce)*Bank(7*size);
            if (sideFall) loose=torso*Yaw(-sign*13+4*size)*Bank(sign*(29+9*bounce))*Pitch(-8);
            skull=Mix(skull,loose,Smooth((d-.13)/.60));
        }
    }
    if (action.Active)
        action.Body(torso,skull,S,breath,glance,aim,look,peek,kick,reload,hitX,hitY,flinch,collapse,sign);
    if (cast.Live>0) cast.Body(torso,skull);
    V neck=waist+torso*V(1,0,50.5)+V(2.6*aim,3.8*aim,-1.7*aim);
    if (action.Low>0) neck=neck+V(.93,-.33-2.11*aim,1.89+3.1*Smooth(-look/24.)*(1-collapse))*action.Low;
    V eye=neck+skull*V(10,3.3,14);
    P.Part[ManVest]=torso.At(waist);
    P.Part[ManHead]=skull.At(neck);
    P.Eye=eye.UE();
    P.Head=(neck+skull*V(.9,0,13)).UE();
    P.Chest=(waist+torso*V(1.7,0,29)).UE();
    P.Hips=hips.UE();
    V shoulder[2];
    for (int i=0;i<2;++i)
    {
        double side=i?1:-1;
        double extend=(Fight ? 2.4*aim+(i?0:1.9):0)+sit*1.7+1.2*open;
        shoulder[i]=waist+torso*V(1.4+extend+.46*alert*breath,side*20.2,
            42.4+open*2.2+flinch*(3-side*1.3*hitY)+.61*alert*breath+.43*side*rock);
    }

    if (cabin.Weight>0) cabin.Shoulders(shoulder,leanSeat,breath,Guard,signalSide);
    if (action.Active) action.Shoulders(shoulder);
    if (cast.Live>0) cast.Shoulders(shoulder);

    // Contact points measured in weapon coordinates keep the fingers on
    // the grip and handguard through pitch, aim, recoil and reload.
    const Mount& mount=Mounts(S.Weapon);
    const V support=action.Support(S.Weapon,mount.Support);
    const bool pistol=S.Weapon==3;
    const bool tube=S.Weapon==4;
    const double ready=(1-aim)*((tube?12:25)+13*move*run+look*.53);
    Q gun=Yaw(-4*(1-aim)+2*step*move*(1-aim)-11*reload-13*hitY+30*sign*vault+1.39*check-.51*rock)*
        Pitch(look-ready+kick*(pistol?7:3.4)+16*reload+1.3*wave*move+.28*breath+
              11*hitX-9*flinch-22*vault+.72*alert*breath-.67*rock)*
        Bank(-8*(1-aim)-28*reload-10*peek+16*hitY+17*sign*vault+.91*check-1.14*rock);
    V stock=shoulder[1]+torso*(tube?V(3,-1,6.6):V(8.7,-11,2+5*aim))-
        gun*V(kick*2.2+reload*5,0,3*reload);
    V weapon=stock-gun*mount.Butt;
    if (pistol)
    {
        V rest=waist+torso*V(5,0,39)+gun*V(34,7,5);
        weapon=Lerp(rest,eye+gun*V(40,0,-2.4),aim)-gun*V(12*reload+2.4*kick,0,8*reload);
    }
    if (Fight)
    {
        // Ease the aperture into the line of sight. Preserve the stock
        // contact when the shoulder cannot follow a very steep angle.
        const double sight=mount.Sight;
        if (!pistol)
        {
            V sightLine=eye+gun*V(0,tube?8:0,-sight);
            V forward=gun*V(1,0,0);
            if (tube)
                weapon=weapon+forward*(Clamp(10.9-(weapon-eye).Dot(forward),0.,10.4)*aim*(1-reload)*(1-kick)*(1-flinch));
            V adjust=sightLine-weapon;
            adjust=adjust-forward*adjust.Dot(forward);
            double distance=adjust.Len();
            double fraction=distance>5.6?5.6/distance:1.;
            weapon=weapon+adjust*(fraction*aim*(1-reload)*(1-kick)*(1-flinch));
        }
        if (action.Active)
            action.Rifle(S,gun,weapon,eye,mount,breath,aim,look,peek,kick,reload,hitX,hitY,flinch);
        // Preserve the grip for steep angles and long receivers by letting
        // the stock slide into the shoulder pocket before full extension.
        for(int i=0;i<2;++i)
        {
            V target=weapon+gun*(i ? mount.Trigger:support);
            weapon=weapon+(Reach(shoulder[i],target,7,59.9)-target);
        }
    }
    if (cast.Live>0 && Fight)
    {
        cast.Carry(gun,weapon,shoulder[0],support,S.Weapon);
        V target=weapon+gun*support;
        weapon=weapon+(Reach(shoulder[0],target,7,59.9)-target);
    }
    P.Rifle=gun.At(weapon);
    P.Muzzle=(weapon+gun*V(mount.Length,0,0)).UE();
    if (Fall)
    {
        const double drop=Smooth((d-.095)/.57);
        Q dropped=Mix(gun,Yaw(-59*sign+29*size)*Pitch(1)*Bank(-90*sign),drop);
        V landing(27*size-13*sign,(68+20*skid)*sign,tube?9.6:4.6);
        V place=Lerp(weapon,landing,drop)+V(0,0,18*Pulse(drop)+3*bounce);
        P.Rifle=dropped.At(place);
        P.Muzzle=(place+dropped*V(mount.Length,0,0)).UE();
    }

    // Inflate the center cells first, then spread the outer panels. Keep
    // the suspension origin with the torso as the straps load up.
    const double deploy=Glide ? Smooth(S.Deploy/.76):1;
    const double spread=Glide ? Smooth((S.Deploy-.15)/.74):1;
    Q wind=Yaw(1.7*std::sin(t))*Pitch(-29*(1-deploy)+4*jerk)*
        Bank(2*std::cos(t*1.57)+Clamp(S.Right*.006,-7.,7.));
    V scale(.24+.76*deploy,.115+.885*spread,.45+.55*deploy+.043*jerk);
    V anchor=hips+torso*V(3,0,44.76)-wind*V(3*scale.X,0,44.76*scale.Z);
    P.Chute=FTransform(FQuat(wind.U.X,wind.U.Y,wind.U.Z,wind.W),anchor.UE(),scale.UE());

    V watch;
    for (int i=0;i<2;++i)
    {
        const double side=i?1:-1;
        V shoulderP=shoulder[i];
        V wrist,pole(-.31,side*.73,-1.23);
        Q glove;
        if (Fly || Glide)
        {
            wrist=shoulderP+torso*V(8-16*dive,side*(44-19*dive),27-62*dive+4*std::sin(t*2+side));
            pole=torso*V(-1,side*.5,-.35+1.1*dive);
            glove=Hand(torso*V(.35,side*(.8-.5*dive),.92-2*dive),torso*V(-1,side*.31,.07));
            if (Glide)
            {
                Q handle=wind*Yaw(-side*90)*Pitch(52);
                V toggle=anchor+wind*V(19*scale.X,side*37.43*scale.Y,96.7*scale.Z);
                double grip=Smooth((S.Deploy-.06)/.69);
                wrist=Lerp(wrist,toggle-handle*V(8.7,0,-4.13),grip)+torso*V(9,side*4,5)*Pulse(grip);
                pole=Lerp(pole,V(-.21,side*1.03,-.57),grip);
                glove=Mix(glove,handle,grip);
            }
        }
        else if (Climbing)
        {
            // Alternating hand and contralateral foot, with a small arc
            // away from the rung as it is released.
            double f=ClimbCycle(climb,rungs,1-i);
            double j=RungAdvance(f);
            double lift=Pulse(j);
            double height=rungs*(std::floor(185/rungs)+2*(j-f));
            shoulderP=shoulderP+torso*V(2.3,0,3.7)*Smooth((height-153)/31)*(1-stepOff);
            V target(depth-8.3*lift,side*(20.3+2*lift),height);
            glove=Pitch(17+13*lift+Clamp((height-153)*.28,-8.,12.));
            // Transition onto the vertical rail above the highest rung.
            double rail=Smooth((height-deck)/rungs);
            V hold(depth-2-4*lift,side*railHalf,Min(height,deck+railHeight));
            target=Lerp(target,hold,rail);
            glove=Mix(glove,Bank(-side*90),rail);
            wrist=target-glove*V(8.7,0,-4.13);
            pole=V(-.62,side*.47,-1.33);
            double release=Smooth(S.Dismount/.55);
            wrist=Lerp(wrist,waist+torso*V(17,side*24,9),release);
            glove=Mix(glove,Pitch(-47)*Bank(-side*61),release);
        }
        else if (Hurt)
        {
            if (side==sign)
            {
                wrist=V(-3+2.7*step,side*35,6.3);
                glove=Yaw(side*21)*Pitch(-3);
                pole=V(-.59,side*.63,.21);
            }
            else
            {
                wrist=waist+torso*V(22,side*5,25);
                glove=Hand(torso*V(.18,-side,.6),torso*V(1,0,0));
                pole=V(-1,side*.71,.17);
            }
        }
        else if (Swim)
        {
            double p=a+i*Circle*.5;
            wrist=shoulderP+V(51*std::cos(p),side*13,43*std::sin(p)-6);
            pole=V(-.38,side*1,.9);
            glove=Pitch((p*360/Circle)-86)*Bank(-side*11);
        }
        else if (Fight)
        {
            wrist=weapon+gun*(i ? mount.Trigger:support);
            glove=gun;
            pole=i ? Pitch(look*.41)*V(-.53,1.08,-1.38):Pitch(look*.69)*V(-.28,-.73,-1.2);
            if (!i && reload>0)
            {
                double pull=Smooth((S.Reload-.22)/.17)*Smooth((.71-S.Reload)/.19);
                V well=tube?V(28,-6,-15):(pistol?V(-8,-5,-16):V(9,-7,-19));
                wrist=Lerp(wrist,Lerp(weapon+gun*well,waist+torso*V(18,-12,9),pull*(1-action.Low)),reload);
                glove=Mix(glove,gun*Yaw(9)*Pitch(24),reload);
            }
            if (!i && vault>0)
            {
                wrist=Lerp(wrist,waist+V(9,side*31,-25),vault);
                pole=Lerp(pole,V(-1,side*.65,.1),vault);
                glove=Mix(glove,Pitch(-31)*Bank(9),vault);
            }
        }
        else
        {
            double swing=-wave*side*move;
            wrist=shoulderP+V(11+swing*(31+8*run),side*(6-4*swing),-54+21*run+7*move+swing*(6+10*run));
            pole=V(-1,side*.33,-.43);
            glove=Yaw(-side*12)*Pitch(-57+44*run+26*swing)*Bank(-side*78);
        }
        if (action.Active) action.Arm(wrist,pole,glove,shoulderP,side,Fight,reload,S.Reload);
        if (sit>0 || Guard || rising>0)
        {
            V lap,elbow;
            Q rest;
            cabin.Arm(lap,elbow,rest,i,style,Guard,knees[i],hips,waist,neck,torso,skull,watch,size,breath);
            if (signal>0 && side==signalSide)
            {
                // The two crew give the all-clear, then direct jumpers aft.
                double lift=Pulse(signal);
                V cue=shoulderP+V(-31+2*glance-3.1*cabin.Pat,
                    side*(46-2.7*cabin.Pat),14+2*breath+2.7*cabin.Shift-3.1*cabin.Pat);
                lap=Lerp(lap,cue,signal)+V(13,0,24)*lift;
                elbow=Lerp(elbow,V(-.62,side*.31,-1),signal);
                rest=Mix(rest,Hand(V(-.62,side,.49),V(0,0,1)),signal);
            }
            const double held=Guard ? 1:sit;
            if (Ground && S.Rise>=0)
            {
                // Brace on the knees during the first push up.
                double brace=Smooth(S.Rise/.34);
                lap=Lerp(lap,hips+V(35,side*18,11),brace);
                rest=Mix(rest,Yaw(-side*12)*Pitch(-24),brace);
                elbow=Lerp(elbow,V(-.61,side*.45,-1),brace);
            }
            wrist=Lerp(wrist,lap,held);
            pole=Lerp(pole,elbow,held);
            glove=Mix(glove,rest,held);
        }
        if (push>0 || out>0)
        {
            double takeoff=push+out;
            bool front=side!=sign;
            V extend=front?V(36,side*5,-12):V(-41,side*9,-37);
            wrist=Lerp(wrist,shoulderP+extend,takeoff);
            pole=Lerp(pole,front ? V(-.31,side*.49,-1):V(-1,side*.23,.21),takeoff);
            glove=Mix(glove,Hand(front?V(1,-side*.37,.26):V(-.27,side*.23,-1),V(0,side,0)),takeoff);
        }
        if (Fall)
        {
            double down=Smooth((d-.11)/(.64+.04*side*sign));
            bool high=side==sign;
            V loose=sideFall?V(high?31:51,side*29,0):
                V((high?32:-23)*(tumble>=3?-1:1),side*(high?24:37),0);
            V end=shoulderP+fallYaw*loose;
            end.Z=(i?(backFall?7:5.2):4.3)+(sideFall&&high?3.1:0)+2.4*bounce;
            if (action.Low>0)
            {
                V splayed=shoulderP+V(high?31:21,side*(high?17:23),0);
                splayed.Z=(i?5.7:4.7)+1.4*bounce;
                end=Lerp(end,splayed,action.Low);
            }
            wrist=Lerp(wrist,end,down);
            pole=Lerp(pole,Lerp(fallYaw*V(-.1,side,.21),V(.3,side,-.8),action.Low),down);
            Q rest=fallYaw*Yaw((high?42:116)*side)*Bank(backFall?127:-24);
            glove=Mix(glove,Mix(rest,Yaw(side*29)*Bank(-20),action.Low),down);
        }
        if (cast.Live>0)
            cast.Arm(wrist,pole,glove,shoulderP,i==0,Fight,S.Throw);
        wrist=Reach(shoulderP,wrist,6.1,59.97);
        V elbow=Joint(shoulderP,wrist,pole,32.2,27.8,Fall || Hurt || action.Low>0 ? 6.7:-350);
        if (i && cast.Live>0)
        {
            // Keep the hand inside a natural arc from the forearm. Apply
            // the same orientation to the release socket and the item.
            V forward=glove*V(1,0,0), forearm=(wrist-elbow).Unit();
            double angle=std::acos(Clamp(forward.Dot(forearm),-1.,1.))/Deg;
            if (angle>34.)
                glove=Axis(forward.Cross(forearm).Unit(),(angle-34.)*cast.Live)*glove;
        }
        V bend=(wrist-elbow).Cross(elbow-shoulderP).Unit();
        if (bend.Dot(bend)<.1) bend=torso*V(0,1,0);
        const int base=i ? ManArmR:ManArmL;
        Q sleeve=Bone(wrist-elbow,bend);
        P.Part[base]=Bone(elbow-shoulderP,bend).At(shoulderP);
        P.Part[base+1]=sleeve.At(elbow);
        P.Part[base+2]=glove.At(wrist);
        if (i)
        {
            P.Grenade=glove.At(wrist+glove*V(6.83,-3.54,1.23));
            P.bGrenade=Ground && S.Throw>=.104 && S.Throw<ManReleaseTime;
        }
        if (!i && style==4 && sit>0) watch=elbow+sleeve*V(5.41,-3.93,-22.63);
    }
    return P;
}

#include "ManFar.inl"

// One draw instead of fifteen beyond the articulated range. Four running
// or moving aim phases are enough to track a full stride at 14 updates/s.
static inline int ManFarKey(const FManState& S)
{
    using namespace BWInfantry;
    if (S.Mode==EManMode::Canopy) return S.Deploy<.22?4:(S.Deploy<.57?22:5);
    if (S.Mode==EManMode::Freefall) return S.Exit<.40?21:(S.Forward>1610?12:4);
    if (S.Mode==EManMode::Downed || S.Mode==EManMode::Fallen) return 11;
    if (S.Mode==EManMode::Ladder)
    {
        const double height=S.ClimbTop<99000 ? S.Climb-S.ClimbTop:S.Climb;
        return Fraction(height/(2*Clamp(S.Rung,22.,39.))+.18)<.5 ? 10:20;
    }
    const int phase=static_cast<int>(Fraction(S.Phase/Circle+.075)*4);
    if (S.Mode==EManMode::Swim) return phase>=2 ? 19:6;
    double speedSq=S.Forward*S.Forward+S.Right*S.Right;
    const int gunKey=S.Armed?S.Weapon:0;
    if (S.Prone>.61)
        return ManFarLowKey(S.Crawl>.24?(phase>=2?2:1):0,gunKey);
    if (S.Slide>.152 && S.Slide<.836) return ManFarLowKey(3,gunKey);
    if (S.Crouch>.43 || S.Prone>.21) return ManFarGunKey(speedSq>90*90 ? (phase>=2?18:17):3,gunKey);
    if (speedSq>113*113)
    {
        static const int run[]={1,8,2,9};
        return ManFarGunKey(S.Aim>.46 ? 13+phase:run[phase],gunKey);
    }
    return ManFarGunKey(S.Aim>.34 ? 0:7,gunKey);
}
