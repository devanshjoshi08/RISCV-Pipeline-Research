#define main unused_out_gate_main
#include "out_gate.cc"
#undef main

// Program checks all rows but keeps no generated hidden vectors. A witness is
// reconstructed using its model, fold, row, mode and the original inputs.
struct Counts{
    int fail=0, fail4=0, repaired=0, worstRow=0;
    double worst=0, post=0, ratio4=0, ref=0, alt=0, lim=0, norm=0;
};
void run(Data &d,int f){
    vector<double> energy(D);
    for(int i=0;i<N;i++)if(d.pos[i]&&(d.seq[i]&1)!=f)
        for(int j=0;j<D;j++)energy[j]+=sq(d.h[i*D+j]);
    vector<int> idx(D);iota(idx.begin(),idx.end(),0);
    stable_sort(idx.begin(),idx.end(),[&](int a,int b){return energy[a]>energy[b];});
    sort(idx.begin()+16,idx.end());
    F x(D),a(D),b(D);
    array<Counts,4> out{};
    double beta=(D+4)*0x1p-24;
    auto gamma=[&](double x,double y,double z){return up(beta/(1.-beta)*(sqrt(x)+sqrt(y)+sqrt(z))*(1.+1e-10));};
    for(int row=0;row<V;row++){
        double wx=0,wa=0,wb=0,e=0,e4=0,hot=0;
        for(int j=0;j<D;j++)x[j]=d.get(row,idx[j]);
        for(int j=0;j<16;j++)hot+=sq(x[j]);
        wx=wa=hot;
        for(int k=16;k<D;k+=64){
            float s=fit(x.data()+k,min(64,D-k),8,false);
            for(int j=k;j<min(k+64,D);j++){
                int q=code(x[j],s,255),lo=((q+255)&31)-15;
                a[j]=(q-lo)*s;b[j]=lo*s;
                wx+=sq(x[j]);wa+=sq(a[j]);wb+=sq(b[j]);
                e+=sq(double(x[j])-a[j]-b[j]);e4+=sq(double(x[j])-a[j]);
            }
        }
        double pad=gamma(wx,wa,wb);
        for(int mode=0;mode<4;mode++){
            double err=0,aa=hot,bb=0,hh=0,h4h=0;
            float ref=0,main=0,tail=0,ref4=0,main4=0;
            for(int j=16;j<D;j++){
                float m=mode==0?a[j]:(mode==3?exact16(a[j]+b[j]):exact16(a[j]));
                float n=mode<2?b[j]:(mode==2?exact16(b[j]):0.f);
                float v=exact16((x[j]-m-n)*128);
                float v4=exact16((x[j]-m)*16);
                ref+=x[j]*v;main+=m*v;tail+=n*v;
                ref4+=x[j]*v4;main4+=m*v4;
                err+=sq(double(x[j])-m-n);aa+=sq(m);bb+=sq(n);hh+=sq(v);h4h+=sq(v4);
            }
            auto envelope=[](double e,double pad,double h){return double(up(sqrt(h)))*(up(sqrt(e))+pad)*(1+1e-12)+1e-12;};
            double limit=envelope(e,pad,hh);
            double limit4=envelope(e4,pad,h4h);
            double newlimit=envelope(err,gamma(wx,aa,bb),hh);
            double gap=abs(double(ref)-(main+tail));
            double gap4=abs(double(ref4)-main4);
            auto &o=out[mode];
            if(gap>limit)o.fail++;
            if(mode!=3&&gap4>limit4)o.fail4++;
            if(gap>newlimit)o.repaired++;
            if(gap/limit>o.worst){
                o.worst=gap/limit;o.worstRow=row;o.ref=ref;o.alt=main+tail;o.lim=limit;o.norm=sqrt(hh);
            }
            o.post=max(o.post,gap/newlimit);
            if(mode!=3)o.ratio4=max(o.ratio4,gap4/limit4);
        }
    }
    for(int m=0;m<4;m++){
        auto&o=out[m];
        cout<<D<<','<<V<<','<<f<<','<<m<<','<<o.fail<<','<<o.fail4<<','<<o.repaired<<','<<o.worst<<','<<o.ratio4<<','<<o.post<<','<<o.worstRow<<','<<o.ref<<','<<o.alt<<','<<o.lim<<','<<o.norm<<'\n';
        assert(o.repaired==0&&(m||!o.fail));
    }
}
int main(int argc,char**argv){
    assert(argc==7);Data d(argv);cout.precision(12);
    cout<<"D,V,fold,mode,violations8,violations4,repaired_violation,maxRatio8,maxRatio4,maxRepairedRatio8,worstRow,ref,alt,limit,hnorm\n";
    for(int f=0;f<2;f++)run(d,f);
}
