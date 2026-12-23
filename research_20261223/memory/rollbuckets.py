import csv,sys,collections
for file in sys.argv[1:]:
 rows=list(csv.DictReader(open(file))); groups=collections.defaultdict(list)
 print(file,'active avg/high%, pieces/load then %pieces for present actual full partial first-overflow(1,2,3) and 2 causes new/alias/partial, %load 2 bad, %split')
 def report(n,g):
    s=lambda k:sum(int(r[k]) for r in g)
    print(str(n).ljust(25),f'{s("active")/s("loads"):4.1f}',f'{100*s("active_high")/s("loads"):4.1f}',f'{s("pieces")/s("loads"):.2f}',*(f'{100*s(k)/s("pieces"):5.2f}' for k in ['any','actual','full','partial','one_count_bad','two_count_bad','three_count_bad','newer_cause','alias_cause','partial_cause']),f'{100*s("two_ld_bad")/s("loads"):.2f}',f'{100*s("raw200")/s("loads"):.2f}')
 for r in rows:
    k=tuple(int(r[key]) for key in ['config','fragment','hashed','tail']);groups[k].append(r)
    if k==(1,8,0,0):report(r['trace'],[r])
 for k,g in groups.items():report(k,g)
