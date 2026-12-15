static const FColor Hide=C(0x282827), Seam=C(0x111515), Pad=C(0x373a38), Stitch=C(0x87836d);
static const FColor Fatigue=C(0x585747), Webbing=C(0x454738), Buckle=C(0x545e5d,139);

// Loft of elliptical sections for cloth, gloves and organically-shaped joints.
// Ripples travel across the rings at a slant, as on a sleeve bunched at the wrist.
struct FSection
{
    double X,Y,Z,W,H,Tone;
};
static void Loft(FGeo& G,const TArray<FSection>& Sections,FColor Color,int32 Sides,double Crumple=0.)
{
    int32 Start=G.P.Num();
    for(int32 I=0;I<Sections.Num();++I)
    {
        const FSection& A=Sections[I];
        for(int32 J=0;J<Sides;++J)
        {
            double T=J*UE_TWO_PI/Sides;
            double Cr=FMath::Cos(T),Si=FMath::Sin(T);
            double Flare=Crumple*(.52*FMath::Sin(T*6.-A.X*.54)+.35*FMath::Sin(T*9.+A.X*.27));
            double Fold=Crumple*FMath::Sin(T*3.+A.X*.33);
            V P(A.X+Fold,A.Y+Cr*(A.W+Flare),A.Z+Si*(A.H+Flare));
            int32 L=G.Vert(P,V(0,Cr,Si),Shade(Color,A.Tone+.095*Flare),{.05*A.X,double(J)/Sides});
            int32 M=Start+I*Sides+(J+1)%Sides;
            if(I<Sections.Num()-1)
                G.I.Append({L,M+Sides,M,L,L+Sides,M+Sides});
        }
    }
    for(int32 I=0;I<Sections.Num();++I)
    for(int32 J=0;J<Sides;++J)
    {
        int32 O=Start+I*Sides;
        V Along=G.P[O+J+(I+1<Sections.Num()?Sides:0)]-G.P[O+J-(I>0?Sides:0)];
        V Around=G.P[O+(J+1)%Sides]-G.P[O+(J+Sides-1)%Sides];
        G.N[O+J]=(Around^Along).GetSafeNormal();
        G.T[O+J]=FProcMeshTangent(Along.GetSafeNormal(),false);
    }
    int32 Cap=Start+(Sections.Num()-1)*Sides;
    for(int32 J=1;J<Sides-1;++J)
    {
        G.I.Append({Start,Start+J,Start+J+1,Cap,Cap+J+1,Cap+J});
    }
}

static void Sleeve(FGeo& G,bool bWatch)
{
    Loft(G,{
        {-51,0,0,7.6,7.8,.79},{-39,0,0,7.3,7.5,.9},{-31,0,0,6.7,7.2,.9},
        {-26,0,0,6.2,6.6,.89},{-24,0,.4,6.3,6.5,1.03},{-22,0,-.2,5.6,5.9,.8},
        {-21,.2,-.3,6.1,6.1,.96},{-19,-.1,.15,6.5,6.1,1.04},{-17.8,0,.1,5.6,5.5,.69},
        {-16.8,0,0,5.9,5.7,.87},{-15.5,.1,-.15,5.7,5.8,1.},{-14,.2,0,5.1,5.1,.6},
        {-12.9,.12,.1,5.4,5.35,.76},{-11.4,0,.1,5.6,5.4,1.},{-10.4,0,0,4.7,4.8,.75},
        {-9.8,0,0,5.1,4.9,.96},{-9.2,0,0,4.9,4.7,.98},{-8.8,0,0,4.7,4.4,.74},
        {-8.5,0,0,3.8,3.8,.64}
    },Fatigue,20,.5);
    // Protective cuff, stitch ridges and elastic seam.
    Loft(G,{
        {-9.1,0,0,4.5,4.4,.7},{-8.8,0,0,4.8,4.5,1.1},{-8.45,0,0,4.7,4.3,1.1},
        {-8.32,0,0,4.55,4.1,.6},{-7.9,0,0,4.6,4.2,1.},{-6.1,0,0,4.3,4.,1.},
        {-5.6,0,0,4.3,4.,.78},{-5.3,0,0,4.4,4.,1.},{-5.,0,0,4.2,3.8,1.1},
        {-4.9,0,0,3.4,3.1,.8}
    },Webbing,18,.05);
    Loft(G,{
        {-6.1,0,0,3.6,3.,.75},{-5.4,0,0,3.8,3.1,.76},{-3.,0,0,3.8,3.,1.1},
        {-1.9,0,0,3.6,2.95,.79},{-1.6,0,0,3.8,3.,1.2},{-1.,0,0,3.8,2.85,1.1},
        {.1,0,0,3.5,2.6,.96},{.85,0,0,3.5,2.4,.97}
    },Hide,16,.095);
    if(bWatch)
    {
        G.Tube({-8.4,0,0},{-5.45,0,0},4.75,Rubber,24,4.45);
        for(double X:{-8.15,-5.7})
            G.Tube(V(X,0,0),V(X+.11,0,0),4.79-(X+8.25)*.1,Pad,24);
        Panel(G,{-6.8,0,4.2},{4.9,5.,1.15},Black,.42);
        Panel(G,{-6.8,0,4.82},{4.2,4.4,.47},Buckle,.2);
        G.Tube({-6.8,0,4.96},{-6.8,0,5.42},2.12,Rubber,28,2.04);
        G.Tube({-6.8,0,5.42},{-6.8,0,5.45},1.76,C(0x102326,175),28);
        for(int J=0;J<24;++J)
        {
            double T=J*UE_TWO_PI/24;
            V Dir(FMath::Cos(T),FMath::Sin(T),0);
            V Zero(-6.8,0,5.5);
            G.Beam(Zero+Dir*(J%6==0?1.31:1.55),Zero+Dir*1.72,.075,.05,J%6==0?Cyan:Stitch);
        }
        G.Beam({-6.8,0,5.56},{-6.2,1.,5.56},.105,.04,Bone);
        G.Beam({-6.8,0,5.61},{-6.09,-1.23,5.61},.067,.043,Bone);
        G.Tube({-6.8,0.,5.46},{-6.8,0.,5.79},.147,Titanium,10);
        Bezel(G,{-6.8,0.,5.44},{-6.8,0.,5.48},1.86,1.77,Buckle,28);
        G.Tube({-6.8,-2.05,5.03},{-6.8,-2.31,5.03},.31,Buckle,10);
        G.Tube({-6.8,-2.31,5.03},{-6.8,-2.47,5.03},.28,Hot,10);
        Ink(G,{-7.73,-.37,5.471},EY,EX,.45,"BW",Stitch);
        for(double S:{-1.,1.}) Screw(G,V(-6.8+1.9*S,1.91*S,5.06),EZ,.16,Rubber,false);
    }
    else
    {
        Panel(G,{-6.5,0,4.12},{2.5,4.,.48},Black,.21);
        Panel(G,{-6.4,0,4.42},{1.78,3.35,.25},Webbing,.11);
        G.Box({-6.32,1.15,4.56},{1.42,.34,.08},Hot);
    }
}

static void Glove(FGeo& G,double Sign,bool bOpen)
{
    // Sign is + for the right hand, - for the left. The palm faces -Z.
    Loft(G,{
        {-.45,0,0,3.5,2.5,.79},{.1,0,0,3.55,2.68,.92},{.8,0,0,3.61,2.58,1.},
        {2.,-.12*Sign,-.06,3.72,2.36,1.06},{3.55,-.24*Sign,-.12,3.95,2.4,1.03},
        {5.4,-.17*Sign,-.04,4.25,2.32,1.1},{6.7,0,0,4.54,2.22,1.06},
        {7.8,0,-.16,4.4,1.92,.88},{8.5,0,-.28,3.9,1.4,.69},
    },Hide,18,.075);
    G.Ball({4.,0,1.94},{3.6,3.58,.65},Pad,14,6);
    for(double X:{1.65,2.1,2.55})
        G.Beam(V(X,-1.7,2.5),V(X+.25,1.8,2.5),.09,.095,Seam);
    Panel(G,{.2,0,2.53},{2.2,4.65,.63},Seam,.28);
    Panel(G,{.25,0,2.86},{1.5,3.96,.29},Pad,.135);
    for(double Offset : {-1.,-.36,.28})
        Stripe(G,V(.3,Offset,3.015),EY,EX,.39,.85,.36,Hot);
    for(int I=0;I<4;++I)
    {
        double Y=(I-1.48)*(bOpen?2.09:1.9)*Sign;
        double X=I==3?6.96:(I==1?8.21:7.8);
        double Z=I==3?-.26:0.;
        double L=I==1?1.08:(I==3?.83:1.);
        double Rad=I==3?.92:1.07;
        V A(X,Y,Z),B,D,E;
        if(bOpen)
        {
            double Spread=(I==0?-.92:(I==1?-.3:(I==2?.43:1.09)))*Sign;
            B=A+V(3.43*L,Spread,.1-I*.13);
            D=B+V(2.48*L,Spread*.73,-1.21+I*.17);
            E=D+V(1.7*L,Spread*.44,-1.24+I*.11);
        }
        else
        {
            B=A+V(2.65*L,.09*Y,-1.9);
            D=B+V(-.14*L,-.05*Y,-2.8*L);
            E=D+V(-2.01*L,-.085*Y,-.41);
        }
        G.Ball(A+V(-1.1,0,1.53),V(1.74,Rad*1.12,.87),Seam,10,5);
        G.Ball(A+V(-1.23,0,1.9),V(1.53,Rad*.94,.81),Pad,10,5);
        G.Ball(A,V(1.53,Rad,1.49),Hide,10,5);
        G.Tube(A,B,Rad*1.1,Hide,10,Rad,false);
        G.Ball(B,V(Rad*1.1),Hide,10,5);
        G.Tube(B,D,Rad,Pad,10,Rad*.88,false);
        G.Ball(D,V(Rad*.92),Hide,10,5);
        G.Tube(D,E,Rad*.91,Hide,10,Rad*.82,false);
        G.Ball(E,V(Rad*.84),Rubber,10,5);
        for(double F:{.22,.39,.56})
        {
            V Start=A+(B-A)*F;
            G.Tube(Start,Start+(B-A)*.064,Rad*(1.15-.12*F),Seam,10,-1.,false);
        }
        G.Beam(A+V(-2.01,-.32,2.65),A+V(-1.4,-.32,2.71),.075,.041,Stitch);
    }
    V A(2.5,-2.02*Sign,-.77),B(4.,-4.25*Sign,-1.54);
    V D=bOpen?V(6.,-6.4*Sign,-1.83):V(6.7,-4.5*Sign,-3.15);
    V E=bOpen?V(8.06,-7.43*Sign,-2.14):V(8.21,-3.94*Sign,-4.42);
    G.Ball(A,{2.97,2.24,2.03},Hide,14,8);
    // Double-stitched reinforcement over the base of each thumb.
    for(int J=0;J<10;++J)
    {
        double T=J*.149+.15;
        V P=A+V(-2.87*FMath::Cos(T),-1.11*Sign*FMath::Sin(T),1.81*FMath::Sin(T));
        V End=P+V(.17*FMath::Sin(T),-.06*Sign*FMath::Cos(T),.1*FMath::Cos(T));
        G.Tube(P,End,.043,Stitch,5);
    }
    G.Tube(A,B,2.22,Hide,12,1.64,false);
    G.Ball(B,{1.71,1.71,1.75},Pad,12,5);
    G.Tube(B,D,1.62,Hide,12,1.38,false);
    G.Ball(D,{1.42,1.37,1.39},Hide,10,5);
    G.Tube(D,E,1.39,Pad,10,1.16,false);
    G.Ball(E,{1.22,1.16,1.24},Hide,10,5);
}

static void Arm(FGeo& G,V Wrist,V Elbow,double Sign,R HandRotation,bool bOpen=false,FTransform* Dial=nullptr)
{
    FGeo SleeveMesh,Hand;
    Sleeve(SleeveMesh,Sign<0);
    Glove(Hand,Sign,bOpen);
    R SleeveRot=(Wrist-Elbow).Rotation();
    SleeveRot.Roll=(Sign<0 && !bOpen && Wrist.Z<0)?24.:HandRotation.Roll;
    FTransform Mount(SleeveRot,Wrist);
    G.Append(SleeveMesh,Mount);
    if(Dial) *Dial=FTransform(SleeveRot,Mount.TransformPosition({-6.8,0.,5.7}));
    G.Append(Hand,FTransform(HandRotation,Wrist));
}

static void AirArms(FGeo& Dive,FGeo& Hang,double S,FTransform* Dial=nullptr)
{
    Arm(Dive,V(35,28.5*S,-8.5+S*1.35),V(10,29.*S,-26),S,R(9.,-21.*S,-43.*S),true,Dial);
    Arm(Hang,V(34,30.5*S,4.7),V(10,27*S,-21),S,R(17,-5*S,87*S));
    V Grip(41.8,26.8*S,6.);
    V Carabiner(48.,30.*S,22.);
    V LineTop(65,46.*S,119.);
    V Harness(-4,25*S,-37.);
    Hang.Beam(Harness,Grip,4.2,.85,Webbing);
    Hang.Beam(Grip,Carabiner,4.,1.55,C(0xbe4b20));
    for(double O:{-1.,1.}) 
        Hang.Tube(Grip+EY*O*1.71,Carabiner+EY*O*1.71,.32,Hot,7);
    for(double T:{.43,.51,.59,.79,.87})
    {
        V StitchLine=Grip+(Carabiner-Grip)*T-EX*.94;
        Hang.Beam(StitchLine-EY*1.7,StitchLine+EY*1.7,.18,.17,C(0x682f1c));
    }
    Hang.Tube(Grip-V(1.2,0,2.5),Grip+V(2.6,0,6.8),1.73,Rubber,14);
    Hang.Tube(Grip+V(2.6,0,6.8),Grip+V(3.1,0,7.6),1.88,Titanium,14);
    Hang.Tube(Grip-V(1.71,0,3.8),Grip-V(1.2,0,2.5),1.91,Titanium,14);
    Hang.Tube(Grip-V(1.91,0,4.21),Grip-V(1.71,0,3.8),1.33,Rubber,14);
    for(int K=0;K<12;++K)
    {
        V Start=Grip-V(1.2,0,2.5)+V(3.8/12.,0,9.3/12.)*K;
        Hang.Tube(Start,Start+V(.105,0,.255),1.79,Pad,14);
    }
    Hang.Beam(Carabiner,LineTop,4.,.85,Webbing);
    for(double O:{-1.,1.})
    {
        V Base=Carabiner+EY*(O*2.);
        Hang.Tube(Base,LineTop+EY*(O*2.),.25,Bone,7);
        Hang.Tube(Base,LineTop+V(O*51,3*S,0),.21,Webbing,6);
    }
    Bezel(Hang,Carabiner-EX*.7,Carabiner+EX*.7,3.12,2.24,Steel,16);
    Hang.Beam(Carabiner-EY*2.7,Carabiner+EY*2.7,.82,.84,Titanium);
}
