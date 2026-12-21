from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'core'))
import archive
archive.programs=['short','local']
archive.archive(Path(sys.argv[1]),Path(sys.argv[2]),list(map(str,range(8))))
