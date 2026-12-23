"""Exploratory single-T screen with matched dense and guarded traces."""
from pathlib import Path
import hashlib
src=Path(__file__).with_name('guard.py').read_text().split("exec(compile")[0]
exec(src)
patch("for T in [64,128]:","for T in [256]:")
patch("arms=[('dense',32),('sparse',1),('guard16',1),('guard32',1),('guard32',3)]","arms=[('dense',32),('guard16',1),('guard32',1)]")
exec(compile(s,__file__, 'exec'))
