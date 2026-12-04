set dir {C:/Users/petri/Desktop/Personal/Anul 4/Licenta_lucrare_microfon/audio_fft/project_1/project_1.srcs}

add_files -norecurse [list "$dir/sources_1/new/uart_msg.sv"]
add_files -norecurse [list "$dir/sources_1/new/vga_traffic.sv"]
add_files -norecurse [list "$dir/sources_1/new/traffic_top.sv"]
add_files -fileset sim_1 -norecurse [list "$dir/sim_1/new/tb_traffic.sv"]

set_property top traffic_top [get_filesets sources_1]
set_property top tb_traffic  [get_filesets sim_1]
set_property -name {xsim.simulate.runtime} -value {all} -objects [get_filesets sim_1]

update_compile_order -fileset sources_1
update_compile_order -fileset sim_1
