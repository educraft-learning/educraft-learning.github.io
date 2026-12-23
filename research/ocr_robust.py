import json, time, random, platform
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, features
import PIL, pytesseract

def distance(a,b):
    r=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        n=[i]
        for j,y in enumerate(b,1): n.append(min(n[-1]+1,r[j]+1,r[j-1]+(x!=y)))
        r=n
    return r[-1]

def main():
    assert features.check('raqm'), 'Arabic shaping required'
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',42)
    samples={'eng':['Roots absorb water from soil.','Leaves help plants make food.'],'ara':['تمتص الجذور الماء من التربة','تحتاج النباتات إلى الضوء والماء']}
    rows=[]
    for lang,lines in samples.items():
        for expected in lines:
            im=Image.new('L',(1200,220),255)
            ImageDraw.Draw(im).text((60,65),expected,font=font,fill=0,direction='rtl' if lang=='ara' else 'ltr')
            rng=random.Random(42)
            noise=im.copy(); noise.putdata([max(0,min(255,p+rng.randint(-35,35))) for p in im.getdata()])
            variants={'clean':im,'tilt_5':im.rotate(5,fillcolor=255),'blur_2':im.filter(ImageFilter.GaussianBlur(2)),'low_contrast':ImageEnhance.Contrast(im).enhance(.25),'noise':noise}
            for name,img in variants.items():
                t=time.perf_counter(); actual=pytesseract.image_to_string(img,lang=lang,config='--psm 7').strip(); elapsed=time.perf_counter()-t
                rows.append(dict(lang=lang,variant=name,expected=expected,actual=actual,cer=distance(expected,actual)/len(expected),seconds=round(elapsed,4)))
    print(json.dumps(dict(platform=platform.platform(),pillow=PIL.__version__,tesseract=str(pytesseract.get_tesseract_version()),rows=rows),ensure_ascii=False,indent=2))
if __name__=='__main__': main()
