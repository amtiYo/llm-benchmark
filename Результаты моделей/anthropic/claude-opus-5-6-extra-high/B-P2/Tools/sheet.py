# sheet.py out.jpg cols width files... : contact sheet for looking at many pictures at once
import sys
from PIL import Image
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); f=sys.argv[4:]; I=[]
for p in f:
    i=Image.open(p).convert('RGB'); I.append(i.resize((w,int(i.height*w/i.width)),Image.LANCZOS))
h=max(i.height for i in I); r=(len(I)+c-1)//c; S=Image.new('RGB',(c*w,r*h))
for k,i in enumerate(I): S.paste(i,((k%c)*w,(k//c)*h))
S.save(o,quality=88); print(S.size)
