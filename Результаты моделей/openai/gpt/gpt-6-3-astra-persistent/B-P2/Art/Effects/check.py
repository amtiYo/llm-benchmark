"""Check packed PNG dimensions, tile boundaries, color data and motion continuity."""
from make import *

def inspect(r,path):
    with Image.open(path) as atlas:
        assert atlas.mode=='RGBA' and atlas.size==(r.cols*r.size,r.rows*r.size),path
        motion=[];coverage=[];first=None;previous=None
        for n in range(r.count):
            x=n%r.cols*r.size
            y=n//r.cols*r.size
            im=atlas.crop((x,y,x+r.size,y+r.size))
            check_padding(im)
            v=np.asarray(im)
            coverage.append(float(v[:,:,3].mean())/255.)
            if r.event=='signal':
                assert np.all(v[:,:,0]==v[:,:,1]) and np.all(v[:,:,0]==v[:,:,2]),'Signal must be tint-neutral'
            small=premul(im.resize((48,48),Image.Resampling.BOX))
            if previous is None:first=small
            else:motion.append(float(np.abs(small-previous).mean()))
            previous=small
        assert max(coverage)>.01 and max(coverage)<.65,r.event
        result='%10s   %4d × %4d  mean coverage %5.2f%%'%(r.output,*atlas.size,100*np.mean(coverage))
        if r.extra>0 or r.event=='wake':
            boundary=float(np.abs(first-previous).mean())
            assert boundary<max(motion)*1.3,'Unexpected loop discontinuity'
            result+='  seam %.2f × mean motion'%(boundary/max(.000001,float(np.mean(motion))))
        elif r.event in ('splash','dust','blast'):
            assert coverage[-1]<.002,'Non-zero tail'
        print(result)
    return r.size*r.size*r.count*4

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('events',nargs='*')
    parser.add_argument('--install',action='store_true',help='check then move newly rendered atlases to Content/Models')
    args=parser.parse_args()
    size=0
    for key in args.events or recipes:
        recipe=recipes[key]
        candidate=WORK/(recipe.output+'.png')
        target=CONTENT/candidate.name
        path=candidate if args.install else target
        size+=inspect(recipe,path)
        if args.install:path.replace(target)
    print('Total uncompressed RGBA8 %.1f MiB'%(size/(1024**2)))
if __name__=='__main__':main()
