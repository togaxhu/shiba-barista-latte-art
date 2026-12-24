import os, math, random
from PIL import Image, ImageDraw, ImageFilter
S=2; W=1024*S
def C(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def main():
    random.seed(7); im=Image.new("RGB",(W,W),C("#f7e3c3")); d=ImageDraw.Draw(im,"RGBA")
    # cafe wall, window, lamps, shelves
    d.rectangle([0,0,W,700*S],fill=C("#ffe9c9"))
    d.rounded_rectangle([60*S,70*S,430*S,470*S],40*S,fill=C("#bfe3e0"),outline=C("#7a4a2b"),width=14*S)
    d.line([245*S,70*S,245*S,470*S],fill=C("#7a4a2b"),width=10*S); d.line([60*S,270*S,430*S,270*S],fill=C("#7a4a2b"),width=10*S)
    d.ellipse([120*S,110*S,210*S,200*S],fill=C("#fff3a6"))
    for x in (620,820):
        d.line([x*S,0,x*S,110*S],fill=C("#5b3a24"),width=6*S)
        d.polygon([(x-70)*S,190*S,(x+70)*S,190*S,(x+35)*S,105*S,(x-35)*S,105*S],fill=C("#2f6f6a"))
        d.ellipse([(x-28)*S,175*S,(x+28)*S,225*S],fill=(255,214,120,220))
    d.rounded_rectangle([590*S,300*S,970*S,470*S],24*S,fill=C("#3d2b23"))
    for i,y in enumerate((340,385,430)):
        d.rounded_rectangle([625*S,y*S,(900-i*55)*S,(y+16)*S],8*S,fill=C("#f4d8a8"))
    # counter
    d.rectangle([0,720*S,W,W],fill=C("#8a5632")); d.rectangle([0,700*S,W,745*S],fill=C("#5f3a22"))
    for x in range(0,1024,128): d.line([x*S,745*S,x*S,W],fill=C("#744628"),width=5*S)
    # Shiba body + apron (behind counter)
    d.ellipse([300*S,430*S,700*S,800*S],fill=C("#d98a3d"))
    d.polygon([390*S,560*S,610*S,560*S,660*S,760*S,340*S,760*S],fill=C("#2f6f6a"))
    d.rectangle([390*S,540*S,610*S,590*S],fill=C("#245a56"))
    d.ellipse([455*S,640*S,545*S,720*S],fill=C("#f7e3c3"))  # apron pocket badge
    d.ellipse([485*S,660*S,515*S,695*S],fill=C("#8a5632"))
    # ears
    d.polygon([330*S,300*S,380*S,120*S,480*S,240*S],fill=C("#c9742e"),outline=C("#7a4a2b"))
    d.polygon([670*S,300*S,620*S,120*S,520*S,240*S],fill=C("#c9742e"),outline=C("#7a4a2b"))
    d.polygon([365*S,270*S,395*S,175*S,450*S,240*S],fill=C("#f2b8a0"))
    d.polygon([635*S,270*S,605*S,175*S,550*S,240*S],fill=C("#f2b8a0"))
    # head
    d.ellipse([300*S,190*S,700*S,590*S],fill=C("#e39a4a"))
    d.ellipse([360*S,360*S,640*S,590*S],fill=C("#fff1dc"))  # cream cheeks/muzzle
    d.ellipse([430*S,430*S,570*S,560*S],fill=C("#fff8ec"))
    # focused eyes looking down-right, brows, nose, tongue of concentration
    for cx in (425,575):
        d.ellipse([(cx-42)*S,350*S,(cx+42)*S,425*S],fill=C("#2b1c14"))
        d.ellipse([(cx+8)*S,375*S,(cx+30)*S,400*S],fill=(255,255,255))
        d.arc([(cx-55)*S,300*S,(cx+55)*S,370*S],200,340,fill=C("#7a4a2b"),width=11*S)
    d.ellipse([465*S,465*S,535*S,515*S],fill=C("#2b1c14"))
    d.arc([450*S,490*S,550*S,565*S],15,165,fill=C("#7a4a2b"),width=8*S)
    d.rounded_rectangle([540*S,525*S,590*S,585*S],20*S,fill=C("#f28ba8"),outline=C("#c95f7d"),width=4*S)
    for cx in (365,635): d.ellipse([(cx-45)*S,445*S,(cx+45)*S,500*S],fill=(244,150,130,130))
    # left paw steadying saucer, right paw + pitcher pouring
    d.ellipse([250*S,690*S,390*S,790*S],fill=C("#e39a4a"),outline=C("#b96f2c"),width=5*S)
    # cup foreground right-center
    d.ellipse([470*S,800*S,820*S,875*S],fill=C("#e8e2d6"))  # saucer
    d.rounded_rectangle([520*S,720*S,780*S,855*S],45*S,fill=C("#ffffff"),outline=C("#cbb99f"),width=6*S)
    d.arc([740*S,745*S,845*S,835*S],-75,85,fill=C("#ffffff"),width=28*S)
    d.ellipse([535*S,725*S,765*S,790*S],fill=C("#b97845"))  # coffee surface
    # latte art heart + rosetta leaves
    d.ellipse([600*S,735*S,650*S,775*S],fill=C("#fff3dc")); d.ellipse([650*S,735*S,700*S,775*S],fill=C("#fff3dc"))
    d.polygon([605*S,760*S,695*S,760*S,650*S,800*S],fill=C("#fff3dc"))
    # pitcher tilted above cup, paw gripping
    d.polygon([700*S,500*S,860*S,545*S,815*S,690*S,675*S,640*S],fill=C("#c9d4d8"),outline=C("#7d929c"))
    d.polygon([675*S,640*S,620*S,665*S,700*S,690*S],fill=C("#aebfc6"))  # spout
    d.arc([790*S,530*S,905*S,660*S],-80,95,fill=C("#7d929c"),width=20*S)
    d.ellipse([790*S,585*S,900*S,685*S],fill=C("#e39a4a"),outline=C("#b96f2c"),width=5*S)
    for i in range(3): d.arc([(815+i*24)*S,610*S,(850+i*24)*S,665*S],0,180,fill=C("#b96f2c"),width=5*S)
    # milk stream spout -> heart
    d.line([635*S,670*S,650*S,745*S],fill=C("#fff8ec"),width=13*S)
    d.ellipse([638*S,735*S,662*S,758*S],fill=C("#fff8ec"))
    # short steam curls clear of face/pitcher + beans + sparkles
    for x in (555,745):
        pts=[((x+16*math.sin(t/30))*S,(705-t)*S) for t in range(0,70,8)]
        d.line(pts,fill=(255,255,255,170),width=8*S)
    d.polygon([655*S,300*S,680*S,345*S,630*S,345*S],fill=C("#7fc8e8"))  # concentration sweat drop
    d.ellipse([630*S,330*S,680*S,375*S],fill=C("#7fc8e8"))
    for _ in range(26):
        x,y=random.randint(40,980),random.randint(900,990)
        d.ellipse([x*S,y*S,(x+26)*S,(y+17)*S],fill=C("#5b3a24")); d.arc([x*S,y*S,(x+26)*S,(y+17)*S],20,160,fill=C("#2e1d12"),width=3*S)
    for x,y in [(250,600),(900,250),(150,560),(930,720)]:
        d.polygon([(x)*S,(y-28)*S,(x+8)*S,(y-8)*S,(x+28)*S,y*S,(x+8)*S,(y+8)*S,x*S,(y+28)*S,(x-8)*S,(y+8)*S,(x-28)*S,y*S,(x-8)*S,(y-8)*S],fill=C("#f2b544"))
    im=im.resize((1024,1024),Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2,percent=80))
    os.makedirs("/output",exist_ok=True); im.save("/output/entry.png",optimize=True)
if __name__=="__main__": main()
