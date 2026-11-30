# Pre-scale the device mocks once (premultiplied LANCZOS), trimmed to their alpha bbox
from PIL import Image
import numpy as np, sys
Image.MAX_IMAGE_PIXELS=None
U="/mnt/user-data/uploads/Go Invest/_stage/"
W,H=int(sys.argv[1]),int(sys.argv[2])
spec={ # name: (file, target size by 'w' or 'h' as fraction of frame)
 'mac':('mac.png','w',0.60),
 'phones':('iphones.png','h',0.70),
 'display':('display.png','h',0.64),
}
for k,(f,ax,fr) in spec.items():
    im=Image.open(U+f).convert('RGBA'); bb=im.getchannel('A').point(lambda v:255 if v>2 else 0).getbbox(); im=im.crop(bb)
    if ax=='w': tw=round(W*fr); th=round(im.height*tw/im.width)
    else: th=round(H*fr); tw=round(im.width*th/im.height)
    out=im.convert('RGBa').resize((tw,th),Image.LANCZOS).convert('RGBA')
    out.save(f'L_{k}_{W}.png'); print(k,bb,out.size)
