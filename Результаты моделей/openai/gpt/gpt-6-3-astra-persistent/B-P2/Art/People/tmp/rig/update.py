from pathlib import Path
p=Path('tmp/rig/ManPose.inl')
s=Path('ManPose.inl').read_text()
s=s.replace('#include "ManCast.inl"','#include "ManCast.inl"\n#include "ManCabin.inl"')
s=s.replace('    const double sway=std::sin(1.13*S.Time+.2*size)+.47*std::cos(2.26*S.Time);\n','')
s=s.replace('    const double signalSide=style==1?-1:1;','    const double signalSide=style==1?-1:1;\n    const CabinMotion cabin(S,Guard,style,sit,size,glance,signal);')
s=s.replace('            hips=Lerp(hips,V(1.17*leanSeat,1.07*glance,55.8+.14*breath),sit)+V(7.7*rising,0,6.1*rising);','''            V seatedHip(1.17*leanSeat+.47*cabin.Shift,1.07*glance+.41*cabin.Rock,55.8+.14*breath+.16*cabin.Rattle);
            hips=Lerp(hips,seatedHip,sit)+V(7.7*rising,0,6.1*rising);''')
s=s.replace('                foot[i]=Lerp(foot[i],resting,sit);\n                boot[i]=Mix(boot[i],Yaw(side*(11+7*leanSeat)+size*4),sit);','''                Q relaxed;
                cabin.Foot(resting,relaxed,side,size,leanSeat);
                foot[i]=Lerp(foot[i],resting,sit);
                boot[i]=Mix(boot[i],relaxed,sit);''')
s=s.replace('    const double ear=(Sit || sit>0) ? (style==2?1:0) : (Guard && style==1?1:0);\n','')
i=s.index('        torso=Yaw(glance*5')
j=s.index('    }',i)
s=s[:i]+'''        cabin.Crew(torso,skull,size,glance,breath,scan,signal,signalSide);
'''+s[j:]
i=s.index('            const double watch=(style==4)')
j=s.index('        }',i)
s=s[:i]+'''            cabin.Passenger(torso,skull,size,glance,breath,scan,leanSeat,rising,style);
'''+s[j:]
s=s.replace('    if (action.Active) action.Shoulders(shoulder);','    if (cabin.Weight>0) cabin.Shoulders(shoulder,leanSeat,breath,Guard,signalSide);\n    if (action.Active) action.Shoulders(shoulder);')
i=s.index('            V lap=hips+V(33.7')
j=s.index('            if (signal>0',i)
s=s[:i]+'''            V lap,elbow;
            Q rest;
            cabin.Arm(lap,elbow,rest,i,style,Guard,knees[i],hips,waist,neck,torso,skull,watch,size,breath);
'''+s[j:]
s=s.replace('                V cue=shoulderP+V(-31+2*glance,side*46,14+2*breath);','''                V cue=shoulderP+V(-31+2*glance-3.1*cabin.Pat,
                    side*(46-2.7*cabin.Pat),14+2*breath+2.7*cabin.Shift-3.1*cabin.Pat);''')
p.write_text(s)
