// Derive the exact W=32,K=24,p=12 code from a W=64,K=56,p=12 word.
// The 64-bit code is the only stored state. Only the 32-history bank sees this view.
function automatic logic [31:0] tc_project32(input logic [63:0] h);
    logic match24, match32, full64;
    logic [6:0] age64, age32;
    logic [31:0] errors;
    logic [15:0] e16;
    logic [7:0] e8;
    logic [3:0] e4;
    logic [1:0] e2;
    logic [4:0] distance;
    match24 = h[23:12]==h[11:0];
    match32 = match24 && h[31:24]==h[19:12];
    full64 = h[55:12]==h[43:0] && h[63]==h[3];
    age64 = h[62:56] ^ {h[2:0],h[11:8]};
    // For lengths 32..63, find 63 minus the first mismatching position.
    // Position 63 is a sentinel because h[63] may be a marker.
    errors = {1'b1,h[62:32]^h[50:20]};
    distance[4] = |errors[15:0];
    e16 = distance[4] ? errors[15:0] : errors[31:16];
    distance[3] = |e16[7:0];
    e8 = distance[3] ? e16[7:0] : e16[15:8];
    distance[2] = |e8[3:0];
    e4 = distance[2] ? e8[3:0] : e8[7:4];
    distance[1] = |e4[1:0];
    e2 = distance[1] ? e4[1:0] : e4[3:2];
    distance[0] = e2[0];
    age32 = full64 ? (age64>7'd32 ? age64-7'd32 : 7'd0) : {2'b11,distance};
    tc_project32 = h[31:0];
    if (match32) tc_project32[30:24] = h[30:24]^age32;
    else if (match24) tc_project32[31] = ~h[7];
endfunction
