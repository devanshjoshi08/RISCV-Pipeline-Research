// Exhaust all (read address, write address, read enable, write enable)
// tuples after initializing every row. DEBUG is off in the reference.
module compare;
  localparam W = `WIDTH;
  logic clk=0, re, we;
  logic [4:0] ra, wa;
  logic [W-1:0] wd;
  wire [W-1:0] rtl_out, gate_out;
  reg [W-1:0] shadow [0:31];
  reg [95:0] random_word=96'h97311daf81c4470dd079980b;
  integer transactions=0, comparisons=0, collisions=0;
  RegFile #(W,32,1,1) rtl(clk,re,ra,rtl_out,we,wa,wd);
  `MAPPED dut(.clk(clk),.IN_re(re),.IN_raddr(ra),.IN_we(we),.IN_waddr(wa),
              .IN_wdata(wd),.OUT_rdata(gate_out));
  task run(input logic check, input logic r, w, input logic [4:0] a, b);
    reg [W-1:0] old;
    begin
      for (integer t=0;t<13;t=t+1)
        random_word={random_word[94:0],random_word[95]^random_word[93]^random_word[48]^random_word[46]};
      re=r; we=w; ra=a; wa=b; wd=random_word[W-1:0];
      old=shadow[a];
      #1 clk=1;
      #1 clk=0;
      if (check) begin
        if (gate_out!==old || (^old)===1'bx)
          $fatal(1,"mapped data error");
        if (r && rtl_out!==old) $fatal(1,"RTL read error");
        if (!r && rtl_out!=={W{1'bx}}) $fatal(1,"disabled RTL read should be X");
        transactions=transactions+1;
        if (r) comparisons=comparisons+1;
        if (r && w && a==b) collisions=collisions+1;
      end
      if (w) shadow[b]=wd;
    end
  endtask
  initial begin
    for (integer i=0;i<32;i=i+1) run(0,0,1,0,i);
    for (integer a=0;a<32;a=a+1)
      for (integer b=0;b<32;b=b+1)
        for (integer m=0;m<4;m=m+1) run(1,m[0],m[1],a,b);
    if (transactions!=4096 || comparisons!=2048 || collisions!=32)
      $fatal(1,"coverage failure");
    $display("PASS width=%0d tuples=%0d valid=%0d same_row_read_write=%0d",W,transactions,comparisons,collisions);
    $finish;
  end
endmodule
