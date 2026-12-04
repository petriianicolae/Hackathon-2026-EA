module traffic_top #(
    parameter CLK_HZ = 100_000_000,
    parameter BAUD   = 115_200
)(
    input  logic        clk_100mhz,
    input  logic        cpu_resetn,
    input  logic        sw0,
    input  logic        btnc,

    output logic [3:0]  vga_r, vga_g, vga_b,
    output logic        vga_hs, vga_vs,

    output logic        uart_txd,
    output logic [15:0] led
);
    localparam GREEN = 2'd0, YELLOW = 2'd1, RED = 2'd2;

    // ==========================================
    // CLOCK
    // ==========================================
    logic clk_25mhz;

    clk_wiz_0 vga_clock_gen (
        .clk_out1(clk_25mhz),
        .clk_in1(clk_100mhz)
    );

    // ==========================================
    // INPUTS
    // ==========================================
    logic [1:0] rst_sync = 2'b00;
    logic [1:0] sw_sync  = 2'b11;
    logic [1:0] btn_sync = 2'b00;

    always_ff @(posedge clk_100mhz) begin
        rst_sync <= {rst_sync[0], ~cpu_resetn};
        sw_sync  <= {sw_sync[0], sw0};
        btn_sync <= {btn_sync[0], btnc};
    end

    logic rst, auto_mode;
    assign rst       = rst_sync[1];
    assign auto_mode = ~sw_sync[1];   // SW0 up = manual, down = auto

    // button debounce ~10 ms
    logic [23:0] db_cnt = 0;
    logic btn_state = 0, btn_prev = 0, btn_press;

    always_ff @(posedge clk_100mhz) begin
        btn_prev <= btn_state;
        if (btn_sync[1] == btn_state)
            db_cnt <= 0;
        else if (db_cnt == CLK_HZ / 100) begin
            btn_state <= btn_sync[1];
            db_cnt <= 0;
        end else
            db_cnt <= db_cnt + 1;
    end

    assign btn_press = btn_state & ~btn_prev;

    // ==========================================
    // TRAFFIC LIGHT
    // ==========================================
    logic [1:0]  light = GREEN;
    logic [6:0]  seconds = 0;          // seconds spent in current light
    logic [6:0]  seconds_left;
    logic [26:0] sec_cnt = 0;
    logic        auto_prev = 0;
    logic        light_changed = 1;
    logic        second_tick = 0;

    function automatic logic [1:0] next_light(input logic [1:0] l);
        case (l)
            GREEN:   return YELLOW;
            YELLOW:  return RED;
            default: return GREEN;
        endcase
    endfunction

    function automatic logic [6:0] duration(input logic [1:0] l);
        case (l)
            GREEN:   return 60;
            YELLOW:  return 5;
            default: return 60;
        endcase
    endfunction

    always_ff @(posedge clk_100mhz) begin
        light_changed <= 0;
        second_tick   <= 0;
        auto_prev     <= auto_mode;

        if (rst) begin
            light         <= GREEN;
            seconds       <= 0;
            sec_cnt       <= 0;
            light_changed <= 1;
        end
        else if (auto_mode && !auto_prev) begin
            sec_cnt     <= 0;
            seconds     <= 0;
            second_tick <= 1;
        end
        else if (!auto_mode) begin
            if (btn_press) begin
                light         <= next_light(light);
                seconds       <= 0;
                light_changed <= 1;
            end
        end
        else if (sec_cnt == CLK_HZ - 1) begin
            sec_cnt     <= 0;
            second_tick <= 1;
            if (seconds == duration(light) - 1) begin
                light         <= next_light(light);
                seconds       <= 0;
                light_changed <= 1;
            end else
                seconds <= seconds + 1;
        end
        else
            sec_cnt <= sec_cnt + 1;
    end

    assign seconds_left = duration(light) - seconds;

    // ==========================================
    // VGA + UART + LEDS
    // ==========================================
    vga_traffic vga_inst (
        .clk_25mhz(clk_25mhz),
        .light(light),
        .vga_r(vga_r), .vga_g(vga_g), .vga_b(vga_b),
        .vga_hs(vga_hs), .vga_vs(vga_vs)
    );

    uart_msg #(.CLKS_PER_BIT(CLK_HZ / BAUD)) uart_inst (
        .clk(clk_100mhz),
        .light_changed(light_changed),
        .second_tick(second_tick),
        .auto_mode(auto_mode),
        .light(light),
        .seconds_left(seconds_left),
        .uart_txd(uart_txd)
    );

    // LED1 blinks when the uart sends something
    logic [23:0] tx_led_cnt = 0;
    always_ff @(posedge clk_100mhz) begin
        if (!uart_txd)            tx_led_cnt <= 10_000_000;
        else if (tx_led_cnt != 0) tx_led_cnt <= tx_led_cnt - 1;
    end

    assign led[0]    = auto_mode;
    assign led[1]    = (tx_led_cnt != 0);
    assign led[12:2] = 0;
    assign led[13]   = (light == GREEN);
    assign led[14]   = (light == YELLOW);
    assign led[15]   = (light == RED);

endmodule
