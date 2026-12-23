"""Diagnostic follow-up for endpoint role assignments, no schedule changes."""
from pathlib import Path
import os,subprocess,tempfile
here=Path(__file__).resolve().parent
text=(here/'zstd_gate.cc').read_text()
text=text.replace('Metric minimum,maximum;','vector<pair<vector<int>,Metric>> details;Metric minimum,maximum;')
text=text.replace('for(int f=0;f<12;f++){minimum[f]', 'vector<int> row;for(int j:subset)row.push_back(vars[j].current);details.push_back({row,value});for(int f=0;f<12;f++){minimum[f]')
text=text.replace('if(minimum[8]!=maximum[8]){','''if(minimum[8]!=maximum[8]){
          for(auto&[mask,scores]:details){
             cerr<<"POLICY "<<group.size()<<" "<<scores[8]<<" "<<scores[9]<<" "<<scores[10]<<" "<<scores[11];
             for(size_t k=0;k<subset.size();k++)cerr<<" "<<hex<<vars[subset[k]].pc<<":"<<mask[k]<<dec;
             cerr<<"\\n";
          }''')
text=text.replace('domain.select(1);','domain.select(atoi(getenv("BYTE_ORDER")));')
text=text.replace('proof.get(pc,false,0)','proof.get(pc,atoi(getenv("STRICT")),atoi(getenv("ORDERED")))')
text=text.replace('for(int mode:{0,4,14})','for(int mode:{4})')
text=text.replace('{{0,0},{114,0},{114,2},{96,0},{64,0},{64,2}}','{{0,0},{114,0},{96,0},{64,0}}')
trace=here.parent/'scratch/traces/spec26_phase2/777.zstd_r.sp1.0-16.zstprefix'
with tempfile.TemporaryDirectory(dir=here)as d:
    p=Path(d)/'endpoint.cc';p.write_text(text);exe=Path(d)/'endpoint'
    home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20','-Deval_reference','-fwrapv','-I'+home+'/include','-I.','-I../branches','-I../frontier/cross/.stage',p,'-L'+home+'/lib','-llzma','-lzstd','-lz','-o',exe],cwd=here,check=True)
    import sys
    for i,(order,strict,ordered) in enumerate([(1,0,0),(1,1,0),(2,1,0),(2,1,1),(0,1,0)]):
        print('MODEL',order,strict,ordered,file=sys.stderr,flush=True)
        env=dict(os.environ,SP_ENGINE='1',WA_CACHE='2',BYTE_ORDER=str(order),STRICT=str(strict),ORDERED=str(ordered))
        out=subprocess.run([exe,trace],env=env,cwd=d,check=True,stdout=subprocess.PIPE,text=True)
        for j,line in enumerate(out.stdout.splitlines()):
            if j==0:
                if i==0:print('byte_order,strict,ordered,'+line)
            else:print(order,strict,ordered,line,sep=',',flush=True)
