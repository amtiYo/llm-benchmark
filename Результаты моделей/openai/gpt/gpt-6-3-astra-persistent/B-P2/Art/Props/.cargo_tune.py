from pathlib import Path
src=Path('Art/Props/cargo.py')
s=src.read_text().replace('''    if L.far:
        seq=[(0,.35),(1,.35)]''','''    if L.far or (not L.hi and abs(normal[2])>.95):
        seq=[(0,.35),(1,.35)]''').replace('[(0,0),(.21,0),(.38,1),(.72,1),(.89,0)]','[(.21,0),(.38,1),(.72,1),(.89,0)]')
s=s.replace('''    else:
        for i in range(repeat):''','''    else:
        seq.append((0,0))
        for i in range(repeat):''',1)
s=s.replace('L.pick(1.35,0,0)','0').replace('L.pick(.91,0,0)','0').replace('L.pick(.78,0,0)','0').replace('L.pick(.94,0,0)','0').replace('L.lod(.83,0)','0').replace('L.pick(.96,0,0)','0')
s=s.replace('for z in (29.16,112.26,220.12):','for z in (29.16,220.12):')
s=s.replace('L.pick(1.06,0,0)','0').replace('L.pick(1.11,0,0)','0').replace('L.pick(.57,0,0)','0')
s=s.replace('for z in (24.13,123.67,232.19):','for z in ((24.13,123.67,232.19) if L.hi else ()):',1)
s=s.replace('for z in (29.14,92.67,166.78,229.32):','for z in ((29.14,92.67,166.78,229.32) if L.hi else (29.14,229.32)):',1)
s=s.replace('for z in (43.8,98.61,157.04,215.28):','for z in ((43.8,98.61,157.04,215.28) if L.hi else ()):',1)
s=s.replace('L.pick(8,5,4)','L.pick(7,4,4)').replace('L.pick(10,6,6)','L.pick(9,4,4)')
s=s.replace('L.rod((300.81,s*109.84,z-5.67),(300.81,s*109.84,z+5.67),2.17,Pewter,7)','L.rod((300.81,s*109.84,z-5.67),(300.81,s*109.84,z+5.67),2.17,Pewter,6,caps=False)')
s=s.replace('L.strip([(x,-60.16,.41),(x,-60.16,95.54)','L.strip([(x,-49.67,7.99),(x,-59.61,8.11),(x,-60.16,11.06),(x,-60.16,95.54)')
s=s.replace('(x,60.16,95.54),(x,60.16,.41)],3.49,Iron,cross=X,back=True)','(x,60.16,95.54),(x,60.16,11.07),(x,59.42,8.32),(x,50.43,7.92)],3.49,Iron,cross=X,flip=True,back=True)')
s=s.replace('130.53','129.68').replace('131.21','130.24').replace('cross=X,back=True','cross=X,flip=True,back=True')
src.write_text(s)
src=Path('Art/Props/workshop.py')
s=src.read_text().replace('''        self.band(pts,wide,surface(m),cross=cross,thick=0,flip=flip)
        if back:self.band(pts,wide,surface(m),cross=cross,thick=0,flip=not flip)''','''        self.band(pts,wide,surface(m),cross=cross,thick=.24 if back else 0,flip=flip)
        if back and self.low:
            out=unit(np.cross(deriv(v(pts),0),cross))
            self.band(v(pts)+out*(.29 if flip else -.29),wide,surface(m),cross=cross,thick=0,flip=not flip)''')
src.write_text(s)
src=Path('Art/Props/atlas.py')
s=src.read_text().replace("'43    /   0075'","'43 / 0075'").replace("ink,51,'m'","ink,59,'m'")
src.write_text(s)
