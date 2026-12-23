#include "Raid.h"
#include "Camera/CameraComponent.h"
#include "../../Art/Street/Street.inl"

void FRaid::VisitPort()
{
    int32 Shot=FMath::Clamp(TestFrame<ShotFrame?0:1+(TestFrame-ShotFrame)/90,0,21);
    bool Gun=true;
    if(Test==TEXT("Hotel"))
    {
        const auto& S=Island.Sites[12];
        const FVector Station[]={
            {7411,-4978,3771},{4281,-4453,161},{2649,-1952,176},{2401,149,167},
            {1301,78,163},{429,304,168},{-398,-49,165},{-305,421,166},
            {594,3349,170},{-441,2467,508},{14,-1689,623},{387,216,618},
            {-657,654,618},{807,-25,979},{1361,-967,1336},{-434,168,1705},
            {861,-1488,2059},{-284,1824,2059},{-1541,-84,174},{-3236,1096,289},
            {-2949,-1107,262},{-5582,5757,2540}};
        const FVector Target[]={
            {-685,0,541},{492,115,769},{1928,152,152},{912,-62,122},
            {17,586,144},{-126,1256,164},{-226,-1251,149},{-175,1520,217},
            {597,2228,196},{385,2470,593},{0,462,618},{806,83,577},
            {-1069,382,577},{187,286,909},{1840,-2510,1074},{-1210,-154,1644},
            {-197,0,2094},{-426,0,1941},{-2906,147,205},{-2360,17,172},
            {-1881,-1320,229},{18,-156,911}};
        auto W=[&](FVector Q){return S.At(Q.X,Q.Y,Q.Z+FSite::HotelSill);};
        Eye=W(Station[Shot]);
        Look=(W(Target[Shot])-Eye).Rotation();
        Gun=Shot!=0 && Shot!=8 && Shot!=18 && Shot!=21;
    }
    else if(Test==TEXT("Alto"))
    {
        const auto& Str=Island.Strait;
        const auto& S=Island.Sites[Str.Site];
        const double L=Str.Length();
        const double V=Str.Hinge();
        const double H=Str.Landing.Z;
        const FVector Station[]={
            {-9100,-9314,6820},{L*.42,16713,8346},{L+12653,7135,3280},{-3571,-251,173},
            {671,121,172},{V-1740,83,170},{V-617,164,164},{V+907,8,165},
            {L-511,-246,177},{V+692,-3987,273-H},{V+1149,2700,224-H},{V-1285,-431,175},
            {-1636,-79,170},{-529,-408,166},{-1360,-1611,480},{-1431,2035,710},{966,2021,1020},
            {2300,552,1104},{1649,-645,1494},{4052,44,1064},{-66,4835,661},{2407,313,173}};
        const FVector Target[]={
            {L*.42,0,81},{L*.57,0,567},{L+2614,0,642},{361,312,124},
            {L,0,181},{V+330,0,255},{V-492,360,104},{L,0,305},
            {L+1204,0,385},{V+534,0,53-H},{V-610,0,36},{V,0,212},
            {1216,-121,457},{901,-688,529},{-1271,-1929,674},{-100,2158,713},{1710,1607,1192},
            {2053,191,1103},{0,0,933},{2327,130,1171},{-333,2387,241},{3114,0,96}};
        auto W=[&](FVector Q)
        {
            return Shot<12?Str.At(Q.X,Q.Y,Q.Z):S.At(Q.X,Q.Y,Q.Z);
        };
        Eye=W(Station[Shot]);
        Look=(W(Target[Shot])-Eye).Rotation();
        Gun=Shot>=3 && Shot!=9 && Shot!=10 && Shot!=19 && Shot!=20;
    }
    else if(Test==TEXT("Alba"))
    {
        const auto& S=Island.Sites[10];
        const FVector Station[]={
            {-6810,8720,7460},{-5492,45,165},{-1717,376,168},{-402,1381,174},
            {-1817,330,162},{-1029,-72,160},{664,-675,159},{-998,1396,576},{1011,521,576},
            {1533,94,576},{-845,-1480,165},{9760,-6149,2131},{17380,4818,2536},
            {-1647,-306,443},{665,-106,497},{2655,-642,501},{2092,127,983},{4190,123,979},
            {6811,643,979},{8461,0,980},{2880,454,1322},{5708,-194,1321}};
        const FVector Target[]={
            {3090,0,310},{1170,-12,172},{1962,931,347},{1345,1853,239},
            {-370,343,186},{-263,767,281},{-307,453,264},{-213,1113,557},{727,721,597},
            {7636,145,820},{4540,-1480,132},{11200,0,929},{11148,-752,527},
            {1556,72,661},{4321,-122,529},{5817,24,564},{4274,-165,1063},{5446,-113,950},
            {8680,-177,981},{6146,382,1211},{6251,213,1471},{6830,128,1279}};
        auto W=[&](FVector Q)
        {
            if(Shot>=13) return S.At(7032+Q.X,Q.Y,Q.Z-S.Center.Z);
            if(Shot>=4 && Shot<=10) return S.At(2300+Q.X,1480+Q.Y,8+Q.Z);
            return S.At(Q.X,Q.Y,Q.Z);
        };
        Eye=W(Station[Shot]);
        Look=(W(Target[Shot])-Eye).Rotation();
        Gun=Shot!=0 && Shot!=11 && Shot!=12;
    }
    else
    {
        const auto& Shop=BWStreet::Shops[Shot%BWStreet::ShopCount];
        for(auto& Group:Field.Groups)
        {
            if(Group.Name!=Shop.Proxy || Group.Instances.Num()==0) continue;
            const auto Sign=Group.Instances[0];
            const FVector Points[]={{867,206,164},{362,-251,164},{-79,-186,169}};
            const FVector Watch[]={{0,5,217},{-183,27,178},{-315,261,123}};
            int Q=FMath::Min(Shot/BWStreet::ShopCount,2);
            Eye=Sign.TransformPosition(Points[Q]);
            Look=(Sign.TransformPosition(Watch[Q])-Eye).Rotation();
            break;
        }
    }
    Hands.Time=Time;
    View->SetFieldOfView(91);
    ShowHands(Gun?0:-1);
}

void FRaid::NightCheck()
{
    int32 Shot=FMath::Clamp(TestFrame<ShotFrame?0:1+(TestFrame-ShotFrame)/90,0,21);
    struct FShot
    {
        EPort Site;
        FVector From;
        FVector To;
        bool Gun;
    };
    constexpr EPort P=EPort::Ferry;
    constexpr EPort T=EPort::Town;
    constexpr EPort Q=EPort::Citadel;
    const FShot Points[]={
        {T,{-6660,34,168},{-992,552,514},true},
        {T,{-662,-8725,5312},{0,0,352},false},
        {T,{-2125,-125,168},{-488,-933,170},true},
        {T,{-1630,-1401,169},{-408,-1532,166},true},
        {P,{-8747,5194,6870},{2000,333,341},false},
        {P,{-5622,98,165},{2103,630,395},true},
        {P,{-1783,548,159},{1713,1469,414},true},
        {P,{1301,1405,172},{2160,2235,289},true},
        {P,{3890,1931,577},{9811,12,561},true},
        {P,{6317,-373,173},{10016,354,529},true},
        {EPort::Arsenal,{15321,4415,8588},{3028,0,217},false},
        {EPort::Arsenal,{-2793,5,170},{4200,351,351},true},
        {EPort::Refinery,{5510,7723,6311},{-1212,187,264},false},
        {EPort::Refinery,{-2689,561,168},{3421,413,1365},true},
        {Q,{-4012,211,167},{-745,1384,362},true},
        {EPort::Airfield,{-11476,33,181},{140,218,292},true},
        {EPort::Lighthouse,{14044,-6419,4422},{1424,-1210,1218},false},
        {EPort::Relay,{-2021,-15,168},{765,-420,611},true},
        {Q,{0,0,4900},{0,0,0},false},
        {P,{15891,0,981},{0,0,0},false},
        {P,{15523,0,1412},{0,0,0},false},
        {P,{22341,0,3021},{0,0,0},false}};
    const auto& Visit=Points[Shot];
    for(auto& S:Island.Sites) if(S.Type==Visit.Site)
    {
        auto W=[&](FVector Q0){return S.At(Q0.X,Q0.Y,Q0.Z);};
        Eye=W(Visit.From);
        Look=(W(Visit.To)-Eye).Rotation();
        if(Shot==18) Look=FRotator(-26,58,0);
        if(Shot==19) Look=FRotator(5,Sky.Sun.Rotation().Yaw-31,0);
        if(Shot==20) Look=Sky.Sun.Rotation();
        if(Shot==21) Look=FRotator(41,36,0);
        break;
    }
    Hands.Time=Time;
    View->SetFieldOfView(Shot==20?9:91);
    ShowHands(Visit.Gun?0:-1);
}
