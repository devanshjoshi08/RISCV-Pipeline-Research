"""Trace all data pins of the post-route combinational fan-in, stopping at flops."""
from functools import lru_cache
import re
def sources(net):
    driver={}
    d={}
    for cell,name,body in re.findall(r'^ (\w+_X\d+) (\w+) \(([^;]+)\);',net,re.M):
        pins=dict(re.findall(r'\.(\w+)\((\w+)\)',body))
        if cell=='DFF_X1':
            d[name]=pins['D']
            result=pins['Q']
            gate=name
        else:
            outputs={'Z','ZN'} & pins.keys()
            if not outputs:
                assert name.startswith('clkload')
                continue
            assert len(outputs)==1
            result=pins.pop(outputs.pop())
            gate=tuple(pins.values())
        assert result not in driver
        driver[result]=gate
    assert len(d)==483
    @lru_cache(None)
    def visit(n):
        origin=driver[n]
        if isinstance(origin,str): return frozenset([origin])
        return frozenset().union(*(visit(pin) for pin in origin))
    return {name:visit(n) for name,n in d.items() if re.fullmatch(r'[RBW](4|8|16|32|64)_\d+',name)}
