module tb;
    parameter integer MODE = 0, SHAPE = 0;
    logic [9:0] h, expected [0:16383];
    logic y0, y1, en0, en1;
    wire [9:0] rtl, gates;
    top #(.MODE(MODE[3:0]), .SHAPE(SHAPE)) source(h,y0,y1,en0,en1,rtl);
    netlist mapped(h,y0,y1,en0,en1,gates);
    initial begin
        $readmemh("oracle.hex",expected);
        for (integer v=0; v<16384; v=v+1) begin
            {en1,en0,y1,y0,h}=v[13:0];
            #1;
            if (rtl !== expected[v] || gates !== expected[v] || (^expected[v] === 1'bx))
                $fatal(1, "mode=%d shape=%d vector=%h reference=%h rtl=%h gates=%h",
                          MODE, SHAPE, v, expected[v], rtl, gates);
        end
        $display("PASS 16384 vectors");
        $finish;
    end
endmodule
