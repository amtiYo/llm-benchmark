#include "Match.h"
#include "UnrealClient.h"
#include "InputKeyEventArgs.h"
void FMatch::TestDrive(double Dt)
{
    if(Frames%80==0){
        int N[3]={},FootCount=0,InAir=0,ShotsTaken=0;
        for(auto& U:Units){
            if(!U.Alive())continue;
            if(U.Ride>=0)N[Rigs[U.Ride].Type]++;
            if(U.Phase==Foot)FootCount++;else InAir++;
            if(U.SinceShot<1.)ShotsTaken++;
        }
        UE_LOG(LogTemp,Display,TEXT("BW survey %d: t %.1f alive %d landed %d air %d rigs %d %d %d recent-shots %d dt %.2f"),Frames,Clock,Alive,FootCount,InAir,N[0],N[1],N[2],ShotsTaken,Dt*1000.);
    }
    auto Capture=[&](FString Label){
        FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/(Label+TEXT(".png"))),false,false);
    };
    auto& U=Me();
    bool Exit=false;
    if(Test==TEXT("Interface")){
        auto Key=[&](FKey K,int Begin){
            if(Frames==Begin||Frames==Begin+3)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Frames==Begin?IE_Pressed:IE_Released,Frames==Begin?1.f:0.f));
        };
        auto Check=[&](bool OK,const TCHAR* Label){
            UE_LOG(LogTemp,Display,TEXT("BW interface %s %s"),OK?TEXT("PASS"):TEXT("FAIL"),Label);
        };
        Key(EKeys::M,39);
        if(Frames==53)Check(Map,TEXT("open chart"));
        Key(EKeys::Escape,62);
        if(Frames==73)Check(!Map&&!Pause,TEXT("return from chart"));
        Key(EKeys::Escape,83);
        if(Frames==93){Check(Pause,TEXT("pause"));TestStep=Quality;Wait=Clock;}
        Key(EKeys::F,100);
        if(Frames==108)Check(Quality==(TestStep+1)%3,TEXT("change resolution"));
        Key(EKeys::F,119);Key(EKeys::F,132);
        if(Frames==147)Check(Quality==TestStep&&Clock==Wait,TEXT("match clock stopped"));
        Key(EKeys::Escape,153);
        if(Frames==178){
            Check(!Pause&&Clock>Wait,TEXT("resume"));
            U.P=Places[1].P+FVector(-405,772,0);U.P.Z=Alt(U.P);
            U.V=FVector(0);U.Yaw=90;Land(0);U.Pitch=0;
            for(int j=1;j<Units.Num();j++)Units[j].Drop=90;
            Marker=U.P;
        }
        Key(EKeys::V,185);
        if(Frames==231)Check(Ads>.9,TEXT("toggle aim"));
        Key(EKeys::V,235);
        Key(EKeys::C,248);
        if(Frames==251)Check(U.Ducked,TEXT("crouch"));
        if(Frames==261){U.Hp=55;U.Kits=1;}
        Key(EKeys::Q,267);
        if(Frames==288)Check(U.Heal>0,TEXT("begin healing"));
        if(Frames>295&&U.Heal<=0){
            Check(U.Hp==100&&U.Kits==0,TEXT("finish healing"));Exit=true;
        }
        if(Frames>738)Exit=true;
    }else if(Test==TEXT("Controls")){
        auto Key=[&](FKey K,int Begin,int Stop){
            if(Frames==Begin||Frames==Stop)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Frames==Begin?IE_Pressed:IE_Released,Frames==Begin?1.f:0.f));
        };
        auto Check=[&](bool OK,const TCHAR* Label){
            UE_LOG(LogTemp,Display,TEXT("BW control %s %s"),OK?TEXT("PASS"):TEXT("FAIL"),Label);
        };
        if(Frames==12){U.Yaw=0.;U.Pitch=-24.;for(int j=1;j<Units.Num();j++)Units[j].Drop=90;}
        if(Frames==37)Capture(TEXT("Opening"));
        Key(EKeys::SpaceBar,44,52);
        if(Frames==61){
            Check(U.Phase==Fall,TEXT("jump from ramp"));
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,100,1));
        }
        if(Frames==72)UE_LOG(LogTemp,Display,TEXT("BW mouse 100 -> %.3f"),U.Yaw);
        Key(EKeys::SpaceBar,135,138);
        if(Frames==171){
            Check(U.Phase==Glide,TEXT("open canopy"));
            U.Pitch=-49;
        }
        if(Frames==211)Capture(TEXT("CanopyView"));
        if(Frames==220){
            U.P=Places[1].P+FVector(-405,772,0);U.P.Z=Alt(U.P);
            U.V=FVector(0);U.Yaw=180; Land(0);U.Pitch=-25.;
            SpawnItem(U.P+Head(180)*183,1);
        }
        if(Frames==276)Capture(TEXT("Cache"));
        Key(EKeys::E,282,285);
        if(Frames==298){Check(U.Slot!=0,TEXT("loot cache")); U.Pitch=-3.;U.Yaw=0.;}
        if(Frames==346)Capture(TEXT("Street"));
        Key(EKeys::RightMouseButton,351,439);
        if(Frames==395)Capture(TEXT("Sight"));
        Key(EKeys::LeftMouseButton,396,432);
        if(Frames==403)Capture(TEXT("Fire"));
        if(Frames==447)Check(Shots>0,TEXT("shoot"));
        Key(EKeys::R,452,456);
        if(Frames==486)Check(U.Load>0,TEXT("reload"));
        if(Frames==527)Capture(TEXT("Reload"));
        if(Frames==536)U.Load=0;
        Key(EKeys::G,540,545);
        if(Frames==550)Check(Projectiles.Num()>0,TEXT("frag"));
        if(Frames==574){
            FVector P=Pads[0].P;
            U.P=P+FVector(1780,-100,0);U.P.Z=Alt(U.P);U.Yaw=180;U.Pitch=-1.;U.V=FVector(0.);
        }
        if(Frames==618)Capture(TEXT("Intact"));
        if(Frames==628){
            FVector P=Pads[0].P+FVector(437,0,0);
            double H0=Alt(P); P.Z=H0+12;
            Blast(P,0,1010,95);
            int Broken=0;for(auto& Piece:Walls)if(Piece.Structure==0&&Piece.Life<=0)Broken++;
            Check(Broken>0,TEXT("collapse wall"));Check(H0>Alt(P)+90,TEXT("deform terrain"));
        }
        if(Frames==645)Capture(TEXT("Impact"));
        if(Frames==743)Capture(TEXT("Aftermath"));
        for(int Type=0;Type<3;Type++){
            int N=750+Type*217;
            if(Frames==N){
                if(U.Ride>=0)Leave(0);
                for(auto& Rig:Rigs)if(Rig.Type==Type&&Rig.Driver<0&&Rig.Alive()){
                    U.P=Rig.P+Head(Rig.Yaw+90)*235;U.P.Z=Base(U.P); U.Pitch=0;U.Yaw=Rig.Yaw;U.Phase=Foot;U.Grounded=true;U.V=FVector(0);
                    break;
                }
            }
            Key(EKeys::E,N+7,N+11);
            if(Frames==N+15)Check(U.Ride>=0&&Rigs[U.Ride].Type==Type,*FString::Printf(TEXT("enter kind %d"),Type));
            Key(EKeys::W,N+24,N+170);
            if(Type==2)Key(EKeys::SpaceBar,N+14,N+179);
            if(Frames==N+65)Capture(FString::Printf(TEXT("Pilot%d"),Type));
            if(Frames==N+113)Check(U.Ride>=0&&U.V.Size()>50,*FString::Printf(TEXT("drive kind %d"),Type));
            Key(EKeys::RightMouseButton,N+119,N+174);
            if(Frames==N+156)Capture(FString::Printf(TEXT("Optic%d"),Type));
            Key(EKeys::LeftMouseButton,N+161,N+166);
            Key(EKeys::E,N+181,N+184);
            if(Frames==N+196)Check(U.Ride<0,TEXT("exit"));
        }
        if(Frames==1420){Pause=true;Capture(TEXT("Options"));}
        if(Frames>=1421)Exit=true;
    }else if(Test==TEXT("Voyage")){
        auto Key=[&](FKey K,int Begin,int Stop){
            if(Frames==Begin||Frames==Stop)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Frames==Begin?IE_Pressed:IE_Released,Frames==Begin?1.f:0.f));
        };
        auto Check=[&](bool OK,const TCHAR* Label){
            UE_LOG(LogTemp,Display,TEXT("BW voyage %s %s"),OK?TEXT("PASS"):TEXT("FAIL"),Label);
        };
        if(Frames==23)Capture(TEXT("Bay"));
        if(Frames==31){
            Marker=Ship+Zed(372); Mark=true;
            Drop(0);
            for(int j=1;j<Units.Num();j++)Units[j].Drop=500.;
            U.Yaw=(Ship-U.P).Rotation().Yaw;
        }
        if(Frames==150)Map=true;
        if(Frames==165)Capture(TEXT("Passage"));
        if(Frames==185)Map=false;
        if(Frames>190&&Frames<651&&U.Phase!=Foot)U.Pitch=(Marker-U.Eye()).Rotation().Pitch;
        if(Frames==451)Capture(TEXT("Approach"));
        if(Frames==536)Capture(TEXT("Aloft"));
        if(Frames==666){
            Check(U.Phase==Foot&&Range(U.P,Ship)<410.&&U.P.Z>365,TEXT("guided landing on deck"));
            UE_LOG(LogTemp,Display,TEXT("BW landing delta %s"),*(U.P-Ship).ToString());
            U.Yaw=-90;U.Pitch=7.;Mark=false;
        }
        if(Frames==697)Capture(TEXT("Deck"));
        if(Frames==705){U.P=Ship+FVector(-984.,-415.,-107.);U.Yaw=0.;U.Pitch=23.;U.V=FVector(0);U.Grounded=true;}
        if(Frames==722)Capture(TEXT("Ladder"));
        Key(EKeys::SpaceBar,731,735);
        if(Frames==760){
            Check(U.P.Z>370.&&U.P.Z<378.,TEXT("climb from water"));
            U.Yaw=180;U.Pitch=-10.;
        }
        Key(EKeys::W,765,775);
        Key(EKeys::A,765,799);
        if(Frames==801)UE_LOG(LogTemp,Display,TEXT("BW launch delta %s mount %d"),*(U.P-Rigs.Last().P).ToString(),Mount);
        Key(EKeys::E,802,805);
        if(Frames==818){
            Check(U.Ride>=0&&Rigs[U.Ride].Type==1,TEXT("board moored launch"));
            if(U.Ride>=0)Leave(0);
            U.Grounded=true;
            U.P=Ship+FVector(-6530,3840,2340);U.Pitch=-15; U.Yaw=-33.;
            U.V=FVector(0);U.Phase=Glide;
        }
        if(Frames==829)Capture(TEXT("Albatross"));
        if(Frames==841){Clock=79.98;U.Phase=Foot;U.Grounded=true;U.V=FVector(0);}
        if(Frames==845){U.P=Supply+FVector(0,-2670,0);U.P.Z=Alt(U.P);}
        if(Cargo&&Frames>=845){
            auto Facing=((Cargo->IsVisible()?Cargo->GetComponentLocation()+Zed(450):AirPos)-U.Eye()).Rotation();
            if(Frames<1220){U.Yaw=Facing.Yaw;U.Pitch=Facing.Pitch;}
            else {Facing=(Supply+Zed(150)-U.Eye()).Rotation();U.Yaw=Facing.Yaw;U.Pitch=Facing.Pitch;}
        }
        if(Frames==950)Capture(TEXT("Flyby"));
        if(Frames==1195)Capture(TEXT("Resupply"));
        if(Frames==1281){
            Capture(TEXT("Smoke"));
            int Count=0;for(auto& O:Items)if(O.Mesh&&Range(O.P,Supply)<290.)Count++;
            Check(Count>=6&&Cargo&&!Cargo->IsVisible(),TEXT("six caches on touchdown"));
        }
        if(Frames>=1290)Exit=true;
    }else if(Test==TEXT("Replay")){
        // Drive the victory screen and level travel through the game's own controls.
        static int FirstSeed=0;
        if(!FirstSeed){
            if(Frames==45){
                U.Phase=Foot;U.Grounded=true;U.Yaw=0.;U.Pitch=0.;
                U.P=Places[1].P-FVector(580,0,0);U.P.Z=Alt(U.P);
                for(int j=2;j<Units.Num();j++)Wound(j,1000.,-1);
                auto& Rival=Units[1];
                Rival.Phase=Foot;Rival.Grounded=true; Rival.Think=100.;Rival.Seek=-1;
                Rival.P=U.P+FVector(1130,0,0);Rival.P.Z=Alt(Rival.P);
                Rival.Goal=Rival.P; Rival.Yaw=180;
                U.Pitch=(Rival.P+Zed(124)-U.Eye()).Rotation().Pitch;
            }
            if(Frames==80)Capture(TEXT("Rival"));
            if(Frames==87)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::RightMouseButton,IE_Pressed,1.f));
            if(Frames==135)PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::LeftMouseButton,IE_Pressed,1.f));
            if(Ended&&EndTime>.3&&!TestStep){
                Capture(TEXT("Win"));TestStep=1;
                UE_LOG(LogTemp,Display,TEXT("BW victory %s hits %d kills %d"),Winner==0&&U.Kills==1?TEXT("PASS"):TEXT("FAIL"),Hits,U.Kills);
            }
            if(Ended&&EndTime>.75){
                FirstSeed=Seed;
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Enter,IE_Pressed,1.f));
            }
        }else if(Frames==60){
            UE_LOG(LogTemp,Display,TEXT("BW restart %s old %d new %d"),Alive==Packs&&U.Phase==Cabin&&Seed!=FirstSeed?TEXT("PASS"):TEXT("FAIL"),FirstSeed,Seed);
            Capture(TEXT("NextRound"));
        }else if(Frames>=68&&Frames<85)Exit=true;
        if(Frames>=610){UE_LOG(LogTemp,Warning,TEXT("BW replay timed out"));Exit=true;}
    }else if(Test==TEXT("Series")){
        if(Frames==7){
            Drop(0);
            if(TestStep%2==0){
                Marker=Places[TestStep%Places.Num()].P;
                Mark=true;U.Yaw=(Marker-U.P).Rotation().Yaw;
            }
        }
        if(Ended&&EndTime>.15){
            bool Passed=Alive==1&&Winner>=0&&Clock<=356.;
            UE_LOG(LogTemp,Display,TEXT("BW series %d %s winner %d memory %.0f MiB"),TestStep,Passed?TEXT("PASS"):TEXT("FAIL"),Winner,FPlatformMemory::GetStats().UsedPhysical/(1024.*1024.));
            if(TestStep==5)Exit=true;
            else {Replay();return;}
        }
        if(Frames>=840){UE_LOG(LogTemp,Error,TEXT("BW series FAIL timeout"));Exit=true;}
    }else if(Test==TEXT("Sim")){
        if(Frames==7)Drop(0);
        if(Ended&&EndTime>.3)Exit=true;
        if(Frames>=840)Exit=true;
        if(EndTime>0&&!TestStep){TestStep=1;Capture(TEXT("Finish"));}
    }else{
        if(Frames==80){UE_LOG(LogTemp,Display,TEXT("BW ramp: rot %s aircraft %s"),*Look.ToString(),*Plane->GetComponentRotation().ToString());}
        if(Frames==80)Capture(TEXT("Departure"));
        if(Frames==116)Drop(0);
        if(Frames==150){U.Pitch=-44;}
        if(Frames==228)Capture(TEXT("Skydive"));
        if(Frames==340)Map=true;
        if(Frames==367)Capture(TEXT("Chart"));
        if(Frames==399)Map=false;
        if(Frames==545)Capture(TEXT("Glider"));
        if(Frames>621&&U.Phase==Foot){
            if(!TestStep)TestStep=Frames;
            int B=Frames-TestStep;
            if(B==64){
                Capture(TEXT("Landing"));
                UE_LOG(LogTemp,Display,TEXT("BW flight PASS landing after automatic chute"));
            }
            if(B==95)Blast(U.P+Head(U.Yaw)*1400,0);
            if(B==108)Capture(TEXT("Boom"));
            if(B==200)Exit=true;
        }
        if(Frames>1800)Exit=true;
    }
    if(Exit){
        Timings.Sort();
        if(Timings.Num()>0)UE_LOG(LogTemp,Display,TEXT("BW median %.2fms p95 %.2fms mean %.2fms"),Timings[Timings.Num()/2]*1000.,Timings[int(Timings.Num()*.95)]*1000.,Real*1000./Frames);
        FPlatformMisc::RequestExit(false);
    }
}
