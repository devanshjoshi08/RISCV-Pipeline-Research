// Counter for the short bank alone. Before an exact 32-match it sits at 127.
function automatic logic [6:0] tc_short_age(input logic [63:0] h,
        input logic [6:0] old_age, input logic [31:0] literal, input logic [1:0] steps);
    logic [6:0] v;
    v=old_age;
    if (steps==1) v=(|old_age) ? old_age-7'd1 : 7'd0;
    if (steps==2) v=(|old_age[6:1]) ? {old_age[6:1]-6'd1,old_age[0]} : 7'd0;
    if (h[31:12]!=h[19:0]) v=(steps==2 && h[30]==h[18]) ? 7'd126 : 7'd127;
    if (literal[31:12]!=literal[19:0]) v=7'd127;
    tc_short_age=v;
endfunction
function automatic logic [38:0] tc_redundant(input logic [63:0] h,
        input logic [6:0] old_age, input logic [31:0] literal, input logic [1:0] steps);
    logic [6:0] age;
    logic [31:0] view;
    age=tc_short_age(h,old_age,literal,steps);
    view=literal;
    if (literal[31:12]==literal[19:0]) view[30:24]=literal[30:24]^age;
    else if (literal[23:12]==literal[11:0]) view[31]=~literal[7];
    tc_redundant={age,view};
endfunction
