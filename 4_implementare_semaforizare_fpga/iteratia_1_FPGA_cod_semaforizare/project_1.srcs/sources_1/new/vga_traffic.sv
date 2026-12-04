module vga_traffic (
    input  logic       clk_25mhz,
    input  logic [1:0] light,
    output logic [3:0] vga_r, vga_g, vga_b,
    output logic       vga_hs, vga_vs
);
    localparam H_DISPLAY = 640, H_FP = 16, H_SYNC = 96, H_BP = 48, H_MAX = 800;
    localparam V_DISPLAY = 480, V_FP = 10, V_SYNC = 2,  V_BP = 33, V_MAX = 525;

    logic [9:0] h_count = 0;
    logic [9:0] v_count = 0;
    logic       video_active;

    always_ff @(posedge clk_25mhz) begin
        if (h_count == H_MAX - 1) begin
            h_count <= 0;
            if (v_count == V_MAX - 1) v_count <= 0;
            else                      v_count <= v_count + 1;
        end else begin
            h_count <= h_count + 1;
        end
    end

    assign vga_hs = ~(h_count >= (H_DISPLAY + H_FP) && h_count < (H_DISPLAY + H_FP + H_SYNC));
    assign vga_vs = ~(v_count >= (V_DISPLAY + V_FP) && v_count < (V_DISPLAY + V_FP + V_SYNC));
    assign video_active = (h_count < H_DISPLAY) && (v_count < V_DISPLAY);

    always_ff @(posedge clk_25mhz) begin
        if (video_active) begin
            case (light)
                2'd0:    begin vga_r <= 4'h0; vga_g <= 4'hF; vga_b <= 4'h0; end // green
                2'd1:    begin vga_r <= 4'hF; vga_g <= 4'hC; vga_b <= 4'h0; end // yellow
                default: begin vga_r <= 4'hF; vga_g <= 4'h0; vga_b <= 4'h0; end // red
            endcase
        end else begin
            vga_r <= 4'h0; vga_g <= 4'h0; vga_b <= 4'h0;
        end
    end
endmodule
