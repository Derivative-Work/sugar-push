"""Draw and check the six shots. Call from run.sh to also encode the movie."""
from wide import *
from PIL import ImageChops
import argparse
import subprocess,json,multiprocessing
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
dest=Path(out)
png=dest/'frames'
first,last=5782,6269
cuts=(5782,5905,5966,6047,6128,6209)
shots=(sit,tremble,call,pair,countshot,invitation)
selection=[
    (5784,5801,5837,5900),
    (5906,5926,5941,5964),
    (5970,5989,6006,6041),
    (6051,6078,6087,6105),
    (6167,6172,6184,6188),
    (6212,6227,6238,6267)]
def numeral(im,f):
    count=1 if f<6188 else 2
    age=f-(6172 if count==1 else 6188)
    h=key(age,(0,484),(5,439),(9,447),(16,443))
    d=ImageDraw.Draw(im)
    d.text((288,h),str(count),anchor='mm',font=jost(320,510),fill='#fdf4e3')
def make_frame(f):
    init()
    idx=sum(f>=n for n in cuts)-1
    shots[idx](f)
    im=result()
    if idx==2:caption(im)
    if idx==4 and f>=6172:numeral(im,f)
    if idx==5:
        with Image.open(given+'hand/%d.png'%f) as hand:
            assert hand.mode=='RGBA' and hand.size==(W,H)
            if hand.getbbox() and hand.getbbox()[3]+138>H:
                raise ValueError("cropped hand")
            im.paste(hand,(0,138),hand)
    return im
def render(f):
    make_frame(f).save(png/f'{f}.png',compress_level=3)
    return f
def sheet():
    w,h=640,360
    margin=12
    im=Image.new('RGB',(w*4+5*margin,h*6+7*margin),'#100d16')
    for i,row in enumerate(selection):
        for j,f in enumerate(row):
            with Image.open(png/f'{f}.png') as a:
                im.paste(a.resize((w,h),Image.Resampling.LANCZOS),(margin+j*(w+margin),margin+i*(h+margin)))
    im.save(dest/'sheet.png')
def check_motion():
    # Measurements in drawing coordinates, before the camera move.
    spans=[('S','E',163),('E','A',136),('F','D',148),('D','B',125),
           ('nearhip','knee',282),('knee','nearfoot',279),
           ('farhip','rear',274),('rear','farfoot',256)]
    for f in range(5782,5905):
        joints=pose(f-5782)
        for a,b,n in spans:
            if abs(math.dist(joints[a],joints[b])-n)>1e-6:
                raise ValueError(f'{a} to {b} changes length at {f}')
    init()
    for f in range(6047,6128):
        left,right=[dancer(f-6047,d) for d in (-1,1)]
        if left[0]!=(400,272) or right[0]!=(1538,356):
            raise ValueError(f'lace detached at {f}')
        together=math.dist(left[-1],right[-1])<11
        if together != (6087<=f<=6106):
            raise ValueError(f'laces at {f}')
def check():
    files=sorted(png.glob('*.png'))
    if files!=[png/f'{i}.png' for i in range(first,last+1)]:
        raise RuntimeError("unexpected frame list")
    for file in files:
        with Image.open(file) as im:
            if im.mode!='RGB' or im.size!=(W,H):
                raise RuntimeError(file)
            im.verify()
    cap=jost(53,410).getbbox('H')
    assert cap[3]-cap[1]>=26
    for f in range(5966,6047):
        with Image.open(png/f'{f}.png') as frame:
            region=frame.crop((112,90,906,263))
            if f==5966: reference=region
            if ImageChops.difference(region,reference).getbbox():
                raise ValueError(f'caption area changed at {f}')
    for f in range(6128,6209):
        with Image.open(png/f'{f}.png') as frame:
            light=frame.crop((130,215,450,680)).convert('L').point(lambda p:255 if p>220 else 0).getbbox()
            n=0 if not light else 1 if light[2]-light[0]<=90 else 2
            if n!=int(f>=6172)+int(f>=6188):raise ValueError(f'count at {f}')
def video_check():
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(dest/'bridge.mp4')],timeout=30))
    v=info['streams'][0]
    for k,val in dict(width=W,height=H,codec_name='h264',r_frame_rate='30/1',avg_frame_rate='30/1',nb_frames='488',sample_aspect_ratio='1:1').items():
        if v[k]!=val:raise RuntimeError((k,val,v[k]))
    if abs(float(v['duration'])-488/30)>0.000001:
        raise RuntimeError(('duration',v['duration']))
    print('Verified 488 frames, 1920x1080, 30 fps, H.264.')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--verify',action='store_true')
    args=ap.parse_args()
    if args.verify:
        video_check()
    else:
        check_motion()
        png.mkdir(exist_ok=True)
        with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context("fork")) as pool:
            for n in pool.map(render,range(first,last+1),chunksize=3):
                if n in cuts:print('Drawing from',n,flush=True)
        check()
        sheet()

