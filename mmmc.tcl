create_library_set -name libs_typical -timing ${ALL_LIBS}
create_rc_corner -name typical -cap_table ${CAP_FILE}
create_delay_corner -name typical -library_set libs_typical -rc_corner typical -opcond_library PVT_0P7V_25C
create_constraint_mode -name typical -sdc_files ${SDC_FILE}
create_analysis_view -name typical -constraint_mode typical -delay_corner typical
