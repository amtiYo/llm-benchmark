#pragma once
// Motion relative to the transport bench. Times are local to the aircraft,
// so a passenger does not reset a gesture on the first frame of rising.
namespace BWInfantry
{
    static inline double Cue(double t,double period,double start,double reach,double hold,double release)
    {
        const double phase=Fraction((t-start)/period)*period;
        return Smooth(phase/reach)*(1-Smooth((phase-reach-hold)/release));
    }

    struct CabinMotion
    {
        double Aft=1, Search=0, Check=0, Focus=0, Dip=0, Shift=0;
        double Turn=0, Lift=0, Strap=0, Radio=0, Watch=0, Pat=0;
        double Rattle=0, Nudge=0, Rock=0, Unfold=0, Heel=0, Flare=0;
        double Weight=0;
        CabinMotion(const FManState& s,bool guard,int style,double seat,
                    double size,double glance,double signal)
        {
            Weight=guard?1.:seat;
            if (Weight<=0) return;
            const double t=s.Time;
            Aft=style%2?-1.:1.;
            const double offset=s.Seed*1.91247;
            const double cycle=8.212+size*.81+glance*.32;
            const double step=t+.032*std::sin(2.42*t+offset);
            const double drift=step+offset;
            Rock=std::sin(t*1.19+.23*size)+.53*std::cos(2.37*t+.11*glance);
            Rattle=.31*std::cos(8.9*t+size)+.17*std::sin(18.14*t+glance);
            Shift=std::sin(drift*.94)+.29*std::sin(t*2.7+offset*.57);
            Nudge=Window(Fraction(drift/4.91)*4.91,.37,.584,.77)-
                  .53*Window(Fraction(drift/4.91)*4.91,.68,.827,1.08);
            // Stagger the looks along the aisle. Most of the time the
            // passengers are looking across, with quicker checks either way.
            static const double first[]={-.43,1.1,3.8,2.1,4.4,.61,.09,1.41,2.76,-.57};
            static const double back[]={3.61,4.13,-1.13,5.1,-.77,3.77,4.42,5.14,-.27,1.77};
            Search=Cue(step,cycle,first[style],.464+.043*glance,.71+.23*size,.617);
            Check=Cue(step,cycle,back[style],.493,1.11-.23*glance,.587);
            double beat=Fraction((step-back[style]-.514)/cycle)*cycle;
            Dip=Window(beat,0,.196,.411)-.31*Window(beat,.31,.49,.729);
            double f=Fraction((step-first[style]-.974)/cycle)*cycle;
            Lift=Window(f,0,.24,.658);
            // The torso follows the gaze a fraction later.
            Turn=Aft*(Cue(step-.119,cycle,first[style],.517,.71+.23*size,.69)-
                      Cue(step-.119,cycle,back[style],.581,1.11-.23*glance,.632));
            Flare=Window(signal,.04,.57,.99);
            if (guard)
            {
                Radio=style==1?1.:0.;
                Strap=style==0?1.:0.;
                Pat=Cue(drift,4.718,.447,.21,.56,.67);
                Search=Cue(drift,6.73,.63,.36,1.81,.59);
                Check=Cue(drift,6.73,3.9,.45,1.23,.56);
                return;
            }
            switch(style)
            {
            case 0:
                Unfold=Cue(step,cycle,1.97,.54,1.51,.59);
                break;
            case 2:
                Radio=Cue(step,cycle,.21,.71,2.09,.73);
                break;
            case 3:
                Strap=Cue(step,cycle,-1.31,.53,1.74,.71);
                break;
            case 4:
                Watch=Cue(step,cycle,.48,.69,1.83,.77);
                break;
            case 6:
                Strap=Cue(step,cycle,1.56,.54,1.34,.66);
                break;
            case 7:
                Focus=1.-.91*Search-.68*Check;
                break;
            case 8:
                Unfold=Cue(step,cycle,1.91,.61,2.07,.69);
                break;
            case 9:
                Strap=Cue(step,cycle,-.77,.68,1.41,.63);
                break;
            default:break;
            }
            Focus+=Strap;
            Turn*=1.-.89*Radio-.87*Watch-.67*Strap;
            Pat=Cue(drift,4.831,.981,.29,.26,.47);
            if (style==4) Pat=Cue(step,cycle,1.63,.19,.076,.31);
            if (style==1 || style==7 || style==9)
            {
                double d=Fraction((step+.37*style)/5.17)*5.17;
                Heel=Window(d,.4,.58,.84)+.71*Window(d,.87,1.02,1.23)+.59*Window(d,1.29,1.45,1.64);
            }
        }
        void Foot(V& toe,Q& boot,double side,double size,double lean) const
        {
            double tap=side==Aft?Heel:0.;
            double heading=side*(11+7*lean)+size*4;
            Q ground=Yaw(heading);
            Q raised=Pitch(-8.23*tap);
            V pivot(18.2,0,-9.6);
            toe=toe+ground*(pivot-raised*pivot);
            boot=ground*raised;
        }
        void Passenger(Q& chest,Q& head,double size,double glance,double breath,
                       double scan,double lean,double rising,int style) const
        {
            double turn=4.3*glance+2.7*scan+6.17*Turn+.47*Rock;
            double nod=6.9*Dip+1.6*Nudge;
            double hunch=-7.17-15.31*lean+.91*breath-1.09*Rock+1.14*Shift-3.1*Focus-
                4.7*Watch+.67*Rattle+4.41*Lift+2.47*Radio;
            double tilt=.97*Rock+1.7*size+.55*Shift-1.1*Turn+.37*Rattle;
            Q seated=Yaw(turn)*Pitch(hunch)*Bank(tilt);
            double bearing=10.4*glance+12.6*scan+3.1*Shift;
            bearing=Blend(bearing,Aft*(43.4+4.1*size),Search);
            bearing=Blend(bearing,-Aft*((style==8?51.1:42.)-5.*glance),Check);
            bearing=Blend(bearing,-5.27+4.6*Shift,Radio);
            bearing=Blend(bearing,-12.1+3.7*breath,Watch);
            bearing=Blend(bearing,style==3?-8.1:8.1,Strap);
            double level=-4.31-5.31*lean+2.2*breath+1.61*Shift-1.43*Rock;
            level=Blend(level,2.31+1.31*size,Search);
            level=Blend(level,7.36+1.11*glance,Check);
            level-=16.8*Focus+32*Watch+nod+2.11*Radio;
            Q attention=Yaw(bearing)*Pitch(level-.47*Rattle)*Bank(
                2.71*size+4.81*Radio+1.6*Rock+1.14*Shift-2.37*Turn);
            chest=Mix(chest,seated,Weight)*Pitch(-14*rising);
            head=Mix(head,attention,Weight)*Pitch(-7*rising);
        }
        void Crew(Q& chest,Q& head,double size,double glance,double breath,
                  double scan,double signal,double signalSide) const
        {
            const double side=signalSide;
            chest=Yaw(glance*5+2*scan+side*(31*signal+3.71*Search-2.78*Check))*
                Pitch(-4.3+.67*breath+1.17*Shift-4.1*Flare)*
                Bank(2.7*size+Rock+side*(3*signal+2.4*Flare));
            double look=side*((Radio?8.:16.)+(Radio?11.:22.)*Search-14*Check+21*Flare);
            head=Yaw(look+scan*(Radio?4:9))*Pitch(-4.7+3.1*glance+2.1*breath-
                6.4*Dip-2.21*Nudge-6.1*Flare+2.3*Pat)*Bank(2.4*size+3.2*Radio+Rock+.93*Shift);
        }
        void Shoulders(V* p,double lean,double breath,bool guard,double signalSide) const
        {
            for(int i=0;i<2;++i)
            {
                double side=i?1:-1;
                double pull=Strap*(side==(guard?-1.:Aft)?1.:.147);
                double lift=(i?Radio:0.)+Watch*.67;
                double cue=guard && side==signalSide?Flare:0.;
                p[i]=p[i]+V(1.37*lift+.63*lean+.31*Rock+.26*Nudge+1.3*cue,
                    -side*(.83*lift+.53*pull+.37*breath+.43*lean),
                    1.94*lift+.54*breath+1.18*pull*Pat+1.77*cue+side*(.37*Rock+.23*Shift))*Weight;
            }
        }
        void Arm(V& lap,V& elbow,Q& rest,int i,int style,bool guard,V knee,V hips,V waist,V neck,
                 Q torso,Q skull,V watch,double size,double breath) const
        {
            double side=i?1.:-1.;
            double accent=side==Aft?Pat:.26*Pat;
            V brace=knee+V(-8.27+side*size*1.56,-side*1.64,12.76);
            Q palm=Yaw(-side*(style==7?23.:11.))*Pitch(-8.54-3.7*accent)*Bank(-side*9);
            V natural(-.63,side*.33,-1.);
            if (guard)
            {
                lap=hips+V(14.4+3.1*size+1.63*Shift,side*(23.1+.71*Rock),1.3+1.8*breath);
                rest=Hand(V(.23+.11*Shift,-side*.21,-1),V(.31,side,0));
                elbow=V(-.83,side*.43,-.41);
            }
            else if (style==1 || style==7 || style==2 || style==3 || style==6)
            {
                lap=brace+V(1.71*accent,.33*side*Shift,.59*accent);
                rest=palm;
                elbow=natural;
            }
            else if (style==5)
            {
                // Folded forearms. Anchor the lower wrist under the upper
                // elbow and roll the upper hand onto its opposite sleeve.
                lap=waist+torso*V(28.4+side*1.33,-side*(11.72+.67*Pat),23.17+side*4.68+.46*Shift+Pat);
                rest=Hand(torso*V(-.93,-side,.19*side+.14*Pat),torso*V(1,0,.51));
                elbow=torso*V(-.39,side*.51,-1);
            }
            else
            {
                lap=hips+V(33.7+side*2+size,side*(10.3+size*1.31),10.57+side*1.7);
                rest=Yaw(-side*(46+size*7))*Pitch(-18)*Bank(-side*18);
                elbow=V(-.64,side*.48,-1);
                if (style==8 && i)
                {
                    lap=hips+V(37.1+.71*breath,5.1+.81*Shift,14.7+1.21*Pat);
                    rest=Yaw(-74+3.1*Shift)*Pitch(-16.-4.7*Pat)*Bank(-21);
                }
                if (style==9 && i) { lap=brace; rest=palm; elbow=natural; }
                if (Unfold>0)
                {
                    // Unlace the hands before planting the palms.
                    lap=Lerp(lap,brace,Unfold)+V(1.91,side*1.8,i?6.31:1.9)*Pulse(Unfold);
                    elbow=Lerp(elbow,natural,Unfold);
                    rest=Mix(rest,palm,Unfold);
                }
                if (Watch>0)
                {
                    V check=i ? watch+V(-1.43,15.77,5.7-1.27*Pat):
                        waist+torso*V(33.7,-1.77,22.17+.54*breath+.61*Shift);
                    Q point=i ? Hand(V(.12,-1,-.12-.07*Pat),V(.27,0,1)):
                        Yaw(56)*Pitch(12)*Bank(21+3.27*Shift);
                    lap=Lerp(lap,check,Watch)+V(4.21,side*2.61,i?6.41:1.7)*Pulse(Watch);
                    rest=Mix(rest,point,Watch);
                    elbow=Lerp(elbow,i?V(-.74,.51,-1):V(-.49,-.47,-1),Watch);
                }
            }
            if (Strap>0 && side==(guard?-1.:Aft))
            {
                // Pull down on the shoulder strap and settle the carrier.
                V grab=waist+torso*V(22.7+1.17*Pat,side*14,31+.51*breath-3.11*Pat);
                Q reach=Hand(torso*V(-.43,-side*.13,.82),torso*V(1,0,0));
                lap=Lerp(lap,grab,Strap)+V(5.41,side*3.23,1.97)*Pulse(Strap);
                rest=Mix(rest,reach,Strap);
                elbow=Lerp(elbow,torso*V(-.53,side*.43,-1),Strap);
            }
            if (i && Radio>0)
            {
                // Sweep past the vest, thumb first, to the ear cup.
                V cup=neck+skull*V(13.71+.51*Pat,19.1,7.6+.47*Pat);
                Q touch=Hand(skull*V(-.94,-.32,.37),skull*V(0,1,.1));
                Q rising=Hand(V(.17,-.37,1),V(1,.51,0));
                double arc=Pulse(Radio);
                lap=Lerp(lap,cup,Radio)+V(7.7,3.11,4.17)*arc;
                elbow=Lerp(elbow,torso*V(.93,.46,-1.31),Radio);
                rest=Mix(Mix(rest,rising,Radio),Mix(rising,touch,Radio),Radio);
            }
            // Neighbouring elbows in the paired 65 cm seats stay tucked
            // against the hip. The aisle side has room to move freely.
            if (!guard && style<8 && side==(style%4<2?-Aft:Aft))
                elbow.Y-=side*(style==1 || style==3?.155:.103)*(1.-Radio);
        }
    };
}
