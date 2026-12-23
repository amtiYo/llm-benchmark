#include "District.h"
#include "Raid.h"

void FCivilWorks::Wall(const FPlan& B,int32 Section,int32 Style,int32 Kind,bool Ground)
{
    const FString Model=FString::Printf(TEXT("Casa%s%d"),Kind==0?TEXT("Wall"):(Kind==1?TEXT("View"):TEXT("Entry")),Style);
    bool Inner=Style==5;
    float T=Inner?8:13;
    bool Doorway=Kind==2;
    EStuff Material=Style==3?EStuff::Stone:(Style==4?EStuff::Concrete:EStuff::Plaster);
    float HP=Style==3?370.f:(Style==4?439.f:(Inner?99.f:244.f));
    int32 Id=Part(Model,B,Material,HP*(Kind==0?1.14f:.9f),Section,Ground&&!Inner,Inner?31600:0);
    if(Kind==0)
        Set.Box(Id,B.At(0,0,157.5),{T,170,157.5},B.Angle);
    else
    {
        float W=Doorway?66:72;
        for(int Sign:{1,-1})
            Set.Box(Id,B.At(0,Sign*(170+W)*.5,157.5),{T,(170-W)*.5,157.5},B.Angle);
        Set.Box(Id,B.At(0,0,272.5),{T,W,42.5},B.Angle);
        if(!Doorway)
            Set.Box(Id,B.At(0,0,46),{T+2.,W,46},B.Angle);
        else if(Ground)
            Door(B,!Inner);
    }
}

void FCivilWorks::Furnish(const FPlan& P,int32 Section,int32 W,int32 D,int32 Floor,int32 Style)
{
    const float A=D*170.f,B=W*170.f;
    if(Style==4)
    {
        Stock(TEXT("Shelf"),P.Child(A-42,B-109,0,180),Section);
        Stock(TEXT("Desk"),P.Child(A-103,-B+126,0,180),Section);
        if(Chance()) Stock(TEXT("Timber"),P.Child(A-95,B-271,0,Range(-12,12)),Section);
        Stock(TEXT("Cot"),P.Child(-A+71,-B+136),Section);
        if(D==3) Stock(TEXT("Cot"),P.Child(65,-B+87,0,90),Section);
    }
    else if(Floor==0)
    {
        Stock(TEXT("Sink"),P.Child(A-53,B-112,0,180),Section);
        Stock(TEXT("Stove"),P.Child(A-53,B-210,0,180),Section);
        if(W>=4)
            Stock(TEXT("Dine"),P.Child(A-215,B-165,0,Range(-6,6)),Section);
        if(W>=3) Stock(TEXT("Sofa"),P.Child(A-75,-B+148,0,180),Section);
        else Stock(TEXT("Sofa"),P.Child(-A+88,-B+156),Section);
        if(W>=3) Stock(TEXT("Closet"),P.Child(-A+56,-B+121),Section);
        else Stock(TEXT("Closet"),P.Child(-87,B-62,0,-90),Section);
        if(W==3) Stock(TEXT("Desk"),P.Child(-A+108,0),Section);
        if(W>=4 && D==3) Stock(TEXT("Shelf"),P.Child(-A+46,B-310),Section);
    }
    else
    {
        Stock(TEXT("Bed"),P.Child(A-127,B-121,0,180),Section);
        Stock(TEXT("Desk"),P.Child(A-113,-B+118,0,180),Section);
        Stock(TEXT("Closet"),P.Child(-A+68,-B+117),Section);
        if(D==3) Stock(TEXT("Sofa"),P.Child(78,-B+80,0,90),Section);
    }
    if(Floor==0 && Style!=4 && Chance(.38)) Stock(TEXT("Pot"),P.Child(A+77,-B+89),Section);
}

void FCivilWorks::House(const FPlan& Base,int32 Width,int32 Depth,int32 Storeys,int32 Style,bool Flat,int32 Shop)
{
    check(Width>=2 && Depth>=2 && Depth<=3 && (Storeys==1 || Width==4));
    const float D=Depth*170.f,W=Width*170.f;
    const float H=315.f*Storeys;
    const bool Multi=Storeys>=2;
    const bool RoofAccess=Flat && Width==4;
    const int32 ID=Structure(Base,FVector(2*D,2*W,H+(Flat?72:164)));
    const FPlan HousePlan=Base.Child(0,0,17);
    const int32 FloorStyle=Style==4?2:Int(0,1);
    const int32 Entrance=Width==2?0:1;
    for(int Floor=0;Floor<Storeys;++Floor)
    {
        const FPlan P=HousePlan.Child(0,0,Floor*315);
        bool G=Floor==0;
        bool Retail=G && Width==4 && Shop>=0;
        for(int X=0;X<Depth;++X)
        for(int Y=0;Y<Width;++Y)
        {
            FPlan B=P.Child((X+.5f)*340-D,(Y+.5f)*340-W);
            if(G)
            {
                int32 Foot=Part(TEXT("CasaBase"),B.Child(0,0,-18),EStuff::Stone,-1,ID,false,33800);
                Set.Box(Foot,B.At(0,0,-75),{170,170,57},P.Angle);
            }
            if(G || !(X==0 && Y>=1 && Y<=2 && Multi))
            {
                int32 Slab=Part(FString::Printf(TEXT("CasaFloor%d"),FloorStyle),B,EStuff::Plank,G?295.f:209.f,ID,false,52900);
                Set.Box(Slab,B.At(0,0,-8.7),{170,170,9.3},P.Angle);
            }
        }
        // External bays, a rear through-route and a second-storey balcony.
        for(int Sign:{1,-1})
        {
            for(int Y=0;Y<Width;++Y)
            {
                if(Retail && Sign>0) continue;
                int32 Kind=Y==Entrance && Sign==1?2:1;
                if(Sign==-1)
                    Kind=G && Y==Width-1?2:((Y%2==0 || Style==4)?1:0);
                if(Sign==1 && Style==4 && !G) Kind=1;
                FPlan B=P.Child(Sign*D,340*(Y+.5f)-W,0,Sign==1?0:180);
                Wall(B,ID,Style,Kind,G);
                if(Kind==2 && !G)
                {
                    int32 Deck=Part(FString::Printf(TEXT("CasaBalcony%d"),Style%2),B,EStuff::Concrete,237,ID,false,65400);
                    Set.Box(Deck,B.At(87,0,-9),{72,158,9},B.Angle);
                    Set.Box(Deck,B.At(149,0,50),{5,149,49},B.Angle);
                    for(int S:{1,-1}) Set.Box(Deck,B.At(85,148*S,50),{65,4,50},B.Angle);
                }
            }
            for(int X=0;X<Depth;++X)
            {
                FPlan Face=P.Child(340*(X+.5)-D,Sign*W,0,Sign*90);
                Wall(Face,ID,Style,(X==0 || (X==Depth-1 && Sign<0))?1:0,G);
                if(X==1 && Chance(.42f))
                    Stock(TEXT("AC"),Face.Child(32,81,161),ID);
            }
            for(int S:{-1,1})
            {
                FPlan Corner=P.Child(S*D,Sign*W);
                int32 Column=Part(FString::Printf(TEXT("CasaPost%d"),Style),Corner,EStuff::Stone,207,ID,false,47700);
                Set.Box(Column,Corner.At(0,0,157),{15,15,157},P.Angle);
            }
            Part(TEXT("CasaDrain"),P.Child(D,Sign*(W-15)),EStuff::Metal,72,ID,false,16600,false);
        }

        // A two-storey home has a central stairwell along its back wall.
        if(Floor<Storeys-1 || RoofAccess)
        {
            FPlan Step=P.Child(-D+163,0,0,90);
            int32 Ladder=Part(TEXT("CasaStair0"),Step,EStuff::Plank,268,ID,false,42000);
            Set.Box(Ladder,Step.At(0,0,156.4),{238,75,9.1},Step.Angle,315.f/476);
            for(int Sign:{1,-1})
            {
                Set.Box(Ladder,Step.At(289*Sign,-7,306),{51,170,9},Step.Angle);
                Set.Box(Ladder,Step.At(0,121*Sign-7,306),{238,46.5,9},Step.Angle);
                Set.Box(Ladder,Step.At(0,94*Sign-7,363),{231,3,47},Step.Angle);
            }
        }
        if(Depth==3)
        {
            for(int Y=0;Y<Width;++Y)
            {
                int32 Kind=Y==0 || Y==Width-1?2:0;
                FPlan Divider=P.Child(340-D,340*(Y+.5)-W);
                Wall(Divider,ID,5,Kind,G);
            }
        }
        else if(!Retail && Width>=3 && !Multi)
        {
            FPlan Divider=P.Child(170,-W+340,0,90);
            Wall(Divider,ID,5,0,G);
        }
        if(Retail) Frontage(P.Child(D,0),ID,Shop);
        else
        {
            Furnish(P,ID,Width,Depth,Floor,Style);
            Supply(P.Child(D-236,Width==4?71:W-172,1,90),Style==4?1:0);
        }
        if(Depth==3) Supply(P.Child(-D+233,-W+246,1,0),1);
        else if(!Retail && Chance(.62f) && G) Supply(P.Child(-D+135,-W+255,1,0),0,true);
    }
    FPlan Top=HousePlan.Child(0,0,H);
    if(Flat)
    {
        for(int X=0;X<Depth;++X)
        for(int Y=0;Y<Width;++Y)
        {
            if(RoofAccess && X==0 && Y>=1 && Y<=2) continue;
            FPlan Slab=Top.Child((X+.5)*340-D,(Y+.5)*340-W);
            int32 Roof=Part(TEXT("CasaFloor3"),Slab,EStuff::Roof,291,ID);
            Set.Box(Roof,Slab.At(0,0,-8.7),{170,170,9.3},Top.Angle);
        }
        const int Height=Style==4?98:42;
        for(int Sign:{-1,1})
        {
            for(int Y=0;Y<Width;++Y)
            {
                FPlan Edge=Top.Child(D*Sign,340*(Y+.5)-W,0,Sign==1?0:180);
                int32 Id=Part(FString::Printf(TEXT("CasaEdge%d"),Height),Edge,EStuff::Concrete,157,ID,false,67000);
                Set.Box(Id,Edge.At(0,0,Height*.5),{12,170,Height*.5+3},Edge.Angle);
            }
            for(int X=0;X<Depth;++X)
            {
                FPlan Edge=Top.Child(340*(X+.5)-D,W*Sign,0,90*Sign);
                int32 Id=Part(FString::Printf(TEXT("CasaEdge%d"),Height),Edge,EStuff::Concrete,157,ID,false,67000);
                Set.Box(Id,Edge.At(0,0,Height*.5),{12,170,Height*.5+3},Edge.Angle);
            }
        }
        if(RoofAccess) Supply(Top.Child(D-204,W-146,1,Range(-12,12)),1);
        if(Chance(.51)) Stock(TEXT("Timber"),Top.Child(D-196,-W+119,1,Range(2,26)),ID);
    }
    else
    {
        const float Rise=.395f*(D+45);
        for(int Y=0;Y<Width;++Y)
        {
            FPlan B=Top.Child(0,340*(Y+.5)-W);
            int32 Id=Part(FString::Printf(TEXT("CasaRoof%d"),Depth),B,EStuff::Roof,271,ID);
            for(int Sign:{-1,1})
                Set.Box(Id,B.At((D+45)*Sign*.5,0,Rise*.5-10),{(D+45)*.5,170,11},B.Angle,-.395f*Sign);
        }
        for(int Sign:{-1,1})
        {
            FPlan Gable=Top.Child(0,W*Sign,0,90*Sign);
            int32 Id=Part(FString::Printf(TEXT("CasaGable%d"),Depth),Gable,EStuff::Plaster,147,ID);
            Set.Box(Id,Gable.At(0,0,Rise*.3),{10,D*.65,Rise*.3},Gable.Angle);
        }
        const FPlan Chimney=Top.Child(-D*.53f,W-163,Rise*.27f);
        int32 Id=Part(TEXT("CasaFlue"),Chimney,EStuff::Stone,132,ID,false,58700);
        Set.Box(Id,Chimney.At(0,0,109),{25,25,74},Top.Angle);
    }
}
