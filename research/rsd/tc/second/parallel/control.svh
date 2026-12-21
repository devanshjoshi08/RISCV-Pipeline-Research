wire take_old = ctl[1] && ctl[16:14]>ctl[13:11];
wire repair = (ctl[10:8]==HIST_WRITE_0 || ctl[10:8]==HIST_WRITE_1 ||
               ctl[10:8]==HIST_APPEND_0 || ctl[10:8]==HIST_APPEND_1);
wire correct = ctl[10:8]==HIST_WRITE_1 || ctl[10:8]==HIST_APPEND_1;
wire [63:0] pair = tc_p12_enabled ? tc_dual(saved,ctl[2],correct) : {saved[61:0],ctl[2],correct};
wire [63:0] earlier = tc_step64(saved,ctl[2],tc_p12_enabled);
wire [63:0] fixed_one = tc_step64(saved,correct,tc_p12_enabled);
wire [63:0] advanced = tc_step64(history,ctl[7],tc_p12_enabled);
wire [63:0] recovered = take_old ? (repair ? pair : earlier) : (repair ? fixed_one : saved);
wire advance = ctl[4] && ctl[5] && !ctl[6];
wire training = ctl[1] && ctl[3] && ctl[19:17]>ctl[13:11];
wire [63:0] lookupHistory = ctl[0] ? recovered : (advance ? advanced : history);
wire [63:0] updHistory = training ? earlier : saved;
wire [31:0] s0=tc_look(saved,saved[31:0],0);
wire [31:0] s1=tc_look(saved,{saved[30:0],ctl[2]},1);
wire [31:0] f1=tc_look(saved,{saved[30:0],correct},1);
wire [31:0] s2=tc_look(saved,{saved[29:0],ctl[2],correct},2);
wire [31:0] live0=tc_look(history,history[31:0],0);
wire [31:0] live1=tc_look(history,{history[30:0],ctl[7]},1);
wire [31:0] short_read=ctl[0] ?
     (take_old ? (repair ? s2 : s1) : (repair ? f1 : s0)) :
     (advance ? live1 : live0);
wire [31:0] short_write=training ? s1 : s0;
