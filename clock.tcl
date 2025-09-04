set encEnableMetric 1
set DESIGN $env(DESIGN)
set BENCHMARK_DIR $env(BENCHMARK_DIR)
source $env(RTL_PATH)

## SETTING NAMES AND EFFORT LEVELS
set DB_FILE $env(PLACEMENT)
set _OUTPUTS_PATH $env(OUTPUT_DIR)
set _REPORTS_PATH $env(REPORT_DIR)
set _LOG_PATH $env(LOG_DIR)
setDesignMode -process 45 -powerEffort low

## CREATE LOG, RESULT, AND OUTPUT DIRECTORIES
if {[file exists ${_LOG_PATH}]} {
   file delete -force ${_LOG_PATH}
}
if {[file exists ${_OUTPUTS_PATH}]} {
   file delete -force ${_OUTPUTS_PATH}
}
if {[file exists ${_REPORTS_PATH}]} {
   file delete -force ${_REPORTS_PATH}
}

puts "Creating directories: ${_LOG_PATH}, ${_OUTPUTS_PATH}, ${_REPORTS_PATH}"
file mkdir ${_LOG_PATH}
file mkdir ${_OUTPUTS_PATH}
file mkdir ${_REPORTS_PATH}

## LOADING PLACEMENT SOLUTION
restoreDesign ${DB_FILE} ${TOP_MODULE}

## CLOCK TREE SYNTHESIS
set_ccopt_property use_inverters false
set_ccopt_property target_skew 0.01ns
set_ccopt_property max_fanout 50
set_ccopt_property -net_type trunk target_max_capacitance 0.05pF
set_ccopt_property -net_type leaf target_max_capacitance 0.05pF
set_ccopt_property -net_type trunk target_max_trans 0.05ns
set_ccopt_property -net_type leaf target_max_trans 0.05ns
set_ccopt_property target_max_trans 0.5ns
create_ccopt_clock_tree_spec
ccopt_design -cts
saveDesign ${_OUTPUTS_PATH}_clock.enc -def
timeDesign -postCTS -outDir ${_REPORTS_PATH}/postCTS.timing.rpt
report_power -hierarchy all -clock_network all -outfile ${_REPORTS_PATH}/postCTS.power.rpt


## ROUTE
setNanoRouteMode -routeWithTimingDriven false
routeDesign
setAnalysisMode -analysisType onChipVariation
saveDesign ${_OUTPUTS_PATH}_route.enc -def
timeDesign -postRoute -outDir ${_REPORTS_PATH}/postRoute.timing.rpt
report_power -hierarchy all -clock_network all -outfile ${_REPORTS_PATH}/postRoute.power.rpt
fit
createSnapshot -dir ${_OUTPUTS_PATH} -name pnr_result
exit
