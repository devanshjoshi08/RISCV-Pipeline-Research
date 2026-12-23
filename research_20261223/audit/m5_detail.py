from pathlib import Path
import os,subprocess
s=Path('m5_freq.cc').read_text()
s=s.replace('Counts stats[2]{};', '''Counts stats[2]{};
 std::vector<std::array<int,6>> info(n+1);
 ''')
s=s.replace('for(int k=0;k<a.nout;k++)last[a.out[k]]=i;', '''info[i]={a.nin,a.nout,a.upd,a.offset,a.nout?int(a.out[0]):-1,a.nin>1?int(a.in[1]):-1};
   for(int k=0;k<a.nout;k++)last[a.out[k]]=i;''')
s=s.replace('t.ex8++;t.ex8late+=gap>3;', '''if(!intel&&k==1&&gap>3&&far->all<=issue){
       std::cout<<"detail,"<<argv[2]<<','<<std::hex<<g.recs[far->id].pc<<','<<g.recs[near->id].pc<<','<<r.pc<<std::dec;
       for(int z:{far->base,near->base,base,far->len,near->len,read,i-far->id,i-near->id,gap,int(far->pure),int(near->pure),int(pure)})std::cout<<','<<z;
       for(int v:{far->id,near->id,i})for(int z:info[v])std::cout<<','<<z;
       std::cout<<'\\n';
     }
     t.ex8++;t.ex8late+=gap>3;''')
Path('m5_detail.cc').write_text(s)
driver=Path('m5_freq.py').read_text().replace('m5_freq','m5_detail').replace(",('spec26_prefix.csv','spec26')","")
exec(driver)
