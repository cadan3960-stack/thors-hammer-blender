"""The cast. Every character is a costume dictionary for rig.py."""
from rig import *
blk=autoramp('#352b3a'); dk=autoramp('#2c2430')
LOOKS={
'rook':dict(hatc=autoramp('#2f2633'),coatc=autoramp('#352c3c'),lining=autoramp('#5a1a24'),mask=RED,vest=autoramp('#4d3d3a'),shirt=autoramp('#8d7c68'),pants=autoramp('#33292f'),band=ramp('#3a1a10','#6a3418','#9a5a2a','#c88844','#f0c878'),extra=('notch',),brim=13,h=1.02),
# --- enemies
'outlaw':dict(hatc=autoramp('#6b4630'),coat='shirt',shirt=autoramp('#8a5a3a'),pants=autoramp('#4a4038'),neck=RED,beard='stubble',band=LEATH,brim=11),
'outlaw2':dict(hatc=autoramp('#4a4030'),coat='jacket',coatc=autoramp('#5a5a44'),shirt=autoramp('#a08a66'),pants=autoramp('#43302a'),mask=autoramp('#3e5a66'),band=LEATH,brim=11),
'gunslinger':dict(hatc=autoramp('#241e2a'),coat='jacket',coatc=autoramp('#463a5a'),vest=autoramp('#7a2a2a'),shirt=autoramp('#c4b494'),pants=autoramp('#2a2630'),beard='goatee',beardc=dk,neck=None,band=GOLD),
'brute':dict(hatc=autoramp('#54402e'),coat='shirt',shirt=autoramp('#9a4232'),pants=autoramp('#5a4a3a'),beard='full',beardc=autoramp('#7a3a1c'),bulk=1.38,h=1.06,extra=('bandolier',),band=LEATH),
'rifleman':dict(hatc=autoramp('#8a7a58'),coat='poncho',coatc=autoramp('#7a6444'),pants=autoramp('#4e4438'),band=RED,neck=autoramp('#4a5a3a'),beard='must',brim=14),
'hunter':dict(hatc=autoramp('#3e3a2c'),coatc=autoramp('#5e5236'),lining=autoramp('#3a2c20'),vest=autoramp('#3a3a30'),shirt=autoramp('#887a5c'),pants=autoramp('#3c342c'),extra=('patch','bandolier','quill'),beard='stubble',band=LEATH,h=1.04),
'sheriffman':dict(hatc=autoramp('#c2aa7e'),coat='jacket',coatc=autoramp('#6a4a30'),vest=autoramp('#3e3440'),shirt=autoramp('#d4c8a8'),pants=autoramp('#5a5060'),badge=True,beard='must',band=LEATH),
'ledgerman':dict(hat='bowler',hatc=dk,coatc=autoramp('#3e4450'),coat='jacket',vest=autoramp('#6a5a2c'),shirt=autoramp('#d8d0bc'),pants=autoramp('#343844'),band=GOLD,beard='must',beardc=dk),
'dead':dict(hatc=autoramp('#4c4e48'),skin=ramp('#26302c','#48584a','#6e8468','#9cb08c','#c8d4b0'),coatc=autoramp('#4a4c46'),lining=autoramp('#2c2e2c'),vest=autoramp('#5a5648'),shirt=autoramp('#8a8a74'),pants=autoramp('#3e403e'),extra=('glow',),rim=(150,210,200),beard='stubble'),
# --- bosses
'deputy':dict(hat='flat',hatc=autoramp('#3a3a48'),coatc=autoramp('#3e4258'),lining=autoramp('#26283a'),pants=autoramp('#34343e'),armor=1,badge=True,bulk=1.42,h=1.16,extra=('helm',),band=GOLD,glove=STEEL,brim=12),
'deputy2':dict(hat='none',hair=autoramp('#a8642e'),coatc=autoramp('#3e4258'),lining=autoramp('#26283a'),pants=autoramp('#34343e'),armor=1,badge=True,bulk=1.42,h=1.16,extra=('scar',),beard='must',beardc=autoramp('#a8642e'),glove=STEEL),
'mercer':dict(hatc=autoramp('#3c2a24'),coatc=autoramp('#5e4030'),lining=autoramp('#7a2a1e'),vest=autoramp('#2e2a34'),shirt=autoramp('#b8a482'),pants=autoramp('#3a3034'),neck=RED,beard='full',beardc=autoramp('#2c2226'),bulk=1.2,h=1.14,band=GOLD,brim=14,extra=('bandolier','scar')),
'widow':dict(hat='veil',hatc=autoramp('#2a2434'),coat='dress',coatc=autoramp('#332a42'),shirt=autoramp('#5a4a6a'),skin=SKIN_P,hair=autoramp('#2a1c20'),band=ramp('#2a0a1c','#561434','#8a204a','#c03a62','#f0708a'),glove=dk,h=1.04,bulk=.86,extra=('bun',),boots=dk,rim=(190,170,240),holster=False),
'undertaker':dict(hat='top',hatc=autoramp('#26232c'),coat='tail',coatc=autoramp('#2e2c36'),lining=autoramp('#3c2c3e'),vest=autoramp('#4a4450'),shirt=autoramp('#c8c4b4'),pants=autoramp('#2a2830'),skin=SKIN_P,beard='goatee',beardc=autoramp('#a8a8a0'),hair=autoramp('#a8a8a0'),band=ramp('#14282a','#1e484a','#2e7672','#58aa9c','#a0e0cc'),h=1.2,bulk=.9,glove=dk,boots=dk,extra=('glow','long'),rim=(160,220,210)),
# --- townsfolk
'odalys':dict(hat='none',coat='apron',coatc=autoramp('#b8a888'),shirt=autoramp('#9a3434'),pants=autoramp('#4a3240'),hair=autoramp('#3a1e18'),skin=SKIN_D,glove=None,belt=False,holster=False,bulk=.94,extra=('bun',)),
'gunsmith':dict(hatc=autoramp('#6a5036'),coat='apron',coatc=autoramp('#5a3c28'),shirt=autoramp('#d8ccb0'),pants=autoramp('#4a4038'),beard='full',beardc=autoramp('#b8b0a4'),glove=None,holster=False,bulk=1.14,band=LEATH,brim=11),
'sheriff':dict(hatc=autoramp('#d0bc94'),coat='jacket',coatc=autoramp('#7a5638'),vest=autoramp('#4a3c2e'),shirt=autoramp('#c8c0a8'),pants=autoramp('#5e4c3e'),badge=True,beard='must',beardc=autoramp('#c4bcb0'),bulk=1.12,band=LEATH),
'storekeep':dict(hat='none',coat='apron',coatc=autoramp('#7a8a6a'),shirt=autoramp('#d0c4a4'),pants=autoramp('#5a4636'),hair=autoramp('#8a5a2a'),beard='must',beardc=autoramp('#8a5a2a'),glove=None,holster=False,belt=False,extra=('glasses',),bulk=1.08),
'doctor':dict(hat='bowler',hatc=autoramp('#4a4450'),coatc=autoramp('#5a5868'),coat='jacket',vest=autoramp('#8a7a4a'),shirt=autoramp('#e0d8c4'),pants=autoramp('#484454'),skin=SKIN_D,glove=None,holster=False,belt=False,extra=('glasses',),band=dk,beard='goatee',beardc=autoramp('#8c8880')),
'stablehand':dict(hatc=autoramp('#a88a54'),coat='shirt',shirt=autoramp('#4e6e7e'),pants=autoramp('#6a5038'),hair=autoramp('#b8743a'),glove=None,holster=False,extra=('long',),bulk=.9,band=LEATH,brim=12),
'hotelier':dict(hat='none',coat='dress',coatc=autoramp('#6a4a70'),shirt=autoramp('#e0d0b8'),lining=autoramp('#6a4a70'),hair=autoramp('#b4aaa0'),glove=None,holster=False,extra=('bun','glasses'),boots=dk,bulk=1.05),
'preacher':dict(hat='flat',hatc=dk,coatc=dk,lining=dk,vest=dk,shirt=autoramp('#ece4d0'),pants=dk,glove=None,holster=False,belt=False,band=dk,beard='full',beardc=autoramp('#d8d4cc'),h=1.05,brim=10),
'townsman':dict(hatc=autoramp('#8a6a44'),coat='jacket',coatc=autoramp('#6e5a44'),shirt=autoramp('#c4b898'),pants=autoramp('#544a44'),glove=None,holster=False,belt=False,band=dk,beard='must'),
'townsman2':dict(hat='cap',hatc=autoramp('#5e6a60'),coat='shirt',shirt=autoramp('#a89468'),pants=autoramp('#4a4a5a'),skin=SKIN_D,glove=None,holster=False),
'townswoman':dict(hat='bonnet',hatc=autoramp('#c8b8a0'),coat='dress',coatc=autoramp('#4e6a7e'),shirt=autoramp('#d8ccb4'),hair=autoramp('#6a3a20'),glove=None,holster=False,boots=LEATH,bulk=.95),
'townswoman2':dict(hat='none',coat='dress',coatc=autoramp('#a05a3c'),shirt=autoramp('#d8ccb4'),hair=autoramp('#2e1c1a'),skin=SKIN_D,glove=None,holster=False,boots=LEATH,bulk=.92,extra=('long',)),
'kid':dict(hat='cap',hatc=autoramp('#7a5a3c'),coat='shirt',shirt=autoramp('#b87a4a'),pants=autoramp('#5a5060'),glove=None,holster=False,h=.7,bulk=.8),
'miner':dict(hat='cap',hatc=autoramp('#8a7a4a'),coat='shirt',shirt=autoramp('#7a4a3c'),pants=autoramp('#4a4650'),beard='full',beardc=autoramp('#8a8078'),glove=LEATH,holster=False),
'trapper':dict(hat='cap',hatc=autoramp('#6a4a30'),coatc=autoramp('#6e5034'),lining=autoramp('#4a3826'),shirt=autoramp('#8a7a5a'),pants=autoramp('#4e4030'),beard='full',beardc=autoramp('#6a3c20'),bulk=1.15,holster=False),
'marshal':dict(hatc=autoramp('#5a5464'),coatc=autoramp('#6a5a4a'),lining=autoramp('#3a3038'),hair=autoramp('#2a1a16'),skin=SKIN_D,vest=autoramp('#3e4a5e'),shirt=autoramp('#d8ccb0'),pants=autoramp('#3e3840'),badge=True,bulk=.95,band=GOLD,extra=('long',)),
# --- duelists / bounties
'tully':dict(hatc=autoramp('#7a2e26'),coat='jacket',coatc=autoramp('#8a6a3a'),vest=autoramp('#3a3444'),shirt=autoramp('#d0c0a0'),pants=autoramp('#4a4248'),beard='must',beardc=autoramp('#b06a2a'),band=GOLD),
'calloway':dict(hatc=autoramp('#dcd0b4'),coatc=autoramp('#d0c4a8'),lining=autoramp('#8a7a6a'),vest=autoramp('#6a5a8a'),shirt=autoramp('#f0e8d8'),pants=autoramp('#b8ac94'),beard='goatee',beardc=autoramp('#d8c48a'),hair=autoramp('#d8c48a'),band=dk,boots=dk,extra=('long',)),
'ruth':dict(hatc=autoramp('#4e3a2a'),coat='jacket',coatc=autoramp('#2e5450'),vest=autoramp('#3a2e2a'),shirt=autoramp('#c8b890'),pants=autoramp('#4a3c34'),hair=autoramp('#a8402a'),bulk=.9,extra=('long',),neck=GOLD,band=GOLD),
'silas':dict(hat='flat',hatc=autoramp('#4a4a3a'),coat='poncho',coatc=autoramp('#4a5a4a'),pants=autoramp('#4a4038'),band=autoramp('#c8a04a'),beard='full',beardc=autoramp('#c8c0b4'),brim=13,extra=('scar',)),
}
PLAYER_ANIMS=None
ENEMY_ANIMS=('idle','walk','run','crouch','hurt','die','jump','fall','handsup','stance','draw','throw','melee','talk','dodge')
NPC_ANIMS=('idle','walk','talk','cower','sit','run')
ENEMIES=('outlaw','outlaw2','gunslinger','brute','rifleman','hunter','sheriffman','ledgerman','dead','deputy','deputy2','mercer','widow','undertaker','tully','calloway','ruth','silas')
