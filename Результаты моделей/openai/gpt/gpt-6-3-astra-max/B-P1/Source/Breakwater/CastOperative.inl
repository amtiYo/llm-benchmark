namespace Detail
{
struct FLivery
{
    Col Cloth, Rig, Helmet, Signal;
};
const FLivery Crew[]={
    {C(0x596062),C(0x303B3D),C(0x363E42,193),C(0xFF6426)},
    {C(0xAB9A76),C(0x695F4E),C(0x947D58,193),C(0xED623E)},
    {C(0x70765B),C(0x434635),C(0x5C5F47,193),C(0xEFAD38)},
    {C(0x45535F),C(0x272F38),C(0x718189,193),C(0x62C2CF)}
};

inline void Parafoil(FGeo& G,const FLivery& L,bool Far)
{
    // Chord, span and camber are independent. Pressure bows the cloth between ribs.
    const int Cells=9;
    const int Steps=Far?1:3;
    const int Rows=Far?2:6;
    auto Skin=[&](int I,int J,bool Top)
    {
        const double T=double(J)/Rows;
        const double U=double(I)/Steps;
        const double W=(2*U/Cells)-1;
        const double X=124-276*T-48*W*W;
        const double Y=W*(445-57*W*W-21*T);
        const double Bulge=FMath::Square(FMath::Sin(U*UE_DOUBLE_PI));
        const double Camber=FMath::Pow(FMath::Max(0.,FMath::Sin((.17+.83*T)*UE_DOUBLE_PI)),.72);
        const double Thickness=Camber*((Top?49.:0.)+(Top?5.:-4.)*Bulge);
        const double Height=666-145*W*W+T*28+Thickness;
        return V(X,Y,Height);
    };
    for(int I=0;I<Cells*Steps;++I)
    {
        const int BandIndex=I/Steps;
        const Col Base=BandIndex==0||BandIndex==8?L.Signal:BandIndex==4?Ivory:Tint(L.Rig,1.36);
        for(int J=0;J<Rows;++J)
        {
            Col Paint=J==Rows-1?Tint(Base,.6):Base;
            if(J==1&&!Far&&BandIndex!=4) Paint=BandIndex%2==1?Tint(L.Signal,.88):L.Rig;
            G.Quad(Skin(I,J,true),Skin(I+1,J,true),Skin(I+1,J+1,true),Skin(I,J+1,true),Paint);
            G.Quad(Skin(I,J,false),Skin(I,J+1,false),Skin(I+1,J+1,false),Skin(I+1,J,false),Tint(Paint,.83));
            if(I==0||I==Cells*Steps-1)
            {
                const int Border=I==0?I:I+1;
                const V A=Skin(Border,J,false),B=Skin(Border,J,true),D=Skin(Border,J+1,true);
                const Col Edge=Tint(L.Signal,.8);
                if(J==Rows-1)
                {
                    if(I==0) G.Tri(A,B,D,Edge);
                    else G.Tri(A,D,B,Edge);
                }
                else Panel(G,A,B,D,Skin(Border,J+1,false),V(0,I==0?-1:1,0),Edge);
            }
        }
        G.Quad(Skin(I,0,false),Skin(I+1,0,false),Skin(I+1,0,true),Skin(I,0,true),Black);
        if(!Far&&I%Steps==0)
            G.Tube(Skin(I,0,false),Skin(I,0,true),2,L.Signal,4);
    }
    for(double S:{-1.,1.})
    {
        const V Riser(0,S*28,207);
        G.Beam(V(-3,S*18,140),Riser,4,3,Rubber);
        for(int I=0;I<=4;++I)
        {
            const int Rib=S<0?I:Cells-I;
            const V Split=FMath::Lerp(Riser,Skin(Rib*Steps,Rows/2,false),.5);
            Band(G,Riser,Split,1.15,Steel,4);
            for(int J:{0,Rows-1})
                Band(G,Split,Skin(Rib*Steps,J,false),.76,Charcoal,3);
        }
    }
}

inline void Leg(FGeo& G,int Part,const FLivery& L,bool Far)
{
    const double S=(Part%2==0)?1.:-1.;
    const Col Cloth=L.Cloth;
    const Col Dark=Tint(Cloth,.74);
    const Col Boot=Tint(L.Rig,.77);
    if(Part<6)
    {
        if(Far)
            G.Tube(V(7,S*13,48),V(0,S*10,95),8,Cloth,6,11.8);
        else
        {
            Upright(G,Cloth,{
                {7,S*13,45,7,7,.6},{7,S*13,50,9,8,.75},
                {6,S*13,54,9.5,8},{4,S*12,56,8,7.7,.64},
                {5,S*12,59,9.9,8.5},{4,S*12,64,10.6,9.3,.83},
                {1,S*11,77,12.4,10.1},{-1,S*10,87,12.8,10.8,.85},
                {0,S*10,96,12.5,10,.64}
            },10,.83);
            Upright(G,L.Rig,{{3,12*S,61,11.2,9.5},{3,12*S,65,11.4,9.7}},10,.79,false);
            if(S<0)
            {
                Block(G,V(3,S*21,74),V(17,7,17),Dark,1.6);
                G.Box(V(3,S*24.4,79),V(15,1.4,4.7),Cloth);
                G.Box(V(3,S*25.2,76),V(4,1.3,8),L.Rig);
            }
            else
            {
                Block(G,V(0,S*21,73),V(10,7,21),Rubber,1.2);
                G.Box(V(-3,S*21,86),V(8,5.6,10),Charcoal,R(24,0,0));
                G.Box(V(0,S*24.7,72),V(8,1,4),L.Rig);
            }
        }
    }
    if(Part<=2||Part>=6)
    {
        if(Far)
        {
            G.Tube(V(0,S*14,10),V(7,S*13,51),6.5,Dark,6,8.8);
            G.Box(V(5,S*14,6),V(27,14,12),Boot);
            return;
        }
        Upright(G,Cloth,{
            {0,S*14,13,6,6,.55},{0,S*14,20,7.8,8,.75},
            {-1,S*14,23,9.2,8.3},{2,S*14,25,7.9,7.2,.64},
            {1,S*14,29,9.4,8.4},{2,S*14,36,9.8,8.9,.88},
            {5,S*13,41,9.6,8.2},{5,S*13,44,8.3,7.3,.72},
            {7,S*13,48,9,7.9},{7,S*13,54,8.4,7.6,.6}
        },9);
        Band(G,V(4,S*13,39),V(5,S*13,43),9.35,L.Rig);
        G.Ball(V(13,S*13,48),V(5.4,8,10.5),Rubber,9,5,R(-11,0,0));
        G.Ball(V(15,S*13,49),V(4.5,6.6,8),L.Helmet,9,5,R(-11,0,0));
        G.Box(V(19.2,S*13,49),V(.9,10,1.4),Dark,R(-11,0,0));
        Upright(G,Boot,{{5,S*14,2,14.4,7.5},{5,S*14,7,14,7.7},
            {1,S*14,11,10.9,7.8},{0,S*14,16,7.8,7.6},{0,S*14,21,8.3,7.6}},10,.61);
        Upright(G,Rubber,{{5,S*14,0,14.3,7.5,.75},{5,S*14,3,14.9,7.8}},10,.5);
        for(double Z:{11.,14.,17.})
            G.Box(V(11-.45*(Z-11),S*14,Z),V(2.6,9,1.4),Tyre,R(22,0,0));
    }
}

inline void Head(FGeo& G,const FLivery& L,bool Far)
{
    Upright(G,Tyre,{{9,1,146,7,8},{11,2,154,8,8},{15,3,159,10,9},
                     {15,3,166,10.9,9.8},{13,3,174,11,10},{12,3,180,9.2,9.3}},Far?6:11);
    Upright(G,L.Helmet,{{11,3,172,13.2,12.3,.72},{11,3,177,13.6,12.7},
        {10,3,181,11.7,11.8},{10,3,184.6,8.5,8.5},{10,3,186,4.5,4.2}},
        Far?7:14,.84);
    if(Far)
    {
        G.Box(V(24,3,170),V(5,20,6),C(0xB67629,75));
        return;
    }
    // Smoked amber wraparound visor, rubber gasket, fabric face cover.
    Upright(G,Black,{{21,3,165,5,9},{20,3,167,7.6,11.1},{20,3,174,7.1,10.9},{19,3,175,5,10}},12,.71);
    Upright(G,C(0xB9752B,51),{{22,3,166.1,5,8.9,.58},{21,3,168,7.1,10.8,.81},
                               {20,3,172.5,7.6,10.5,1.26},{20,3,173.7,6,9,.89}},14,.68);
    G.Ball(V(25.1,3,164),V(2.7,3.8,5.5),Charcoal,8,5,R(-17,0,0));
    G.Box(V(21,3,174.8),V(11,21,1.3),L.Helmet,R(-5,0,0));
    G.Box(V(23,3,178),V(4,7,5.3),Charcoal,R(-19,0,0));
    G.Box(V(24.4,3,179),V(2.2,4,3),Steel,R(-19,0,0));
    G.Box(V(11,3,184.7),V(13,5.6,2.1),Tint(L.Helmet,.69));
    for(double S:{-1.,1.})
    {
        G.Box(V(12,3+S*11,173),V(14,3,3),Rubber,R(8,0,0));
        G.Ball(V(10,3+S*10.4,167),V(6,4.4,7.1),Rubber,9,5,R(-9,0,0));
        G.Ball(V(10,3+S*13,167),V(5.1,2.8,6.2),L.Helmet,8,5,R(-9,0,0));
        G.Box(V(6,3+S*11.8,177),V(6.7,1.9,2.3),L.Signal,R(5,0,0));
    }
    Band(G,V(11,-11,164),V(24,-6,161),.65,Black,5);
    G.Ball(V(24,-5.7,161),V(2.6,1.4,1.3),Rubber,6,4);
    Upright(G,Tint(L.Rig,1.3),{{7,0,143,12,16,.6},{8,0,149,14,14},{9,0,151,12,12,.69},
        {9,1,155,13,12},{11,2,158,10,11,.7}},10);
}
inline void Upper(FGeo& G,const FLivery& L,bool Far,int Slot,int SeatKind=-1)
{
    Upright(G,L.Cloth,{{0,0,83,10,15,.7},{0,0,92,14,19},{0,0,105,12,16},
        {4,0,127,13.5,21},{6,0,142,13,23},{6,0,149,10,15}},Far?7:12,.69);
    Upright(G,L.Rig,{{2,0,107,16.3,18.3,.72},{3,0,112,17.4,19},
        {5,0,139,17.6,20.5},{6,0,145,15.2,16.1}},Far?7:12,.56);
    Upright(G,Tyre,{{0,0,93,15.4,19.5},{0,0,100,15.4,19}},Far?7:12,.6);
    if(!Far)
    {
        // Sling, carriers and well-worn webbing.
        for(double S:{-1.,1.})
        {
            G.Beam(V(22,S*9,135),V(12,S*12,149),6.1,3.8,Tint(L.Rig,1.22));
            G.Beam(V(13,S*12,149),V(-10,S*14,145),6.1,4.7,L.Rig);
            G.Box(V(17,S*12,144),V(3.9,6.8,5),Charcoal,R(-31,0,0));
            G.Box(V(17,S*12,145),V(4.3,7.2,1.2),L.Signal,R(-31,0,0));
            Block(G,V(-2,S*18.7,101),V(14,7.5,15),Tint(L.Rig,.9));
            G.Box(V(-2,S*22.3,104),V(12,1.4,4),L.Rig);
        }
        G.Box(V(14.8,0,97),V(3.1,8.6,5.7),Steel);
        G.Box(V(16.2,0,97),V(.6,5,3),Black);
        for(double Y:{-9.,0.,9.})
        {
            G.Box(V(21.3,Y,122),V(7.5,7.7,19),Rubber,R(-6,0,0));
            G.Box(V(21.5,Y,118),V(8.6,8.3,13),Tint(L.Rig,1.23),R(-6,0,0));
            G.Box(V(25.6,Y,119),V(1.5,8.4,3),L.Rig,R(-6,0,0));
        }
        G.Box(V(22,0,136),V(2.1,15,6),Black);
        G.Box(V(23,0,136),V(.9,9,1.7),Ivory);
        if(SeatKind<0)
        {
            Block(G,V(-15.5,0,125),V(17,33,39),Tint(L.Rig,.85),2.6);
            Block(G,V(-22,0,119),V(11,26,22),L.Rig,1.7);
            for(double Y:{-8.,8.})
                G.Box(V(-26.9,Y,119),V(2.3,3.7,22),Rubber);
            G.Box(V(-24,0,137),V(2.6,15,4.4),L.Signal);
            G.Box(V(-17,-15,133),V(8.1,8.5,22),Rubber);
            G.Tube(V(-17,-16,140),V(-24,-19,166),.88,Black,5,.43);
        }
    }
    else G.Box(V(-15,0,124),V(17,30,38),L.Rig);
    const bool Sidearm=Slot==0;
    const double Reach=Slot==3?3.:0.;
    for(double S:{-1.,1.})
    {
        const V Shoulder(6,S*21.5,141);
        V Elbow=Sidearm?V(24,22*S,120):(S>0?V(13+Reach,32,118):V(31,-16,121));
        V Wrist=Sidearm?V(45,5+S*6,140):(S>0?V(34+Reach,12,135):V(54,4,138));
        V Hand=Sidearm?V(51,5+S*4,144):(S>0?V(36+Reach,9,137):V(59,9,141));
        if(SeatKind>=0)
        {
            Elbow=V(SeatKind==1?29:22,26*S,118);
            if(SeatKind==0) Hand=V(48,3+S*15,141);
            if(SeatKind==1) Hand=S>0?V(57,36,137):V(64,-15,126);
            if(SeatKind==2)
            {
                Hand=V(42,3+S*21,139);
                G.Beam(V(48,3+S*21,122),Hand,3,3,Black);
            }
            Wrist=FMath::Lerp(Elbow,Hand,.81);
        }
        const V Bias=FMath::Lerp(Shoulder,Elbow,.86);
        G.Ball(Shoulder,V(10.3,9,10.8),L.Cloth,Far?6:10,Far?3:6);
        G.Tube(Shoulder,Bias,9.3,L.Cloth,Far?6:10,8.6,false);
        G.Ball(Elbow,V(8,7.5,8),Tint(L.Cloth,.77),Far?6:9,Far?3:5);
        G.Tube(Elbow,Wrist,7.1,L.Cloth,Far?6:10,5.6,false);
        G.Ball(Hand,V(6.7,6.5,6.3),Tyre,Far?6:10,Far?3:6);
        if(!Far)
        {
            const V A=FMath::Lerp(Elbow,Wrist,.78);
            Band(G,A,Wrist,6.4,Rubber);
            Band(G,FMath::Lerp(Shoulder,Elbow,.56),FMath::Lerp(Shoulder,Elbow,.7),9.5,L.Signal);
            Band(G,FMath::Lerp(Shoulder,Elbow,.73),FMath::Lerp(Shoulder,Elbow,.79),9.3,L.Rig);
            G.Ball(Shoulder+V(0,S*5,1),V(8.6,5.2,9.8),L.Helmet,8,5);
            G.Box(Shoulder+V(0,S*10,0),V(8,1.5,5),L.Rig);
            for(int N=0;N<3;++N)
                G.Box(Shoulder+V(-2.2+N*2.2,S*10.8,0),V(1.3,1,3.9),Ivory,R(-23,0,0));
            G.Ball((Wrist+Hand)*.5,V(5.9,6.1,6.5),Rubber,8,5);
            G.Ball(Hand+V(0,S*3.7,1),V(5.3,3.8,4.6),Tint(L.Rig,.76),8,4);
            G.Ball(Hand+V(1.7,-S*2.7,4.1),V(4,2.4,2.3),Tyre,7,4,R(17,0,0));
        }
    }
    Head(G,L,Far);
    if(SeatKind>=0) return;
    if(!Far)
    {
        FGeo Held;
        Salvager(Held,Slot,true);
        G.Append(Held,FTransform(Sidearm?V(55,8,152):V(46+Reach,9,146)));
    }
    else if(Sidearm) G.Box(V(55,8,152),V(26,5,7),Charcoal);
    else
    {
        G.Box(V(40,9,146),V(55,7,9),Tyre);
        G.Box(V(73,9,146),V(18,4,4),Charcoal);
    }
}
}
FGeo Operative(int32 Part,int32 Variant,bool bFar,int32 Slot)
{
    FGeo G;
    const Detail::FLivery& L=Detail::Crew[uint32(Variant)%4];
    if(Part==3) Detail::Parafoil(G,L,bFar);
    else if(Part==0) Detail::Upper(G,L,bFar,FMath::Clamp(Slot,0,3));
    else if(Part>=1&&Part<=7) Detail::Leg(G,Part,L,bFar);
    return G;
}
FGeo Pilot(int32 Kind,int32 Variant)
{
    using namespace Detail;
    const FLivery& L=Crew[uint32(Variant)%4];
    FGeo G,Local;
    Upper(Local,L,false,0,Kind);
    // The open launch has a visible footwell. The other seats are enclosed.
    if(Kind==1)
    {
        for(double S:{-1.,1.})
        {
            const V K(43,S*14,94);
            Local.Tube(V(0,S*10,100),K,11,L.Cloth,9,9.5);
            Local.Ball(K,V(10,9,9.3),Tint(L.Cloth,.82),9,5);
            Local.Ball(K+V(7,0,1),V(5,7,9),L.Helmet,8,5);
            Local.Tube(K,V(46,S*14,49),8.8,L.Cloth,9,7);
            Block(Local,V(52,S*14,42),V(29,15,12),Tyre,2.5);
            Local.Tube(V(46,S*14,42),V(46,S*14,58),8.3,Rubber,8);
        }
    }
    G.Append(Local,FTransform(Eye(Kind)-V(14,3,171)));
    return G;
}
