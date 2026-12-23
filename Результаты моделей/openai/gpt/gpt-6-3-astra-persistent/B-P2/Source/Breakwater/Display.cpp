#include "Display.h"
#include "Fonts/CompositeFont.h"
#include "Engine/Font.h"
#include "Fonts/SlateFontInfo.h"
#include "Engine/Texture2D.h"
#include "Engine/StaticMesh.h"
#include "Kismet/GameplayStatics.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"

using namespace Instrument;

namespace DisplayLetters
{
    // Slate measures using exactly the same glyphs that will appear on the canvas.
    struct FRow final:public FCanvasTextStringViewItem
    {
        FRow(const FString& Value,const FSlateFontInfo& FontInfo,FLinearColor Hue)
            :FCanvasTextStringViewItem(FVector2D::ZeroVector,Value,FontInfo,Hue){}
        FVector2D Bounds() const { return GetTextSize(1.f); }
    };
}

void FRaid::Instruments()
{
    const TCHAR* Families[]={TEXT("Barlow-Medium"),TEXT("Barlow-SemiBold"),TEXT("BarlowCondensed-Bold"),
        TEXT("BarlowCondensed-SemiBold"),TEXT("IBMPlexMono-Medium")};
    for(int I=0;I<5;++I)
    {
        FString File=FPaths::ProjectContentDir()/TEXT("Fonts")/(FString(Families[I])+TEXT(".ttf"));
        UI.Fonts[I]=Keep(NewObject<UFont>(Pawn));
        UI.Fonts[I]->FontCacheType=EFontCacheType::Runtime;
        UI.Fonts[I]->GetMutableInternalCompositeFont()=FCompositeFont(FName(TEXT("Regular")),File,EFontHinting::Default,EFontLoadingPolicy::LazyLoad);
    }
    UI.Atlas=Image(TEXT("UIField"));
    UI.Profiles=Image(TEXT("UIProfiles"));
    UI.Scope=Image(TEXT("UIScope"));
    UI.Night=Image(TEXT("FxNV"));
    FRandomStream Speckle(190812);
    constexpr int FieldSize=256;
    TArray<FColor> Dither;
    Dither.Reserve(FieldSize*FieldSize);
    for(int I=0;I<FieldSize*FieldSize;++I)
    {
        uint8 Glow=Speckle.GetUnsignedInt()>>24;
        Dither.Emplace(Glow,Glow,Glow,255);
    }
    UI.Grain=Keep(UTexture2D::CreateTransient(FieldSize,FieldSize,PF_B8G8R8A8,NAME_None,
        TConstArrayView64<uint8>(reinterpret_cast<uint8*>(Dither.GetData()),Dither.Num()*4)));
    UI.Grain->SRGB=true;
    UI.Grain->NeverStream=true;
    UI.Grain->Filter=TF_Nearest;
    UI.Grain->UpdateResource();
    UI.Glass=Image(TEXT("UIGlass"));
    UI.Veil=Image(TEXT("UIVeil"));
    UI.Quiet=FParse::Param(FCommandLine::Get(),TEXT("BWHide"));
    ChartIsland();
}

FOverlay::FOverlay(FRaid& Match,UCanvas& Canvas):R(Match),D(Match.UI),C(Canvas),S(Match.Subject())
{
    D.Resize(Canvas.SizeX,Canvas.SizeY);
    Pixel=D.Ratio; W=D.Width; H=D.Height; X=W*.5f; Y=H*.5f; T=R.Time;
}
void FOverlay::Rect(float L,float Top,float Width,float Height,Ink Color)
{
    if(Color.A<.005f || Width<=0 || Height<=0) return;
    float U=FMath::RoundToFloat(L*Pixel),V=FMath::RoundToFloat(Top*Pixel);
    float SX=FMath::Max(1.f,FMath::RoundToFloat((L+Width)*Pixel)-U);
    float SY=FMath::Max(1.f,FMath::RoundToFloat((Top+Height)*Pixel)-V);
    FCanvasTileItem Stroke({U,V},{SX,SY},Color);
    Stroke.BlendMode=SE_BLEND_Translucent;
    C.DrawItem(Stroke);
}
void FOverlay::Frame(float L,float Top,float Width,float Height,Ink Color,float Line)
{
    Rect(L,Top,Width,Line,Color);
    Rect(L,Top+Height-Line,Width,Line,Color);
    Rect(L,Top+Line,Line,Height-Line*2,Color);
    Rect(L+Width-Line,Top+Line,Line,Height-Line*2,Color);
}
void FOverlay::Texture(UTexture2D* Tex,float L,float Top,float Width,float Height,Ink Color,V2 UV,V2 Span,float Yaw)
{
    if(!Tex || !Tex->GetResource() || Color.A<.004f || Width<=0 || Height<=0) return;
    FCanvasTileItem Tile(V2(L,Top)*Pixel,Tex->GetResource(),V2(Width,Height)*Pixel,UV,UV+Span,Color);
    Tile.BlendMode=SE_BLEND_Translucent;
    if(Yaw!=0)
    {
        Tile.Rotation=FRotator(0,Yaw,0);
        Tile.PivotPoint=V2(.5,.5);
    }
    C.DrawItem(Tile);
}
void FOverlay::Line(V2 A,V2 B,float Thick,Ink Color)
{
    V2 Dxy=B-A;
    float Length=Dxy.Size();
    if(Length<.1f || Color.A<.005f || Thick<=0) return;
    if(FMath::Abs(Dxy.Y)<.001f)
        Rect(FMath::Min(A.X,B.X),A.Y-Thick*.5f,Length,Thick,Color);
    else if(FMath::Abs(Dxy.X)<.001f)
        Rect(A.X-Thick*.5f,FMath::Min(A.Y,B.Y),Thick,Length,Color);
    else
    {
        V2 Pos=(A+B)*.5;
        auto UV=V2(.25,.25)/8.;
        Texture(D.Atlas,Pos.X-Length*.5f,Pos.Y-Thick*.5f,Length,Thick,Color,UV,{.055,.055},
            FMath::RadiansToDegrees(FMath::Atan2(Dxy.Y,Dxy.X)));
    }
}
void FOverlay::Arc(float U,float V,float Radius,float Start,float Length,float Size,Ink Color)
{
    const int Steps=FMath::Clamp(FMath::CeilToInt(FMath::Abs(Length)*FMath::Sqrt(Radius)*.038f),3,160);
    V2 P=V2(U,V)+Forward(Start)*Radius;
    for(int I=1;I<=Steps;++I)
    {
        V2 Q=V2(U,V)+Forward(Start+Length*I/Steps)*Radius;
        Line(P,Q,Size,Color);
        P=Q;
    }
}
void FOverlay::Grad(float L,float Top,float Width,float Height,Ink Color,bool Reversed)
{
    Texture(D.Atlas,L,Top,Width,Height,Color,{(Reversed?511.:385.)/1024.,.04},{(Reversed?-126.:126.)/1024.,.04});
}
void FOverlay::Icon(int Index,float U,float V,float Size,Ink Color,float Yaw,bool Shadow)
{
    const V2 UV=(V2(Index%8,Index/8)+V2(.008,.008))/8.;
    const V2 Span=V2(.984,.984)/8.;
    if(Shadow) Texture(D.Atlas,U-Size*.5f+.6f,V-Size*.5f+1.6f,Size,Size,Tone(Coal,.89f*Color.A),UV,Span,Yaw);
    Texture(D.Atlas,U-Size*.5f,V-Size*.5f,Size,Size,Color,UV,Span,Yaw);
}
void FOverlay::Profile(int Key,float U,float V,float Width,Ink Color)
{
    if(Key<0 || Key>=BWGun::HandheldCount) return;
    V2 UV=V2(.01+4*(Key%2),2*(Key/2+.01))/8.;
    Texture(D.Profiles,U-Width*.5f,V-Width*.125f,Width,Width*.25f,Color,UV,V2(3.98,1.96)/8.);
}
float FOverlay::WidthOf(const FString& Value,float Size,EType Font)
{
    if(Value.IsEmpty()) return 0;
    FSlateFontInfo Info(D.Fonts[Font],Size*Pixel*.75f);
    DisplayLetters::FRow Item(Value,Info,Frost);
    return Item.Bounds().X/Pixel;
}
float FOverlay::Text(const FString& Value,float U,float V,float Size,Ink Color,EType Font,float Align,bool Shadow,float Tracking)
{
    if(Color.A<.004f || Value.IsEmpty()) return 0;
    FSlateFontInfo Info(D.Fonts[Font],Size*Pixel*.75f);
    if(Tracking>0) Info.LetterSpacing=FMath::RoundToInt(Tracking*1000.f/Size);
    DisplayLetters::FRow Item(Value,Info,Color);
    V2 Span=Item.Bounds();
    Item.Position={FMath::RoundToDouble(U*Pixel-Span.X*Align),FMath::RoundToDouble(V*Pixel-Span.Y*.5)};
    if(Shadow) Item.EnableShadow(FLinearColor(.003f,.006f,.009f,Color.A),V2(0,Pixel>=1.35?2.:1.));
    C.DrawItem(Item);
    return Span.X/Pixel;
}
void FOverlay::Keycap(const FString& Value,float U,float V,float Width,float Height,Ink Color,bool Lit)
{
    Rect(U-Width*.5f+.6f,V-Height*.5f+1.4f,Width,Height,Tone(Coal,.58f*Color.A));
    Rect(U-Width*.5f,V-Height*.5f,Width,Height,Lit?Color:Tone(Coal,.62f*Color.A));
    if(!Lit) Frame(U-Width*.5f,V-Height*.5f,Width,Height,Tone(Color,.89f),1);
    Text(Value,U,V,Height*.69f,Lit?Tone(Coal,Color.A):Color,Label,.5f,false);
}
bool FOverlay::Project(const FVector& Point,V2& Pos,float Margin) const
{
    FVector P=R.Look.UnrotateVector(Point-R.Eye);
    if(P.X<.01) return false;
    const float Factor=X/(FMath::Tan(FMath::DegreesToRadians(R.View->FieldOfView*.5f))*P.X);
    Pos=V2(X+P.Y*Factor,Y-P.Z*Factor);
    return Pos.X>=Margin && Pos.X<=W-Margin && Pos.Y>=Margin && Pos.Y<=H-Margin;
}
void FRaid::Draw(UCanvas* Canvas)
{
    if(Survey || UI.Quiet || Troops.IsEmpty() || !UI.Atlas || Canvas->SizeX<=16 || Canvas->SizeY<=16) return;
    FOverlay(*this,*Canvas).Draw();
}
void FOverlay::Draw()
{
    if(R.Restart)
    {
        Rect(0,0,W,H,Tone(Coal,.96f));
        Icon(56,X,Y-59,67,Gold);
        Text(TEXT("BREAKWATER"),X,Y+7,53,Frost,Heavy,.5f,false);
        Text(TEXT("PREPARING NEW DROP"),X,Y+61,16,Mist,Mono,.5f,false);
        return;
    }
    if(R.Panel==EPanel::Map) FullMap();
    else if(R.Panel!=EPanel::Play) Menu();
    else if(R.Outcome==EEnding::Win || R.Outcome==EEnding::Out) EndCard();
    else
    {
        const bool Riding=S.Drop==EDescent::Cabin;
        const bool InAir=S.Flying();
        const bool Scoped=S.Ready() && S.Handling.Shoulder>BWGun::EyeRelief(S.Bag.Key()) && BWGun::Scoped(S.Bag.Key());
        const bool Glass=R.Lens.Glass>=.83f;
        if(S.Visor>=.806f)
        {
            int Tick=FMath::FloorToInt(T*33.f);
            V2 Shift((Tick*97)%256/256.,(Tick*73)%256/256.);
            Texture(D.Grain,0,0,W,H,Ink(.455f,.924f,.794f,.067f),Shift,{W/297.,H/297.});
            if(!Scoped && !Glass) Texture(D.Night,0,0,W,H,White);
        }
        if(S.FlippingVisor())
        {
            const float Blink=BW::Ramp(.65f,.798f,S.Visor)-BW::Ramp(.81f,.956f,S.Visor);
            Rect(0,0,W,H,Ink(0,0,0,Blink));
        }
        if(!Riding)
        {
            if(Scoped || Glass) Scope();
            Bleed();
            if(!InAir)
            {
                if(!S.FlippingVisor()) Sight();
                Grenades();
            }
            if(!Scoped && !Glass) Indicator();
        }
        if(!Scoped && !Glass)
        {
            if(!Riding || T>6.1f) Compass();
            Population();
            if(!Riding) MiniMap();
            if(Riding || InAir) Insertion();
            else
            {
                Vital();
                if(R.Fleet.Valid(S.Vehicle)) DriverDisplay();
                else Armament();
                if(!S.FlippingVisor()) Prompts();
            }
            Readout();
        }
        else if(!Glass) Armament();
        if(R.Lens.Glass>.695f && R.Lens.Glass<.961f)
        {
            float Fade=Ramp(.695f,.821f,R.Lens.Glass)-Ramp(.821f,.961f,R.Lens.Glass);
            Rect(0,0,W,H,Tone(Coal,.84f*Fade));
        }
    }
    if(R.Options.ShowFPS)
        Text(FString::Printf(TEXT("%.0f FPS"),D.Rate),18,15,12,Frost,Mono);
}
