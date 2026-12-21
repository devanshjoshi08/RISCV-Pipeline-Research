"""Archive original per-job outputs, omitting input binaries."""
import sys,shutil
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'discovery'))
import records
for g in sys.argv[2:]:
    expected=dict(dev=252,eight=112,new=132,rtldev=18,rtleight=8,rtlnew=22,extra_new=22,extra_eight=8,extra_dev=18)
    src=Path(sys.argv[1])/g
    rows=records.load(src/'summary.csv')
    jobs={r['program']+'_'+r['model']+r['mode']:r for r in rows}
    assert __debug__ and len(jobs)==len(rows)==expected[g]==len(list(src.glob('*/sim.log')))
    assert not (here/(g+'.csv')).exists()
    records.make(here/(g+'.tar.xz'),jobs,src)
    shutil.copyfile(src/'summary.csv',here/(g+'.csv'))
    print(g,len(jobs),flush=True)
