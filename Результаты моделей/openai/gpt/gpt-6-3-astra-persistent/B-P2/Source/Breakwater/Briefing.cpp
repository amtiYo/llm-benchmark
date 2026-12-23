#include "Display.h"
using namespace Instrument;
using namespace BW;

void FOverlay::Menu()
{
    D.Rows.Reset();
    bool Settings=R.Panel==EPanel::Settings;
    bool GuideOpen=R.Panel==EPanel::Guide;
    bool Packing=R.Panel==EPanel::Inventory;
    float U=81;
    float Top=Y-314;
    float Slide=Ramp(.26f,0,R.Age-D.LastPanel);
    if(D.LastPanel>0) U-=Slide*19;
    bool Full=GuideOpen||Packing;
    Rect(0,0,W,H,Tone(Coal,Full?.86f:.51f));
    Grad(0,0,Full?W:W*.78f,H,Tone(Coal,.976f));
    Icon(56,U+18,Top,43,Gold);
    Text(TEXT("BREAKWATER"),U+52,Top,22,Frost,Heavy,0,false,2.4f);
    Text(FString::Printf(TEXT("TALOS    /    %08X"),uint32(R.Seed)),W-68,Top,14,White,Mono,1);
    Text(Settings?TEXT("SETTINGS"):(GuideOpen?TEXT("CONTROLS"):(Packing?TEXT("FIELD PACK"):TEXT("PAUSED"))),U,Top+79,65,White,Heavy,0,false);
    if(GuideOpen) Guide();
    else if(Packing) Inventory();
    else
    {
        float Row=Top+(Settings?148:182);
        float Gap=Settings?45:62,Width=Settings?525:384;
        auto& Op=R.Options;
        auto LineItem=[&](const FString& Word,const FString& Info=FString())
        {
            int32 Index=D.Rows.Num();
            bool Active=D.Row==Index;
            bool HasSetting=Info.Len()>0;
            Ink Hue=Active?Gold:White;
            D.Rows.Add(FVector4(U,Row-Gap*.5f,U+Width,Row+Gap*.5f));
            if(Active)
            {
                Grad(U,Row-Gap*.5f,Width,Gap,Tone(Gold,.14f));
                Rect(U,Row-Gap*.5f+2,3,Gap-4,Gold);
            }
            else Rect(U,Row-Gap*.5f,Width,1,Tone(Mist,.13f));
            Text(Word,U+23,Row,Settings?18:28,Hue,Settings?Label:Heavy,0,false);
            if(HasSetting)
            {
                Text(Info,U+Width-31,Row,16,Hue,Mono,1,false);
                if(Active)
                {
                    Icon(18,U+Width-178,Row,11,Gold,-90);
                    Icon(18,U+Width-10,Row,11,Gold,90);
                }
            }
            Row+=Gap;
        };
        if(Settings)
        {
            const auto Yes=[](bool V){return V?TEXT("ON"):TEXT("OFF");};
            LineItem(TEXT("Mouse sensitivity"),FString::Printf(TEXT("%.3f"),Op.Sensitivity));
            LineItem(TEXT("Field of view"),FString::Printf(TEXT("%.0f"),Op.FieldOfView));
            LineItem(TEXT("Master volume"),FString::Printf(TEXT("%.0f%%"),100*Op.Volume));
            LineItem(TEXT("Graphics"),Op.Quality==0?TEXT("PERFORMANCE"):(Op.Quality==1?TEXT("BALANCED"):TEXT("HIGH")));
            LineItem(TEXT("Invert vertical look"),Yes(Op.Invert));
            LineItem(TEXT("Aim down sights"),Op.ToggleADS?TEXT("TOGGLE"):TEXT("HOLD"));
            LineItem(TEXT("Sprint"),Op.SprintToggle?TEXT("TOGGLE"):TEXT("HOLD"));
            LineItem(TEXT("Field hints"),Yes(Op.ShowHints));
            LineItem(TEXT("Frame counter"),Yes(Op.ShowFPS));
            LineItem(TEXT("Back"));
            Text(TEXT("Use the arrow keys or click either side of a row to adjust."),U,Top+610,16,Mist,Body);
        }
        else
        {
            LineItem(TEXT("RESUME"));
            LineItem(TEXT("CONTROLS"));
            LineItem(TEXT("SETTINGS"));
            LineItem(TEXT("NEW MATCH"));
            LineItem(TEXT("QUIT"));
            Text(TEXT("SOLO    /    TALOS ISLAND"),U,Top+550,17,Gold,Label);
            Text(TEXT("Recover equipment and stay inside the safe area."),U,Top+581,17,White,Body);
            Text(TEXT("Only the last survivor wins."),U,Top+607,17,Mist,Body);
            Text(FString::Printf(TEXT("%02d ALIVE    /    %s"),R.Living,*Clock(T)),W-68,H-67,16,Frost,Mono,1);
        }
    }
    Icon(0,D.Mouse.X,D.Mouse.Y,8,Coal);
    Icon(0,D.Mouse.X,D.Mouse.Y,5,White);
    Icon(2,D.Mouse.X,D.Mouse.Y,19,Tone(Gold,.87f));
}

void FOverlay::Guide()
{
    float Span=FMath::Min(424.f,(W-190)/3.f);
    float Left=81;
    auto Header=[&](int Id,const TCHAR* Word)
    {
        float U=Left+Id*Span;
        Text(Word,U,Y-152,22,Gold,Heavy);
        Rect(U,Y-128,Span-37,1,Tone(White,.29f));
    };
    Header(0,TEXT("MOVEMENT"));
    Header(1,TEXT("EQUIPMENT"));
    Header(2,TEXT("VEHICLES & MAP"));
    auto Entry=[&](int Col,int Row,const TCHAR* Key,const TCHAR* Name)
    {
        float U=Left+Col*Span,V=Y-100+Row*30;
        Text(Key,U,V,14,Teal,Mono);
        Text(Name,U+133,V,16,White,Label);
    };
    Entry(0,0,TEXT("W A S D"),TEXT("Move or steer chute"));
    Entry(0,1,TEXT("SPACE"),TEXT("Jump / open chute / vault"));
    Entry(0,2,TEXT("C"),TEXT("Cut chute / toggle crouch"));
    Entry(0,3,TEXT("CTRL"),TEXT("Crouch / slide while sprinting"));
    Entry(0,4,TEXT("SHIFT"),TEXT("Sprint / dive / steady aim"));
    Entry(0,5,TEXT("Z   X"),TEXT("Lean left / right"));
    Entry(0,6,TEXT("E"),TEXT("Loot / interact / climb"));
    Entry(0,7,TEXT("TAB"),TEXT("Field pack"));
    Entry(0,8,TEXT("ESC    P"),TEXT("Pause and settings"));
    Entry(0,9,TEXT("F10"),TEXT("Frame counter"));
    Entry(0,10,TEXT("Y   HOLD C"),TEXT("Go prone"));
    Entry(1,0,TEXT("LMB"),TEXT("Fire"));
    Entry(1,1,TEXT("RMB   ALT"),TEXT("Aim    /    V  change zoom"));
    Entry(1,2,TEXT("R   B"),TEXT("Reload / change fire mode"));
    Entry(1,3,TEXT("1   2   WHEEL"),TEXT("Select weapon"));
    Entry(1,4,TEXT("G   F"),TEXT("Hold to aim grenade / melee"));
    Entry(1,5,TEXT("H   T"),TEXT("Heal / fit armor"));
    Entry(1,6,TEXT("Q"),TEXT("Call recon drone"));
    Entry(1,7,TEXT("4   N"),TEXT("Binoculars / night vision"));
    Entry(1,8,TEXT("I"),TEXT("Inspect weapon"));
    Entry(1,9,TEXT("MIDDLE"),TEXT("Mark point in sights"));
    Entry(1,10,TEXT("J   L"),TEXT("Fit accessory / toggle light"));
    Entry(1,11,TEXT("5   6"),TEXT("Smoke / charge and remote"));
    Entry(2,10,TEXT("G   Q"),TEXT("Gear / look around aircraft"));
    Entry(2,0,TEXT("E"),TEXT("Board / leave vehicle"));
    Entry(2,1,TEXT("W A S D"),TEXT("Drive or fly"));
    Entry(2,2,TEXT("MOUSE"),TEXT("Look / aim turret"));
    Entry(2,3,TEXT("LMB   RMB"),TEXT("Fire / use optics"));
    Entry(2,4,TEXT("F   V"),TEXT("Switch weapon / camera"));
    Entry(2,5,TEXT("SPACE   CTRL"),TEXT("Climb / descend"));
    Entry(2,6,TEXT("SPACE"),TEXT("Handbrake on land"));
    Entry(2,7,TEXT("M"),TEXT("Tactical map"));
    Entry(2,8,TEXT("LMB   RMB"),TEXT("Set / clear waypoint"));
    Entry(2,9,TEXT("WHEEL   WASD"),TEXT("Zoom / pan map"));
    D.Rows.Add(FVector4(Left,Y+275,Left+173,Y+328));
    Keycap(TEXT("ESC"),Left+25,Y+306,48,22,Frost);
    Text(TEXT("BACK"),Left+68,Y+306,18,Gold,Heavy);
}
void FOverlay::Inventory()
{
    const FPockets& Pack=R.Player().Bag;
    float L=84,V=Y-121;
    Text(TEXT("Select a weapon to equip it"),L,V-28,17,Mist,Body);
    for(int I=0;I<2;++I)
    {
        const auto& Magazine=Pack.Slots[I];
        bool Selected=D.Row==I;
        Ink Hue=Selected?Gold:Frost;
        float Top=V+I*123;
        D.Rows.Add(FVector4(L,Top,L+602,Top+112));
        Rect(L,Top,602,112,Tone(Smoke,Selected?.37f:.22f));
        Rect(L,Top,3,112,Selected?Gold:Smoke);
        Keycap(Digits(I+1),L+30,Top+29,25,24,Hue,Selected);
        if(Magazine.Valid())
        {
            auto& Weapon=ArmSpec(Magazine.Key);
            auto& Data=RoundsFor(Magazine.Key);
            Profile(Magazine.Key,L+156,Top+61,270,Hue);
            Text(FString(Weapon.Name).ToUpper(),L+308,Top+31,30,Hue,Heavy);
            Text(Data.Category,L+309,Top+59,14,Mist,Label);
            Text(FString::Printf(TEXT("%02d / %d    %s"),Magazine.Rounds,Pack.Ammo[Data.Supply],AmmoLabel(Data.Supply)),
                L+309,Top+87,16,Frost,Mono);
            int Column=0;
            for(int Kit:{1,2,4}) if(Magazine.Parts&Kit)
                Text(FitLabel::Short(Kit),L+585-Column++*30,Top+87,14,Teal,Mono,1);
        }
        else Text(TEXT("EMPTY SLOT"),L+71,Top+61,22,Mist,Label);
        if(Pack.Current==I) Text(TEXT("IN HAND"),L+585,Top+21,13,Teal,Label,1);
    }
    float Strip=Y+140;
    Text(TEXT("WEAPON FITTINGS"),L,Strip,19,Gold,Heavy);
    Text(TEXT("Select to fit or remove"),L+602,Strip,15,Mist,Body,1);
    auto& Held=Pack.Hand();
    for(int J=0;J<3;++J)
    {
        int Kit=1<<J;
        bool On=Held.Parts&Kit;
        bool Compatible=BWFit::Compatible(Held.Key)&Kit;
        int Count=int(bool(Pack.Loose&Kit))+int(bool(Pack.Spare&Kit));
        float Side=L+J*204,Top=Strip+19;
        bool Action=Compatible && (On?Count<2:Count>0);
        bool Sel=D.Row==J+2;
        Ink Hue=Sel?Gold:(On?Teal:Action?Frost:Mist);
        D.Rows.Add(FVector4(Side,Top,Side+194,Top+98));
        Rect(Side,Top,194,98,Tone(Smoke,Sel?.46f:On?.37f:.22f));
        Rect(Side,Top,194,Sel?3:2,Sel?Gold:On?Teal:Smoke);
        FString Caption=!Compatible?TEXT("INCOMPATIBLE"):On?(Sel?TEXT("REMOVE"):TEXT("EQUIPPED")):Count?TEXT("FIT"):TEXT("NOT FOUND");
        if(On && Count>=2 && Sel) Caption=TEXT("PACK FULL");
        Text(FString(FitLabel::Name(Kit)).ToUpper(),Side+14,Top+23,21,Hue,Heavy);
        Text(FitLabel::Type(Kit),Side+14,Top+47,15,Action?Frost:Mist,Body);
        Text(Caption,Side+14,Top+77,13,Hue,Label);
        Text(FString::Printf(TEXT("%d / 2"),Count),Side+180,Top+77,12,Mist,Mono,1);
        if(On || Action)
        {
            const TCHAR* Key=On?(Kit==4?TEXT("L"):Kit==2?TEXT("V"):TEXT("")):TEXT("J");
            if(*Key) Keycap(Key,Side+164,Top+26,20,20,Hue);
        }
    }
    float U=W-578;
    V=Y-148;
    Text(TEXT("SUPPLIES"),U,V,22,Gold,Heavy);
    V+=33;
    auto Item=[&](int Id,const FString& Key,const TCHAR* Name,int Qty)
    {
        Ink Tint=Qty?White:Mist;
        Rect(U,V,446,1,Tone(Frost,.17f));
        Icon(Id,U+14,V+18,21,Tint);
        Text(Name,U+42,V+18,18,Tint,Label);
        Text(Key,U+268,V+18,14,Mist,Mono);
        Text(Digits(Qty),U+432,V+18,22,Qty?Teal:Mist,Heavy,1);
        V+=36;
    };
    Item(8,TEXT("H"),TEXT("Trauma kit"),Pack.Kits);
    Item(9,TEXT("T"),TEXT("Armor plate"),Pack.Armor);
    Item(10,TEXT("G"),TEXT("Frag grenade"),Pack.Frags);
    Item(60,TEXT("5"),TEXT("Lark smoke"),Pack.Smokes);
    Item(61,TEXT("6"),TEXT("Carrick charge"),Pack.Charges);
    Item(11,TEXT("Q"),TEXT("Recon radio"),Pack.Radio);
    Item(19,TEXT("4"),TEXT("Binoculars"),Pack.Glasses);
    Item(19,TEXT("N"),TEXT("Tern night vision"),Pack.Tern);
    Item(8,TEXT("AUTO"),TEXT("Revival kit"),Pack.Revive);
    V+=21;
    for(int I=0;I<BWGun::AmmoCount;++I)
    {
        Text(AmmoLabel(I),U+I*75,V,14,Mist,Label);
        Text(Digits(Pack.Ammo[I]),U+I*75,V+32,28,Frost,Heavy);
    }
    Keycap(TEXT("TAB"),L+28,Y+303,54,23,Frost);
    Text(TEXT("RETURN TO ACTION"),L+74,Y+303,18,Gold,Heavy);
    D.Rows.Add(FVector4(L,Y+280,L+285,Y+326));
}

void FOverlay::EndCard()
{
    bool Won=R.Outcome==EEnding::Win;
    bool Finished=R.Champion>=0;
    const auto& Player=R.Player();
    float Alpha=Ramp(.22f,1.1f,T-R.EndTime);
    if(Alpha<=0) return;
    float U=79-23*(1-Alpha),V=Y-235;
    Ink Hue=Tone(Won?Gold:Orange,Alpha);
    Ink TextColor=Tone(White,Alpha);
    Icon(1,X,Y,H*2,Tone(Coal,.16f*Alpha));
    Grad(0,0,W*.82f,H,Tone(Coal,.945f*Alpha));
    Icon(56,U+17,V-8,43,Hue);
    Text(TEXT("BREAKWATER     /     AFTER ACTION"),U+54,V-8,18,TextColor,Heavy);
    Text(Won?TEXT("LAST SURVIVOR"):TEXT("ELIMINATED"),U,V+66,73,TextColor,Heavy);
    Rect(U,V+122,35,3,Hue);
    FString Summary;
    if(Won) Summary=FString::Printf(TEXT("Ranger secured Talos Island. %d opponents defeated."),Player.KillCount);
    else if(Player.Slayer>=0 && Player.Slayer!=Player.Id) Summary=FString(TEXT("Eliminated by "))+R.Troops[Player.Slayer].Tag;
    else if(Player.Cause==EDeath::Zone) Summary=TEXT("Caught in the artillery strike");
    else if(Player.Cause==EDeath::Crash) Summary=TEXT("Lost in a vehicle crash");
    else if(Player.Cause==EDeath::Fall) Summary=TEXT("Fell from height");
    else Summary=TEXT("Killed in action");
    Text(Summary,U+51,V+123,20,TextColor,Label);
    float Row=V+208;
    auto Stat=[&](float Offset,const TCHAR* Name,const FString& Value)
    {
        Text(Name,U+Offset,Row,14,Tone(Mist,Alpha),Label);
        Text(Value,U+Offset,Row+39,37,TextColor,Heavy);
    };
    Stat(0,TEXT("PLACE"),FString::Printf(TEXT("#%d / %d"),Player.Place,R.Troops.Num()));
    Stat(155,TEXT("KILLS"),Digits(Player.KillCount));
    Stat(270,TEXT("DAMAGE"),Digits(FMath::RoundToInt(Player.DamageGiven)));
    Stat(403,TEXT("SURVIVED"),Clock(Won?R.EndTime:Player.Died));
    Rect(U,Row+88,520,1,Tone(Mist,.32f*Alpha));
    if(Finished && !Won)
        Text(TEXT("LAST SURVIVOR    /    ")+R.Troops[R.Champion].Tag.ToUpper(),U,Row+127,20,Tone(Gold,Alpha),Heavy);
    if(!Finished)
        Text(FString::Printf(TEXT("%d STILL IN ACTION"),R.Living),U,Row+127,18,Tone(Teal,Alpha),Heavy);
    Keycap(TEXT("ENTER"),U+37,V+445,74,28,TextColor,true);
    Text(TEXT("NEW MATCH"),U+90,V+445,20,TextColor,Heavy);
    if(!Finished)
    {
        Keycap(TEXT("SPACE"),U+267,V+445,75,28,TextColor);
        Text(TEXT("SPECTATE"),U+320,V+445,20,TextColor,Heavy);
    }
}
