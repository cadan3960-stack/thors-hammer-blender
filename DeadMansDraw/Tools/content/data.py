"""Weapons, parts, items, enemies, duelists, bounties, shops and people. Plain tables; build.py turns them into ScriptableObjects."""
REV,SHOT,RIF=0,1,2
def W(n,desc,kind,price,cap,dmg,gap,r0,r1,rng,spr,rec,hand,draw,spd,knock,pel=1,pierce=0,brk=False,sfx=None,unlock=0):
    return dict(displayName=n,description=desc,kind=kind,price=price,capacity=cap,pellets=pel,pierce=pierce,damage=dmg,fireInterval=gap,reloadStart=r0,reloadPerRound=r1,range=rng,spread=spr,recoil=rec,handling=hand,drawSpeed=draw,bulletSpeed=spd,knockback=knock,breakAction=brk,
                ammo=('ammo_rev','ammo_shell','ammo_rifle')[kind],sfx=sfx or('shot_rev','shot_shotgun','shot_rifle')[kind],unlockLevel=unlock)
WEAPONS={
'frontier':W('Frontier Six','The gun they buried you with. They thought that was funny. It still shoots.',REV,60,6,25,.34,.32,.32,560,3.1,5,1.0,.26,900,40),
'outlaw':W("Outlaw's Friend",'Filed trigger, short patience. Empties itself before you have decided anything.',REV,140,6,21,.19,.30,.27,480,4.5,4.4,1.15,.22,860,30,unlock=2),
'ranger':W('Ranger Revolver','Somebody cared about this one. Honest sights and a grip worn to fit a hand like yours.',REV,190,6,31,.32,.32,.31,640,2.3,5.4,1.12,.24,960,46,unlock=3),
'long':W('Long Arm of Texas','Eleven inches of barrel. Slow to clear leather and very sure of itself after.',REV,260,6,35,.40,.34,.33,820,1.5,6.2,.88,.34,1080,50,unlock=4),
'heavy':W('The Persuader','Five shots. Nobody has asked for a sixth.',REV,330,5,49,.56,.40,.40,620,2.8,10,.74,.32,940,95,pierce=1,sfx='shot_heavy',unlock=5),
'iron':W("Pike's Iron","The Iron Deputy's sidearm. It is heavier than it looks, and it looks heavy.",REV,400,6,39,.42,.36,.34,640,2.4,7.4,.95,.28,960,80,sfx='shot_heavy'),
'antique':W('The First Word','A cap-and-ball duelling piece older than the territory. It comes up like it has been waiting.',REV,450,6,37,.36,.44,.40,680,1.6,5.0,1.38,.17,1000,52,sfx='shot_heavy'),
'sawed':W('Sawn-off Coach Gun','For conversations across a table.',SHOT,130,2,12,.18,.45,.62,240,14,11,1.05,.22,760,130,pel=9,brk=True),
'double':W('Double Barrel','Two answers to any question.',SHOT,180,2,14,.30,.50,.72,360,8.5,10,.82,.34,820,150,pel=8,brk=True,unlock=2),
'lever':W('Lever Repeater','Eight rounds, and a sound that ends arguments on its own.',RIF,270,8,43,.48,.30,.30,980,1.3,6,.9,.36,1300,60,pierce=1,unlock=3),
'hunting':W('Ridge Hunting Rifle','Made for elk at four hundred yards. Men are wider.',RIF,420,4,92,1.05,.36,.46,1400,.45,12,.66,.44,1500,110,pierce=2,sfx='shot_heavy',unlock=5)}

GRIP,BARREL,ENGR,FIN,STOCK=range(5)
def P(slot,i,id,n,desc,price,tint='ffffff',variant=0,**k): return id,dict(displayName=n,description=desc,slot=slot,index=i,variant=variant,price=price,tint=tuple(round(int(tint[j:j+2],16)/255,3) for j in(0,2,4))+(1,),**k)
PARTS=dict([
P(GRIP,0,'grip_walnut','Walnut','Plain wood, honestly carved.',0,'9e5736'),
P(GRIP,1,'grip_ebony','Ebony','Dark, dense, steady. Handling +6%.',45,'4a3a42',handling=.06),
P(GRIP,2,'grip_bone','Bone','Carved from something that lost. Draw +7%.',70,'e8dcc0',draw=.07),
P(GRIP,3,'grip_cherry','Cherrywood','Warm and light. Draw +4%, follow-up shots +4%.',60,'a83c2c',draw=.04,recoil=-.04),
P(GRIP,4,'grip_pearl','Mother of pearl','Vanity, mostly. Draw +10%, handling +4%.',160,'d8e4ee',draw=.10,handling=.04),
P(GRIP,5,'grip_jade','Jade inlay','Cold in the hand on the hottest day. Follow-up shots +12%.',190,'5c9c78',recoil=-.12),
P(BARREL,0,'barrel_plain','Factory barrel','As it left the works.',0),
P(BARREL,1,'barrel_long','Long barrel','Accuracy +12%, range +15%, draw -8%.',90,variant=1,accuracy=.12,range=.15,draw=-.08),
P(BARREL,2,'barrel_heavy','Heavy barrel','Damage +8%, follow-up shots +10%, handling -8%.',130,variant=2,damage=.08,recoil=-.10,handling=-.08),
P(ENGR,0,'engr_none','Plain metal','Nothing to read.',0),
P(ENGR,1,'engr_vine','Vinework','Rose and briar along the frame.',55,'f0d8a0',variant=1),
P(ENGR,2,'engr_scroll','Banker scroll','Loops within loops. Looks expensive because it is.',95,'ffd870',variant=2),
P(ENGR,3,'engr_skull',"Dead man's mark",'A small skull for every time they were wrong about you. Handling +3%.',150,'e8f0f8',variant=3,handling=.03),
P(FIN,0,'fin_steel','Bare steel','It will rust if you let it.',0,'dce2f2'),
P(FIN,1,'fin_blue','Blued','Deep river blue. Keeps the glare off.',50,'7c90c0'),
P(FIN,2,'fin_black','Oil black','Quiet, like the better sort of stranger.',60,'6a6674'),
P(FIN,3,'fin_brass','Brass','Bright as a band on Sunday.',80,'e8b860'),
P(FIN,4,'fin_nickel','Nickel','Shines. Everybody will see you coming.',110,'f8fcff'),
P(FIN,5,'fin_case','Case-hardened','Oil-slick colours and a tougher frame. Reload +5%.',140,'b88c9c',reload=.05),
P(STOCK,0,'wrap_none','No wrap','Wood and metal and nothing between.',0),
P(STOCK,1,'wrap_hide','Rawhide wrap','Follow-up shots +8%.',35,'b8865a',variant=1,recoil=-.08),
P(STOCK,2,'wrap_black','Black leather','Follow-up shots +8%, handling +4%.',60,'4c4048',variant=1,recoil=-.08,handling=.04),
P(STOCK,3,'wrap_red','Oxblood leather','Follow-up shots +6%, reload +6%.',75,'8c2c2c',variant=1,recoil=-.06,reload=.06)])

CONS,AMMO,THROW,QUEST,COLL,VAL,HORSE,CLOTH=range(8)
def I(n,icon,desc,kind,price=0,sell=0,stack=99,**k): return dict(displayName=n,icon=icon,description=desc,kind=kind,price=price,sellPrice=sell,maxStack=stack,**k)
ITEMS={
'ammo_rev':I('Revolver cartridges','ammo_rev','Forty-four calibre. Sold by the dozen.',AMMO,6),
'ammo_shell':I('Shotgun shells','ammo_shell','Buckshot. Six to the box.',AMMO,8,stack=60),
'ammo_rifle':I('Rifle cartridges','ammo_rifle','Long brass. Eight to the box.',AMMO,9,stack=80),
'bandage':I('Bandage','bandage','Clean linen, more or less.',CONS,5,2,12,heal=35),
'jerky':I('Jerky','jerky','It was a cow once. It has moved on.',CONS,3,1,20,heal=18),
'venison':I('Venison','meat','Fresh from the ridge. Better over a fire, but you are not particular.',CONS,8,4,20,heal=30),
'whiskey':I('Whiskey','whiskey','Takes the edge off. Quickens your gun hand for a while, too.',CONS,6,3,10,heal=12,steady=14),
'tonic':I('Miracle tonic','tonic','The label promises eleven things. Two of them are true.',CONS,12,5,10,heal=50),
'medicine':I('Doctor\'s medicine','medicine','The real article. Tastes like it.',CONS,22,9,8,heal=80),
'bigtonic':I('Dead Man\'s Tonic','bigtonic','Doc Webb mixes it for one customer.',CONS,45,18,4,heal=200,steady=8),
'knife':I('Throwing knife','knife','Quiet. Balanced. Yours until you let go of it.',THROW,7,3,12,damage=52),
'dynamite':I('Dynamite','dynamite','Light, throw, regret.',THROW,16,7,8,damage=90),
'apple':I('Apple','apple','A horse will forgive a great deal for one of these.',HORSE,2,1,20),
'deer_hide':I('Deer hide','pelt','A clean hide. Pruitt pays for these.',VAL,0,14),
'wolf_pelt':I('Wolf pelt','pelt','Thick winter coat. Previous owner objected.',VAL,0,20),
'watch':I('Silver watch','watch','Stopped at a quarter past nine.',VAL,0,22),
'silver_ore':I('Silver ore','chip','Raw from the Harker claim.',VAL,0,12),
'gold_tooth':I('Gold tooth','chip','Best not to ask.',VAL,0,16),
'horseshoe':I('Lucky horseshoe','horseshoe','It was not lucky for the horse.',VAL,0,9),
'coat_lined':I('Lined duster','coat','Quilted steel under canvas. Turns a little of every bullet while you wear it.',CLOTH,180,60,1),
'coat_pale':I('Pale rider\'s coat','coat','Bone-white duster, worn by a man who wanted to be seen coming. The Sight fills a third faster.',CLOTH,240,80,1),
'coat_green':I('Hunter\'s serape','coat','The colour of scrub at dusk. They notice you later than they should.',CLOTH,200,70,1),
'gold_bar':I('Gold bar','gold','Heavy for its size, and worth every ounce.',VAL,0,60),
'grey_pelt':I('Old Grey\'s pelt','pelt','Nine winters of scars. There is not another like it.',VAL,0,95),
'land_deeds':I('Forty-one deeds','deed','Land, water and silver, all sold by people who were alive at the time.',QUEST),
'bonds':I('Railway bonds','doc','Forty-one dead men, each with a share in the Night Express.',QUEST),
'grave_page':I('Torn ledger page','doc','Plot 19. ROOK, NATHANIEL. Deceased. Land: none. Reason: READS. Paid, E. Moss.',QUEST),
'claim_deed':I("Harker's deed",'doc','The silver claim at Red Rock, signed over by a dead man. Gus Harker is alive and very annoyed.',QUEST),
'marsh_page':I('The Marsh page','doc','MARSH, THOMAS. Recorder. Would not sign. Closed by J. Mercer on my instruction. Tell the wife it was Rook. E. Moss.',QUEST),
'crypt_key':I('Vestry key','key','Cold iron, a cross filed into the bow.',QUEST),
'ledger':I('The Ledger','ledger','Two hundred and eleven names. Forty of them are still walking around.',QUEST),
'pell_medicine':I("Parcel for Old Pell",'medicine','Doc Webb\'s handwriting: LUNGS. NOT FOR DRINKING ALL AT ONCE.',QUEST),
'whiskey_crate':I('Crate of good whiskey','whiskey','Kentucky stamp. Odalys\'s mark is burned on the lid.',QUEST),
'toy_horse':I('Carved horse','horseshoe','A child\'s toy, one ear chewed.',QUEST),
'ticket':I('Stage ticket','doc','One way to Abilene, for B. CALLOWAY. Dated the day before the shooting.',QUEST),
'photo':I('Wedding photograph','photo','Thomas and Evangeline Marsh. He is trying not to laugh.',QUEST),
'star_old':I('Tarnished star','star','A Mercy town marshal\'s badge, with a hole through it.',COLL,0,18)}

OUT,LAW=1,2
def E(n,sprite,gun,hp,**k):
    d=dict(displayName=n,sprite=sprite,weapon=gun,team=OUT,hp=hp,walkSpeed=46,runSpeed=118,spread=6,reaction=.55,aimTime=.55,burstGap=1.1,detectRange=330,minRange=90,maxRange=270,damageScale=.44,burst=1,xp=22,moneyMin=1,moneyMax=5,usesCover=False,charges=False,sniper=False,flanks=False,callsHelp=False,throwsDynamite=False,fearless=False,retreatAt=.3,dodgeChance=0,surrenderChance=.2,meleeDamage=8,lootItem='',lootChance=0,alertLines=[],hurtLines=[],searchLines=[]); d.update(k); return d
SEARCH=["Somebody there?","I heard that.","Coyote. Probably a coyote."]
ENEMIES={
'outlaw':E('Outlaw','outlaw','frontier',58,usesCover=True,lootItem='jerky',lootChance=.15,alertLines=["There he is!","You're dead! We checked!","Get him!"],hurtLines=["I'm hit!","Ah, hell!"],searchLines=SEARCH),
'outlaw2':E('Rustler','outlaw2','outlaw',62,flanks=True,throwsDynamite=True,burst=2,burstGap=1.3,spread=7.5,damageScale=.4,moneyMax=7,xp=28,lootItem='dynamite',lootChance=.25,alertLines=["Light him up!","Around the side!"],hurtLines=["Lucky!","That one counted."],searchLines=["Quiet. Too quiet.","Who's sneaking?"]),
'gunslinger':E('Gunslinger','gunslinger','ranger',80,dodgeChance=.45,burst=2,burstGap=1.0,reaction=.38,aimTime=.42,spread=4.4,damageScale=.38,xp=42,moneyMin=5,moneyMax=14,surrenderChance=.1,lootItem='whiskey',lootChance=.3,alertLines=["Finally. Somebody worth the lead.","Make it interesting."],hurtLines=["Not bad.","You'll pay for that shirt."],searchLines=["Come out and be counted."]),
'brute':E('Bruiser','brute','double',155,charges=True,minRange=30,maxRange=150,runSpeed=104,spread=10,damageScale=.34,aimTime=.6,burstGap=1.5,meleeDamage=20,fearless=True,retreatAt=0,surrenderChance=0,xp=48,moneyMin=4,moneyMax=12,lootItem='tonic',lootChance=.3,alertLines=["I'll fold you in half!","COME HERE!"],hurtLines=["That tickles!","RAAH!"],searchLines=["I smell him."]),
'rifleman':E('Rifleman','rifleman','lever',60,sniper=True,minRange=170,maxRange=560,detectRange=520,spread=1.9,reaction=.8,aimTime=1.15,burstGap=1.9,damageScale=.56,callsHelp=True,xp=40,moneyMin=3,moneyMax=10,meleeDamage=6,alertLines=["I see him!","Hold still, now."],hurtLines=["He's got the range!"],searchLines=["Something moved."]),
'cutthroat':E('Cutthroat','cutthroat','sawed',60,charges=True,minRange=24,maxRange=130,runSpeed=146,walkSpeed=54,spread=11,damageScale=.3,aimTime=.45,burstGap=1.2,meleeDamage=15,dodgeChance=.2,retreatAt=.2,xp=28,moneyMax=8,lootItem='knife',lootChance=.35,alertLines=["Hold him still!","I want that hat!"],hurtLines=["Is that all?","Gah!"],searchLines=["Here, kitty."]),
'bomber':E('Powder man','bomber','frontier',74,throwsDynamite=True,minRange=130,maxRange=300,runSpeed=108,spread=8,damageScale=.38,burstGap=1.7,retreatAt=.25,xp=36,moneyMin=3,moneyMax=10,lootItem='dynamite',lootChance=.6,alertLines=["Somebody order thunder?","Mind your fingers!"],hurtLines=["Careful! I'm full of it!"],searchLines=["I can smell the fuse from here."]),
'captain':E('Gang captain','captain','heavy',300,usesCover=False,flanks=True,callsHelp=True,burst=2,burstGap=1.15,spread=4.6,reaction=.45,aimTime=.5,damageScale=.34,dodgeChance=.35,fearless=True,retreatAt=0,surrenderChance=0,meleeDamage=18,runSpeed=124,xp=130,moneyMin=25,moneyMax=45,lootItem='gold_tooth',lootChance=.6,alertLines=["On your feet! He's here!","I'll have that hat nailed over my door."],hurtLines=["You'll hang for that!","Hah! Again!"],searchLines=["Find him. Now."]),
'deputy':E("Pike's deputy",'sheriffman','ranger',82,usesCover=True,callsHelp=True,spread=5.2,damageScale=.36,xp=34,moneyMin=3,moneyMax=9,surrenderChance=.35,lootItem='bandage',lootChance=.3,alertLines=["By order of Deputy Pike!","No trespass on the Claim!"],hurtLines=["Man down! Me! I'm down!","He don't pay enough!"],searchLines=["State your name!"]),
'hunter':E('Manhunter','hunter','hunting',125,sniper=True,minRange=150,maxRange=520,detectRange=460,spread=2.2,reaction=.7,aimTime=1.1,burstGap=2.1,damageScale=.36,dodgeChance=.25,fearless=True,xp=70,moneyMin=8,moneyMax=20,lootItem='medicine',lootChance=.35,alertLines=["Found your sign a mile back."],hurtLines=["Hm."],searchLines=["Broken twig. Fresh."]),
'ledgerman':E('Ledger man','ledgerman','outlaw',72,usesCover=True,burst=3,burstGap=1.5,spread=6.5,damageScale=.34,callsHelp=True,xp=36,moneyMin=8,moneyMax=18,surrenderChance=.45,lootItem='watch',lootChance=.15,alertLines=["Your account is closed, sir.","Strike him out!"],hurtLines=["This is a good waistcoat!"],searchLines=["An irregularity."]),
'hollow':E('Hollow man','dead','frontier',74,fearless=True,retreatAt=0,surrenderChance=0,walkSpeed=34,runSpeed=78,spread=8,reaction=.8,aimTime=.7,damageScale=.42,minRange=40,maxRange=230,meleeDamage=12,xp=34,moneyMax=2,lootItem='gold_tooth',lootChance=.15,alertLines=["Owing...","Still owing..."],hurtLines=["..."],searchLines=["...cold..."]),
'deputy_law':E('Deputy','sheriffman','ranger',90,team=LAW,usesCover=True,callsHelp=True,spread=5,damageScale=.34,xp=0,moneyMax=0,moneyMin=0,surrenderChance=0,alertLines=["Hold it right there!","Drop the iron!"],hurtLines=["Officer hit!"],searchLines=["He went this way."]),
'bounty_hunter':E('Bounty hunter','hunter','lever',130,team=LAW,flanks=True,spread=4,damageScale=.36,dodgeChance=.3,fearless=True,surrenderChance=0,xp=50,moneyMin=5,moneyMax=15,maxRange=340,detectRange=480,alertLines=["Nothing personal. Well. A little."],hurtLines=["That'll cost extra."],searchLines=["You can't hide that hat."]),
'iron_deputy':E('Harlan Pike','deputy','double',500,runSpeed=250,walkSpeed=54,spread=9,damageScale=.32,fearless=True,retreatAt=0,surrenderChance=0,meleeDamage=18,xp=320,moneyMin=60,moneyMax=80),
'black_jack':E('Jack Mercer','mercer','outlaw',640,runSpeed=150,walkSpeed=62,spread=3.4,damageScale=.40,fearless=True,retreatAt=0,surrenderChance=0,xp=420,moneyMin=90,moneyMax=120,throwsDynamite=True),
'widow':E('The Widow','widow','hunting',520,runSpeed=150,walkSpeed=60,spread=1,damageScale=.34,fearless=True,retreatAt=0,surrenderChance=0,xp=480),
'undertaker':E('Ezekiel Moss','undertaker','antique',760,runSpeed=130,walkSpeed=56,spread=2,damageScale=.44,fearless=True,retreatAt=0,surrenderChance=0,meleeDamage=22,xp=700)}

def D(n,title,sprite,gun,rating,react,acc,intro,win,lose,**k): d=dict(displayName=n,title=title,sprite=sprite,weapon=gun,rating=rating,reaction=react,reactionJitter=.05,accuracy=acc,hesitation=.15,intro=intro,winLine=win,loseLine=lose,rounds=1,purse=30,xp=90,honor=2,feints=1,distance=220,dirty=False,fakeBells=False,winCommands='',loseCommands=''); d.update(k); return d
DUELISTS={
'tully':D('Tully Briggs','The Loudest Gun in Dusty Creek','tully','frontier',980,.60,.62,"Tully: Everybody watch this! Is everybody watching?","Ha! Did you see? Did everybody see?","...Nobody write that down.",hesitation=.35,purse=25,xp=80,loseCommands='flag lost_tully'),
'ruth':D('Ruth Ames','Quick as Weather','ruth','ranger',1180,.44,.74,"Ruth: Best of three. I don't trust luck, mine or yours.","You lean before you draw. Work on it.","Well. There it is. That's what it looks like from this side.",rounds=3,feints=2,hesitation=.08,purse=60,xp=160),
'ruth_friendly':D('Ruth Ames','A Lesson, With Wax Bullets','ruth','ranger',1050,.56,.66,"Ruth: Wax loads. They sting, so pay attention. Wait for the bell AND the word.","Again when you like. Wax is cheap.","Good. Now do it when it's not wax.",feints=1,hesitation=.25,purse=0,xp=30,honor=0),
'calloway':D('Beau Calloway','Gentleman of Abilene','calloway','long',1240,.43,.76,"Calloway: I do hope you've settled your affairs. I find the paperwork so tedious.","A pity. You had such good boots.","My coat... look at my coat.",feints=3,fakeBells=True,dirty=True,hesitation=.10,purse=90,xp=200,honor=4),
'silas':D('Silas Crane','He Stopped Counting','silas','antique',1400,.475,.72,"Silas: I am seventy-one. I have waited out faster men than you. Take your time.","Patience, son. The gun's the easy part.","That's it. That's all of it. Go home to somebody.",rounds=3,feints=3,hesitation=.06,purse=120,xp=280,honor=5),
'undertaker':D('Ezekiel Moss','The Undertaker','undertaker','antique',1480,.42,.80,"Moss: One bell, Mister Rook. One entry. Let us close the book properly.","Plot nineteen. As arranged.","The ledger... does not... balance...",feints=3,fakeBells=True,hesitation=.12,purse=0,xp=300,honor=5,distance=240)}

def B(n,alias,sprite,enemy,level,x,reward,diff,seen,crimes,desc,**k): d=dict(targetName=n,alias=alias,sprite=sprite,enemy=enemy,level=level,x=x,reward=reward,difficulty=diff,lastSeen=seen,crimes=crimes,description=desc,requires='md:dead_man',escapeLine="Not today, law dog!",gang=0,gangEnemy='outlaw',hpScale=1.5,investigate=False,canFlee=False,nightOnly=False,clue=''); d.update(k); return d
BOUNTIES={
'dunn':B('Sam Dunn','Rattler','outlaw','outlaw','red_rock',2050,60,1,'Red Rock Desert','Cattle theft, a stagecoach','Robs coaches and apologises while he does it. Camps in the rocks past the dry wash.',gang=1,hpScale=1.8,canFlee=True),
'bigsal':B('Big Sal Mooney','The Door','brute','brute','deadmans_canyon',2260,90,2,"Deadman's Canyon",'Extortion, arson, a piano','Collects tolls at the canyon ledges. Nobody has asked him whose road it is.',gang=1,hpScale=1.5),
'voss':B('Percival Voss','The Clerk','ledgerman','ledgerman','salt_flats',2300,110,2,'Unknown. Ask at the hotel','Forgery of forty-one death certificates','Signs for Moss. Left town in a hurry and left his hotel bill behind him. The register may say where to.',investigate=True,clue='clue_voss',canFlee=True,hpScale=1.9,gang=1,gangEnemy='gunslinger',escapeLine="I have an appointment!"),
'quill':B('Amon Quill','Nine Feathers','hunter','hunter','blackwater',2350,150,3,'Blackwater Ridge','Killing lawmen for pay','A tracker who got tired of bringing them in alive. Watch the tree line.',hpScale=1.4),
'coyote':B('The Coyote Kid','Nobody knows','outlaw2','outlaw2','ghost_town',1180,170,3,'Ghost Town, after dark','Grave robbing, dynamite, poor manners','Digs in Mercy by night. Nobody has got near enough to ask for a name.',nightOnly=True,hpScale=2.1,gang=2),
'greer':B('Long Tom Greer','Yes, that long','rifleman','rifleman','mercers_camp',1420,220,4,"Mercer's Camp",'Eleven men, from very far away',"Mercer's best rifle. He didn't ride out with the rest. He likes a high place and a clear line.",requires='f:beat_black_jack',hpScale=2.6,gang=3,gangEnemy='gunslinger')}

SHOPS={
'store':dict(title='GENERAL STORE',keeper='Pruitt',greeting='If it exists, I have it. If I do not have it, you do not need it.',region='Dusty Creek',items=['ammo_rev','ammo_shell','ammo_rifle','bandage','jerky','tonic','apple','knife','dynamite','coat_lined','coat_green'],weapons=[],buysGoods=True),
'guns':dict(title='HOLLIS & SON',keeper='Hollis',greeting='The son went to sea. Everything else is as advertised.',region='Dusty Creek',items=['ammo_rev','ammo_shell','ammo_rifle','knife'],weapons=['outlaw','ranger','long','heavy','sawed','double','lever','hunting'],buysGoods=False),
'doctor':dict(title='DOCTOR WEBB',keeper='Doc Webb',greeting='You have no pulse I would boast about. What do you need?',region='Dusty Creek',items=['bandage','tonic','medicine','bigtonic'],weapons=[],buysGoods=False),
'bar':dict(title='THE LAST CALL',keeper='Odalys',greeting='Dead men drink free once. You had yours.',region='Dusty Creek',items=['whiskey','jerky','tonic'],weapons=[],buysGoods=False),
'pell':dict(title='PELL\'S FURS',keeper='Old Pell',greeting='Cash or pelts. I do not take promises, they don\'t keep.',region='Blackwater Ridge',items=['ammo_rifle','ammo_rev','venison','bandage','knife'],weapons=['hunting'],buysGoods=True),
'trader':dict(title='ON THE ROAD',keeper='Barnaby',greeting='Everything here has been somewhere better.',region='Dusty Creek',items=['ammo_rev','ammo_shell','ammo_rifle','bandage','tonic','bigtonic','dynamite','knife','coat_pale','coat_green'],weapons=['long','hunting'],buysGoods=True),
'camp':dict(title='HARKER SUPPLY',keeper='Gus Harker',greeting='Prices are fair now. They were not fair under Pike.',region='Red Rock Desert',items=['ammo_rev','ammo_shell','dynamite','bandage','jerky'],weapons=['double'],buysGoods=True)}

def C(n,role,voice,talk,barks,night=(),fear=("Don't shoot!","Lord, not again!"),respect=(),note='',look=''): return dict(look=look,displayName=n,role=role,voice=voice,dialogue=talk,barks=list(barks),nightBarks=list(night),fearBarks=list(fear),respectBarks=list(respect),personality=note)
CHARACTERS={
'odalys':C('Odalys','Saloon keeper',2,'odalys',["Wipe your boots. Or don't.","Kitchen's closed. It was always closed."],["Last call's when I say."],respect=["On the house. Once."],note='Runs The Last Call. Hears everything, repeats half. Friends call her Odie.'),
'gunsmith':C('Hollis','Gunsmith',1,'gunsmith',["Mind the bench.","Measure twice."],respect=["There's the man with the good taste."],note='Patient, half deaf in one ear, entirely in love with his trade.'),
'sheriff':C('Sheriff Bell','Sheriff',1,'sheriff',["Keep it holstered and we'll get on.","Quiet day. I distrust it."],["You again. Of course."],respect=["Rook. Glad it's you."],note='Honest, tired, outnumbered.'),
'storekeep':C('Pruitt','Storekeeper',1,'storekeep',["Everything is for sale. Nearly.","Fresh jerky! Fresh is relative."],note='Would sell his own counter.'),
'doctor':C('Doc Webb','Doctor',1,'doctor',["Cough. Good. Stop.","You look worse than my last patient. He's upstairs."],respect=["My favourite corpse."],note='Signed Rook\'s certificate under a gun and has not slept since.'),
'stablehand':C('Wren Talley','Stable keeper',2,'stablehand',["Easy. Not you, the horse.","Mind his left side."],respect=["He likes you. He doesn't like anybody."],note='Prefers horses, says so.'),
'hotelier':C('Agnes Thorne','Hotelier',2,'hotelier',["Rooms are two dollars. Silence is free.","Shoes off on the stairs."],["Some of us sleep, sir."],note='Keeps a perfect register and reads it aloud to nobody.'),
'preacher':C('Reverend Cole','Preacher',1,'preacher',["I read your service. It was short.","The Lord keeps a book too. Better kept."],["Bless this night."],note='Buried Rook in good faith.'),
'townsman':C('Virgil Tate','Rancher',1,'townsman',["Dry year.","They say you were dead."],["Cold one."],respect=["Evening, Mister Rook."],note='Lost his north pasture to a dead man\'s signature.'),
'townsman2':C('Dutch','Card player',0,'townsman2',["You in or are you out?","Cards don't lie. I do."],["The night's for playing."],note='Loses on purpose until he doesn\'t.'),
'townswoman':C('Mrs. Vane','Widow and card sharp',2,'townswoman',["Have you seen my Toby?","Mind the mud."],["Get indoors, all of you."],respect=["God keep you, Mister Rook."],note='Toby\'s mother.'),
'townswoman2':C('Lupe Ortega','Race boss',2,'townswoman2',["You ride or you watch?","Twenty dollars to the brave."],note='Runs the race across Salt Flats.'),
'kid':C('Toby','A boy of nine',2,'kid',["Did it hurt? Being dead?","I saw a wolf once. It was a dog."],["I'm not scared."],note='Wants to be anything dangerous.'),
'miner':C('Gus Harker','Miner',1,'miner',["Silver's in the hill. Trouble's on top of it.","My back's older than me."],respect=["Claim's yours to walk on any time."],note='Officially dead since spring.'),
'trapper':C('Old Pell','Trapper',1,'trapper',["Wind's turning.","You walk loud."],["Keep the fire up."],respect=["Sit. There's stew. Don't ask what."],note='Lives on the ridge, plays cards in town on Saturdays.'),
'marshal':C('Marshal Vale','Federal marshal',2,'marshal',["I've been nine months behind this book.","Keep your hands where God can see them."],note='Came for the Ledger with a warrant and no witnesses.'),
'tully':C('Tully Briggs','Self-declared gunfighter',0,'tully',["Fastest in the county. Ask me.","Did you see me practising?"],note='More mouth than hand.'),
'ruth':C('Ruth Ames','Duelling teacher',2,'ruth',["Shoulders down.","You're thinking. I can hear it."],respect=["Show me that draw again."],note='Left the circuit when it stopped being a contest.'),
'calloway':C('Beau Calloway','Gentleman gambler',0,'calloway',["Charmed, I'm sure.","Careful of the coat."],note='Shot Billy Crane in the back and wore gloves to do it.'),
'silas':C('Silas Crane','Retired gunfighter',1,'silas',["Sit down. You're blocking the light.","I counted once. Then I stopped."],["I sleep light."],note='Billy\'s grandfather.'),
'traveller':C('Traveller','A man going somewhere else',0,'enc_thanks',["I only wanted to see the ocean."],look='miner'),
'pilgrim':C('Pilgrim','A woman going somewhere else',2,'enc_thanks2',["Eleven days on this road. Eleven."],look='stablehand'),
'trader':C('Barnaby','Travelling trader',0,'enc_trader',["Boots! Nearly two of a kind!","Best prices for a mile in any direction."],look='storekeep'),
'pedlar':C('Crooked Abe','Pedlar of maps',1,'enc_pedlar',["X marks the spot. Usually."],look='trapper'),
'gun1':C('Silent Ed Lacey','Gunfighter',1,'enc_gun1',["..."],look='gunslinger'),
'gun2':C('Pony Deal','Gunfighter',0,'enc_gun2',["Is it him? It's him."],look='cutthroat'),
'gun3':C('Marcus Thorn','Gunfighter',1,'enc_gun3',["I've been walking behind you since Tuesday."],look='hunter'),
'deputy':C('Harlan Pike','The Iron Deputy',1,'',[]),'mercer':C('Jack Mercer','Outlaw king',1,'',[]),'widow':C('The Widow','Evangeline Marsh',2,'',[]),'undertaker':C('Ezekiel Moss','Undertaker',1,'',[])}
