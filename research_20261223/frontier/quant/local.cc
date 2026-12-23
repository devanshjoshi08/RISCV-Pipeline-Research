#define SLAB_TEST
#include "access.cc"
// Local seven-exponent windows with matching pivot lengths and 128-entry groups.
// Store four bases in each P-byte pool. First base 255 marks overflow and pointer to
// payload (all bases + all literals). Prefix side positions span one tile.
static void local(const vector<uint8_t>& e,int w){
    int bins=(1<<w)-1;
    vector<int> prefix(n+1);
    int maxex=0,fallen=256,high=0;
    for(int i=0;i<n;i+=128) {
        array<int,257> h{};
        for(int j=0;j<128;j++)h[e[i+j]+1]++;
        partial_sum(h.begin(),h.end(),h.begin());
        int base=0,m=0;
        for(int b=0;b+bins<=256;b++)if(int v=h[b+bins]-h[b];v>m){base=b;m=v;}
        for(int j=0;j<128;j++){
            int x=e[i+j];
            bool miss=x<base||x>=base+bins;
            prefix[i+j+1]=prefix[i+j]+miss;
            if(miss){fallen=min(fallen,x);high=max(high,x);maxex++;}
        }
    }
    int dict=1;while((1<<dict)<max(1,high-fallen+1))dict++;
    for(int literal:{8,dict})for(int P:{8,16,32}){
        if(P==8&&w==3)continue;
        if(P!=8&&w==4)continue;
        int inlineCount=(P-4)*8/literal,spills=0,sides=0;
        for(int i=0;i<n;i+=W) {
            int m=prefix[i+W]-prefix[i];
            if(m>inlineCount){spills++;sides+=lines(0,32+m*literal);}
        }
        Counts a{},b{};
        for(int t=0;t<NW;t++){
            int width=widths[t];
            for(int start=0;start<n;start+=width){
                int prevPool=-1;
                for(int i=start/W*W;i<start+width;i+=W){
                    int u=max(start-i,0),v=min(start+width-i,W);
                    int x=prefix[i+u]-prefix[i],y=prefix[i+v]-prefix[i],m=prefix[i+W]-prefix[i];
                    bool esc=x!=y;
                    int pool=(i/W)*P/64;
                    int side=pool!=prevPool;prevPool=pool;
                    if(m>inlineCount)side+=lines(0,32+y*literal);
                    a[t]+=lines(8*u,8*v)+lines(esc?0:w*u,w*v)+side;
                    b[t]+=lines((8+w)*u,(8+w)*v)+side;
                }
            }
        }
        double cost=8+w+P/64.+double(512*sides+(literal==8?0:512))/n;
        report("local"+to_string(w)+(literal==8?"raw":"delta")+to_string(P),cost,double(spills)*W/n,double(maxex)/n,literal,a,b);
    }
}
int main(int argc,char**argv){
 heading();string name;int len;
 while(cin>>name>>len){
    auto src=loadbytes(name,len*2);
    vector<uint8_t> raw(len);
    for(int i=0;i<len;i++)raw[i]=((src[2*i+1]&127)<<1)|(src[2*i]>>7);
    n=len;
    if(argc==1){key=name;local(raw,3);local(raw,4);continue;}
    int cols=17408;assert(n==128*cols);
    for(int stripe:{1,128}){
        vector<uint8_t> e(n);
        for(int i=0;i<n;i++){
            int slot=i%(stripe*cols),r=(i/(stripe*cols))*stripe+slot%stripe,j=slot/stripe;
            e[i]=raw[r*cols+j];
        }
        key=name+"."+to_string(stripe);
        local(e,3);local(e,4);
    }
 }
}
