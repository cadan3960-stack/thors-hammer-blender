"""Later recruits to the cast, kept apart so that adding one does not rebake everybody else."""
import cast
ENEMIES=('cutthroat','bomber','captain'); OUTFITS=('rook2','rook3')
LOOKS={
'cutthroat':dict(hat='none',hair='#231619',coat='vestonly',vest='#5c2420',shirt='#8a8066',pants='#3c4048',mask='#a8321f',skin='#b8764c',extra=('scar','bandolier','brace'),band='#2c1c16',glove='#3a2620',boots='#3c261c',bulk=.95,eye='#3a2a1c'),
'bomber':dict(hat='bowler',hatc='#4a3c34',coat='apron',coatc='#6a4026',shirt='#a89060',pants='#4a4a42',beard='full',beardc='#c05a22',hair='#c05a22',extra=('glasses','bandolier','belly'),band='#c8401c',glove='#2c2420',bulk=1.14,boots='#3a2a20'),
'captain':dict(hatc='#1f1a24',coatc='#7a1f26',lining='#c8902e',vest='#2c2830',shirt='#e0d0ac',pants='#302c38',band='#d8a040',neck='#d8a040',beard='handle',beardc='#1c1418',hair='#1c1418',brim=15.5,h=1.1,bulk=1.12,extra=('bandolier','quill','spurs','highcollar','chain'),glove='#2a2028',boots='#241a1c',eye='#5a3a18'),
'rook2':dict(hatc='#d6c8a6',coatc='#cdbb94',lining='#8a2c20',vest='#5c4434',shirt='#efe4cc',pants='#6a5744',band='#8a2a1c',neck='#2c5566',beard='stache_beard',beardc='#2c1d1a',hair='#2c1d1a',glove='#7a5036',boots='#6a4428',extra=('notch','spurs','rag'),brim=13.5,h=1.02),
'rook3':dict(hatc='#6e5234',coat='poncho',coatc='#2f6a66',lining='#c8902e',vest='#3a2c28',shirt='#b8a47c',pants='#4c4438',band='#c8902e',neck='#c8641c',beard='stache_beard',beardc='#2c1d1a',hair='#2c1d1a',glove='#6b4430',boots='#4a2a1c',extra=('notch','spurs'),brim=14,h=1.02),
}
cast.LOOKS.update(LOOKS)
