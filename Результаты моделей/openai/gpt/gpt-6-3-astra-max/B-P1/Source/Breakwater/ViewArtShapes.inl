// Local coordinates are centimetres. The forward axis points through the sight,
// +Y points to the right, and the eye is the origin in the aim pose.
using V = FVector;
using R = FRotator;
static const V EX(1,0,0), EY(0,1,0), EZ(0,0,1);
static const FColor
    Black = C(0x0e1316), Rubber = C(0x202327), Iron = C(0x34404b,150), 
    Titanium = C(0x77818a,124), Steel = C(0xadb2b0,105), Tarnish = C(0x555853,144),
    Bone = C(0xe4e1ce), Hot = C(0xe65d21), Cyan = C(0x3cded4,0),
    Amber = C(0xff490a,0), Arc = C(0xffdea6,0);

static FColor Shade(FColor Base, double Scale)
{
    auto Ch = [Scale](uint8 U){ return uint8(FMath::Clamp(U*Scale,0.,255.)); };
    return FColor(Ch(Base.R),Ch(Base.G),Ch(Base.B),Base.A);
}

// Bevel every edge of a hard-surface part. Paired faces share a bevel strip.
// A slightly brighter rim reads as the exposed metal on chipped paint.
static void Panel(FGeo& G,V P,V Size,FColor Col,double Chamfer=.18,R Rot=R::ZeroRotator,double Edge=1.16)
{
    const FQuat Q=Rot.Quaternion();
    const V U[] = {Q.GetAxisX(),Q.GetAxisY(),Q.GetAxisZ()};
    V H=Size*.5;
    const double B=FMath::Min(Chamfer,H.GetMin()*.94);
    const V F=H-V(B);
    for(int A=0;A<3;++A)
    {
        const int J=(A+1)%3, K=(A+2)%3;
        for(double S:{-1.,1.})
        {
            V D=P+U[A]*H[A]*S;
            V T=U[J]*F[J]*S,W=U[K]*F[K];
            G.Quad(D-T-W,D+T-W,D+T+W,D-T+W,Col);
            for(double L:{-1.,1.})
            {
                V X=D+U[J]*F[J]*L,Y=P+U[J]*H[J]*L+U[A]*F[A]*S;
                V Z=W*(L*S);
                G.Quad(X-Z,Y-Z,Y+Z,X+Z,Shade(Col,Edge));
            }
        }
    }
    for(double X:{-1.,1.})
    for(double Y:{-1.,1.})
    for(double Z:{-1.,1.})
    {
        const V M=P+Q.RotateVector(V(X,Y,Z)*F);
        const V A=M+U[0]*B*X,D=M+U[1]*B*Y,E=M+U[2]*B*Z;
        if(X*Y*Z>0) G.Tri(A,D,E,Shade(Col,Edge));
        else G.Tri(A,E,D,Shade(Col,Edge));
    }
}

// Turn a cross section around an arbitrary axis, with hollow centre and
// continuous cylindrical normals. Useful for rubber bezels and rolled trim.
static void Bezel(FGeo& G,V A,V B,double Outer,double Inner,FColor Col,int32 Sides=24,
                  double EndScale=1.)
{
    V D=(B-A).GetSafeNormal(),U,W;
    D.FindBestAxisVectors(U,W); W=D^U;
    FColor Bore=Shade(Col,.42), Rim=Shade(Col,1.26);
    double Inv=1./FMath::Max(.001,(B-A).Size());
    int32 Start=G.P.Num();
    for(int32 J=0;J<Sides;++J)
    {
        double T=double(J)*UE_TWO_PI/Sides;
        V N=U*FMath::Cos(T)+W*FMath::Sin(T);
        V NO=(N+D*((1.-EndScale)*Outer*Inv)).GetSafeNormal();
        V NI=-(N+D*((1.-EndScale)*Inner*Inv)).GetSafeNormal();
        V AO=A+N*Outer,BO=B+N*(Outer*EndScale);
        V AI=A+N*Inner,BI=B+N*(Inner*EndScale);
        G.Vert(AO,NO,Col); G.Vert(BO,NO,Col);
        G.Vert(BO,D,Rim); G.Vert(BI,D,Rim);
        G.Vert(BI,NI,Bore); G.Vert(AI,NI,Bore);
        G.Vert(AI,-D,Rim); G.Vert(AO,-D,Rim);
        for(int32 K=0;K<8;K+=2)
        {
            int32 L=Start+J*8+K,M=Start+((J+1)%Sides)*8+K;
            G.I.Append({L,M+1,M,L,L+1,M+1});
        }
    }
}

static void Screw(FGeo& G,V P,V Axis,double Size,FColor Col=Titanium,bool Detailed=true)
{
    G.Tube(P,P+Axis*(.28*Size),Size,Col,8,.86*Size);
    if(Detailed)
        G.Tube(P+Axis*(.281*Size),P+Axis*(.32*Size),Size*.46,Black,6);
}

// Compact stencil alphabet for painted equipment markings. Each set bit
// becomes part of a run of ink on the surface, with no hidden side polygons.
static uint16 Glyph(char Letter)
{
    switch(Letter)
    {
        case 'A': return 075755;
        case 'B': return 065656;
        case 'C': return 074447;
        case 'D': return 065556;
        case 'E': return 074647;
        case 'F': return 074644;
        case 'G': return 074557;
        case 'H': return 055755;
        case 'I': return 072227;
        case 'J': return 071116;
        case 'K': return 055655;
        case 'L': return 044447;
        case 'M': return 057755;
        case 'N': return 057775;
        case 'O': return 075557;
        case 'P': return 075744;
        case 'Q': return 075573;
        case 'R': return 075655;
        case 'S': return 074717;
        case 'T': return 072222;
        case 'U': return 055557;
        case 'V': return 055552;
        case 'W': return 055775;
        case 'X': return 055255;
        case 'Y': return 055722;
        case 'Z': return 071247;
        case '0': return 075557;
        case '1': return 062227;
        case '2': return 071747;
        case '3': return 071717;
        case '4': return 055711;
        case '5': return 074717;
        case '6': return 074757;
        case '7': return 071222;
        case '8': return 075757;
        case '9': return 075717;
        case '-': return 000700;
        case '.': return 000002;
        case '/': return 011244;
        case '+': return 002720;
        default:  return 0;
    }
}

static void Ink(FGeo& G,V Origin,V Right,V Up,double Height,const char* Text,FColor Col)
{
    V Step=Right*Height*.166;
    V Rise=Up*Height*.2;
    for(;*Text;++Text,Origin+=Step*4.)
    {
        uint16 Bits=Glyph(*Text);
        for(int Y=0;Y<5;++Y,Bits>>=3)
        {
            for(int X=0;X<3;)
            {
                if(!(Bits&(4>>X))) {++X;continue;}
                int Start=X;
                while(X<3 && (Bits&(4>>X))) ++X;
                V A=Origin+Step*Start+Rise*Y, B=Origin+Step*X+Rise*Y;
                G.Quad(B,A,A+Rise,B+Rise,Col);
            }
        }
    }
}

static void Stripe(FGeo& G,V Center,V Right,V Up,double Width,double Height,double Skew,FColor Col)
{
    V X=Right*(Width*.5), D=Up*(Height*.5)+Right*(Skew*.5);
    G.Quad(Center+X-D,Center-X-D,Center-X+D,Center+X+D,Col);
}

// Tiny, broken lengths of exposed alloy along heavily handled corners. Kept in
// the same batch as the underlying part to avoid extra materials and decals.
static void Rub(FGeo& G,V A,V B,V In,double Width,int Count,FColor Col=Titanium)
{
    const V Along=(B-A).GetSafeNormal();
    const double Length=(B-A).Size();
    int Seed=G.P.Num()%809;
    auto Noise=[&Seed](){ Seed=(Seed*109+83)%1031; return double(Seed)/1031.; };
    for(int K=0;K<Count;++K)
    {
        double L=Noise()*Noise();
        V Start=A+(B-A)*(.04+.91*Noise())+In*(Width*Noise()*Noise());
        V Step=Along*FMath::Min(Length*.07,Width*(.72+8.*L));
        V Spread=In*((.23+Noise())*Width);
        G.Quad(Start,Start+Step,Start+Step*(.9+.3*Noise())+Spread*.54,
               Start+Step*.12+Spread,Shade(Col,.51+.61*Noise()));
    }
}
