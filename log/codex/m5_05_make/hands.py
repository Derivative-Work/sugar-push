from woman import *
def lap():
    room()
    p(grad(7,0,396,537,'1d1922','3b2836'),'M-2 548 L898 293 L1920 528 L1920 1090 L-2 1090')
    line(ink,10,'M0 511 L1141 204')
    p(grad(84,306,293,865,'503649','251b2c',ink),'M132 1092 C94 461 111 267 479 231 L1935 90 L1950 1089 Z',ink,9)
    p('6a4550','M142 509 Q162 266 445 241 L826 201 L520 261 L573 283 L291 329 Z')
    p(ink,'M230 922 L484 680 L439 357 L542 538 L1146 360 L748 1091 Z')
    line('98605a',3,'M168 385 Q260 214 731 217')
    # lap under nearer hand
    p(grad(840,446,941,1044,'503648','312137','1d1526'),'M315 1113 C274 781 436 566 795 556 L1982 550 L1911 1130 Z',night,10)
    p('56394b','M330 976 Q371 665 635 630 L653 761 L443 1040 L466 936 Z')
    p(night,'M378 999 Q510 621 694 560 L1509 591 L913 808 L1043 830 L580 1080 L756 839 L625 866 Z')
    p('402a41','M883 1123 L1920 710 L1760 899 L1877 914 L1402 1094 L1620 938 L1237 1080 Z')
    line('835465',3,'M393 865 Q456 629 665 610')
    p(rdark,'M1400 -9 L1954 -28 L1920 507 L1312 303')
    p(red,'M1576 0 L1873 0 L1762 245 Z')
def posed(x,y,a,s,h):
    """Map a control point, or a whole curve, from phalanx to palm."""
    def M(*points):
        return tuple(z for u,v in zip(points[::2],points[1::2])
                     for z in move(x,y,a,u*s,v*h))
    return M

def near_hand(clench=0,pulse=0,wide=False):
    # Far rim of the thumb, behind the index.
    p(grad(-244,-180,-233,-93,palm_mid,palm_tan,palm_dark),
      'M-111 -92 Q-193 -203 -271 -180 Q-310 -172 -350 -151 L-431 -132 C-469 -110 -414 -86 -368 -95 L-293 -110 L-231 -53 Z',ink,5)
    p(flesh,'M-432 -128 C-379 -140 -305 -175 -271 -174 C-315 -156 -394 -122 -432 -128')
    args=[(-325,-86,6,.95,.96),(-307,-22,-1,1,1.04),(-278,45,-7,1,1),(-226,107,-11,.89,.86)]
    fingers=[]
    for x,y,t,k,L in args:
        curl=clench*(.9+y*.004)+pulse*(.36+sin(y))
        tr=x,y,t-4*curl,L*(1-.065*curl),k*(1-.12*curl)
        fingers.append((posed(*tr),tr,24*curl))
    # A single silhouette. The inward curves turn back on themselves
    # in the webs instead of drawing four lines into the palm.
    s=[(788,-311),(258,-215,73,-117,26,-117),(-64,-112,-212,-146,-269,-144),
       (-316,-143,-336,-130,-358,-120)]
    for i,(m,tr,d) in enumerate(fingers):
        if i==0:
            s.append(m(-136,19))
        else:
            old=fingers[i-1][0]
            s.append((*old(-42,63),*m(-41,-21),*m(-136,19)))
        s.extend([m(-155,27,-161,45),m(-190+d*.31,111),
                  m(-204+d*.7,144,-207+d,170),m(-214+d,205,-172+d,199,-158+d,165),
                  m(-135+d*.31,122),m(-112,81)])
    s.extend([(*m(-51,41),-205,137,-162,128),
              (-65,111,21,84,109,86),(238,89,460,57,793,19)])
    with clip(s):
        box(-620,-500,1550,930,grad(-102,-128,-71,161,flesh,palm_mid,'cd855d',palm_tan))
        p(grad(-72,44,-53,145,palm_tan,palm_dark),
          'M793 -52 C567 -15 361 42 156 38 C-43 32 -206 95 -350 184 L-373 376 L800 387 Z')
        p('f6b57d','M-502 -36 Q-359 -176 -206 -152 Q-107 -141 15 -116 C-164 -96 -232 -116 -330 -85 L-500 -17 Z')
        for i,(m,tr,d) in enumerate(fingers):
            with at(*tr):
                # One curved light plane over the proximal joint.
                p(grad(-137,8,95,-67,palm_light,'f6b37b','f5ac7100'),
                  [(-162,49),(-158,24,-48,-38,-13,-39),
                   (44,-50,114,-50,166,-39),(26,-11,-44,7,-119,32),
                   (-143,44,-151,44,-162,49)])
                # The turn into shade is at the joint and follows the
                # underside around the bent fingertip.
                p(grad(-126,33,-164,179,'93563e00',palm_tan,palm_dark),
                  [(-104,37),(-133,46,-165+.27*d,101,-176+.47*d,130),
                   (-186+.77*d,157,-178+d,182,-197+d,193),
                   (-163+d,200,-157+d,166,-135+.31*d,122),
                   (-112,81),(-89,71,-72,61,-44,51),
                   (-26,16,-64,20,-104,37)])
                p(grad(-161,47,-178,157,palm_mid,palm_tan),
                  [(-161,45),(-145,32,-128,38,-132,51),
                   (-161+.31*d,101,-160+d*.5,124,-171+d,165),
                   (-182+d,189,-203+d,196,-205+d,168),(-184+d*.31,92)])
                p(palm_light,[(-158,42),(-153,37,-142,40),(-155+.22*d,56,-168+.3*d,86),(-164+.3*d,60,-158,42)])
                with at(-181+.84*d,153,-68-16*d/24,1.84):nails(0,0)
        if wide:
            with masked(grad(-96,0,39,0,'ffffff00','ffffffff')):
                box(-99,-150,153,305,grad(0,-117,0,89,'eeb17e','e69864','be7850'))
    line(ink,5,s)

def grip_hand(press=0,vibe=0,cast=False,wide=False):
    # Four curled fingers. Controls for each returning side join
    # the next finger to form a U at its base.
    fingers=[]
    for x,y,t,size in [(-121,-4,17,.80),(-56,22,10,.99),(17,44,0,1),(94,57,-10,.94)]:
        tr=x,y,t+press*(x*.038+1)+vibe*sin(x),size,size*(1-.18*press)
        fingers.append((posed(*tr),tr))
    s=[(229,-510),(61,-215,-57,-161),(-103,-132,-117,-77),
       (-128,-49,*fingers[0][0](-37,12))]
    for i,(m,tr) in enumerate(fingers):
        if i:
            a=fingers[i-1][0]
            s.append((*a(38,-28),*m(-31,-41),*m(-37,20)))
        s.extend([m(-40,56,-43,86,-41,107),m(-36,151),
                  m(-32,189,7,185,16,158),m(27,103),m(30,83,29,51,31,28)])
    s.extend([(133,49,140,-18,133,-69),(129,-105,285,-261,446,-514)])
    if cast:
        p('21152450',s)
        return
    with clip(s):
        box(-335,-560,860,960,grad(-34,-251,9,165,flesh,palm_mid,'cb825b',palm_tan))
        p(grad(41,-5,154,11,palm_tan,palm_dark),
          'M418 -535 C316 -316 71 -167 75 -56 Q83 67 97 143 L216 241 L489 -537 Z')
        p(grad(-67,-130,14,-29,palm_light,'f2af79'),
          'M-183 74 Q-128 -121 -73 -149 L92 -287 Q-34 -142 -46 -94 Q-62 -28 -138 51 Z')
        for i,(m,tr) in enumerate(fingers):
            with at(*tr):
                p(grad(-18,-68,-8,128,'ec996700',palm_mid,palm_tan),
                  'M-38 -1 Q-28 -49 6 -75 Q27 -40 29 22 L25 94 L12 156 Q-4 186 -37 165 L-42 90 Z')
                p(grad(8,-39,14,153,'a1694900',palm_tan,palm_dark),
                  'M-3 -50 Q38 -30 32 40 L27 119 Q15 178 -18 182 Q4 165 5 122 Q20 43 -3 -50')
                p(grad(-20,-85,-16,129,'f7b87e00','f9b881','f9b88100'),
                  'M-37 102 C-38 -24 -21 -66 30 -100 Q-4 -26 -8 13 C-9 42 -25 67 -37 102')
                p(grad(-25,11,-25,118,'f7b57800','f4af7733','ffc181'),
                  'M-36 37 Q-11 17 8 35 C-3 59 1 87 -16 99 Q-26 101 -35 111 Q-40 98 -36 37')
                with at(-12,144,-86,1.8,2.15):nails(0,0)
        if wide:
            with masked(grad(0,-80,0,4,'ffffffff','ffffff00')):
                box(-166,-87,330,135,grad(-116,0,133,0,'f4b57f','e1925e','a46147'))
    line(ink,5,s)
def bead(x,y,r,t):
    with at(x,y,t,r):
        p('57333c88','M1 -14 C3 -5 13 6 4 10 Q-8 14 -7 3 Z')
        p('ffb973','M1 -11 Q4 -4 5 4 Q1 12 -5 2 Z')
        line('fff2cf',2.8,'M-2 1 Q-6 8 1 8')
        oval(0,-4,1.6,2.5,cream)
def tremble(f):
    t=f-5905
    v=key(t,(0,.63),(9,1),(18,.49),(24,.8),(33,.28),(43,.17),(51,.84),(60,.48))
    press=key(t,(0,.07),(5,0),(14,.58),(20,.28),(29,1),(34,.94),(39,1),(46,.64),(55,.21),(60,.17))
    curl=key(t,(0,0),(7,.08),(15,.67),(20,.43),(32,1),(39,.91),(49,.13),(54,.44),(60,.21))
    a=.62*shake(t)
    b=.62*shake(t-.9)
    exhale=step(t,7,25)-step(t,36,55)
    x=1090+33*press+8*v*a
    y=548+23*exhale-7*v*b
    up=step(t,53,62)
    with at(-86*step(t,-4,59),-52*step(t,0,65),0,1+.086*step(t,-3,61)):
        lap()
        with at(676,816,-12-press*5,1+press*.4,1):
            p('694052','M-142 161 L23 -29 L-83 55 L-8 -67 L78 -42 Z')
            p(night,'M-126 198 L47 -51 L-22 64 L70 -22 Z')
            line('754654',3,'M-12 97 L142 -28')
        with at(x,y,-5+1.16*v*b+2.4*press,1.28):
            near_hand(curl,.13*v*a)
            if t>=20:
                d=step(t,17,48)
                bead(-203-75*d,-87+141*d,1.64+.5*(1-step(t,20,24)),-15)
        with at(x+51+34*press+8*v*b+65*up, y-162+57*press-5*a*v-90*up,6-9*press+.6*v*a,1.39):
            with at(-16,26):grip_hand(press,1.4*v*b,True)
            grip_hand(press,1.4*v*b)
        if 11<t<20:
            d=(t-11)/9
            bead(798+55*d,-32+510*d*d,1.76,3)

