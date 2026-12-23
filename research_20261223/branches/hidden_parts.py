# Candidate controls. For recovered target misses, mask groups of SC updates.
# 1 threshold + component weights, 2 base bias, 4 PC bias, 8 TAGE agreement,
# 16 local loop iteration, 32 GH, 64 F/P/B, 128 L/S/T/Q. Hit labels unaffected.
parts={'none':0,'full':255,'adapt':1,'lm':2,'pc':4,'conf':8,'imli':16,'gh':32,'path':64,'local':128,'shared':11,'specific':244,'address':20,'gehl':224,'history':240,'noadapt':254,'nolm':253,'nopc':251,'noconf':247,'noimli':239,'nogh':223,'nopath':191,'nolocal':127,'bias':14}
parts.update({'tagged':256,'bim':512,'pattern':1024,'weights':2048,'thresh':4096,
 'notagged':247+512+1024,'nobim':247+256+1024,'nopattern':247+256+512,
 'nothresh':254+2048,'noweights':254+4096})
names=list(parts)
def controls(source):
 # Delimit by line-specific markers in the training function only. Keep braces
 # balanced across all preprocessor branches, no change to predictor read path.
 s=source.index('if(ht::learnsc){')
 e=source.index('}if(!ht::learnglobal)',s)
 body=source[s:e]
 spans=[
  (1+2048,'\tif ((LSUM >= 0)', '#define OPTTHRESUPD'),
  (1+4096,'#define OPTTHRESUPD', '\tctrupdate (BiasGEN'),
  (2,'\tctrupdate (BiasGEN','\tctrupdate (BiasPC'),
  (4,'\tctrupdate (BiasPC','#ifdef OTHERTABLES'),
  (8+256,'\tctrupdate (BiasAlt','\tctrupdate(BiasBIM'),
  (8+512,'\tctrupdate(BiasBIM','\tctrupdate(BiasLMHCALT'),
  (8+1024,'\tctrupdate(BiasLMHCALT','#endif'),
  (16,'\tctrupdate (IBIAS','\tGupdate (PC, resolveDir, hist_to_use.GH'),
  (32,'\tGupdate (PC, resolveDir, hist_to_use.GH','\tGupdate (PC ^ (PC >>3), resolveDir, hist_to_use.FHIST'),
  (64,'\tGupdate (PC ^ (PC >>3), resolveDir, hist_to_use.FHIST','#ifdef LOCALH'),
  (128,'#ifdef LOCALH','#endif\n\n\n\n      }'),
 ]
 cuts=[]
 for n,left,right in spans:
    a=body.index(left)
    b=body.index(right,a)
    cuts.append((a,b,n))
    assert b>a and (len(cuts)<2 or a>=cuts[-2][1])
 for a,b,n in reversed(cuts):
    body=body[:a]+f'if(ht::parts&{n}){{\n'+body[a:b]+'}\n'+body[b:]
 return source[:s]+body+source[e:]
