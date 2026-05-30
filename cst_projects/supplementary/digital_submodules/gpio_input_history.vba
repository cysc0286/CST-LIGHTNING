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
    .Name "input_connector"
    .Component "Connectors"
    .Material "Connector_plastic"
    .Xrange "-43", "-39"
    .Yrange "-5", "5"
    .Zrange "1.635", "5.135"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_in_pad"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "-44.1", "-41.9"
    .Yrange "-0.7", "0.7"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "series_resistor_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "-30.0", "-26.0"
    .Yrange "-0.75", "0.75"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "series_resistor_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-30.0", "-29.45"
    .Yrange "-0.75", "0.75"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "series_resistor_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-26.55", "-26.0"
    .Yrange "-0.75", "0.75"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "input_tvs_body"
    .Component "Components"
    .Material "TVS_mold_compound"
    .Xrange "-34.75", "-33.25"
    .Yrange "-10.0", "-6.0"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "input_tvs_cap_b"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-34.75", "-33.25"
    .Yrange "-10.0", "-9.45"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "input_tvs_cap_t"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-34.75", "-33.25"
    .Yrange "-6.55", "-6.0"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_buffer_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "-13.0", "-3.0"
    .Yrange "3.0", "11.0"
    .Zrange "1.635", "3.135"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_buffer_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "-10.5", "-5.5"
    .Yrange "5.0", "9.0"
    .Zrange "1.885", "2.085"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_buffer_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-14.549999999999999", "-13.65"
    .Yrange "3.7199999999999998", "4.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_buffer_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-14.549999999999999", "-13.65"
    .Yrange "5.72", "6.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_buffer_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-14.549999999999999", "-13.65"
    .Yrange "7.72", "8.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_buffer_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-14.549999999999999", "-13.65"
    .Yrange "9.72", "10.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_buffer_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-2.35", "-1.45"
    .Yrange "3.7199999999999998", "4.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_buffer_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-2.35", "-1.45"
    .Yrange "5.72", "6.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_buffer_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-2.35", "-1.45"
    .Yrange "7.72", "8.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_buffer_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-2.35", "-1.45"
    .Yrange "9.72", "10.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_buffer_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "-13.0", "-3.0"
    .Yrange "-12.0", "-4.0"
    .Zrange "1.635", "3.135"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_buffer_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "-10.5", "-5.5"
    .Yrange "-10.0", "-6.0"
    .Zrange "1.885", "2.085"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_buffer_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-14.549999999999999", "-13.65"
    .Yrange "-11.28", "-10.72"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_buffer_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-14.549999999999999", "-13.65"
    .Yrange "-9.28", "-8.72"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_buffer_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-14.549999999999999", "-13.65"
    .Yrange "-7.28", "-6.72"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_buffer_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-14.549999999999999", "-13.65"
    .Yrange "-5.28", "-4.72"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_buffer_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-2.35", "-1.45"
    .Yrange "-11.28", "-10.72"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_buffer_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-2.35", "-1.45"
    .Yrange "-9.28", "-8.72"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_buffer_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-2.35", "-1.45"
    .Yrange "-7.28", "-6.72"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_buffer_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-2.35", "-1.45"
    .Yrange "-5.28", "-4.72"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "raw_gpio_line"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-43.275", "-29.725"
    .Yrange "-0.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "after_series_to_split"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-26.275", "-17.725"
    .Yrange "-0.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_branch_x"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-18.275", "-17.725"
    .Yrange "-0.275", "7.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_branch_y"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-18.275", "-12.725"
    .Yrange "6.725", "7.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_branch_x"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-18.275", "-17.725"
    .Yrange "-8.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_branch_y"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-18.275", "-12.725"
    .Yrange "-8.275", "-7.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_out"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-3.275", "22.275"
    .Yrange "6.725", "7.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_out"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-3.275", "22.275"
    .Yrange "-8.275", "-7.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-14.175", "-13.625"
    .Yrange "5.725", "7.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-14.7", "-13.5"
    .Yrange "5.5", "6.5"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_output_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-2.275", "-1.725"
    .Yrange "5.725", "7.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_output_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-2.5", "-1.2999999999999998"
    .Yrange "5.5", "6.5"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-14.175", "-13.625"
    .Yrange "-9.275", "-7.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-14.7", "-13.5"
    .Yrange "-9.5", "-8.5"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_output_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-2.275", "-1.725"
    .Yrange "-9.275", "-7.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_output_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-2.5", "-1.2999999999999998"
    .Yrange "-9.5", "-8.5"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "port_1_gpio_raw_input_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "-44.2", "-41.8"
    .Yrange "-1.2", "1.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_1_gpio_raw_input_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "-44.2", "-41.8"
    .Yrange "-1.2", "1.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_2_ttl_input_node_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "-14.2", "-11.8"
    .Yrange "5.8", "8.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_2_ttl_input_node_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "-14.2", "-11.8"
    .Yrange "5.8", "8.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_3_cmos_input_node_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "-14.2", "-11.8"
    .Yrange "-9.2", "-6.8"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_3_cmos_input_node_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "-14.2", "-11.8"
    .Yrange "-9.2", "-6.8"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_4_gpio_3v3_bus_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "-1.2", "1.2"
    .Yrange "20.8", "23.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_4_gpio_3v3_bus_bottom_ground_pad"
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
    .Label "gpio_raw_input"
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
Pick.AddEdge "-13.3", "7", "1.85", "-12.7", "7", "1.85"
Pick.AddEdge "-13.3", "7", "-0.25", "-12.7", "7", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "2"
    .Type "SParameter"
    .Label "ttl_input_node"
    .Impedance "1000"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "-13", "7", "1.85"
    .SetP2 "True", "-13", "7", "1.85"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "-13.3", "-8", "1.85", "-12.7", "-8", "1.85"
Pick.AddEdge "-13.3", "-8", "-0.25", "-12.7", "-8", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "3"
    .Type "SParameter"
    .Label "cmos_input_node"
    .Impedance "1000"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "-13", "-8", "1.85"
    .SetP2 "True", "-13", "-8", "1.85"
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
    .PortNumber "4"
    .Type "SParameter"
    .Label "gpio_3v3_bus"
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
