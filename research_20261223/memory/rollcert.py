import csv,sys,collections
for file in sys.argv[1:]:
 rows=list(csv.DictReader(open(file))); classes=collections.defaultdict(list)
 print(file,'order','base / any_correct / pc_correct per 100 ld, errors/kI, 32 ready%, multi%, no_store%, conflict%, no-SP aligned%, load_parent%, incorrect EA static_src%, changed_data_bad')
 def report(key,rr):
    s=lambda field:sum(int(r[field]) for r in rr)
    correct=s('pc_correct') or 1; total=s('pc') or 1
    print(str(key).ljust(25),*(f'{100*s(k)/s("ld"):5.2f}' for k in ['base','any_correct','pc_correct']),f'{1000*(s("pc")-s("pc_correct"))/s("insn"):.4f}',*(f'{100*s(k)/correct:5.1f}' for k in ['pc_ready_32','pc_multi','pc_no_store_64','pc_conflict','pc_plain8','pc_fromload']),f'{100*s("pc_addr_bad")/total:.3f}',s("pc_data_bad"),s("basebad"),s("pc_same_val_diff_ea"))
 for r in rows:
    key=tuple(int(r[k]) for k in ('delay','bytes','threshold'))
    classes[key].append(r)
    if key==(64,1,30):report(r['trace'],[r])
 for key,rr in classes.items():report(key,rr)
