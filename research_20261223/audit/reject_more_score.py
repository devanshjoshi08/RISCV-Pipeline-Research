import csv,collections,struct,sys
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow('width panel mode n retained sparse active_eager projected passes onepass savedRowsOverInitPrior'.split())
for w in [2,4]:
    summary=[]
    for a in ['smol','qwen']:
        for b in ['early','late']:
            base=f'reject_{a}_{b}_{w}'
            try:more=list(csv.DictReader(open(base+'_more.csv')))
            except FileNotFoundError: continue
            if len(more)!=3840:continue
            main={(x['sid'],x['draw'],x['mode']):x for x in csv.DictReader(open(base+'.csv'))}
            assert len(main)==2560
            paths=list(csv.DictReader(open(base+'_paths.csv')))
            assert len(paths)==sum(int(x['needed']) for x in main.values() if x['mode']=='all')
            with open(base+'.meta','rb')as f:
                req,nodes,D,V,width,parents,draws=struct.unpack('<7i',f.read(28))
                assert req==draws==16 and width==w and parents==(nodes-1)//w
                for sid in range(req):
                    for i in range(parents):
                        count,ct=struct.unpack('<ii',f.read(8))
                        assert width<=ct<=count<=width+24+32
                        ws=[struct.unpack('<id',f.read(12)) for _ in range(count)]
                        assert len(set(k for k,q in ws))==count and all(k<V and q>0 for k,q in ws)
                        Q=struct.unpack(f'<{w}d',f.read(8*w))
                        for j in range(w):
                            assert sum(q for _,q in ws[j:])<=Q[j]*(1+1e-12)
                        U=struct.unpack(f'<{w*draws}d',f.read(8*w*draws))
                        assert all(0<u<1 for u in U)
                assert not f.read(1)
            init={(x['sid'],x['draw']):int(x['kept']) for x in more if x['mode']=='initial_prior'}
            for x in more:
                key=x['sid'],x['draw'],x['mode']
                if key in main:
                    assert all(main[key][c]==x[c] for c in ('digest','kept','probes','eager'))
                x['panel']=f'{a}_{b}'
                x['saved']=init[key[:2]]-int(x['kept'])
                summary.append(x)
    for panel in sorted({x['panel'] for x in summary})+['pooled']:
        for mode in ['all','prior','plain','cond','context','initial','initial_prior','group','toponly','top8','richplain','rich','rich_exact']:
            g=[x for x in summary if x['mode']==mode and (panel=='pooled'or panel==x['panel'])]
            sums=lambda c:sum(int(x[c]) for x in g)
            out.writerow([w,panel,mode,len(g),*[sums(c)for c in ['kept','probes','eager','predRows','predPasses']],sum(int(x['predPasses'])==1 for x in g),sums('saved')])
