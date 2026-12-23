#include "District.h"
#include "Raid.h"

int32 FCivilWorks::Industrial(const FString& Name,const FPlan& Base)
{
    const bool Fuel=Name==TEXT("Tank") || Name==TEXT("Tower") || Name==TEXT("Van") ||
                    Name==TEXT("Digger") || Name==TEXT("Rescue") || Name==TEXT("Haul");
    const bool Light=Name==TEXT("Reel") || Name==TEXT("Pipes") || Name==TEXT("Skiff");
    auto* Skin=Raid.Equipment(TEXT("Dock"));
    int32 Group=Set.Batch(TEXT("Dock")+Name,Skin,Light?47300:0,true);
    int32 Id=Set.Piece(Set.Place(Group,Base.Pose()),Fuel?EStuff::Fuel:EStuff::Metal,Light?248:813);
    auto& Part=Set.Pieces[Id];
    auto Box=[&](double X,double Y,double Z,double A,double B,double C,float Angle=0)
        {Set.Box(Id,Base.At(X,Y,Z),FVector(A,B,C),Base.Angle+Angle);};
    auto Cylinder=[&](double X,double Y,double Height,double R,double Half,int Sides=8)
    {
        double Core=R*.92388;
        Box(X,Y,Height,Core*.74,Core*.74,Half);
        for(int K=0;K<Sides;++K)
        {
            double A=2.*UE_PI*K/Sides;
            double Edge=R*FMath::Cos(UE_PI/Sides);
            double Distance=Edge*.675;
            Box(X+FMath::Cos(A)*Distance,Y+FMath::Sin(A)*Distance,Height,Edge*.326,R*FMath::Sin(UE_PI/Sides),Half,360.*K/Sides);
        }
    };
    float Radius=172,H=175;
    if(Name==TEXT("Tank"))
    {
        // The circular storage tanks' stairs are actual traversable ramps,
        // tangent to the shell. A series of short chords gives a smooth climb.
        Radius=784; H=1100;
        Part.Health=645;
        Cylinder(0,0,540,680,540,20);
        Box(0,0,1094,300,300,17);
        constexpr int32 Stages=14;
        for(int K=0;K<Stages;++K)
        {
            double Alpha=(K+.5)/Stages;
            double Rad=FMath::Lerp(-1.49,.914,Alpha);
            const double X=753*FMath::Cos(Rad),Y=753*FMath::Sin(Rad);
            const double Half=753*FMath::Tan(2.404*.5/Stages);
            const double Slope=1072./(2*Stages*Half);
            Set.Box(Id,Base.At(X,Y,11.+1072.*Alpha),FVector(Half+4,62,8),Base.Angle+90+FMath::RadiansToDegrees(Rad),Slope);
        }
        Box(743*FMath::Cos(1.069),743*FMath::Sin(1.069),1081,89,116,8,61.25f);
        if(Chance(.47f)) Supply(Base.Child(-289,310,1081),1,true);
    }
    else if(Name==TEXT("Crane"))
    {
        Part.Health=2810;
        Radius=902; H=2270;
        for(int S:{-1,1})
        {
            Box(618*S,0,110,93,642,110);
            for(int Y:{-1,1}) for(int K=0;K<5;++K)
            {
                double Alpha=(K+.5)/5.;
                Box(S*(597-293*Alpha),Y*(466-180*Alpha),220+966*Alpha,115,91,97);
            }
        }
        Box(0,0,1255,457,429,19);
        Box(-158,0,1408,633,428,136);
        Box(-125,-114,1844,327,244,300);
        Box(-475,0,2342,77,118,505);
        Set.Box(Id,Base.At(1785,0,2631),FVector(1557,77,82),Base.Angle,.575);
        Box(3342,0,1620,38,33,78);
    }
    else if(Name==TEXT("Mast"))
    {
        Radius=367; H=7930; Part.Health=1257;
        Box(0,0,14,291,291,14);
        Box(-54,28,149,109,136,126);
        for(int X:{-1,1}) for(int Y:{-1,1})
        {
            Box(232*X,232*Y,1120,19,19,1120);
            Box(134*X,134*Y,4040,25,25,1890);
        }
        Box(0,0,9540,108,108,3720);
    }
    else if(Name==TEXT("Dish"))
    {
        Radius=339; H=874; Part.Health=344;
        Cylinder(0,0,91,222,91);
        Box(-61,0,353,96,98,191);
        Set.Box(Id,Base.At(-21,0,650),{209,325,111},Base.Angle,-1.05);
    }
    else if(Name==TEXT("Radar"))
    {
        Radius=670; H=1530; Part.Health=973;
        Cylinder(0,0,325,372,325);
        Cylinder(0,0,658,569,30);
        Cylinder(0,0,1132,579,260,10);
        Cylinder(0,0,780,457,99,10);
        Cylinder(0,0,1486,441,98,10);
        Cylinder(0,0,1648,295,65);
    }
    else if(Name==TEXT("Tower") || Name==TEXT("Flare"))
    {
        bool Tall=Name==TEXT("Flare");
        Radius=Tall?367:473;
        H=Tall?4370:3011;
        Part.Health=922;
        Box(0,0,16,Tall?290:424,Tall?290:379,16);
        for(int X:{-1,1}) for(int Y:{-1,1})
            Box(235*X,235*Y,Tall?1555:1347,19,19,Tall?1555:1347);
        Box(0,0,H*.5,Tall?68:144,Tall?68:144,H*.5);
        if(!Tall)
        {
            Box(-322,-7,1092,68,68,1092);
            for(int Z:{478,938,1397,1856,2316,2737}) Box(0,0,Z-12,296,297,12);
        }
    }
    else if(Name==TEXT("Pipes"))
    {
        Radius=310; H=163;
        Box(0,0,85,299,116,78);
    }
    else if(Name==TEXT("Reel"))
    {
        Radius=136; H=182;
        Box(0,0,91,75,84,86);
    }
    else if(Name==TEXT("Digger"))
    {
        Radius=305; H=303; Part.Health=414;
        Box(0,0,50,226,155,48);
        Box(-32,0,154,186,131,67);
        Box(64,-85,222,80,55,88);
        Set.Box(Id,Base.At(163,13,257),{90,33,39},Base.Angle,1.08f);
        Set.Box(Id,Base.At(360,13,397),{117,29,25},Base.Angle,.35f);
        Set.Box(Id,Base.At(545,13,284),{75,28,41},Base.Angle,-2.05f);
        Box(613,12,65,108,73,65);
    }
    else if(Name==TEXT("Haul"))
    {
        Radius=544; H=506; Part.Health=526;
        Box(0,0,159,461,215,90);
        for(int X:{-310,281}) Box(X,0,87,107,232,88);
        Box(-85,0,339,378,223,105);
        Box(340,-80,349,115,101,103);
        Box(333,0,482,131,243,18);
    }
    else if(Name==TEXT("Van"))
    {
        Radius=269; H=228; Part.Health=185;
        Box(0,0,68,253,99,52);
        Box(-51,0,180,199,96,62);
        for(int X:{-164,162}) Box(X,0,28,31,96,28);
    }
    else if(Name==TEXT("Rescue"))
    {
        Radius=470; H=353; Part.Health=459;
        Box(0,0,140,568,143,96);
        Box(-60,0,269,471,144,84);
        for(int X:{-359,401}) Box(X,0,54,64,139,54);
    }
    else if(Name==TEXT("Skiff"))
    {
        Radius=226; H=110;
        Part.Type=EStuff::Plank;
        Box(-31,0,57,216,99,46);
        Box(209,0,94,48,45,35);
    }
    Set.CastShade(Base.O,Radius,H);
    return Id;
}
