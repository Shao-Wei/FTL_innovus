set encEnableMetric 1
set DESIGN $env(DESIGN)
set BENCHMARK_DIR $env(BENCHMARK_DIR)
set TECH_DIR $env(TECH_DIR)
set TOP_MODULE $env(DESIGN)
# source $env(RTL_PATH)

## NETLIST AND SDC CONSTRAINT AND DIRECTORIES
set VERILOG_FILE $env(VERILOG_FILE)
set SDC_FILE $env(SDC_FILE)
set _OUTPUTS_PATH $env(OUTPUT_DIR)
set _REPORTS_PATH $env(REPORT_DIR)
set _LOG_PATH $env(LOG_DIR)

## IMPORT DESIGN
source ${TECH_DIR}/tech.tcl
set target_library ${ALL_LIBS}
set init_mmmc_file $env(MMMC_FILE)
set init_lef_file ${LEF_FILES}
set init_verilog ${VERILOG_FILE}
set init_top_cell ${TOP_MODULE}
set init_gnd_net "VSS"
set init_pwr_net "VDD"

## FLOORPLAN
init_design -setup typical -hold typical
setDesignMode -process 45 -powerEffort low -flowEffort standard -congEffort medium
source ${TECH_DIR}/set_dont_use.tcl
floorPlan -su 1 $env(UTILITY_RATIO) 10.0 10.0 10.0 10.0
add_tracks -honor_pitch
snapFPlan -all

## POWER VDD AND VSS
globalNetConnect VDD -type pgpin -pin VDD -inst * -verbose
globalNetConnect VSS -type pgpin -pin VSS -inst * -verbose
setViaGenMode -ignore_viarule_enclosure false -optimize_cross_via false
# addRing -nets {VDD VSS} -width 1.28 -spacing 0.96 -layer [list top 8 bottom 8 left 9 right 9] -type core_rings -snap_wire_center_to_grid Grid
# addStripe -nets {VSS VDD} -layer 9 -direction vertical -width 1.28 -spacing 0.96 -set_to_set_distance 8 -merge_stripes_value 5 -snap_wire_center_to_grid Grid
# addStripe -nets {VSS VDD} -layer 8 -direction horizontal -width 1.28 -spacing 0.96 -set_to_set_distance 8 -merge_stripes_value 5 -snap_wire_center_to_grid Grid
sroute -nets {VDD VSS} -allowJogging 0 -allowLayerChange 1 -layerChangeRange {M1 M9}
setPinAssignMode -pinEditInBatch true
editPin -side Left -layer 6 -spreadType center -pin [get_attribute [get_ports -filter "is_clock_used_as_clock==false && direction==in"] full_name] -use SIGNAL
editPin -side Right -layer 6 -spreadType center -pin [get_attribute [get_ports -filter "is_clock_used_as_clock==false && direction==out"] full_name] -use SIGNAL
# editPin -side Top -layer 9 -spreadType center -spacing 3.84 -pin [get_attribute [get_ports -filter "is_clock_used_as_clock==true"] full_name] -use CLOCK
setPinAssignMode -pinEditInBatch false
snapFPlanIO
checkFPlan > ${_REPORTS_PATH}/$env(DESIGN).$env(EXTENSION).init.check.rpt
timeDesign -prePlace -outDir ${_REPORTS_PATH}/$env(DESIGN).$env(EXTENSION).prePlace.timing.rpt
report_area > ${_REPORTS_PATH}/$env(DESIGN).$env(EXTENSION).prePlace.area.rpt
report_power -hierarchy all -clock_network all -outfile ${_REPORTS_PATH}/$env(DESIGN).$env(EXTENSION).prePlace.power.rpt
report_timing -max_paths 1 > ${_REPORTS_PATH}/$env(DESIGN).$env(EXTENSION).prePlace.delay.rpt

## PLACEMENT
setPlaceMode -place_global_clock_power_driven true
setPlaceMode -place_global_clock_power_driven_effort standard
setPlaceMode -place_global_activity_power_driven true
setPlaceMode -place_global_activity_power_driven_effort standard
setPlaceMode -place_detail_wire_length_opt_effort medium
setPlaceMode -place_global_timing_effort medium
# setPlaceMode -place_global_max_density 0.7
# setPlaceMode -place_design_floorplan_mode false

set PLACEMENT_FLOW $env(PLACEMENT_FLOW)

# # # Compute right-half box
if {[dbGet -e top.fPlan] eq ""} { error "No floorplan object (run floorPlan first)" }
set core [lindex [dbGet top.fPlan.coreBox] 0]
set x0 [expr {double([lindex $core 0])}]
set y0 [expr {double([lindex $core 1])}]
set x1 [expr {double([lindex $core 2])}]
set y1 [expr {double([lindex $core 3])}]

set ftl_o_cells [get_cells -regexp {^[O][0-9]+$}]
set ftl_i_cells [get_cells -regexp {^[I][0-9]+$}]

switch -- $PLACEMENT_FLOW {
    "o_region" {
        puts "Placement flow: o_region"
        set o_region_xRatio 0.6
        set o_region_xmid [expr {$x0 + (1.0-$o_region_xRatio)*($x1 - $x0)}]
        
        createInstGroup o_region -region $o_region_xmid $y0 $x1 $y1
        addInstToInstGroup o_region [get_object_name $ftl_o_cells]
    }
    "io_region" {
        puts "Placement flow: io_region"
        set io_region_o_xRatio 0.6
        set io_region_o_xmid [expr {$x0 + (1.0-$io_region_o_xRatio)*($x1 - $x0)}]
        set io_region_i_xRatio 0.2
        set io_region_i_xmid [expr {$x0 + $io_region_i_xRatio*($x1 - $x0)}]

        createInstGroup io_region_o -region $io_region_o_xmid $y0 $x1 $y1
        addInstToInstGroup io_region_o [get_object_name $ftl_o_cells]
        createInstGroup io_region_i -region $x0 $y0 $io_region_i_xmid $y1
        addInstToInstGroup io_region_i [get_object_name $ftl_i_cells]
    }
    "o_guide" {
        puts "Placement flow: o_guide"
        set o_guide_xRatio 0.6
        set o_guide_xmid [expr {$x0 + (1.0-$o_guide_xRatio)*($x1 - $x0)}]
        createInstGroup o_guide -guide $o_guide_xmid $y0 $x1 $y1
        addInstToInstGroup o_guide [get_object_name $ftl_o_cells]
    }
    default {
        puts "Placement flow: standard"
    }
}
place_opt_design
setPlaceMode -place_detail_eco_max_distance 100
refinePlace -eco

checkFPlan > ${_REPORTS_PATH}/$env(DESIGN).$env(EXTENSION).postPlace.check.rpt
saveDesign ${_OUTPUTS_PATH}/$env(DESIGN).$env(EXTENSION).postPlace.enc -def
timeDesign -preCTS -outDir ${_REPORTS_PATH}/$env(DESIGN).$env(EXTENSION).postPlace.timing.rpt
report_area > ${_REPORTS_PATH}/$env(DESIGN).$env(EXTENSION).postPlace.area.rpt
report_power -hierarchy all -clock_network all -outfile ${_REPORTS_PATH}/$env(DESIGN).$env(EXTENSION).postPlace.power.rpt
report_timing -max_paths 1 > ${_REPORTS_PATH}/$env(DESIGN).$env(EXTENSION).postPlace.delay.rpt
fit
createSnapshot -dir ${_OUTPUTS_PATH} -name $env(DESIGN).$env(EXTENSION).postPlace_result

# ## ROUTE
# setNanoRouteMode -routeWithTimingDriven false
# routeDesign
# setAnalysisMode -analysisType onChipVariation
# saveDesign ${_OUTPUTS_PATH}/$env(DESIGN).$env(EXTENSION).route.enc -def
# timeDesign -postRoute -outDir ${_REPORTS_PATH}/$env(DESIGN).$env(EXTENSION).postRoute.timing.rpt
# report_timing -max_paths 1 > ${_REPORTS_PATH}/$env(DESIGN).$env(EXTENSION).postRoute.delay.rpt
# report_area > ${_REPORTS_PATH}/$env(DESIGN).$env(EXTENSION).postRoute.area.rpt
# report_power -hierarchy all -clock_network all -outfile ${_REPORTS_PATH}/$env(DESIGN).$env(EXTENSION).postRoute.power.rpt
# fit
# createSnapshot -dir ${_OUTPUTS_PATH} -name $env(DESIGN).$env(EXTENSION).postRoute_result

exit
