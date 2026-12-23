from pathlib import Path
import os,hashlib,subprocess
root=Path(__file__).resolve().parents[1]
D=root/'stability'
S=root/'scratch/stability'
def build(instrument=False,intervene=False,small=False,single=False):
    S.mkdir(exist_ok=True,parents=True)
    src=Path(os.getenv('CBP_SRC','/tmp/rsd-e18/cbp'))/('cbp2016_tage_sc_l.h' if small else 'cbp2016_tage_sc_l_192kb.h')
    if hashlib.sha256(src.read_bytes()).hexdigest()!=('38d6ac9cfac2483a83275f2fb295ad7b7a9f2d0efc3bcf787ecb0bf904037da6' if small else '2b707f06356878d8946e67a8e5775265e19cd8e131a32c1a604ca19860e3ef87'):
        raise ValueError(src)
    code=src.read_text()
    def patch(src,dst):
        nonlocal code
        if code.count(src)!=1:raise ValueError(src)
        code=code.replace(src,dst)
    patch('(PC >> (abs (logg[bank] - bank) + 1))','(PC >> ((abs (logg[bank] - bank) + 1) & 31))')
    code=code.replace('#define PRINTSIZE','// #define PRINTSIZE')
    patch('uint64_t Seed;','''uint64_t seed_key=0, random_ordinal=0, random_slot=0, random_mode=0;
uint64_t Seed;''')
    patch('const auto pred_hist_key = get_unique_inst_id(seq_no, piece);','''const auto pred_hist_key = get_unique_inst_id(seq_no, piece);
            ++random_ordinal; random_slot=0;''')
    patch('            Seed++;','''            if (random_mode==1)
                return static_cast<int>(scramble((random_ordinal<<4) + random_slot++ + seed_key*0x9e3779b97f4a7c15ULL));
            Seed++;''')
    if instrument:
        patch('uint64_t Seed;', '#include "control.hpp"'+chr(10)+'uint64_t Seed;')
        patch('int MYRANDOM ()','int MYRANDOM (unsigned site)')
        if code.count('MYRANDOM ()')!=6:raise ValueError('unrecognized draw sites')
        for site in range(1,7):code=code.replace('MYRANDOM ()',f'MYRANDOM ({site})',1)
        patch('Seed ^= active_hist.phist;','Seed ^= (random_mode==5 ? choices.hist : active_hist.phist);')
        patch('Seed ^= (int64_t)active_hist.ptghist;','Seed ^= (random_mode==5 ? choices.ptr : (int64_t)active_hist.ptghist);')
        patch('return (Seed & 0xFFFFFFFF);','return choices.take(site, Seed & 0xFFFFFFFF);')
        patch('const auto& pred_time_history = pred_time_histories.at(pred_hist_key);',
              '''const auto& pred_time_history = pred_time_histories.at(pred_hist_key);
            choices.event(seq_no,0,pred_time_history.phist,pred_time_history.ptghist);''')
        patch('            HistoryUpdate (PC, brtype, pred_taken, taken, nextPC);'+chr(10)+'        }'+chr(10)*2+'        void TrackOtherInst',
              '''            choices.event(seq_no,1,active_hist.phist,active_hist.ptghist);
            HistoryUpdate (PC, brtype, pred_taken, taken, nextPC);
        }

        void TrackOtherInst''')
    if single:
        assert instrument
        patch('            Seed++;', '            uint64_t preseed=Seed; Seed++;')
        patch('            return choices.take(site, Seed & 0xFFFFFFFF);',
            """            choices.audit(site,preseed,active_hist.phist,active_hist.ptghist,Seed);
            return choices.take(site, Seed & 0xFFFFFFFF);""")
    if intervene:
        assert instrument
        patch('            if (ALLOC)'+chr(10)+'            {',
              """            if (ALLOC && action_stats.skip(choices.serial,pred_taken==resolveDir)) {
                if (action_stats.burn()) { (void)MYRANDOM (2); (void)MYRANDOM (3); }
                ALLOC=false;
            }
            if (ALLOC)
            {""")
    where=S/'single' if single else S/'act' if intervene else S/'instrument' if instrument else S/'compact' if small else S
    where.mkdir(exist_ok=True)
    (where/'ref.h').write_text(code)
    exe=where/'replay';home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-fwrapv','-Deval_reference','-I'+str(where),'-I'+str(D),*(['-DTRACK_RANDOM']if instrument else []),*(['-DINTERVENTION']if intervene else []),*(['-DONE_DRAIN']if single else []),'-I'+home+'/include',D/'replay.cc','-lz','-o',exe],check=True)
    return exe
if __name__=='__main__':build()
