// Included at the top of uarchsim_t::step. Synthetic instructions use dead GPRs.
{
  static const int control=window_audit::env("SOFTWARE");
  static constexpr uint64_t init=0xfffff0d8f16cULL,target=0xfffff0d8f184ULL;
  static uint64_t mask=0,key=0;
  static bool active=false;
  const auto alu=[&](uint64_t pc,int a,int b,uint64_t d,uint64_t val){
      db_t op{};
      op.insn_class=InstClass::aluInstClass;op.pc=pc;op.next_pc=pc+4;
      op.is_last_piece=true;
      if(a>=0)op.A={true,true,uint64_t(a),0};
      if(b>=0)op.B={true,true,uint64_t(b),0};
      op.D={true,true,d,val};
      step(&op);
      window_audit::macros--;
  };
  if(control&&inst->pc==init){
    active=true;mask=0;
    alu(0xfffff0d8ffa0ULL,-1,-1,23,1);
    alu(0xfffff0d8ffa4ULL,-1,-1,27,0);
  }
  if(active&&inst->pc==init+4)key=inst->D.value;
  if(active&&inst->pc==target){
    assert(key<32);
    auto bit=uint64_t(1)<<key;
    const bool absent=!(mask&bit);
    assert(inst->is_taken==absent);
    // For the early placement variant, the three ops issue in place of the later ones.
    if(control!=3){
       alu(0xfffff0d8ffa8ULL,13,23,26,bit);
       alu(0xfffff0d8ffacULL,26,27,64,absent?4:0);
       alu(0xfffff0d8ffb0ULL,26,27,27,mask+bit);
    }
    if(control!=1){
       assert(inst->A.valid&&inst->A.log_reg==17&&!inst->B.valid&&!inst->C.valid);
       inst->A.log_reg=64;
    }
    mask+=bit;
  }
  if(active&&control==3&&inst->pc==init+8){
    auto bit=uint64_t(1)<<key;
    bool absent=!(mask&bit);
    alu(0xfffff0d8ffa8ULL,13,23,26,bit);
    alu(0xfffff0d8ffacULL,26,27,64,absent?4:0);
    alu(0xfffff0d8ffb0ULL,26,27,27,mask+bit);
  }
  if(active&&inst->pc==0xfffff0d8f240ULL&&inst->is_taken)active=false;
}
