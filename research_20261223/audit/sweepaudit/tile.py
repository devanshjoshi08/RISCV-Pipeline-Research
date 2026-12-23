"""Same projection order in narrow tiles. Reuse the weight-orientation harness build logic."""
from pathlib import Path
source=Path('transpose.py').read_text()
a=source.index('decoder=patch(decoder,')
b=source.index('model=patch(model,',a)
source=source[:a]+'''
decoder=decoder[:decoder.index("static Vec project(")]+P('tiles.hh').read_text()+decoder[decoder.index("struct Layer {"):]
cost=patch(cost,"for(int b:{1,4,12})","for(int b:{1,4})")
'''+source[b:]
source=source.replace('tmp[i*d+j]=w[j*width+i]', 'tmp[(j/16)*16*width+i*16+j%16]=w[j*width+i]')
exec(compile(source,'tile.py','exec'))
