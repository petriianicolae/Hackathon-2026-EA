// Copyright 1986-2022 Xilinx, Inc. All Rights Reserved.
// Copyright 2022-2026 Advanced Micro Devices, Inc. All Rights Reserved.
// --------------------------------------------------------------------------------
// Tool Version: Vivado v.2026.1 (win64) Build 6511674 Tue Jun 16 11:02:23 MDT 2026
// Date        : Wed Aug 12 21:29:54 2026
// Host        : Petriia running 64-bit major release  (build 9200)
// Command     : write_verilog -force -mode funcsim -rename_top decalper_eb_ot_sdeen_pot_pi_dehcac_xnilix -prefix
//               decalper_eb_ot_sdeen_pot_pi_dehcac_xnilix_ video_bram_ip_sim_netlist.v
// Design      : video_bram_ip
// Purpose     : This verilog netlist is a functional simulation representation of the design and should not be modified
//               or synthesized. This netlist cannot be used for SDF annotated simulation.
// Device      : xc7a100tcsg324-1
// --------------------------------------------------------------------------------
`timescale 1 ps / 1 ps

(* CHECK_LICENSE_TYPE = "video_bram_ip,blk_mem_gen_v8_4_13,{}" *) (* downgradeipidentifiedwarnings = "yes" *) (* x_core_info = "blk_mem_gen_v8_4_13,Vivado 2026.1" *) 
(* NotValidForBitStream *)
module decalper_eb_ot_sdeen_pot_pi_dehcac_xnilix
   (clka,
    ena,
    wea,
    addra,
    dina,
    clkb,
    addrb,
    doutb);
  (* x_interface_info = "xilinx.com:interface:bram:1.0 BRAM_PORTA CLK" *) (* x_interface_mode = "slave BRAM_PORTA" *) (* x_interface_parameter = "XIL_INTERFACENAME BRAM_PORTA, MEM_ADDRESS_MODE BYTE_ADDRESS, MEM_SIZE 8192, MEM_WIDTH 32, MEM_ECC NONE, MASTER_TYPE OTHER, READ_LATENCY 1" *) input clka;
  (* x_interface_info = "xilinx.com:interface:bram:1.0 BRAM_PORTA EN" *) input ena;
  (* x_interface_info = "xilinx.com:interface:bram:1.0 BRAM_PORTA WE" *) input [0:0]wea;
  (* x_interface_info = "xilinx.com:interface:bram:1.0 BRAM_PORTA ADDR" *) input [9:0]addra;
  (* x_interface_info = "xilinx.com:interface:bram:1.0 BRAM_PORTA DIN" *) input [15:0]dina;
  (* x_interface_info = "xilinx.com:interface:bram:1.0 BRAM_PORTB CLK" *) (* x_interface_mode = "slave BRAM_PORTB" *) (* x_interface_parameter = "XIL_INTERFACENAME BRAM_PORTB, MEM_ADDRESS_MODE BYTE_ADDRESS, MEM_SIZE 8192, MEM_WIDTH 32, MEM_ECC NONE, MASTER_TYPE OTHER, READ_LATENCY 1" *) input clkb;
  (* x_interface_info = "xilinx.com:interface:bram:1.0 BRAM_PORTB ADDR" *) input [9:0]addrb;
  (* x_interface_info = "xilinx.com:interface:bram:1.0 BRAM_PORTB DOUT" *) output [15:0]doutb;

  wire [9:0]addra;
  wire [9:0]addrb;
  wire clka;
  wire clkb;
  wire [15:0]dina;
  wire [15:0]doutb;
  wire ena;
  wire [0:0]wea;
  wire NLW_U0_dbiterr_UNCONNECTED;
  wire NLW_U0_rsta_busy_UNCONNECTED;
  wire NLW_U0_rstb_busy_UNCONNECTED;
  wire NLW_U0_s_axi_arready_UNCONNECTED;
  wire NLW_U0_s_axi_awready_UNCONNECTED;
  wire NLW_U0_s_axi_bvalid_UNCONNECTED;
  wire NLW_U0_s_axi_dbiterr_UNCONNECTED;
  wire NLW_U0_s_axi_rlast_UNCONNECTED;
  wire NLW_U0_s_axi_rvalid_UNCONNECTED;
  wire NLW_U0_s_axi_sbiterr_UNCONNECTED;
  wire NLW_U0_s_axi_wready_UNCONNECTED;
  wire NLW_U0_sbiterr_UNCONNECTED;
  wire [15:0]NLW_U0_douta_UNCONNECTED;
  wire [9:0]NLW_U0_rdaddrecc_UNCONNECTED;
  wire [3:0]NLW_U0_s_axi_bid_UNCONNECTED;
  wire [1:0]NLW_U0_s_axi_bresp_UNCONNECTED;
  wire [9:0]NLW_U0_s_axi_rdaddrecc_UNCONNECTED;
  wire [15:0]NLW_U0_s_axi_rdata_UNCONNECTED;
  wire [3:0]NLW_U0_s_axi_rid_UNCONNECTED;
  wire [1:0]NLW_U0_s_axi_rresp_UNCONNECTED;

  (* C_ADDRA_WIDTH = "10" *) 
  (* C_ADDRB_WIDTH = "10" *) 
  (* C_ALGORITHM = "1" *) 
  (* C_AXI_ID_WIDTH = "4" *) 
  (* C_AXI_SLAVE_TYPE = "0" *) 
  (* C_AXI_TYPE = "1" *) 
  (* C_BYTE_SIZE = "9" *) 
  (* C_COMMON_CLK = "0" *) 
  (* C_COUNT_18K_BRAM = "1" *) 
  (* C_COUNT_36K_BRAM = "0" *) 
  (* C_CTRL_ECC_ALGO = "NONE" *) 
  (* C_DEFAULT_DATA = "0" *) 
  (* C_DISABLE_WARN_BHV_COLL = "0" *) 
  (* C_DISABLE_WARN_BHV_RANGE = "0" *) 
  (* C_ELABORATION_DIR = "./" *) 
  (* C_ENABLE_32BIT_ADDRESS = "0" *) 
  (* C_EN_DEEPSLEEP_PIN = "0" *) 
  (* C_EN_ECC_PIPE = "0" *) 
  (* C_EN_RDADDRA_CHG = "0" *) 
  (* C_EN_RDADDRB_CHG = "0" *) 
  (* C_EN_SAFETY_CKT = "0" *) 
  (* C_EN_SHUTDOWN_PIN = "0" *) 
  (* C_EN_SLEEP_PIN = "0" *) 
  (* C_EST_POWER_SUMMARY = "Estimated Power for IP     :     2.7261 mW" *) 
  (* C_FAMILY = "artix7" *) 
  (* C_HAS_AXI_ID = "0" *) 
  (* C_HAS_ENA = "1" *) 
  (* C_HAS_ENB = "0" *) 
  (* C_HAS_INJECTERR = "0" *) 
  (* C_HAS_MEM_OUTPUT_REGS_A = "0" *) 
  (* C_HAS_MEM_OUTPUT_REGS_B = "0" *) 
  (* C_HAS_MUX_OUTPUT_REGS_A = "0" *) 
  (* C_HAS_MUX_OUTPUT_REGS_B = "0" *) 
  (* C_HAS_REGCEA = "0" *) 
  (* C_HAS_REGCEB = "0" *) 
  (* C_HAS_RSTA = "0" *) 
  (* C_HAS_RSTB = "0" *) 
  (* C_HAS_SOFTECC_INPUT_REGS_A = "0" *) 
  (* C_HAS_SOFTECC_OUTPUT_REGS_B = "0" *) 
  (* C_INITA_VAL = "0" *) 
  (* C_INITB_VAL = "0" *) 
  (* C_INIT_FILE = "video_bram_ip.mem" *) 
  (* C_INIT_FILE_NAME = "no_coe_file_loaded" *) 
  (* C_INTERFACE_TYPE = "0" *) 
  (* C_LOAD_INIT_FILE = "0" *) 
  (* C_MEMORY_OPTIMIZATION = "1" *) 
  (* C_MEM_TYPE = "1" *) 
  (* C_MUX_PIPELINE_STAGES = "0" *) 
  (* C_PRIM_TYPE = "1" *) 
  (* C_READ_DEPTH_A = "1024" *) 
  (* C_READ_DEPTH_B = "1024" *) 
  (* C_READ_LATENCY_A = "1" *) 
  (* C_READ_LATENCY_B = "1" *) 
  (* C_READ_WIDTH_A = "16" *) 
  (* C_READ_WIDTH_B = "16" *) 
  (* C_RSTRAM_A = "0" *) 
  (* C_RSTRAM_B = "0" *) 
  (* C_RST_PRIORITY_A = "CE" *) 
  (* C_RST_PRIORITY_B = "CE" *) 
  (* C_SIM_COLLISION_CHECK = "ALL" *) 
  (* C_USE_BRAM_BLOCK = "0" *) 
  (* C_USE_BYTE_WEA = "0" *) 
  (* C_USE_BYTE_WEB = "0" *) 
  (* C_USE_DEFAULT_DATA = "0" *) 
  (* C_USE_ECC = "0" *) 
  (* C_USE_SOFTECC = "0" *) 
  (* C_USE_URAM = "0" *) 
  (* C_WEA_WIDTH = "1" *) 
  (* C_WEB_WIDTH = "1" *) 
  (* C_WRITE_DEPTH_A = "1024" *) 
  (* C_WRITE_DEPTH_B = "1024" *) 
  (* C_WRITE_MODE_A = "NO_CHANGE" *) 
  (* C_WRITE_MODE_B = "WRITE_FIRST" *) 
  (* C_WRITE_WIDTH_A = "16" *) 
  (* C_WRITE_WIDTH_B = "16" *) 
  (* C_XDEVICEFAMILY = "artix7" *) 
  (* downgradeipidentifiedwarnings = "yes" *) 
  (* is_du_within_envelope = "true" *) 
  decalper_eb_ot_sdeen_pot_pi_dehcac_xnilix_blk_mem_gen_v8_4_13 U0
       (.addra(addra),
        .addrb(addrb),
        .clka(clka),
        .clkb(clkb),
        .dbiterr(NLW_U0_dbiterr_UNCONNECTED),
        .deepsleep(1'b0),
        .dina(dina),
        .dinb({1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0}),
        .douta(NLW_U0_douta_UNCONNECTED[15:0]),
        .doutb(doutb),
        .eccpipece(1'b0),
        .ena(ena),
        .enb(1'b0),
        .injectdbiterr(1'b0),
        .injectsbiterr(1'b0),
        .rdaddrecc(NLW_U0_rdaddrecc_UNCONNECTED[9:0]),
        .regcea(1'b1),
        .regceb(1'b1),
        .rsta(1'b0),
        .rsta_busy(NLW_U0_rsta_busy_UNCONNECTED),
        .rstb(1'b0),
        .rstb_busy(NLW_U0_rstb_busy_UNCONNECTED),
        .s_aclk(1'b0),
        .s_aresetn(1'b0),
        .s_axi_araddr({1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0}),
        .s_axi_arburst({1'b0,1'b0}),
        .s_axi_arid({1'b0,1'b0,1'b0,1'b0}),
        .s_axi_arlen({1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0}),
        .s_axi_arready(NLW_U0_s_axi_arready_UNCONNECTED),
        .s_axi_arsize({1'b0,1'b0,1'b0}),
        .s_axi_arvalid(1'b0),
        .s_axi_awaddr({1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0}),
        .s_axi_awburst({1'b0,1'b0}),
        .s_axi_awid({1'b0,1'b0,1'b0,1'b0}),
        .s_axi_awlen({1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0}),
        .s_axi_awready(NLW_U0_s_axi_awready_UNCONNECTED),
        .s_axi_awsize({1'b0,1'b0,1'b0}),
        .s_axi_awvalid(1'b0),
        .s_axi_bid(NLW_U0_s_axi_bid_UNCONNECTED[3:0]),
        .s_axi_bready(1'b0),
        .s_axi_bresp(NLW_U0_s_axi_bresp_UNCONNECTED[1:0]),
        .s_axi_bvalid(NLW_U0_s_axi_bvalid_UNCONNECTED),
        .s_axi_dbiterr(NLW_U0_s_axi_dbiterr_UNCONNECTED),
        .s_axi_injectdbiterr(1'b0),
        .s_axi_injectsbiterr(1'b0),
        .s_axi_rdaddrecc(NLW_U0_s_axi_rdaddrecc_UNCONNECTED[9:0]),
        .s_axi_rdata(NLW_U0_s_axi_rdata_UNCONNECTED[15:0]),
        .s_axi_rid(NLW_U0_s_axi_rid_UNCONNECTED[3:0]),
        .s_axi_rlast(NLW_U0_s_axi_rlast_UNCONNECTED),
        .s_axi_rready(1'b0),
        .s_axi_rresp(NLW_U0_s_axi_rresp_UNCONNECTED[1:0]),
        .s_axi_rvalid(NLW_U0_s_axi_rvalid_UNCONNECTED),
        .s_axi_sbiterr(NLW_U0_s_axi_sbiterr_UNCONNECTED),
        .s_axi_wdata({1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0,1'b0}),
        .s_axi_wlast(1'b0),
        .s_axi_wready(NLW_U0_s_axi_wready_UNCONNECTED),
        .s_axi_wstrb(1'b0),
        .s_axi_wvalid(1'b0),
        .sbiterr(NLW_U0_sbiterr_UNCONNECTED),
        .shutdown(1'b0),
        .sleep(1'b0),
        .wea(wea),
        .web(1'b0));
endmodule
`pragma protect begin_protected
`pragma protect version = 1
`pragma protect encrypt_agent = "XILINX"
`pragma protect encrypt_agent_info = "Xilinx Encryption Tool 2026.1"
`pragma protect key_keyowner="Synopsys", key_keyname="SNPS-VCS-RSA-2", key_method="rsa"
`pragma protect encoding = (enctype="BASE64", line_length=76, bytes=128)
`pragma protect key_block
kZgFhM2d/jlaPzxpf6XHBAvY3udA2n90sVrL5ios3dCU6DHMG01BptGv7AEkMGv1nBWc9wOv8Ao5
MO+RYUWfJloAgvE9oz3EJHrmhQHk1oDdQ/EpnejIRbEZCjmfHUEI21gyKS6oLdkyx2gHs3HX+wks
75MnE8jDP5XEe0wRk70=

`pragma protect key_keyowner="Aldec", key_keyname="ALDEC15_001", key_method="rsa"
`pragma protect encoding = (enctype="BASE64", line_length=76, bytes=256)
`pragma protect key_block
CotVlRfEkpF8whBUKgocdcjhKyrcMEGPZvHkGVHISj+GCXwa3Gdeme07eFJpz/ZotBRm0H+nvk9U
c+cu76zAYcGZA4BB8k5S5CN9te+cdcMud4cLzxM3NWHdGuMLRnzIf+YH7ADhhyN/3GRT3GlBC9un
8gg46/rnawNHyJnmhY8sUwhYJFSC6Zp+YpCreJEMMsSSR0D4CM0VZx3eT8IWhFsOz6ekLOhifcRk
JdWdOdywGnTqpOq97/LmRPbfEGBiYB5YDEex+rP8S+WkdfZSRXRcMfIMDifCL2F9vyvALaXXU/HK
kczWE+R+OoMRMGX7ipHLpx7Q08Lk2uu9pJiE9Q==

`pragma protect key_keyowner="Mentor Graphics Corporation", key_keyname="MGC-VELOCE-RSA", key_method="rsa"
`pragma protect encoding = (enctype="BASE64", line_length=76, bytes=128)
`pragma protect key_block
tZnJNN2Qmv8npxJcsUh1oNo5AcwWv4Go3b6+WqtB8cYERd3tAiuYpzM9E8x0/NSOgU2lO+XGGWqL
PXOFRGE6+vT9Uw+MMZ7IhiFhNUxakIUv/kmA/Kpo9+5Y8aWN581krtWN9KT8/ccdMg7//qZ5aT8D
c323EB+407vCn2c62Ug=

`pragma protect key_keyowner="Mentor Graphics Corporation", key_keyname="MGC-VERIF-SIM-RSA-2", key_method="rsa"
`pragma protect encoding = (enctype="BASE64", line_length=76, bytes=256)
`pragma protect key_block
KKZGVVr56cxydgpa10+BIppw9vsPylE78OMiTW7WTk1ML6QnGGk6Ufm83Q5BYCGjf79wKt+EDVr2
Faz5O4p7NqDjYc+6UH+r3tYhzg8ax3QQ/lL0h4ROXjjznYZN4GT3jpmEVd5M9uz0VZRUklNggvzs
aHgFve9gt7F5cG1cwxr+CFWUfKcsH6XCTrNM3UP1/Ye33LxT6qzhZVuCb4w1zybXO9K1HZRARNeE
XmaMeB1MHLiswqCVSWCi3ahqMoTIL8Nkwb7LISvYxN88qxMca/sR/Y59W48DrGDRBBzZ48hIpVXK
9wpPb6wF5zA03FsVqRSc5JxQzfKhTSxAnXSVMA==

`pragma protect key_keyowner="Real Intent", key_keyname="RI-RSA-KEY-1", key_method="rsa"
`pragma protect encoding = (enctype="BASE64", line_length=76, bytes=256)
`pragma protect key_block
ywVnQUL8hRlFZUGP9Kpsx7UfX2m6K2oMp1dIrzsl1e7ahG0jDMr0uZjciYiQvVpl++f7jBR3qTGo
/E63+MEs3aH3oSmrd0H/Etz+j2FU3ASZNwvS98uACXUBPzAeEwFUuJ9/8jqLJsiNybXigf8spDDy
xB/JnUfJl4/mmyClxySXyscK3aOnErzAZ9B9i8PeHPttmRn6onzR+wukt29Z0ETtVcyKKb9JQeO5
4ipDn79/o1IPYLzFyyiP5/oKUP/4zmX/6pbiO6bdzi2kdrhBtRE6ztlUGTI0WBHPOO+nZcIlF5S4
jckQo17l4fcqBJC8p6S7fb4eyfp+IU8PFj6wDQ==

`pragma protect key_keyowner="Xilinx", key_keyname="xilinxt_2026.1-2030.x", key_method="rsa"
`pragma protect encoding = (enctype="BASE64", line_length=76, bytes=256)
`pragma protect key_block
GUQu/hEzrCx6whrKX9cnRKGYwu/EkGwKC+5ZIAahvY/upngQfvNVWyz4hLS5Q+jQdoupTTPWruY8
5QnccTfRLO/UNkPmbg8atB4asCjrKgLIhzPG1pqhoH9BtKKby74jLu4vyRH0Hk9XOXkAXLos7eBX
Nudw/vzxy74RzWXjstE5NRhMqfXi+jrP7VLV+NT9AN7PZQ8SsVifNwD2P2HwGzqQT/beYW8LvNbr
bRbtDAwcCcJomfkUvNb4pYE7MuJK22aox2ar8nUAviLnxnmy/ASVSGou0mCxgkZKW88UP70HDIhl
aueFj0IyK2H6IPJM9GCgGAwEeA0w0rzI7faPlg==

`pragma protect key_keyowner="Metrics Technologies Inc.", key_keyname="DSim", key_method="rsa"
`pragma protect encoding = (enctype="BASE64", line_length=76, bytes=256)
`pragma protect key_block
YHSFaIRKyhIVU+ZO/EyZESP/nTM928AcWJGbKx6Nxkm8PEl7yBr3z8S8G0MbToKUpAO14Ei843y2
QSES26grec+g5bQHTjG1w5mR0gi3IRbGAT8ctIbI6qe8HxLmMViuDiYNb2JRHPBhpGjx1o9s0K53
1FVtSLcIMPdvZ6vGzYYlswxXiOA7D0qdnIFeJXb/6BzeYM/ZSO3kXFNYZVuhaNU0AcFxQzxAe/sK
lx5QdNGpyfexd+UnTCdHIul+eFr91+gTUaOVHDR7qvAiX+c3k+nbn4d1gBOExbPG5xXxO9QzpWZH
pkGcv5/2mmPVGGa6bx1rd+/wxxqJYs2r4GBQhQ==

`pragma protect key_keyowner="Atrenta", key_keyname="ATR-SG-RSA-1", key_method="rsa"
`pragma protect encoding = (enctype="BASE64", line_length=76, bytes=384)
`pragma protect key_block
SuOFRD2tIt83R5vOz6fwY9Uj1WJom9jlw00FrgpAa9zzHh8NDaN1pvHliEpw0RI/EXGai+RqFTtv
ODI2Qchq2R+Ohalo8v9B//WzHrQEoZOqY8ExEpKNbhp2IJiwsZKz4enjUze+QgFiZFFBQSuEtvRx
6PvI0tTjXp4d4nJZP6HbKHFzj2SEggoTEvkYm2QqrEIRu3HQ9cXOaM9B77eWbQvHHj8yGYRw4A5u
Grwq5j0VzH8/eaysSLlB32jy65hpz1XiigFMnu01jNTA/Fh2qkMYpJeiiityiftiHDGBeEi78AUU
DCNlSbHo0NgXbyxwgV82OqxM0bTJUXK6Gh6/8xgla6TEAub1vTzQH5Uche+S6QnV24o6ll5HwYyV
RoBr27Aj0mceN3MNqSTnsoEMthFh1MLmp0imxgG/6NjNFKABJTDuaGPLE9XjU59knvKP1VKk9Fp5
rI7Y3IvGFhu0bHKEhV60LLTosXWr9gzS3uKCMCb0T38cAx5GX6FcChb0

`pragma protect key_keyowner="Cadence Design Systems.", key_keyname="CDS_RSA_KEY_VER_1", key_method="rsa"
`pragma protect encoding = (enctype="BASE64", line_length=76, bytes=256)
`pragma protect key_block
WC3gV9hDsJlJGDWXD9/OXXBzEn6vsr7+oOdKz7gm4Rk/FFR50y93jhYmcWd1K2InGg42AOhIHo2Z
TvhSjky9Smc6kaftDv0qbAD/y3awUgVWMhvanfJnlEuAZfoFEJGwGr9jYg55AvfvuX1rQTtKoUFi
ACZ7pJVaLnkCKFVPNuhRAQxCs7KLW7cG1ALcdtOdnRrcG3bh4dHzct2JzL2/VK03C8gPKr3uM6DE
9O0lltoTf/AzP3jfV2LZekZChJx+UY4WWMhnVCiQKoa9voReSAKbrxHl/hqJvWQiYa6CFpABdUpX
fjEHVkVIdpnVpslTz0sOxXMvpxX7F8T6O5KvOA==

`pragma protect key_keyowner="Synplicity", key_keyname="SYNP15_1", key_method="rsa"
`pragma protect encoding = (enctype="BASE64", line_length=76, bytes=256)
`pragma protect key_block
Iqc6J3NDm5J0Ukvjev1H/S4Q4RmJahnBq0A8nClyXeu33t4xanh+aGq3+WcR0KQRtSZvQDrbXWvy
VpRaHzQu/lgwraB5780gv5qhqt1D3uYyerl5fx6fl2ozWlr8yZKs/qaDlktEWGF0MPUsJuYE6ZcM
72yOpO5/ynMUgwJs9FVcK5pRasgkXgOUeN1tA6mmLAiYCor4CtxoB2CGVa0z1Xsrai6cNrXCDd8I
D1f10kYi4ICIsU7uhC3hLMQ66OSpgzGDdHUq52hVB7ESc7B/fk4nrcm0mSK0cPc0un7O8vvvykdb
kA7qDovHJqWd0VWle0m3J0DvA2pKJUU4AmG51A==

`pragma protect key_keyowner="Mentor Graphics Corporation", key_keyname="MGC-PREC-RSA", key_method="rsa"
`pragma protect encoding = (enctype="BASE64", line_length=76, bytes=256)
`pragma protect key_block
Y+N5GKAwdOuN9nS/lU52Y4ZNhFpP5Eg6jiLvP1rQk7jt7v332HLd3dDgIcKOvTZ+cT2qc/fEH3km
qRW6R6MDwiTEv5NDgR96180FbWhHKmyQ/AZmvgAhcSnKARj27eDEkTFcUfN+RgRNycooCPjQ2LvE
RAHSYS+ob7G8GxymUfgoG2pJ1BZF8n98Yv+Aj+fx3pPWyFx63XYQu0VIla5KV1WkhDxakW9v4pJh
kWzHMGwdhrs9q2KAQjFgZaDXVv5oFd/wcJWXkvkbsRdm3Ok9s3OwuaW9LsKnBGReVg6ii5BR+7Za
9w0kFZHcWjmf5ns8L/rFEzHcIGqE15ZlLKYekg==

`pragma protect data_method = "AES128-CBC"
`pragma protect encoding = (enctype = "BASE64", line_length = 76, bytes = 19680)
`pragma protect data_block
k7oDSMopOPMyA3dBy+avBrEJ0aODNYFRhwmIkQu9CcWvLg1Pt1j0vGEJ0Pg4CnxUjXcLLBpXJP+N
XLC359YjgGZ1jdorvwn4nHGqcMYEo32Q1oy04UjaSDPtjcydiCUqJ3Nywf68zI2qVerqHBOu3Q+q
uhtyqxK+oSenwcKeIO3GePL8WFblXexfawe5dkzMy/MqQWuHBUv7F/1Dz7pkpAY+xWdbUVGPo9Nq
y6x/yYPO38mEzR5rheyHDI1P9vDtgkwXpaQ/szaB4Qr31hHYyZ4u+xTDXqgzXEbOEzIy25LPqf0t
xGmwX0deg6w59aRr2x90zH8qERFbF9WQbeVfogvazqnGGveDwDCb5U8H4ykv4nmuowAA7dE0OiKX
2Iw0XUc8aLeZYlDxNQuN8DWZpfOPKKjB8882FpUJpbaBSnaT88RZ/ChP8xEkWtRRHgIBS6x5MoLy
+QXcztG/ke9luQaRx1yLiO9KXB36iXUKH7vTbG3wpQzqGuNjUNPBRXajXav3+mm3y55TPqGnsDXk
5MOwBGb1HUDw4ZaN/Okz7cGMNnlL5jHOLLSdgzKb5cvZroOziEVZonPhdXoX21gWEbiFKSCP5g67
chquQaQyb9oo4aiYSNwtHPjjEjnOh2teTgLwtvrjRSWUQRlrKFqDp8LqzhXrGvklAZRBW2GijpA3
BqaFyf7e1FqRcPayjH7B8paYj0zJUmaI7dmWAW9kD3m3RiWPBrqoBL1p8L/C7c08A6WwS9ZMUglV
KakKOW1pEvLsuEfbbIFFuFhC5SD1YJgbYnIJIBT6J2x28Im2r6/WtNcQ8MmU1fGvGqBaUHXITpXP
CLVDICvHIzwfdYEZb6uMQJEHtyqSkkAFJzya+kkFfmOFdaNZ8OZpr8D4zIyKNSDHINuMwaZEIZ5T
XoDfjQpbaOa0xAhywl026TDR8gkB9LS9KvnnqLXOKdy4EqK0t9UJnMqh5IB9gJtHeVPuEO+Lp68m
vAA0YahtjvhezD8X9oRAUD9pAJOiDa6pjqck1sI/eyhRb/iYy0bL/SeDrNgLaFnuIz/uOnPvnfK4
Gy/pqif9J22c0n2I34mFRVt64BHb7xYGW6BzJ2lLEyksXwklndnBPYriJgVFiMyRRqB+Yd2iZX72
qH9frJuB9WVgDmMVnE0HTFU1d6qoalMcbtiL3ISkXpvEcaK2umBK2CR6nx9nAXnh0SWTGOQu8H6m
Qkwd56JOY+KHCEcSqpUVzcqjaBJgblXcxZ9azErUSAmFxU55bd09ywTi0adpZbCKzjEbGjQgigFm
qw8ZfO7GA91oiJpuzVFvEPYIGQ3al5W2SqAlu0vgrwTlhu0HgE5BTwV9g4D3gKfru3Zsvm7FMiL2
xFMEOCaVF07hoiGDmkgoJA23xDU47Gu7KMiMipv9ikDTrTtSaIyaFLu/XhfgLIUJY5sGBBe9ObGN
4/KOwv8mp8c0qi+gwKp2XnokDyG2wx0XkN04uz1coEJAmMxpA6CsME+pBSQISiN9GzLbRerPaZ/w
eig1jK4wsnwa9r8nsJOexd7IuwqRCeuvgk22MG1mTZq1qnQCJTaYySMtQhOuPQ+g5TbWVPoP9rE7
KOkHwnKy5fv/47K1yG6C6H1VBvQMcAfBe8P7a0hoY+a/ls9brvrQ08bsqqxR/k7OegUPdWOWaJdW
x/m4UxME6UFlNyDrUERosFowVna3zO+cGRJ7MgHXSFz8CE6o8xTkQQsCrRlsIOoeKJbb49Rer25e
OOebfvwcTwHDlvQAwFiY/YWUtDRg7s8ldrIez0lOIGawXEknf1mDi3tnZiNXNhVUsoRkCboS25oy
vVMzb7mKWBQAsc2sSJwajN2KljxRuEAfdYkYIZ88H9cETYdwdEEOXbD/A/pkj/t4VuzPdRXBua7L
i7Od7ALApZ+/cqUEWTfU8vYxICoVg/O1H23K3/RfzDcaDEQObmDcYu2Nd+re9H4vfRRu3E9ESkRJ
Fx6qxSZAdlKtEH5tVcPFRGEeWTP2cZL3SlGL7rFuuMHUv0oeAKTS62/lM4pU/+bVQvJnorzUG/XN
wEUfRWCHdUHiAV9U3vL+TisNV07zyJRD/09CmMpjc0sO9uTvWat1MhsyUAMak+uSnisrEJ0dqlFt
T0y5qOvFTfQWUhURDT93FokkU68AKZPI3/t92VUdS9crk6aSaX3er6p7lxysB/i0BDu5arzEukq9
7hVZmE7w0dyigPwMoBcTlkIKs+VVeU9sa/1PkhGAp6m1K1kPTQb19Hl0jzVsh6HZibX+YgMGNGM0
TPdMl+pZim3NJaWsD3h9aPbJQXRiN0iIndBbR9j5O1jgRx2zZa80oEkBh7OypWErGkZBpKeLNFNT
+WjTVLVA+00bUi0UZKKueOh0j6+QgDz/dE97JBup/fA6QW6Z57YUcSeuwfaXOPcji1CAGxzObTB/
sfhe5QLHfDqSuJD/Up7fwOncFAQ0gWXtWGIjInPPY1umoRDK1IemOYtmBNLFIDk5LgwWRhjL9926
SzU4MNZ/qMLcl6oYDR/F1Bdf0au+lbj01UDNbjJtalz9IfuzMJbY1+VWjoNE5vVoKIKAhGVo4MTs
FkDWz4dAodYhWojICG9SB5Kw9OMVGlnY9sdQkJdXs/RXPfYXHdWhSNyr9MrmoVcqyvu+alQZooVa
ZxDzqvOHyQA9VcB65H9g8UocHsC645Xh8WuR8pnSiwmLZ3XyNhXFA3dojPNHSywRIBjI5i+Y+yHj
A5JPtzK3gtbwvmfWqIybFnlDe7OWLbTqztJX7fDVRrqIUL/PpnfGkyBCcYM6NEBBXieln++t+c/W
fdO5p75ghciuhiR8BA83sb6RQk/4owyDU1jXlXDeUBfjNu3J317cQMMdkcR8+gvAQF992LiJtrZ8
lLJf+upPKjFpujrrxIOS3osbY5Tao9p28WMzvhv4SM+7/kxyfKN3nzrEZCRQcyPYg3AN0La1MhIq
0aetS08/o9GvyfUamMxGybcmTVuiCZ2aejZVfGB7wqk8aT8xBO9+wI4W8+mp7UkFOT9Kyd8JKoWX
jBOUJpluHp/08ZUhbBDLK7WNX9ItaQblmMBvuAHCm/igxqdjnG6RGhx/Ghf4uwgOJzXmgkcV6Zvk
oR6iWywgFz+aI7A6jiwhUM9MgGIVeD/W+mfWpRw0GmIOvX8LbkZ+hBNgP1FRjKS+du5CB3F6yM8W
d1QG5PR8X1+v74T9bmHdNrtasuGq89uCARH+tmtfGAw4sXmv9YtL+hCIVWEsXK8NI6Jqnn+qJNYX
QNZROXHicP6pUep/YI9REBfTj+x8xAYMBe1qC33/jFQMbJq5VOb6fdJ6s7EcTTyR7TV9mbFT8G03
NQ9MUxtuZ1q4J+RFNTEe72GoYjuG9XaYqAxa+fR9+STVBqTJqgAQ8R+EkBilMjZ52cUSi4YRaWJY
zUbxRXcl7B7ubroTsJ+3DgmgSn7vtOiSRppZ1lzgJ9+qFpSrH1h6RbZNrE9Bih9TmDCxmnYF58aY
wbU9MPF+Cdsqe2BfvAfOvXlu5WeFbeRGF92iblW7ID9o4ZeITg5xoldlPiQfuqb77Wk84TpkVTh2
d3Ht8AFMl2QmkHWVa+fvIOQO4wmkRWJgxCf6cVsy58SDabsWKkBo/YQ59ZconmS7NmaI+e284fC4
o50zhgcudEoQMrnM+rq0B21dFjfIGbTgARqmTUWOUbUM8huSIdBAfND+GSkghf9bC6U6OmMlZEGb
TdGEebEqDT7tI7cVn2wpSA0Hfu8ovGOoK4gUbedFUXjckYXyVYoh2RJN7qk9LlOJFH+kQYi0f77b
9u17BtsozVoZ7uwcCD5Zg+ErR5nz3+xUyIBnDVal32axziPCuZ9SrNoPTTQ3//ouodP36GrJfuEC
mlBDY8wIGKp66WWs67diMzTcpXrwU7ysDqUkib2fWkhmO4jAJTWVxsJMrnaxwxCzvHYFatLdqL0D
XKE9Ib09k9eftfnNK5PIricoZhmQ6x/dQeKLK2npqWDEBACnoErDM7MDOSkCU2ZoxKRZ22PHHOxX
t1O4MlkrMdkFmG7IVt/zZxX9rg5SbZwKYBdIYOeL3MLtPKuVO8ej+jkXNs3623rHQRJtZYWS37eg
DY3jWhmQQgzlETkCpjF4bqgN0ZJwn04l2V/pAFni2qjMIoelNHYml74mmEXzhIW3/D1SZjHa3r0z
ztOM4fvaroDNtLwsx/DOUfoYA3kpx0TBaiZQoOiiW8uV00PwTDufRUs1bkfchn4NCKMT/03VSNdv
r1H3u96MlZ/otSzWWy+eo6BozCixz6lgZJjEM6WabyT74bRTaZ7KNWXEf6rMbHJCmgcWX1TvFXu3
Gpd5Gz/2iW9YIHo8586Oy254e+wdUpi0oNKuJ0MxblHXxyd0gL8HwZGk/8WWMyTVMk2D62o5R7m5
tnagiseiIsyOX8HRHM+nqUs1A4IixqLuQI0woV9zFQLttZkS/WHfqHsalxXxgCyGgejzfKVv/AM5
4/DG/amxa+lsTVRrolCLyqlUXhjllZftVANac78IRuqSUDsHVMs1DM1xbOFYIkv7cmlakcuPT+iu
iwyT4p1RaDbxjja7myiJhyhQaDkMbkD4wh0rOnw7m+eNGDHy88rg87Uf7w2FBhlGX/wWIfYuWCc5
tYrekpRnTgqTtaW7S6nBP1hGR/o/cGReaRhZps7l1ifjZHHD42pAHOVkGTpfRr9jcKcVYknCjGMX
UucCifq5lMlEQZRpId20UFOUGMGXtJr1dYVkHGAdKA9H/lHGswIieEmZrMcmxIk8pHHtxYnx5hQi
MajdK+ifsKkGdEpPOtSmPsVPAixqPm5Lv0+xwZr15iSgMTP/X5wURspBDiYnrxLXIIRo2Nl8ozap
rFr1irK5fSi23L7WqcEqan5AIDphaUWibBwk6pUGvTwL42EnfEDKzwTskGbkdr3EWxxNcTGZEERG
SsEHcoyLiQsmQJxN6FMGqQmfareZZTG5fKoBZ16D2kTQ3WDOm1oTuQ0HSu1qdrTIOFkMH+jMgvEW
YlHEZkzO2hTYv4kBzptKHnWvqN18KvlWe3t2FdUo4p2vLGb3hjnKD2T2bsPNJAjFWCA0GK/ADTsb
mEva7u7rG9rYiYbd8/29qYR2DZCYM/HL5D+o0OD9O0lWbaN7IRN639hO8Lgis6ZWUjIMDYMCK/oD
3oTbqIyvXFRckozTFkBS392VwbRwO68GZ4YM7U4ffo0acWanVxGVIy6DU1mJJFrSDJbr1FF+v81F
Ch86frLieZVl1qYv65mKayeuHhvlTrgTH8MarVJFUcIWdRocaQ1rPC7amC7287f/PT1ZFph9YgeI
kaj2nyIGYrNHCXIdxf30apmsTJeaiXCyGsk3OSLfXwai9k1pKmFLa5tuFjkq8BHT8kMdaE1ihbqT
v5v8hAPtuljQ6OWG3MtVHYyUAci1WPwsRnDD/jCu6BlcnVjeiI4CrbZ+66b6ixOB7VfHDpS5UvXf
5eTVVi6dz7DFFCJP5EyF1JoKFuGyIAXq0oOz9LA4ReaX7nui5tZjQhRE3FHBfhqe9Y6G2moKaeyc
yWDkpfnqeWRhf+AI0oTmKjYT0+GkkfJ5gZA6nP6IrEP99Q2C8f0tVRntuL2Q2beMHFkCc2u+rLdC
hiJ9NsaAhJIcP4hQ3e+yFT0mTa7uvCL0uHWj2ygJxvTl4dpp70ojmM/L5hMy7TXCHeHWN6l8u3sN
Bhs99/6TXxyZH6EhIsaO3XhFx7/wR0SuCit1pPU9QfyTfjotl1aOwcns3+LgInvIZFgcNlOwmFTv
EBTbpeq6uA9Ian+axUIzYbvNzBN/MFkwXbIlfAfu8NtSRDVkvsT6MNmefDO9mcolDI7EUXtX6cbT
cGoeR/M/kY0oq0rEhtKcUPvQ5N3JmhfqX4VoBxyKp8118KATby8mrxO6h42wYNcBHmQAwjgIRrr/
oSmMRjheHjqm2pXF3N+xxOeetl82CJCc3NmxF7B/UpRJTKd3lhRTIaOqo4t3ukhzdIOyFdL6D7KN
Sa6KSnCWh0sNDcSakKjKbMwyUmxRRcF9PPqOk1kNH6LcL109J7F6JggC3LyUw1FnhaOiD2b9rsIP
pcOSESC5b6vTGo/55V8cWkobVwCC4QTwVTqtG56O+uFgHrnaytA1iCipNp9hilEjEtirPeUiISmH
u32rHoME0NMoqjlXLeolB5UN9pzfg6nzgifsKrwlfO3V2SPc21rgiQpaMY6ao2rjloGxzGawlyAA
QQ9C0KPM0Cju1bjrKvTvCLaqavlmEFjhbdQqqir876O/wPP7ylPiussRyPUENLaBGdQDPHtU+GbY
QYU6+LrvQQAj+SPhzQBPn9DYeK8wj2O036tdHOOa7wWPZyVFOZ0y65vP/z8Vk9a/WiJu2oAJNPb5
EFDtP844BvQigmAIizpjQLRqmLSZOUuLGbIBfSzKW5vhdqgXxidhAZw1OXy/benArb4DYbpUQ2j8
0u4lsAYaCGSCxpcN7E7NNR4ayv2M3L07zAOZT2qLxKxB+eLSkXmCqjwrQb2rmGHG+s7QF0SDuz46
+hqsdoZeDuWMfEfDwt7yPpNN2GZMiUmc3UEuLKK0StIAB0nNqERDVkzPSyvsPARU6slZhTJUnAhl
DSLxPPlRtXg5JCuQhp3K5ZlXZPUQQbeoQO5GPJQ4ZODuuRyPydJbSeHnpEenyOTmL/ZlscmZeV49
YBR6EM6LireHYaB8htKBscAPO486/+8BGPzXg9MEAenq7SGshKieBIoVsXH7vkLvtrltcbNoxTaV
jt8uKSGsCJMM9DYlaSqxaL0TvSjP2oxMGRMYD/q/85D4GN0t2h3lrnPVGbEDogQRe86hir+0BuBS
Tqyth20d8LlH313HoQmLejSBevFAoSR1LJmDYLQraT0EScw0eDwckCf05/ZSQmGhc10JRvJ+XagY
R5mGvYNVn9/G7WgloUxmnh1khQABQpW+0wCLYU1WS7pPpL2x3FLffWZWCcJ84FQrPT8ruy3E6HIz
NfB7fzU6DQwHEYQ7PwxHmLCGro8VpC3ivTdEenSTevpqlICRmAcw0Oodokb9poxAakq/BQKtAvFM
6fGdTUF1wWqiVxjMbUMjsLTWFKswuCF9C/rJ9fHqqCkwWEKgYvL0zXdfV2ij9dqDtgSiY9166Xkf
UBWv1e9nSaGIodKiVJ0FgxrBbLpzeBSFwv8LJmS9x2N4F/5yzzSZe8M4ZfTvTt2gpBNXydsCtWs+
+Cg333hWYZTvf1QM8fwHFkrjNkqlbNsiOYHi15/yMwIPfhNUopOh63vgHBQNkD7yjguYhtbfoiZ+
w8PeL+xWp0jjW+m2ra5GUYONfaBn+mLZmea/llWSJio32TKmsUWctYRLmwcH9cvJBUgv/n9/aecT
AScxj1X/jYMJySwW0eyhMtST+9e+27PHaQtG9oDwmvMjGMnMgbxDt3UQcH3BOAXr/V6Dct21s2hM
PSbBgXBvho4V0dRa3Pc2JiuYH6HWz95FnSV0YihjSY+CrV7xsYv0uVjmw1lTo+KrNLIRbKi195am
9T5OHGqZkTT2uF9sXOKJ7VoCnkTbSRHZRvQBKw35x5Ml+huXgrwaxpjMQRCLjhAzROBa7xHUqBRM
pErn361hIfyiwfp2LLwHXbVmGzbJjwUl3mnLS9qSA1C/xmQpZ0OGref35Ekf1f4f1UMajbfhCQe+
OIteMb5Qgzh2u2FuCpwC1caD6aFPlD2Viz4gP/jiJUcXnfa2GN1Vsz3l7qX1NzQC89ARELHO16/3
So74tjRddV4CN8VG3DT3pCrbBL85UFsV08uhuvVEy3MMjQ3jWXm5sWNSLYczYTqUCT3Ua2r/aKg+
ZiKZ/RTfOKTKcWIEjLHXWQ4waKZUltYaXtdE7O93nSOb7PonR56Ja8DvIYo1IKKpXdfrBa2/58+S
Mg73ihqqoeWww/+t4+ahDPzAwEARnVf/1kuTY7yOZJIOYhvwD/xTpVEEvI8eMKvga/BmuEk1Xhd4
oy1rbyhZwqMo4A1ofqsle+oFWn8N0+jt4DVcZ0sGq9eZO7wTjbm0fygXzmecLUGFAn8BnDhNxLRB
tBF2V9ntXs/u6e/L7FvJu2G8dQMET2yrCgiZbTnv5OOpl5sM7qdUPyqv3lR5BRw98OT5o1jfZc0s
iACxJvb31hCqMbq3o3MBR18ZA2XwCcx/TboYnULMoMDATVRKc75Ukqajk5FAyoV4weOm/54B53aR
ZYM01rjIC6I64e5TkUojTheLeDQ7sBhNT5uduoa58rA5ou3Nj2EtjwIz5yIARP5WKc2V9v7nW29F
SUy7D8R/HW7lQb8ggCSrowcmcci9rwOfHS+T7aya+Q+pZLlzn9hhCyxOKPZl+Bep86UAj1cUaF0e
EoD5a84LZnTgcQRMLdVuTB44fQvKSSK5kGtHM17mtE99rrK3hh8TpWIwsHdbzuNZwGfwZ6Amh6Ci
OoMu6QoHs5pPqbgeq8Yd9QITrItCeIlGHTRMN6EbXeObwvlOdeqD+Fa67abRWx7uZ/sXMb8uPJIs
SYnM13JKsaakD2D3IUth1UpeQKSHRJbBI5/qnfrlXGQVqt/IQSYN5s9AVrq59EWGpYM9xV8FYrG5
DzSAemq9jGWkvz6hc6Q2e9A3vFGeW2ZCb+9kZCMPn2ijhOUcmJcGCn8VGafRrqNpv/xXsFGEpSig
NIqGd0SOkmg8eS+mxRNDLidE3GdAG1d3AULi3X8AV6tCIfNv27OXFWSincvgAM6PtcjLR13UzC90
cqIcY4zVV4FbyJll0EepOjsGwL6AWlogZBaiOjfZZl7eRAxk16zTTwHRlJc4BZdgZXnBpoZGx/TB
yTt+QzC+klu9/DxCu/3vbpZ1v+9qLAAQVE/P96P4pTkJ9ASbdnKg1dgsn3pDvbZPcYiA9kMnirEN
EDRmJpoZgqnt7AdY81kqlZu7mUltaBjJPoDc3wnnlfvBfV87wrFZwL4fGhrAU26tPp8N67qm2byG
TD/0f2uyIe2fNpZqZtNn1ZirZvbXZsFQdIYG0d1eacBWyaVPzjerZONg9qw7rZIG4Js1N+LlB+Z5
t5nQshtfgFxtQqHTmL9HI3Jt0JYswSNfnpHpocZ8LxbWeHCwwXQ5M19r6bX10AlsUCYy8CCchTX4
Wl6MWbdEV33Prri4hub5wjNJ08f1w+CBsevak9c8SIEtFcuHD2BAhz4oEp9DCLWaxy++h5yq+bs5
/eGTndXeE5+YySwjeyD3dJBtK2H2DuwmxMMNzYSvDR37kAHSkGh29KiICTrzH/wqnS91bhYSg01w
l0I7CZa1QACHeu4YhwkkUEwsMyffeCq6sBmNuq0TouWCiZvPVqLGpAaZ95E0qrd12vl+uF5CzJr6
dnVGMPUabhJmSlzapHu9wwG9os765yl5eFLA/J1SECBfCeGn93VO0901vVoPJ71jvopJfdg56zC3
mPzKXofFIdPP+RwjzQ6UZNvvYAL1c0j96gQkzSxUcSrq9T5nAsdwoRud7SYjQuO/wc5NhFlpy+ig
RJQCqdM8/c5GyvD1bDdHcyWAboT3bGw9fKj25JVnYCVqgvIRg9haRbQljS7J+qVFRJ5l4fID5eJ8
p2zbiloi/HBDKGjP3k/05J0ms5bv8MgC9yq7uVv+STaParXXCFAEdSZ4hY2K9zn9BJ0Ut/11kMvj
kLc9zFj3xiAxzRCsce4/ZSKgPGojCFp4N7xnXLM9UjPOwKqvvgE8s4kbziv6RYUUavGWr1Ha5zA9
l4d9OxYbGF2VGQu5ryfsff58OhZLEt4gdMFueYO6eVQYLcivNi2uenvwOPc+2V0UTIr4vzvqmmJR
4BBWTHOAj90fFXMojJc+x1Z2A0qeEDkorXz6HOlJWKs2u4DPRjW96rvpFesCKB3a6pZlL+SQcKtl
eApYKMQbcNDMUz3GrS5fMlDWyGpzoT1ym2wzHxFOX3+K/CKIlXSGxVHdb38x8PLx0zh3uxmqgeDZ
NtNYVSH2diRctoOPpL+4FMLs+eijUdfRdl5oVYjJdi52RynV3ZiZNpQF/N5h4cjmzYGrbkhSJbw9
Euu2hgVkPMSh1YUF7TaxrRsk7uJYxxJvPTcbPhS66n2zpiCo7Z3mB86Bwtx6TSf9VFkDAs2s2/9+
FV6sjxp/+/aozBVzga49BrEaTOh2WikVgnM8NE6FFzSSICZrjgVN58sYdhh2LdzkKPCnPat2Go7c
f9LUUEj85gbnQDJr/0HqeL3+sna74GacbjXYtMQMTvi6J96h5sj5H35jCThk3nSn4lB1bCcT1cjG
+LDz6OJng66UB910TBM6TzTsm02+k5/K/3+2ZUT5Y7BAVfwnEp6X+WhSr57JnCAxr6l8HS0M6gx3
QnZHmpL5/t9jpLrZs757e4c8VMuhi6aWZkTr8heg+deZ50TLQO0TV8yBzuek3X1H6xzMBqc7U7ZR
1Q09qdZuC5BQMo0XZIDonCtX3j3+8MyY6hPAybrhtNRCHktVyhUtHrFmZA8Z2WGW7aKUo505yXQ8
8j/8PyiTKqaDslm0NugoFzFPGfTbYZt3fvHKl3qPtS3I7VRBmnutM5IZn7OB+mr1RixYImVpIQCO
cm0rmKQCrOzB5AuTacWElTKmtysbZryHgQy9MNGNpKjil60blhI89/oIHHkPzSTUyYjCJh3wYV1W
kOIA5iYFmFy0CEFB4B5wVGVlNK6dIxUXK7J27oYSjqQkx921B8X++zOOVgDyTUe546ABtKDy7dJo
nEc4hetFb1TwNgFn6Xu++VI+Vj1lLnHPkjdZ8O+tfw4xib+O7636emYYReXjJdapnldWq3iOs07H
S72jlv5Wn94JjV9TqLCi5zroJeCfnu0xj/Yl+yUg6wpziVF026ULV9IXJIBIcsOaXBuOHJdyc7lR
DnTv/Rz+8M8Z2g5COqji06Qm8bf3qv7KthrhYMAbiz/NwZTpOKbCOIDWwGjuk2SFb49mT4DRIoyy
/dayJ/rdz4aW6UsY1O+G624+aj+d7CuOkR9v9L5+EgV2RKDk1A+NQ0umYSZoSok8gc13/qaUiuMe
h4BbtxUXI/SiKZ8s7mhqUH5+HYVmfOJlrpdqgTt//q2G9IhkE1vzYrrcP8A3l9hHHayNM74SBr9U
yzc4Sq344yZn4ViTFzt21STqK8nRBxcF8dTiiYRJzJsfTkWbnQ/uF7cJ2hfBJ5/EvgaDVM9rPDPE
97Nqg7RZV/4dj4DG9BrxvnVH2qXqbfHBf8Ic5yNU4Up9dPWqUWHEYJi6C2hQ56Qk1NYwmYbxSiVK
iEez0feWrj7r633kh2l3UhofVxGBZyNIpN/0TRPXhTWewGgah947egxWGuBddvn7byv+yMLczuRL
VlE9o4PWowXCqVv/DBRX81nQRAfPSwCdh+ndBb9/7wBRhPc3zkT9G4T63ztyEsQFojqrG6Ah7hP6
iipPCKDiPx/ckcgzy1BNvyEt7Xvlv7OafC4HqyL6X3HXFdriFRrzml6cfa0yhHPaseF5nU0MU7ch
kOxFK00D7H8F+qWQnwjFjY7EKCioVROArEIm59ZUde2QAaulfkt9Wi82oWnT2xzXIiN5xU7wI+kC
X//4UHL4DhyYGOfvsRiyAWhSwO1k29VvFXrW4tKHGY9CzAbOjsiAtnplquDNyqES9Rg00FwjwTva
/VMErxtZUbDejOmyOQH8pHl7gsdTtb0glnnW6Nbr+gBoBb4+q/n6dTT9djVSMhxwWcFr9/yz2BBT
1459rZ/rndT2vmURfKc/KmTV5aBTJf5iNHvaHQ/TcuKaPl1wXcHfelSDomIgpfGiCK0IhzAmPB0m
9qC6YVxrGXby6O9gqSKNpxk/kbwH/qsXN7qAGzlf1GknxlstQuSOqB2TfepcpSLGz3R/l3gCCSRK
CimZ8U7f3pU0ovvXUeYkCQR7IPlhbvRjHgKc797paMYpq02s0XpCvQZpr9uT7pjiZevj8gFiEhcb
Q+Vaimzi9kxLlgyp5DLawETvjHTkomcYXvf9a8hukCnawR5FOcoPutl7rTFVE6naIsEpx/cQmQxG
wRKBhw5vPVUBtN+Zb8iyhX76WN40MlUpDtJJJsWuNz6T8MzTclqktsBiSbiSrJgDREVbwkcCZpOF
AiGjFrIGY3T8ILLDX49c5UXeBoQiUDpBHg75qdYRacFdRJP/pNSWsT7O0/qxyuyc4WKibukMq2Eq
o/mGhFgmT8VYPfvgaro4zhGDIY59J7YhyzWFnLlcDRfEtfdM1TTuO54O/pUE9KCz/nUe7+oVKFEp
FrYLDWBXg/2X9V+6t6kCEj9ta3+EtUZXiLXdwybQBitCbr+SfbUieFJjx4seoGl8C7CJQ/1VDcI0
WBwrc7qMkGNMv5DWqdWUNZxtrn9yju4NYPa7X0LSeqAlNT0QWdB/ajGc4iis0vOkj2TDhy1oCVGJ
iykEBOoxd+B4Ue34HgRUW1RBS7VA545Y2NCKXJCMHsdj6zIx863Q4EZz8NaHuPu5OXylZRQyqQXV
N2Ly146YTywZ4b3Inz4kaKAX2It2VIC7Gkghi904ghCRXCbgn87rxNuTBtHPj5Y6FmQJ1cP+RA5R
LyJ4UsptwcKWcy/w7rHZhEa8QzOKNNNq8XBpsJNHrtrihrVU6vvNILw46NTfxbF9YdXtUZgheLgN
ZCRqUHd4w7oZTG5P1j1y+e2idkrJKOp01a7L85U8+NEA+1IYRk+QqgQFS7r55Xiku7HY3z9lULAa
G4wFD7wVjQUaIpGs5GTAWqZu5Rt1gyZo9PePGpwLef+10ZOJ26wQ7b+7Olsn5CsLyE/5SDe9X3og
eMva8hjKJID7FA1RJUViZ7y/Cu7eXpIvvePw02Uf18A6xLPAFRTx2LCjIPQMo28K8mH8CgiCLWkQ
knzzWPVxKoCb7ZguvQILAgyXAXfL5CDO7tRUH8IkPyk8kifyixvE76Lp761l4Vd6X45Q4fmF8euj
xQeIyDyty6Kk17l+Z14L63k7x0A/Dg+3MOazSPekhqMsDmzrULHe1jqqfEXE1S9qiT3T9jgTyfSe
DBm6Z2PZzYs6J/24E425yuAzN9P1zvwSrjHgINroA010Nq5E+bDBiFSHs2HYgGMtHfsa/KaB81RZ
0xQTvBZYPqqda6MVRvwQrOMTYnl5qv+b7K2faXstSWXOSJCB1v05LDHPFSBOyigSUHGilUX0zdL0
pJqmqniyFC8Avdp3ljU8cSlS/2h/rimaGAX3Nh8EeKIMkAcq+s3VQ5xJnICY/oTBYzfgKrI79p5Y
157nlV5VlYFbRsh5Z9YmcFO9+mi1ugY6ihT0uhKSCruxUtmiaIc3RYwx+F5m9mMTqeaN4zAxAEb2
vmSrcI6jd0bXDv50YcNoLFn/ZnSgG5rf3Z1zEguM49/WUrIg8DbFZ7qCW4p97fhD74RvcfbSY9cZ
9YhrgkXA7pH/vTe4sdyMUpL4C6eDvYmQrlpWFPOhV1RC8sLzXRKpkh9PnFnVNHrlvjZoAzvEYXgq
5EvQzGKOEBlA58FwQ3rTi8A6eiTezX9SEN935vW2edh6HAC8+q79JOtKqMPKahH/Tj0JYnImEaXw
HPf4x4S8xO8kBqGo3dLOJSIEy5sTNmcryQoVH0H6I4fyUaCMXARRJ1Vm2in+z9oCWRSH60uoLmon
YHBNaD+OeJLqWIufG2gLnnJWTCJ4JpMxIlAyXY+ne9XLZyA6c1eclfFDSzUwMaISzIR2C27PRY6J
UPf4SKcqvF2sH8DnLIRg1IcyfMDfjsgE6ozVCymKZPRVLxo0W5DG/dHRTQoWsfwPbz53Vxtiwiyw
rKC8tVLGBCDi5oZUJocXqO4JzZP8tQRFgSYl4S5u+CHvSROemCwEwx8MiOu81dpa5P4GVSrvwpQZ
0nt/Cxpu/IRq9LLW7bxJ3lRNbpWGCtSjsJcvX/sUjI5NQvo1368KAnt4ODTDHhiDny3epfy/GPYc
D8gOz3Tig0t+ePqCHcs7osg4NSk0rq8sJsoJAgj1bGHHVl1//IBY0u2hmOjQsSbEMAcWJTienpLT
OAoQ4lp1SJxEFGoYgyFdCknC6QC028Ja7tdbyAIJoAWJ3uV8gJtDNsM5dfMbGDQdHrMeLavkfjNF
UFvJgyHigHe3qCZMnU3PiV0bCf69Z4oAU4A80YmekaRMlyMcmm6wKIr81dDx8Q1t3PC/QTOCdoJq
mSLVIo1zPOrcjiWn4B110cgK5Lwj2RTogkqV8STM9S6Orxwfit43tSjWrqEfJEbzRmzW29qdLvXU
75aCMWqjIkmEsBKWNAkDTTrRz7mNkPXReZDum74F91TxvDEbrX0/lO7coeYMuFN/9J3Y8WUxdMMm
VFb6auSCaY4iwcDhHg59URM1TmDlmVuIzyZShQ4xC7UsE3dwBxewxyfvsjGvxeqL58gqTHzqJ67y
RwEzJh8eo3s4c8PZVfufHMBzUU24C3oNXpkVp0i+eCpid7IWT9xxBZfC67/ntdHaSCcKYKSaWAse
P/p2mB+ZUQbLNX0GiVBsJuuoEDhSYGm6uoPKWHCo8J9KOoluwfJRmUqM5kC4bqIuM0+B36CgizHZ
9l4oFcYjip5p4oZ0OmkGIDwu3VzjiIe7xNYT1mGv1YAeSgYPTADfSVKZtcobJ6gKS66yVebPdp4v
czHRTr4zlVWgUmA577s8ifW5/VuhFWNXc+woqY0yZKn+RH42LPz1K3eoSWXlEV3uuu7iOfv5b7St
nsNc/aINiFudwo4hJBsuTYjWZUr+oJcPezSgIDRlKbJ39sTFExpSWpdTre20tMD2mLP606cWXVJ2
gEHy45nlnS/f3WjBDTp44BT6W5+e7MuzKdd0wzXgs4YIxuOnC1zLdMyPa6lfS3iRouhDnv0kKM3E
FTNVsUYcqekymJj6XozWlVLW2aol4ihg+DDX8XIpA7B/UD0Zat5J5cLVDVm/PSaloytP/hloO0k5
9E9MUaZi2AyExUFk8zbpqMzo+hUlp9GcxstOcxw8+a8XlyRlujUmsvMf6SGFajj73DDG9JUlfGQ9
XR+wh5pvaSVURN/8K0gru+cExXrnuchJT8T7hbyw+cPyp7WPbABX7YpmwOTgtp38Ty4WH4s6uDEC
7oNuI4rx3LhF4dsfTdtfNnxeIfLzgNsvLE+YtfuDuCrqMSE4S2fOK/6G1Bk/4knoWMUnSN2d7zt4
1hfwTpe7L+UplGYF63UD2TqoF8SC+KXIbHmjGa4s68ciUQAZ6h2btAyTfVoh7sinS06/iSjhkQnc
2Jf5C1wWsuAYte79XMWqyqOsdXk+z3sGOV+EwIb3X3zTEb+loo6qQQ+MKXgb3jJOrI6Ws3z130zF
1YtRTatHzq3YhBZ9ePmGbzfAK49lsrCADE3tOSVIEWrDACzqlAO+Ogc40xbmhnm/PpXhTQtigBuC
CIAPFJzvLoCZONJFB2yHqw+F5vhXSEJVCLdt2+1CqRgB6yCFj0Tx/iQbyVFquk4rbpg+XTcQyn5E
mthlMvQ4L7fmo6AZEaSSyDS4vdgNTenjGdDcB0xYys30I9moeWvr1ucsxfL/CUZn133xF2iH6NRt
NVHgYyGk6HA3saPJfdvg+KFqM4e48xaDpQqH0emwALD7vPN13gY1ohuu/PCc0zbLtmQnInX6sExG
ObHHN/5Jz3zeoGgq3Gk1hucxxHiVtz77IkFyxOhrMKz2h16ohBNFCGNVJnmwdRW8/mbkVCXccHrd
1t/KXFYHL40YFo4hD3g4oCQ71iIkgLA2EHPZRxQK4KLB32GFPxzWJ2742g6I6oBAxjNXw6jbJrXv
ISt6piBnR9yQRvT2M4ieMdI7944yUiCfJq6EL7TvfFrXyUfu+7afdq/g07RmkRpVOHGFoRqp0+Mh
9F/ZurAVzCUy93oZOnO8fRdAZ6WjKHGtcb5GMBrPhrUfRSgmFBZ7vWw1cHNrDhRIB2CRnjd+GYrS
sOIEnjVK5J0MFNaA4hALIeaSMxcA46Tj/WJajpJqCiYSD752ZzTQdZF+leBLtCHQB2vpr4+FgdVT
g8W4loigQGmXlvuUEiNuEYELYauS4nI4mIgZ9qWxURCfwY8bmmDJPRVjJqfXHLtYwfSVcQZEta1f
bl82U9MlDI0kQhOH1xf2JK8K0cxvQeqDFhz5EtharhhU0Dpgx2LwpSMNpWhHZa2fJTohYxmieSPO
Mr2CcjsfTRdhJui3s4g1MIb2KImpOmGMWAwfvAU0ebb44dJ9slvlIyiA1/Qin9sfgetOk6hyFkdQ
PaEM2As7dICowxkNYce2E+C6D4x1UIT3AZENxg98TlCcqcGjd7W57BPbYEAzLyL1E8n1R38TFdGq
dgOmxIDoudRU+2jphnupbNGR92nQvn1PqjKT2sI033HXBpzFFpmhu8+ptGzLaUKhXu4d/GDdCAVF
LLGWXCUvAvpXLMP4bDEm3Wd2abnQAaGdAEkKcmaeTXnpd/B0XF27HZuFjPLxR55Xje7rZmMIEM5l
kaz5GGn7+LRpr6+1n2NQ7nYR/YggkUftAWVoq5xabzj701LgGQYQx1hia0Oz/gZJR3dnFzmJB3TR
CKT3gkFqe3tDYDdSyy/gTjXdD063aUieXDSXfAryynxLa7atkr/FF85ULWnp0aLl55Z4CnjuNHB+
YwhIpON/4ABQm9tpb6ptq8iUgw+4YEaA0c9ZA6iDJXqEw26ODu2psTQNUxDP9tcwT1OfiCeqzA96
2vR27FloaT9enoUWMZ+7O/kS1ProKnJhqWfQOAH9d2LvkOgfT/Of/EETv16jWFt1h3wxxjHiSPNX
2G0fwtD+zHHunjkAa8Tm5S4IteQpbv7zjgezIRSe+22fyy+IbtBqD0H3apHnZiZDxdXY+rEcsG2x
oP2vAcuPjgg6HvJe0XBZ8buLjx3XuCniPFFerfruTRrN5LZQK+6u5Cjs4rTg9taBfNdPOZRgSSGx
8Yok0+1PzFSuql8yby4h1xGcOVA+pQQNK1lQblKqmNcetu9wf75hX9Yb9U/TOTUt0djQyHMwExcQ
1RdhYySR7onZ8eoOzRwbrMZhypOsmqrQfZ9SE8CjP0t/1DsmPvYmETIEqbK/SzCS8nR+UzAGqgsU
nk+BW3RcRwTkYf1u8AZzsrMQVZpizAz5tSTV81xVb6yNrPBzDU5fCVsOTw1F4S/h2gY3PdIye7Fl
xu3XaiLUqNizMD5IirqcBZkN3W2+PC6HLgCpsjHyLUePO3/FqEgonjA1uPOr+XgHyYZM2h8GyBzc
0SC47fAJ7SpGP/0TOZFxqyTP8RFa6Or1jlI6Ohbc5lgta4V3fMcG4KohRqpTgCBl6IHC6b6oz8jA
eNffzmxpUcu/9Ep7SezMPf3i82D1rpsvKmzI/R91FhR0KpVvWgz/SBSGSGGrlRatmGRu+me0dWH3
AUijt3sQ77c60LLFoIJeSGb6uj3APEs346dT8QrjYo5R4qkNXkfVu95l8yG8U9W+KI3/EEno+Nox
Oa+1Yb2IlAMtvzU2N8g782ZO1AzvB6wb5/rMtylS2Vy8MeiCADv3t571PPCCpQ2aPKFenggKvMoJ
FT88flJeW/g1CYxuo74wHHxgdxg6UDrUKUIW683BS052K048EpQsSt9D82I5zASxIoLDwx8c90mH
0+FGVvYuZt6B7bpEY9tRRPQsDg1Hlglf7tevDf8IbLC2MbJ9kQVJLr3gaxsuLWMi6hX1eVFz3nSP
Jps65GYy+PzqUCZuFwyjzzOATf5+ocMrymQIXJuQaFLBH3DCtjwtNkXDk/FKX/dPxRjl/gh8UidF
nKgujlNz8U8qjF9Vm6znalogiryfTIIjFeEfrXrgKdnftPEzLGBBH7Ymu83dpnMwGmrkj9Nta9G2
RsOPQhbloxMdwqycmuZtc2LCDsSau7l18In5HrYk3kxh4hSrJxQc/J0DefdVgMXEeKK4ufYm9Ef4
eSBCVgEbHd49LiFU1QunggUUvtgttMNclMNFlKhH8nLogYav9zTNRYSZ3nJC5IPOZhvb+Xx3io0j
teK4i5BMBA6+htep40FEDiv4AoQvQb5g9cqnuEYM0hyd9AM6yF7a6/4u30LeH6TwE1YBxbWkQceq
qhRPs7ZYpSHJrghMNQtlF6ExsKl3pkcWex3Pi8IDeXoVBktj5XlQT7Cb15wM6oS4UEtuXP2OJ6mI
bJyfbyAzZStoSyHRF+CS8We5ea6cGsZ63UGiKWlBIKJ8MoOcLFHdaPSbV3JqJRvXv2HTpQOQshLa
GksRtMb8MrxPUbJkAG255PJ/zl11Z9ECfCtugn4XXW1+RcD0+IVmwed6eEJRiRGRW/lNBE1myvhW
33s/OolZPov9B58Wyc22flq6ZY4Qkin5bq+j5n1EnFqbf0rwylPYHFU1hg6BJUhhaFEXQ2Jo2pLP
j1xwZ/UXaF8ELx4x2ajLH15EjbR5vwPlMIG5SqQO6xVc3toxATw949cKLKu9tdLYAFt5dgUzFMi3
LnylEJsmv3fttIeGtM+NnRgmy1AuMs3oa4+v5lV6plpWNqjLEr5f/ZttfPwcopPxM7tlfY371FaY
Y2eys31w3d9uPkjImOXr5/AGv+q1RSI9T9AvZDrBncKoXBbG5KKoXd73rURg8WtMXMGXvy7Ni7N2
rmri0NXvNKVCk+mmYzDdM2E2OseWGCbWt19zAbx5Us2FPPCBYY5Zm9sqrsej4DJywJzOfMjqR0EU
kh8B15wfPvuCG1n+aPHLKpJDUcwMXofuM38jihtsm9l38X5AnGIfhNMnEEcmyIQG37AB+3FB52Fy
cHi6t1ODdlt1E3+llx2xl3uUPa3Lv8u1QheKEF2IHnLslMvBIhwVuCcCWyuONryEBovorzUHQQQm
MN4delWZQFmA12R8tLfveqnW5jXh9V3wde3rdV8FQqxHK74POEgvAdIH4EqUCyTud3RernM5U4Vd
AAnhBa+AQKuweEYlRZxCrgQtMu6dxXa4Zo3E9T/mKG80WZ7jHnx2ZgipJfIrL1Xo/kmSyejON9Ne
Sq6QE6eihe1qgeYYLESlw4o5a7LMW3MJqzo3R5e7SX+ta0vYbZUT6iODo4Hg0A5r1DPeimTMrfYZ
1q83u/wtVxsu5uXIUDjezIYIISB5mTamPd1bUiIdtT+hxkgN3Nq5xh/VqDarEpDbws/JJ7ytWLhO
KQjpgA1jhesEo5y3+i16zuAghm54ReN/3tsDuADL9y3m7XPvw84FCizUlJmtpi1sApVydjXzASlB
zLsarWyhZov5wN7KSoL4aNfCIm7VoA1ftEQkmJmcPMWzCEx2Rss2TonRSXkZQLuQg4VQhe3Xcknv
RzwVe2VTLBh/t1JjI0/H1TrFv3PHa0pT+2XAZHvze5hJmJB/C0qeZH5mhnw/geLyGmY0uyTlddYV
o41gZu3Hz2x/TivJKEUr5yCBjC0ezcIM3L527s7eNuY4sxsVSEPneJDr1empncD8Ekwrcqse1J8q
0xRW3pHSV1+3VygYJXkV+1wuvMnrnrYnPvH6HnAci9vJc9/g1TaPYAb4m6N6h3l4D5mSuLX9Icyl
PJItFMqX9QM3K7vmiq24Ab9xCyrfX0mpvE5/LnwOSdoWIlR4KRPkItepz+wo8JmjuDNO5bOJOrVh
bmUJ/kLT/9np5wIUrb4eIj9B98vjoCxBbJ+HCHtVqG2Hda21Y0Nu69zHIgWxV+9laQqrbtre0fYx
hTwZBCOeCVpGQ05VGkLZ0MWndKxan+M9RDMNRxVqz7+rKeeoodFGgELeszYXH3+iy0a14zYiHzqL
F4QjBubv43WTJ3L8HfgV6AiH2kcQLNi3HttQGQ99SBJKj/aGugdZJT+t5ZHaz6RRTXl9wBpcl7Rg
AoSYWKk07mV7/Ym++RKyIZtPWTpDPbRno5AprwNO4XNmgBQZ3ZIpZUxExge0jRx+Qc4pL7T8oD0L
7w6IWBUTd92T5r6B2Op1XlGjzeHN0DTEYg4dumuiNyYQIWgUGHbZBDN9gopEceEDmBnAqfIHGHgf
ceBA5ClwPr524sGMX7njyMXmZeIJnqHfha9mKT10/f4wiFJGI/M0kZtRbKRbNozrN/7w9X5PxOQP
96gbHvVGSlqOvsetq0o7IwxiSPX6WK1FkTti4mt6Wl8TUhxNqDhkTeY8kI3dHDrh8Wr3llmMUmLN
23FoFFYysx90rC3LUa2k1phGfgMVVBuLh+jCDc6sklhE63A0ghqTbxCT59zO91zsKQpYhxSQjpnv
8sbxpJMgIOOohXhTsuTMREFWKIkwl1g2X6M5HL0wJJOwCSI9G0NtToSmoprSXwsDpYSK7QDtt9iY
vXpWDlHTec3/zeJSoh8UtrjY0A50R3SJzmE12oL6orxlhnqHtArjonFFBFHrY1/mTDglKmiG448D
/kRoHIqUvNqb6s+n66AzOVoqHZXUJZNFG4eBTnbNo4UqMkSPh7+9TCKNVCOXXDK/W8cW6xd8M6FS
nA3w8hedklSEDM7wRN4c8aehl82+2/o5hmSNF+YIMK94UGPYvOECs9raDwIHbNcOoselL4Z8KQVH
7fHmZ4FHK+wCJVWP0ND24Z/mGj05Nm+16jlLByvfNGj5wtVnGm4ej1nEIjlyWQjkPGMG4CuKqUy8
AoSzVdnICnWgmY04iaWl70K//f50ZR6Dm7W25d6Ql1DQPN0tt7OYrzB7Bv0oNcLpfICDdxn4gc7Q
dM65HqpXLWP9hUElzlp+pKd7ybQ87fnMJWtNjbYOvJi/8um8AW7wRUV4p6jQVZ5ax5iz3AOSGy/t
YJb9B0vu8XvWtHFq+sNCD6GSsKs/2EUUlNwZtDY0fjrLh0v1eQ91N8Z5CEcuwhBt1OWP4RloUiwf
Qi3bg/aw4mnLWgIdJU3KRBOA6I2vrt2SkVkaN/mOKDxnm/BvNRGSaiCLCMwHWvxoMWBJ+MqnyVrO
VUr+kbLlztNEI4IJ/2VnWp7xSjiLBMn6LgAZ0Nmdn7w0Y7kVUfiOWlawvXfq5Kg+aniKU4Jk+Hko
Ebwaw5hnMY2X2PM83lkpkwjDTzsUmRKwZ8Wpi4v4lkQHVf3hOjCLrkmDFOybXMDDlAZB6Wvb42ej
kpqULpuNQ4U2ZwvA8M14sSTOcR+uG3ienhHRyEuJir0hJg3UtV5gt+6mwJ7H+XtsylFeVhOVWt1n
XXzd6dP/Nf6kovGDEDsr7N5yRyFShqvBFcW/A2fv7ynpqpM1fXfd8TgrgUDbfhDuAN3HyDRLZ5r8
BM/P4p8iZwfEjqbBUXfTm9a1/sJiC+UtJf2lhs8BhWk+iw05YJhKq0kyUYsAW7upu7mWMzssk5ge
qqfun3ehfKhV42erSgsK5pulc5Y/9hTFwXTbgH1/NiIQsNB3ZlthR2W5S4R2ATFXi0/2NdlDml3s
ArppEyFdS4+Gy+0BaLPUHOX9mzPFPQkUtmmFYp0WczFHLkiwb0SF9sYIh/2nTpodLzydr1+RICgW
HddP7dQ6SSfDVIK1Wnn7YQOKhrokwbQtiMAlsdWwSiko0QgxBHwHWSEbeBcwiM5vo2AQ5uHfDqzR
HBz95qojFUW4PSWoPMFoEffrF3e0/yiKVcZyhvoyjvLa1EFGPKkkbqCjLfRSom0ThIGVXl3LVGC6
/wa7y4rl0RtfdLs1mLIUlX0MUK13p2UL1OfboSQUiXvrcye52rYgmFBCx6GkFV9Y7vXovyNRYBEF
ywuVV3xCdXp3aOd1/QV8UdDHh45SyF3FXhxqKPiwtL8IydDBy+ugjHEXz3c0AyoFcNqKWxCmuk04
LNMOykYKmMeKV8+ol3MDxKgtvA+aw/6tBGnlmE3RZg0uZv5chYYOymoxPjuz6Mk79A9uFZvmm87z
MFaljFoY81nLmF+iT9ZkYih5maOTdIhMDNDxSFAVpbbr8AI1ulleRVA2M0X4G/mkUacEN20MyO5Q
wEH9kYEN9X7vf9ix0vS8a+jyzJzbYKgzdVcnFt4cpfdeM6AcouH72jY5nG4VAkt4fBMjk0qyAc83
xB0efnRSD7Qs+bFCT1/2rOlGi0A1xGJSBdjLdH0BGhIOlXltKxeADRmnsnQxoZzc+X2GKQSTFfto
BvPowJwG81zO8JAJT1KRLLTCHXHs4ZecgVupJ4ldo3km+aLzCLoGAlIBlQcEhpDol3/DSwgLqguD
AQRYJZ1/5bS3+XcO90TT2aNe+t4m+Wn5VLpkby2WDqfCpIJjxQFwYQt6B5XsiG0LBC47GpJ92nAn
ZmW7dNEFjbqBSQk1csBo/+ZrFnXukS32Yjn7OBSM0NjdverwFt2C+ZBdxdZzR5QPPoOZXY9n/yiz
Ml3bZVGLtAwRxxUxQwDMI8w2alIeVQMBUE4+KALvba4wYHpqRXa7J/zXTxbJc0HOMsRkEXzYHP1Q
EP6SendXtKgNzGq4vC3RsdhWu7ZoyR2A6+easvJFsuYUJr5UG+kjvqZy0t5bIpyIwpukba5LYfp6
SKOg7fz7sr0TKtenOopSQhnN526xi6AOQp4aiAK190agYXUSddDtblB/5IQ3P0Rh4VnUB9aHTC7b
s5TZ8HX6IZGG2WLJawNUbQLKJbSXEByhmvme2sufWBdq4jzhdE0o2mJE3cYTqG1WNl7E9aGnFgZo
T7TpYCTrpSao8f6BN/JzRXhKYbp/9iKOvKvenk35DoyD6n3H3ETeQLUiJqGo9icnhsb7fdImJ1My
ijke4jeZBgXTlPcgiFSnBy0rfUxVL/lwn1ByXbUCHCO1KbEThfBVMHl35V52lOchPIiQkrFFeIG2
ikFp+RDn14A8RWnzNRSBIW6lUJJCC6p0wIyJiAg8JHbSjIsy7xWmX3JyxS06S9hAw2VPPMuYDZVy
Uol2OIShK2tkjtZn01+zjzGg3H7N+46j58zGYArUaTGSjxY/xz1kQYLVNUuAuvef1kI73nhfd/kV
nYVR8jTVbQQf/fbNed4ILA0ifJ/jtqmuFjvWLEhnkVJoRpvpe8Vkgwhu7LOt6lT+eiPQpLOj6ah5
+rBNxbyeJ/8jyIn2IVep3nYcRqoDsVn6BfOVeelPIzXp/V11rLJWMJgSaH7fg+BrlX7MxcFk5kpg
Urzg5HSml0H0csc1a1DUUdEHFTSzd+PABwuwYAyh2GsCTmveF3T3OcEG+DyNeIl1Ra4CanYGaf8f
E5cGmeLnw7n9MT2GAMsCDszjXBHpT5Eg21nvBmbsdD35s97NxFuS5XATrmuOsD+YJ8j0ygqbzO5N
DUFNVJWfDYaSgnIUEJgXAT/uAU06BQePGMvDzdOQEYoYvhbSclaFn8uJs9+VInlmZaQOpYWvRqFf
fUgl8EN68wjg/0SIEviqQzvJBH9WaWClk0vM2XQlaPpAVp5JV4ky4pUPD1eJEY1gutvZx0fHjJ5S
3toYTgq7Igp0Q+OKyNPtsMmxxj7sKcGL7FC/SdOXEPWIsZF2fg/f+nIn8P2uTIhXu+5T0Xw9XcDd
tmzf+bBdxauJ4t0NgUc+5dmg0qTrouxSnvq+N9ZLQnPE9Vo4SoLfh9uEC17J7fZrCwxJDYZUst7p
cT75yOR4d03F3hiLdN5cD88Xu2QOJvFqCb4REKut3X2r+99Z5stl0jdhIuG+1BSMJ1Mu6Pbg2MNo
FqNJ6TADCzj21SvZlbb9+LzXl0vmrSmPJI3j0WfQUm/NVnpxgMjS7cdbqFX7NTfnpLXt3KW/owpt
hEn3SYDvqc8gBa8Q0VqdSq/6e0eFM/JyVB3Kzj12PqcZmLkkq6z6P5tfZm6Rc93tcjkFHWGW1edW
4bOVNaj6QiojoyrBrJZ4oykexGKSzwF2ReqYKTKwrP9TdgR0QHWJG7ZYy/ANv2F62ct6k8+kEuAq
TI7sx8nloTvoUNMlAFyetHL2m8SW7VVoUVvvFIo3KsgNrRoSxTs18p3hyIkrNUBRzaAkCiwmgWAG
FokcQAWsK5Ve+Bblo/sDrRQ0+Gwupw232g3U7FThTIArhbKkpnbVileTreqUMhHictEfm9CjDAFU
5zZO2YjwT/awuz5D4evKuGt2B7h4cHF2xrv1Ns3sRZZuSD8+dj0vswpQLWKCeUZ6xkb5+9teHzJ5
+2MjQnLAWUxr7mX383P/ipxgxjEdolWzKbHxOpWxpP95F0Tw4cr0EtFESPKdpPEeBgkMD+LmpE5d
PBJG9LuP6/5Oi2G8JVEESOZhUWu6OZCRX+fIuESdE5UJzYcbIrODsnC7FXKgR0yMknbYeYwPmoTf
jw0BjhfUytECYOTbPzRDEFiRTpPbxvYRM3iAx13zJhPqdDlOAFCVuXKA6EcKgAXQ+nRluBhQ5B79
gI3D5Rxy5Ua9xcwFUnjh5nTxYWYEugE5+TzAovT5cWk3lXPdUrbgrX6vEdqy3mUGQwFLgXh3ZMkx
MIXmQNR+JZXhiGGnxs3k7zGWs9lpLA0hwhNg4/8VfzKgz34Yv9UsMMG4xzdaC5cKgOYiqLTjVyHE
mMUcoxP2MwwUlin26oTdoiEljOCHhacnWtQgEl6fVEyHUC/TSOcLbu/3rVGovCuOUlBORQAYDzyU
s4EloMhDqnf1rmaybcf/Cdn+7lV/+ToGPozW/CcOn+5inTXtT05d6MoYygCKPeUcGm+t7fj+O8KG
vXeeOLJUGF0Vt+K4X8cvXJflFgckeGutZQHs+0LGv3X18FjbiI8MEaJcRFpe80dkgiBdJql/QJHU
WFmywen7bOEt9Ce3+TupgsQmIkv5brevb5deWN0zhH1VBHEUhiSZWGv28l+EE7HJzY/Rv+8GPkvq
LsRbVAwFIMP3oof9etyfMEYRmfqPk5KnALEOMjj7JiZO/17EifVhCyWuxTrm0E+DqsjuKsXy4XG9
ljUW4Zm5E4IC6+frM65OMAI6y0inSSByIWTD/iT5gq1N47l/5QErVG1tLug2JVh48wd6SC+YD88R
CiQ+pq0twWxgJtzogxtZ8XQZamZNtcQRY7XFKZXKZpaXAQSfjhXIIkN1abxiaEtQMlA4IoZNdj70
fr03ocZvqForx9a//9UvOZYn672dEAUQXQk00KJqW7fFS5DsuHuBl3zff6bo4CfR60m3Ii4zImyl
4KJfp18GIm+oh8pI3+VfY/saco0wHdkKyVWOMJdga75NI6LKClmgnCj1VMdsBQHOMjOreXJkk7a2
J66s0dpKbHTQaPeMsVdF0Il+JRJM1zAueIBQzbEaBwu+c6u+fUgbMxEfU+xICSKgNY+s2ELMy1Rd
nclHS6vMYDp0cYBCoqTnrcJP4rFCCHuZld7Ohl/ihAW6o/5FZA71XQy24jeEtM+Tc6jh9hxejTIG
2zS5G46r+EzeFBamGU7SUBRZIBQUZbBWFCR7Z8AG+9g2Rt9MHYVBmXLphV8SxZRKwbFQtTNwUMD+
l4zOvZ5o7kJiF90o5UGt2jQL07kJ7VGtkasyve9YvY9tPBgZvxe1641ctbhovk0Wclh3AyKHDS6c
xv/kG2oOLrkNIMzVjwfvWLhEEXZ4Vocl6fhAUzb/zkxxdSt/wvFwG+0rc89b/hcnarWNMoHDjx7+
7OXf4RgYOorUbOppoFx4kfsrNJpfIHCTZw6CUR+cco3am6SLLgG6hZYbv4h1fUOwgNVYLQxOOZUL
ZN4OWpn4WI6zwjhkzp2OfMKEJlME3rsV18N02DJ8lsUZ1jUwl2YxxP/3YuCTvEcOOCNe9qxKJKYE
+1nFi+/VrDbN8+D/dLsYB9qP2ciERjCcPsK2Jw/XxsyvMnHWQLqC9IDFoCS54gGjwd0EdCv/voJW
DtqMKzhiJOUlO56zwN+sYCuPMu5K4zK9oC0CVBcy5rjdZTyrQAVh3VR+1XJYoP8VYo9RiZR1Ll3y
DqlmkemQlWaXSJm5wTveSqCPbgdfk06qK4DmqJHSABSs9B4KI2oYlLpYdeoM0KW9/oU0Rib2Wfwa
AU4Af5P76YW+hK+KMWUJ8rm7CkJtnscM84mj2+GljWTaveaDgm/1NXTwv43YKSHhS28gaESEBdg4
G/wSAkgRMMANI7OYuoUtlIcnKICSnDUoV+CyAp5+pX9wmBEAgnO6Gdv2gGFmMJnttjA/NrboHb9E
bpiozAYEcQ7PpX532w2J2DmqMdxVP3BfTIPv9QbQIXCxdr9G0EQpoO0jnpdozoUOTPcBqbU+m8tL
nM74RGoTlU3Ij6u01aWlJOZypN6lPYyAkG/cCXulaDPOqly5AOP+mXSRKNsQzI9nHXTpVG4GVbQu
FT5D6PgMWKlgjU93kEgGzrKEcp2/5QdgKHSM45K6Nrp4GNURjfdBGJn7TLRsbWCW+dKlzm6XVYF6
xmczOACIhyiab7J5JHDMQoT2bV7BLGs2y2cwpYmS5hnwBbTYPbsqtleIecYhsEYs3SHQuTCdeq3Q
fb9sEJMf41nfYcVnXITP
`pragma protect end_protected
`ifndef GLBL
`define GLBL
`timescale  1 ps / 1 ps

module glbl ();

    parameter ROC_WIDTH = 100000;
    parameter TOC_WIDTH = 0;
    parameter GRES_WIDTH = 10000;
    parameter GRES_START = 10000;

//--------   STARTUP Globals --------------
    wire GSR;
    wire GTS;
    wire GWE;
    wire PRLD;
    wire GRESTORE;
    tri1 p_up_tmp;
    tri (weak1, strong0) PLL_LOCKG = p_up_tmp;

    wire PROGB_GLBL;
    wire CCLKO_GLBL;
    wire FCSBO_GLBL;
    wire [3:0] DO_GLBL;
    wire [3:0] DI_GLBL;
   
    reg GSR_int;
    reg GTS_int;
    reg PRLD_int;
    reg GRESTORE_int;

//--------   JTAG Globals --------------
    wire JTAG_TDO_GLBL;
    wire JTAG_TCK_GLBL;
    wire JTAG_TDI_GLBL;
    wire JTAG_TMS_GLBL;
    wire JTAG_TRST_GLBL;

    reg JTAG_CAPTURE_GLBL;
    reg JTAG_RESET_GLBL;
    reg JTAG_SHIFT_GLBL;
    reg JTAG_UPDATE_GLBL;
    reg JTAG_RUNTEST_GLBL;

    reg JTAG_SEL1_GLBL = 0;
    reg JTAG_SEL2_GLBL = 0 ;
    reg JTAG_SEL3_GLBL = 0;
    reg JTAG_SEL4_GLBL = 0;

    reg JTAG_USER_TDO1_GLBL = 1'bz;
    reg JTAG_USER_TDO2_GLBL = 1'bz;
    reg JTAG_USER_TDO3_GLBL = 1'bz;
    reg JTAG_USER_TDO4_GLBL = 1'bz;

    assign (strong1, weak0) GSR = GSR_int;
    assign (strong1, weak0) GTS = GTS_int;
    assign (weak1, weak0) PRLD = PRLD_int;
    assign (strong1, weak0) GRESTORE = GRESTORE_int;

    initial begin
	GSR_int = 1'b1;
	PRLD_int = 1'b1;
	#(ROC_WIDTH)
	GSR_int = 1'b0;
	PRLD_int = 1'b0;
    end

    initial begin
	GTS_int = 1'b1;
	#(TOC_WIDTH)
	GTS_int = 1'b0;
    end

    initial begin 
	GRESTORE_int = 1'b0;
	#(GRES_START);
	GRESTORE_int = 1'b1;
	#(GRES_WIDTH);
	GRESTORE_int = 1'b0;
    end

endmodule
`endif
