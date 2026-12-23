import native,sys
raw=native.patch
sub=native.sub
def patch(d):
    raw(d)
    srcfile=d/'lib/uarchsim.cc';src=srcfile.read_text()
    k='namespace pairmap {'
    # Pin conditional errors as in interactions/multi/coupled.py.
    src=src.replace(k,k+'''
  static FILE* stream=nullptr;
  static bool replay(bool result, db_t* inst){
      if(!is_cond_br(inst->insn_class))return result;
      const bool save=window_audit::env("PAIRMAP")==0;
      if(!stream)stream=fopen("pair-errors.bin",save?"wb":"rb");
      assert(stream);
      uint64_t row[2]={inst->pc,(uint64_t(inst->is_taken)<<1)|uint64_t(result)};
      if(save){assert(fwrite(row,sizeof(row),1,stream)==1);return result;}
      uint64_t prev[2]{};
      assert(fread(prev,sizeof(prev),1,stream)==1);
      assert(row[0]==prev[0]&&(row[1]>>1)==(prev[1]>>1));
      return prev[1]&1;
  }''',1)
    k='   piece = (piece == UINT8_MAX) ? 0 : (piece + 1);'
    src=sub(src,k,k+'''
   static const auto map_mode=window_audit::env("PAIRMAP");
   static uint64_t pair_before[RFSIZE]{};
   if(!piece&&inst->paired_gpr&&inst->is_load)std::copy_n(RF,RFSIZE,pair_before);
   auto* pair_input=(map_mode&8)&&inst->paired_gpr&&inst->is_load ? pair_before:RF;''')
    a,b=src.rsplit('void uarchsim_t::step(db_t *inst)',1)
    for r in 'ABC':
      k='exec_cycle = MAX(exec_cycle, RF[inst->'+r+'.log_reg]);'
      b=sub(b,k,k.replace(' RF[',' pair_input['))
    src=a+'void uarchsim_t::step(db_t *inst)'+b
    k='BP.predict(seq_no, piece, inst->insn_class, inst->pc, inst->next_pc, predict_cycle)'
    src=sub(src,k,'pairmap::replay('+k+',inst)')
    k='   window_audit::report(cycle);'
    src=sub(src,k,k+'''
   if(pairmap::stream){
     if(!pairmap::base)assert(fgetc(pairmap::stream)==EOF);
     assert(!fclose(pairmap::stream));
   }''')
    srcfile.write_text(src)
native.patch=patch
native.run()
