#pragma once
// Original coast aerodrome buildings. All geometry and blockers are already in
// building space, +X is the entrance and Z=0 is the finished slab. Each piece
// takes the building's transform and the Aero equipment sheet.
namespace BWAero
{
    enum EMaterial : int { Concrete, Steel, Glass, Equipment };
    enum ESection : int { Foundation, Wall, Roof, Fittings, Ladder, Deck, Pane };
    struct FBlock
    {
        FVector Center = FVector(0,0,0);
        FVector HalfSize = FVector(0,0,0);
        float Yaw = 0;
        float Rise = 0; // Change in Z per cm along the box's rotated +X.
    };
    struct FPiece
    {
        const TCHAR* Name;
        EMaterial Material;
        ESection Section;
        int NumBoxes;
        FBlock Box[10];
    };
    struct FLadder
    {
        FVector Bottom;
        FVector Top;
        FVector Exit;
        float Radius;
    };
    static inline FBlock Block(double X0,double X1,double Y0,double Y1,double Z0,double Z1)
    {
        return {FVector(.5*(X0+X1),.5*(Y0+Y1),.5*(Z0+Z1)),
                FVector(.5*(X1-X0),.5*(Y1-Y0),.5*(Z1-Z0))};
    }
    static inline FBlock HangarRoof(double X,double Side)
    {
        return {FVector(X,Side*918.,1126.), FVector(918,476,12),90.f,float(-Side/9.)};
    }
    constexpr double HangarDoorHalfWidth=1260., HangarDoorHeight=880.;
    inline const FPiece Hangar[] = {
        {TEXT("AeroHSlab"),Concrete,Foundation,1,{Block(-1418,1418,-1820,1820,-60,0)}},
        {TEXT("AeroHNorthA"),Steel,Wall,1,{Block(-1380,-460,1750,1800,0,1015)}},
        {TEXT("AeroHNorthB"),Steel,Wall,1,{Block(-460,460,1750,1800,0,1015)}},
        {TEXT("AeroHNorthC"),Steel,Wall,1,{Block(460,1380,1750,1800,0,1015)}},
        {TEXT("AeroHSouthA"),Steel,Wall,1,{Block(-1380,-460,-1800,-1750,0,1015)}},
        {TEXT("AeroHSouthB"),Steel,Wall,1,{Block(-460,460,-1800,-1750,0,1015)}},
        {TEXT("AeroHSouthC"),Steel,Wall,1,{Block(460,1380,-1800,-1750,0,1015)}},
        {TEXT("AeroHRearA"),Steel,Wall,1,{Block(-1400,-1360,-1800,-600,0,1085)}},
        {TEXT("AeroHRearB"),Steel,Wall,3,{Block(-1400,-1360,-600,-88,0,1180),
            Block(-1400,-1360,88,600,0,1180),Block(-1400,-1360,-88,88,230,1216)}},
        {TEXT("AeroHRearC"),Steel,Wall,1,{Block(-1400,-1360,600,1800,0,1085)}},
        {TEXT("AeroHFrontA"),Steel,Wall,1,{Block(1350,1405,-1800,-1260,0,1046)}},
        {TEXT("AeroHFrontB"),Steel,Wall,2,{Block(1350,1405,-1260,1260,880,1085),
            Block(1350,1405,-820,820,1085,1180)}},
        {TEXT("AeroHFrontC"),Steel,Wall,1,{Block(1350,1405,1260,1800,0,1046)}},
        {TEXT("AeroHRoofA"),Steel,Roof,2,{HangarRoof(-952,-1),HangarRoof(-952,1)}},
        {TEXT("AeroHRoofB"),Steel,Roof,2,{HangarRoof(0,-1),HangarRoof(0,1)}},
        {TEXT("AeroHRoofC"),Steel,Roof,2,{HangarRoof(952,-1),HangarRoof(952,1)}},
        {TEXT("AeroHCrane"),Steel,Fittings,2,{Block(-204,-36,-1735,1735,837,933),
            Block(-241,4,-916,-682,759,886)}},
        {TEXT("AeroHFreight"),Equipment,Fittings,1,{Block(-1256,-848,-1522,-1190,0,228)}},
        {TEXT("AeroHBench"),Equipment,Fittings,1,{Block(78,690,1385,1635,0,161)}},
        {TEXT("AeroHPower"),Equipment,Fittings,1,{Block(-1192,-900,1197,1443,0,238)}}
    };
    enum : int { HangarCount=int(sizeof(Hangar)/sizeof(Hangar[0])) };
    inline const FVector HangarLoot[]={
        FVector(-1004,-920,0), FVector(-772,1340,0), FVector(-1251,550,0),
        FVector(72,-1411,0), FVector(534,1254,0), FVector(1170,1524,0)
    };
    // A single climb from the ground room to the cab at Z=960.
    // The opening is X [-346,-134], Y [-243,-39]. Climber looks toward -X.
    constexpr double TowerDeckZ=960., TowerRoofZ=1312.;
    inline const FLadder TowerLadder = {
        FVector(-266,-141,0), FVector(-266,-141,TowerDeckZ),
        FVector(-59,-141,TowerDeckZ), 105.f
    };
    inline const FPiece Tower[] = {
        {TEXT("AeroTSlab"),Concrete,Foundation,1,{Block(-422,422,-441,441,-60,0)}},
        {TEXT("AeroTLowerF"),Concrete,Wall,3,{Block(344,380,-400,-92,0,308),
            Block(344,380,92,400,0,308),Block(344,380,-92,92,228,308)}},
        {TEXT("AeroTLowerR"),Concrete,Wall,1,{Block(-380,-344,-400,400,0,308)}},
        {TEXT("AeroTLowerN"),Concrete,Wall,1,{Block(-344,344,364,400,0,308)}},
        {TEXT("AeroTLowerS"),Concrete,Wall,1,{Block(-344,344,-400,-364,0,308)}},
        {TEXT("AeroTMidF"),Concrete,Wall,1,{Block(344,380,-400,400,308,616)}},
        {TEXT("AeroTMidR"),Concrete,Wall,1,{Block(-380,-344,-400,400,308,616)}},
        {TEXT("AeroTMidN"),Concrete,Wall,1,{Block(-344,344,364,400,308,616)}},
        {TEXT("AeroTMidS"),Concrete,Wall,1,{Block(-344,344,-400,-364,308,616)}},
        {TEXT("AeroTUpperF"),Concrete,Wall,1,{Block(344,380,-400,400,616,924)}},
        {TEXT("AeroTUpperR"),Concrete,Wall,1,{Block(-380,-344,-400,400,616,924)}},
        {TEXT("AeroTUpperN"),Concrete,Wall,1,{Block(-344,344,364,400,616,924)}},
        {TEXT("AeroTUpperS"),Concrete,Wall,1,{Block(-344,344,-400,-364,616,924)}},
        {TEXT("AeroTLadder"),Steel,Ladder,1,{Block(-344,-309,-193,-89,0,960)}},
        {TEXT("AeroTPower"),Equipment,Fittings,1,{Block(-272,26,244,337,0,213)}},
        {TEXT("AeroTDeck"),Concrete,Deck,4,{Block(-590,-346,-680,680,924,960),
            Block(-134,590,-680,680,924,960),Block(-346,-134,-680,-243,924,960),
            Block(-346,-134,-39,680,924,960)}},
        {TEXT("AeroTRail"),Steel,Fittings,4,{Block(-590,-577,-680,680,960,1064),
            Block(577,590,-680,680,960,1064),Block(-577,577,-680,-667,960,1064),
            Block(-577,577,667,680,960,1064)}},
        {TEXT("AeroTCabF"),Steel,Wall,1,{Block(404,426,-513,513,960,1044)}},
        {TEXT("AeroTCabR"),Steel,Wall,3,{Block(-426,-404,-513,155,960,1044),
            Block(-426,-404,323,513,960,1044),Block(-426,-404,155,323,1198,1258)}},
        {TEXT("AeroTCabN"),Steel,Wall,1,{Block(-404,404,491,513,960,1044)}},
        {TEXT("AeroTCabS"),Steel,Wall,1,{Block(-404,404,-513,-491,960,1044)}},
        {TEXT("AeroTPaneF"),Glass,Pane,1,{Block(413,457,-530,530,1044,1258)}},
        {TEXT("AeroTPaneR"),Glass,Pane,2,{Block(-457,-413,-530,155,1044,1258),
            Block(-457,-413,323,530,1044,1258)}},
        {TEXT("AeroTPaneN"),Glass,Pane,1,{Block(-451,451,500,544,1044,1258)}},
        {TEXT("AeroTPaneS"),Glass,Pane,1,{Block(-451,451,-544,-500,1044,1258)}},
        {TEXT("AeroTRoof"),Steel,Roof,1,{Block(-499,499,-581,581,1258,1312)}},
        {TEXT("AeroTCrown"),Equipment,Fittings,2,{Block(-297,-112,-164,27,1312,1549),
            Block(71,355,95,314,1312,1420)}},
        {TEXT("AeroTConsole"),Equipment,Fittings,2,{Block(207,392,-303,303,960,1078),
            Block(-194,157,327,464,960,1078)}}
    };
    enum : int { TowerCount=int(sizeof(Tower)/sizeof(Tower[0])) };
    inline const FVector TowerLoot[]={
        FVector(178,-244,0),FVector(-182,126,0),FVector(48,180,TowerDeckZ),
        FVector(-263,206,TowerDeckZ),FVector(516,-232,TowerDeckZ)
    };
}
