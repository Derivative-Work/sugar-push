from ink import *
ox='731f33'
darkox='3d1729'
leather='b63834'
vanilla='ffdea4'
bone='d49670'
lace='ffe9bc'
def string(st,w=6):
    line(ink,w+4,st)
    line(lace,w,st)
def eyelet(x,y,s=1):
    oval(x,y,9*s,9*s,gold,ink,2*s)
    oval(x,y,5*s,5*s,ink)
def bow(tilt=0,side=0):
    with at(0,0,tilt):
        string('M-2 2 C-43 -56 -119 -34 -92 -19 Q-62 -3 -2 2 C68 -54 113 -12 77 -5 Q47 2 0 0')
        if side>=0:string('M0 0 Q-51 -3 -87 39 L-104 49',5)
        if side>=0:line(gold,6,'M-102 48 L-117 57')
        if side<=0:string('M1 0 C31 13 26 63 73 75',5)
        if side<=0:line(gold,6,'M71 74 L85 80')
        oval(0,1,11,8,lace,ink,2,-25)
def oxford(bounce=0):
    # profile, rear heel edge is contact point
    p(night,'M-136 -69 L-127 -1 L-8 -1 L0 -48 L-12 -83 Z',ink,4)
    p(ox,'M-128 -51 L-12 -45 L-13 -15 L-119 -25 Z')
    line('b76544',2,'M-121 -38 L-59 -35')
    p(ink,'M-512 -42 Q-515 -7 -447 -4 L-288 -2 C-210 -2 -197 -41 -128 -36 L-6 -30 L-1 -79 Z',ink,4)
    p(bone,'M-511 -37 Q-508 -9 -290 -20 C-215 -23 -196 -55 -131 -49 L-4 -45 L-5 -37 L-135 -42 C-199 -44 -213 -12 -291 -11 Q-512 -2 -511 -37')
    body='M-510 -47 C-508 -101 -414 -87 -337 -119 Q-272 -143 -208 -201 Q-193 -217 -173 -214 L-155 -194 Q-100 -147 -35 -198 Q-25 -211 -15 -196 C-10 -149 7 -106 -4 -58 Q-37 -50 -138 -56 C-206 -59 -217 -28 -303 -25 Q-437 -18 -500 -32 Q-515 -35 -510 -47 Z'
    p(grad(-277,-195,-241,-30,vanilla,'eabd8a','925159'),body,night,5)
    with clip(body):
        p('ffdb9b','M-423 -104 L-317 -63 L-320 -94 L-252 -65 L-270 -156 Z')
        p('ad6a5b','M-359 -111 L-305 -74 L-332 -117 L-306 -98 L-313 -142 Z')
        p(grad(-446,-101,-426,-18,leather,ox,darkox),'M-548 0 L-546 -108 L-388 -133 Q-375 -82 -362 -78 Q-320 -51 -296 -56 Q-318 -30 -271 -2 Z',ink,3)
        p(grad(-244,-191,-178,-74,leather,ox,darkox),'M-335 -147 L-192 -240 L-134 -211 L-57 -206 L-10 -239 L40 -37 L-7 -14 L-26 -74 Q-33 -161 -57 -159 Q-97 -142 -134 -152 Q-158 -44 -210 -9 L-258 12 Q-217 -70 -278 -117 Z',ink,3)
        p('b94338','M-276 -140 L-193 -211 L-184 -199 L-246 -145 L-207 -92 Z')
        line('ae6857',1.85,'M-156 -158 Q-165 -75 -222 -34 M-46 -174 Q-20 -153 -16 -80 M-381 -116 Q-361 -61 -306 -64')
        for i in range(9):
            oval(-376+7*i,-96+5*i-.26*i*i,2,2,night)
        for i in range(11):
            oval(-167-i*2-.34*i*i,-147+i*10,2,2,night)
        p('ff8553','M-502 -59 Q-489 -85 -419 -87 L-445 -74 Q-483 -73 -502 -59')
        p(cream,'M-488 -71 Q-463 -83 -446 -80 L-472 -72 Z')
        p('f9a159','M-313 -28 L-214 -46 L-286 -26 Z')
    line('fca063',3,'M-509 -55 Q-493 -81 -428 -90 L-354 -110')
    for i in range(4):
        x,y=-265+21*i,-130-17*i
        eyelet(x,y,.78)
        string([(x,y),(x-18,y-20,x-40,y-8)],5)
    with at(-242,-179,-18,.88):bow(bounce)
def hem(sway=0,ankle=0):
    # cropped trousers, ankle
    with at(-6,0,ankle):shin()
    with at(0,0,sway):trouser()
def shin():
    p(grad(-178,-245,-25,-245,skin,rose,shadow),'M-156 -360 Q-151 -248 -185 -193 L-152 -164 L-71 -148 L-35 -180 Q-64 -256 -37 -380 Z',ink,4)
    p(shadow,'M-160 -239 L-73 -201 L-78 -169 L-41 -187 L-53 -296 L-152 -290 Z')
def trouser():
        p(grad(-226,-460,14,-460,'49324a','291e33','151120'),'M-190 -820 L48 -820 L-9 -380 L16 -260 Q-111 -240 -207 -277 L-193 -393 L-218 -478 Z',ink,5)
        p('604154','M-208 -512 L-151 -302 L-177 -328 L-177 -268 L-204 -279 L-190 -387 Z')
        p(ink,'M-101 -689 L-20 -544 L-83 -639 L-14 -322 L-29 -348 L-16 -268 L-133 -260 L-73 -283 Z')
        p('38253b','M-88 -487 L-44 -333 L-68 -357 Z')
        line('80505c',2,'M-192 -701 L-185 -462 L-158 -341 L-161 -286')
        line('9a5860',1.6,'M-204 -295 Q-113 -258 0 -277')
def boards():
    box(0,0,W,H,grad(0,0,0,H,'211c29','302737','29232f'))
    for x in range(-1700,2600,394):
        line('211925',3,[(x+900,0),(x,1080)])
    for i in [230,570,957]:line('211925',3,[(0,i),(1920,i)])
def countshot(f):
    t=f-6128
    boards()
    box(0,0,W,402,grad(0,0,0,402,'1d1922','211927'))
    box(0,353,W,42,ink)
    box(0,354,W,3,'493043')
    p('191422','M0 681 L1920 615 L1920 779 L0 734')
    line('50384b',26,'M1902 -45 L1562 661')
    line('bb6a57',6,'M1885 -45 L1548 638')
    box(1528,623,57,61,night,8)
    with at(1463,700,0,1.42):
        with tint("150f2196"):
            hem(sin(t*.115)*1.7)
            oxford()
    p('130e1b','M380 975 L819 915 L1867 875 L1959 888 L1950 1002 L661 996 Z')
    p('453043','M0 971 L459 942 L813 1080 L0 1080')
    box(0,675,774,405,sun(172,957,410,'8af3e134','8af3e100'))
    slot([(-40,939),(-40,991),(461,930),(441,968)])
    # contact frames t=44,60. Shoes, ankle and calf have different arcs.
    th=key(t,(0,0),(26,0),(32,2),(38,11.6),(40,11.8),(42,7.3),(44,0),(47,.6),(49,.1),(55,15.5),(56,15.8),(58,10.3),(60,0),(63,.93),(66,0),(80,0))
    kick=key(t,(0,0),(10,-1.65),(19,2.45),(27,-1.45),(37,2),(44,-2.6),(51,2.2),(58,1.2),(61,-3),(67,1),(74,-.25),(80,0))
    lace_lag=key(t,(0,0),(16,3),(24,-2),(30,2),(39,-8),(43,5),(46,-8),(49,4),(55,-9),(60,9),(62,-11),(66,6),(71,-2),(78,1),(80,.2))
    oval(1340,944,249,12,night)
    contact=1-sat(th/16)
    oval(745+124*(1-contact),941,186+117*contact,7+11*contact,'0c0916')
    with at(1530,944,0,2.10):
        with at(-8,0,th):
            with at(8,0):shin()
        with at(th*3.68,-th*1.19+kick*3,kick):trouser()
        with at(-8,0,th):
            with at(8,0):oxford(lace_lag)
    if t>=44:
        age=t-44 if t<60 else t-60
        if age<7:
            with at(476,920):
                for a in [-35,-16,6]:
                    with at(0,0,-a):
                        d=29+age*18
                        r=78-10*age
                        p(cream,[(-d,-5),(-d-r,-2),(-d,6)])
def top_shoe(side=1,sway=0):
    # local origin at bow
    body='M-191 -193 Q-192 -297 -121 -364 C-50 -408 118 -381 140 -313 C173 -209 137 -79 170 18 C204 112 243 181 206 342 C175 475 102 532 -5 531 C-162 517 -223 390 -210 229 Q-209 154 -170 39 Z'
    p(night,'M-200 -185 Q-143 -300 124 -278 L226 177 C269 410 129 601 -38 553 Q-257 510 -218 208 Z',ink,8)
    line(bone,7,'M-199 396 Q-104 573 45 534 Q181 510 220 327')
    p(grad(-218,190,217,170,'81505a',bone,vanilla,'d79769','703848'),body,ink,7)
    with clip(body):
        p('a76255','M-206 108 L-103 170 L-200 240 L-128 178 L-147 196 L-50 161 L164 186 L44 163 L72 136 L141 170 L60 32 Z')
        p(grad(-183,296,163,490,leather,'a62931',ox,darkox),'M-225 231 C-50 331 -111 208 0 236 C78 234 64 331 240 226 L206 516 L-60 576 L-244 467 Z',ink,6)
        line('d16d4a',3,'M-211 224 C-72 302 -104 207 -3 222 C93 218 55 309 240 206')
        p('d24534','M-183 282 Q-108 316 -89 299 L-49 305 L-83 322 L-51 356 L-165 385 L-97 364 L-180 406 Z')
        p('ff8a53','M-200 337 Q-156 441 -14 483 Q-165 480 -200 337')
        p(cream,'M-172 406 Q-150 436 -86 462 Q-140 454 -172 406 M-68 470 L-50 474 L-61 476 Z')
        for i in range(-12,13):oval(i*16,273+30*sin(i*pi/16)**2,3.1,3.1,ink)
        for i in range(12):
            theta=i*pi/6
            oval(-8+34*cos(theta),365+31*sin(theta),4.3,4.3,ink)
        p(grad(-168,-52,131,83,ox,leather,darkox),'M-223 -403 L204 -402 L206 -46 Q127 59 100 161 L-106 161 Q-133 4 -215 -51 Z',ink,5)
        p(ink,'M-48 -125 L-28 138 L17 138 L45 -82 Z')
        line('e36d4a',2.3,'M-188 -43 Q-119 49 -100 152 L94 152 Q124 42 184 -36')
    p(grad(-157,-271,113,-172,skin,rose,shadow),'M-145 -470 L-123 -157 Q-17 -36 118 -159 L122 -467 Z',ink,6)
    p(grad(-271,-345,203,-335,'473049','302339',night),'M-302 -757 L177 -790 L218 -238 Q114 -205 28 -237 Q-138 -256 -230 -203 Z',night,8)
    p('694153','M-278 -643 L-164 -293 L-136 -342 L-124 -245 L-223 -210 Z')
    p(ink,'M15 -638 L-52 -265 L84 -240 L37 -299 L148 -531 L13 -368 Z')
    line('a55e60',3,'M-226 -236 Q-142 -275 32 -254 L203 -250')
    for i in range(5):
        x=64+2*i
        y=-37+41*i
        for u in [-x,x]:eyelet(u,y,1.25)
        if i>0:
            string([(-x,y),(2,y-28,x-2,y-41)],11)
            string([(x,y),(4,y-38,-x+2,y-41)],11)
        else:string([(-x,y),(0,-18,x,y)],10)
    with at(0,-35,-10+sway,1.54):bow(0,side)
def pair(f):
    t=f-6047
    k=.078*step(t,0,50)-.04*step(t,55,80)
    with at(-k*960,-k*472,0,1+k):both(t)
def both(t):
    boards()
    p('171220','M231 830 L57 658 L329 -102 L1918 -16 L1940 576 L1582 1021 L1307 895 L1667 324 Z')
    p('362938','M0 879 L1636 1080 L0 1080')
    with at(0,920,-4.8):
        box(-22,-105,1460,228,grad(0,-94,0,100,'8af3e100','8af3e129','8af3e100'))
    slot([(-5,893),(-5,943),(1337,791),(1357,825)])
    with at(388,305,19,1):top_shoe(1,3*sin((t+2)*.21))
    with at(1534,395,7,1.11):top_shoe(-1,-4*sin((t-4)*.23))
    duet(t)
def dancer(t,side):
    # Signed distances from centre, heights above the sloping edge of the slot.
    skirt=side<0
    def pos(x,h):
        X=960+side*x
        return X,887-102*(X+5)/1342-h
    def bend(ax,ay,bx,by):
        return (*pos(ax,ay),*pos(bx,by))
    def k(*a):return key(t,*a)
    phase=t if skirt else t+.88*sin(.19*(t-40))
    def weight(*a):return key(phase,*a)
    # One step towards centre. Settle into the joined hands before pushing away.
    s=weight((17,246),(28,233),(32,216),(40,91),(43,76),(48,144),
             (54,241),(58,260),(63,243),(70,204),(79,236))
    h=weight((17,400),(27,445),(33,402),(38,421),(43,380),
             (49,406),(55,458),(59,449),(64,414),(71,434),(79,409))
    j=weight((17,223),(28,197),(32,179),(39,126),(44,109),
             (49,147),(56,202),(60,209),(65,195),(71,173))
    z=weight((17,257),(27,292),(33,249),(38,267),(43,224),
             (49,251),(55,293),(59,287),(64,250),(71,276))
    if not skirt:
        h+=19
        z+=6
        j+=8
    sh,hip=pos(s,h),pos(j,z)
    # The free arm is also the length of lace from the bow.
    knot=(400,272) if skirt else (1538,356)
    a=step(t,1,16) if skirt else step(t,5,18)
    b=1-step(t,72,80)
    arc=a*b
    w=sin(.225*(t-8))
    e=lerp(332,s+91,arc)
    g=lerp(342,h-65+21*w,arc)
    elbow=pos(e,g)
    if skirt:
        tail=[knot,(476,363-123*arc,540,472-303*arc+31*w,*elbow)]
    else:
        tail=[knot,(1471,386-27*arc,1396,525-286*arc+42*w,*elbow)]
    free=[elbow,(*pos(s+72,g-20),*pos(s+21,h-16),*sh)]
    # One stroke. Out and back on the very same points at each fork.
    # On return to the shoe we undo the same path from its free end.
    start=16 if skirt else 18
    def end(u):return 81.8-.61*u
    def grow(u,v):
        return step(t,u,v)*(1-step(t,end(v),end(u)))
    strand=portion(tail,.48+.52*arc)
    def along(path,u,v,back=False):
        pct=grow(u,v)
        if pct<=0:return
        pts=portion(path,pct)
        strand.extend(pts[1:])
        if back:strand.extend(reversed(pts[:-1]))
    along(free,start,start+3)
    # Loop of the head tips in on approach, floats after the shoulders on release.
    nod=weight((24,18),(31,7),(38,-17),(43,-22),(49,-8),(56,15),(61,22),(67,-13))
    if not skirt:nod-=8
    def local(x,y):
        return pos(s+x+nod*y/105,h+y)
    head=[sh,local(0,22),(*local(57,36),*local(49,118),*local(-3,118)),
          (*local(-62,118),*local(-58,38),*local(0,22)),sh]
    along(head,start+3,start+10,grow(start+3,start+10)<1)
    curve=-22 if skirt else 23
    spine=[sh,(*pos((s+j)*.5+curve,(h+z)*.5),*hip)]
    turn=len(strand)-1
    along(spine,start+3,23)
    hip_index=len(strand)-1
    if grow(23,24)>0:
        # Inside foot steps to the line, outside foot takes the returning weight.
        inside=weight((25,108),(30,95),(38,20),(49,20),(58,78),(62,78),(68,126))
        rise=weight((30,0),(34,68),(38,0),(49,0),(54,40),(58,0),(62,0),(65,45),(68,0))
        outside=weight((32,268),(39,268),(44,232),(50,270),(63,270),(69,252))
        kick=weight((30,0),(36,0),(42,1),(50,0),(60,0),(67,1),(73,0))
        if not skirt:
            kick*=.26
            outside-=51
        lift=kick*98
        # A sweep in the skirt lags behind the direction change.
        if skirt:
            sweep=weight((22,-35),(31,-12),(40,28),(45,29),(53,-30),(59,-21),(67,27))
            l=(j+105+sweep,z-70+sweep*.77)
            r=(j-103+sweep,z-69-sweep*.77)
            control=(j+sweep,z-36)
            def hempt(f):
                return tuple(x*(1-f)**2+2*y*f*(1-f)+w*f*f for x,y,w in zip(l,control,r))
            L,R=hempt(.34),hempt(.72)
            lmid=tuple(x*.66+y*.34 for x,y in zip(l,control))
            rmid=tuple(x*.28+y*.72 for x,y in zip(control,r))
            centre=hempt(.53)
            mid=(2*centre[0]-(L[0]+R[0])/2,2*centre[1]-(L[1]+R[1])/2)
            along([hip,bend(j+64,z+7,*l),bend(*lmid,*L)],23,26)
            outside_anchor,inside_anchor=pos(*L),pos(*R)
        else:
            outside_anchor=inside_anchor=hip
        front_knee=lerp(j,inside,.58)-37-rise*.57
        front_h=z*.51+rise*.94
        heel=inside+42
        back_knee=lerp(j,outside,.44)-48*kick-6
        back_h=z*.49+lift*.27
        if skirt:
            # The knees extend from the moving skirt hem and never from inside it.
            back_h=min(L[1]-42,back_h)
            front_h=min(R[1]-50,front_h)
            back_knee=max(L[0]-62,back_knee)
            back=[outside_anchor,bend(L[0]+3,lerp(L[1],back_h,.54),back_knee,back_h),
                  pos(outside,lift+4+kick*30),pos(outside+42-kick*73,lift)]
            front=[inside_anchor,bend(R[0]-5,lerp(R[1],front_h,.72),front_knee,front_h),
                   pos(heel,rise+3+rise*.38),pos(inside,rise)]
            along(back,26,30,True)
            along([outside_anchor,bend(*mid,*R)],26,27)
            along(front,27,31,True)
            along([inside_anchor,bend(*rmid,*r),bend(j-55,z+6,j,z)],27,29)
        else:
            back=[outside_anchor,bend(j+29,back_h+62,back_knee,back_h),
                  pos(outside,lift+5+kick*57),pos(outside+38-kick*8,lift)]
            front=[inside_anchor,bend(j-32,front_h+63,front_knee,front_h),
                   pos(heel,rise+3+rise*.38),pos(inside,rise)]
            along(back,23,29,True)
            along(front,23,31,True)
        # If part of the hem is still paying out, wind back along it to the waist.
        if skirt and grow(27,29)<1:
            strand.extend(strand[hip_index:-1][::-1])
    strand.extend(strand[turn:hip_index][::-1])
    # Both aglets occupy exactly the same point from 6087 through 6106.
    gap=k((23,52),(30,38),(34,49),(38,25),(40,0),(59,0),(64,115),(72,137))
    hand_height=k((23,404),(30,464),(36,413),(40,412),(43,392),
                  (49,469),(54,457),(58,436),(62,458),(67,412),(72,345))
    flex=k((23,47),(29,32),(33,53),(40,100),(43,102),(48,88),(53,18),
           (58,11),(61,32),(67,85),(72,113))
    ex=lerp(gap,s,.54)+flex*(.08 if skirt else .19)
    ey=lerp(hand_height,h,.5)-flex
    reach=[sh,bend(lerp(s,ex,.56)+6,lerp(h,ey,.56)-3,ex,ey),
           bend(lerp(ex,gap,.46)-5,lerp(ey,hand_height,.46)-3,gap,hand_height)]
    along(reach,25,31)
    return strand
def duet(t):
    partners=[dancer(t,d) for d in (-1,1)]
    for colour,width in [(ink,15),(lace,11)]:
        for thread in partners:line(colour,width,thread)
    for thread in partners:
        x,y=thread[0]
        oval(x,y,16,12,lace,ink,3,-26)
        x,y=thread[-1]
        for a,b in thread[-2::-1]:
            d=hypot(x-a,y-b)
            if d>=16:
                line(gold,11,[(x,y),(x+(a-x)*16/d,y+(b-y)*16/d)])
                break
