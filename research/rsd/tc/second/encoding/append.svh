// W=64, p=12, K=56. Newest bit at position zero. Reset is saturated zero.
function automatic logic [63:0] tc_step64(
    input logic [63:0] h, input logic y, input logic enabled);
    logic repeat55, rich, continues, full_next;
    logic [6:0] age, countdown;
    logic [7:0] pattern_top;
    logic [63:0] q;
    // Periodic extension at positions 62 down through 55.
    pattern_top = {h[2:0],h[11:7]};
    repeat55 = h[54:12] == h[42:0];
    rich = repeat55 && h[55]==h[43] && h[63]==h[3];
    continues = repeat55 && y==h[11];
    full_next = rich || (h[62:55]==h[50:43]);
    age = h[62:56] ^ pattern_top[7:1];
    countdown = !rich ? 7'd127 : (|age) ? age-7'd1 : 7'd0;
    q = {h[62:0],y};
    // Decode before shifting. For a literal short match only bit 63 changes.
    if (enabled) begin
        if (rich) q[63:56] = pattern_top;
        if (continues) begin
            q[63] = full_next ? h[2] : ~h[2];
            if (full_next) q[62:56] = pattern_top[6:0] ^ countdown;
        end
    end
    tc_step64 = q;
endfunction
