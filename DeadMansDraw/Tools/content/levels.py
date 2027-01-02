"""Every place in the game. Units are world pixels; y is up; flat ground is y=0. Jumps clear about 60 up and 95 across."""
import random
LV={}
SKY={'desert':['bg_desert_far:.06:70','bg_desert_mid:.16:62','bg_desert_near:.34:50'],'town':['bg_desert_far:.06:72','bg_town_mid:.26:62'],'red':['bg_red_far:.06:72','bg_red_mid:.17:64','bg_red_near:.36:50'],'canyon':['bg_canyon_far:.06:66','bg_canyon_mid:.18:56','bg_canyon_near:.38:40'],
     'ridge':['bg_ridge_far:.05:70','bg_ridge_mid:.16:64','bg_ridge_near:.34:44'],'ghost':['bg_ghost_far:.06:72','bg_ghost_mid:.18:62','bg_ghost_near:.36:50'],'cave':['bg_cave:.5:0']}
DOOR=dict(b_saloon=0,b_hotel=-3,b_bank=-2,b_store=-3,b_gunsmith=21,b_sheriff=-32,b_doctor=23,b_barber=-25,b_church=0,b_cabin=-26,b_g_saloon=0,b_g_church=0,b_stable=0,mine=0,cave=0,b_g_bank=12,b_g_store=-2)
class Level:
    def __init__(s,id,name,region,w,ground,look,terrain=None,sky='warm',music='',amb='amb_wind',weather=('clear','wind'),safe=False,dark=0,room=''):
        s.id=id; s.terrain=terrain or [(0,0),(w,0)]; s.w=w; s.o=[]; s.busy=[]; LV[id]=s
        s.f=dict(displayName=name,region=region,sky=sky,ground=ground,music=music,ambience=amb,room=room,interior=bool(room),safe=safe,left=0,right=w,darkness=dark,layers=[] if room else SKY[look],weather=list(weather))
    def y(s,x):
        t=s.terrain
        if x<=t[0][0]: return t[0][1]
        for a,b in zip(t,t[1:]):
            if a[0]<=x<=b[0]: return a[1] if b[0]-a[0]<.01 else a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
        return t[-1][1]
    def add(s,type,id='',x=0,y=None,w=0,h=0,data='',cond='',flip=False,order=0):
        s.o.append(dict(type=type,id=id,x=round(x,1),y=round(s.y(x) if y is None else y,1),w=w,h=h,flip=flip,order=order,data=data,cond=cond)); return s
    def keep(s,a,b): s.busy.append((a,b))
    def prop(s,id,*xs,**k):
        for x in xs: s.add('prop',id,x,**dict(dict(order=-60),**k)); s.keep(x-25,x+25)
        return s
    def house(s,id,x,to=None,label='Enter',cond='',locked='Locked.',spawn='door',w=90,name=None):
        for d in(-w,w): assert abs(s.y(x+d)-s.y(x))<2,(s.id,id,'uneven ground')
        s.add('building',id,x); s.keep(x-w-12,x+w+12)
        if to: dx=x+DOOR[id]; s.add('door','',dx,data='|'.join([to,label,spawn,locked]),cond=cond); s.add('spawn','d_'+(name or to),dx)
        return s
    def cover(s,id,*xs,**k):
        for x in xs: s.add('cover',id,x,**k); s.keep(x-30,x+30)
        return s
    def solid(s,id,x,w,h,mat='dirt',**k): s.add('solid',id,x-w/2,s.y(x),w,h,mat,**k); s.keep(x-w,x+w); return s
    def plat(s,kind,w,*at,**k):
        for x,y in at: s.add('platform',f'plat_{kind}_{w}',x,y,w=w,**k)
        return s
    def ladder(s,x,y,h): return s.add('ladder','',x,y,h=h)
    def spawn(s,id,x,y=None): return s.add('spawn',id,x,y)
    def exit(s,side,to,spawn,cond=''): return s.add('exit','',18 if side=='L' else s.w-18,w=44,data=to+'|'+spawn,cond=cond)
    def door(s,x,to,label,spawn,cond='',locked='Not yet.',prop=None,y=None):
        if prop: s.prop(prop,x,order=-70,y=y)
        return s.add('door','',x,y,data='|'.join([to,label,spawn,locked]),cond=cond)
    def npc(s,id,x,w=0,data='',cond='',flip=False,order=0,y=None): return s.add('npc',id,x,y,w=w,data=data,cond=cond,flip=flip,order=order)
    def foe(s,id,x,tags='',w=60,cond='',flip=True,y=None): return s.add('enemy',id,x,y,w=w,data=tags,cond=cond,flip=flip)
    def beast(s,id,*xs,cond=''): [s.add('animal',id,x,cond=cond) for x in xs]; return s
    def trig(s,x,cmds,cond='',w=40,again=False,h=0): return s.add('trigger','',x,w=w,h=h,data='|'.join(cmds) if isinstance(cmds,(list,tuple)) else cmds,cond=cond,flip=again)
    def look(s,id,x,label,text,sprite='',cond='',w=0,y=None,order=0): return s.add('inspect',id,x,y,w=w,data=label+'|'+text+('|'+sprite if sprite else ''),cond=cond,order=order)
    def use(s,x,label,cmds,sprite='',cond='',w=0,y=None): return s.add('use','',x,y,w=w,data=label+'|'+cmds+('|'+sprite if sprite else ''),cond=cond)
    def chest(s,x,loot,cond='',y=None,flip=False): return s.add('chest','',x,y,data=loot,cond=cond,flip=flip)
    def pick(s,id,x,n=1,y=None,cond=''): return s.add('pickup',id,x,y,w=n,cond=cond)
    def land(s,id,x,name,w=160,y=0): return s.add('landmark',id,x,y,w=w,data=name)
    def light(s,x,y,r=130,c='warm',night=False): return s.add('light',c,x,y,w=r,flip=night)
    def scatter(s,ids,gap,seed,order=-80,front=()):
        R=random.Random(seed); x=30
        while x<s.w-20:
            x+=R.uniform(.5,1.5)*gap
            if x>s.w-20 or any(a<x<b for a,b in s.busy) or abs(s.y(x-10)-s.y(x+10))>14 or s.y(x)<-40: continue
            f=front and R.random()<.25; s.add('prop',R.choice(front if f else ids),x,s.y(x)-(2 if f else 0),order=150 if f else order-R.randrange(12),flip=R.random()<.5)
        return s
GRASS=('grass0','grass1','grass2'); DES=('cactus0','cactus1','cactus2','rock0','rock1','bush','grass0','grass1','grass2','deadtree0','skull'); RIDGE=('pine0','pine1','pine2','pine1','fern0','fern1','fern2','rockg0','rockg1','bushg','stump'); DEAD=('deadtree0','deadtree1','deadtree2','grass0','grass1','rockg0','bush','skull')
DC,GT,BR,DM,RR='Dusty Creek','Ghost Town','Blackwater Ridge',"Deadman's Canyon",'Red Rock Desert'

# ---------------------------------------------------------------- Dusty Creek
L=Level('dusty_outskirts','The Outskirts',DC,2700,'dirt','desert',[(0,6),(430,6),(520,0),(900,0),(980,14),(1320,14),(1400,0),(1560,0),(1640,26),(1800,26),(1900,0),(2700,0)],music='mus_desert')
L.spawn('start',160).spawn('west',90).spawn('east',2600).spawn('ridge',1490).exit('L','ghost_town','east','md:grave').exit('R','dusty_creek','west').land('potters_field',200,"Potter's Field",300)
L.prop('grave0',60).prop('grave1',118).prop('grave3',160).prop('grave1',290,flip=True).prop('grave0',345).prop('deadtree2',30,order=-90).prop('deadtree1',405,order=-90).prop('lamp',250).prop('fence',470,order=-50)
L.look('headstone',208,'Read the stone','NATHANIEL ROOK~PLOT NINETEEN. PAID IN FULL.~No dates. Whoever ordered it was in a hurry, or did not care to know.','grave2')
L.trig(185,'tip {Left} and {Right} to move. {Interact} to read, open and talk.','m:grave',w=90)
L.solid('rock1',580,46,24).trig(520,'tip {Jump} to jump. Hold it to jump higher.','m:grave')
L.plat('wood',96,(700,46)).plat('wood',64,(800,92)).pick('bandage',800,2,y=94).trig(690,'tip {Dodge} to roll. Nothing touches you in the middle of it.','m:grave',w=60)
L.cover('crate',905).cover('barrel',930).trig(880,['dialogue diggers'],'m:grave',w=36).prop('fire_0',1120,order=5).prop('tent',1230).prop('bedroll',1165).cover('log',1040,h=22,w=46).cover('crate_big',1290,h=42)
L.foe('outlaw',1100,'q_diggers story',w=30,cond='m:grave').foe('outlaw',1210,'q_diggers story',w=40,cond='m:grave').chest(1260,'grave_page:1,money:14,ammo_rev:10').prop('wagon',1360,order=-75)
L.door(1480,'blackwater','Ridge trail','trailhead',prop='signpost').prop('watertower',1720,order=-75).ladder(1720,26,112).add('platform','',1720,138,w=64).pick('tonic',1712,1,y=140).pick('dynamite',1732,2,y=140)
L.look('cc_body',1840,'Look closer','Flattened grass, an old stain. This is where they found Billy Crane.~Shot from behind, from no more than ten feet. His own gun was still strapped down.~Pressed in the mud, a neat square heel. Nobody works cattle in a boot like that.','',cond='m:crane_case',w=40)
L.prop('windmill',2010,order=-85).house('b_house2',2200).prop('fence',2080,2330,order=-50).cover('hay',2390).prop('trough',2290).npc('townsman',2260,60,cond='day').beast('deer',1620)
L.look('lonely_1',2530,'A small grave','No name, just a tin cup on a stick. Somebody left flowers here, a long time ago.~You find yourself pulling the weeds.','grave3').scatter(DES,95,3,front=GRASS)

L=Level('dusty_creek','Dusty Creek',DC,3560,'dirt','town',music='mus_town',amb='amb_town',weather=('clear','clear','wind','rain','storm'))
L.exit('L','dusty_outskirts','east').exit('R','red_rock','west').spawn('west',90).spawn('trailhead',170).spawn('title',1190).spawn('east',3460).spawn('canyon',3370).land('dusty_creek_sign',150,'Dusty Creek')
L.prop('signpost',60).house('b_house1',290,w=72).house('b_barber',480,w=68).house('b_sheriff',690,'sheriff','Sheriff',w=88).house('b_doctor',900,'doctor','Doctor',w=78).house('b_store',1130,'store','General store',w=108)
L.house('b_saloon',1500,'saloon','The Last Call',w=138).house('b_hotel',1810,'hotel','Hotel',w=118).house('b_bank',2070,'bank','Land office',w=98).house('b_gunsmith',2310,'gunsmith','Hollis & Son',w=88).house('b_church',2560,w=78).house('b_stable',2850,'stable','Stable',w=142).house('b_house3',3120,w=78)
L.prop('well',1300,order=-40).prop('hitch',1390,1640,2170,order=-30).prop('trough',1700,2960,order=-35).prop('lamp',385,790,1010,1330,1670,1940,2185,2430,2680,3020,order=-45).prop('windmill',3260,order=-85).prop('bush',2640,3210).prop('watertower',590,order=-310)
L.cover('barrel',398,1246,2405,3030).cover('crate',1268,2428).cover('crate_big',1000,h=42).cover('hay',2720).cover('wagon',3320,w=110,h=40).prop('poster',772,order=-44)
L.look('town_notice',772,'Read the notices','WANTED, in a dozen different hands. Somebody has drawn a moustache on Black Jack Mercer, which already had one.~At the bottom: DECEASED. N. ROOK. NO CLAIMANTS. Signed, E. Moss, Undertaker.','',y=0)
L.door(3390,'deadmans_canyon','Canyon road','trailhead',prop='signpost').door(2436,'range_yard','Shooting yard','door',prop=None)
L.npc('townsman2',1180,90,cond='day').npc('townswoman',1400,110,cond='day').npc('kid',1330,120,cond='day md:missing_boy').npc('kid',1330,120,cond='day !m:missing_boy !md:missing_boy !f:toby_gone').npc('preacher',2560,70,cond='day').npc('tully',1620,70,cond='!f:duel_tully').npc('townsman',2120,140,data='townsman',cond='night !m:raid')
L.door(3215,'boot_hill','Boot Hill road','west',prop='signpost').npc('sheriff',860,40,data='sheriff',cond='m:raid').cover('wagon_broken',1420,w=100,h=40,cond='m:raid').cover('crate_big',1560,h=42,cond='m:raid').cover('barrel',1100,cond='m:raid')
L.look('lonely_2',2660,'A child\'s stone','It says only ROSE. The moss has been scraped off with a thumbnail, more than once.','grave3').scatter(('grass0','grass1','bush','rock0'),120,5,front=GRASS)

L=Level('range_yard','The Shooting Yard',DC,980,'dirt','desert',music='mus_town',amb='amb_wind')
L.exit('L','dusty_creek','d_range').spawn('door',90); LV['dusty_creek'].spawn('d_range',2436)
L.prop('fence',180,300,420,order=-50).cover('crate',250).npc('ruth',170,data='ruth').use(300,'Shoot the gallery (40 seconds)','target 1',sprite='ammobox').use(520,'The circuit board','circuit',sprite='poster').use(345,'Shoot it harder','target 3',cond='f:range_gold').plat('wood',96,(620,60),(760,92)).cover('hay',560).cover('barrel',820).prop('hay',900).prop('deadtree0',950,order=-90).look('range_board',230,'Chalk board','BEST OF THE DAY: R. AMES. BEST OF THE WEEK: R. AMES.~Underneath, smaller: T. BRIGGS (would have won, sun in eyes)','').scatter(GRASS,70,8)

def room(id,name,region,px,room,**k): l=Level(id,name,region,px/2,'dirt','desert',sky='none',room=room,weather=('clear',),**dict(dict(safe=True,amb=''),**k)); l.spawn('door',64); return l
def leave(l,to,spawn): l.exit('L',to,spawn); l.light(14,40,90,'warm'); return l
L=leave(room('saloon','The Last Call',DC,1920,'room_saloon',music='mus_saloon',amb='amb_saloon'),'dusty_creek','d_saloon')
L.prop('barshelf',250,order=-60).npc('odalys',250,60,order=4).prop('bar',250,order=20).prop('chandelier',440,y=168,order=-40).prop('chandelier',760,y=168,order=-40).prop('rug',520,order=-70).prop('table',470,660,order=-20).prop('chair',430,order=-22).prop('chair',512,order=-22,flip=True).prop('piano',800,order=-30).prop('stove',905,order=-30)
L.npc('silas',580,20,data='silas').npc('townsman2',640,cond='night',data='townsman2').npc('townswoman',700,cond='night',flip=True).npc('trapper',745,cond='night !m:widow_trail',data='trapper',flip=True).npc('calloway',380,data='calloway',cond='!f:duel_calloway m:crane_case')
L.use(660,'Sit in ($2 table)','poker 2',cond='night').use(660,'Sit in ($2 table)','poker 2',cond='day').use(470,'High table ($10)','poker 10',cond='money>150')
L=leave(room('hotel','Thorne\'s Hotel',DC,1400,'room_hotel',music='mus_saloon'),'dusty_creek','d_hotel')
L.npc('hotelier',180,order=4).prop('counter',180,order=20).use(232,'Read the register','dialogue register').prop('rug',330,order=-70).prop('chandelier',330,y=168,order=-40).prop('bed',500,620,order=-30).prop('cabinet',560,order=-40).prop('chair',400,order=-30)
L.look('cc_ticket',560,'Search the cabinet','A glove box, silk, initialled B.C. Inside, one glove. The right.~Folded under it: a stage ticket to Abilene, bought the day before Billy Crane was shot. He knew he would be leaving.','',cond='m:crane_case')
L=leave(room('sheriff','Sheriff\'s Office',DC,1320,'room_sheriff'),'dusty_creek','d_sheriff')
L.npc('sheriff',250,30,order=4,cond='!m:raid').prop('desk',290,order=20).prop('cell',520,order=-50).prop('gunrack',400,y=44,order=-60).prop('stove',610,order=-40).prop('poster',140,y=34,order=-60).use(140,'Bounty board','bounty',cond='md:dead_man')
L.look('cell_wall',520,'Scratched in the brick','Nineteen tallies, then the word SOON. Then nineteen more.')
L=leave(room('doctor','Doctor Webb\'s',DC,1200,'room_doctor'),'dusty_creek','d_doctor')
L.npc('doctor',240,40,cond='!m:cards').prop('desk',200,order=-20).prop('cabinet',300,order=-40).prop('bed',430,order=-30).prop('shelf',530,order=-50).look('doc_cert',330,'Certificates','A drawer of death certificates, all in one hand. Every signature is steady except one.~Yours.','',cond='md:dead_man')
L.look('doc_gone',200,'The overturned chair','A cold cup of coffee and a playing card, the jack of spades, pinned to the desk with a scalpel.','',cond='m:cards')
L=leave(room('store','General Store',DC,1400,'room_store'),'dusty_creek','d_store')
L.npc('storekeep',260,40,order=4).prop('shelf',180,350,order=-60).prop('counter',260,order=20).cover('barrel',450).prop('crate',490,order=-20).prop('crate_big',560,order=-20).prop('cabinet',640,order=-30)
L=leave(room('bank','Land Office',DC,1400,'room_bank'),'dusty_creek','d_bank')
L.prop('desk',220,order=-20).prop('counter',330,order=-20).spawn('d_vault',560).prop('safe',600,order=-30).door(560,'bank_vault','Down to the vault','door',cond='m:deposit night',locked='A steel door. The clerk looks at you until you stop looking at it.').prop('shelf',470,order=-50).prop('rug',330,order=-70).npc('marshal',400,30,cond='f:beat_iron_deputy !md:mercy')
L.look('land_map',470,'The territory map','Forty claims shaded in red pencil. Water, silver, the canyon road.~In the corner, in a clerk\'s hand: CLOSED BY DEATH. The dates are all within two years.').look('land_safe',600,'The safe','Empty, swept, and recently polished. Whoever keeps the real book does not keep it here.')
L=leave(room('gunsmith','Hollis & Son',DC,1280,'room_gunsmith'),'dusty_creek','d_gunsmith')
L.npc('gunsmith',230,24,order=4).prop('counter',230,order=20).prop('gunrack',330,y=44,order=-60).prop('gunrack',450,y=44,order=-60).prop('desk',520,order=-20).cover('crate',590)
L.look('cc_gun',520,'The repair book','Entry: one Long Arm of Texas, B. Calloway, CLEAN AND RE-BLUE. URGENT.~Dated the morning after the shooting. Hollis has underlined URGENT twice.','',cond='m:crane_case')
L=leave(room('stable','Talley\'s Stable',DC,1520,'room_stable'),'dusty_creek','d_stable')
L.npc('stablehand',260,60).prop('hay',140,420,640,order=-30).prop('trough',520,order=-30).prop('fence',470,order=-40).prop('barrel',700,order=-20).pick('apple',430,3)

# ---------------------------------------------------------------- Red Rock Desert
L=Level('red_rock','Red Rock Desert',RR,3400,'red','red',[(0,0),(520,0),(640,30),(820,30),(900,0),(1180,0),(1230,-46),(1480,-46),(1530,0),(1750,0),(1830,52),(1990,52),(2160,52),(2240,0),(3400,0)],music='mus_desert',amb='amb_wind',weather=('clear','wind','wind','sandstorm'))
L.exit('L','dusty_creek','east').exit('R','pikes_claim','west').spawn('west',90).spawn('trailhead',170).spawn('east',3300).spawn('flats',2700).land('dry_wash',1350,'The Dry Wash',240).prop('signpost',130)
L.npc('miner',420,20,cond='!f:beat_iron_deputy').prop('tent',360,order=-70).prop('fire_0',470,order=5).cover('wagon_broken',560,w=100,h=40)
L.look('pike_sign',980,'A freshly painted sign','PIKE~The rest of the board is blank. He ran out of things to say.','signpost').foe('outlaw',760,w=70).foe('outlaw2',1340,w=90).cover('rock2',1290,1420,h=30,w=60).plat('red',96,(1355,6)).pick('ammo_rev',1355,8,y=8)
L.cover('rock1',1860,w=46,h=24).cover('rock2',2130,w=60,h=32).plat('red',144,(1960,106)).plat('red',96,(2090,158)).chest(2090,'money:35,tonic:1,silver_ore:2',y=158).look('lonely_3',2420,'A cairn by the road','Flat stones, carefully stacked. A wedding ring is pressed into the clay.~You put it back where it was.','grave3')
L.cover('crate',2540,2900).cover('barrel',2560).foe('rifleman',2860,w=0).foe('outlaw',2960,w=60).door(2690,'salt_flats','Salt Flats','west',prop='signpost').door(2470,'hornet_gulch','Hornet Gulch','west',prop='signpost').prop('windmill',3080,order=-85).prop('wagon_broken',3180,order=-60).look('dead_coach',3180,'The wrecked coach','Three holes in the door, close together. The strongbox is gone. The passengers, mercifully, are too.').scatter(DES,85,11,front=GRASS)

L=Level('salt_flats','Salt Flats',RR,4800,'sand','red',music='mus_desert',weather=('clear','wind'))
L.exit('L','red_rock','flats').spawn('west',90).land('salt_flats',600,'Salt Flats',300).npc('townswoman2',170,20).prop('tent_red',230,order=-70).spawn('express',480).prop('telegraph',380,700,1020,order=-90).prop('signpost',470,order=-50).use(470,'Board the Night Express','goto express west',cond='md:dead_man').prop('lamp',300).prop('poster',140,order=-60)
for x in(900,1420,1900,2460,2900,3500,3960): L.solid('hay',x,40,25,'wood')
L.prop('signpost',4480,order=-50).prop('lamp',4460,4500).foe('outlaw',1680,w=90,cond='!m:flats').cover('rock1',2200,w=46,h=24).cover('rock2',2390,w=60,h=32).chest(4700,'money:40,bandage:2,ammo_rifle:12').prop('skull',3200,order=-60).look('big_skull',3200,'Enormous bones','Older than the salt. Older than the sea that left the salt.').scatter(('rock0','skull','cactus2','grass0','grass1'),150,13,front=('grass0',))

L=Level('pikes_claim',"Pike's Claim",RR,2500,'red','red',[(0,0),(640,0),(700,24),(1000,24),(1060,0),(2500,0)],music='mus_desert',weather=('clear','wind'))
L.exit('L','red_rock','east').spawn('west',90).spawn('d_mine',2380).land('pikes_claim',700,"Pike's Claim").prop('signpost',120)
L.cover('crate_big',400,h=42).cover('barrel',430).foe('deputy',520,'q_claim story',w=50,cond='m:pike').foe('deputy',820,'q_claim story',w=70,cond='m:pike').plat('wood',144,(860,86)).ladder(930,24,64).foe('rifleman',850,'q_claim story',w=0,cond='m:pike',y=86).cover('crate',740,960).foe('deputy',1140,'q_claim story',w=60,cond='m:pike').foe('brute',1260,'q_claim story',w=40,cond='m:pike')
L.cover('tntcrate',1195,w=22,h=34).cover('wagon',1080,w=110,h=40).house('b_house1',1420,w=72).prop('minecart',1560,order=-40).prop('rail',1620,1880,2140,order=-65).prop('lamp',1340,1540,1960)
L.look('claim_book',1420,"Pike's receipts",'Names, tolls, fines. WATER, 4 BITS. SHADE, 2 BITS.~And tucked in the back, a deed: HARKER, AUGUST. DECEASED. TRANSFERRED TO H. PIKE. Witness, E. Moss.~Same hand as your page. Same ink.','',cond='mg:pike:3',w=40)
L.foe('iron_deputy',1940,'story',w=0,cond='mo:pike:4 !f:beat_iron_deputy').trig(1720,'boss iron_deputy','mo:pike:4 !f:beat_iron_deputy',w=60,again=True).npc('miner',1620,30,cond='f:beat_iron_deputy',data='miner').house('mine',2380,'silver_mine','Silver mine',cond='mg:pike:4',locked="Boarded up. PIKE'S ORDERS.",w=66,name='mine2')
L.trig(1690,'dialogue night_shift_go','mo:hold_mine:1',w=70,again=True).cover('crate',1780,2060,cond='m:hold_mine').chest(980,'money:22,ammo_shell:6,dynamite:1').scatter(DES,110,17,front=GRASS)

L=Level('silver_mine','The Silver Mine',RR,2400,'stone','cave',[(0,0),(420,0),(470,-40),(760,-40),(770,-400),(860,-400),(870,-40),(1180,-40),(1260,20),(1500,20),(1510,74),(1760,74),(1800,20),(2400,20)],sky='none',amb='amb_cave',weather=('clear',),dark=.82)
L.exit('L','pikes_claim','d_mine2').spawn('door',80).light(30,60,150,'warm').prop('lantern',180,y=100,order=-50).prop('lantern',560,y=70,order=-50).prop('lantern',1060,y=70,order=-50).prop('lantern',1400,y=130,order=-50).prop('lantern',1660,y=184,order=-50).prop('lantern',2050,y=130,order=-50)
L.prop('rail',300,order=-65).prop('minecart',340,order=-40).add('platform','bridge',815,-40,w=150).foe('outlaw',640,'q_mine story',w=60,cond='m:missing_boy').cover('crate',580).cover('barrel',1000).foe('outlaw2',1120,'q_mine story',w=60,cond='m:missing_boy').foe('hollow',1400,w=60).plat('stone',96,(1450,64))
L.foe('brute',1900,'q_mine story',w=50,cond='m:missing_boy').cover('crate_big',1850,h=42).npc('kid',2150,data='kid_mine',cond='m:missing_boy !f:toby_safe').prop('bedroll',2190).chest(2290,'silver_ore:6,money:30,star_old:1').land('deep_silver',2260,'The Deep Vein',140).light(2290,60,120,'cold').look('mine_wall',1640,'Names in the rock','Every man who worked the vein cut his name here. Somebody has gone along after with a pencil and put a small, neat line through each one.').scatter(('rockg0','rockg1'),140,19)

# ---------------------------------------------------------------- Deadman's Canyon
L=Level('deadmans_canyon',"Deadman's Canyon",DM,3200,'canyon','canyon',[(0,0),(460,0),(560,54),(760,54),(775,-400),(1005,-400),(1020,54),(1320,54),(1330,108),(1620,108),(1700,54),(1900,54),(1915,-400),(2025,-400),(2040,54),(2420,54),(2520,0),(3200,0)],music='mus_canyon',weather=('clear','wind','rain'))
L.exit('L','dusty_creek','canyon').exit('R','mercers_camp','west').spawn('west',90).spawn('trailhead',170).spawn('east',3100).spawn('d_cave',2700).prop('signpost',120).land('rope_bridge',890,'The Rope Bridge',200)
L.add('platform','bridge',890,54,w=262).foe('outlaw',640,w=50).cover('rock1',700,w=46,h=24).cover('crate',1080).cover('barrel',1110).foe('outlaw',1180,w=70).foe('rifleman',1500,w=0).cover('rock2',1460,w=60,h=32)
L.plat('red',96,(1240,104)).plat('red',96,(1420,164),(1540,216)).plat('red',144,(1700,262)).chest(1730,'money:60,medicine:1,ammo_rifle:12',y=262).land('high_ledge',1700,'The High Ledge',60,y=262)
L.plat('red',64,(1970,54)).cover('crate_big',2150,h=42).foe('outlaw2',2120,w=60).prop('fire_0',2320,order=5).cover('log',2200,w=46,h=22).house('cave',2700,'smugglers_cave','Cave',w=70).foe('gunslinger',2860,w=80).door(3060,'bandit_mesa','Bandit Mesa','west',prop='signpost').prop('wagon',2960,order=-60).cover('barrel',2900)
L.look('canyon_note',600,'Carved in the sandstone','DEAD MEN PASS FREE.~Under it, in chalk: then why did they charge me').beast('deer',360).scatter(DES,90,23,front=GRASS)

L=Level('smugglers_cave',"Smugglers' Cave",DM,1700,'stone','cave',[(0,0),(360,0),(430,-50),(700,-50),(780,0),(980,0),(990,56),(1180,56),(1240,0),(1700,0)],sky='none',amb='amb_cave',weather=('clear',),dark=.85)
L.exit('L','deadmans_canyon','d_smugglers_cave').spawn('door',80).light(30,60,150,'warm').prop('lantern',260,y=100,order=-50).prop('lantern',620,y=60,order=-50).prop('lantern',1080,y=160,order=-50).prop('lantern',1440,y=110,order=-50)
L.foe('outlaw',520,w=70).cover('barrel',470).cover('crate',640).foe('outlaw2',880,w=50).plat('stone',96,(930,48)).foe('outlaw',1100,w=40).cover('crate_big',1290,h=42).foe('gunslinger',1400,w=50).chest(1560,'whiskey_crate:1,whiskey:3,money:45').prop('barrel',1610,1640,order=-30).prop('crate',1500,order=-30).land('smugglers_hoard',1560,"The Smugglers' Hoard",100).scatter(('rockg0','rockg1'),150,29)

L=Level('mercers_camp',"Mercer's Camp",DM,2300,'canyon','canyon',[(0,0),(2300,0)],music='mus_canyon',weather=('clear','wind'))
L.exit('L','deadmans_canyon','east').spawn('west',90).land('mercers_camp',500,"Mercer's Camp").cover('rock2',340,w=60,h=32).foe('outlaw',470,'q_camp story',w=70,cond='m:cards').cover('crate',560).cover('barrel',590).prop('tent',650,order=-70).foe('outlaw2',700,'q_camp story',w=60,cond='m:cards').plat('wood',144,(820,86)).ladder(888,0,88).foe('rifleman',810,'q_camp story',w=0,cond='m:cards',y=86)
L.cover('tntcrate',860,w=22,h=34).cover('wagon',980,w=110,h=40).foe('gunslinger',1060,'q_camp story',w=60,cond='m:cards').prop('tent_red',1180,order=-70).prop('fire_0',1120,order=5).prop('cell',1290,order=-55).npc('doctor',1290,data='doctor_camp',cond='m:cards',order=-60)
L.foe('black_jack',1760,'story',w=0,cond='mo:cards:4 !f:beat_black_jack').trig(1560,'boss black_jack','mo:cards:4 !f:beat_black_jack',w=60,again=True).prop('table',1780,order=-40).prop('chair',1740,order=-42).prop('chair',1830,order=-42,flip=True).prop('tent_red',1960,order=-70)
L.chest(2080,'marsh_page:1,photo:1,money:120,ammo_rev:12',cond='f:beat_black_jack').look('camp_book',1180,"Mercer's betting book",'ODDS ON ROOK STAYING DEAD: 9 TO 1 ON.~One taker the other way, for five dollars. J.M. He bet on you.').scatter(DES,110,31,front=GRASS)

# ---------------------------------------------------------------- Blackwater Ridge
L=Level('blackwater','Blackwater Ridge',BR,3300,'soil','ridge',[(0,0),(420,0),(620,48),(900,48),(1040,92),(1300,92),(1310,146),(1560,146),(1680,92),(1960,92),(2100,40),(2700,40),(2900,92),(3300,92)],sky='cold',music='mus_ridge',amb='amb_forest',weather=('clear','fog','rain','storm'))
L.exit('L','dusty_outskirts','ridge').exit('R','high_pass','west',cond='mg:widow_trail:3').spawn('west',90).spawn('trailhead',170).spawn('east',3200).prop('signpost',120).land('blackwater_falls',800,'The Blackwater',160)
L.house('b_cabin',1180,'trapper_cabin','Cabin',w=82).prop('fire_0',1080,order=5).prop('log',1045,order=-30).beast('deer',330,560,1820).beast('wolf',1500,1900,cond='night').beast('wolf',2000,cond='m:winter_meat').plat('stone',96,(1265,134))
L.look('wt_boot',1740,'Boot prints','A woman\'s boot, narrow, placed with care. Beside it, over and over, your own print from nine days ago, circled in the dirt with a twig.','',cond='mg:widow_trail:2',w=36).look('wt_shell',2240,'A rifle shell','Hunting calibre. A name has been scratched in the brass with a pin: ROOK.~There is a little pile of them. All the same name.','',cond='mg:widow_trail:2',w=36).look('wt_fire',2560,'A cold camp','One cup, one plate, two chairs cut from a log. She sets a place for him.~A photograph has burned at one corner and been pulled back out.','log',cond='mg:widow_trail:2',w=40)
L.cover('rockg2',2000,2420,w=64,h=32).foe('outlaw',2180,w=90).foe('rifleman',2660,w=0).cover('log',2620,w=46,h=22).chest(1440,'money:28,ammo_rifle:8,jerky:3',y=146).plat('stone',96,(1380,200)).pick('wolf_pelt',1380,1,y=202).cover('rockg1',2980,w=44,h=24).door(3060,'drowned_fort','The Drowned Fort','west',prop='signpost').look('pass_gate',3180,'The pass','Wind comes down off the top with nothing in it. No birds.','',cond='!mg:widow_trail:3').scatter(RIDGE,62,37,front=('fern0','fern1','grass1'))
L=leave(room('trapper_cabin',"Pell's Cabin",BR,1200,'room_cabin',amb='amb_wind'),'blackwater','d_trapper_cabin')
L.npc('trapper',280,40,cond='day',data='trapper').npc('trapper',280,40,cond='night m:widow_trail',data='trapper').prop('bed',460,order=-30).prop('stove',180,order=-40).prop('table',330,order=-20).prop('shelf',550,order=-50).prop('rug',330,order=-70).use(460,'Rest until morning','sleep 9',cond='md:doc_orders')
L=Level('high_pass','The High Pass',BR,1900,'soil','ridge',[(0,0),(500,0),(640,40),(1900,40)],sky='cold',music='mus_ridge',amb='amb_night',weather=('fog','clear'))
L.exit('L','blackwater','east').spawn('west',90).land('high_pass',520,'The High Pass').foe('widow',1180,'story',w=0,cond='mo:widow_trail:4 !f:beat_widow').trig(900,'boss widow','mo:widow_trail:4 !f:beat_widow',w=60,again=True)
L.cover('rockg2',820,1300,w=64,h=32).cover('log',1060,w=46,h=22).look('marsh_grave',1620,'A grave with a good view','THOMAS MARSH. RECORDER OF DEEDS. HE WOULD NOT SIGN.~You brought him up here yourself, on your back. It took a day and a night.','grave2').look('widow_grave',1680,'The second grave','You did not know what to put, so you put EVANGELINE, and the year.','grave2',cond='f:widow_dead').chest(1780,'money:50,medicine:2,ammo_rifle:12').scatter(RIDGE,75,41,front=('fern0','fern1'))

# ---------------------------------------------------------------- Ghost Town
L=Level('ghost_town','Mercy',GT,3000,'grey','ghost',sky='ghost',music='mus_ghost',amb='amb_ghost',weather=('clear','fog','fog','storm'))
L.exit('R','dusty_outskirts','west').spawn('east',2900).spawn('trailhead',2820).spawn('west',90).land('mercy',2700,'Mercy',240).prop('signpost',2940)
L.house('b_g_hotel',2560,w=108).house('b_g_store',2280,w=98).house('b_g_saloon',1960,'ghost_saloon','The old saloon',w=128).house('b_g_house1',1700,w=72).house('b_g_bank',1440,w=92).house('b_g_house2',1180,w=62).house('b_g_church',620,'crypt','Down to the crypt',cond='item:crypt_key',locked='A heavy vestry lock. There must be a key.',w=78).house('b_g_cabin',330,w=86)
L.prop('well',840,order=-40).prop('lamp',1060,1580,2120,2420,order=-45).cover('wagon_broken',2420,w=100,h=40).cover('barrel',1840,1300).cover('crate',1560,980).cover('coffin',1060,w=30,h=36)
L.look('mercy_records',1452,'The records office','Ninety-one residents. One winter.~Against every name: DECEASED, and the same neat signature. The dates run on for a month after the stagecoach stopped coming. There was nobody left to die.','',w=30).look('mercy_well',840,'The well','Boarded over. Lime around the rim.~It wasn\'t fever. The town was sitting on the only good water for sixty miles, and it would not sell.','',w=30).look('mercy_bell',700,'The bell rope','New rope. Somebody has been ringing this for a town with nobody in it.~He likes to keep the hours.','',w=30)
L.foe('hollow',2340,w=60,cond='mg:mercy:0').foe('hollow',2060,w=50,cond='mg:mercy:0').foe('hollow',1560,w=70).foe('hollow',1100,w=60).foe('ledgerman',960,w=50,cond='mg:mercy:0').foe('hollow',520,w=50,cond='night').door(140,'mercy_yard','The burying yard','west',cond='md:mercy',locked='Chained. Somebody is digging on the other side.',prop='signpost').scatter(DEAD,110,43,front=('grass0','grass1'))
L=leave(room('ghost_saloon','The Old Saloon',GT,1520,'room_ghost',amb='amb_ghost',safe=False,music='mus_ghost'),'ghost_town','d_ghost_saloon'); L.f['darkness']=.45
L.prop('bar',300,order=-20).prop('barshelf',300,order=-60).prop('table',470,order=-20).prop('chair',440,order=-22).prop('piano',640,order=-30).light(300,60,120,'green').light(640,70,120,'cold').foe('hollow',420,w=50).foe('hollow',560,w=40).chest(700,'crypt_key:1,money:18,whiskey:1').look('last_hand',470,'An unfinished hand','Five chairs, five hands, dust on all of it. The dealer had a straight.')
L=Level('crypt','The Crypt',GT,2000,'stone','cave',[(0,0),(520,0),(600,-50),(860,-50),(870,-4),(1060,-4),(1070,-400),(1150,-400),(1160,-4),(1420,-4),(1500,30),(2000,30)],sky='none',music='mus_ghost',amb='amb_cave',weather=('clear',),dark=.9)
L.exit('L','ghost_town','d_crypt').spawn('door',80).light(30,60,140,'cold').prop('lantern',240,y=100,order=-50).prop('lantern',700,y=60,order=-50).prop('lantern',960,y=100,order=-50).prop('lantern',1300,y=100,order=-50).light(1700,90,200,'green')
L.prop('coffin',180,330,order=-40).prop('coffin_open',410,order=-40).prop('coffin',640,780,1240,1560,order=-40).foe('hollow',420,w=50).foe('hollow',760,w=60).cover('coffin',560,w=30,h=36).foe('ledgerman',960,w=40).plat('stone',64,(1110,-4)).foe('hollow',1280,w=50).foe('ledgerman',1540,w=40).cover('crate_big',1480,h=42).foe('hollow',1620,w=40)
L.prop('desk',1740,order=-30).chest(1780,'ledger:1,money:80,bigtonic:1').look('moss_desk',1740,"Moss's desk",'Two hundred pens, all the same. A cup of ink as wide as a hat.~And a fresh card, waiting: ROOK, N. SECOND INTERMENT. NO CHARGE.').land('moss_office',1740,"The Undertaker's Office",120).look('crypt_nineteen',330,'Shelf nineteen','Empty, swept, labelled. He keeps a spare for you.').door(1940,'ghost_town','Up the stairs','d_crypt',prop='ladder').scatter(('rockg0',),200,47)
L=Level('mercy_yard','The Burying Yard',GT,1600,'grey','ghost',sky='ghost',music='mus_ghost',amb='amb_ghost',weather=('fog',))
L.exit('L','ghost_town','west').spawn('west',90).prop('deadtree2',250,1400,order=-90).prop('deadtree1',1180,order=-90).prop('lamp',430,1250).prop('grave0',350,620,1010,1320).prop('grave1',480,760,1120).prop('grave3',560,900).prop('fence',200,1480,order=-50).cover('coffin',690,960,w=30,h=36)
L.foe('undertaker',860,'story',w=0,cond='m:balance !f:beat_undertaker').trig(560,'boss undertaker','m:balance !f:beat_undertaker',w=60,again=True).npc('marshal',980,data='marshal_burn',cond='f:beat_undertaker').prop('fire_0',1060,order=5,cond='f:beat_undertaker').scatter(DEAD,120,53,front=('grass0','grass1'))

# ---------------------------------------------------------------- Out on the frontier
def tower(l,x,order=-40): return l.prop('tower',x,order=order).ladder(x,l.y(x),99).add('platform','',x,l.y(x)+99,w=66)
L=Level('boot_hill','Boot Hill',DC,1500,'dirt','desert',[(0,0),(260,0),(420,22),(1080,22),(1240,0),(1500,0)],music='mus_ghost',amb='amb_night',weather=('clear','wind','fog'))
L.exit('L','dusty_creek','east').exit('R','dusty_creek','east').spawn('west',110).land('boot_hill',500,'Boot Hill').add('gate','gate',230,order=-45).prop('deadtree0',380,order=-90).prop('deadtree2',980,order=-90).prop('deadtree1',1330,order=-90).prop('lamp',330,1170,order=-45)
L.prop('grave0',450,690,930).prop('grave1',520,860,1010).prop('grave2',600,1080).prop('grave3',770).prop('fence',160,1280,1400,order=-50).cover('coffin',560,960,w=30,h=36).cover('rock2',820,w=60,h=32).cover('crate',700).plat('wood',96,(640,84),(900,84)).plat('wood',144,(770,142))
L.prop('bones',1200,order=-62).use(740,'Ring the bell: the last stand','arena',sprite='well').look('boot_board',400,'The board','WHO STOOD, AND HOW LONG.~Chalk, rubbed out and written over. Nobody has signed the top line.','poster').scatter(DEAD,100,61,front=GRASS)

L=Level('hornet_gulch','Hornet Gulch',RR,2400,'canyon','canyon',[(0,0),(980,0),(1080,54),(1520,54),(1640,0),(2400,0)],music='mus_canyon',weather=('clear','wind'))
L.exit('L','red_rock','east').spawn('west',90).land('hornet_gulch',500,'Hornet Gulch').prop('skull',240).look('hornet_sign',300,'A painted board','PRIVATE. HORNETS STING.~Under it, a great many hats, nailed up in a row.','signpost')
L.prop('palisade',470,600,order=-46).cover('rock2',420,w=60,h=32).foe('outlaw',640,'camp',w=60).cover('crate',700).cover('barrel',728).prop('tent',800,order=-70).foe('cutthroat',830,'camp',w=50).prop('fire_0',880,order=5)
tower(L,940).foe('rifleman',940,'camp',w=0,y=99).foe('outlaw2',1130,'camp',w=60).cover('crate_big',1190,h=42).cover('tntcrate',1230,w=22,h=34).foe('cutthroat',1290,'camp',w=50).plat('red',144,(1380,118)).foe('rifleman',1390,'camp',w=0,y=118).cover('hay',1440).foe('bomber',1480,'camp',w=40)
L.prop('banner',1700,1940,order=-60).prop('tent_red',1800,order=-70).cover('wagon',1700,w=110,h=40).foe('gunslinger',1780,'camp',w=60).foe('captain',1880,'camp chief',w=30).prop('tent',2060,order=-70).cover('barrel',1990).prop('goldbars',2180,order=12).use(2150,'Crack the gang\'s safe','crack money:150,gold_bar:1,dynamite:2 hornet_safe',sprite='safe',cond='!f:hornet_safe').chest(2250,'money:60,tonic:2,ammo_rifle:12').scatter(DES,95,63,front=GRASS)

L=Level('drowned_fort','The Drowned Fort',BR,2200,'soil','ridge',[(0,20),(520,20),(620,0),(1560,0),(1680,40),(2200,40)],sky='cold',music='mus_ridge',amb='amb_forest',weather=('fog','clear','rain'))
L.exit('L','blackwater','east').spawn('west',90).land('drowned_fort',640,'The Drowned Fort').look('fort_sign',420,'A regiment\'s board','FORT COMFORT. EST. 1849.~Somebody has crossed out COMFORT.','signpost')
L.prop('palisade',660,782,904,1260,1382,1504,order=-46).add('gate','gate',540,order=-47); tower(L,760); tower(L,1440)
L.foe('outlaw',700,'camp',w=60).foe('rifleman',760,'camp',w=0,y=99).cover('crate',850).cover('crate_big',1000,h=42).foe('cutthroat',960,'camp',w=60).prop('fire_0',1060,order=5).foe('outlaw2',1120,'camp',w=60).add('gatling','',1180).cover('barrel',1240,1270).foe('bomber',1300,'camp',w=40).foe('rifleman',1440,'camp',w=0,y=99).foe('gunslinger',1500,'camp',w=60).cover('wagon_broken',1600,w=100,h=40).foe('brute',1700,'camp',w=40).foe('captain',1820,'camp chief',w=30)
L.prop('banner',900,1360,order=-44).prop('tent',1100,order=-70).prop('tent_red',1860,order=-70).use(1340,'Light the signal fire','dialogue fort_signal',sprite='barrel',cond='mo:powder:2').use(1950,'Crack the paymaster\'s safe','crack money:200,gold_bar:1,medicine:1 fort_safe',sprite='safe',cond='!f:fort_safe').chest(2050,'money:70,bigtonic:1,ammo_rev:24').scatter(RIDGE,90,67,front=('fern0','fern1'))

L=Level('bandit_mesa','Bandit Mesa',DM,2700,'red','red',[(0,0),(520,0),(600,54),(900,54),(910,108),(1260,108),(1270,-400),(1390,-400),(1400,108),(1760,108),(1770,162),(2700,162)],music='mus_canyon',weather=('clear','wind'))
L.exit('L','deadmans_canyon','east').spawn('west',90).land('bandit_mesa',420,'Bandit Mesa').prop('signpost',160).cover('rock2',360,w=60,h=32).foe('outlaw',470,'camp',w=70).cover('crate',680).foe('cutthroat',740,'camp',w=60).plat('red',96,(820,112)).foe('rifleman',860,'camp',w=0,y=54)
tower(L,1090).foe('rifleman',1090,'camp',w=0,y=207).cover('rock1',990,w=46,h=24).foe('outlaw2',1040,'camp',w=40).foe('bomber',1180,'camp',w=30).add('platform','bridge',1330,108,w=262,order=2).cover('crate_big',1480,h=42).foe('gunslinger',1540,'camp',w=60).cover('tntcrate',1620,w=22,h=34).foe('cutthroat',1680,'camp',w=50).plat('red',96,(1700,166))
L.prop('palisade',1880,2002,order=-46).add('gatling','',1960,flip=True).foe('outlaw',1960,'camp',w=40).prop('fire_0',2080,order=5).prop('tent_red',2160,order=-70).foe('cutthroat',2140,'camp',w=60).cover('crate',2220).foe('gunslinger',2280,'camp',w=60).prop('banner',2330,2480,order=-44).foe('captain',2400,'camp chief',w=30).prop('goldbars',2530,2556,order=12)
L.use(2500,'Crack King Callum\'s safe','crack money:320,gold_bar:3 mesa_safe',sprite='safe',cond='!f:mesa_safe').chest(2610,'money:110,bigtonic:1,dynamite:3').land('mesa_top',2450,'The Top of the World',160).scatter(DES,95,71,front=GRASS)

L=Level('express','The Night Express',RR,3000,'sand','red',music='mus_combat',amb='amb_train',weather=('clear',))
CARS=[('tr_flat',150),('tr_coach',422),('tr_box',694),('tr_flat',966),('tr_coach',1238),('tr_box',1510),('tr_flat',1782),('tr_coach',2054),('tr_gold',2326)]
for n,x in CARS:
    L.prop(n,x,y=0,order=-30).add('platform','',x,29,w=282)
    if n!='tr_flat':
        L.add('platform','',x,98,w=250)
        for dx in dict(tr_coach=(-112,),tr_box=(110,),tr_gold=(-112,112))[n]: L.add('ladder','',x+dx,29,h=69,data='hidden')
L.prop('tr_tender',2540,y=0,order=-30).add('platform','',2540,29,w=190).prop('tr_loco',2744,y=0,order=-31).add('platform','',2700,34,w=150)
L.spawn('west',90,29).cover('crate',190,y=29).foe('outlaw',330,'train',w=40,y=29).foe('outlaw',470,'train',w=60,y=98).foe('cutthroat',640,'train',w=50,y=29).foe('rifleman',760,'train',w=0,y=98).cover('crate_big',930,h=42,y=29).cover('barrel',1010,y=29).foe('outlaw2',1000,'train',w=40,y=29).foe('gunslinger',1230,'train',w=60,y=98).foe('cutthroat',1330,'train',w=40,y=29).foe('bomber',1500,'train',w=40,y=98).foe('outlaw',1570,'train',w=40,y=29)
L.add('gatling','',1760,29).cover('crate',1850,y=29).foe('cutthroat',2000,'train',w=40,y=29).foe('rifleman',2090,'train',w=0,y=98).foe('gunslinger',2160,'train',w=40,y=29).foe('captain',2400,'train chief',w=30,y=29)
L.use(2300,'Crack the express safe','crack bonds:1,money:180,gold_bar:2 express_safe',cond='!f:express_safe',y=29,w=34).chest(2540,'money:90,tonic:2,ammo_rifle:12',y=29).use(2650,'Pull the brake','event brake;goto salt_flats express',y=34,w=34)

L=leave(room('bank_vault','The Vault',DC,1400,'room_bank',safe=False,music='mus_ghost'),'dusty_creek','d_bank'); L.f['darkness']=.55
L.prop('desk',170,order=-20).cover('desk',300,w=60,h=30).foe('ledgerman',260,'vault',w=60).prop('lantern',240,y=120,order=-50).prop('cabinet',380,order=-40).foe('ledgerman',430,'vault',w=50).cover('crate_big',480,h=42).prop('lantern',470,y=120,order=-50).foe('brute',560,'vault',w=30).prop('vault',610,order=-35).prop('goldbars',650,order=-10).prop('lantern',640,y=120,order=-50)
L.use(610,'Crack the vault','crack land_deeds:1,money:160,gold_bar:2 vault_open',cond='!f:vault_open').look('vault_book',380,'The land register','Every parcel in the county. Every second one crossed out in the same black ink.')
