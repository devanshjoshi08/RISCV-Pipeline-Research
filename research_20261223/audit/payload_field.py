from pathlib import Path
s=Path('store_pointer.cc').read_text()
s=s.replace('struct AddressState{deque<Window> items;int last=0;};','struct AddressState{std::vector<Window> items;int last=0,head=0;};')
s=s.replace('vector<unsigned> choices(n+1);','''vector<unsigned> choices(n+1);
 vector<int> addrReady(n+1),prevLine(2*n+2);
 long counters[3][20]{};''')
s=s.replace('if(ld){\n   auto &prev=prior[pc];bool stride=prev.count>=2&&((prev.latest+prev.delta)>>6)==(ld>>6);','''if(ld||st){
   int issue=g.times[i].ren+2;
   for(int k=0;k<r.parents;k++)issue=max(issue,g.times[r.producer[k]].done);
   addrReady[i]=issue+1;
  }
  if(ld){
   auto &prev=prior[pc];bool stride=false;
   if(prev.count>=2)for(int k=1;k<=8;k++)stride|=((prev.latest+k*prev.delta)>>6)==(ld>>6);''')
s=s.replace('int last=state[line].last;', '''int last=state[line].last;
     bool reach=false,possible=false,fromLoad=false;
     for(int shift=-4;shift<=4&&!fromLoad;shift++)if(shift){
       auto it=state.find(line-shift);if(it==state.end())continue;
       for(int o=it->second.head;(o>>1)>last&&i-(o>>1)<=2048;o=prevLine[o]){ int j=o>>1;
        possible=true;
        if(addrReady[j]+r.lat<=issue){
         reach=true;fromLoad|=g.recs[j].lat>=4;
         if(fromLoad)break;
        }
       }
     }''')
s=s.replace('bool raw=false,ready=false,timely=false,direct=false,exact=false,load=false,loadDirect=false;', '''bool raw=false,ready=false,timely=false,direct=false,exact=false,load=false,loadDirect=false;
     bool srcNear=false,first=false,recent=false,unique=false;
     int offsets=0;''')
s=s.replace('}else{\n        load|=fit;loadDirect|=fit&&!shift;', '''}else{
        load|=fit;loadDirect|=fit&&!shift;
        if(fit){offsets|=1<<(shift+1);first|=!last;recent|=i-v.i<=256;}''')
s=s.replace('choices[i]=1|int(raw)<<1|int(ready)<<2|int(timely)<<3|int(direct)<<4|int(extra)<<5|int(extra&&direct)<<6|int(load)<<7;', '''bool residual=load&&!stride&&!reach;
     bool strict=load&&!stride&&!possible;
     bool obs[]={load,loadDirect,reach,possible,stride,residual,strict,residual&&loadDirect,residual&&recent,residual&&first,strict&&loadDirect,strict&&!loadDirect,reach||stride,reach||stride||load,load&&!reach,load&&!possible};
     int z=(r.lat==13?0:r.lat==42?1:2);
     for(int k=0;k<16;k++){counters[z][k]+=obs[k];choices[i]|=int(obs[k])<<k;}
     counters[z][16]++;''')
s=s.replace('state[ld>>6].last=i;', 'prevLine[2*i]=state[ld>>6].head;state[ld>>6].head=2*i;state[ld>>6].last=i;')
s=s.replace('state[st>>6].last=i;', 'prevLine[2*i+1]=state[st>>6].head;state[st>>6].head=2*i+1;state[st>>6].last=i;')
s=s.replace('while(!q.empty()&&q.front().i+2048<i)q.pop_front();','if(q.size()>32&&q.front().i+2048<i)q.erase(q.begin(),find_if(q.begin(),q.end(),[&](auto&v){return v.i+2048>=i;}));')
s=s.replace('int deltas[8]{};','int deltas[16]{};').replace('for(int k=0;k<8;k++){','for(int k=0;k<16;k++){')
s=s[:s.index(' for(int k=1;k<4;k++){')]+''' for(int k=0;k<16;k++){
    cout<<argv[2]<<','<<intel<<','<<k;
    for(int j=0;j<3;j++)cout<<','<<counters[j][k];
    cout<<','<<old<<','<<deltas[k]<<'\\n';
 }
}
'''
Path('payload_field.cc').write_text(s)
s=Path('store_pointer.py').read_text().replace('store_pointer','payload_field')
s=s[:s.index("print('name,")]+"""print('name,intel,method,L2,LLC,DRAM,old,delta',flush=True)
"""+s[s.index('for manifest,folder'):];exec(s)
