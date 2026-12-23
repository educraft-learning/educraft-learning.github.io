import json, time
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import pytesseract
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',32)
expected='Roots absorb water from soil.\nLeaves help plants make food.\nFlowers help many plants reproduce.'
im=Image.new('L',(850,300),255); ImageDraw.Draw(im).multiline_text((35,35),expected,font=font,fill=0,spacing=20)
variants={'clean':im,'tilt':im.rotate(7,fillcolor=255),'blur':im.filter(ImageFilter.GaussianBlur(2)),'small':im.resize((425,150)),'faint':im.point(lambda p: 170+p*0.25)}
rows=[]
for name,img in variants.items():
 for method,processed in [('raw',img),('contrast_upscale',ImageOps.autocontrast(img).resize((img.width*2,img.height*2)))]:
  t=time.perf_counter(); actual=pytesseract.image_to_string(processed,lang='eng',config='--psm 6').strip(); rows.append(dict(variant=name,method=method,actual=actual,exact=actual==expected,seconds=round(time.perf_counter()-t,3)))
print(json.dumps(dict(expected=expected,rows=rows),indent=2))
