"""Integrity checks and dial attachment metadata for original first-person art."""
from gear_anim import *
from hands import LEFT_W,LEFT_E,WATCH_C
from smg import SUPPORT_DX
from pistol import P_LEFT
import launcher,lmg,shotgun,bolt,instruments

def dial():
    rows=[
        (LEFT_W,LEFT_E),
        (add(LEFT_W,(3.945,0,0)),(-.886,-29.527,-19.581)),
        (add(LEFT_W,(SUPPORT_DX,0,0)),(-10.339,-27.339,-17.851)),
        (P_LEFT,(-31.511,-22.82,-16.951)),
        (add(LEFT_W,launcher.L_SHIFT),(-4.583,-31.44,-24.877)),
        (add(LEFT_W,lmg.L_SHIFT),(-3.177,-33.738,-20.024)),
        (add(LEFT_W,shotgun.L_SHIFT),shotgun.L_ELBOW),
        (add(LEFT_W,bolt.L_SHIFT),bolt.L_ELBOW),
        (O,(-34.684,-3.768,-4.681)),
        ((-6.83,-3.54,-1.23),(-23.733,-7.676,-24.532)),
        ((-7.168,-15.126,3.377),(-31.394,-25.936,20.729)),
        (instruments.R_WRIST,instruments.R_ELBOW),
        (instruments.G_WRIST,instruments.G_ELBOW)
    ]
    doc="""#pragma once
#include "GearPose.inl"

// Optional field-watch attachment in camera space, before first-person FOV projection.
// Up points to 12 o'clock. The chronograph face is already painted in Arm.png.
struct FArmDial
{
    FVector Center, Normal, Up;
    float Radius = 1.795f;
};

inline FArmDial ArmDial(const FArmPose& Pose,int32 ModelIndex)
{
    static const FArmDial Models[]={
"""
    for w,e in rows:
        a=orient(sub(w,e),(-.39,-.122,.927))
        c=add(w,matvec(a,WATCH_C))
        doc+='        {'+', '.join('{%.6f,%.6f,%.6f}'%v for v in (c,a[2],a[0]))+'},\n'
    doc+="""    };
    const FArmDial& D=Models[FMath::Clamp(ModelIndex,0,12)];
    return {Pose.Left.TransformPosition(D.Center),Pose.Left.TransformVectorNoScale(D.Normal),Pose.Left.TransformVectorNoScale(D.Up)};
}

inline FArmDial ArmDial(const FArmPose& Pose,EGearPose Mode)
{
    if (Mode==EGearPose::Radio) return ArmDial(Pose,11);
    if (Mode==EGearPose::Glasses) return ArmDial(Pose,12);
    return ArmDial(Pose,(Mode==EGearPose::Chute) ? 9 : ((Mode==EGearPose::Plate) ? 10 : 8));
}
"""
    p=HERE/'ArmDial.inl'
    if not p.exists() or p.read_text()!=doc:p.write_text(doc)

def check():
    from climb_test import check_climb
    check_climb()
    coverage=0;types=set();total=0
    for p in sorted(CONTENT.glob('Arm*.bwm')):
        v,i=read(p.stem)
        assert i.max()<len(v)
        assert v.size>0 and i.size>0
        assert np.isfinite(v['p']).all() and np.isfinite(v['n']).all() and np.isfinite(v['uv']).all()
        assert np.max(np.abs(np.sum(v['n']**2,axis=1)-1))<.02
        assert np.isfinite(v['props']).all()
        assert np.all(v['c'][:,3]==255)
        assert np.all(v['props']>=0.)
        types.add(p.stem);coverage+=1;total+=len(i)
    for k in keys:
        for suff in ['','Mag','Bolt','L','R','Low']:assert 'Arm'+k+suff in types
        for t in np.linspace(0,1,num=101):
            for mode in ('aim','reload','inspect','sprint','shot'):
                m,s=pose(k,**{mode:t})
                validate(m,s)
    for j,k in enumerate(gear_modes):
        for part in range(5):
            n=anim.gear_model(j,part)
            if n:assert n.decode('utf-8') in types
        for t in np.linspace(0,1,num=101):
            m,s=gear_pose(k,phase=t,blend=t if k=="glasses" else 1.,time=t*3.4,step=t*tau,side=math.sin(t*tau),forward=math.cos(t*tau))
            validate(m,s)
            if k=='radio':
                assert np.max(np.abs(m[3]-m[0]))<.01
                if .33<=t<=.61:assert abs(np.linalg.norm(m[1,0]-m[0,0])-.307)<.001
                elif t<.29 or t>.66:assert np.max(np.abs(m[1]-m[0]))<.0001
            if k=='glasses':
                assert np.max(np.abs(m[3]-m[0]))<.01 and np.max(np.abs(m[4]-m[0]))<.01
                if t>=.83:
                    v=np.array([-7.12,4.157,0])@m[0,1:]+m[0,0]
                    assert .0001>np.linalg.norm(v[1:]) and 4.2<v[0]<5.1
            if k=='throw':
                if t<.62:assert np.max(np.abs(m[4]-m[0]))<.01 and m[1,0,2]<-150
                else:assert m[4,0,2]<-150 and m[1,0,2]>-150
    anim.sample_eject.restype=ctypes.c_char_p
    anim.round_model.restype=ctypes.c_char_p
    for j in range(14):
        model=anim.round_model(j)
        if model:assert model.decode('utf-8') in types
        if j==13:
            assert model==b'ArmTankShell'
            v,i=read('ArmTankShell')
            assert len(i)<1000 and abs(v['p'][:,0].min()+31.057)<.001
            assert np.max(np.linalg.norm(v['p'][:,1:],axis=1))<7.29
        for spread in (-1.,0.,1.):
            a=np.empty(25,np.float64)
            tag=anim.sample_eject(j,ctypes.c_float(spread),ptr(a.ctypes.data))
            if tag:
                assert tag.decode('utf-8') in types
                assert np.isfinite(a).all() and .0<a[24]<(.48 if j==7 else .03)
                for index in (1,2,3,4,6,7):assert abs(np.linalg.norm(a[index*3:index*3+3])-1.)<2.e-6
    print('%d BWM files, %d triangles, all transforms orthogonal and finite'%(coverage,total))

def validate(m,s):
    assert np.isfinite(m).all() and np.isfinite(s).all()
    r=m[:,1:,:]
    assert np.amax(np.abs(r@np.transpose(r,(0,2,1))-np.identity(3)[None]))<1.e-5
    assert np.amax(np.abs(np.linalg.det(r)-1))<1.e-5

if __name__=='__main__':
    check();dial()
