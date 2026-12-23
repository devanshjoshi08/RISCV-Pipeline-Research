from stage import stage
def patch(code):
 rows=code.splitlines(keepends=True)
 # Numbering is in the original pinned header, independent of instrumentation.
 sites=[1401,1410,1414,1681,1733,1735]
 for j,i in enumerate(sites):
   assert rows[i-1].count('MYRANDOM ()')==1,(i,rows[i-1])
   rows[i-1]=rows[i-1].replace('MYRANDOM ()',f'(erng::seed<0?MYRANDOM ():erng::draw({j}))')
 code=''.join(rows)
 def edit(a,b):
   nonlocal code
   assert code.count(a)==1,(a,code.count(a))
   code=code.replace(a,b)
 edit('            //HistoryUpdate (PC, brtype, taken, nextPC, active_hist.phist,', '            erng::begin(seq_no,1);\n            //HistoryUpdate (PC, brtype, taken, nextPC, active_hist.phist,')
 edit('            const auto& pred_time_history = pred_time_histories.at(pred_hist_key);','            erng::begin(seq_no,2);\n            const auto& pred_time_history = pred_time_histories.at(pred_hist_key);')
 edit('            update(PC, resolveDir, pred_taken, nextPC, pred_time_history);','            erng::notice(pred_taken,predDir,resolveDir,pred_time_histories.size(),LVALID);\n            update(PC, resolveDir, pred_taken, nextPC, pred_time_history);')
 edit('            if(pred_taken != resolveDir)  // incorrect loophhist updates in spec_update','            bool loop_issue=erng::repair?erng::issuepred:pred_taken;\n            if(loop_issue != resolveDir)  // incorrect loophhist updates in spec_update')
 key=code.index('            bool loop_issue=erng::repair')
 stop=code.index('#endif',key)
 code=code[:key]+code[key:stop].replace('pred_taken != predloop','loop_issue != predloop').replace('pred_taken != resolveDir','loop_issue != resolveDir')+code[stop:]
 return code
if __name__=='__main__':stage('event',edit=patch)
