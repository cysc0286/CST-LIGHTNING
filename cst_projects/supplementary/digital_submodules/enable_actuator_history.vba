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
    .Name "command_decode_logic_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "-35.0", "-25.0"
    .Yrange "-2.0", "10.0"
    .Zrange "1.635", "3.135"
    .Create
End With

With Brick
    .Reset
    .Name "command_decode_logic_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "-32.5", "-27.5"
    .Yrange "1.0", "7.0"
    .Zrange "1.885", "2.085"
    .Create
End With

With Brick
    .Reset
    .Name "command_decode_logic_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-36.550000000000004", "-35.65"
    .Yrange "-0.78", "-0.21999999999999997"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "command_decode_logic_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-36.550000000000004", "-35.65"
    .Yrange "2.2199999999999998", "2.7800000000000002"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "command_decode_logic_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-36.550000000000004", "-35.65"
    .Yrange "5.22", "5.78"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "command_decode_logic_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-36.550000000000004", "-35.65"
    .Yrange "8.22", "8.78"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "command_decode_logic_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-24.349999999999998", "-23.45"
    .Yrange "-0.78", "-0.21999999999999997"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "command_decode_logic_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-24.349999999999998", "-23.45"
    .Yrange "2.2199999999999998", "2.7800000000000002"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "command_decode_logic_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-24.349999999999998", "-23.45"
    .Yrange "5.22", "5.78"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "command_decode_logic_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-24.349999999999998", "-23.45"
    .Yrange "8.22", "8.78"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "enable_latch_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "-13.0", "-3.0"
    .Yrange "-5.0", "5.0"
    .Zrange "1.635", "3.135"
    .Create
End With

With Brick
    .Reset
    .Name "enable_latch_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "-10.5", "-5.5"
    .Yrange "-2.5", "2.5"
    .Zrange "1.885", "2.085"
    .Create
End With

With Brick
    .Reset
    .Name "enable_latch_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-14.549999999999999", "-13.65"
    .Yrange "-4.03", "-3.4699999999999998"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "enable_latch_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-14.549999999999999", "-13.65"
    .Yrange "-1.53", "-0.97"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "enable_latch_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-14.549999999999999", "-13.65"
    .Yrange "0.97", "1.53"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "enable_latch_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-14.549999999999999", "-13.65"
    .Yrange "3.4699999999999998", "4.03"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "enable_latch_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-2.35", "-1.45"
    .Yrange "-4.03", "-3.4699999999999998"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "enable_latch_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-2.35", "-1.45"
    .Yrange "-1.53", "-0.97"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "enable_latch_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-2.35", "-1.45"
    .Yrange "0.97", "1.53"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "enable_latch_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-2.35", "-1.45"
    .Yrange "3.4699999999999998", "4.03"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "7.5", "16.5"
    .Yrange "-4.0", "4.0"
    .Zrange "1.635", "3.135"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "9.75", "14.25"
    .Yrange "-2.0", "2.0"
    .Zrange "1.885", "2.085"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "5.95", "6.8500000000000005"
    .Yrange "-3.2800000000000002", "-2.7199999999999998"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "5.95", "6.8500000000000005"
    .Yrange "-1.28", "-0.72"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "5.95", "6.8500000000000005"
    .Yrange "0.72", "1.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "5.95", "6.8500000000000005"
    .Yrange "2.7199999999999998", "3.2800000000000002"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "17.150000000000002", "18.05"
    .Yrange "-3.2800000000000002", "-2.7199999999999998"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "17.150000000000002", "18.05"
    .Yrange "-1.28", "-0.72"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "17.150000000000002", "18.05"
    .Yrange "0.72", "1.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "17.150000000000002", "18.05"
    .Yrange "2.7199999999999998", "3.2800000000000002"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "nmos_power_switch"
    .Component "Components"
    .Material "Epoxy_IC_black"
    .Xrange "27", "35"
    .Yrange "-6", "6"
    .Zrange "1.635", "3.435"
    .Create
End With

With Brick
    .Reset
    .Name "nmos_drain_source_equivalent"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "27", "35"
    .Yrange "-0.75", "0.75"
    .Zrange "1.6", "1.835"
    .Create
End With

With Brick
    .Reset
    .Name "nmos_gate_pad"
    .Component "ComponentMetals"
    .Material "Copper_finite_conductivity"
    .Xrange "26.1", "27.9"
    .Yrange "-0.9", "0.9"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "equivalent_actuator_load_body"
    .Component "Components"
    .Material "Ferrite_body"
    .Xrange "37.5", "46.5"
    .Yrange "-1.5", "1.5"
    .Zrange "1.635", "3.635"
    .Create
End With

With Brick
    .Reset
    .Name "equivalent_actuator_load_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "37.5", "38.05"
    .Yrange "-1.5", "1.5"
    .Zrange "1.635", "3.635"
    .Create
End With

With Brick
    .Reset
    .Name "equivalent_actuator_load_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "45.95", "46.5"
    .Yrange "-1.5", "1.5"
    .Zrange "1.635", "3.635"
    .Create
End With

With Brick
    .Reset
    .Name "arm_line_x"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-38.275", "-17.725"
    .Yrange "7.725", "8.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "arm_line_y"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-18.275", "-17.725"
    .Yrange "2.725", "8.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "arm_line_to_latch"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-18.275", "-12.725"
    .Yrange "2.725", "3.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmd_line_x"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-38.275", "-17.725"
    .Yrange "-0.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmd_line_y"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-18.275", "-17.725"
    .Yrange "-2.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmd_line_to_latch"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-18.275", "-12.725"
    .Yrange "-2.275", "-1.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "latch_to_driver"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-3.275", "8.275"
    .Yrange "-0.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "driver_to_gate"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "15.725", "27.275"
    .Yrange "-0.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "switch_to_load"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "34.4", "37.6"
    .Yrange "-0.6", "0.6"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "enable_latch_arm_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-13.275", "-12.725"
    .Yrange "2.225", "3.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "enable_latch_arm_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-14.7", "-13.5"
    .Yrange "2.0", "3.0"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "enable_latch_cmd_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-13.275", "-12.725"
    .Yrange "-2.775", "-1.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "enable_latch_cmd_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-14.7", "-13.5"
    .Yrange "-3.0", "-2.0"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "enable_latch_output_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-3.275", "-2.725"
    .Yrange "-1.525", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "enable_latch_output_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-2.5", "-1.2999999999999998"
    .Yrange "-1.75", "-0.75"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "driver_input_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "7.725", "8.275"
    .Yrange "-1.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "driver_input_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "5.800000000000001", "7.0"
    .Yrange "-1.5", "-0.5"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "driver_output_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "15.725", "16.275"
    .Yrange "-1.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "driver_output_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "17.0", "18.200000000000003"
    .Yrange "-1.5", "-0.5"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "port_1_enable_arm_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "-39.2", "-36.8"
    .Yrange "6.8", "9.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_1_enable_arm_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "-39.2", "-36.8"
    .Yrange "6.8", "9.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_2_enable_cmd_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "-39.2", "-36.8"
    .Yrange "-1.2", "1.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_2_enable_cmd_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "-39.2", "-36.8"
    .Yrange "-1.2", "1.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_3_driver_gate_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "25.8", "28.2"
    .Yrange "-1.2", "1.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_3_driver_gate_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "25.8", "28.2"
    .Yrange "-1.2", "1.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_4_actuator_load_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "40.8", "43.2"
    .Yrange "-1.2", "1.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_4_actuator_load_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "40.8", "43.2"
    .Yrange "-1.2", "1.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

' --- Python: define submodule terminal ports ---
Pick.ClearAllPicks
Pick.AddEdge "-38.3", "8", "1.85", "-37.7", "8", "1.85"
Pick.AddEdge "-38.3", "8", "-0.25", "-37.7", "8", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "1"
    .Type "SParameter"
    .Label "enable_arm"
    .Impedance "1000"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "-38", "8", "1.85"
    .SetP2 "True", "-38", "8", "1.85"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "-38.3", "0", "1.85", "-37.7", "0", "1.85"
Pick.AddEdge "-38.3", "0", "-0.25", "-37.7", "0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "2"
    .Type "SParameter"
    .Label "enable_cmd"
    .Impedance "1000"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "-38", "0", "1.85"
    .SetP2 "True", "-38", "0", "1.85"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "26.7", "0", "1.85", "27.3", "0", "1.85"
Pick.AddEdge "26.7", "0", "-0.25", "27.3", "0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "3"
    .Type "SParameter"
    .Label "driver_gate"
    .Impedance "1000"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "27", "0", "1.85"
    .SetP2 "True", "27", "0", "1.85"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "41.7", "0", "1.85", "42.3", "0", "1.85"
Pick.AddEdge "41.7", "0", "-0.25", "42.3", "0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "4"
    .Type "SParameter"
    .Label "actuator_load"
    .Impedance "50"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "42", "0", "1.85"
    .SetP2 "True", "42", "0", "1.85"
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
