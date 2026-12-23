import pathlib,zipfile,subprocess,hashlib
d=pathlib.Path('../../scratch/audit_disruptor')
d.mkdir(parents=True,exist_ok=True)
src=d/'disruptor-4.0.0-sources.jar'
if not src.exists():
    subprocess.run(['curl','--fail','--location','-o',str(src),'https://repo.maven.apache.org/maven2/com/lmax/disruptor/4.0.0/'+src.name],check=True)
assert hashlib.sha256(src.read_bytes()).hexdigest()=='f852c63e075871b273a92c46632b8bb53547d38afc0575ae9a4c88bf9dd0b167'
with zipfile.ZipFile(src)as z:
    sources=[f for f in z.namelist()if f.startswith('com/lmax/')and f.endswith('.java')]
    for f in sources:
        assert '..' not in f
        virgin=d/'source'/f
        virgin.parent.mkdir(parents=True,exist_ok=True)
        if not virgin.exists():virgin.write_bytes(z.read(f))
        assert virgin.read_bytes()==z.read(f)
        a=z.read(f).decode()
        if f.endswith('/MultiProducerSequencer.java'):
            def sub(s,t):
                assert a.count(s)==1
                return a.replace(s,t)
            a=sub('private final int indexMask;', 'private final int indexMask;\n    private final int step;')
            a=sub('        super(bufferSize, waitStrategy);','''        this(bufferSize, waitStrategy, 1);
    }

    public MultiProducerSequencer(final int bufferSize, final WaitStrategy waitStrategy, final int step) {
        super(bufferSize, waitStrategy);
        if (step != 1 && step != 17 && step != 16 && step != 33) throw new IllegalArgumentException();
        this.step = step;
        final int len = step == 16 ? bufferSize * 16 : bufferSize;''')
            a=sub('new int[bufferSize]', 'new int[len]')
            a=sub('indexMask = bufferSize - 1;', 'indexMask = len - 1;')
            a=sub('((int) sequence) & indexMask', '(((int) sequence) * step) & indexMask')
        dst=d/'modified'/f
        dst.parent.mkdir(parents=True,exist_ok=True); dst.write_text(a)
(d/'classes').mkdir(exist_ok=True)
subprocess.run(['javac','-proc:none','-d',str(d/'classes'),'Trial.java',*[str(d/'modified'/f) for f in sources]],check=True)
