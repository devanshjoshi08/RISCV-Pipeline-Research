#pragma once
// Within namespace hid. A prediction-time score thresholding at 0 exactly
// reproduces the final TAGE-confidence-biased choice. Test post hoc whether
// static/global or per-class intercept adjustment explains the gap.
struct Margin {
 constexpr static int B=129,K=32;
 int h[2][K][2*B][2]{};
 int misses=0,hit=0,wrong_tage=0,wrong_sign=0,negative=0;
 void add(const Branch&e,bool pred,bool roi,bool bypass=false){
    u64 PCBR=e.pc>>2;
    int cut=(Pupdatethreshold[INDUPDS]+Supdatethreshold[INDUPDS0]+updatethreshold)/2;
    int eff=SUMSC;
    if(TAGECONF==3)eff+=LongestMatchPred?max(cut-1,0):-cut;
    if(bypass)eff=pred?B:-B;
    assert((eff>=0)==pred);
    int key=TAGECONF+4*LongestMatchPred+8*(HitBank>0)+16*alttaken;
    assert(key>=0&&key<K);
    h[roi][key][clamp(eff+B,0,2*B-1)][e.tk]++;
    if(roi){hit++;misses+=pred!=e.tk;wrong_tage+=tage_pred!=e.tk;wrong_sign+=(SUMSC>=0)!=e.tk;negative+=!e.tk;}
 }
 struct Eval{int warm=0,oracle=0,intercept=0;};
 Eval fit(int groups){
    Eval out;
    for(int g=0;g<groups;g++){
       int errors[2]{};
       for(int r=0;r<2;r++)for(int i=0;i<2*B;i++)for(int c=g;c<K;c+=groups)errors[r]+=h[r][c][i][0];
       int choice=0,warm=INT_MAX,best=INT_MAX,at=0;
       for(int i=1;i<2*B;i++){
          for(int r=0;r<2;r++)for(int c=g;c<K;c+=groups)errors[r]+=h[r][c][i-1][1]-h[r][c][i-1][0];
          int score=errors[0]+abs(i-B)/16+2*(i!=B);
          if(score<warm||(score==warm&&abs(i-B)<abs(choice))){warm=score;choice=i-B;at=errors[1];}
          best=min(best,errors[1]);
       }
       out.warm+=at;out.oracle+=best;out.intercept+=choice;
    }
    return out;
 }
 void dump(const char*name,int mode,int packed){
    auto a=fit(1),b=fit(8),c=fit(32);
    assert(a.oracle<=misses&&b.oracle<=a.oracle&&c.oracle<=b.oracle);
    fprintf(stderr,"\nCAL,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",name,mode,packed,hit,negative,misses,wrong_tage,wrong_sign,a.intercept,a.warm,b.warm,c.warm,a.oracle,b.oracle,c.oracle);
 }
};
