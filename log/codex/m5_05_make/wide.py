from hands import *
from shoes import *
def ballroom():
    room()
    # wall and faded gilt inlay
    box(0,0,W,734,grad(0,0,1800,640,'281d29','1d1922','34212c','1d1922'))
    for i in range(-1,5):
        with at(95+445*i,0):
            box(6,-164,25,886,'140f1c')
            box(31,-164,5,886,'442936')
            box(38,-164,2,886,'291925')
            box(54,-164,1,814,'51313a')
            line('472a36',3,'M73 -170 L73 569 Q137 569 137 626 L339 626 Q341 569 405 569 L405 -170')
            line('412533',2,'M99 -170 L99 540 L171 606 L304 606 L381 540 L381 -180')
    box(0,654,W,82,'160f1d')
    box(0,660,W,6,'402734')
    box(0,672,W,3,'2b1c2c')
    p('110d1994','M-4 147 L1190 -174 L-1 481 Z M-1 510 L1264 -174 L1611 -174 L-2 724')
    p(grad(1390,-80,0,780,'ca5e3722','ff925600'),'M1660 -170 L1943 -170 L391 713 L-188 722 Z')
    for i in [113,558,1448,1893]:
        with at(i,161):
            box(-166,-166,332,332,sun(-3,0,160,'fa804135','ed603200'))
            p(ink,'M-26 -39 L0 79 L25 -36')
            p('855043','M-30 -68 L-10 1 L8 1 L32 -68 L17 -44 L1 -63 L-11 -45')
            p(grad(0,-66,0,1,'eb9958','9a4836'),'M-18 -46 L-5 0 L5 0 L16 -47 L4 -33 L0 -63 L-6 -31')
            p(cream,'M-1 -55 L-3 -26 L3 -29 Z')
            line('865044',2,'M-3 9 L0 42')
    box(0,720,W,360,grad(0,720,0,1080,'211a28','332636','29232f'))
    for x in range(-3200,4070,442):
        X=720+.23*(x-720)
        line('1e1825',2.5,[(X,720),(x,1080)])
    for y in [731,762,804,870,974]:
        box(0,y,W,2,'201827')
        box(0,y+2,W,1,'52303b')
    p(grad(660,724,880,1063,'743b3922','be5e3328'),'M320 722 L906 722 L1698 1080 L212 1080')
    p('171220','M1049 855 L1705 801 L1930 781 L1921 933 L1653 945 L1628 922 L1150 955 L961 931 Z')
    p('1b1321','M1122 955 L1752 981 L1950 965 L1803 933 Z')
    p('49303a','M389 1027 L1008 918 L1326 1080 L271 1080')
    with at(0,0,-6):
        box(-200,926,1320,232,grad(0,933,0,1134,'8af3e100','8af3e121','8af3e100'))
    slot([(-50,1025),(-50,1079),(962,910),(961,926)])
def pole(a,b,lit):
    line(night,24,[a,b])
    line('916963' if lit else '493849',17,[a,b])
    line('f9c486' if lit else '87605a',4,[(a[0]-5,a[1]),(b[0]-5,b[1])])
    with at(*b):
        box(-15,-20,30,26,ink,5)
        line('6e4850',2,'M-12 -5 L11 -5')
def chair():
    for i in [-1,0]:
        with at(i*99,i*42):
            pole((1532,405),(1223,909),not i)
            pole((1250,655),(1494,910),not i)
            oval(1366,775,12,12,'432e3d',night,3)
            oval(1363,772,5,5,'e5ae74')
    line(night,16,'M1127 822 L1227 866 M1392 806 L1498 847')
    line('946259',4,'M1127 817 L1228 861 M1393 801 L1496 843')
    p('352634','M1150 600 L1343 589 L1460 646 L1458 661 L1253 671 L1144 621 Z',night,5)
    p('a56552','M1145 601 L1368 595 L1459 645 L1250 651 Z')
    line('f2b779',4,'M1149 609 L1250 656 L1456 650')
    line('100d16',20,'M1434 364 L1531 407')
    line('805150',11,'M1434 364 L1531 407')
    p('513343','M1444 376 Q1492 376 1548 408 L1500 492 Q1439 460 1396 462 Z',night,6)
    p('765050','M1446 379 Q1485 376 1542 408 L1511 462 L1518 412 Z')
    oval(1517,419,5,5,'af7660',ink,2)
    line('daa06b',4,'M1441 374 Q1493 374 1548 406 L1502 486')
def bag():
    with at(1578,896,-3):
        oval(83,12,145,19,'120e19')
        line(night,18,'M19 -105 C8 -265 146 -244 137 -114')
        line('995047',4,'M13 -110 C4 -267 141 -240 131 -112')
        p('4d2436','M-29 -22 L-11 -122 L170 -130 L203 -103 L211 4 L22 17 Z',night,5)
        p('251927','M25 -102 L192 -109 L212 -1 L18 14 Z',night,5)
        p('6e2b39','M-8 -124 L173 -132 L202 -102 L89 -10 L24 -86 Z',ink,4)
        p('993c3c','M1 -120 L170 -129 L193 -109 L38 -108 L103 -95 L56 -90 Z')
        line('dc8755',2,'M-12 -117 L23 -88 L186 -98 M-6 -114 L-23 -27')
        line(ink,17,'M46 -89 C40 -269 240 -165 172 -99')
        line('d57148',3,'M40 -101 C40 -254 239 -170 174 -106')
        for x in [48,170]:box(x-7,-103,13,21,gold,3,night,3)
        box(78,-36,31,17,gold,4,night,3)
        line(cream,3,'M82 -33 L95 -33')
def top(fold=0):
    # local coordinates from pelvis
    p(grad(-130,-230,60,-115,rhigh,red,rdark),'M-96 -213 Q-70 -253 -26 -246 L40 -226 Q86 -187 62 -85 L70 -66 L63 -39 L86 -3 L-81 6 L-98 -47 L-87 -76 Q-139 -122 -110 -170 Z',night,4)
    p(skin,'M-96 -211 Q-75 -241 -30 -252 L32 -232 Q4 -231 -34 -197 Q-66 -176 -96 -211 Z',ink,3)
    p(shadow,'M-82 -221 L-49 -248 L8 -244 L22 -231 L-25 -218 L-28 -208 Z')
    p(rdark,'M-113 -128 Q-71 -84 -13 -151 L-68 -77 L-99 -50 L-83 -83 Z M-55 -67 L50 -143 L66 -38 L-15 -28 L7 -45 Z')
    p('ff8047','M-100 -194 L-75 -179 L-108 -153 Z M-91 -52 L-11 -104 L-69 -52 L-46 -54 L-79 -38 Z')
    with at(0,fold):p('9c2436','M-77 -1 L-89 -30 L-38 -48 L-45 -36 L66 -56 L64 -31 Z')
    with at(-fold*.4,fold):p('f2583b','M-69 -30 L-23 -25 L47 -44 L13 -25 L-49 -8 Z')
def arm(S,E,A,T,far=False):
    a,b=S
    x,y=E
    r=30 if far else 34
    h=19 if far else 22
    palette=('75453d','bf7954','e5a674') if far else ('995642',skin,flesh)
    # Ink the outside of the entire arm. Let the flexor line start
    # inside the shape instead of putting a hinge at the elbow.
    for contour in (True,False):
        a,b=S
        edge=ink if contour else None
        with at(a,b,math.degrees(atan2(y-b,x-a))):
            l=hypot(x-a,y-b)
            p(grad(0,-r,4,r,*palette),[(0,-r),(l*.48,-r*1.12,l*.64,-h*.82,l,-h),(l+26,-h,l+28,h,l,h),(l*.68,h,l*.52,r*1.23,0,r),(-r*1.22,r,-r*1.53,-r,0,-r)],edge,3)
            p(palette[2],[(-23,8),(-15,r+7,l*.42,r-4,l-14,h-3),(l*.45,r-9,l*.38,r*.5,-23,8)])
            p(palette[0],[(13,-r+1),(l*.71,-h+3,l-8,-h),(l-29,3),(l-33,-6)])
        # The cross section at the wrist turns with the hand.
        a,b=A
        with at(a,b,T-90 if far else T):
            u,v=move(0,0,90-T if far else -T,x-a,y-b)
            l=hypot(u,v)
            cs,sn=u/l,v/l
            def q(along,cross):
                return along*cs-cross*sn,along*sn+cross*cs
            w=17.6
            s=[(-1,-w),(26,-w,*q(l*.66,-h*1.33),*q(l,-h)),
               (*q(l+27,-h),*q(l+29,h),*q(l,h)),
               (*q(.65*l,h*1.12),27,w,-1,w)]
            tone=grad(*q(.5*l,h),*q(.5*l,-h),*palette)
            p(tone,s,edge,3)
            with clip(s):
                p(palette[0],[(5,w),(*q(l*.68,15),*q(l*.86,8)),q(l+22,14),q(l+10,h+4),q(l*.4,h)])
                p(palette[2],[(8,-17),(*q(.71*l,-h-5),*q(l,-h+4)),q(.59*l,-11)])
                with masked(grad(0,0,35,0,'ffffffff','ffffff00')):
                    box(-1,-43,41,90,grad(0,-18,0,18,*(
                        ('e0a377','cd8256','925744') if far else ('eeb17e','e69864','be7850'))))
    if not far:
        with at(a,b,T,.17):
            with at(-40,13):
                with clip('M-700 -400 L41 -400 L41 333 L-700 333'):near_hand(wide=True)
def reach(B,r,t):
    with at(*B,r,.141,.233):
        with at(-9,78):
            with clip('M-300 -80 L202 -80 L235 307 L-300 310'):
                with tint('42233722'):
                    p(palm_dark,'M85 -32 Q156 64 172 138 Q158 188 121 151 L63 49 Z',ink,10)
                    grip_hand(key(t,(0,.1),(14,.66),(21,.38),(34,.82),(58,.48),(78,.25),(84,.83),(95,.23),(122,.17)),wide=True)
def limb(root,end,a,b,side):
    """The two links meet at the intersection of their reach circles."""
    x,y=root
    u,v=end
    d=hypot(u-x,v-y)
    if not abs(a-b)<d<a+b:raise ValueError((root,end,d,a,b))
    r=(a*a-b*b+d*d)/(2*d)
    k=side*sqrt(a*a-r*r)
    return x+(u-x)*r/d+(v-y)*k/d,y+(v-y)*r/d-(u-x)*k/d
def trousers(hx,hy,k,j,dip,far):
    # rounded knee, grain of fabric carried from cuff to waist
    x=1056 if far else 1116
    a=x-33
    y=792 if far else 849
    h=hx+6
    v=hy+25
    l=hypot(h-k,v-j)
    t=atan2(v-j,h-k)
    nx,ny=-sin(t),cos(t)
    ux,uy=cos(t),sin(t)
    def q(u,w):return k+ux*u+nx*w,j+uy*u+ny*w
    def hip(u,w):return h+u,v+w
    r=52 if far else 58
    w=47 if far else 54
    col=grad(k-63,j-67,k+46,j+182,*(['352538','26192d','191323'] if far else ['663d4e','37253a','211727']))
    radius=r*4/3*math.tan((pi/2+t)/4)
    st=[(a-w,y-5),(k-r+9,j+105,k-r,j),
        (k-r,j-radius,*q(-radius,-r),*q(0,-r)),
        (*q(l*.35,-r-5),*q(l*.7,-56),*hip(-44,-66)),
        (*hip(8,-77),*hip(54,-66),*hip(78,-23)),
        (*hip(91,18-dip),*q(l-5,76-dip),*q(l-37,66-dip)),
        (*q(l*.65,68-dip),*q(l*.27,r-4),k+54,j+53),
        (k+50,j+95,a+w,y), (a+6,y+8,a-w,y-5)]
    p(col,st,night,4.5)
    with clip(st):
        p(ink,[q(-1,37),(*q(l*.52,11),*q(l*.69,57),*hip(9,35)),hip(56,4),hip(34,26),hip(113,-32),hip(73,79),q(48,70),(a+53,y),(a+8,y-109),(k+14,j+80)])
        p('553248' if far else '754557',[(k-r+3,j+7),(k-r+3,j-radius,*q(-radius,-r+3),*q(0,-r+3)),q(l*.79,-55),q(6,-37),q(72,-27),(k-29,j-19),(k-17,j-15),(k-44,j+71)])
        p('4a3045',[(a-w,y),(k-r+17,j+65),(k-r+26,j+93),(a-20,y-80),(a+15,y-45),(a-26,y-54),(a-8,y)])
        line('503347' if far else '905363',2,[(a-w+11,y-15),(k-r+12,j+67,k-r+11,j),(k-r+12,j-35,*q(10,-39)),q(l*.64,-40)])
        line('814956',2,[(a-w,y-21),(a,y-10,a+w,y-16)])
        p(ink,[hip(-122,-45),hip(-77,-2),hip(-51,-14),hip(25,8),hip(-20,-47)])
def sit(f=5884):
    t=f-5782
    push=step(t,36,122)
    settle=1-step(t,4,31)
    with at(-154*push,-59*push+126*settle,0,1+.13*push):
        box(0,-180,W,182,grad(0,0,1800,640,'281d29','1d1922','34212c','1d1922'))
        sit_pose(t)
def sit_pose(t):
    ballroom()
    chair()
    bag()
    draw_pose(t,pose(t))
def pose(t):
    # stop the fall on the seat, then slide weight back onto the ischia
    x=key(t,(0,1134),(4,1120),(12,1215),(19,1323),(25,1356),(37,1346),(55,1363),(82,1352),(122,1351))
    y=key(t,(0,322),(4,312),(12,368),(17,496),(19,556),(21,565),(26,550),(32,556),(49,555),(70,556),(122,556))
    dip=(y-556)*step(t,18.4,19)+5*step(t,10,19)
    nearhip=x+6,y+25
    farhip=x-58,y-3
    nearfoot,farfoot=(1083,859),(1023,799)
    knee=limb(nearhip,nearfoot,282,279,-1)
    rear=limb(farhip,farfoot,274,256,-1)
    lean=key(t,(0,-13),(4,-9),(12,-30),(20,-35),(23,-39),(39,-15),(53,-6),(61,-8),(84,-25),(96,-22),(112,-24),(122,-22))
    lift=key(t,(0,0),(16,-4),(23,19),(29,-5),(40,-1),(55,-9),(71,3),(76,-.5),(82,8),(94,1),(108,-4),(122,-1))
    scale=1-lift/230
    turn=key(t,(0,-10),(6,-13),(16,-18),(22,-25),(27,-39),(44,1),(54,15),(60,11),(70,-5),(76,-8),(88,-29),(97,-20),(119,-23))
    angle=key(t,(0,12),(6,7),(14,17),(22,34),(27,50),(33,20),(41,-17),(52,-3),(60,-21),(69,2),(81,18),(90,36),(98,15),(106,24),(122,22))
    hair=key(t,(0,1),(15,-3),(21,4),(28,8),(34,-3),(41,2),(58,1),(82,-2),(93,3),(102,0))
    op=key(t,(0,.88),(14,.76),(19,.06),(22,0),(31,.4),(37,.69),(48,0),(62,0),(73,.92),(85,.44),(100,.75),(122,.58))*blink(t,92)
    lip=key(t,(0,1),(13,0),(22,7),(31,3),(47,5),(58,13),(71,2),(91,0),(122,1))
    S=move(x,y,lean,7,-207*scale)
    F=move(x,y,lean,-61,-221*scale)
    J=move(x,y,lean,-37,-292*scale)
    n=step(t,89,121)
    # The near palm lands on the knee, fingers curving around the cap.
    ax=key(t,(0,1026),(6,1003),(13,1011),(17,1055),(21,1104),(30,1106),
           (43,1102),(53,1141),(68,1123),(91,1110),(122,1110))+1.3*n*shake(t)
    ay=key(t,(0,367),(5,341),(12,443),(15,488),(20,516),(24,520),
           (32,520),(46,522),(62,524),(77,523),(89,524),(122,523))+1.7*n*shake(t+4)
    A=ax,ay
    E=limb(S,A,163,136,1)
    # Her other forearm floats partway up. The elbow stays down.
    bx=key(t,(0,938),(5,916),(11,909),(15,927),(19,988),(23,1030),(30,1057),
           (38,1073),(55,1103),(68,1100),(77,1085),(92,1137),(105,1140),(122,1140))
    by=key(t,(0,335),(5,311),(12,379),(17,444),(21,478),(27,483),
           (38,487),(56,489),(71,490),(83,439),(93,467),(122,468))
    B=bx,by
    D=limb(F,B,148,125,1)
    bend=key(t,(0,29),(5,40),(12,51),(17,71),(21,68),(32,57),(49,56),(70,50),(83,73),(91,41),(99,24),(122,24))
    return locals()
def draw_pose(t,frame):
    x,y,dip,knee,rear,lean,scale,turn,angle,hair,op,lip,S,F,J,n,A,E,B,D,bend=(
        frame[name] for name in "x y dip knee rear lean scale turn angle hair op lip S F J n A E B D bend".split())
    for i,(k,j) in [(-1,rear),(0,knee)]:
        if i==0:arm(F,D,B,bend,True)
        with at(1116+60*i,927+60*i,0,.326):
            shin()
            oxford(.6*step(t,11,18)*sin(t*.61)*max(0,1-(t-17)/27))
        trousers(x+64*i,y+28*i,k,j,dip,i<0)
    if t<82:reach(B,bend,t)
    # neckline stays attached while the head bends
    with at(x,y,lean,1,scale):
        top(key(t,(0,0),(16,-4),(21,4),(26,-1),(43,0),(62,-1),(82,3),(91,1),(122,-1)))
        p(shadow,'M-92 -202 Q-69 -237 -90 -286 L-2 -305 Q-15 -248 27 -224 L-23 -215 L-45 -198 Z',ink,2)
        p(wine,'M-82 -245 L-86 -280 L-20 -299 L-44 -248 Z')
        p(skin,'M-80 -230 L-46 -201 L-86 -209 Z')
    with at(*J,turn,.312):
        # Eyes find the line first, head settles a few frames later.
        look=step(t,62,69)-step(t,78,84)
        lower=step(t,77,83)-step(t,101,111)
        face(op,gx=-3-9*look+6*lower,gy=7+2*look+6*lower,
             brow=7+4*look-2*lower,lip=lip,ring=angle,lag=hair,turn=-5*look)
    tt=key(t,(0,-62),(9,-38),(13,-23),(17,3),(20,10),(29,4),(37,8),(55,1),(72,6),(98,11),(122,8))
    arm(S,E,A,tt+n*shake(t))
    if t>=82:reach(B,bend,t)
