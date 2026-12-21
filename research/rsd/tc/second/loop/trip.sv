// Read and train in parallel to TAGE. Count pending same-packet predictions
// at lookup. A pending exit disables the override until updated or squashed.
module Trip (
    input logic clk, rst, lookup, save, regular, savedDirection, flush,
    input logic [14:0] lookupKey, saveKey, trainKey,
    input logic [4:0] saveId, badId, trainId,
    input logic train, actual, wrong, full,
    output logic useLoop, direction
);
    typedef struct packed {
        logic [9:0] tag, count, length;
        logic [1:0] conf, age;
        logic body, valid;
    } Entry;
    typedef struct packed {
        logic [14:0] key;
        logic dir, valid;
    } Pending;
    function automatic logic [4:0] idx(input logic [14:0] key);
        return key[5:1] ^ key[10:6];
    endfunction
    function automatic logic [9:0] labelOf(input logic [14:0] key);
        return {key[14:6],key[0]};
    endfunction
    Entry entries[32][3];
    Pending pending[32];
    logic [1:0] rr;
    wire [4:0] setRd = idx(lookupKey);
    wire [4:0] setWr = idx(trainKey);
    logic live, opinion;
    logic [5:0] nTrue, nFalse;
    always_comb begin
        nTrue = 0;
        nFalse = 0;
        for (integer i=0; i<32; i++) begin
            if (pending[i].valid && pending[i].key == lookupKey && !(save && saveId==i[4:0])) begin
                if (pending[i].dir) nTrue++;
                else nFalse++;
            end
        end
        if (save && regular && saveKey == lookupKey) begin
            if (savedDirection) nTrue++;
            else nFalse++;
        end
        live = 0;
        opinion = 0;
        for (integer i=0; i<3; i++) begin
            automatic Entry e = entries[setRd][i];
            automatic logic [10:0] pos = {1'b0,e.count} + 11'(e.body ? nTrue : nFalse);
            if (e.valid && e.tag==labelOf(lookupKey) && e.length>=3 && e.conf==3 &&
                (e.body ? nFalse==0 : nTrue==0) &&
                (pos=={1'b0,e.length} || (full && pos<{1'b0,e.length}))) begin
                live=1;
                opinion=pos=={1'b0,e.length} ? !e.body : e.body;
            end
        end
    end
    always_ff @(posedge clk) begin
        if (rst) begin
            useLoop<=0;
            direction<=0;
            rr<=0;
            for (integer i=0;i<32;i++) begin
                pending[i]<='0;
                for (integer j=0;j<3;j++) entries[i][j]<='0;
            end
        end else begin
            if (lookup) begin
                useLoop<=live;
                direction<=opinion;
            end
            if (train) pending[trainId].valid<=0;
            if (flush) begin
                for (integer i=0;i<32;i++) begin
                    if (5'(i[4:0]-badId) <= 5'(saveId-badId)) pending[i].valid<=0;
                end
            end else if (save)
                pending[saveId]<=Pending'{key:saveKey,dir:savedDirection,valid:regular};
            if (train) begin
                automatic integer hit = -1;
                automatic integer victim = int'(rr);
                for (integer j=0;j<3;j++) begin
                    if (entries[setWr][j].valid && entries[setWr][j].tag==labelOf(trainKey)) begin
                        assert(hit==-1);
                        hit=j;
                    end
                    if (!entries[setWr][j].valid || entries[setWr][j].age<entries[setWr][victim].age)
                        victim=j;
                end
                if (hit>=0) begin
                    automatic Entry e = entries[setWr][hit];
                    if (actual==e.body) begin
                        if (e.count==1023) begin
                            e.conf=0;
                            e.length=0;
                            e.age=0;
                        end else e.count++;
                        if (e.count>e.length) e.conf=0;
                    end else begin
                        if (e.count==e.length && e.count>=3 && e.count!=1023) begin
                            if (e.conf<3) e.conf++;
                            if (e.age<3) e.age++;
                        end else begin
                            e.conf=0;
                            e.age=0;
                            e.length=e.count;
                        end
                        if (e.count==0) begin
                            e.body=actual;
                            e.count=1;
                        end else e.count=0;
                    end
                    entries[setWr][hit]<=e;
                end else if (wrong) begin
                    rr<=rr==2 ? 0 : rr+1;
                    if (entries[setWr][victim].age==0 || !entries[setWr][victim].valid)
                        entries[setWr][victim]<=Entry'{valid:1,tag:labelOf(trainKey),body:!actual,default:0};
                    else
                        entries[setWr][victim].age<=entries[setWr][victim].age-1;
                end
            end
        end
    end
endmodule
