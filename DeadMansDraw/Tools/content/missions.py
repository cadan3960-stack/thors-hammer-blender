"""Missions. Objectives run in order; "opt" ones are open from the start and pay a bonus."""
STORY,BOUNTY,DUEL,DELIVERY,RESCUE,INVEST,SURVIVAL,EXPLORE,HUNT,CHARACTER,HIDDEN=range(11)
TALK,REACH,KILL,COLLECT,INSPECT,DUELO,BOSS,SURVIVE,EVENT,DELIVER,HUNTO=range(11)
def O(kind,target,text,level='',x=0,count=1,opt=False,bonus=0,begin=''): return dict(kind=kind,target=target,text=text,level=level,count=count,optional=opt,x=x,bonusMoney=bonus,onBegin=begin)
def M(title,type,giver,glevel,desc,obj,requires='',money=0,xp=0,rep=0,item='',n=1,start='',done='',text='',hidden=False): return dict(title=title,giver=giver,giverLevel=glevel,description=desc,type=type,requires=requires,objectives=obj,money=money,xp=xp,reputation=rep,rewardItem=item,rewardCount=n if item else 0,onStart=start,onComplete=done,completeText=text,timeLimit=0,failOnDeath=False,hidden=hidden)
MISSIONS={
'grave':M('Plot Nineteen',STORY,'','dusty_outskirts','You woke under two feet of dirt in Potter\'s Field. They did not dig deep, and they did not check.',[
  O(INSPECT,'headstone','Read the stone you crawled out from under','dusty_outskirts',208),
  O(KILL,'q_diggers','Settle up with the gravediggers','dusty_outskirts',1150,2),
  O(COLLECT,'grave_page','Search their strongbox','dusty_outskirts',1260),
  O(REACH,'dusty_creek','Walk into Dusty Creek','dusty_creek')],money=10,xp=120,done='start dead_man',text='You are dead, buried and on your feet.'),
'dead_man':M('A Dead Man Walks In',STORY,'','dusty_creek','A ledger page with your name on it, signed by an undertaker named Moss. Somebody in Dusty Creek knows what it means.',[
  O(TALK,'odalys','Ask at the saloon. Odalys hears everything','saloon'),
  O(TALK,'sheriff','Show the sheriff the page','sheriff'),
  O(TALK,'gunsmith','See Hollis about a man in armour','gunsmith'),
  O(EVENT,'range','Shoot the gallery in the yard by the gunsmith','range_yard',300,opt=True,bonus=15)],requires='md:grave',money=30,xp=150,rep=5,item='ammo_rev',n=24,done='start pike'),
'pike':M('The Law of One Man',STORY,'sheriff','sheriff','Harlan Pike was a deputy until he found he could do without the sheriff. He runs the silver claim at Red Rock in plate armour, on a deed signed by a dead man.',[
  O(REACH,'red_rock','Ride east to Red Rock Desert','red_rock'),
  O(TALK,'miner','Find the man Pike threw off the claim','red_rock',420),
  O(KILL,'q_claim',"Clear Pike's deputies off the claim",'pikes_claim',1000,5),
  O(INSPECT,'claim_book',"Find proof in Pike's house",'pikes_claim',1420),
  O(BOSS,'iron_deputy','Face the Iron Deputy','pikes_claim',1720)],requires='md:dead_man',money=80,xp=300,rep=15,item='iron',done='flag toby_gone\nstart raid',text='The sign came down the same afternoon.'),
'raid':M('Hold the Street',STORY,'sheriff','dusty_creek','Word of Pike travelled. Jack Mercer is sending riders to make an example of Dusty Creek.',[
  O(TALK,'sheriff','Stand with the sheriff in the main street','dusty_creek',860),
  O(SURVIVE,'raid','Hold the street until they break','dusty_creek',1100)],requires='md:pike',money=60,xp=260,rep=15,item='bandage',n=3,done='start cards',text='They broke. They took the doctor with them when they went.'),
'cards':M('House Rules',STORY,'sheriff','dusty_creek','Mercer took Doc Webb to patch up his wounded. The doctor signed your death certificate. You have questions, and he has an appointment with a rope.',[
  O(REACH,'deadmans_canyon',"Follow the canyon road",'deadmans_canyon'),
  O(REACH,'mercers_camp',"Cross the canyon to Mercer's camp",'mercers_camp'),
  O(KILL,'q_camp','Thin out the camp','mercers_camp',800,4),
  O(TALK,'doctor','Speak to the doctor through the bars','mercers_camp',1290),
  O(BOSS,'black_jack','Sit down with Black Jack Mercer','mercers_camp',1560),
  O(COLLECT,'marsh_page',"Open Mercer's strongbox",'mercers_camp',2080),
  O(EVENT,'disc_high_ledge','Find the high ledge above the canyon','deadmans_canyon',1700,opt=True,bonus=25)],requires='md:raid',money=120,xp=400,rep=15,item='bigtonic',n=1,done='start widow_trail',text='The doctor went home. The jack of spades did not.'),
'widow_trail':M('Nine Days',STORY,'','blackwater','Somebody has been following you since the grave. She has a rifle with your name on it, and a page in Moss\'s handwriting that says why.',[
  O(REACH,'blackwater','Take the ridge trail from the Outskirts','blackwater'),
  O(TALK,'trapper','Ask Old Pell who has been on the ridge','trapper_cabin',280),
  O(INSPECT,'wt_*','Read her trail','blackwater',2200,3),
  O(REACH,'high_pass','Go up to the High Pass','high_pass'),
  O(BOSS,'widow','Meet the Widow','high_pass',900)],requires='md:cards',money=60,xp=420,done='start mercy',text='The wind dropped after. It had been blowing for nine days.'),
'mercy':M('A Town Called Mercy',STORY,'','ghost_town','Every page points to Mercy: a town that would not sell its water, and then was not there to ask. Moss keeps his book under the church.',[
  O(REACH,'ghost_town','Go west of the Outskirts to Mercy','ghost_town'),
  O(INSPECT,'mercy_*','Find out what happened to the town','ghost_town',1100,3),
  O(COLLECT,'crypt_key','Find the vestry key. Try the old saloon','ghost_saloon',700),
  O(REACH,'crypt','Go down under the church','crypt'),
  O(COLLECT,'ledger','Take the Ledger','crypt',1780)],requires='md:widow_trail',money=80,xp=420,rep=10,done='start balance',text='Two hundred and eleven names. Yours is the only one crossed out twice.'),
'balance':M('Balance the Book',STORY,'','ghost_town','He is waiting in the burying yard, with the bell rope in one hand. He has already dug the hole.',[
  O(REACH,'mercy_yard','Go to the burying yard','mercy_yard'),
  O(BOSS,'undertaker','Close your account with Ezekiel Moss','mercy_yard',560),
  O(TALK,'marshal','Give the Ledger to somebody, or to nobody','mercy_yard',980)],requires='md:mercy',money=200,xp=800,rep=20),
# ---- side work
'paper':M('Paper Work',BOUNTY,'sheriff','sheriff','Sheriff Bell pays for the men on his board. He pays more for the ones who can still complain about it.',[
  O(EVENT,'bounty_paid','Bring in a bounty and collect from the board','sheriff',140),O(EVENT,'captured','Take somebody alive. Hurt them, and they may give up','',0,opt=True,bonus=30)],requires='md:dead_man',money=25,xp=140,rep=5),
'proper_tool':M('A Proper Tool',CHARACTER,'gunsmith','gunsmith','Hollis cannot stand to see a man carry a gun that fits nobody in particular.',[O(EVENT,'customized','Have Hollis fit a part to one of your guns','gunsmith',230)],requires='md:dead_man',money=0,xp=100,item='knife',n=4),
'legs':M('Something With Legs',CHARACTER,'stablehand','stable','Wren Talley says you walk like a man who has been let down by feet.',[O(EVENT,'horse','Buy a horse from Wren','stable',260),O(EVENT,'mount','Call your horse outdoors and get on','dusty_creek',0)],requires='md:dead_man',xp=120,item='apple',n=5),
'doc_orders':M("Doctor's Orders",DELIVERY,'doctor','doctor','Old Pell\'s lungs are bad and he is too proud to come down the ridge for it.',[O(DELIVER,'pell_medicine','Take the parcel to Old Pell on Blackwater Ridge','trapper_cabin',280),O(TALK,'doctor','Tell Doc Webb it got there','doctor',240)],requires='md:dead_man !m:cards',money=45,xp=160,rep=5,item='medicine',n=2,start='give pell_medicine'),
'winter_meat':M('Winter Meat',HUNT,'trapper','trapper_cabin','Pell cannot hunt this year. The wolves can.',[O(HUNTO,'deer','Hunt deer on the ridge. Do not use buckshot','blackwater',500,3),O(HUNTO,'wolf','Thin out the wolves','blackwater',1900,2),O(TALK,'trapper','Tell Old Pell','trapper_cabin',280)],requires='md:doc_orders',money=40,xp=200,rep=5,item='hunting'),
'whiskey':M('The Good Whiskey',DELIVERY,'odalys','saloon','Twelve bottles of Kentucky, Odalys\'s mark on the lid, last seen going into a cave in Deadman\'s Canyon.',[O(COLLECT,'whiskey_crate','Recover the crate from the smugglers\' cave','smugglers_cave',1560),O(TALK,'odalys','Bring it back. Unopened','saloon',250)],requires='md:dead_man',money=75,xp=200,rep=5,item='whiskey',n=3),
'missing_boy':M('The Boy in the Hill',RESCUE,'townswoman','dusty_creek','Toby Vane heard there was silver in the Red Rock mine. He is nine, and has not been seen since breakfast.',[O(REACH,'silver_mine',"Go into the silver mine beyond Pike's Claim",'silver_mine'),O(TALK,'kid','Find Toby','silver_mine',2150),O(KILL,'q_mine','Make the way out safe','silver_mine',1200,3),O(TALK,'townswoman','Tell Mrs. Vane. The street by day, the saloon by night','dusty_creek',1400)],requires='f:toby_gone',money=40,xp=260,rep=15,item='horseshoe'),
'hold_mine':M('Night Shift',SURVIVAL,'miner','pikes_claim','Pike is gone but his payroll is not. They are coming back for the silver, and Gus has a pick and a bad back.',[O(REACH,'pikes_claim','Meet Gus by the rails','pikes_claim',1690),O(SURVIVE,'mine','Hold the mine mouth','pikes_claim',1690),O(TALK,'miner','Speak to Gus','pikes_claim',1620)],requires='f:beat_iron_deputy',money=90,xp=240,rep=10,item='silver_ore',n=4),
'crane_case':M('Who Shot Billy Crane',INVEST,'silas','saloon','Silas Crane\'s grandson was found on the Outskirts with his gun still strapped down. The town calls it a fair fight.',[O(INSPECT,'cc_body','Look at the ground where Billy died','dusty_outskirts',1840),O(INSPECT,'cc_ticket','Search the hotel. He had company that week','hotel',560),O(INSPECT,'cc_gun','Check the gunsmith\'s repair book','gunsmith',520),O(DUELO,'calloway','Call out Beau Calloway','saloon',380),O(TALK,'silas','Tell Silas','saloon',580)],requires='md:dead_man',money=60,xp=320,rep=10,item='watch'),
'quick_list':M('The Quick List',DUEL,'ruth','range_yard','There are three people in the county Ruth Ames would call quick. She put herself second.',[O(DUELO,'tully,ruth,silas','Beat Tully, Ruth and Silas on the draw','',0,3)],requires='md:dead_man',money=100,xp=400,rep=5,item='bigtonic'),
'maps':M('The Edges of the Map',EXPLORE,'hotelier','hotel','Agnes Thorne is finishing her late husband\'s map. He left out the parts that frightened him.',[O(EVENT,'disc_*','Find places worth putting on a map','',0,10),O(TALK,'hotelier','Describe them to Agnes','hotel',180)],requires='md:dead_man',money=110,xp=300,rep=5),
'flats':M('Twenty Dollars to the Brave',EXPLORE,'townswoman2','salt_flats','Lupe Ortega runs a race across Salt Flats. Jump the bales. Mind the other riders, they will not mind you.',[O(EVENT,'race','Ride the race','salt_flats',170),O(TALK,'townswoman2','See Lupe about the result','salt_flats',170)],requires='md:dead_man',money=20,xp=150),
'stones':M('Flowers for Nobody',HIDDEN,'inspect:lonely_1','dusty_outskirts','',[O(INSPECT,'lonely_*','Tend the lonely graves','',0,3)],money=0,xp=250,item='antique',done='honor 10\ntoast Flowers for Nobody|At the third grave, wrapped in oilcloth, somebody had left a gun for whoever came last.',hidden=True)}
