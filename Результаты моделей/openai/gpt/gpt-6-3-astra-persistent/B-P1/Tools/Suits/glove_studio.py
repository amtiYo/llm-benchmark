from layout import *

def arm(position,side,roll=0):
    anchor = np.array([45,-321*side,-414])/1000
    m=np.eye(4)
    m[:3,:3]=basis(position-anchor)@ue(rot=(0,0,roll))[:3,:3]
    m[:3,3]=position
    return m

def limb(frame,name,pose,side,roll=0):
    suffix='_l' if side>0 else '_r'
    frame.append(node(name+suffix,pose))
    frame.append(node('arm'+suffix,arm(pose[:3,3],side,roll)))

def armed(k,p):
    objects=loadout(k,p)
    limb(objects,'grip',p@ue((139,-75,-90)),1)
    limb(objects,'grip',p@ue((-62,65,-99)),-1)
    return objects

def previews():
    frames=[]
    for k in (0,2):
        root=ue((380,162,-139),(1,-5,-4))
        objects=armed(k,root)
        frames.append({'id':'ready_'+NAMES[k],'objects':objects})
    objects=armed(0,ue((390,0,-95)))
    frames.append({'id':'ready_aim','objects':objects,'fov':68})
    for pose,y,z,angles in [('fall',267,-121,(11,-23,-10)),('grip',182,-216,(18,-5,9)),('line',301,-10,(17,-16,13))]:
        objects=[]
        for s in (-1,1):
            limb(objects,pose,ue((281,-y*s,z),(angles[0],angles[1]*s,angles[2]*s)),s)
        frames.append({'id':pose,'objects':objects})
    frames.append({'id':'gripdetail','objects':['suit_grip_l','suit_arm_l'],
                   'eye':[-.13,-.32,.21],'look':[-.02,0,0],'ortho':.42})
    frames.append({'id':'handdetail','objects':['suit_fall_l','suit_arm_l'],
                   'eye':[-.15,-.21,.43],'look':[.025,0,0],'ortho':.429})
    frames.append({'id':'handle','objects':armed(0,ue((380,162,-139),(1,-5,-4))),
                   'eye':[.53,-.64,-.201],'look':[.478,.135,-.189],'ortho':.78})
    frames.append({'id':'reversehandle','objects':armed(0,ue((380,162,-139),(1,-5,-4))),
                   'eye':[.84,.85,-.278],'look':[.478,.135,-.189],'ortho':.78})
    write('gloves',frames,size=(1280,720),samples=5)

previews()
