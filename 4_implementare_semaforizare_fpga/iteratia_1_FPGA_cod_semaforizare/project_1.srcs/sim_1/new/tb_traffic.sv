`timescale 1ns / 1ps

module tb_traffic;
    // 1 "second" = 10 000 clocks (100 us) 
    localparam CLK_HZ = 10_000;
    localparam BAUD   = 1_000;
    localparam CPB    = CLK_HZ / BAUD;

    logic clk = 0;
    always #5 clk = ~clk;

    logic cpu_resetn = 1, sw0 = 1, btnc = 0;
    logic [3:0] vga_r, vga_g, vga_b;
    logic vga_hs, vga_vs, uart_txd;
    logic [15:0] led;

    traffic_top #(.CLK_HZ(CLK_HZ), .BAUD(BAUD)) dut (
        .clk_100mhz(clk), .cpu_resetn(cpu_resetn), .sw0(sw0), .btnc(btnc),
        .vga_r(vga_r), .vga_g(vga_g), .vga_b(vga_b), .vga_hs(vga_hs), .vga_vs(vga_vs),
        .uart_txd(uart_txd), .led(led)
    );

    // signals
    logic [1:0] light;
    logic [6:0] seconds, seconds_left;
    logic       auto_mode, second_tick;
    assign light        = dut.light;
    assign seconds      = dut.seconds;
    assign seconds_left = dut.seconds_left;
    assign auto_mode    = dut.auto_mode;
    assign second_tick  = dut.second_tick;

    function string name(input logic [1:0] l);
        case (l)
            0:       return "VERDE";
            1:       return "GALBEN";
            default: return "ROSU";
        endcase
    endfunction

    // count seconds in each light
    int ticks = 0, errors = 0;
    logic [1:0] prev_light = 0;

    always @(posedge clk) begin
        if (auto_mode && second_tick) ticks++;
        if (dut.light_changed) begin
            if (auto_mode) begin
                $display("[%0t ns] %s -> %s dupa %0d secunde", $time, name(prev_light), name(light), ticks);
                if ((prev_light == 1 && ticks != 5) || (prev_light != 1 && ticks != 60)) begin
                    $display("   EROARE: durata gresita");
                    errors++;
                end
            end
            prev_light = light;
            ticks = 0;
        end
    end

    // uart receiver, prints the text to the console
    logic [7:0] rx_byte;
    initial forever begin
        @(negedge uart_txd);
        repeat (CPB / 2) @(posedge clk);
        for (int i = 0; i < 8; i++) begin
            repeat (CPB) @(posedge clk);
            rx_byte[i] = uart_txd;
        end
        repeat (CPB) @(posedge clk);
        if (rx_byte != 8'h0D) $write("%c", rx_byte);
    end

    initial begin
        repeat (CLK_HZ) @(posedge clk);

        $display("---- MANUAL: 3 apasari ----");
        repeat (3) begin
            btnc = 1; repeat (CLK_HZ / 20) @(posedge clk);
            btnc = 0; repeat (CLK_HZ / 2)  @(posedge clk);
        end

        $display("---- AUTOMAT ----");
        sw0 = 0;
        repeat (10) @(posedge clk);
        ticks = 0;
        repeat (2 * 125 * CLK_HZ + CLK_HZ / 2) @(posedge clk);

        if (errors == 0) $display("==== TEST OK ====");
        else             $display("==== %0d ERORI ====", errors);
        $finish;
    end
endmodule
