// Intervene at the first eligible allocation after a fixed macro index or at
// sparse predetermined eligible updates. Count only trained events. Never read
// an unobserved outcome to decide whether a static experiment trigger fires.
struct ActionStats{
    unsigned threshold=0,mode=0,first=0,eligible=0,suppressed=0;
    bool skip(unsigned n,bool corrected){
        if(n<threshold)return false;
        ++eligible;
        bool choose=false;
        switch(mode){
            case 0:return false;
            case 1:case 2:choose=!suppressed;break;
            case 3:case 4:choose=(eligible%256==1);break;
            case 5:case 6:choose=corrected;break;
            default:assert(false);
        }
        if(choose){if(!suppressed)first=n;++suppressed;}
        return choose;
    }
    bool burn()const{return mode>0&&!(mode&1);}
} action_stats;
