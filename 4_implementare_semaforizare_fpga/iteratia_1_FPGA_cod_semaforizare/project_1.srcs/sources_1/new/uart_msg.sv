module uart_msg #(
    parameter CLKS_PER_BIT = 868
)(
    input  logic       clk,
    input  logic       light_changed,
    input  logic       second_tick,
    input  logic       auto_mode,
    input  logic [1:0] light,
    input  logic [6:0] seconds_left,
    output logic       uart_txd
);
    localparam logic [8*41-1:0] TXT_END = {" secunde pana la schimbarea semaforului", 8'h0D, 8'h0A};

    logic [8*64-1:0] buffer = 0;
    logic [6:0]      count  = 0;
    logic            send_light = 0, send_time = 0;

    logic       tx_start = 0, tx_busy;
    logic [7:0] tx_data  = 0;

    uart_tx #(.CLKS_PER_BIT(CLKS_PER_BIT)) tx_inst (
        .clk(clk), .start(tx_start), .data(tx_data),
        .tx(uart_txd), .busy(tx_busy)
    );

    logic [7:0] tens, units;
    assign tens  = 8'h30 + seconds_left / 10;
    assign units = 8'h30 + seconds_left % 10;

    always_ff @(posedge clk) begin
        tx_start <= 0;

        if (count == 0) begin
            if (send_light) begin
                send_light <= 0;
                case (light)
                    2'd0:    begin buffer <= {"Semaforul este VERDE", 8'h0D, 8'h0A};  count <= 22; end
                    2'd1:    begin buffer <= {"Semaforul este GALBEN", 8'h0D, 8'h0A}; count <= 23; end
                    default: begin buffer <= {"Semaforul este ROSU", 8'h0D, 8'h0A};   count <= 21; end
                endcase
            end
            else if (send_time) begin
                send_time <= 0;
                if (auto_mode) begin
                    if (seconds_left >= 10) begin
                        buffer <= {"Mai sunt ", tens, units, TXT_END};
                        count  <= 52;
                    end else begin
                        buffer <= {"Mai sunt ", units, TXT_END};
                        count  <= 51;
                    end
                end
            end
        end
        else if (!tx_busy && !tx_start) begin
            tx_data  <= buffer[8*count-1 -: 8];
            tx_start <= 1;
            count    <= count - 1;
        end

        if (light_changed) send_light <= 1;
        if (second_tick)   send_time  <= 1;
    end
endmodule
