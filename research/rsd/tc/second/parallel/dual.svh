// Exactly tc_step64(tc_step64(h,a,1),b,1). Input a is older than b.
function automatic logic [63:0] tc_dual(
    input logic [63:0] h, input logic a, input logic b);
    logic [62:12] ok;
    logic [7:0] pattern;
    logic [6:0] age, old_count, new_count;
    logic rich, first, second, short_match;
    logic [63:0] q;

    ok = ~(h[62:12] ^ h[50:0]);
    pattern = {h[1:0],h[11:6]};
    age = h[62:56] ^ {h[2:0],h[11:8]};
    // Saturating subtraction of two ignores the low bit in the borrow chain.
    old_count = (|age[6:1]) ? {age[6:1]-6'd1,age[0]} : 7'd0;
    // A new run starts on the first append iff the oldest comparison also holds.
    new_count = {6'b111111,~ok[62]};
    rich = (&ok[55:12]) && (h[63] == h[3]);
    first = (a == h[11]) && (&ok[62:12]);
    second = (a == h[11]) && (b == h[10]) && (rich || (&ok[61:12]));
    short_match = (a == h[11]) && (b == h[10]) && (&ok[53:12]);

    q = {h[61:0],a,b};
    if (rich || first) q[63:56] = pattern;
    if (short_match) q[63] = ~pattern[7];
    if (second) q[63:56] = {pattern[7],pattern[6:0] ^ (rich ? old_count : new_count)};
    tc_dual = q;
endfunction
