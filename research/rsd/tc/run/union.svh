    // For each listed period its newest p bits uniquely determine the
    // extension. The suffix meets the Fine-Wilf threshold between any pair.
    function automatic logic [30:0] tc_template(input logic [29:0] h, input int periods);
        logic [29:0] r;
        tc_template='0;
        for (int p=1;p<=12;p++) begin
            if (((periods>>p)&1)!=0 && (((h^(h>>p))&((1<<(22-p))-1))==0)) begin
                for (int j=0;j<30;j++) r[j]=h[j%p];
                tc_template={1'b1,r};
            end
        end
    endfunction
    function automatic logic [29:0] tc_next(input logic [29:0] h,input logic y,input int periods);
        logic [30:0] r,s;
        logic [29:0] t;
        logic [6:0] age;
        logic extended;
        r=tc_template(h,periods);
        extended=r[30] && (h[29]==r[29]);
        t=extended ? {r[28:0],y} : {h[28:0],y};
        s=tc_template(t,periods);
        age=h[28:22]^r[28:22];
        if(!extended) age=127;
        else if(|age) age=age-1'b1;
        if(!s[30]) tc_next=t;
        else if(t!=s[29:0]) tc_next={~s[29],t[28:0]};
        else tc_next=t^{1'b0,age,22'b0};
    endfunction
