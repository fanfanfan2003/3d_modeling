"""Make a frame index and silent review movie for a completed sequence."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from shutil import which
import os
import json
import subprocess
import sys


def main(target, source, expected):
    target, source = Path(target),Path(source)
    data = json.loads((target/'frames.json').read_text(encoding='utf-8'))
    path = json.loads((source/'cameras.json').read_text())
    if len(data)!=int(expected) or [x['key'] for x in path]!=[x['frame'] for x in data]:
        raise ValueError('Incomplete camera sequence')
    warnings = [row for row in data if row['review']]
    (target/'cameras.json').write_text(json.dumps(path,ensure_ascii=False,indent=1)+'\n',encoding='utf-8',newline='\n')
    cols,w,h = 4,356,200
    rows = (len(data)+cols-1)//cols
    canvas = Image.new('RGB',(cols*(w+12)+12,rows*(h+44)+12),'#102326')
    canvas_draw = ImageDraw.Draw(canvas)
    if os.name=='nt':
        font = ImageFont.truetype(str(Path(os.environ['WINDIR'])/'Fonts/msyhbd.ttc'),14)
    else:
        font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',14,index=2)
    for i,frame in enumerate(data):
        x,y = 12+(i%cols)*(w+12),12+(i//cols)*(h+44)
        im = Image.open(target/(frame['frame']+'.jpg'))
        canvas.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        line = f"{frame['frame']}   {frame['distance_m']:.2f} m    {frame['review']}"
        canvas_draw.text((x,y+h+3),line,fill='#ffbe73' if frame['review'] else '#bbdcd8',font=font)
    canvas.save(target/'index.jpg',quality=90,subsampling=0)
    print(len(data),'frames,',len(warnings),'for review')
    ffmpeg = os.environ.get('IMAGEIO_FFMPEG_EXE') or which('ffmpeg')
    if ffmpeg:
        # The clip is for scrubbing positions. Frame time is not a surveyed walking speed.
        subprocess.run([ffmpeg,'-v','error','-y','-framerate',str(min(12,max(3,len(data)//7))),
                        '-i',str(target/'%04d.jpg'),'-frames:v',str(len(data)),
                        '-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2',
                        '-an','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',
                        '-movflags','+faststart',str(target/'review.mp4')],check=True)


if __name__=='__main__':
    main(*sys.argv[1:])
