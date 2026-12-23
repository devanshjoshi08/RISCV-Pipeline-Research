import speed_headers
from pathlib import Path
s=Path('gpucore.hh').read_text().split('struct Project {')[0]
s=s.replace('assert(text);','''assert(text);
    NSString* more=[NSString stringWithContentsOfFile:@"fixed.metal" encoding:NSUTF8StringEncoding error:&err];assert(more);
    text=[NSString stringWithFormat:@"#define INNER %d\\n%@\\n%@",D,text,more];''').replace(
         'opt.mathMode=MTLMathModeSafe;','opt.mathMode=MTLMathModeSafe;opt.languageVersion=MTLLanguageVersion4_0;')
for a in ['cache','cache/qbuild']:Path(a,'mppcore.hh').write_text(s)
