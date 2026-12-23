from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

def main():
    im=Image.new("RGB",(1000,700),"white")
    d=ImageDraw.Draw(im)
    font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",32)
    d.text((30,20),"Parts of a plant",font=font,fill="black")
    d.line((500,470,500,180),fill="green",width=18)
    d.ellipse((320,180,500,270),fill="green")
    d.ellipse((500,250,680,340),fill="green")
    for x in (400,450,550,600):
        d.line((500,470,x,560),fill="brown",width=8)
    for label,xy,target in [("Leaves",(720,190),(650,280)),("Stem",(720,370),(500,380)),("Roots",(720,510),(560,530))]:
        d.text(xy,label,font=font,fill="black")
        d.line((xy[0]-10,xy[1]+20,*target),fill="black",width=3)
    d.text((30,630),"Roots absorb water from soil.",font=font,fill="black")
    im.save(Path("plant-001.png"))
if __name__=="__main__": main()
