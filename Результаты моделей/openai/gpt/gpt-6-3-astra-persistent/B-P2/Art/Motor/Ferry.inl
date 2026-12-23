#pragma once
// Vela Bianca. Include after Airbase.inl. +X is the bow, +Y starboard.
// The origin is at sea level below the ramp foot. All pieces share it.
// Foundation marks the fixed structure. The other pieces can be damaged.
namespace BWFerry
{
    static constexpr const TCHAR* Atlas=TEXT("MotFerry");
    static constexpr const TCHAR* Low=TEXT("MotFerryLow");
    static constexpr double QuayZ=280., CarZ=340., PromenadeZ=820., SunZ=1160., RoofZ=1490.;
    static constexpr double Stern=825., Bow=9025., Beam=1920.;
    static constexpr double RampEnd=850., RampHalf=480.;
    inline const FVector Center(4520,0,970);
    inline const FVector HalfSize(4530,1090,1240);
    inline const FVector Span(9060,2180,2480);
    inline const FVector Exhaust[] = {FVector(3359,-497,1842),FVector(3359,497,1842)};
    inline const BWAero::FPiece Pieces[] = {
        {TEXT("MotFerryKeel"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(982.5,0,44),FVector(157.5,882,256),float(0),float(0)},
            {FVector(4240,0,31.5),FVector(3100,940,268.5),float(0),float(0)},
            {FVector(7560,0,43),FVector(220,868,257),float(0),float(0)},
            {FVector(8025,0,59.5),FVector(245,731,240.5),float(0),float(0)}}},
        {TEXT("MotFerryForepeak"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(7965,0,534),FVector(205,743,244),float(0),float(0)},
            {FVector(8335,0,306.5),FVector(165,605,471.5),float(0),float(0)},
            {FVector(8630,0,321.5),FVector(130,440,456.5),float(0),float(0)},
            {FVector(8850,0,358.5),FVector(90,228,419.5),float(0),float(0)}}},
        {TEXT("MotFerryCheekL"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(8070.011865,-714.530652,580),FVector(344.557235,69.5,240),float(16.71427),float(0)},
            {FVector(8545.482873,-480.063627,580),FVector(216.610826,98,240),float(33.800111),float(0)},
            {FVector(8791.957073,-263.226891,580),FVector(148.802722,98,240),float(52.78356),float(0)},
            {FVector(8911.229889,-62.376828,580),FVector(113.276858,98,240),float(68.137638),float(0)}}},
        {TEXT("MotFerryCheekR"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(8070.011865,714.530652,580),FVector(344.557235,69.5,240),float(-16.71427),float(0)},
            {FVector(8545.482873,480.063627,580),FVector(216.610826,98,240),float(-33.800111),float(0)},
            {FVector(8791.957073,263.226891,580),FVector(148.802722,98,240),float(-52.78356),float(0)},
            {FVector(8911.229889,62.376828,580),FVector(113.276858,98,240),float(-68.137638),float(0)}}},
        {TEXT("MotFerryVehicleDeck"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(987.5,0,319.5),FVector(162.5,885,20.5),float(0),float(0)},
            {FVector(4245,0,319.5),FVector(3095,949,20.5),float(0),float(0)},
            {FVector(7445,0,319.5),FVector(105,912,20.5),float(0),float(0)},
            {FVector(7655,0,319.5),FVector(105,875,20.5),float(0),float(0)}}},
        {TEXT("MotFerryRamp"), BWAero::Steel, BWAero::Foundation, 3, {
            {FVector(425,0,294.5),FVector(425,480,15.5),float(0),float(0.070588)},
            {FVector(431.5,-471,362.5),FVector(413.5,9,52),float(0),float(0.071342)},
            {FVector(431.5,471,362.5),FVector(413.5,9,52),float(0),float(0.071342)}}},
        {TEXT("MotFerryGateL"), BWAero::Steel, BWAero::Foundation, 3, {
            {FVector(1012,-816,559),FVector(187,61.5,219),float(0),float(0)},
            {FVector(963,-586,541),FVector(119,79.5,201),float(0),float(0)},
            {FVector(879,-720,408),FVector(45.5,89,69.5),float(0),float(0)}}},
        {TEXT("MotFerryGateR"), BWAero::Steel, BWAero::Foundation, 3, {
            {FVector(1012,816,559),FVector(187,61.5,219),float(0),float(0)},
            {FVector(963,586,541),FVector(119,79.5,201),float(0),float(0)},
            {FVector(879,720,408),FVector(45.5,89,69.5),float(0),float(0)}}},
        {TEXT("MotFerryGarage0L"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(1910,-925,401.5),FVector(770,34,61.5),float(0),float(0)},
            {FVector(1910,-925,730),FVector(770,34,53),float(0),float(0)},
            {FVector(1358,-925,570),FVector(218,34,107),float(0),float(0)},
            {FVector(2503,-925,570),FVector(177,34,107),float(0),float(0)}}},
        {TEXT("MotFerryGarage1L"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(3420,-925,401.5),FVector(740,34,61.5),float(0),float(0)},
            {FVector(3420,-925,730),FVector(740,34,53),float(0),float(0)},
            {FVector(2728,-925,570),FVector(48,34,107),float(0),float(0)},
            {FVector(3727,-925,570),FVector(433,34,107),float(0),float(0)}}},
        {TEXT("MotFerryGarage2L"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(4830,-925,401.5),FVector(670,34,61.5),float(0),float(0)},
            {FVector(4830,-925,730),FVector(670,34,53),float(0),float(0)},
            {FVector(4568,-925,570),FVector(408,34,107),float(0),float(0)},
            {FVector(5462,-925,570),FVector(38,34,107),float(0),float(0)}}},
        {TEXT("MotFerryGarage3L"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(6345,-925,401.5),FVector(845,34,61.5),float(0),float(0)},
            {FVector(6345,-925,730),FVector(845,34,53),float(0),float(0)},
            {FVector(5553,-925,570),FVector(53,34,107),float(0),float(0)},
            {FVector(6937,-925,570),FVector(253,34,107),float(0),float(0)}}},
        {TEXT("MotFerryGarageForeL"), BWAero::Steel, BWAero::Foundation, 1, {
            {FVector(7482.5,-887.5,561.5),FVector(294.894049,36,221.5),float(7.30576),float(0)}}},
        {TEXT("MotFerryGarage0R"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(1910,925,401.5),FVector(770,34,61.5),float(0),float(0)},
            {FVector(1910,925,730),FVector(770,34,53),float(0),float(0)},
            {FVector(1358,925,570),FVector(218,34,107),float(0),float(0)},
            {FVector(2503,925,570),FVector(177,34,107),float(0),float(0)}}},
        {TEXT("MotFerryGarage1R"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(3420,925,401.5),FVector(740,34,61.5),float(0),float(0)},
            {FVector(3420,925,730),FVector(740,34,53),float(0),float(0)},
            {FVector(2728,925,570),FVector(48,34,107),float(0),float(0)},
            {FVector(3727,925,570),FVector(433,34,107),float(0),float(0)}}},
        {TEXT("MotFerryGarage2R"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(4830,925,401.5),FVector(670,34,61.5),float(0),float(0)},
            {FVector(4830,925,730),FVector(670,34,53),float(0),float(0)},
            {FVector(4568,925,570),FVector(408,34,107),float(0),float(0)},
            {FVector(5462,925,570),FVector(38,34,107),float(0),float(0)}}},
        {TEXT("MotFerryGarage3R"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(6345,925,401.5),FVector(845,34,61.5),float(0),float(0)},
            {FVector(6345,925,730),FVector(845,34,53),float(0),float(0)},
            {FVector(5553,925,570),FVector(53,34,107),float(0),float(0)},
            {FVector(6937,925,570),FVector(253,34,107),float(0),float(0)}}},
        {TEXT("MotFerryGarageForeR"), BWAero::Steel, BWAero::Foundation, 1, {
            {FVector(7482.5,887.5,561.5),FVector(294.894049,36,221.5),float(-7.30576),float(0)}}},
        {TEXT("MotFerryPromAft"), BWAero::Steel, BWAero::Foundation, 1, {
            {FVector(1492,0,801),FVector(352,948,19),float(0),float(0)}}},
        {TEXT("MotFerryPromAftNotch"), BWAero::Steel, BWAero::Foundation, 2, {
            {FVector(2107,-200,801),FVector(263,760,19),float(0),float(0)},
            {FVector(2107,880,801),FVector(263,80,19),float(0),float(0)}}},
        {TEXT("MotFerryPromMid"), BWAero::Steel, BWAero::Foundation, 3, {
            {FVector(4495,0,801),FVector(2125,960,19),float(0),float(0)},
            {FVector(2328,680,790.5),FVector(42,106.5,11.5),float(0),float(0.428571)},
            {FVector(6662,-680,790.5),FVector(42,106.5,11.5),float(180),float(0.428571)}}},
        {TEXT("MotFerryPromForeNotch"), BWAero::Steel, BWAero::Foundation, 2, {
            {FVector(6883,191,801),FVector(263,751,19),float(0),float(0)},
            {FVector(6883,-874.5,801),FVector(263,74.5,19),float(0),float(0)}}},
        {TEXT("MotFerryPromFore"), BWAero::Steel, BWAero::Foundation, 3, {
            {FVector(7453,0,801),FVector(307,867,19),float(0),float(0)},
            {FVector(7283,-895,801),FVector(137,28,19),float(0),float(0)},
            {FVector(7283,895,801),FVector(137,28,19),float(0),float(0)}}},
        {TEXT("MotFerryPromBow"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(7950,0,801),FVector(190,762,19),float(0),float(0)},
            {FVector(8300,0,801),FVector(160,640,19),float(0),float(0)},
            {FVector(8590,0,801),FVector(130,469,19),float(0),float(0)},
            {FVector(8832.5,0,801),FVector(112.5,211,19),float(0),float(0)}}},
        {TEXT("MotFerryStepsAft"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(1918,680,550.5),FVector(368,106.5,11.5),float(0),float(0.603261)},
            {FVector(1960,575,628),FVector(410,6,55.5),float(0),float(0.585366)},
            {FVector(1960,785,628),FVector(410,6,55.5),float(0),float(0.585366)},
            {FVector(2210.1,680,472),FVector(159.9,100.5,132),float(0),float(0)}}},
        {TEXT("MotFerryGuardAft"), BWAero::Steel, BWAero::Fittings, 3, {
            {FVector(2107,560,871),FVector(263,6.5,51.5),float(0),float(0)},
            {FVector(2107,800,871),FVector(263,6.5,51.5),float(0),float(0)},
            {FVector(1844,680,871),FVector(6,120,51.5),float(0),float(0)}}},
        {TEXT("MotFerryStepsFore"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(7072,-680,550.5),FVector(368,106.5,11.5),float(180),float(0.603261)},
            {FVector(7030,-785,628),FVector(410,6,55.5),float(180),float(0.585366)},
            {FVector(7030,-575,628),FVector(410,6,55.5),float(180),float(0.585366)},
            {FVector(6779.9,-680,472),FVector(159.9,100.5,132),float(0),float(0)}}},
        {TEXT("MotFerryGuardFore"), BWAero::Steel, BWAero::Fittings, 3, {
            {FVector(6883,-800,871),FVector(263,6.5,51.5),float(180),float(0)},
            {FVector(6883,-560,871),FVector(263,6.5,51.5),float(180),float(0)},
            {FVector(7146,-680,871),FVector(6,120,51.5),float(0),float(0)}}},
        {TEXT("MotFerryStepsSunAft"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(2338,-320,960.5),FVector(248,106.5,11.5),float(0),float(0.612903)},
            {FVector(2380,-425,1038),FVector(290,6,55.5),float(0),float(0.586207)},
            {FVector(2380,-215,1038),FVector(290,6,55.5),float(0),float(0.586207)},
            {FVector(2556.9,-320,913.5),FVector(113.1,100.5,93.5),float(0),float(0)}}},
        {TEXT("MotFerryStepsSunFore"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(7202,330,960.5),FVector(248,106.5,11.5),float(180),float(0.612903)},
            {FVector(7160,225,1038),FVector(290,6,55.5),float(180),float(0.586207)},
            {FVector(7160,435,1038),FVector(290,6,55.5),float(180),float(0.586207)},
            {FVector(6983.1,330,913.5),FVector(113.1,100.5,93.5),float(0),float(0)}}},
        {TEXT("MotFerryFreight0"), BWAero::Equipment, BWAero::Fittings, 2, {
            {FVector(1826,-749,417),FVector(85.5,59.5,77),float(0),float(0)},
            {FVector(2010,-732,417),FVector(85.5,59.5,77),float(0),float(0)}}},
        {TEXT("MotFerryFreight1"), BWAero::Equipment, BWAero::Fittings, 2, {
            {FVector(3098,712,417),FVector(85.5,59.5,77),float(0),float(0)},
            {FVector(3282,729,417),FVector(85.5,59.5,77),float(0),float(0)}}},
        {TEXT("MotFerryFreight2"), BWAero::Equipment, BWAero::Fittings, 2, {
            {FVector(4142,-717,417),FVector(85.5,59.5,77),float(0),float(0)},
            {FVector(4326,-700,417),FVector(85.5,59.5,77),float(0),float(0)}}},
        {TEXT("MotFerryStoresL"), BWAero::Equipment, BWAero::Fittings, 1, {
            {FVector(3110,-821,459),FVector(193.5,57,119),float(0),float(0)}}},
        {TEXT("MotFerryStoresR"), BWAero::Equipment, BWAero::Fittings, 1, {
            {FVector(4630,821,459),FVector(193.5,57,119),float(0),float(0)}}},
        {TEXT("MotFerryTransom"), BWAero::Steel, BWAero::Fittings, 1, {
            {FVector(1156.5,0,876.5),FVector(16.5,941,56.5),float(0),float(0)}}},
        {TEXT("MotFerryRail0L"), BWAero::Steel, BWAero::Fittings, 2, {
            {FVector(1444,-931.082759,873),FVector(286.061206,7,53),float(-1.185261),float(0)},
            {FVector(2190,-937,873),FVector(460,7,53),float(0),float(0)}}},
        {TEXT("MotFerryRail1L"), BWAero::Steel, BWAero::Fittings, 2, {
            {FVector(2669.5,-937,873),FVector(19.5,7,53),float(0),float(0)},
            {FVector(3770.5,-937,873),FVector(929.5,7,53),float(0),float(0)}}},
        {TEXT("MotFerryRail2L"), BWAero::Steel, BWAero::Fittings, 2, {
            {FVector(5655,-937,873),FVector(955,7,53),float(0),float(0)},
            {FVector(6680,-935.273973,873),FVector(70.021277,7,53),float(1.412486),float(0)}}},
        {TEXT("MotFerryRail3L"), BWAero::Steel, BWAero::Fittings, 2, {
            {FVector(7045,-926.273973,873),FVector(295.089665,7,53),float(1.412486),float(0)},
            {FVector(7605,-880,873),FVector(267.854438,7,53),float(8.372111),float(0)}}},
        {TEXT("MotFerryBulwarkL"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(8145,-758,877),FVector(289.665324,16,57),float(18.309849),float(0)},
            {FVector(8600,-546.5,877),FVector(216.610826,16,57),float(33.800111),float(0)},
            {FVector(8870,-307.5,877),FVector(148.802722,16,57),float(52.78356),float(0)},
            {FVector(8992.5,-108,877),FVector(87.276858,16,57),float(68.137638),float(0)}}},
        {TEXT("MotFerryRail0R"), BWAero::Steel, BWAero::Fittings, 2, {
            {FVector(1444,931.082759,873),FVector(286.061206,7,53),float(1.185261),float(0)},
            {FVector(2190,937,873),FVector(460,7,53),float(0),float(0)}}},
        {TEXT("MotFerryRail1R"), BWAero::Steel, BWAero::Fittings, 2, {
            {FVector(2957,937,873),FVector(307,7,53),float(0),float(0)},
            {FVector(4344,937,873),FVector(356,7,53),float(0),float(0)}}},
        {TEXT("MotFerryRail2R"), BWAero::Steel, BWAero::Fittings, 3, {
            {FVector(5517,937,873),FVector(817,7,53),float(0),float(0)},
            {FVector(6548,937,873),FVector(62,7,53),float(0),float(0)},
            {FVector(6680,935.273973,873),FVector(70.021277,7,53),float(-1.412486),float(0)}}},
        {TEXT("MotFerryRail3R"), BWAero::Steel, BWAero::Fittings, 2, {
            {FVector(7045,926.273973,873),FVector(295.089665,7,53),float(-1.412486),float(0)},
            {FVector(7605,880,873),FVector(267.854438,7,53),float(-8.372111),float(0)}}},
        {TEXT("MotFerryBulwarkR"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(8145,758,877),FVector(289.665324,16,57),float(-18.309849),float(0)},
            {FVector(8600,546.5,877),FVector(216.610826,16,57),float(-33.800111),float(0)},
            {FVector(8870,307.5,877),FVector(148.802722,16,57),float(-52.78356),float(0)},
            {FVector(8992.5,108,877),FVector(87.276858,16,57),float(-68.137638),float(0)}}},
        {TEXT("MotFerryBoarding"), BWAero::Steel, BWAero::Ladder, 2, {
            {FVector(2765,-961,401),FVector(41,7,420),float(0),float(0)},
            {FVector(6410,961,401),FVector(41,7,420),float(0),float(0)}}},
        {TEXT("MotFerrySternSeats"), BWAero::Equipment, BWAero::Fittings, 4, {
            {FVector(1427,-425,869),FVector(41.5,114.5,48),float(0),float(0)},
            {FVector(1661,-425,869),FVector(41.5,114.5,48),float(0),float(0)},
            {FVector(1437,319,869),FVector(41.5,114.5,48),float(0),float(0)},
            {FVector(1661,319,869),FVector(41.5,114.5,48),float(0),float(0)}}},
        {TEXT("MotFerrySafety"), BWAero::Equipment, BWAero::Fittings, 2, {
            {FVector(6142,-821,871),FVector(163,58.5,51.5),float(0),float(0)},
            {FVector(2630,821,871),FVector(163,58.5,51.5),float(0),float(0)}}},
        {TEXT("MotFerryRouteBoard"), BWAero::Equipment, BWAero::Fittings, 1, {
            {FVector(2794,368,942),FVector(31.5,153.5,122),float(0),float(0)}}},
        {TEXT("MotFerryRescue"), BWAero::Steel, BWAero::Fittings, 4, {
            {FVector(3627,871,957),FVector(368.5,101.5,83),float(0),float(0)},
            {FVector(3621,881,1061),FVector(225.5,87,59),float(0),float(0)},
            {FVector(3380,821,996),FVector(23,41.5,176),float(0),float(0)},
            {FVector(3905,821,996),FVector(23,41.5,176),float(0),float(0)}}},
        {TEXT("MotFerryLiferaftsL"), BWAero::Equipment, BWAero::Fittings, 1, {
            {FVector(3667,-849,919),FVector(311.5,89.5,98.5),float(0),float(0)}}},
        {TEXT("MotFerryLiferaftsR"), BWAero::Equipment, BWAero::Fittings, 1, {
            {FVector(5320,849,919),FVector(311.5,89.5,98.5),float(0),float(0)}}},
        {TEXT("MotFerryCapstans"), BWAero::Steel, BWAero::Fittings, 2, {
            {FVector(8180,-334,891),FVector(124.5,128.5,71),float(0),float(0)},
            {FVector(8180,334,891),FVector(124.5,128.5,71),float(0),float(0)}}},
        {TEXT("MotFerryBits"), BWAero::Steel, BWAero::Fittings, 4, {
            {FVector(7791,733,863),FVector(58,48,43),float(0),float(0)},
            {FVector(7791,-733,863),FVector(58,48,43),float(0),float(0)},
            {FVector(8611,323,863),FVector(58,48,43),float(0),float(0)},
            {FVector(8611,-323,863),FVector(58,48,43),float(0),float(0)}}},
        {TEXT("MotFerryJackstaff"), BWAero::Steel, BWAero::Fittings, 2, {
            {FVector(8792,0,1028),FVector(21.5,20.5,208),float(0),float(0)},
            {FVector(9009,0,874),FVector(16.5,33.5,54),float(0),float(0)}}},
        {TEXT("MotFerrySun0"), BWAero::Steel, BWAero::Foundation, 2, {
            {FVector(3670,0,1143),FVector(1000,788,17),float(0),float(0)},
            {FVector(2628,-320,1130.5),FVector(42,106.5,11.5),float(0),float(0.428571)}}},
        {TEXT("MotFerrySun1"), BWAero::Steel, BWAero::Foundation, 2, {
            {FVector(5770,0,1143),FVector(1100,788,17),float(0),float(0)},
            {FVector(6912,330,1130.5),FVector(42,106.5,11.5),float(180),float(0.428571)}}},
        {TEXT("MotFerryStanchions"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(2960,-617,974),FVector(18.5,18.5,154),float(0),float(0)},
            {FVector(2960,617,974),FVector(18.5,18.5,154),float(0),float(0)},
            {FVector(6130,-617,974),FVector(18.5,18.5,154),float(0),float(0)},
            {FVector(6130,617,974),FVector(18.5,18.5,154),float(0),float(0)}}},
        {TEXT("MotFerryCabin0L"), BWAero::Steel, BWAero::Wall, 4, {
            {FVector(3755,-526,862),FVector(655,16,42),float(0),float(0)},
            {FVector(3755,-526,1100),FVector(655,16,26),float(0),float(0)},
            {FVector(3142,-526,989),FVector(42,16,85),float(0),float(0)},
            {FVector(4368,-526,989),FVector(42,16,85),float(0),float(0)}}},
        {TEXT("MotFerryWindow0L"), BWAero::Glass, BWAero::Pane, 1, {
            {FVector(3755,-526,989),FVector(571,10.5,85),float(0),float(0)}}},
        {TEXT("MotFerryCabin1L"), BWAero::Steel, BWAero::Wall, 4, {
            {FVector(5310,-526,862),FVector(660,16,42),float(0),float(0)},
            {FVector(5310,-526,1100),FVector(660,16,26),float(0),float(0)},
            {FVector(4692,-526,989),FVector(42,16,85),float(0),float(0)},
            {FVector(5500.5,-526,989),FVector(469.5,16,85),float(0),float(0)}}},
        {TEXT("MotFerryWindow1L"), BWAero::Glass, BWAero::Pane, 1, {
            {FVector(4882.5,-526,989),FVector(148.5,10.5,85),float(0),float(0)}}},
        {TEXT("MotFerryPassageL"), BWAero::Steel, BWAero::Foundation, 3, {
            {FVector(4530,-526,1093),FVector(120,19,33),float(0),float(0)},
            {FVector(4416,-526,940),FVector(8,19.5,120),float(0),float(0)},
            {FVector(4644,-526,940),FVector(8,19.5,120),float(0),float(0)}}},
        {TEXT("MotFerryCabin0R"), BWAero::Steel, BWAero::Wall, 4, {
            {FVector(3755,526,862),FVector(655,16,42),float(0),float(0)},
            {FVector(3755,526,1100),FVector(655,16,26),float(0),float(0)},
            {FVector(3142,526,989),FVector(42,16,85),float(0),float(0)},
            {FVector(4368,526,989),FVector(42,16,85),float(0),float(0)}}},
        {TEXT("MotFerryWindow0R"), BWAero::Glass, BWAero::Pane, 1, {
            {FVector(3755,526,989),FVector(571,10.5,85),float(0),float(0)}}},
        {TEXT("MotFerryCabin1R"), BWAero::Steel, BWAero::Wall, 4, {
            {FVector(5310,526,862),FVector(660,16,42),float(0),float(0)},
            {FVector(5310,526,1100),FVector(660,16,26),float(0),float(0)},
            {FVector(4692,526,989),FVector(42,16,85),float(0),float(0)},
            {FVector(5928,526,989),FVector(42,16,85),float(0),float(0)}}},
        {TEXT("MotFerryWindow1R"), BWAero::Glass, BWAero::Pane, 1, {
            {FVector(5310,526,989),FVector(576,10.5,85),float(0),float(0)}}},
        {TEXT("MotFerryPassageR"), BWAero::Steel, BWAero::Foundation, 3, {
            {FVector(4530,526,1093),FVector(120,19,33),float(0),float(0)},
            {FVector(4416,526,940),FVector(8,19.5,120),float(0),float(0)},
            {FVector(4644,526,940),FVector(8,19.5,120),float(0),float(0)}}},
        {TEXT("MotFerryEntranceAft"), BWAero::Steel, BWAero::Wall, 3, {
            {FVector(3100,0,1094),FVector(18.5,121.5,32),float(0),float(0)},
            {FVector(3100,-314,973),FVector(18,194,153),float(0),float(0)},
            {FVector(3100,314,973),FVector(18,194,153),float(0),float(0)}}},
        {TEXT("MotFerryEntranceFwd"), BWAero::Steel, BWAero::Wall, 3, {
            {FVector(5970,0,1094),FVector(18.5,121.5,32),float(0),float(0)},
            {FVector(5970,-314,973),FVector(18,194,153),float(0),float(0)},
            {FVector(5970,314,973),FVector(18,194,153),float(0),float(0)}}},
        {TEXT("MotFerryBooth0"), BWAero::Equipment, BWAero::Fittings, 2, {
            {FVector(3571,-349,871),FVector(161.5,115.5,51),float(0),float(0)},
            {FVector(3989,-349,871),FVector(161.5,115.5,51),float(0),float(0)}}},
        {TEXT("MotFerryBooth1"), BWAero::Equipment, BWAero::Fittings, 2, {
            {FVector(3571,349,871),FVector(161.5,115.5,51),float(0),float(0)},
            {FVector(3989,349,871),FVector(161.5,115.5,51),float(0),float(0)}}},
        {TEXT("MotFerryBooth2"), BWAero::Equipment, BWAero::Fittings, 2, {
            {FVector(5101,349,871),FVector(161.5,115.5,51),float(0),float(0)},
            {FVector(5519,349,871),FVector(161.5,115.5,51),float(0),float(0)}}},
        {TEXT("MotFerryInformation"), BWAero::Equipment, BWAero::Fittings, 1, {
            {FVector(4505,0,948),FVector(50.5,96.5,128),float(0),float(0)}}},
        {TEXT("MotFerryCafe"), BWAero::Equipment, BWAero::Fittings, 3, {
            {FVector(5282,-238,883),FVector(296,46.5,63),float(0),float(0)},
            {FVector(5256,-473,884),FVector(215.5,33.5,64),float(0),float(0)},
            {FVector(5716,-371,943),FVector(57,121,123),float(0),float(0)}}},
        {TEXT("MotFerrySunRail0L"), BWAero::Steel, BWAero::Fittings, 1, {
            {FVector(3745,-772,1213),FVector(1075,6.5,53),float(0),float(0)}}},
        {TEXT("MotFerrySunRail1L"), BWAero::Steel, BWAero::Fittings, 1, {
            {FVector(5845,-772,1213),FVector(1025,6.5,53),float(0),float(0)}}},
        {TEXT("MotFerrySunRail0R"), BWAero::Steel, BWAero::Fittings, 1, {
            {FVector(3745,772,1213),FVector(1075,6.5,53),float(0),float(0)}}},
        {TEXT("MotFerrySunRail1R"), BWAero::Steel, BWAero::Fittings, 1, {
            {FVector(5845,772,1213),FVector(1025,6.5,53),float(0),float(0)}}},
        {TEXT("MotFerrySunReturn0"), BWAero::Steel, BWAero::Fittings, 2, {
            {FVector(2670,-604,1213),FVector(168,7.5,53),float(90),float(0)},
            {FVector(2670,284,1213),FVector(488,7.5,53),float(90),float(0)}}},
        {TEXT("MotFerrySunReturn1"), BWAero::Steel, BWAero::Fittings, 2, {
            {FVector(6870,-279,1213),FVector(493,7.5,53),float(90),float(0)},
            {FVector(6870,609,1213),FVector(163,7.5,53),float(90),float(0)}}},
        {TEXT("MotFerrySunSeatsL"), BWAero::Equipment, BWAero::Fittings, 2, {
            {FVector(4240,-497,1209),FVector(45.5,148,49),float(0),float(0)},
            {FVector(4471,-497,1209),FVector(45.5,148,49),float(0),float(0)}}},
        {TEXT("MotFerrySunSeatsR"), BWAero::Equipment, BWAero::Fittings, 2, {
            {FVector(4820,497,1209),FVector(45.5,148,49),float(0),float(0)},
            {FVector(5051,497,1209),FVector(45.5,148,49),float(0),float(0)}}},
        {TEXT("MotFerryLockers"), BWAero::Equipment, BWAero::Fittings, 2, {
            {FVector(4944,-689,1231),FVector(212,48,71),float(0),float(0)},
            {FVector(4048,689,1231),FVector(212,48,71),float(0),float(0)}}},
        {TEXT("MotFerryFunnelL"), BWAero::Steel, BWAero::Foundation, 3, {
            {FVector(3470,-497,1329),FVector(297,118,169),float(0),float(0)},
            {FVector(3394,-497,1635),FVector(258,104,137),float(0),float(0)},
            {FVector(3348,-497,1817),FVector(201,91.5,46.5),float(0),float(0)}}},
        {TEXT("MotFerryFunnelR"), BWAero::Steel, BWAero::Foundation, 3, {
            {FVector(3470,497,1329),FVector(297,118,169),float(0),float(0)},
            {FVector(3394,497,1635),FVector(258,104,137),float(0),float(0)},
            {FVector(3348,497,1817),FVector(201,91.5,46.5),float(0),float(0)}}},
        {TEXT("MotFerryWheelhouseRear"), BWAero::Steel, BWAero::Wall, 3, {
            {FVector(5480,-324.5,1307),FVector(16,215.5,147),float(0),float(0)},
            {FVector(5480,324.5,1307),FVector(16,215.5,147),float(0),float(0)},
            {FVector(5480,0,1428),FVector(16,109,26),float(0),float(0)}}},
        {TEXT("MotFerryWheelhouseFront"), BWAero::Steel, BWAero::Foundation, 2, {
            {FVector(6570,0,1206.5),FVector(365,19.5,46.5),float(90),float(0)},
            {FVector(6607,0,1444),FVector(20.5,389,12),float(0),float(0)}}},
        {TEXT("MotFerryGlassFront0"), BWAero::Glass, BWAero::Pane, 1, {
            {FVector(6588.5,-280.875,1344),FVector(91.25,23,91),float(90),float(0)}}},
        {TEXT("MotFerryGlassFront1"), BWAero::Glass, BWAero::Pane, 1, {
            {FVector(6588.5,-93.625,1344),FVector(91.25,23,91),float(90),float(0)}}},
        {TEXT("MotFerryGlassFront2"), BWAero::Glass, BWAero::Pane, 1, {
            {FVector(6588.5,93.625,1344),FVector(91.25,23,91),float(90),float(0)}}},
        {TEXT("MotFerryGlassFront3"), BWAero::Glass, BWAero::Pane, 1, {
            {FVector(6588.5,280.875,1344),FVector(91.25,23,91),float(90),float(0)}}},
        {TEXT("MotFerryWheelhouseL"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(5880,-540,1206.5),FVector(400,19,46.5),float(0),float(0)},
            {FVector(6425,-452.5,1206.5),FVector(169.355396,19.5,46.5),float(31.108809),float(0)},
            {FVector(5889.5,-561,1444),FVector(409.5,19.5,12),float(0),float(0)},
            {FVector(6453,-472.5,1444),FVector(177.61827,19.5,12),float(29.88492),float(0)}}},
        {TEXT("MotFerryGlassAftL"), BWAero::Glass, BWAero::Pane, 1, {
            {FVector(5682.375,-550.5,1344),FVector(200,23,91),float(0),float(0)}}},
        {TEXT("MotFerryGlassForeL"), BWAero::Glass, BWAero::Pane, 1, {
            {FVector(6087.125,-550.5,1344),FVector(200,23,91),float(0),float(0)}}},
        {TEXT("MotFerryGlassCheekL"), BWAero::Glass, BWAero::Pane, 1, {
            {FVector(6439,-462.5,1344),FVector(169.355396,23,91),float(31.108809),float(0)}}},
        {TEXT("MotFerryWheelhouseR"), BWAero::Steel, BWAero::Foundation, 4, {
            {FVector(5880,540,1206.5),FVector(400,19,46.5),float(0),float(0)},
            {FVector(6425,452.5,1206.5),FVector(169.355396,19.5,46.5),float(-31.108809),float(0)},
            {FVector(5889.5,561,1444),FVector(409.5,19.5,12),float(0),float(0)},
            {FVector(6453,472.5,1444),FVector(177.61827,19.5,12),float(-29.88492),float(0)}}},
        {TEXT("MotFerryGlassAftR"), BWAero::Glass, BWAero::Pane, 1, {
            {FVector(5682.375,550.5,1344),FVector(200,23,91),float(0),float(0)}}},
        {TEXT("MotFerryGlassForeR"), BWAero::Glass, BWAero::Pane, 1, {
            {FVector(6087.125,550.5,1344),FVector(200,23,91),float(0),float(0)}}},
        {TEXT("MotFerryGlassCheekR"), BWAero::Glass, BWAero::Pane, 1, {
            {FVector(6439,462.5,1344),FVector(169.355396,23,91),float(-31.108809),float(0)}}},
        {TEXT("MotFerryBridgeRoof"), BWAero::Steel, BWAero::Foundation, 2, {
            {FVector(5888,0,1472),FVector(518,664,18),float(0),float(0)},
            {FVector(6556,0,1472),FVector(150,495,18),float(0),float(0)}}},
        {TEXT("MotFerryHelm"), BWAero::Equipment, BWAero::Fittings, 3, {
            {FVector(6306,0,1232),FVector(80.5,324.5,73),float(0),float(0)},
            {FVector(6112,-106,1228),FVector(41.5,38,68),float(0),float(0)},
            {FVector(6109,181,1228),FVector(43.5,38.5,68),float(0),float(0)}}},
        {TEXT("MotFerryCharts"), BWAero::Equipment, BWAero::Fittings, 2, {
            {FVector(5741,392,1216),FVector(158.5,80.5,56),float(0),float(0)},
            {FVector(5738,-429,1263),FVector(195.5,67,103),float(0),float(0)}}},
        {TEXT("MotFerryRadar"), BWAero::Steel, BWAero::Fittings, 4, {
            {FVector(5907,0,1670),FVector(99.5,93,180.5),float(0),float(0)},
            {FVector(5855,0,1941),FVector(37,36.5,101),float(0),float(0)},
            {FVector(6194,-377,1580),FVector(63.5,67,91.5),float(0),float(0)},
            {FVector(6194,377,1580),FVector(63.5,67,91.5),float(0),float(0)}}},
    };
    enum : int { PieceCount=int(sizeof(Pieces)/sizeof(Pieces[0])) };
    inline const FVector Loot[] = {
        FVector(1414,-672,340),
        FVector(2620,704,340),
        FVector(2655,-642,340),
        FVector(4715,-675,340),
        FVector(7074,634,340),
        FVector(1390,674,820),
        FVector(2092,127,820),
        FVector(2425,-720,820),
        FVector(3460,-101,820),
        FVector(4190,123,820),
        FVector(5175,92,820),
        FVector(6270,-344,820),
        FVector(6811,643,820),
        FVector(7830,-143,820),
        FVector(8461,0,820),
        FVector(2880,454,1160),
        FVector(3742,-114,1160),
        FVector(4705,-253,1160),
        FVector(5111,98,1160),
        FVector(5708,-194,1160),
        FVector(5937,133,1160),
    };
    inline const BWAero::FLadder Ladders[] = {
        {FVector(2765,-1006,-22), FVector(2765,-1006,820), FVector(2765,-866,820), 87.f},
        {FVector(6410,1006,-22), FVector(6410,1006,820), FVector(6410,866,820), 87.f},
    };
    struct FLight { FVector Center; float Radius; const TCHAR* Part; };
    inline const FLight Lights[] = {
        {FVector(1530,0,721),float(768),TEXT("MotFerryPromAft")},
        {FVector(2860,0,721),float(768),TEXT("MotFerryPromMid")},
        {FVector(4080,0,721),float(768),TEXT("MotFerryPromMid")},
        {FVector(5300,0,721),float(768),TEXT("MotFerryPromMid")},
        {FVector(6520,0,721),float(768),TEXT("MotFerryPromMid")},
        {FVector(7430,0,721),float(768),TEXT("MotFerryPromFore")},
        {FVector(3360,0,1070),float(524),TEXT("MotFerrySun0")},
        {FVector(4010,0,1070),float(524),TEXT("MotFerrySun0")},
        {FVector(4990,0,1070),float(524),TEXT("MotFerrySun1")},
        {FVector(5710,0,1070),float(524),TEXT("MotFerrySun1")},
        {FVector(5790,0,1407),float(564),TEXT("MotFerryBridgeRoof")},
        {FVector(6238,0,1406),float(492),TEXT("MotFerryBridgeRoof")},
    };
    struct FLink { const TCHAR* Parent; const TCHAR* Child; };
    inline const FLink Links[] = {
        {TEXT("MotFerryCabin0L"),TEXT("MotFerryWindow0L")},
        {TEXT("MotFerryCabin1L"),TEXT("MotFerryWindow1L")},
        {TEXT("MotFerryCabin0R"),TEXT("MotFerryWindow0R")},
        {TEXT("MotFerryCabin1R"),TEXT("MotFerryWindow1R")},
    };
}
