// Compact TAGE, two adjacent lookups and one service. Each table has
// three logical asynchronous read ports and one clocked write port.
// No history-register copy or pipeline queue is owned by this module.
module CompactDirection(
 input logic clk,rst,
 input logic [8:0] reset_index,
 input logic [31:0] fetch_pc,
 input logic [29:0] fetch_h,
 output logic [1:0] directions,
 input logic service,
 input logic [31:0] update_pc,
 input logic [29:0] update_h,
 input logic taken
);
    logic [1:0] base[0:511];
    logic [10:0] t0[0:63],t1[0:63];
    logic [11:0] t2[0:63];
    logic [12:0] t3[0:63];
    logic [4:0] prefer[0:7];
    logic [15:0] age;
    logic [7:0] rnd;
    wire [7:0] next_rnd=(rnd>>1)^(rnd[0]?8'hb8:8'h00);
    typedef struct packed {
        logic [7:0] tagbits;
        logic valid;
        logic useful;
        logic [2:0] cnt;
    } entry_t;
    typedef struct packed {
        logic [5:0] idx;
        logic [7:0] tagbits;
    } key_t;
    typedef struct packed {
        logic [8:0] id;
        key_t [3:0] keys;
        entry_t [3:0] cells;
        logic [2:0] provider, alt;
        logic [2:0] selector;
        logic main_pred,alt_pred,weak_provider,pred;
    } probe_t;
    function automatic key_t key_for(input logic [31:0] word_pc, input logic [29:0] h,
                                      input integer b, input integer len, input integer tags);
        logic [31:0] mask,folded,hi,ih,th,ip,tp,x;
        mask=(32'd1<<tags)-1;
        x={2'b0,h}&((32'd1<<len)-1);
        folded=x^(x>>(6+tags))^(x>>(12+2*tags));
        hi=(folded>>6)&mask;
        ih=(folded^hi^(hi>>6))&63;
        th=hi^((ih<<1)|(ih>>5));
        ip=word_pc^(word_pc>>(6+b))^(word_pc>>13)^(word_pc>>19)^(word_pc>>25);
        tp=(word_pc>>6)^(word_pc>>(12+b))^(word_pc>>18)^(word_pc>>24);
        key_for.idx=ip[5:0]^ih[5:0];
        key_for.tagbits=(tp[7:0]^th[7:0])&mask[7:0];
    endfunction
    function automatic probe_t query(input logic [31:0] pc,input logic [29:0] h);
        probe_t q;
        logic [31:0] w;
        logic [1:0] bval;
        logic [2:0] value;
        logic is_strong;
        w=pc>>2;
        q='0;
        q.id=w[8:0]^w[17:9]^w[26:18]^{4'b0,w[31:27]};
        q.keys[0]=key_for(w,h,0,2,6);
        q.keys[1]=key_for(w,h,1,5,6);
        q.keys[2]=key_for(w,h,2,12,7);
        q.keys[3]=key_for(w,h,3,30,8);
        q.cells[0]={2'b0,t0[q.keys[0].idx]};
        q.cells[1]={2'b0,t1[q.keys[1].idx]};
        q.cells[2]={1'b0,t2[q.keys[2].idx]};
        q.cells[3]=t3[q.keys[3].idx];
        bval=base[q.id];
        q.main_pred=bval[1];
        q.alt_pred=bval[1];
        is_strong=(bval==0 || bval==3);
        value=0;
        // Number base 0, tagged providers 1..4. Last match wins.
        for (integer b=0;b<4;b=b+1) begin
            if (q.cells[b].valid && q.cells[b].tagbits==q.keys[b].tagbits) begin
                if(q.provider!=0) is_strong=(value<=1 || value>=6);
                q.alt=q.provider;
                q.alt_pred=q.main_pred;
                q.provider=b[2:0]+3'd1;
                value=q.cells[b].cnt;
                q.main_pred=value[2];
                q.selector={b[1:0],is_strong};
            end
        end
        q.weak_provider=q.provider!=0 && (value==3 || value==4);
        q.pred=(q.weak_provider && prefer[q.selector][4])?q.alt_pred:q.main_pred;
        query=q;
    endfunction
    function automatic logic [4:0] bump(input logic [4:0] x,input logic y,input logic [4:0] lim);
        if(y) bump=(x==lim)?x:x+5'd1;
        else bump=(x==0)?x:x-5'd1;
    endfunction
    probe_t lane0,lane1,up;
    always_comb begin
        lane0=query(fetch_pc,fetch_h);
        lane1=query(fetch_pc+32'd4,fetch_h);
        directions={lane1.pred,lane0.pred};
        up=query(update_pc,update_h);
    end
    logic [3:0][5:0] wa;
    entry_t [3:0] val;
    logic [3:0] write_row;
    logic write_base,write_choice,attempt;
    logic [15:0] next_age;
    always_comb begin : update_rows
        logic hit_useful,any_free,skip;
        logic [3:0] allocate,can_replace,second_chance;
        logic [2:0] first;
        logic [1:0] bank;
        logic [5:0] row;
        logic [4:0] updated;
        hit_useful=0;
        write_row=0;
        write_choice=up.weak_provider && (up.main_pred!=up.alt_pred);
        next_age=age+16'd1;
        bank=next_age[15:14];
        row=next_age[13:8];
        val=up.cells;
        updated=0;
        for (integer b=0;b<4;b=b+1) begin
            wa[b]=up.keys[b].idx;
            if (up.provider==b[2:0]+3'd1) hit_useful=up.cells[b].useful;
        end
        write_base=(up.provider==0)||(!hit_useful && up.alt==0);
        attempt=up.pred!=taken && up.main_pred!=taken && up.provider<4;
        first=up.provider;
        skip=attempt && first<3 && next_rnd[1:0]==0 && up.cells[first[1:0]].valid;
        can_replace=0;
        allocate=0;
        second_chance=0;
        for (integer b=0;b<4;b=b+1) begin
            if (attempt && b>=first && !up.cells[b].useful) begin
                second_chance[b]=up.cells[b].valid && (up.cells[b].cnt<=1 || up.cells[b].cnt>=6);
                can_replace[b]=!second_chance[b];
            end
        end
        // Apply the optional skip, then fall back to the skipped bank.
        any_free=0;
        for (integer b=0;b<4;b=b+1) begin
            if (!any_free && can_replace[b] && (!skip || b[2:0]!=first)) begin
                allocate[b]=1;
                any_free=1;
            end
        end
        if(!any_free && skip && can_replace[first[1:0]])begin
            allocate[first[1:0]]=1;
            any_free=1;
        end
        for(integer b=0;b<4;b=b+1) begin
            if (up.provider==b[2:0]+3'd1 || (!hit_useful && up.alt==b[2:0]+3'd1)) begin
                updated=bump({2'b0,up.cells[b].cnt},taken,5'd7);
                val[b].cnt=updated[2:0];
                if (up.provider==b[2:0]+3'd1 && up.main_pred!=up.alt_pred) val[b].useful=up.main_pred==taken;
                write_row[b]=1;
            end
            if (allocate[b]) begin
                val[b]={up.keys[b].tagbits,1'b1,1'b0,(taken?3'd4:3'd3)};
                write_row[b]=1;
            end else if (second_chance[b] &&
                       (!any_free || (!(skip && b[2:0]==first) &&
                       ((skip && allocate[first[1:0]]) || ((allocate>>(b+1))!=0))))) begin
                updated=bump({2'b0,up.cells[b].cnt},!up.cells[b].cnt[2],5'd7);
                val[b].cnt=updated[2:0];
                write_row[b]=1;
            end
            if (attempt && !any_free && b>=first) begin
                val[b].useful=0;
                write_row[b]=1;
            end
            if (next_age[7:0]==0 && bank==b[1:0] && up.provider!=b[2:0]+3'd1 && up.alt!=b[2:0]+3'd1 &&
                !(attempt && b>=first)) begin
                wa[b]=row;
                write_row[b]=1;
                // Only the usefulness bit changes at the aging address.
            end
        end
    end
    always_ff @(posedge clk) begin : write_tables
        if(rst) begin
            base[reset_index]<=2'd2;
            t0[reset_index[5:0]]<='0;t1[reset_index[5:0]]<='0;
            t2[reset_index[5:0]]<='0;t3[reset_index[5:0]]<='0;
            prefer[reset_index[2:0]]<=5'd15;
            age<=0;
            rnd<=8'h5b;
        end else if (service) begin
            age<=next_age;
            if(attempt)rnd<=next_rnd;
            if(write_base)base[up.id]<=2'(bump({3'b0,base[up.id]},taken,5'd3));
            if(write_choice)prefer[up.selector]<=bump(prefer[up.selector],up.alt_pred==taken,5'd31);
            if(write_row[0])begin
                if(next_age[7:0]==0 && next_age[15:14]==0 && up.provider!=1 && up.alt!=1 && !(attempt && up.provider==0))t0[wa[0]][3]<=0;
                else t0[wa[0]]<=val[0][10:0];
            end
            if(write_row[1])begin
                if(next_age[7:0]==0 && next_age[15:14]==1 && up.provider!=2 && up.alt!=2 && !(attempt && up.provider<2))t1[wa[1]][3]<=0;
                else t1[wa[1]]<=val[1][10:0];
            end
            if(write_row[2])begin
                if(next_age[7:0]==0 && next_age[15:14]==2 && up.provider!=3 && up.alt!=3 && !(attempt && up.provider<3))t2[wa[2]][3]<=0;
                else t2[wa[2]]<=val[2][11:0];
            end
            if(write_row[3])begin
                if(next_age[7:0]==0 && next_age[15:14]==3 && up.provider!=4 && up.alt!=4 && !attempt)t3[wa[3]][3]<=0;
                else t3[wa[3]]<=val[3];
            end
        end
    end
endmodule
