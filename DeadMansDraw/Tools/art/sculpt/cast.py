"""The cast: every character is a costume for body.py, plus the animation list (shared with the joint data the game aims with)."""
import sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import rig as _rig
BLK='#26202c'; DK='#332b38'
LOOKS={
'rook':dict(hatc='#221c2a',coatc='#1f1a29',lining='#4a141c',vest='#2c2630',shirt='#c8b698',pants='#4a3430',band='#8a5a2c',neck='#c4161c',beard='stache_beard',beardc='#2c1d1a',hair='#2c1d1a',glove='#6b4430',boots='#4a2a1c',extra=('notch','spurs','rag'),brim=13.5,h=1.02),
# enemies
'outlaw':dict(hatc='#6b4630',coat='shirt',shirt='#8c5636',shirtx='plaid',pants='#4c453e',neck='#a83024',beard='stubble',band='#3a2219',brim=11.5,hair='#5a3620',boots='#4a2c1c',extra=('brace',),eye='#5a5038'),
'outlaw2':dict(hatc='#4c4232',coat='jacket',coatc='#565a46',vest='#5a4630',shirt='#a08a66',pants='#47332c',mask='#3c6070',band='#2c1c16',brim=11.5,hair='#2a1c16',skin='#b87850'),
'gunslinger':dict(hatc='#231d2a',hat='gambler',coat='jacket',coatc='#4a3c62',vest='#7c2428',shirt='#d0c2a2',pants='#2c2834',beard='goatee',beardc='#241a1c',hair='#241a1c',band='#a87a2a',extra=('tie','chain','spurs'),brim=11.5,glove='#2a2028'),
'brute':dict(hatc='#57432f',coat='shirt',shirt='#9c3c2c',pants='#5c4c3c',beard='full',beardc='#8a3e1a',hair='#8a3e1a',bulk=1.42,h=1.08,extra=('bandolier','belly','brace'),band='#2c1c16',skin='#cf8a62'),
'rifleman':dict(hatc='#8c7a56',coat='poncho',coatc='#7c5f3c',pants='#50463a',band='#b03a24',neck='#4c5c3a',beard='handle',beardc='#4a3020',brim=14.5,shirt='#6e5f4c',extra=('spurs',)),
'hunter':dict(hatc='#3c382c',coatc='#5f4f34',lining='#33261c',vest='#3c3c32',shirt='#8a7a5c',pants='#40362c',extra=('patch','bandolier','quill','hide','highcollar'),beard='stubble',band='#8a6a3a',h=1.04,hair='#4c4038',age=1),
'sheriffman':dict(hatc='#c4aa7c',coat='vestonly',vest='#3e3444',shirt='#d4c6a6',pants='#5c5266',badge=True,beard='must',beardc='#5a3822',hair='#5a3822',band='#4a2c1c',neck='#6a2c2c'),
'ledgerman':dict(hat='bowler',hatc='#2a2632',coatc='#3e4654',coat='jacket',vest='#7a6430',shirt='#e0d6c0',pants='#343a48',band='#b0842e',beard='handle',beardc='#241c20',hair='#241c20',extra=('tie','chain'),glove=None),
'dead':dict(hatc='#474a44',skin='#7f9670',coatc='#474b45',lining='#262a28',vest='#5c5848',shirt='#8c8c74',pants='#3e423e',extra=('glow','notch','rag'),rim=(130,220,200),beard='stubble',hair='#5c6458',age=1,boots='#33302a'),
# bosses
'deputy':dict(hat='flat',hatc='#353647',coatc='#3c4260',lining='#22253a',pants='#343644',vest='#3c4260',armor=1,badge=True,bulk=1.42,h=1.16,extra=('helm','highcollar','spurs'),band='#a87a2a',glove='#5a616e',brim=12.5,boots='#2c2630'),
'deputy2':dict(hat='none',hair='#b06228',coatc='#3c4260',lining='#22253a',pants='#343644',vest='#3c4260',armor=1,badge=True,bulk=1.42,h=1.16,extra=('scar','highcollar','spurs','rag'),beard='handle',beardc='#b06228',glove='#5a616e',boots='#2c2630',age=1,eye='#6a8a9a'),
'mercer':dict(hatc='#38261f',coatc='#5e3d2b',lining='#7a2418',vest='#2e2936',shirt='#c0aa84',pants='#3c3036',neck='#a41c1c',beard='full',beardc='#261c20',hair='#261c20',bulk=1.2,h=1.14,band='#b8862e',brim=14.5,extra=('bandolier','scar','spurs','teeth','hide'),glove='#4a3024'),
'widow':dict(hat='veil',hatc='#2a2236',coat='dress',coatc='#372a4a',shirt='#6a4a78',skin='#d8bcb0',hair='#2e1a20',band='#8a204a',glove='#2a2230',h=1.04,bulk=.94,fem=True,extra=('bun','bow'),boots='#241c28',rim=(200,160,240),eye='#7a4a8a'),
'undertaker':dict(hat='top',hatc='#242029',coat='tail',coatc='#2d2a38',lining='#3c2440',vest='#4c4458',shirt='#cfcab8',pants='#2b2934',skin='#b8b0a4',beard='goatee',beardc='#b4b4ac',hair='#b4b4ac',band='#2c7a70',h=1.2,bulk=.96,glove='#26222c',boots='#1e1a22',extra=('glow','long','tie','chain','highcollar','cape'),rim=(130,230,210),age=1),
# townsfolk
'odalys':dict(hat='none',coat='apron',coatc='#c0ae8a',shirt='#9c2f30',pants='#4c3244',hair='#33201c',skin='#8a5636',belt=None,holster=False,bulk=.98,fem=True,extra=('bun',),eye='#5a3a20'),
'gunsmith':dict(hat='none',coat='apron',coatc='#5f3c26',shirt='#dacbac',pants='#4c443c',beard='full',beardc='#b4aa9c',hair='#b4aa9c',holster=False,belt=None,bulk=1.16,extra=('hide','glasses'),age=1),
'sheriff':dict(hatc='#d2bc90',coat='jacket',coatc='#7c5434',vest='#4c3c2e',shirt='#cac0a6',pants='#604c3e',badge=True,beard='handle',beardc='#c8beb0',hair='#c8beb0',bulk=1.14,band='#5a3520',extra=('chain','belly'),age=1),
'storekeep':dict(hat='none',coat='apron',coatc='#6e8660',shirt='#d4c6a2',pants='#5c4634',hair='#8c5a28',beard='must',beardc='#8c5a28',holster=False,belt=None,extra=('glasses','tie','belly'),bulk=1.08),
'doctor':dict(hat='bowler',hatc='#4a4454',coatc='#5a5a70',coat='jacket',vest='#8c7a46',shirt='#e4dac4',pants='#484658',skin='#7a4a30',holster=False,belt=None,extra=('glasses','tie','chain'),band='#26202c',beard='goatee',beardc='#98948c',hair='#98948c',age=1,eye='#4a3020'),
'stablehand':dict(hatc='#b08c50',coat='shirt',shirt='#4a7084',pants='#6c5036',hair='#bc7436',holster=False,extra=('long','brace'),bulk=.94,fem=True,band='#5a3520',brim=12.5,eye='#4a7a5a'),
'hotelier':dict(hat='none',coat='dress',coatc='#6c4674',shirt='#e0cfb4',hair='#b8aca0',holster=False,fem=True,extra=('bun','glasses','bow'),boots='#2a2028',bulk=1.1,age=1),
'preacher':dict(hat='flat',hatc='#26202c',coatc='#2a2530',lining='#1c181f',vest='#26202a',shirt='#efe6d2',pants='#26222a',holster=False,belt=None,band='#1a161e',beard='full',beardc='#dad4c8',hair='#dad4c8',h=1.05,brim=11,age=1,extra=('longbeard',)),
'townsman':dict(hatc='#8c6a40',hat='gambler',coat='jacket',coatc='#705a42',vest='#4c5a5c',shirt='#c8ba98',pants='#564a44',holster=False,belt=None,band='#2a2024',beard='must',beardc='#4c2f1e',extra=('chain',)),
'townsman2':dict(hat='cap',hatc='#5e6c60',coat='shirt',shirt='#b09a68',pants='#4a4c60',skin='#8a5636',holster=False,extra=('brace',),hair='#221814',eye='#3a2418'),
'townswoman':dict(hat='bonnet',hatc='#d0bea0',coat='dress',coatc='#4a6c86',shirt='#dccfb4',hair='#6c3a1e',holster=False,boots='#4a2c1c',fem=True,bulk=.98,band='#8a3a3a',eye='#4a6a8a'),
'townswoman2':dict(hat='none',coat='dress',coatc='#a8552f',shirt='#dccfb4',hair='#281a18',skin='#8a5636',holster=False,boots='#4a2c1c',fem=True,bulk=.96,extra=('long','shawl'),lining='#3c6a66',eye='#3a2418'),
'kid':dict(hat='cap',hatc='#7c5a38',coat='shirt',shirt='#c07a42',pants='#5c5266',holster=False,h=.72,bulk=.92,extra=('brace',),hair='#a06a34'),
'miner':dict(hat='bowler',hatc='#8c7a46',coat='shirt',shirt='#80442f',shirtx='plaid',pants='#4c4a58',beard='full',beardc='#8c8074',hair='#8c8074',glove='#5a3a24',holster=False,extra=('brace','longbeard'),age=1),
'trapper':dict(hat='fur',hatc='#6e4c2e',coatc='#70502f',lining='#4a3622',shirt='#8c7a58',vest='#5a4630',pants='#50402e',beard='full',beardc='#70401f',hair='#70401f',bulk=1.18,holster=False,extra=('hide','longbeard','cape')),
'marshal':dict(hatc='#5a5468',coatc='#6c5a46',lining='#3a2e38',hair='#2a1a16',skin='#8a5636',vest='#3c4c66',shirt='#dccfb0',pants='#403844',badge=True,fem=True,bulk=1.0,band='#b8862e',extra=('long','spurs'),eye='#4a3020'),
# duelists, bounties
'tully':dict(hatc='#7e2a22',coat='jacket',coatc='#8e6a34',vest='#3a3448',shirt='#d4c29e',pants='#4c4450',beard='handle',beardc='#b86a26',hair='#b86a26',band='#c8922e',extra=('spurs','tie')),
'calloway':dict(hatc='#dccfae',hat='gambler',coatc='#d2c4a2',lining='#8c7a66',vest='#6a5690',shirt='#f2ead8',pants='#bcae92',beard='goatee',beardc='#dcc686',hair='#dcc686',band='#2a2430',boots='#2c2430',extra=('long','tie','chain'),glove='#efe6d2'),
'ruth':dict(hatc='#503a28',coat='jacket',coatc='#285c56',vest='#3a2c28',shirt='#ccba90',pants='#4c3a32',hair='#b0401f',fem=True,bulk=.96,extra=('long','spurs'),neck='#c8902e',band='#c8922e',eye='#4a8a5a'),
'silas':dict(hat='flat',hatc='#4c4a38',coat='poncho',coatc='#485c48',pants='#4c4438',band='#c8a04a',beard='full',beardc='#ccc4b6',hair='#ccc4b6',brim=14,extra=('scar','longbeard'),age=1),
}
def anims():
    A=_rig.anims()
    for p in A['idle']: p.update(fa=(-103,20),ba=(-86,16),ff=(5.6,0),bf=(-5.2,0))
    for p in A['talk']: p.update(ba=(-95,15),ff=(4.5,0),bf=(-4.5,0))
    for p in A['stance']: p.update(hands=('open','relax'),mood=1)
    for p in A['handsup']: p.update(hands=('open','open'),mood=-1)
    for p in A['draw']: p.update(hands=('grip','relax'),mood=1)
    for k in('run','walk','melee'): [p.update(hands=('fist' if k!='walk' else 'relax',)*2) for p in A[k]]
    for i,p in enumerate(A['talk']): p['talk']=(1,.4,.8,0)[i]
    for p in A['hurt']+A['die'][:2]: p.update(mood=-1,talk=.8)
    A['idle'][-1]['blink']=A['idle'][-1].get('blink',False)
    return A
NOARM=_rig.NOARM
ENEMY_ANIMS=('idle','walk','run','crouch','hurt','die','jump','fall','handsup','stance','draw','throw','melee','talk','dodge')
NPC_ANIMS=('idle','walk','talk','cower','sit','run')
ENEMIES=('outlaw','outlaw2','gunslinger','brute','rifleman','hunter','sheriffman','ledgerman','dead','deputy','deputy2','mercer','widow','undertaker','tully','calloway','ruth','silas')
