import json
import cv2
import numpy as np
import pytesseract
from PIL import Image, ImageDraw, ImageFont

def analyze(im):
    rgb=np.array(im.convert('RGB'))
    data=pytesseract.image_to_data(im,lang='eng',config='--psm 11',output_type=pytesseract.Output.DICT)
    words=[dict(text=t,box=[data[k][i] for k in ('left','top','width','height')]) for i,t in enumerate(data['text']) if t.strip() and float(data['conf'][i])>=0]
    hsv=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV)
    mask=cv2.inRange(hsv,np.array([0,65,40]),np.array([179,255,255]))
    mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
    contours,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    regions=[list(cv2.boundingRect(c)) for c in contours if cv2.contourArea(c)>1000]
    return {'words':words,'colored_regions':regions}

def main():
    im=Image.new('RGB',(1000,700),'white'); d=ImageDraw.Draw(im)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',36)
    d.text((40,40),'Parts of a plant',font=font,fill='black')
    d.text((40,150),'Roots absorb water.',font=font,fill='black')
    d.rectangle((650,200,850,500),fill='green')
    result=analyze(im)
    result['checks']={'title_found':all(w in [x['text'] for x in result['words']] for w in ['Parts','of','a','plant']),'body_found':'Roots' in [x['text'] for x in result['words']],'colored_region_found':len(result['colored_regions'])==1 and result['colored_regions'][0]==[650,200,201,301]}
    print(json.dumps(result,indent=2)); assert all(result['checks'].values())
if __name__=='__main__': main()
