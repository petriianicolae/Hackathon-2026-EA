transcript off
onbreak {quit -force}
onerror {quit -force}
transcript on

asim +access +r +m+video_bram_ip  -L xil_defaultlib -L xpm -L blk_mem_gen_v8_4_13 -L unisims_ver -L unimacro_ver -L secureip -O5 xil_defaultlib.video_bram_ip xil_defaultlib.glbl

do {video_bram_ip.udo}

run 1000ns

endsim

quit -force
