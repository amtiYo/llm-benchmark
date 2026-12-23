"""Generate the lightweight bounds table from the authored prop sheet."""
from mesh import root
attrs={
    'Bastion':('Sandbag',550),'Bags':('Sandbag',348),'Barrier':('Concrete',760),'Rebar':('Concrete',235),'Wire':('Metal',132),
    'Gate':('Metal',124),'Cross':('Metal',520),'Red':('Metal',885),'Blue':('Metal',885),'Green':('Metal',885),
    'Pallet':('Timber',93),'Timber':('Timber',139),'Stack':('Timber',193),'Fuel':('Fuel',31),'Drum':('Metal',113),
    'Tent':('Cloth',166),'Gen':('Fuel',188),'Light':('Metal',210),'Cart':('Metal',257),'Car':('Fuel',266),'Wreck':('Metal',412),
    'Bike':('Metal',75),'Bin':('Metal',113),'Trash':('Cloth',60),'Bench':('Timber',111),'AC':('Metal',94),'Kiosk':('Metal',173),
    'Awning':('Cloth',65),'Cafe':('Timber',119),'Bollard':('Metal',174),'Lamp':('Metal',173),'Quay':('Metal',218),'Fish':('Timber',108),
    'Pot':('Stone',21),'Shelf':('Metal',140),'Cot':('Cloth',95),'Bed':('Timber',160),'Desk':('Timber',152),'Sink':('Metal',185),
    'Dine':('Timber',93),'Sofa':('Cloth',133),'Closet':('Timber',171),'Stove':('Metal',151)}
s=''
for line in (root/'Art/Props/catalog.md').read_text().splitlines():
    if not line.startswith('| Kit'):continue
    k,x,y,z=[i.strip() for i in line.split('|')[1:5]]
    key=k[3:]
    a,b=attrs[key]
    s+='        {TEXT("%s"),{%s,%s,%s},EStuff::%s,%d},\n'%(key,x,y,z,a,b)
(root/'Art/World/PropBounds.inl').write_text(s)
