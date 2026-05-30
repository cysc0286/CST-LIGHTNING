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
    .Name "mcu_i2c_master_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "-39.0", "-29.0"
    .Yrange "-6.0", "6.0"
    .Zrange "1.635", "3.135"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_i2c_master_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "-36.5", "-31.5"
    .Yrange "-3.0", "3.0"
    .Zrange "1.885", "2.085"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_i2c_master_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-40.550000000000004", "-39.65"
    .Yrange "-4.78", "-4.22"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_i2c_master_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-40.550000000000004", "-39.65"
    .Yrange "-1.78", "-1.22"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_i2c_master_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-40.550000000000004", "-39.65"
    .Yrange "1.22", "1.78"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_i2c_master_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-40.550000000000004", "-39.65"
    .Yrange "4.22", "4.78"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_i2c_master_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-28.349999999999998", "-27.45"
    .Yrange "-4.78", "-4.22"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_i2c_master_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-28.349999999999998", "-27.45"
    .Yrange "-1.78", "-1.22"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_i2c_master_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-28.349999999999998", "-27.45"
    .Yrange "1.22", "1.78"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_i2c_master_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-28.349999999999998", "-27.45"
    .Yrange "4.22", "4.78"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "sensor_branch_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "25.0", "35.0"
    .Yrange "-6.0", "6.0"
    .Zrange "1.635", "3.135"
    .Create
End With

With Brick
    .Reset
    .Name "sensor_branch_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "27.5", "32.5"
    .Yrange "-3.0", "3.0"
    .Zrange "1.885", "2.085"
    .Create
End With

With Brick
    .Reset
    .Name "sensor_branch_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "23.45", "24.349999999999998"
    .Yrange "-4.78", "-4.22"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "sensor_branch_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "23.45", "24.349999999999998"
    .Yrange "-1.78", "-1.22"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "sensor_branch_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "23.45", "24.349999999999998"
    .Yrange "1.22", "1.78"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "sensor_branch_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "23.45", "24.349999999999998"
    .Yrange "4.22", "4.78"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "sensor_branch_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "35.65", "36.550000000000004"
    .Yrange "-4.78", "-4.22"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "sensor_branch_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "35.65", "36.550000000000004"
    .Yrange "-1.78", "-1.22"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "sensor_branch_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "35.65", "36.550000000000004"
    .Yrange "1.22", "1.78"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "sensor_branch_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "35.65", "36.550000000000004"
    .Yrange "4.22", "4.78"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "sda_pullup_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "-5.75", "-4.25"
    .Yrange "13.0", "17.0"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "sda_pullup_cap_b"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-5.75", "-4.25"
    .Yrange "13.0", "13.55"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "sda_pullup_cap_t"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-5.75", "-4.25"
    .Yrange "16.45", "17.0"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "scl_pullup_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "4.25", "5.75"
    .Yrange "13.0", "17.0"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "scl_pullup_cap_b"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "4.25", "5.75"
    .Yrange "13.0", "13.55"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "scl_pullup_cap_t"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "4.25", "5.75"
    .Yrange "16.45", "17.0"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_tvs_array_body"
    .Component "Components"
    .Material "TVS_mold_compound"
    .Xrange "9.0", "15.0"
    .Yrange "-13.0", "-11.0"
    .Zrange "1.635", "2.535"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_tvs_array_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "9.0", "9.55"
    .Yrange "-13.0", "-11.0"
    .Zrange "1.635", "2.535"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_tvs_array_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "14.45", "15.0"
    .Yrange "-13.0", "-11.0"
    .Zrange "1.635", "2.535"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sda_line"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-29.275", "25.275"
    .Yrange "3.725", "4.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_scl_line"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-29.275", "25.275"
    .Yrange "-4.275", "-3.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "sda_to_pullup"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-5.275", "-4.725"
    .Yrange "3.725", "22.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "scl_to_pullup"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "4.725", "5.275"
    .Yrange "-4.275", "22.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_mcu_sda_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-28.275", "-27.725"
    .Yrange "3.725", "4.775"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_mcu_sda_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-28.5", "-27.299999999999997"
    .Yrange "4.0", "5.0"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sensor_sda_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "23.725", "24.275"
    .Yrange "3.725", "4.775"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sensor_sda_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "23.299999999999997", "24.5"
    .Yrange "4.0", "5.0"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_mcu_scl_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-28.275", "-27.725"
    .Yrange "-4.775", "-3.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_mcu_scl_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-28.5", "-27.299999999999997"
    .Yrange "-5.0", "-4.0"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sensor_scl_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "23.725", "24.275"
    .Yrange "-4.775", "-3.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sensor_scl_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "23.299999999999997", "24.5"
    .Yrange "-5.0", "-4.0"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "port_1_i2c_sda_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "23.8", "26.2"
    .Yrange "2.8", "5.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_1_i2c_sda_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "23.8", "26.2"
    .Yrange "2.8", "5.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_2_i2c_scl_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "23.8", "26.2"
    .Yrange "-5.2", "-2.8"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_2_i2c_scl_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "23.8", "26.2"
    .Yrange "-5.2", "-2.8"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_3_i2c_3v3_bus_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "-1.2", "1.2"
    .Yrange "20.8", "23.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_3_i2c_3v3_bus_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "-1.2", "1.2"
    .Yrange "20.8", "23.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

' --- Python: define submodule terminal ports ---
Pick.ClearAllPicks
Pick.AddEdge "24.7", "4", "1.85", "25.3", "4", "1.85"
Pick.AddEdge "24.7", "4", "-0.25", "25.3", "4", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "1"
    .Type "SParameter"
    .Label "i2c_sda"
    .Impedance "1000"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "25", "4", "1.85"
    .SetP2 "True", "25", "4", "1.85"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "24.7", "-4", "1.85", "25.3", "-4", "1.85"
Pick.AddEdge "24.7", "-4", "-0.25", "25.3", "-4", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "2"
    .Type "SParameter"
    .Label "i2c_scl"
    .Impedance "1000"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "25", "-4", "1.85"
    .SetP2 "True", "25", "-4", "1.85"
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
    .Label "i2c_3v3_bus"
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
