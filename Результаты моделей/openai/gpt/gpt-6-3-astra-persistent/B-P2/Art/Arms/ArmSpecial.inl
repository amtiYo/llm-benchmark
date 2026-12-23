#pragma once

// Supplemental viewmodel animation for the two airdrop weapons.
// The bolt cycle is in seconds to keep the mechanical sounds and extraction aligned.
// Reload input is linear phase. Empty actions finish before inventory commits at 0.842.
namespace BWArmAnim
{
    inline void RifleLever(const FHandling& H,float Lift,float Pull,float Grip,float Sweep,
                           FTransform& Handle,FTransform& Hand)
    {
        const FVector Knob(-1.211,6.12,-4.307);
        Handle=FTransform(FRotator(0,0,-59.6*Lift),FVector(-H.Stroke*Pull,0,0));
        const FVector Pocket(2.417,-.529,-7.318);
        const FVector Target=Handle.TransformPosition(Knob);
        const FVector Touch=FMath::Lerp(Pocket,Target,Grip)+FVector(-1.28,5.83,-.27)*Sweep;
        const FRotator Angle=FRotator(6.27,-10.318,22.94)*Grip
            +FRotator(-1.77,-11.89,-45.968)*(Grip*Lift)
            +FRotator(1.12,-4.18,-.36)*(Grip*Pull)
            +FRotator(-5.84,-9.6,8.94)*Sweep;
        Hand=Align(Pocket,Touch,Angle);
    }

    inline void CycleRifle(const FArmState& S,const FHandling& H,FVector& P,FRotator& R,
                           FTransform& Handle,FTransform& Hand)
    {
        const float T=S.Shot;
        const float Start=Ease(T,.096f,.321f);
        const float End=Ease(T,.708f,.981f);
        const float Lift=Ease(T,.264f,.382f)-(S.bEmpty ? 0.f : Ease(T,.683f,.787f));
        const float Pull=Ease(T,.361f,.505f)-(S.bEmpty ? 0.f : Ease(T,.547f,.694f));
        const float Reach=Ease(T,.112f,.269f)-(S.bEmpty ? Ease(T,.556f,.853f) : Ease(T,.792f,.953f));
        const float Outside=Arc(T,.122f,.187f,.265f)+(S.bEmpty ? Arc(T,.556f,.676f,.844f) : Arc(T,.791f,.862f,.953f));
        RifleLever(H,Lift,Pull,Reach,Outside,Handle,Hand);

        if(T>=1.f) return;
        const float Toss=Arc(T,.227f,.331f,.413f);
        const float Draw=Ease(T,.348f,.512f)-Ease(T,.538f,.722f);
        const float Bump=Arc(T,.432f,.505f,.596f);
        const float Seat=S.bEmpty ? 0.f : Arc(T,.619f,.689f,.741f);
        const float Close=S.bEmpty ? 0.f : Arc(T,.693f,.786f,.923f);
        const float Show=(Start-End)*(1.f-S.Aim);
        P+=(FVector(37.113,-3.056,-10.252)-H.Hip)*Show
            +FVector(.37,.32,.51)*Toss+FVector(-.45,-1.46,1.14)*Draw
            +FVector(-.832,-.274,-.123)*Bump+FVector(.663,-.287,.127)*Seat
            +FVector(.29,-.247,-.624)*Close;
        R+=(FRotator(4.17,31.12,-12.06)-H.Angles)*Show
            +FRotator(1.92,-.94,-4.88)*Toss+FRotator(2.42,-.49,-3.78)*Draw
            +FRotator(-1.04,-.43,2.77)*Bump+FRotator(.97,-.49,-1.89)*Seat
            +FRotator(-1.83,.77,5.23)*Close;
    }

    inline void DropReload(const FArmState& S,const FHandling& H,FVector& P,FRotator& R,
                           FTransform& Mag,FTransform& Left,FTransform& Handle,FTransform& Right,float& Slide)
    {
        const float T=S.Reload;
        const bool Rifle=S.Weapon==7;
        const float In=Ease(T,.003f,.229f)-Ease(T,.761f,1.f);
        const float Tap=Arc(T,.182f,.229f,.274f);
        const float Tug=Arc(T,.227f,.282f,.389f);
        const float Loose=Ease(T,.236f,.431f)-Ease(T,.502f,.728f);
        const float Deep=Ease(T,.304f,.433f)-Ease(T,.498f,.631f);
        const float Bend=Ease(T,.264f,.396f)-Ease(T,.509f,.698f);
        const float Roll=Arc(T,.392f,.497f,.678f);
        const float Insert=Arc(T,.63f,.73f,.815f);
        const float Click=Arc(T,.805f,.847f,.904f);
        const float Return=Arc(T,.797f,.907f,1.f);
        const float Wrist=Ease(T,.014f,.219f)-Ease(T,.77f,.989f);
        const float Free=Arc(T,.009f,.119f,.222f)+Arc(T,.763f,.879f,.98f);

        const FVector Ready=Rifle ? FVector(31.99,10.94,-4.73) : FVector(26.77,11.02,-4.87);
        const FRotator Angle=Rifle ? FRotator(16.1,-28.92,36.57) : FRotator(11.42,-28.47,45.21);
        P+=(Ready-H.Hip)*In+FVector(.27,-.28,.97)*Tap+FVector(-.484,.41,-.679)*Tug
            +FVector(1.36,-.57,.891)*Loose+FVector(.682,-.513,1.06)*Insert
            +FVector(-.43,.46,.518)*Click+FVector(.08,.14,-.342)*Return;
        R+=(Angle-H.Angles)*In+FRotator(1.17,.23,1.08)*Tap+FRotator(-1.86,.41,-2.36)*Tug
            +FRotator(2.78,-3.47,5.16)*Loose+FRotator(1.973,-.41,2.349)*Insert
            +FRotator(-1.45,.42,-1.625)*Click+FRotator(-.284,.192,-1.94)*Return;

        const float Brace=Arc(T,.321f,.484f,.642f);
        P+=FVector(-.47,.84,-.63)*Brace;
        R+=FRotator(-1.17,1.21,2.04)*Brace;
        const float Clear=Ease(Loose,.258f,.674f);
        const FVector Lift=(Rifle ? FVector(.79,-1.033*Clear,-21.63) : FVector(3.622,-1.15*Clear,-25.83))*Loose
            +(FVector(-7.93,-10.87,-18.48)*Deep+FVector(-3.89,-4.693,-2.156)*Roll)*Clear;
        const FRotator Draw=(Rifle ? FRotator(-6.19,-14.16,-12.49) : FRotator(-11.38,-8.84,-11.63))*Bend
            +FRotator(6.91,-8.44,-13.57)*Roll;
        Mag=Align(H.Magazine,H.Magazine+Lift,Draw*Clear);
        FVector Palm=FMath::Lerp(H.Support,H.Magazine,Wrist)+FVector(-1.07,-5.47,-3.677)*Free;
        FRotator Turn=H.Wrap*Wrist+FRotator(5.39,-14.62,8.16)*Free;
        if(!Rifle)
        {
            // Strike the release behind the shell caddy.
            const float Press=Ease(T,.738f,.831f)-Ease(T,.849f,.956f);
            Palm=FMath::Lerp(Palm,FVector(8.264,-1.441,-7.231),Press);
            Turn+=(FRotator(79,-9.636,7.64)-Turn)*Press;
            Slide=S.bEmpty ? 1.f-Ease(T,.814f,.841f) : 0.f;
        }
        else if(S.bEmpty)
        {
            // From empty, the bolt remained at the rear. Palm the knob forward as the box seats.
            const float Grip=Ease(T,.622f,.719f)-Ease(T,.8f,.841f);
            const float Around=Arc(T,.623f,.678f,.719f)+Arc(T,.799f,.82f,.841f);
            RifleLever(H,1.f-Ease(T,.768f,.803f),1.f-Ease(T,.721f,.773f),Grip,Around,Handle,Right);
        }
        Left=Align(H.Support,Palm,Turn)*Mag;
    }

    inline void DropInspect(const FArmState& S,const FHandling& H,FVector& P,FRotator& R)
    {
        const float T=S.Inspect;
        const bool Rifle=S.Weapon==7;
        const float Near=Ease(T,0.f,.221f)-Ease(T,.426f,.665f);
        const float Far=Ease(T,.445f,.636f)-Ease(T,.8f,1.f);
        const float Travel=Arc(T,.327f,.544f,.754f);
        const float Float=Arc(T,.177f,.338f,.47f)+Arc(T,.603f,.747f,.876f);
        const FVector A=Rifle ? FVector(33.872,11.362,-6.384) : FVector(27.947,11.83,-5.37);
        const FVector B=Rifle ? FVector(30.153,-4.927,-8.551) : FVector(29.37,-3.178,-7.64);
        const FRotator First=Rifle ? FRotator(5.78,-42.119,15.137) : FRotator(4.767,-51.91,12.965);
        const FRotator Second=Rifle ? FRotator(4.73,27.295,-32.983) : FRotator(6.391,32.318,-31.37);
        P+=(A-H.Hip)*Near+(B-H.Hip)*Far+FVector(-.49,-.715,.638)*Float+FVector(2.45,-1.45,-2.37)*Travel;
        R+=(First-H.Angles)*Near+(Second-H.Angles)*Far+FRotator(2.77,-1.21,3.98)*Float
            +FRotator(7.19,-1.37,-5.92)*Travel;
    }

    inline void Special(const FArmState& S,const FHandling& H,FVector& P,FRotator& R,
                        FTransform& Mag,FTransform& Left,FTransform& Handle,FTransform& Right,float& Slide)
    {
        if(S.Reload>0.f && S.Reload<1.f)
            DropReload(S,H,P,R,Mag,Left,Handle,Right,Slide);
        else if(S.Inspect>0.f && S.Inspect<1.f)
        {
            DropInspect(S,H,P,R);
            if(S.Weapon==7 && S.bEmpty) RifleLever(H,1.f,1.f,0.f,0.f,Handle,Right);
            if(S.Weapon==6 && S.bEmpty) Slide=1.f;
        }
        else if(S.Weapon==7)
            CycleRifle(S,H,P,R,Handle,Right);
        else
        {
            const float T=S.Shot;
            if(S.bEmpty) Slide=1.f;
            const float Free=1.f-.786f*S.Aim;
            const float Kick=Arc(T,.017f,.068f,.152f);
            const float Tail=Arc(T,.092f,.159f,.241f);
            P+=FVector(-.66,.08,.173)*(Kick*Free)+FVector(.304,.042,-.116)*(Tail*Free);
            R+=FRotator(1.93,-.083,-.41)*(Kick*Free)+FRotator(-.61,.045,.346)*(Tail*Free);
        }
    }
}
