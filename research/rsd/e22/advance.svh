    // Simulation instance includes multiple controls. Tie mode to a constant for synthesis.
    function automatic logic [9:0] next10(input logic [9:0] h, input logic y, input logic [3:0] mode);
        logic [9:0] raw;
        logic old4, same4, old5, same5;
        raw={h[8:0],y};
        old4= (&h[3:0]) || !(|h[3:0]);
        same4= (&raw[3:0]) || !(|raw[3:0]);
        old5= (&h[4:0]) || !(|h[4:0]);
        same5= (&raw[4:0]) || !(|raw[4:0]);
        next10=raw;
        case (mode)
          1,2,3,5: begin
            if (same4) begin
                if (!old4 || mode==3) next10={6'b0,raw[3:0]};
                else if (mode!=5 && (&h[9:4])) next10=h;
                else next10={h[9:4]+6'b1,raw[3:0]};
            end else if (mode==2 && old4) next10={{9{h[0]}},y};
          end
          4: next10={(h[0]==y ? ((&h[9:4]) ? h[9:4] : h[9:4]+6'b1) : 6'b0),raw[3:0]};
          6: begin
            if (same5) begin
                if (!old5) next10={5'b0,raw[4:0]};
                else if (&h[9:5]) next10=h;
                else next10={h[9:5]+5'b1,raw[4:0]};
            end
          end
          7: begin
            if (h[9]==y) next10={h[9:5],((&h[4:0])?h[4:0]:h[4:0]+5'b1)};
            else next10={y,(h[4]?4'd15:h[3:0]),5'b0};
          end
          default: next10=raw;
        endcase
    endfunction
