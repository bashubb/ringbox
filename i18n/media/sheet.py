import sys
from PIL import Image
d=sys.argv[1]; names=sys.argv[2].split(","); out=sys.argv[3]
ims=[Image.open(f"{d}/{n}.png").convert("RGB") for n in names]
h=900; ims=[i.resize((round(i.width*h/i.height),h)) for i in ims]
c=Image.new("RGB",(sum(i.width for i in ims)+10*len(ims),h),(200,200,200)); x=0
for i in ims: c.paste(i,(x,0)); x+=i.width+10
c.save(out)
