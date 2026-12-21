"""One extra diagnostic arm. Keep provider training even when skipping short allocations."""
from pathlib import Path
text=(Path(__file__).parent/'patch.py').read_text()
assert text.count('if (direct) {\n            ++skips;\n        } else if (q.hit < 0) {')==1
exec(text.replace('if (direct) {\n            ++skips;\n        } else if (q.hit < 0) {',
                  'if (direct) ++skips;\n        if (q.hit < 0) {').replace('EXIT_TRAIN','EXIT_FALLBACK'))
