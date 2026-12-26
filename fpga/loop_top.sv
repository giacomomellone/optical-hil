`default_nettype none
module loop_top (
    input logic clk, reset, valid, start, last,
    input logic [7:0] pixel,
    output logic done, good, fault,
    output logic [13:0] x,
    output logic signed [15:0] command
);
  profiler measurement (.clk, .reset, .valid, .start, .last, .pixel, .done, .good, .x);
  integrator feedback (.clk, .reset, .done, .good, .x, .command, .fault);
endmodule
`default_nettype wire
