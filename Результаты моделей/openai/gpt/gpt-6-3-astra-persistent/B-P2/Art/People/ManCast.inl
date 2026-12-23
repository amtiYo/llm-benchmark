#pragma once
// Third-person throw. The presentation, draw, release and recovery use the
// same normalized times as GearPose. All distances are in local centimetres.
namespace BWInfantry
{
    struct CastMotion
    {
        double Live=0, Draw=0, Sling=0, Turn=0, Drive=0, Tuck=0, Flick=0, Finish=0;
        double Wind=0, Low=0, Ease=0, ThrowPitch=0;
        double Under=0, Clear=0;

        CastMotion(const FManState& s,bool active,double stance)
        {
            const double t=s.Throw;
            if (!active || !(t>0 && t<1)) return;
            Live=Smooth(t/.215)*(1-Smooth((t-.746)/.238));
            // Throw type can change at the hold point. Both arcs are
            // identical until the operator commits to an over/underhand cast.
            Draw=Smooth((t-.289)/.188);
            Under=s.ShortThrow?Smooth((t-.34)/.127):0.;
            Clear=Window(t,.026,.117,.235);
            Sling=Smooth((t-.482)/.206);
            Turn=Smooth((t-.423)/.223);
            Finish=Smooth((t-.623)/.194);
            Wind=Draw*(1-Turn);
            Drive=Window(t,.459,.637,.829);
            Ease=Window(t,.644,.749,.941);
            Tuck=Window(t,.137,.249,.343);
            Flick=Window(t,.62,.686,.792);
            Low=stance;
            ThrowPitch=Clamp(s.Pitch,-45.+9.*Under,64.-11.*Under);
        }
        void Pelvis(V& hips,Q& pelvis) const
        {
            const double scale=(1-.84*Low)*(1.-.16*Under);
            hips=hips+V(3.21*Drive-2.67*Wind,.82*Wind-1.08*Drive,
                -(1.9+2.8*Under)*Wind-2.36*Ease)*scale;
            pelvis=Yaw((6.3*Wind-9.6*Drive-5.3*Ease)*scale)*pelvis;
        }
        void Body(Q& torso,Q& skull) const
        {
            const double rise=7.8-14.5*Under;
            const double force=Drive+.79*Ease;
            const double weight=(1-.63*Low)*(1.-.21*Under);
            torso=Yaw((17.8*Wind-24.8*force-2.1*Live)*weight)*torso*
                Pitch((rise*Wind-7.9*force-2.9*Tuck)*(1-.83*Low))*
                Bank((1.-2.*Under)*(4.4*Wind+5.9*Drive-2.1*Ease)*weight);
            skull=Yaw(-2.87*Tuck+2.67*Wind)*skull*
                Pitch(-6.34*Tuck+3.36*Drive-2.1*Ease)*Bank(-3.13*Wind+1.86*Drive);
        }
        void Shoulders(V* p) const
        {
            const double up=1.-.67*Under;
            p[1]=p[1]+V(6.72*Drive-1.32*Wind,2.4*Wind+1.9*Drive,
                up*(4.3*Wind+5.9*Drive)+1.4*Tuck);
            p[0]=p[0]+V(1.9*Wind-2.18*Drive,-2.61*Live,-1.7*Wind+1.42*Drive);
        }
        void Carry(Q& gun,V& weapon,V shoulder,V support,int type) const
        {
            // Support the forestock in the left hand, freeing the right.
            // When lying flat lay the stock and mag beside the left arm.
            const bool pistol=type==3;
            Q hang=Yaw((pistol?-33.:-67.)-7*Wind+4.1*Drive)*
                   Pitch((pistol?-41.:-33.)+4*Wind-3.1*Drive)*Bank(pistol?-46.:-17.);
            V rest=shoulder+V(pistol?30.:35.,-5.1-9.41*Drive+2.4*Wind,-26.4+5.1*Wind-6.7*Drive);
            if (type==4) rest.Z-=12.8; // long tube extends well behind the grip
            V flat=shoulder+V(pistol?37.:34.,pistol?-16.:-35.,0.);
            flat.Z=17.1+1.9*Wind;
            Q ground=Yaw(-24.-4.7*Draw)*Pitch(1.8)*Bank(-72.);
            Q rotation=Mix(hang,ground,Low);
            V anchor=Lerp(rest,flat,Low);
            V held=anchor-rotation*support;
            gun=Mix(gun,rotation,Live);
            weapon=Lerp(weapon,held,Live)+V(0.,0.,Low*5.7*Pulse(Live));
        }
        void Arm(V& wrist,V& pole,Q& glove,V shoulder,bool left,bool armed,double t) const
        {
            if (left)
            {
                if (!armed)
                {
                    V point=V(26.+19.3*Wind-6.1*Tuck,-4.41+8.*Tuck,-13.7+9.1*Wind);
                    point.Z=Blend(point.Z,8.-shoulder.Z,Low);
                    wrist=Lerp(wrist,shoulder+point,Live);
                    glove=Mix(glove,Yaw(14.7)*Pitch(-17.)*Bank(49.),Live);
                }
                V brace=Lerp(V(-.37,-1.17,-1.31),V(.31,-.86,-1.44),Low);
                pole=Lerp(pole,brace,Live);
                return;
            }
            V present(39.8+6.1*Low-2.1*Tuck,2.1+5.9*Low-6.2*Tuck,12.41+1.32*Tuck);
            V chamber,end,follow,pull;
            const double arc=Pulse(Sling);
            const double power=1.-.67*Low;
            const double angle=ThrowPitch*power;
            if (Under>0)
            {
                chamber=Lerp(Lerp(V(-18.2,17.4,26.8),V(-4.7,30.1,21.3),Low),
                    Lerp(V(-31.,9.2,-37.4),V(8.,39.4,-5.7),Low),Under);
                end=Pitch(.53*angle)*V(51.7,-3.9,-12.1+9.2*Low);
                follow=V(42.4,-6.8,-7.2);
                pull=V(4.1,8.2,-17.4+11.8*Low)*arc;
            }
            else
            {
                chamber=Lerp(V(-18.2,17.4,26.8),V(-4.7,30.1,21.3),Low);
                end=Pitch(.59*angle)*V(54.7,-4.1,7.23);
                follow=V(32.4,-12.,-8.6);
                pull=V(6.32,5.4,24.3-5.6*Low)*arc;
            }
            V reach=Lerp(present,chamber,Draw)+V(1.3,15.+4.*Under,8.3-17.5*Under)*Pulse(Draw);
            reach=Lerp(reach,end,Sling)+pull;
            reach=Lerp(reach,follow,Finish);
            V target=shoulder+reach;
            target.Z=Blend(target.Z,Clamp(target.Z,13.,96.),Low);
            wrist=Lerp(wrist,target,Live)+V(6.2,15.3+6.7*Low,4.7)*Clear;
            V elbow=Lerp(V(-1.38,1.37,-.51),V(-1.74,.44,.61),Under);
            elbow=Lerp(V(-.67,.81,-1.36),elbow,Draw);
            elbow=Lerp(elbow,V(-.43,1.31,-1.19),Sling);
            pole=Lerp(pole,elbow,Live);
            double bend=Blend(16.+43.*Draw-62.*Sling-23.*Finish,
                -8.-61.*Draw+56.*Sling+21.*Finish,Under);
            double swing=-18.-13.*Tuck+(21.+18.*Under)*Draw-(15.+21.*Under)*Sling-14.*Finish;
            double roll=Blend(7.*Draw-21.*Flick-8.*Finish,49.*Draw+22.*Flick-37.*Finish,Under);
            Q palm=Yaw(swing)*Pitch(bend+.47*angle*Sling-9.61*Flick)*Bank(roll);
            if (!armed)
            {
                // A relaxed hand's back is +Z. The right item grip's back
                // is +Y. Compensate on mesh changes so the hand stays put.
                glove=Mix(glove*Bank(90.),palm,Live);
                if (t<ManDrawTime || t>=ManReturnTime) glove=glove*Bank(-90.);
            }
            else glove=Mix(glove,palm,Live);
        }
    };
}
