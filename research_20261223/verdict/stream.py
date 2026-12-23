from generate import D,R,S,subprocess,os,csv,sha
body=(D/'sim.cc').read_text()
for a,b in [('    void run(){','    #include "stream.hh"\n    void run(){'),('if(pf>=2&&x.center==2){','''if(load&&pf==4)enqueue(x.addr+dist,c);
                    if(load&&pf==5)for(int j=1;j<=dist;j++)enqueue(x.addr+j,c);
                    if(load&&(pf==6||pf==7))stream(x.addr,c);
                    if(pf>=2&&pf<=3&&x.center==2){''')]:
    assert body.count(a)==1
    body=body.replace(a,b)
(S/'stream.cc').write_text(body)
subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20','-Wall','-Wextra','-I'+str(D),S/'stream.cc','-o',S/'stream'],check=True)
cases=[(4,4),(4,12),(4,32),(5,2),(5,4),(6,4),(6,12),(6,32),(7,4),(7,12)]
ref=list(csv.DictReader((D/'panel.csv').open()))
with (D/'streams.csv').open('w')as out:
    print(','.join(ref[0]),file=out)
    for row in csv.DictReader((D/'input.csv').open()):
        name=row['name']
        f=S/(name+'.bin');assert sha(f)==row['event_sha']
        for pf,lead in [(0,0)]+cases:
            raw=subprocess.check_output([S/'stream',f,str(pf),str(lead),'03','20','384','32','170'],text=True)
            for m,line in zip('03',raw.splitlines(),strict=True):
                data=name+','+line
                if pf==0:assert data==next(','.join(r.values())for r in ref if r['name']==name and r['mode']==m and r['pf']=='0')
                else:
                    x=line.split(',')
                    assert x[10:12]==[row['errors'],row['site_errors']]and int(x[13])<=int(row['data'])
                    print(data,file=out,flush=True)
            print(name,pf,lead,[v.split(',')[7]for v in raw.splitlines()],flush=True)
