import random,statistics,sys,csv,collections,math
for f in sys.argv[1:]:
    by=collections.defaultdict(dict)
    for r in csv.DictReader(open(f)):
        by[int(r['half']),int(r['m']),r['method'],int(r['R'])][int(r['rep'])]=r
    print(f)
    print('half m method R reps mean_ms med_ms rows rerun_pct bad_token bad_conf bad_rows ratio_vs_dense ratio_vs_tiled CI_dense_lo CI_dense_hi')
    for key,r in sorted(by.items()):
        h,m,method,k=key
        reference=by[h,m,'dense',m];tiles=by.get((h,m,'tiled',k),reference)
        assert r.keys()==reference.keys()==tiles.keys()
        get=lambda key:[float(v[key]) for v in r.values()]
        ratio=lambda base:[float(base[j]['ms'])/float(row['ms']) for j,row in r.items()]
        a=ratio(reference);b=ratio(tiles)
        rng=random.Random(441927)
        rr=sorted(statistics.geometric_mean(rng.choices(a,k=len(a))) for _ in range(3000))
        print(*key,len(r),*[round(x,4) for x in (statistics.mean(get('ms')),statistics.median(get('ms')),statistics.mean(get('rows')),100*statistics.mean(get('stage2')),sum(get('wrong_token')),sum(get('wrong_conf')),sum(get('wrong_rows')),statistics.geometric_mean(a),statistics.geometric_mean(b),rr[74],rr[2924])])
