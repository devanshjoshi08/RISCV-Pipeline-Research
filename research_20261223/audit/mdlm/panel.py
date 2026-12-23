from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'order'))
import os
repo=Path(__file__).resolve().parents[2]
sources=repo/'order'
if os.getenv('ORIGINAL') or os.getenv('PATCHED'):
    sources=Path(__file__).resolve().parent/('original' if os.getenv('ORIGINAL') else 'patched')
    sys.path.insert(0,str(sources))
    import mdlm
    mdlm.work=repo/'scratch'/'order'
import paths
paths.texts.extend([
"The clocks above the crowded station all showed the same time when I first arrived that evening. I had just enough time to find the waiting room and set down my bag.",
"Across the upper layer of the atmosphere tiny particles of dust move between colder and warmer regions. During the expedition we measured changes across a series of stations along a wide arc above the ocean.",
"Reading a binary tree from left to right gives each element a unique index in sorted order. The algorithm visits a node only once after traversing the left side and before descending into the right side.",
"Every spring the orchestra returns to the capital for three concerts with a guest conductor. Tickets for the first evening are usually sold out within a few minutes of the announcement on local radio."
])
if __name__=='__main__':
    from bench import *
    s=(sources/'bench.py').read_text().replace('[0,2,4,5,6,7]','[8,9,10,11]').replace('457819','776529').replace('672593','1188787')
    exec(s)
