#include "score.hh"
int main(int argc,char**argv){
 if(argc==1)Corpus<128>().verify();
 else Corpus<784>().verify();
}
