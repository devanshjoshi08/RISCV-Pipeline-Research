#pragma once
// CBP lacks opcodes. Treat effective address offsets and known arithmetic
// operations as decode oracles. Never use this to claim a usable predictor.
struct Sym{
  int direct=0,stack=0,learn=0,oracle=0;
  bool single=false,gpr=false;
  bool match(const Sym&s,int depth)const{
    if(!single||!s.single)return false;
    switch(depth){
       case 0:return direct==s.direct;
       case 1:return stack==s.stack;
       case 2:return learn==s.learn;
       case 3:return oracle==s.oracle;
       default: return true;
    }
  }
};
struct Symbols{
  static constexpr int cap=1024;
  struct Info { int observations=0;u64 first=0,delta=0; bool diverse=false; };
  unordered_map<u64,Info> train;
  Sym prev[cap]{},reg[66]{};
  bool known[66]{};
  u64 val[66]{};
  Symbols(){for(int j=0;j<66;j++)reg[j]={-1-j,-1-j,-1-j,-1-j};known[65]=true;}
  const Sym& at(int n)const{return prev[n%cap];}
  void step(int n,const Inst&a){
     Sym m;bool mem=a.load()||a.store();
     bool single=mem&&a.addr_inputs()==1&&a.src[0]<32;
     if(single){
       m=reg[a.src[0]];m.single=true;
       m.gpr=a.load()?a.scalar():(a.ndata()==1&&a.size<=8&&a.src[1]<31&&(!a.upd||a.base!=255));
     }
     prev[n%cap]=m;
     int in=-1;
     if(mem&&a.upd&&a.base<32&&single) in=a.base;
     if(!mem&&a.type==0&&a.nin==1&&a.src[0]<32&&a.nout==1&&a.dst[0]<32)in=a.src[0];
     Sym source;bool usable=false;
     u64 srcval=0;
     if(in>=0){source=reg[in];srcval=val[in];usable=known[in];}
     for(int k=0;k<a.nout;k++){
       int d=a.dst[k];if(d==65)continue;
       int id=n*8+k;
       Sym x{id,id,id,id};
       if(usable&&(!mem||d==in)){
          u64 delta=a.value[k]-srcval;
          x.oracle=source.oracle;
          bool simple=(delta<=4095||-delta<=4095||(!(delta&4095)&&(delta<=4095*4096ULL||-delta<=4095*4096ULL)));
          if(simple&&(mem||(in==31&&d==31)))x.stack=source.stack;
          auto& y=train[a.pc];
          if(!y.observations||y.delta!=delta)y={1,srcval,delta,false};
          else{y.observations++;y.diverse|=y.first!=srcval;}
          if(simple&&(mem||(in==31&&d==31)||(y.observations>=4&&y.diverse)))x.learn=source.learn;
       }
       reg[d]=x;val[d]=a.value[k];known[d]=true;
     }
  }
};
