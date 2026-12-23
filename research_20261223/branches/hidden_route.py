def inject(source):
 lines=source.splitlines(keepends=True)
 keys=[1819,1837,1842,1856,1860,1864,1880,1881,1891,1916,1947,1948,1949,1964,1969]
 for slot,number in enumerate(keys):
   line=lines[number-1]
   assert line.count('MYRANDOM ()')==1
   lane=['0','i','i','0','0','0','0','0','i','i*2+j','ht::placed_bank','ht::placed_bank','ht::placed_bank','i*2+j','i*2+j'][slot]
   lines[number-1]=line.replace('MYRANDOM ()',f'(ht::seed<0?MYRANDOM ():ht::number({slot},{lane}))')
 source=''.join(lines)
 for needle,after in [
  ('    predTSC = pred_taken;', '    predTSC = pred_taken;\n    if(ht::nosc&&!pred_time_predict)return pred_taken;'),
  ('ALLOC &= (predTSC != resolveDir) ;','ALLOC &= ht::allow(ALLOC, predTSC!=resolveDir, tage_pred!=resolveDir);'),
  ('if (predSC == resolveDir)','if ((ht::decouple_u ? tage_pred : predSC) == resolveDir)'),
  ('int MaxNALLOC =','if(ht::roi)ht::stats->accepted++; int MaxNALLOC ='),
  ('NA++;','NA++;ht::placed_bank=i;if(ht::roi)ht::stats->writes++;'),
  ('if (TICK >= BORNTICK)\n\t  {','if (TICK >= BORNTICK)\n\t  {if(ht::roi)ht::stats->resets++;'),
 ]:
   assert source.count(needle)==1,(needle,source.count(needle))
   source=source.replace(needle,after)
 return source
