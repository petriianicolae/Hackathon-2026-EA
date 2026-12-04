module uart_tx #(
    parameter CLKS_PER_BIT = 868   // 100 MHz / 115200
)(
    input  logic       clk,
    input  logic       start,
    input  logic [7:0] data,
    output logic       tx,
    output logic       busy
);
    logic [9:0]  shift   = 10'h3FF;
    logic [15:0] clk_cnt = 0;
    logic [3:0]  bit_cnt = 0;
    logic        active  = 0;

    assign tx   = shift[0];
    assign busy = active;

    always_ff @(posedge clk) begin
        if (!active) begin
            if (start) begin
                shift   <= {1'b1, data, 1'b0};   // stop, data, start
                active  <= 1;
                clk_cnt <= 0;
                bit_cnt <= 0;
            end
        end
        else if (clk_cnt == CLKS_PER_BIT - 1) begin
            clk_cnt <= 0;
            shift   <= {1'b1, shift[9:1]};
            if (bit_cnt == 9) active <= 0;
            else              bit_cnt <= bit_cnt + 1;
        end
        else
            clk_cnt <= clk_cnt + 1;
    end
endmodule
