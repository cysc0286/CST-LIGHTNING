Sub Main()

' --- Python: set units ---
With Units
    .Geometry "mm"
    .Frequency "GHz"
    .Time "ns"
    .Voltage "V"
    .Current "A"
    .Resistance "Ohm"
End With

' --- Python: define digital submodule materials ---
With Material
    .Reset
    .Name "FR4_woven_epoxy"
    .Folder ""
    .Epsilon "4.35"
    .Mue "1.0"
    .Kappa "0.0"
    .TanD "0.018"
    .TanDFreq "1.0"
    .TanDGiven "True"
    .Colour "0.1", "0.42", "0.18"
    .Create
End With

With Material
    .Reset
    .Name "Copper_finite_conductivity"
    .Folder ""
    .Epsilon "1.0"
    .Mue "1.0"
    .Kappa "58000000.0"
    .TanD "0.0"
    .TanDFreq "1.0"
    .TanDGiven "True"
    .Colour "0.95", "0.55", "0.18"
    .Create
End With

With Material
    .Reset
    .Name "Solder_tin"
    .Folder ""
    .Epsilon "1.0"
    .Mue "1.0"
    .Kappa "8700000.0"
    .TanD "0.0"
    .TanDFreq "1.0"
    .TanDGiven "True"
    .Colour "0.75", "0.75", "0.7"
    .Create
End With

With Material
    .Reset
    .Name "Epoxy_IC_black"
    .Folder ""
    .Epsilon "3.7"
    .Mue "1.0"
    .Kappa "0.0"
    .TanD "0.025"
    .TanDFreq "1.0"
    .TanDGiven "True"
    .Colour "0.015", "0.015", "0.018"
    .Create
End With

With Material
    .Reset
    .Name "Silicon_die"
    .Folder ""
    .Epsilon "11.7"
    .Mue "1.0"
    .Kappa "0.001"
    .TanD "0.005"
    .TanDFreq "1.0"
    .TanDGiven "True"
    .Colour "0.18", "0.18", "0.25"
    .Create
End With

With Material
    .Reset
    .Name "SMD_alumina_body"
    .Folder ""
    .Epsilon "9.8"
    .Mue "1.0"
    .Kappa "0.0"
    .TanD "0.0002"
    .TanDFreq "1.0"
    .TanDGiven "True"
    .Colour "0.86", "0.82", "0.72"
    .Create
End With

With Material
    .Reset
    .Name "MLCC_ceramic"
    .Folder ""
    .Epsilon "900.0"
    .Mue "1.0"
    .Kappa "0.0"
    .TanD "0.02"
    .TanDFreq "1.0"
    .TanDGiven "True"
    .Colour "0.74", "0.66", "0.48"
    .Create
End With

With Material
    .Reset
    .Name "TVS_mold_compound"
    .Folder ""
    .Epsilon "3.4"
    .Mue "1.0"
    .Kappa "0.0"
    .TanD "0.03"
    .TanDFreq "1.0"
    .TanDGiven "True"
    .Colour "0.03", "0.03", "0.04"
    .Create
End With

With Material
    .Reset
    .Name "Ferrite_body"
    .Folder ""
    .Epsilon "12.0"
    .Mue "1.0"
    .Kappa "0.0"
    .TanD "0.08"
    .TanDFreq "1.0"
    .TanDGiven "True"
    .Colour "0.1", "0.1", "0.12"
    .Create
End With

With Material
    .Reset
    .Name "Connector_plastic"
    .Folder ""
    .Epsilon "3.0"
    .Mue "1.0"
    .Kappa "0.0"
    .TanD "0.02"
    .TanDFreq "1.0"
    .TanDGiven "True"
    .Colour "0.08", "0.08", "0.09"
    .Create
End With

With Material
    .Reset
    .Name "LED_lens"
    .Folder ""
    .Epsilon "2.6"
    .Mue "1.0"
    .Kappa "0.0"
    .TanD "0.005"
    .TanDFreq "1.0"
    .TanDGiven "True"
    .Colour "0.8", "0.05", "0.03"
    .Create
End With

' --- Python: set open background ---
With Background
    .ResetBackground
    .Type "Normal"
    .Epsilon "1.0"
    .Mue "1.0"
    .XminSpace "20"
    .XmaxSpace "20"
    .YminSpace "20"
    .YmaxSpace "20"
    .ZminSpace "20"
    .ZmaxSpace "35"
End With

' --- Python: set open boundaries ---
With Boundary
    .Xmin "expanded open"
    .Xmax "expanded open"
    .Ymin "expanded open"
    .Ymax "expanded open"
    .Zmin "expanded open"
    .Zmax "expanded open"
    .Xsymmetry "none"
    .Ysymmetry "none"
    .Zsymmetry "none"
End With

' --- Python: create independent digital submodule PCB ---
With Brick
    .Reset
    .Name "substrate"
    .Component "PCB"
    .Material "FR4_woven_epoxy"
    .Xrange "-47.5", "47.5"
    .Yrange "-27.5", "27.5"
    .Zrange "0.0", "1.6"
    .Create
End With

With Brick
    .Reset
    .Name "bottom_ground"
    .Component "BottomCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-47.5", "47.5"
    .Yrange "-27.5", "27.5"
    .Zrange "-0.12", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "top_3v3_bus"
    .Component "PowerCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-42.5", "42.5"
    .Yrange "21.5", "22.5"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "top_gnd_bus"
    .Component "PowerCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-42.5", "42.5"
    .Yrange "-22.5", "-21.5"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_connector"
    .Component "Connectors"
    .Material "Connector_plastic"
    .Xrange "-43", "-39"
    .Yrange "-5", "5"
    .Zrange "1.635", "5.135"
    .Create
End With

With Brick
    .Reset
    .Name "reset_in_pad"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "-44.1", "-41.9"
    .Yrange "-0.7", "0.7"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_pullup_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "-30.75", "-29.25"
    .Yrange "8.0", "12.0"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "reset_pullup_cap_b"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-30.75", "-29.25"
    .Yrange "8.0", "8.55"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "reset_pullup_cap_t"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-30.75", "-29.25"
    .Yrange "11.45", "12.0"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "reset_filter_cap_body"
    .Component "Components"
    .Material "MLCC_ceramic"
    .Xrange "-22.75", "-21.25"
    .Yrange "-2.0", "2.0"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "reset_filter_cap_cap_b"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-22.75", "-21.25"
    .Yrange "-2.0", "-1.45"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "reset_filter_cap_cap_t"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-22.75", "-21.25"
    .Yrange "1.45", "2.0"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "-11.0", "-1.0"
    .Yrange "-4.0", "4.0"
    .Zrange "1.635", "3.135"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "-8.5", "-3.5"
    .Yrange "-2.0", "2.0"
    .Zrange "1.885", "2.085"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-12.549999999999999", "-11.65"
    .Yrange "-3.2800000000000002", "-2.7199999999999998"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-12.549999999999999", "-11.65"
    .Yrange "-1.28", "-0.72"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-12.549999999999999", "-11.65"
    .Yrange "0.72", "1.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-12.549999999999999", "-11.65"
    .Yrange "2.7199999999999998", "3.2800000000000002"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-0.3499999999999999", "0.55"
    .Yrange "-3.2800000000000002", "-2.7199999999999998"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-0.3499999999999999", "0.55"
    .Yrange "-1.28", "-0.72"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-0.3499999999999999", "0.55"
    .Yrange "0.72", "1.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-0.3499999999999999", "0.55"
    .Yrange "2.7199999999999998", "3.2800000000000002"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "13.0", "23.0"
    .Yrange "-4.0", "4.0"
    .Zrange "1.635", "3.135"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "15.5", "20.5"
    .Yrange "-2.0", "2.0"
    .Zrange "1.885", "2.085"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "11.450000000000001", "12.35"
    .Yrange "-3.2800000000000002", "-2.7199999999999998"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "11.450000000000001", "12.35"
    .Yrange "-1.28", "-0.72"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "11.450000000000001", "12.35"
    .Yrange "0.72", "1.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "11.450000000000001", "12.35"
    .Yrange "2.7199999999999998", "3.2800000000000002"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "23.650000000000002", "24.55"
    .Yrange "-3.2800000000000002", "-2.7199999999999998"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "23.650000000000002", "24.55"
    .Yrange "-1.28", "-0.72"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "23.650000000000002", "24.55"
    .Yrange "0.72", "1.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "23.650000000000002", "24.55"
    .Yrange "2.7199999999999998", "3.2800000000000002"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "reset_raw_line"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-43.275", "-23.725"
    .Yrange "-0.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_filtered_line"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-20.275", "-10.725"
    .Yrange "-0.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_to_watchdog"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-1.275", "13.275"
    .Yrange "-0.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_out_line"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "22.725", "40.275"
    .Yrange "-0.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_pull_to_3v3"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-30.275", "-29.725"
    .Yrange "7.725", "22.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_input_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-12.275", "-11.725"
    .Yrange "-1.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_input_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-12.7", "-11.5"
    .Yrange "-1.5", "-0.5"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_output_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-0.275", "0.275"
    .Yrange "-1.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_output_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-0.5", "0.7"
    .Yrange "-1.5", "-0.5"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_input_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "11.725", "12.275"
    .Yrange "-1.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_input_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "11.3", "12.5"
    .Yrange "-1.5", "-0.5"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_output_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "23.725", "24.275"
    .Yrange "-1.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_output_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "23.5", "24.700000000000003"
    .Yrange "-1.5", "-0.5"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "port_1_reset_watchdog_raw_input_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "-44.2", "-41.8"
    .Yrange "-1.2", "1.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_1_reset_watchdog_raw_input_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "-44.2", "-41.8"
    .Yrange "-1.2", "1.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_2_reset_watchdog_logic_observe_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "36.8", "39.2"
    .Yrange "-1.2", "1.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_2_reset_watchdog_logic_observe_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "36.8", "39.2"
    .Yrange "-1.2", "1.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_3_reset_watchdog_3v3_bus_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "-1.2", "1.2"
    .Yrange "20.8", "23.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_3_reset_watchdog_3v3_bus_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "-1.2", "1.2"
    .Yrange "20.8", "23.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

' --- Python: define submodule terminal ports ---
Pick.ClearAllPicks
Pick.AddEdge "-43.3", "0", "1.85", "-42.7", "0", "1.85"
Pick.AddEdge "-43.3", "0", "-0.25", "-42.7", "0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "1"
    .Type "SParameter"
    .Label "reset_watchdog_raw_input"
    .Impedance "1000"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "-43", "0", "1.85"
    .SetP2 "True", "-43", "0", "1.85"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "37.7", "0", "1.85", "38.3", "0", "1.85"
Pick.AddEdge "37.7", "0", "-0.25", "38.3", "0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "2"
    .Type "SParameter"
    .Label "reset_watchdog_logic_observe"
    .Impedance "1000"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "38", "0", "1.85"
    .SetP2 "True", "38", "0", "1.85"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "-0.3", "22", "1.85", "0.3", "22", "1.85"
Pick.AddEdge "-0.3", "22", "-0.25", "0.3", "22", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "3"
    .Type "SParameter"
    .Label "reset_watchdog_3v3_bus"
    .Impedance "10"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "0", "22", "1.85"
    .SetP2 "True", "0", "22", "1.85"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

' --- Python: set frequency-domain solver ---
ChangeSolverType "HF Frequency Domain"
Solver.FrequencyRange "0.001", "0.5"
FDSolver.Stimulation "All", "All"
FDSolver.MeshAdaptionTet "False"
FDSolver.OrderTet "Second"

End Sub
