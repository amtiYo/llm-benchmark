#include "Match.h"
#include "Kismet/GameplayStatics.h"

// Original sample bank. Generate transients, filtered noise beds and the score once per round.
namespace
{
constexpr int Rate=24000;
inline double Osc(double Turns){return FMath::Sin(UE_TWO_PI*Turns);}
inline double Env(double T,double Tail){return T<0.?0.:FMath::Exp(-T/Tail);}
void Synthesize(int K,TArray<int16>& Wave)
{
    FRandomStream Noise(3112+K);
    double Duration=K>=SWind?4.:K==SWin||K==SOut?4.:K<=SBoom?2.:1.22;
    if(K==SCoda)Duration=12.;
    Wave.SetNumUninitialized(FMath::RoundToInt(Duration*Rate));
    double LP=0,Mid=0,Bass=0,Low=0,Phase=0;
    for(int j=0;j<Wave.Num();j++){
        double t=double(j)/Rate,N=Noise.FRandRange(-1,1);
        Mid+=.43*(N-Mid); LP+=.15*(N-LP);Low+=.039*(N-Low);Bass+=.008*(N-Bass);
        double H=N-Mid,Q=(Mid-LP)*2.,B=(Low-Bass)*7.,R=Bass*13.;
        auto Click=[&](double Delay,double Freq){
            double U=t-Delay;
            return (H*.67+Osc(Freq*U)*.32+Q*.6)*Env(U,.008)+Osc(U*Freq*.31)*Env(U,.019)*.22;
        };
        double S=0;
        if(K<=SBoom){
            double F[]={121.,92.,74.,69.,43.},Tail[]={.082,.127,.21,.23,.49};
            double V=Tail[K],Y=F[K];
            S=H*Env(t,.016)*1.12+Q*Env(t,V*.48)+B*Env(t,V)*.97+R*Env(t,V*1.7)*.64;
            S+=Osc(Y*t+2.5*(1.-Env(t,.011)))*Env(t,V*.60)*1.2;
            S+=(Q*.26+B*.36+R*.61)*(Env(t,.33+V*.66)-Env(t,V));
            for(int i=1;i<5;i++)S+=(.32*Q+.59*B)*Env(t-i*(.055+V*.13),V*.37)*(.87-.15*i);
            if(K!=SBoom) S+=Click(.061,1620)*.43+Click(.139,2820)*.28;
            S=FMath::Tanh(S*1.42);
        }else switch(K){
            case SCrack: S=(N+Osc(t*3454)*.36)*Env(t,.019)+Q*Env(t,.14)*.23;break;
            case SStep: S=(B*.87+Osc(t*83)*.57)*Env(t,.049)+Q*(Env(t,.022)+Env(t-.035,.051))*.44;break;
            case SSwim: S=(Q*.37+B*.8+LP)*(Env(t,.25)-Env(t,.042));break;
            case SMove: S=(Q*.59+LP+R*.54)*(Env(t,.19)-Env(t,.025));break;
            case SLoad: S=Click(.02,1740)+Click(.094,1380)+Click(.48,1860)+Click(.54,2150)+Click(.77,1170)+Click(.811,3120)+Q*.25*Env(t-.44,.17);break;
            case SClick: S=Click(0,1830)+Click(.04,2220);break;
            case SMark: S=Click(0,2450)+.33*Osc(t*832)*Env(t,.038);break;
            case SKill: S=Click(0,435)+Osc(t*1479)*.26*Env(t,.21)+Osc(t*987)*.17*Env(t,.35)+Osc(88*t+1.-Env(t,.036))*.81*Env(t,.24);break;
            case SNotice: S=.4*(Osc(t*587)*Env(t,.097)+Osc(t*880)*Env(t-.12,.15));break;
            case SChute: S=(R+B)*Env(t,.24)+(H*.34+B*.5)*(Env(t-.16,.19)+Env(t-.21,.19));break;
            case SJump: S=(R*.75+Q*.47)*(Env(t,.5)-Env(t,.015))+Osc(78*t)*Env(t,.37);break;
            case SHurt: S=(R+Q+B)*Env(t,.11)+Osc(52*t)*Env(t,.23)+.09*Osc(2522*t)*Env(t,.51);break;
            case SOut: case SWin:
                S=(Osc(55*t)+.64*Osc(82.5*t))*.42*Env(t,1.3);
                for(int i=0;i<5;i++){
                    double a=t-i*.195,Hz[]={110,165,220,277.18,329.63};
                    S+=Osc(Hz[K==SWin?i:4-i]*a)*(Env(a,1.)-Env(a,.033))*.34;
                }break;
            case SPing:S=.46*Osc(1318*t)*Env(t,.18)+.21*Osc(1976*t)*Env(t-.07,.14);break;
            case SBreak: S=(B+Q*.59+R)*Env(t,.34)+Click(.1,240)+Click(.23,2100)+Click(.31,621);break;
            case SDrop: S=Click(.01,1776)+Click(.034,2561)+.32*Osc(659*t)*Env(t,.11);break;
            case SLaunch: S=(B+R+Q)*Env(t,.21)+Osc(96*t+4.-4.*Env(t,.05))*Env(t,.18);break;
            case SWind: S=(R*.4+B*.35+Q*.15)*(.79+.16*Osc(t*.75))+.105*Osc(180*t+.8*Osc(t*.5));break;
            case SProp:S=(Osc(73*t)+.48*Osc(146*t)+.36*Osc(218*t))*.34+.35*R+.18*B+.11*Osc(368*t+.38*Osc(t*4.5));break;
            case SSea: S=(Q*.19+B*.34+R*.2)*(.61+.25*Osc(.25*t)+.11*Osc(.5*t));break;
            case SMotor: case SRotor:
                Phase+=UE_TWO_PI*(K==SMotor?41.:23.)/Rate;
                S=(Osc(Phase/UE_TWO_PI)*.36+Osc(Phase/UE_PI)*.32+B*.41+LP*.45)*(.71+.35*Osc((K==SMotor?31:12)*t));
                if(K==SRotor)S+=.115*Osc(414*t)+.073*Osc(828*t);
                break;
            case SCoda:{
                double Note[]={73.416,110,146.83,174.61,220,293.66,349.23,440};
                int Bar=int(t/3.);
                for(int n=0;n<6;n++){
                    double Freq=Note[n]*(Bar==1?.7937:Bar==2?.891:1.);
                    double Amp=.31/(1.+n*.42);
                    S+=Amp*Osc(t*Freq+.16*Osc(.16*t+n*.36))*FMath::Sin(UE_PI*FMath::Fmod(t,3.)/3.);
                }
                double U=FMath::Fmod(t,.75);
                S+=Osc(U*55+1.6-1.6*Env(U,.024))*Env(U,.109)*.57;
                S+=Osc(t*Note[(int(t*4)%5)+3]) *Env(FMath::Fmod(t,.25),.081)*.083;
            }break;
        }
        double Gate=K>=SWind?FMath::Min(1.,t/.01):1.;
        S*=Gate*FMath::Min(1.,(Duration-t)/(K>=SWind?.01:.092));
        Wave[j]=int16(FMath::Clamp(S,-1.,1.)*28000.);
    }
}
USoundWaveProcedural* Voice(AIslander* Parent,int Channels)
{
    auto* W=NewObject<USoundWaveProcedural>(Parent);
    W->SetSampleRate(Rate);W->NumChannels=Channels;W->Duration=INDEFINITELY_LOOPING_DURATION;
    W->bLooping=false;
    return W;
}
}
void FScore::Init(AIslander* Pawn)
{
    Parent=Pawn;
    for(int k=0;k<SSoundCount;k++)Synthesize(k,Samples[k]);
    for(int k=SWind;k<SSoundCount;k++){
        auto& Loop=Loops[k-SWind];
        Loop.Wave=Voice(Pawn,1); Parent->Bank.Add(Loop.Wave);
        Loop.Wave->QueueAudio((uint8*)Samples[k].GetData(),Samples[k].Num()*2);
        Loop.Audio=UGameplayStatics::SpawnSound2D(Pawn,Loop.Wave,.001f,1,0,nullptr,false,false);
        if(Loop.Audio)Parent->Bank.Add(Loop.Audio);
    }
}
void FScore::Play(int Type,FVector Rel,float Vol,float Pitch)
{
    if(!Parent||!Parent->Round)return;
    const auto& Game=*Parent->Round;
    double Dist=Rel.Size(),Pan=Head(Game.Look.Yaw+90.)|Rel.GetSafeNormal2D();
    Vol*=Game.Volume/(1.+Dist/(Type==SBoom?5100.:2600.));
    if(Vol<.026 || !GEngine)return;
    const auto& Src=Samples[Type]; TArray<int16> Stereo;Stereo.SetNumUninitialized(Src.Num()*2);
    double Filter=0,Cutoff=1./(1.+Dist/4400.);
    for(int j=0;j<Src.Num();j++){
        Filter+=(Src[j]-Filter)*Cutoff;
        Stereo[2*j]=Filter*(.87-.59*Pan)*.68; Stereo[2*j+1]=Filter*(.87+.59*Pan)*.68;
    }
    auto* W=Voice(Parent,2); W->QueueAudio((uint8*)Stereo.GetData(),Stereo.Num()*2);
    auto* S=UGameplayStatics::SpawnSound2D(Parent,W,Vol,Pitch);
    if(S)S->StopDelayed(Src.Num()/double(Rate)/Pitch+.09);
}
void FScore::Bed(int Type,float Volume,float Pitch)
{
    auto& Loop=Loops[Type-SWind]; if(!Loop.Audio||!Loop.Wave)return;
    if(Loop.Wave->GetAvailableAudioByteCount()<Rate)Loop.Wave->QueueAudio((uint8*)Samples[Type].GetData(),Samples[Type].Num()*2);
    Loop.Audio->SetVolumeMultiplier(FMath::Max(.0001f,Volume*float(Parent->Round->Volume)));
    Loop.Audio->SetPitchMultiplier(Pitch);
}
