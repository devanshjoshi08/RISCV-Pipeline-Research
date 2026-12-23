from pathlib import Path
import subprocess,sys
d=Path('../../scratch/audit_disruptor')
src=d/'modified'/'com/lmax/disruptor/MultiProducerSequencer.java'
s=src.read_text()
def swap(a,b):
    assert s.count(a)==1
    return s.replace(a,b)
s=swap('private final int step;', 'private final int step, turn;')
s=swap('if (step != 1 && step != 17 && step != 16 && step != 33) throw new IllegalArgumentException();','''if (step != 1 && step != 17 && step != 16 && step != -8 && step != -16 && step != -32) throw new IllegalArgumentException();''')
s=swap('this.step = step;', 'this.step = Math.abs(step);\n        this.turn=Util.log2(bufferSize)-(step < 0 ? Util.log2(-step) : 0);')
s=swap('return (((int) sequence) * step) & indexMask;', '''int slot=((int)sequence) & (bufferSize-1);
        return ((slot * step) & indexMask) | (slot >>> turn);''')
v=d/'rot'/'com/lmax/disruptor/MultiProducerSequencer.java'
v.parent.mkdir(exist_ok=True,parents=True);v.write_text(s)
u=Path('Trial.java').read_text().replace('new int[]{1024,8192}', 'new int[]{8192}')
def mode(name,s):
    return s.replace('class Trial','class '+name).replace('  Trial(','  '+name+'(').replace('new Trial(','new '+name+'(')
rot=mode('Rotate',u.replace('new int[]{1,17,16}', 'new int[]{1,17,16,-8,-16,-32}'))
solo=mode('Solo',u.replace('new int[]{1,17,16}', 'new int[]{1}').replace('p:new int[]{1,2}', 'p:new int[]{1}').replace('MultiProducerSequencer','SingleProducerSequencer').replace('new BusySpinWaitStrategy(),k.stride','new BusySpinWaitStrategy()'))
(d/'Rotate.java').write_text(rot)
(d/'Solo.java').write_text(solo)
if len(sys.argv)<2:
    subprocess.run(['javac','-proc:none','-cp',str(d/'stock'),'-d',str(d/'rot'),str(v),str(d/'Rotate.java'),str(d/'Solo.java')],check=True)
