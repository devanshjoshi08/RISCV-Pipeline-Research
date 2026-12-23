from runskew import *
import os
if __name__=='__main__':
  path=pathlib.Path(__file__).resolve().parent
  n,warm,cfg=sys.argv[1:4]
  print('stage,trace,measured,distance,barrier,cycles,gain,misses,mandatory,upper,deep,mandatory_deep,upper_deep,required_latency,possible,possible_deep,edf_late,common,common_deep,peak,window_sum,saved'+(',window_start,window_length,work,must_slots' if os.environ.get('ENERGY') else ''),flush=True)
  filters=sys.argv[4:]
  for case in allinputs(False):
    id,file=case.split('=')
    if filters and not any(x in id for x in filters):continue
    subprocess.run([str(path/'.build/lead'),file,id.replace(':',','),n,warm,cfg],check=True)
