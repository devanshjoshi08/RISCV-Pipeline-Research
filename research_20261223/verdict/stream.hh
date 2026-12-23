// Low-cost positive unit-stride control. No PC or knowledge of object layout.
// Match newest nearby demand, train on repeated positive strides bounded by 4.
struct Track{
    U head=0,until=0;
    int used=0,conf=0;
};
array<Track,16> stbuf{};
void stream(U line,Count&c){
    Track*near=nullptr,*victim=&stbuf[0];U score=64;
    for(auto&s:stbuf){
        if(s.used<victim->used)victim=&s;
        U gap=max(s.head,line)-min(s.head,line);
        if(gap<=8&&gap<score){near=&s;score=gap;}
    }
    if(!near||!near->head){*victim=Track{line,line,t,0};return;}
    auto&x=*near;x.used=t;
    if(line<=x.head)return;
    x.conf=min(3,x.conf+1);
    x.head=line;
    if(x.conf<2){x.until=line;return;}
    U end=line+dist,start=max(line+1,x.until+1);
    if(pf==7)end=min(end,line|U(63));
    for(int k=0;k<4&&start<=end;k++,start++){
        enqueue(start,c);x.until=start;
    }
}
