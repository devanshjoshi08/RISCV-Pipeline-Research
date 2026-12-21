// Project at a known offset of zero, one or two appended outcomes.
// Long countdown saturation and short prefix priority run in parallel.
// The low 32 bits of literal already include the appended outcome(s).
function automatic logic [31:0] tc_look(
    input logic [63:0] h, input logic [31:0] literal, input logic [1:0] steps);
    logic rich, short_match, full;
    logic [6:0] age, shift, older, young, selected;
    logic [33:0] bad;
    rich = h[55:12]==h[43:0] && h[63]==h[3];
    short_match = literal[23:12]==literal[11:0];
    full = short_match && literal[31:24]==literal[19:12];
    age = h[62:56] ^ {h[2:0],h[11:8]};
    shift = 7'd32+{5'd0,steps};
    older = age>shift ? age-shift : 7'b0;
    // In the non-rich case n=63 if the sentinel wins. Prefix errors
    // below 30 already force !full. No upper countdown bits are needed.
    bad={1'b1,h[62:30]^h[50:18]};
    young=0;
    for (integer i=0; i<34; i=i+1)
        if (bad[i] && ((bad & ((34'd1<<i)-1))==0))
            young=young | 7'(8'd129-8'(i)-{6'd0,steps});
    selected=rich ? older : young;
    tc_look=literal;
    if (full) tc_look[30:24]=literal[30:24]^selected;
    else if (short_match) tc_look[31]=~literal[7];
endfunction
