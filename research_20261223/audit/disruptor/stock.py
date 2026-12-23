import pathlib,subprocess
d=pathlib.Path('../../scratch/audit_disruptor')
(d/'stock').mkdir(exist_ok=True)
st=pathlib.Path('Trial.java').read_text().replace('class Trial','class Stock').replace('  Trial(','  Stock(').replace('new Trial(','new Stock(').replace('new BusySpinWaitStrategy(),k.stride','new BusySpinWaitStrategy()').replace('{1,17,16}', '{1}')
(d/'Stock.java').write_text(st)
subprocess.run(['javac','-proc:none','-d',str(d/'stock'),str(d/'Stock.java'),*map(str,(d/'source'/'com').rglob('*.java'))],check=True)
