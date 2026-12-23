#pragma once
// Ground contact and upper-body actions for the infantry rig. See
// ../Arms/ArmMotion.inl for the matching first-person timing. All rotations
// here use the rig convention, in which positive bank raises the right side.
namespace BWInfantry
{
    // Local contact on the held prop, its camera-relative position, then
    // impact orientation (pitch, yaw, UE roll). Kept independent of FArmPose.
    struct ShoveSocket { V At,End,Angle; };
    static inline const ShoveSocket& GripStrike(int index)
    {
        static const ShoveSocket table[]={
            {{19.7,0,0},{47.73,-.84,-1.23},{6.71,-79.2,9.73}},
            {{23.1,0,0},{49.41,-.92,-1.53},{5.87,-82.3,12.41}},
            {{14.7,0,0},{46.14,-1.08,-1.16},{5.17,-74.7,10.12}},
            {{5.31,0,0},{49.17,-.37,-.73},{14.1,-43.1,4.71}},
            {{27.,0,-2.61},{52.31,-.26,-2.54},{5.18,-73.6,7.07}},
            {{22.14,0,.91},{49.21,-.51,-1.94},{8.01,-83.3,11.38}},
            {{18.91,0,.14},{48.54,-1.01,-1.37},{7.26,-77.7,9.7}},
            {{24.7,0,0},{50.73,-.79,-1.48},{4.63,-84.1,13.41}}
        };
        return table[index>=0 && index<8?index:0];
    }
    static inline Q Euler(V angles)
    {
        return Yaw(angles.Y)*Pitch(angles.X)*Bank(-angles.Z);
    }

    struct GroundMotion
    {
        bool Active=false;
        double Low=0, Crawl=0, Left=0, Pull=0, Lift=0, Plant=0, KneePull=0, Release=0;
        double Skid=0, Knee=0, Rise=0, Travel=0, Grit=0, SkidLeft=0, SkidRight=0;
        double Fold=0, Tight=0, Across=0;
        double Prep=0, Hold=0, Rebound=0, Follow=0, Check=0, Raise=0, Tuck=0, Settle=0;
        double Death=0, Night=0, Reverse=0, CrossMove=0;

        GroundMotion(const FManState& s,bool active,double d)
        {
            if (!active) return;
            Death=Smooth(d/.64);
            Low=Sat(s.Prone);
            if (s.Night>0 && s.Armed)
            {
                Night=Smooth((s.Night-.46)/.217)*(1-Death);
                Active=true;
            }
            if (Low>0)
            {
                Active=true;
                Crawl=Sat(s.Crawl)*(1-Death);
                if (Crawl>0)
                {
                    const double a=s.Phase;
                    Left=std::sin(a)*Crawl;
                    Pull=std::cos(2*a-.33)*Crawl;
                    Lift=std::sin(2*a-.67)*Crawl;
                    Plant=Smooth((std::sin(2*a-.731)-.346)/.654)*Crawl;
                    KneePull=std::sin(a+.28)*Crawl;
                    Release=std::cos(a+.28)*Crawl;
                    Reverse=Smooth(-s.Forward/77);
                    CrossMove=Clamp(s.Right/81.,-1.,1.);
                }
            }
            const double T=s.Bash;
            double busy=0;
            if (T>0 && T<1 && s.Armed)
            {
                Active=true;
                const double live=1-Death;
                const double reach=Sat((T-.107)/(.34-.107));
                Prep=Window(T,.0,.121,.312)*live;
                Hold=reach*reach*(2-reach)*(1-Smooth((T-.375)/.462))*live;
                Rebound=Window(T,.34,.452,.696)*live;
                Check=s.bContact?Window(T,.34,.394,.597)*live:0;
                Follow=s.bContact?0:Window(T,.34,.436,.667)*live;
                Raise=Window(T,.111,.243,.34)*live;
                Tuck=Window(T,.483,.688,.961)*live;
                Settle=Window(T,.689,.864,1)*live;
                busy=Smooth(T/.176)-Smooth((T-.623)/.377);
            }
            if (s.Wall>0 && s.Armed)
            {
                Active=true;
                const double available=(1-Death)*(1-busy);
                Fold=Smooth(s.Wall/.492)*available;
                Tight=Smooth((s.Wall-.37)/.63)*available;
                Across=Smooth((s.Wall-.14)/.79)*available;
            }
            const double t=s.Slide;
            if (t>0 && t<1)
            {
                Active=true;
                const double live=(1-Death)*(1-Low);
                Skid=(Smooth(t/.281)-Smooth((t-.701)/.299))*live;
                SkidLeft=(Smooth(t/.246)-Smooth((t-.729)/.271))*live;
                SkidRight=(Smooth(t/.314)-Smooth((t-.646)/.354))*live;
                Knee=Window(t,.037,.16,.357)*live;
                Rise=Window(t,.667,.831,1)*live;
                Travel=Skid*std::sin(17.67*t+.22);
                Grit=Skid*(std::sin(56.13*t-.67)+.53*std::sin(89.14*t+.38));
            }
        }

        // Height of the sole for a rotated boot. Allow the contact patch to
        // travel from the heel to the tread or outside edge through a slide.
        static double Ankle(Q orientation)
        {
            V z(0,0,1);
            double a=z.Dot(orientation*V(1,0,0));
            double b=z.Dot(orientation*V(0,1,0));
            double c=z.Dot(orientation*V(0,0,1));
            return -Min(-7.23*a-4.1*std::abs(b)-9.76*c,
                   Min(15.43*a-5.73*std::abs(b)-9.94*c,20.86*a-3.52*std::abs(b)-8.63*c));
        }
        void Legs(V& hips,Q& pelvis,V* foot,Q* boot,double breath,double glance,
                  double peek,double hitX,double hitY,double flinch,double collapse) const
        {
            if (Skid>0)
            {
                // Land on one side of the hip. The lead heel skims the
                // ground as the folded foot moves under the torso to stand.
                hips=Lerp(hips,V(-4.3,3.8,14.4+.44*Travel+.16*Grit),Skid)+
                    V(-2.2*Knee+3.1*Rise,1.3*Knee,-3.6*Knee+4.7*Rise);
                pelvis=Mix(pelvis,Yaw(9.4)*Pitch(12.4)*Bank(7.4+1.3*Travel),Skid);
                foot[0]=Lerp(foot[0],V(72.1+2.6*Travel,-16.3,10),SkidLeft);
                foot[1]=Lerp(foot[1],V(-19.1-2.7*Travel,32.1,10),SkidRight)+
                        V(-21.8,6.2,0)*Pulse(SkidRight);
                boot[0]=Mix(boot[0],Yaw(-15.8)*Pitch(56.4+4*Travel)*Bank(-10.4),SkidLeft);
                boot[1]=Mix(boot[1],Yaw(-61.1)*Pitch(-3.1+2*Travel)*Bank(-78.1),SkidRight);
                for (int i=0;i<2;++i)
                    foot[i].Z=Blend(foot[i].Z,Ankle(boot[i])+.18*Grit+.37,i?SkidRight:SkidLeft);
            }
            if (Low>0)
            {
                // An alternating elbow pull loads the opposite knee. Moving
                // the hips against the shoulders keeps the head on target.
                const V flat(-11.4+1.29*Pull-1.6*hitX,-13.6-3.2*Left+3.4*peek-1.8*hitY,
                    17.1+.28*breath+.87*Crawl+.89*Lift-.7*Plant-.73*flinch);
                hips=Lerp(hips,Lerp(flat,V(-10.7,-8.6,16.9),collapse),Low);
                Q flatHip=Yaw(10.3-7.9*Left)*Pitch(-83.9+1.57*Lift)*Yaw(2.1+5.4*Left);
                pelvis=Mix(pelvis,Mix(flatHip,Yaw(12.5)*Pitch(-88)*Yaw(-5),collapse),Low);
                for (int i=0;i<2;++i)
                {
                    double side=i?1:-1;
                    double flex=.5*(Crawl+side*KneePull*(1-2*Reverse));
                    double toe=Smooth(side*Release*(1-2*Reverse))*Crawl;
                    double loose=i?1:0;
                    V hip=hips+pelvis*V(0,side*9.5,0);
                    V ankle=hip+V(-81.1+3.19*loose+17.1*flex+glance*.74*(1-collapse),
                                  side*(11.7+3.4*loose+5.45*flex+5.2*CrossMove*Release),0);
                    Q resting=Yaw(side*(118+7.3*loose-17*flex))*Pitch(-7.3-15.7*flex)*Bank(side*(83.1-19.6*flex));
                    const double pullBack=Sat(Low+side*.074*Pulse(Low));
                    boot[i]=Mix(boot[i],resting,pullBack);
                    ankle.Z=Ankle(boot[i])+.38+5.8*toe;
                    foot[i]=Lerp(foot[i],ankle,pullBack);
                    foot[i].Z=Blend(foot[i].Z,ankle.Z,Smooth(Low/.57));
                }
            }
            const double drive=Hold-.42*Prep-.21*Check+.24*Follow;
            hips=hips+V(4.6*drive-1.1*Tight,1.4*Prep-1.8*Hold,-1.74*Prep-2.37*Hold)*(1-.7*Low);
            if (drive!=0 || Prep!=0) pelvis=Yaw(4.1*Prep-7.91*drive)*pelvis;
        }
        void KneePole(V& pole,double side) const
        {
            if (Skid>0)
                pole=Lerp(pole,side>0?V(.83,.91,-.139):V(.81,-.43,1.19),Skid);
            if (Low>0)
                pole=Lerp(pole,V(.13,side*(.81+.16*side*KneePull),-1.3),Low);
        }
        void Body(Q& torso,Q& skull,const FManState& s,double breath,double glance,double aim,
                  double look,double peek,double kick,double reload,double hitX,double hitY,
                  double flinch,double collapse,double sign) const
        {
            if (Skid>0)
            {
                Q sliding=Bank(11.9-10*peek+3*Travel+6*hitY)*Yaw(16+6*aim+2*Travel)*
                          Pitch(3.1+4.1*Travel+7.2*hitX-5*flinch+.16*look);
                Q focus=Yaw(3.7*glance*(1-aim))*Pitch(.83*look-4.1+.7*Travel-6*flinch)*Bank(5.3-7*aim-7*peek);
                torso=Mix(torso,sliding,Skid)*Pitch(-5.3*Knee-7*Rise);
                skull=Mix(skull,focus,Skid)*Pitch(-3.1*Knee+1.6*Rise);
            }
            if (Low>0)
            {
                Q prone=Yaw(9.1+4.7*Left+3.1*peek-3.4*hitY)*
                    Pitch(-69.6+.032*look+.39*breath+1.1*kick-1.2*Plant-1.8*flinch+2.1*hitX)*
                    Yaw(6.7-5.4*Left+3.2*reload+2*hitY);
                Q sight=Yaw((1-aim)*(glance*4+2.2*Left)-8*hitY)*
                    Pitch(-.9+Clamp(.72*look,-32.,31.)+.64*breath-4*flinch+.81*Lift)*
                    Bank(-2.87-14.2*aim-6*peek-2.6*Left+4*hitY);
                Q crumple=Yaw(11.8)*Pitch(-84.1)*Yaw(7.1*sign);
                Q loose=Yaw(10+51*sign)*Pitch(-47)*Bank(-24*sign);
                torso=Mix(torso,Mix(prone,crumple,collapse),Low);
                skull=Mix(skull,Mix(sight,loose,collapse),Low);
            }
            if (Tight>0 || Fold>0)
            {
                const double k=(1-aim)*(1-reload);
                torso=Yaw((-2*Fold-8.6*Tight)*k)*torso*Pitch((3.7*Fold+1.31*Tight)*k*(1-Low));
                skull=skull*Bank(3.21*Tight*k);
            }
            if (s.Bash>0 && s.Bash<1)
            {
                const double force=Hold+.19*Follow-.13*Check;
                torso=Yaw(7.7*Prep-17.7*force-2.3*Tuck)*torso*Pitch((4.3*Prep-8.4*force)*(1-.78*Low));
                skull=skull*Pitch(-2.4*Prep+3.3*Raise-2.8*force+2.34*Check)*Bank(-2.74*Prep+3.8*Hold);
            }
        }
        void Shoulders(V* shoulder) const
        {
            if (Low>0)
            {
                shoulder[0]=shoulder[0]+V(6.31+3.11*Left,4.2,-1.69+1.27*Left)*Low;
                shoulder[1]=shoulder[1]+V(1.81-3.73*Left,-1.33,-.28-1.11*Left)*Low;
            }
            const V drive(8.28*Hold-2.1*Prep,0,2.4*Hold+2.1*Raise);
            shoulder[0]=shoulder[0]+drive;
            shoulder[1]=shoulder[1]+drive;
        }
        void Rifle(const FManState& s,Q& gun,V& weapon,V eye,const Mount& mount,
                   double breath,double aim,double look,double peek,double kick,double reload,
                   double hitX,double hitY,double flinch) const
        {
            const bool pistol=s.Weapon==3, tube=s.Weapon==4;
            const double free=1-aim;
            if (Low>0)
            {
                // Prone ready holds the barrel near horizontal and lays the
                // stock into the shoulder pocket. The left forearm supports
                // the handguard and the right elbow steers the receiver.
                const double minPitch=-std::atan2(32.,mount.Length+(pistol?33:12))/Deg;
                const double cradled=Clamp(look*(.63+.37*aim)-4.4*free,minPitch,48.);
                Q prone=Yaw(free*(-5.2+2.45*Left-.89*Pull)-7*reload-3*hitY)*
                    Pitch(cradled+kick*(pistol?6.7:3.1)+12*reload+.19*breath+
                          3*hitX-2*flinch+free*(.79*Lift-.77*Plant))*
                    Bank(free*(8.1-6.81*Left+1.14*Lift)-20*reload-4*peek+3*hitY+1.17*aim);
                V sight(0,tube?8:0,-mount.Sight);
                double eyeX=pistol?28.7:(tube?13.27:Clamp(-mount.Butt.X-20.6,11.3,15.4));
                if (s.Weapon==7) eyeX+=2.9;
                V close=eye+prone*(sight+V(eyeX-1.97*kick-3.1*reload,0,0));
                close=close+V(-2.14*Pull,3.8+2.23*Left,-4.93+.613*Lift-.948*Plant)*free+
                            V(-2.73,3.41,-5.7)*reload;
                gun=Mix(gun,prone,Low);
                weapon=Lerp(weapon,close,Low);
            }
            if (Skid>0)
            {
                double allowed=(1-.763*Tight)*(1-.81*reload);
                V pivot=weapon+gun*V(0,tube?-8*aim:0,mount.Sight*aim);
                Q bank=Euler((V(22.7,-8.51,-23.7)*Skid+V(-4.26,-4.03,-5.16)*Knee+
                    V(2.63,1.34,3.83)*Rise+V(.461,.737,1.43)*Travel+
                    V(.12,.081,.29)*Grit)*(free*allowed)+
                    V(0,0,-6.41*Skid-1.53*Knee+1.23*Rise+.23*Travel)*(aim*allowed));
                V shift=V(-2.17,1.63,.37)*Skid+V(-.93,.74,-1.36)*Knee+V(.617,-.44,.741)*Rise;
                weapon=pivot+bank*(weapon-pivot)+shift*(free*allowed);
                gun=bank*gun;
            }
            if (Fold>0)
            {
                // First retract, then turn across the chest. Keep both
                // hands within reach when the stock leaves the shoulder.
                const double slim=pistol?.614:(tube?.81:1.);
                const double u=free*(1-.82*reload);
                V pivot=weapon+gun*V(0,0,-2.91);
                Q turn=Euler((V(-3.38,-8.81*slim,14.4)*Fold+
                              V(-11.7+6.84*Low,-35.93*slim,11.67)*Tight)*u);
                V translate=V(-5.29*slim,2.17,-.527)*Fold+V(-1.41*slim,1.84,tube?-4.87:-2.275)*Tight;
                weapon=pivot+turn*(weapon-pivot)+translate*u;
                gun=turn*gun;
                // The world mesh also needs to fit between the chest and
                // the wall. Lay the long barrel across the body near contact.
                Q guard=Yaw(pistol?-58.1:(tube?-78.4:-84.3))*
                    Pitch(-29.1+25.7*Low+Clamp(look*.22,-9.,12.))*Bank(-19.1);
                V tucked=eye+V(tube?8.7+14.3*Low*Smooth((look-12.)/24.):14.1,tube?13.1:12.4,tube?-13.9:-28.5+17.6*Low);
                gun=Mix(gun,guard,Across*u);
                weapon=Lerp(weapon,tucked,Across*u);
            }
            if (Night>0)
            {
                // With the tubes down, carry a canted rifle just below
                // the optics. Keep the muzzle axis on the firing line.
                double slung=Night*(1-Hold)*(1-.73*reload)*(1-.41*Tight);
                V offset=tube?V(0,9.7,-1.8):V(1.43,4.8,-6.7);
                weapon=weapon+gun*offset*(slung*(.51+.49*aim));
                gun=gun*Bank(slung*(tube?-5.7:-17.1));
                // Leave room for the larger ocular bells when the view
                // is angled up or when bringing the cheek to ground.
                weapon=weapon+V(4.1,2.1,-1.8)*(Smooth((look-28.)/31.)*slung*(1-.76*Low))+
                       V(0,2.83,0)*(Smooth((-look-24.)/17.)*slung*Low);
            }
            if (Low>0)
            {
                // Tilt the muzzle clear, then seat the lowest point of the
                // magazine against the ground when looking steeply down.
                const V forward=gun*V(1,0,0);
                double extra=tube?7.4:3.74;
                if (weapon.Z+forward.Z*mount.Length<extra)
                {
                    double correction=std::asin(Clamp((extra-weapon.Z)/mount.Length,-.96,.96))-
                                      std::asin(Clamp(forward.Z,-1.,1.));
                    gun=Axis(V(forward.Y,-forward.X,0).Unit(),correction*Low/Deg)*gun;
                }
                static const V bottom[]={{11.4,0,-24.95},{17,0,-18},{10.9,0,-26.99},{1,0,-14.62},
                                         {1,0,-21.11},{21.08,0,-20.79},{10.9,0,-26.47},{1,0,-16.88}};
                V toe=bottom[s.Weapon>=0 && s.Weapon<8?s.Weapon:0];
                weapon.Z+=Low*Clamp(2.1-(weapon+gun*toe).Z,0.,10.7);
            }
            if (s.Bash<=0 || s.Bash>=1) return;
            const ShoveSocket& contact=GripStrike(s.Weapon);
            const Q forward=Pitch(Clamp(look,-53.,49.));
            const V current=weapon+gun*contact.At;
            const V wind=pistol?V(-4.37,5.63,-2.47):V(-4.74,5.81,-2.88);
            V shift=wind*Prep+V(-.83,1.34,2.38)*Raise+V(.62,-1.81,-.27)*Rebound+
                V(-6.19,1.76,-1.18)*Check+V(.81,-2.91,-2.83)*Follow+
                V(-4.27,-3.58,-4.71)*Tuck+V(.674,.81,.53)*Settle;
            V out=Lerp(current,eye+forward*contact.End,Hold)+forward*shift;
            const bool heavy=s.Weapon==1 || s.Weapon>=4;
            const V cock=pistol ? V(-6.47,12.13,11.31):V(-7.21,6.83,13.93);
            V turn=cock*Prep+V(4.31,-7.23,-4.37)*Raise+V(-1.87,-2.41,.63)*Rebound+
                V(4.73,2.51,7.24)*Check+V(-2.17,-2.37,5.971)*Follow+
                V(-5.42,heavy?-9.61:-6.31,-12.1)*Tuck+V(1.86,1.97,2.71)*Settle;
            gun=Euler(turn)*Mix(gun,forward*Euler(contact.Angle),Hold);
            weapon=out-gun*contact.At;
        }
        V Support(int key,V socket) const
        {
            // Slide the supporting hand toward the receiver while prone.
            // These clearances stop short of the magazine or belt pouch.
            static const double travel[]={9.5,9.5,2.5,0,0,1.7,7.5,9.5};
            socket.X-=travel[key>=0 && key<8?key:0]*Low*(1-Hold)*(1-.73*Tight);
            return socket;
        }
        void Arm(V& wrist,V& pole,Q& glove,V shoulder,double side,bool armed,double reload,double progress) const
        {
            if (Skid>0)
                pole=Lerp(pole,V(-.41,side*1.32,-1.31),Skid);
            if (Low>0)
            {
                const double push=side<0 ? Left:-Left;
                V kneeling(.07+.07*push,side*(.41-.07*push),-1.72);
                pole=Lerp(pole,kneeling,Low);
                if (!armed)
                {
                    V planted=shoulder+V(39.2+11.31*push,side*4.1,0);
                    planted.Z=5.1+4.4*Smooth(-side*Release);
                    wrist=Lerp(wrist,planted,Low);
                    glove=Mix(glove,Yaw(-side*27)*Pitch(-12),Low);
                }
                else if (side<0 && reload>0)
                {
                    const double pull=Smooth((progress-.22)/.17)*Smooth((.71-progress)/.19);
                    V pouch=shoulder+V(-4,8.1,0);
                    pouch.Z=9.6;
                    wrist=Lerp(wrist,pouch,Low*pull);
                    wrist.Z-=6.7*Pulse(pull)*Low;
                    wrist.Z=Blend(wrist.Z,Clamp(wrist.Z,8.,59.),Low*reload);
                    double turn=Smooth((progress-.117)/.109)*Smooth((.817-progress)/.134);
                    pole=Lerp(pole,V(1,-1.8,-.4),Low*turn);
                    glove=Mix(glove,Yaw(121)*Pitch(-17)*Bank(-33),Low*pull);
                }
            }
            if (Hold>0)
                pole=Lerp(pole,V(-.61,side*1.1,-.82),Hold);
        }
    };
}
