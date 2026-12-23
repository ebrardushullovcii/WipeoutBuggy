# name, race number, enamel, trim, accent, hair, highlights, skin, shade, blush
teams=[
[('Ria','07','00b6b2','ff3655','ffdb32','b52d17','ff7b23','ffac66','d76732','f76b4d'),
 ('Lime','17','91d413','073969','fffa72','271739','733265','c56039','8e3824','b73e2d'),
 ('Plum','27','8533de','ff5f17','30eee5','ffbf27','fff395','f78b50','ad472b','ef5942')],
[('Jett','44','ff3980','00a5a1','ffcc16','321728','6b3541','a74c2f','652333','95372b'),
 ('Soda','48','ff7511','6234c5','4ee9cc','441d26','d57128','c56436','773021','b8472f')],
[('Tug','90','ec3627','123458','ffb700','ede4c6','ffffff','f18e54','ae4026','ea5136'),
 ('Squall','99','1555b9','e12337','ffb900','492334','99503b','cc663f','81352d','c24036')]]
def swatches(row):
 name,num,A,B,C,H,G,S,D,P=row
 return dict(paint=(A,.29,0),trim=(B,.37,0),pop=(C,.34,0),root=(H,.49,0),glint=(G,.38,0),pink=(P,.53,0),shade=(D,.55,0),ink=('201326',.48,0),navy=('0c233b',.46,0),black=('171927',.62,0),tread=('2b2935',.64,0),steel=('adc3c6',.29,.7),gun=('486172',.36,.66),gold=('ffb631',.28,.57),white=('fff9e9',.28,0),cream=('ffefcd',.4,0),lamp=('ff2509',.16,0),ice=('5bfff7',.19,0),orange=('ff6b16',.41,0),rope=('d49051',.63,0),sea=('00bab8',.29,0),lip=('ad1339',.56,0),zinc=('fff9cf',.46,0),yellow=('ffbe19',.33,0),blush=('ff4367',.38,0),indigo=('372968',.28,0))
rects=dict(face=(0,0,1024,512),skin=(1024,0,512,256),hair=(1536,0,256,256),iris=(1792,0,256,256),short=(1024,256,512,256),badge=(1536,256,256,256),plate=(1792,256,256,256),shirt=(0,512,1024,512),wrap=(1024,512,1024,512),wood=(0,1024,512,128))
for i,n in enumerate(swatches(teams[0][0])):rects[n]=(512+i%12*128,1024+i//12*64,128,64)
