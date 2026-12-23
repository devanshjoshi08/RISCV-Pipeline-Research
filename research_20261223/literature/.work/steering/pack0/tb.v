module tb;
reg [8:0] p; reg [12:0] low; reg [2555:0] data;
wire [341:0] out; reg [341:0] expected;
cone dut(p,low,data,out);
integer f,n=0;
initial begin
 f=$fopen("vectors.dat","r");
 while($fscanf(f,"%x %x %x %x",p,low,data,expected)==4) begin
    #1;
    if (out !== expected) $fatal(1,"Mismatch p=%d, out=%h expected=%h",p,out,expected);
    n=n+1;
 end
 if(n!=544) $fatal(1,"bad vector count");
end
endmodule
