"""Repeat the clock shift with the independent audit lane-validity patch."""
import csv, difflib, os, sys
from build import c,d,b,here,root,o,name,files,pkg,run,sha
from run import one

def gate(text):
    hits=0
    for k in ('i','j'):
        test=f'(((uint64_t)1 << {k}) & u_vector)'
        hits+=text.count(test)
        text=text.replace(test,f'static_cast<uint64_t>({k}) < 64 && '+test)
    assert hits==4
    return text

def build():
    original=(files/'berti.cc').read_text()
    diff=''.join(difflib.unified_diff(original.splitlines(True),gate(original).splitlines(True),'dpc4/prefetcher/berti/berti.cc','guarded/prefetcher/berti/berti.cc'))
    assert diff==(root/'audit/zig_valid.diff').read_text()
    assert sha(o/'berti.cc')=='6439689f3465767a73827f058ad361e3eead23a2e4720b1f4cdeb00ac917baa4'
    assert sha(o/'wide.cc')=='b816d8a5cd337a5efbf742e9d4b2f4c44bff296649c7cc7afe93adb17fa1b680'
    (o/'valid.cc').write_text(gate((o/'berti.cc').read_text()))
    cxx=os.getenv('CXX','c++')
    opts=[cxx,'-O3','-std=c++17','-fno-access-control','-DCHAMPSIM_MODULE','-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+pkg+'/include','-I'+str(files),'-I'+str(here)]
    link=['-L'+pkg+'/lib','-llzma','-lz','-lbz2','-lfmt']
    run([*opts,'-c',o/'valid.cc','-o',o/'valid.o'])
    objs=sorted(b.glob('*.cc.o'));assert len(objs)==39
    objs[objs.index(b/'src_ooo_cpu.cc.o')]=c/'guard/ooo_cpu.o'
    objs[objs.index(b/'prefetcher_berti_berti.cc.o')]=o/'valid.o'
    run([cxx,*objs,b/(name+'.o'),*link,'-o',o/'valid'])
    objs[objs.index(b/'prefetcher_berti_berti_aux.cc.o')]=o/'wide.o'
    run([cxx,*objs,b/(name+'.o'),*link,'-o',o/'wvalid'])

if __name__=='__main__':
    saved='--read'in sys.argv
    if not saved: build()
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(next(csv.reader(open(here/'phase.csv'))))
    data={}
    def add(case,mode,shift,shadow):
        row=one(case,mode,shift,shadow,saved)
        w.writerow(row);sys.stdout.flush()
        data[case,mode,shift]=row[-3]
    for case in ('tango','whiskey'):
        add(case,'valid',0,32768)
        add(case,'valid',32768,0)
    if data['tango','valid',0]!=data['tango','valid',32768]:
        add('tango','wvalid',65536,0)
        add('tango','wvalid',98304,0)
        assert data['tango','wvalid',65536]==data['tango','wvalid',98304]
