// Shared physical state for three static memory training policies.
// 00 shadow (always learn), 01 confirm, 10 rotating (always learn).
// Requests are already registered. The current request is never its own witness.
module RecentConflict(
    input logic clk, rst, rotate, confirm, request,
    input logic [9:0] index,
    output logic match, allow,
    output logic [15:0] phase
);
    logic [43:0] history;
    always_ff @(posedge clk) begin
        if (rst)
            history <= '0;
        else if (rotate)
            history <= {28'b0, history[15:0]+16'd1};
        else if (request)
            history <= {history[32:0], 1'b1, index};
    end
    always_comb begin
        match = 1'b0;
        for (int i=0; i<4; i++)
            match |= history[i*11+10] && (history[i*11+:10] == index);
        phase = history[15:0];
        allow = request && (!confirm || match);
    end
endmodule
