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

' --- Python: define digital PCB materials ---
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
    .XminSpace "30"
    .XmaxSpace "30"
    .YminSpace "30"
    .YmaxSpace "30"
    .ZminSpace "25"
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

' --- Python: create resized vented enclosure ---
With Brick
    .Reset
    .Name "bottom"
    .Component "Chassis"
    .Material "PEC"
    .Xrange "-100.0", "100.0"
    .Yrange "-70.0", "70.0"
    .Zrange "-14.0", "-12.5"
    .Create
End With

With Brick
    .Reset
    .Name "top"
    .Component "Chassis"
    .Material "PEC"
    .Xrange "-100.0", "100.0"
    .Yrange "-70.0", "70.0"
    .Zrange "70.5", "72.0"
    .Create
End With

With Brick
    .Reset
    .Name "left"
    .Component "Chassis"
    .Material "PEC"
    .Xrange "-100.0", "100.0"
    .Yrange "-70.0", "-68.5"
    .Zrange "-14.0", "72.0"
    .Create
End With

With Brick
    .Reset
    .Name "right"
    .Component "Chassis"
    .Material "PEC"
    .Xrange "-100.0", "100.0"
    .Yrange "68.5", "70.0"
    .Zrange "-14.0", "72.0"
    .Create
End With

With Brick
    .Reset
    .Name "back"
    .Component "Chassis"
    .Material "PEC"
    .Xrange "-100.0", "-98.5"
    .Yrange "-70.0", "70.0"
    .Zrange "-14.0", "72.0"
    .Create
End With

With Brick
    .Reset
    .Name "front"
    .Component "Chassis"
    .Material "PEC"
    .Xrange "98.5", "100.0"
    .Yrange "-70.0", "70.0"
    .Zrange "-14.0", "72.0"
    .Create
End With

With Brick
    .Reset
    .Name "front_slot_cut_1"
    .Component "CutTools"
    .Material "Vacuum"
    .Xrange "97.0", "101.0"
    .Yrange "-36.0", "-28.0"
    .Zrange "18.0", "46.0"
    .Create
End With

Solid.Subtract "Chassis:front", "CutTools:front_slot_cut_1"

With Brick
    .Reset
    .Name "front_slot_cut_2"
    .Component "CutTools"
    .Material "Vacuum"
    .Xrange "97.0", "101.0"
    .Yrange "-20.0", "-12.0"
    .Zrange "18.0", "46.0"
    .Create
End With

Solid.Subtract "Chassis:front", "CutTools:front_slot_cut_2"

With Brick
    .Reset
    .Name "front_slot_cut_3"
    .Component "CutTools"
    .Material "Vacuum"
    .Xrange "97.0", "101.0"
    .Yrange "-4.0", "4.0"
    .Zrange "18.0", "46.0"
    .Create
End With

Solid.Subtract "Chassis:front", "CutTools:front_slot_cut_3"

With Brick
    .Reset
    .Name "front_slot_cut_4"
    .Component "CutTools"
    .Material "Vacuum"
    .Xrange "97.0", "101.0"
    .Yrange "12.0", "20.0"
    .Zrange "18.0", "46.0"
    .Create
End With

Solid.Subtract "Chassis:front", "CutTools:front_slot_cut_4"

With Brick
    .Reset
    .Name "front_slot_cut_5"
    .Component "CutTools"
    .Material "Vacuum"
    .Xrange "97.0", "101.0"
    .Yrange "28.0", "36.0"
    .Zrange "18.0", "46.0"
    .Create
End With

Solid.Subtract "Chassis:front", "CutTools:front_slot_cut_5"

' --- Python: create full digital PCB inside enclosure ---
With Brick
    .Reset
    .Name "substrate"
    .Component "PCB"
    .Material "FR4_woven_epoxy"
    .Xrange "-80.0", "80.0"
    .Yrange "-50.0", "50.0"
    .Zrange "0.0", "1.6"
    .Create
End With

With Brick
    .Reset
    .Name "bottom_ground"
    .Component "BottomCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-80.0", "80.0"
    .Yrange "-50.0", "50.0"
    .Zrange "-0.12", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "top_3v3_bus"
    .Component "PowerCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-72.6", "72.6"
    .Yrange "41.4", "42.6"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "top_gnd_bus"
    .Component "PowerCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-72.6", "72.6"
    .Yrange "-42.6", "-41.4"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_conn_housing"
    .Component "Connectors"
    .Material "Connector_plastic"
    .Xrange "-74.5", "-69.5"
    .Yrange "22.0", "32.0"
    .Zrange "1.7200000000000002", "5.720000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_conn_pad_1"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "-73.0", "-71.0"
    .Yrange "23.4", "24.6"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_conn_pin_1"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "-72.35", "-71.65"
    .Yrange "23.65", "24.35"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_conn_pad_2"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "-73.0", "-71.0"
    .Yrange "25.4", "26.6"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_conn_pin_2"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "-72.35", "-71.65"
    .Yrange "25.65", "26.35"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_conn_pad_3"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "-73.0", "-71.0"
    .Yrange "27.4", "28.6"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_conn_pin_3"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "-72.35", "-71.65"
    .Yrange "27.65", "28.35"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_conn_pad_4"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "-73.0", "-71.0"
    .Yrange "29.4", "30.6"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_conn_pin_4"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "-72.35", "-71.65"
    .Yrange "29.65", "30.35"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_74ls14_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "-50.5", "-41.5"
    .Yrange "26.5", "33.5"
    .Zrange "1.7200000000000002", "3.22"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_74ls14_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "-48.25", "-43.75"
    .Yrange "28.25", "31.75"
    .Zrange "1.9700000000000002", "2.1700000000000004"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_74ls14_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-52.050000000000004", "-51.15"
    .Yrange "27.095", "27.655"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_74ls14_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-52.050000000000004", "-51.15"
    .Yrange "28.845", "29.405"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_74ls14_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-52.050000000000004", "-51.15"
    .Yrange "30.595", "31.155"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_74ls14_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-52.050000000000004", "-51.15"
    .Yrange "32.345", "32.905"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_74ls14_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-40.85", "-39.949999999999996"
    .Yrange "27.095", "27.655"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_74ls14_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-40.85", "-39.949999999999996"
    .Yrange "28.845", "29.405"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_74ls14_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-40.85", "-39.949999999999996"
    .Yrange "30.595", "31.155"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "ttl_input_74ls14_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-40.85", "-39.949999999999996"
    .Yrange "32.345", "32.905"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_74hc14_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "-50.5", "-41.5"
    .Yrange "13.5", "20.5"
    .Zrange "1.7200000000000002", "3.22"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_74hc14_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "-48.25", "-43.75"
    .Yrange "15.25", "18.75"
    .Zrange "1.9700000000000002", "2.1700000000000004"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_74hc14_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-52.050000000000004", "-51.15"
    .Yrange "14.095", "14.655"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_74hc14_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-52.050000000000004", "-51.15"
    .Yrange "15.845", "16.405"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_74hc14_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-52.050000000000004", "-51.15"
    .Yrange "17.595", "18.155"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_74hc14_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-52.050000000000004", "-51.15"
    .Yrange "19.345", "19.905"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_74hc14_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-40.85", "-39.949999999999996"
    .Yrange "14.095", "14.655"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_74hc14_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-40.85", "-39.949999999999996"
    .Yrange "15.845", "16.405"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_74hc14_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-40.85", "-39.949999999999996"
    .Yrange "17.595", "18.155"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "cmos_input_74hc14_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-40.85", "-39.949999999999996"
    .Yrange "19.345", "19.905"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_r_series_ttl_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "-61.0", "-57.0"
    .Yrange "29.25", "30.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_r_series_ttl_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-61.0", "-60.45"
    .Yrange "29.25", "30.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_r_series_ttl_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-57.55", "-57.0"
    .Yrange "29.25", "30.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_r_series_cmos_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "-61.0", "-57.0"
    .Yrange "16.25", "17.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_r_series_cmos_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-61.0", "-60.45"
    .Yrange "16.25", "17.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_r_series_cmos_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-57.55", "-57.0"
    .Yrange "16.25", "17.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_tvs_body"
    .Component "Components"
    .Material "TVS_mold_compound"
    .Xrange "-64.75", "-63.25"
    .Yrange "19.0", "23.0"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_tvs_cap_b"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-64.75", "-63.25"
    .Yrange "19.0", "19.55"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_tvs_cap_t"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-64.75", "-63.25"
    .Yrange "22.45", "23.0"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_ttl_in"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-72.275", "-60.725"
    .Yrange "29.725", "30.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_ttl_after_r"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-57.275", "-50.725"
    .Yrange "29.725", "30.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_cmos_in"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-72.275", "-65.725"
    .Yrange "25.725", "26.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_cmos_drop"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-66.275", "-65.725"
    .Yrange "16.725", "26.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_cmos_to_r"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-66.275", "-60.725"
    .Yrange "16.725", "17.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_cmos_after_r"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-57.275", "-50.725"
    .Yrange "16.725", "17.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_ttl_out"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-41.275", "-31.725"
    .Yrange "29.725", "30.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "gpio_cmos_out"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-41.275", "-31.725"
    .Yrange "16.725", "17.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_side_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "-12.0", "-2.0"
    .Yrange "22.5", "35.5"
    .Zrange "1.7200000000000002", "3.22"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_side_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "-9.5", "-4.5"
    .Yrange "25.75", "32.25"
    .Zrange "1.9700000000000002", "2.1700000000000004"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_side_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-13.549999999999999", "-12.65"
    .Yrange "23.30333333333333", "23.863333333333333"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_side_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-13.549999999999999", "-12.65"
    .Yrange "25.47", "26.03"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_side_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-13.549999999999999", "-12.65"
    .Yrange "27.636666666666667", "28.19666666666667"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_side_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-13.549999999999999", "-12.65"
    .Yrange "29.80333333333333", "30.363333333333333"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_side_pin_l5"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-13.549999999999999", "-12.65"
    .Yrange "31.97", "32.53"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_side_pin_l6"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-13.549999999999999", "-12.65"
    .Yrange "34.13666666666666", "34.696666666666665"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_side_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-1.3499999999999999", "-0.4499999999999999"
    .Yrange "23.30333333333333", "23.863333333333333"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_side_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-1.3499999999999999", "-0.4499999999999999"
    .Yrange "25.47", "26.03"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_side_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-1.3499999999999999", "-0.4499999999999999"
    .Yrange "27.636666666666667", "28.19666666666667"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_side_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-1.3499999999999999", "-0.4499999999999999"
    .Yrange "29.80333333333333", "30.363333333333333"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_side_pin_r5"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-1.3499999999999999", "-0.4499999999999999"
    .Yrange "31.97", "32.53"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_side_pin_r6"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-1.3499999999999999", "-0.4499999999999999"
    .Yrange "34.13666666666666", "34.696666666666665"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_side_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "21.0", "31.0"
    .Yrange "22.5", "35.5"
    .Zrange "1.7200000000000002", "3.22"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_side_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "23.5", "28.5"
    .Yrange "25.75", "32.25"
    .Zrange "1.9700000000000002", "2.1700000000000004"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_side_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "19.45", "20.349999999999998"
    .Yrange "23.30333333333333", "23.863333333333333"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_side_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "19.45", "20.349999999999998"
    .Yrange "25.47", "26.03"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_side_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "19.45", "20.349999999999998"
    .Yrange "27.636666666666667", "28.19666666666667"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_side_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "19.45", "20.349999999999998"
    .Yrange "29.80333333333333", "30.363333333333333"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_side_pin_l5"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "19.45", "20.349999999999998"
    .Yrange "31.97", "32.53"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_side_pin_l6"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "19.45", "20.349999999999998"
    .Yrange "34.13666666666666", "34.696666666666665"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_side_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "31.650000000000002", "32.550000000000004"
    .Yrange "23.30333333333333", "23.863333333333333"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_side_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "31.650000000000002", "32.550000000000004"
    .Yrange "25.47", "26.03"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_side_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "31.650000000000002", "32.550000000000004"
    .Yrange "27.636666666666667", "28.19666666666667"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_side_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "31.650000000000002", "32.550000000000004"
    .Yrange "29.80333333333333", "30.363333333333333"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_side_pin_r5"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "31.650000000000002", "32.550000000000004"
    .Yrange "31.97", "32.53"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_side_pin_r6"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "31.650000000000002", "32.550000000000004"
    .Yrange "34.13666666666666", "34.696666666666665"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_conn_housing"
    .Component "Connectors"
    .Material "Connector_plastic"
    .Xrange "43.5", "48.5"
    .Yrange "22.75", "35.25"
    .Zrange "1.7200000000000002", "5.720000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_conn_pad_1"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "45.0", "47.0"
    .Yrange "24.4", "25.6"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_conn_pin_1"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "45.65", "46.35"
    .Yrange "24.65", "25.35"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_conn_pad_2"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "45.0", "47.0"
    .Yrange "26.4", "27.6"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_conn_pin_2"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "45.65", "46.35"
    .Yrange "26.65", "27.35"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_conn_pad_3"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "45.0", "47.0"
    .Yrange "28.4", "29.6"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_conn_pin_3"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "45.65", "46.35"
    .Yrange "28.65", "29.35"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_conn_pad_4"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "45.0", "47.0"
    .Yrange "30.4", "31.6"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_conn_pin_4"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "45.65", "46.35"
    .Yrange "30.65", "31.35"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_conn_pad_5"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "45.0", "47.0"
    .Yrange "32.4", "33.6"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_payload_conn_pin_5"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "45.65", "46.35"
    .Yrange "32.65", "33.35"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "spi_cs_series_r_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "5.0", "9.0"
    .Yrange "30.25", "31.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "spi_cs_series_r_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "5.0", "5.55"
    .Yrange "30.25", "31.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "spi_cs_series_r_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "8.45", "9.0"
    .Yrange "30.25", "31.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "spi_cs_mcu"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-2.275", "5.275"
    .Yrange "30.725", "31.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_cs_payload"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "8.725", "21.275"
    .Yrange "30.725", "31.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_cs_to_conn"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "30.725", "46.275"
    .Yrange "30.725", "31.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_sck_series_r_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "5.0", "9.0"
    .Yrange "26.25", "27.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "spi_sck_series_r_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "5.0", "5.55"
    .Yrange "26.25", "27.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "spi_sck_series_r_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "8.45", "9.0"
    .Yrange "26.25", "27.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "spi_sck_mcu"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-2.275", "5.275"
    .Yrange "26.725", "27.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_sck_payload"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "8.725", "21.275"
    .Yrange "26.725", "27.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_sck_to_conn"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "30.725", "46.275"
    .Yrange "26.725", "27.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mosi_series_r_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "5.0", "9.0"
    .Yrange "22.25", "23.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mosi_series_r_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "5.0", "5.55"
    .Yrange "22.25", "23.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mosi_series_r_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "8.45", "9.0"
    .Yrange "22.25", "23.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mosi_mcu"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-2.275", "5.275"
    .Yrange "22.725", "23.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mosi_payload"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "8.725", "21.275"
    .Yrange "22.725", "23.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mosi_to_conn"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "30.725", "46.275"
    .Yrange "22.725", "23.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_miso_series_r_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "5.0", "9.0"
    .Yrange "18.25", "19.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "spi_miso_series_r_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "5.0", "5.55"
    .Yrange "18.25", "19.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "spi_miso_series_r_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "8.45", "9.0"
    .Yrange "18.25", "19.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "spi_miso_mcu"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-2.275", "5.275"
    .Yrange "18.725", "19.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_miso_payload"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "8.725", "21.275"
    .Yrange "18.725", "19.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_miso_to_conn"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "30.725", "46.275"
    .Yrange "18.725", "19.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_tvs_array_body"
    .Component "Components"
    .Material "TVS_mold_compound"
    .Xrange "11.0", "17.0"
    .Yrange "14.0", "16.0"
    .Zrange "1.7200000000000002", "2.62"
    .Create
End With

With Brick
    .Reset
    .Name "spi_tvs_array_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "11.0", "11.55"
    .Yrange "14.0", "16.0"
    .Zrange "1.7200000000000002", "2.62"
    .Create
End With

With Brick
    .Reset
    .Name "spi_tvs_array_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "16.45", "17.0"
    .Yrange "14.0", "16.0"
    .Zrange "1.7200000000000002", "2.62"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_mcu_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "37.5", "46.5"
    .Yrange "26.0", "34.0"
    .Zrange "1.7200000000000002", "3.22"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_mcu_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "39.75", "44.25"
    .Yrange "28.0", "32.0"
    .Zrange "1.9700000000000002", "2.1700000000000004"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_mcu_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "35.949999999999996", "36.85"
    .Yrange "26.72", "27.28"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_mcu_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "35.949999999999996", "36.85"
    .Yrange "28.72", "29.28"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_mcu_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "35.949999999999996", "36.85"
    .Yrange "30.72", "31.28"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_mcu_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "35.949999999999996", "36.85"
    .Yrange "32.72", "33.28"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_mcu_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "47.15", "48.050000000000004"
    .Yrange "26.72", "27.28"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_mcu_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "47.15", "48.050000000000004"
    .Yrange "28.72", "29.28"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_mcu_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "47.15", "48.050000000000004"
    .Yrange "30.72", "31.28"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_mcu_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "47.15", "48.050000000000004"
    .Yrange "32.72", "33.28"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sensor_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "65.0", "73.0"
    .Yrange "26.0", "34.0"
    .Zrange "1.7200000000000002", "3.22"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sensor_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "67.0", "71.0"
    .Yrange "28.0", "32.0"
    .Zrange "1.9700000000000002", "2.1700000000000004"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sensor_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "63.449999999999996", "64.35"
    .Yrange "26.72", "27.28"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sensor_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "63.449999999999996", "64.35"
    .Yrange "28.72", "29.28"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sensor_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "63.449999999999996", "64.35"
    .Yrange "30.72", "31.28"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sensor_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "63.449999999999996", "64.35"
    .Yrange "32.72", "33.28"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sensor_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "73.64999999999999", "74.55"
    .Yrange "26.72", "27.28"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sensor_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "73.64999999999999", "74.55"
    .Yrange "28.72", "29.28"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sensor_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "73.64999999999999", "74.55"
    .Yrange "30.72", "31.28"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sensor_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "73.64999999999999", "74.55"
    .Yrange "32.72", "33.28"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sda_pullup_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "54.25", "55.75"
    .Yrange "35.0", "39.0"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sda_pullup_cap_b"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "54.25", "55.75"
    .Yrange "35.0", "35.55"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sda_pullup_cap_t"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "54.25", "55.75"
    .Yrange "38.45", "39.0"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_scl_pullup_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "59.25", "60.75"
    .Yrange "35.0", "39.0"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_scl_pullup_cap_b"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "59.25", "60.75"
    .Yrange "35.0", "35.55"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_scl_pullup_cap_t"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "59.25", "60.75"
    .Yrange "38.45", "39.0"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_bus_tvs_body"
    .Component "Components"
    .Material "TVS_mold_compound"
    .Xrange "61.0", "65.0"
    .Yrange "19.25", "20.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_bus_tvs_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "61.0", "61.55"
    .Yrange "19.25", "20.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_bus_tvs_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "64.45", "65.0"
    .Yrange "19.25", "20.75"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sda"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "46.725", "65.275"
    .Yrange "31.725", "32.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_scl"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "46.725", "65.275"
    .Yrange "27.725", "28.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_sda_pull"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "54.725", "55.275"
    .Yrange "34.725", "42.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "i2c_scl_pull"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "59.725", "60.275"
    .Yrange "34.725", "42.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_conn_housing"
    .Component "Connectors"
    .Material "Connector_plastic"
    .Xrange "-74.5", "-69.5"
    .Yrange "-20.75", "-13.25"
    .Zrange "1.7200000000000002", "5.720000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "reset_conn_pad_1"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "-73.0", "-71.0"
    .Yrange "-19.6", "-18.4"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_conn_pin_1"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "-72.35", "-71.65"
    .Yrange "-19.35", "-18.65"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "reset_conn_pad_2"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "-73.0", "-71.0"
    .Yrange "-17.6", "-16.4"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_conn_pin_2"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "-72.35", "-71.65"
    .Yrange "-17.35", "-16.65"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "reset_conn_pad_3"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "-73.0", "-71.0"
    .Yrange "-15.6", "-14.4"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_conn_pin_3"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "-72.35", "-71.65"
    .Yrange "-15.35", "-14.65"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "reset_pullup_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "-60.75", "-59.25"
    .Yrange "-10.0", "-6.0"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "reset_pullup_cap_b"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-60.75", "-59.25"
    .Yrange "-10.0", "-9.45"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "reset_pullup_cap_t"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-60.75", "-59.25"
    .Yrange "-6.55", "-6.0"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "reset_cap_body"
    .Component "Components"
    .Material "MLCC_ceramic"
    .Xrange "-55.75", "-54.25"
    .Yrange "-19.0", "-15.0"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "reset_cap_cap_b"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-55.75", "-54.25"
    .Yrange "-19.0", "-18.45"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "reset_cap_cap_t"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-55.75", "-54.25"
    .Yrange "-15.55", "-15.0"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "-47.0", "-39.0"
    .Yrange "-20.5", "-13.5"
    .Zrange "1.7200000000000002", "3.22"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "-45.0", "-41.0"
    .Yrange "-18.75", "-15.25"
    .Zrange "1.9700000000000002", "2.1700000000000004"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-48.550000000000004", "-47.65"
    .Yrange "-19.905", "-19.345"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-48.550000000000004", "-47.65"
    .Yrange "-18.155", "-17.595"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-48.550000000000004", "-47.65"
    .Yrange "-16.405", "-15.845"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-48.550000000000004", "-47.65"
    .Yrange "-14.655", "-14.095"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-38.35", "-37.449999999999996"
    .Yrange "-19.905", "-19.345"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-38.35", "-37.449999999999996"
    .Yrange "-18.155", "-17.595"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-38.35", "-37.449999999999996"
    .Yrange "-16.405", "-15.845"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-38.35", "-37.449999999999996"
    .Yrange "-14.655", "-14.095"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "-29.0", "-21.0"
    .Yrange "-20.5", "-13.5"
    .Zrange "1.7200000000000002", "3.22"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "-27.0", "-23.0"
    .Yrange "-18.75", "-15.25"
    .Zrange "1.9700000000000002", "2.1700000000000004"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-30.55", "-29.650000000000002"
    .Yrange "-19.905", "-19.345"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-30.55", "-29.650000000000002"
    .Yrange "-18.155", "-17.595"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-30.55", "-29.650000000000002"
    .Yrange "-16.405", "-15.845"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-30.55", "-29.650000000000002"
    .Yrange "-14.655", "-14.095"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-20.349999999999998", "-19.45"
    .Yrange "-19.905", "-19.345"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-20.349999999999998", "-19.45"
    .Yrange "-18.155", "-17.595"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-20.349999999999998", "-19.45"
    .Yrange "-16.405", "-15.845"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "watchdog_timer_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-20.349999999999998", "-19.45"
    .Yrange "-14.655", "-14.095"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_input_line"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-72.275", "-57.725"
    .Yrange "-17.275", "-16.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_rc_to_supervisor"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-53.275", "-46.725"
    .Yrange "-17.275", "-16.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_supervisor_to_wdog"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-39.275", "-28.725"
    .Yrange "-17.275", "-16.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_out"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-21.275", "-9.725"
    .Yrange "-17.275", "-16.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "reset_pull_to_3v3"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-60.275", "-59.725"
    .Yrange "-10.275", "42.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "enable_logic_latch_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "-8.0", "2.0"
    .Yrange "-22.5", "-13.5"
    .Zrange "1.7200000000000002", "3.22"
    .Create
End With

With Brick
    .Reset
    .Name "enable_logic_latch_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "-5.5", "-0.5"
    .Yrange "-20.25", "-15.75"
    .Zrange "1.9700000000000002", "2.1700000000000004"
    .Create
End With

With Brick
    .Reset
    .Name "enable_logic_latch_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-9.549999999999999", "-8.65"
    .Yrange "-21.655", "-21.095"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "enable_logic_latch_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-9.549999999999999", "-8.65"
    .Yrange "-19.405", "-18.845"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "enable_logic_latch_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-9.549999999999999", "-8.65"
    .Yrange "-17.155", "-16.595"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "enable_logic_latch_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-9.549999999999999", "-8.65"
    .Yrange "-14.905", "-14.345"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "enable_logic_latch_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "2.65", "3.5500000000000003"
    .Yrange "-21.655", "-21.095"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "enable_logic_latch_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "2.65", "3.5500000000000003"
    .Yrange "-19.405", "-18.845"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "enable_logic_latch_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "2.65", "3.5500000000000003"
    .Yrange "-17.155", "-16.595"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "enable_logic_latch_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "2.65", "3.5500000000000003"
    .Yrange "-14.905", "-14.345"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "12.0", "20.0"
    .Yrange "-21.5", "-14.5"
    .Zrange "1.7200000000000002", "3.22"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "14.0", "18.0"
    .Yrange "-19.75", "-16.25"
    .Zrange "1.9700000000000002", "2.1700000000000004"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "10.450000000000001", "11.35"
    .Yrange "-20.905", "-20.345"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "10.450000000000001", "11.35"
    .Yrange "-19.155", "-18.595"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "10.450000000000001", "11.35"
    .Yrange "-17.405", "-16.845"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "10.450000000000001", "11.35"
    .Yrange "-15.655", "-15.095"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "20.650000000000002", "21.55"
    .Yrange "-20.905", "-20.345"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "20.650000000000002", "21.55"
    .Yrange "-19.155", "-18.595"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "20.650000000000002", "21.55"
    .Yrange "-17.405", "-16.845"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_driver_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "20.650000000000002", "21.55"
    .Yrange "-15.655", "-15.095"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "nmos_power_package"
    .Component "Components"
    .Material "Epoxy_IC_black"
    .Xrange "29", "36"
    .Yrange "-23", "-13"
    .Zrange "1.7200000000000002", "3.5200000000000005"
    .Create
End With

With Brick
    .Reset
    .Name "nmos_drain_tab"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "36", "41"
    .Yrange "-21", "-15"
    .Zrange "1.7200000000000002", "2.0700000000000003"
    .Create
End With

With Brick
    .Reset
    .Name "actuator_load_body"
    .Component "Components"
    .Material "Ferrite_body"
    .Xrange "50.5", "59.5"
    .Yrange "-19.5", "-16.5"
    .Zrange "1.7200000000000002", "3.72"
    .Create
End With

With Brick
    .Reset
    .Name "actuator_load_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "50.5", "51.05"
    .Yrange "-19.5", "-16.5"
    .Zrange "1.7200000000000002", "3.72"
    .Create
End With

With Brick
    .Reset
    .Name "actuator_load_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "58.95", "59.5"
    .Yrange "-19.5", "-16.5"
    .Zrange "1.7200000000000002", "3.72"
    .Create
End With

With Brick
    .Reset
    .Name "actuator_conn_housing"
    .Component "Connectors"
    .Material "Connector_plastic"
    .Xrange "69.5", "74.5"
    .Yrange "-21.75", "-14.25"
    .Zrange "1.7200000000000002", "5.720000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "actuator_conn_pad_1"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "71.0", "73.0"
    .Yrange "-20.6", "-19.4"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "actuator_conn_pin_1"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "71.65", "72.35"
    .Yrange "-20.35", "-19.65"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "actuator_conn_pad_2"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "71.0", "73.0"
    .Yrange "-18.6", "-17.4"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "actuator_conn_pin_2"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "71.65", "72.35"
    .Yrange "-18.35", "-17.65"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "actuator_conn_pad_3"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "71.0", "73.0"
    .Yrange "-16.6", "-15.4"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "actuator_conn_pin_3"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "71.65", "72.35"
    .Yrange "-16.35", "-15.65"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "enable_to_driver"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "1.725", "12.275"
    .Yrange "-18.275", "-17.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "driver_to_gate"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "19.725", "29.275"
    .Yrange "-18.275", "-17.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "mosfet_to_load"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "40.4", "50.6"
    .Yrange "-18.6", "-17.4"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "load_to_conn"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "59.4", "72.6"
    .Yrange "-18.6", "-17.4"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "actuator_power_feed"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "54.4", "55.6"
    .Yrange "-16.6", "42.6"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_in_conn_housing"
    .Component "Connectors"
    .Material "Connector_plastic"
    .Xrange "-74.5", "-69.5"
    .Yrange "-39.0", "-29.0"
    .Zrange "1.7200000000000002", "5.720000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "bus_in_conn_pad_1"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "-73.0", "-71.0"
    .Yrange "-37.6", "-36.4"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_in_conn_pin_1"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "-72.35", "-71.65"
    .Yrange "-37.35", "-36.65"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "bus_in_conn_pad_2"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "-73.0", "-71.0"
    .Yrange "-35.6", "-34.4"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_in_conn_pin_2"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "-72.35", "-71.65"
    .Yrange "-35.35", "-34.65"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "bus_in_conn_pad_3"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "-73.0", "-71.0"
    .Yrange "-33.6", "-32.4"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_in_conn_pin_3"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "-72.35", "-71.65"
    .Yrange "-33.35", "-32.65"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "bus_in_conn_pad_4"
    .Component "ConnectorPads"
    .Material "Copper_finite_conductivity"
    .Xrange "-73.0", "-71.0"
    .Yrange "-31.6", "-30.4"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_in_conn_pin_4"
    .Component "ConnectorPins"
    .Material "Solder_tin"
    .Xrange "-72.35", "-71.65"
    .Yrange "-31.35", "-30.65"
    .Zrange "1.7200000000000002", "5.220000000000001"
    .Create
End With

With Brick
    .Reset
    .Name "bus_switch_protector_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "-53.0", "-43.0"
    .Yrange "-38.0", "-30.0"
    .Zrange "1.7200000000000002", "3.22"
    .Create
End With

With Brick
    .Reset
    .Name "bus_switch_protector_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "-50.5", "-45.5"
    .Yrange "-36.0", "-32.0"
    .Zrange "1.9700000000000002", "2.1700000000000004"
    .Create
End With

With Brick
    .Reset
    .Name "bus_switch_protector_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-54.550000000000004", "-53.65"
    .Yrange "-37.28", "-36.72"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_switch_protector_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-54.550000000000004", "-53.65"
    .Yrange "-35.28", "-34.72"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_switch_protector_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-54.550000000000004", "-53.65"
    .Yrange "-33.28", "-32.72"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_switch_protector_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-54.550000000000004", "-53.65"
    .Yrange "-31.28", "-30.72"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_switch_protector_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-42.35", "-41.449999999999996"
    .Yrange "-37.28", "-36.72"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_switch_protector_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-42.35", "-41.449999999999996"
    .Yrange "-35.28", "-34.72"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_switch_protector_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-42.35", "-41.449999999999996"
    .Yrange "-33.28", "-32.72"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_switch_protector_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-42.35", "-41.449999999999996"
    .Yrange "-31.28", "-30.72"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "protected_device_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "-26.0", "-16.0"
    .Yrange "-38.0", "-30.0"
    .Zrange "1.7200000000000002", "3.22"
    .Create
End With

With Brick
    .Reset
    .Name "protected_device_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "-23.5", "-18.5"
    .Yrange "-36.0", "-32.0"
    .Zrange "1.9700000000000002", "2.1700000000000004"
    .Create
End With

With Brick
    .Reset
    .Name "protected_device_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-27.55", "-26.650000000000002"
    .Yrange "-37.28", "-36.72"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "protected_device_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-27.55", "-26.650000000000002"
    .Yrange "-35.28", "-34.72"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "protected_device_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-27.55", "-26.650000000000002"
    .Yrange "-33.28", "-32.72"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "protected_device_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-27.55", "-26.650000000000002"
    .Yrange "-31.28", "-30.72"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "protected_device_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-15.35", "-14.450000000000001"
    .Yrange "-37.28", "-36.72"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "protected_device_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-15.35", "-14.450000000000001"
    .Yrange "-35.28", "-34.72"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "protected_device_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-15.35", "-14.450000000000001"
    .Yrange "-33.28", "-32.72"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "protected_device_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-15.35", "-14.450000000000001"
    .Yrange "-31.28", "-30.72"
    .Zrange "1.7200000000000002", "1.9700000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_series_res_1_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "-64.0", "-60.0"
    .Yrange "-31.75", "-30.25"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "bus_series_res_1_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-64.0", "-63.45"
    .Yrange "-31.75", "-30.25"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "bus_series_res_1_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-60.55", "-60.0"
    .Yrange "-31.75", "-30.25"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "bus_series_res_2_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "-64.0", "-60.0"
    .Yrange "-37.75", "-36.25"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "bus_series_res_2_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-64.0", "-63.45"
    .Yrange "-37.75", "-36.25"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "bus_series_res_2_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-60.55", "-60.0"
    .Yrange "-37.75", "-36.25"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "bus_tvs_1_body"
    .Component "Components"
    .Material "TVS_mold_compound"
    .Xrange "-38.0", "-34.0"
    .Yrange "-31.75", "-30.25"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "bus_tvs_1_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-38.0", "-37.45"
    .Yrange "-31.75", "-30.25"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "bus_tvs_1_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-34.55", "-34.0"
    .Yrange "-31.75", "-30.25"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "bus_tvs_2_body"
    .Component "Components"
    .Material "TVS_mold_compound"
    .Xrange "-38.0", "-34.0"
    .Yrange "-37.75", "-36.25"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "bus_tvs_2_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-38.0", "-37.45"
    .Yrange "-37.75", "-36.25"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "bus_tvs_2_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-34.55", "-34.0"
    .Yrange "-37.75", "-36.25"
    .Zrange "1.7200000000000002", "2.47"
    .Create
End With

With Brick
    .Reset
    .Name "bus_raw_line_1"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-72.275", "-63.725"
    .Yrange "-31.275", "-30.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_after_res_1"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-60.275", "-52.725"
    .Yrange "-31.275", "-30.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_protected_1"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-43.275", "-25.725"
    .Yrange "-31.275", "-30.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_raw_line_2"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-72.275", "-63.725"
    .Yrange "-37.275", "-36.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_after_res_2"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-60.275", "-52.725"
    .Yrange "-37.275", "-36.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "bus_protected_2"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-43.275", "-25.725"
    .Yrange "-37.275", "-36.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

' --- Python: add conductive pads for board ports ---
With Brick
    .Reset
    .Name "port_1_GPIO_TTL_INPUT_top_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-73.2", "-70.8"
    .Yrange "28.8", "31.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_1_GPIO_TTL_INPUT_bottom_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-73.2", "-70.8"
    .Yrange "28.8", "31.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_2_GPIO_CMOS_INPUT_top_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-73.2", "-70.8"
    .Yrange "24.8", "27.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_2_GPIO_CMOS_INPUT_bottom_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-73.2", "-70.8"
    .Yrange "24.8", "27.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_3_SPI_CS_top_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "44.8", "47.2"
    .Yrange "29.8", "32.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_3_SPI_CS_bottom_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "44.8", "47.2"
    .Yrange "29.8", "32.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_4_SPI_SCK_top_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "44.8", "47.2"
    .Yrange "25.8", "28.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_4_SPI_SCK_bottom_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "44.8", "47.2"
    .Yrange "25.8", "28.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_13_SPI_MOSI_top_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "44.8", "47.2"
    .Yrange "21.8", "24.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_13_SPI_MOSI_bottom_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "44.8", "47.2"
    .Yrange "21.8", "24.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_14_SPI_MISO_top_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "44.8", "47.2"
    .Yrange "17.8", "20.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_14_SPI_MISO_bottom_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "44.8", "47.2"
    .Yrange "17.8", "20.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_5_I2C_SDA_top_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "63.8", "66.2"
    .Yrange "30.8", "33.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_5_I2C_SDA_bottom_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "63.8", "66.2"
    .Yrange "30.8", "33.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_6_I2C_SCL_top_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "63.8", "66.2"
    .Yrange "26.8", "29.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_6_I2C_SCL_bottom_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "63.8", "66.2"
    .Yrange "26.8", "29.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_7_RESET_IN_top_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-73.2", "-70.8"
    .Yrange "-18.2", "-15.8"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_7_RESET_IN_bottom_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-73.2", "-70.8"
    .Yrange "-18.2", "-15.8"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_8_ENABLE_LATCH_IN_top_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-9.2", "-6.8"
    .Yrange "-19.2", "-16.8"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_8_ENABLE_LATCH_IN_bottom_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-9.2", "-6.8"
    .Yrange "-19.2", "-16.8"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_9_ACTUATOR_OUT_top_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "70.8", "73.2"
    .Yrange "-19.2", "-16.8"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_9_ACTUATOR_OUT_bottom_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "70.8", "73.2"
    .Yrange "-19.2", "-16.8"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_15_BUS_RAW_1_top_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-73.2", "-70.8"
    .Yrange "-32.2", "-29.8"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_15_BUS_RAW_1_bottom_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-73.2", "-70.8"
    .Yrange "-32.2", "-29.8"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_16_BUS_RAW_2_top_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-73.2", "-70.8"
    .Yrange "-38.2", "-35.8"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_16_BUS_RAW_2_bottom_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-73.2", "-70.8"
    .Yrange "-38.2", "-35.8"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_10_BUS_PROTECTED_1_top_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-27.2", "-24.8"
    .Yrange "-32.2", "-29.8"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_10_BUS_PROTECTED_1_bottom_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-27.2", "-24.8"
    .Yrange "-32.2", "-29.8"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_11_BUS_PROTECTED_2_top_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-27.2", "-24.8"
    .Yrange "-38.2", "-35.8"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_11_BUS_PROTECTED_2_bottom_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-27.2", "-24.8"
    .Yrange "-38.2", "-35.8"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_12_POWER_3V3_BUS_top_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-1.2", "1.2"
    .Yrange "40.8", "43.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_12_POWER_3V3_BUS_bottom_pad"
    .Component "DigitalPortPads"
    .Material "PEC"
    .Xrange "-1.2", "1.2"
    .Yrange "40.8", "43.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

' --- Python: define passive digital PCB face ports ---
Pick.ClearAllPicks
Pick.AddEdge "-72.3", "30.0", "1.85", "-71.7", "30.0", "1.85"
Pick.AddEdge "-72.3", "30.0", "-0.25", "-71.7", "30.0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "1"
    .Type "SParameter"
    .Label "GPIO_TTL_INPUT"
    .Impedance "1000.0"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "-72.0", "30.0", "1.85"
    .SetP2 "True", "-72.0", "30.0", "-0.25"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "-72.3", "26.0", "1.85", "-71.7", "26.0", "1.85"
Pick.AddEdge "-72.3", "26.0", "-0.25", "-71.7", "26.0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "2"
    .Type "SParameter"
    .Label "GPIO_CMOS_INPUT"
    .Impedance "1000.0"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "-72.0", "26.0", "1.85"
    .SetP2 "True", "-72.0", "26.0", "-0.25"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "45.7", "31.0", "1.85", "46.3", "31.0", "1.85"
Pick.AddEdge "45.7", "31.0", "-0.25", "46.3", "31.0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "3"
    .Type "SParameter"
    .Label "SPI_CS"
    .Impedance "1000.0"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "46.0", "31.0", "1.85"
    .SetP2 "True", "46.0", "31.0", "-0.25"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "45.7", "27.0", "1.85", "46.3", "27.0", "1.85"
Pick.AddEdge "45.7", "27.0", "-0.25", "46.3", "27.0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "4"
    .Type "SParameter"
    .Label "SPI_SCK"
    .Impedance "1000.0"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "46.0", "27.0", "1.85"
    .SetP2 "True", "46.0", "27.0", "-0.25"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "45.7", "23.0", "1.85", "46.3", "23.0", "1.85"
Pick.AddEdge "45.7", "23.0", "-0.25", "46.3", "23.0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "13"
    .Type "SParameter"
    .Label "SPI_MOSI"
    .Impedance "1000.0"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "46.0", "23.0", "1.85"
    .SetP2 "True", "46.0", "23.0", "-0.25"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "45.7", "19.0", "1.85", "46.3", "19.0", "1.85"
Pick.AddEdge "45.7", "19.0", "-0.25", "46.3", "19.0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "14"
    .Type "SParameter"
    .Label "SPI_MISO"
    .Impedance "1000.0"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "46.0", "19.0", "1.85"
    .SetP2 "True", "46.0", "19.0", "-0.25"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "64.7", "32.0", "1.85", "65.3", "32.0", "1.85"
Pick.AddEdge "64.7", "32.0", "-0.25", "65.3", "32.0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "5"
    .Type "SParameter"
    .Label "I2C_SDA"
    .Impedance "1000.0"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "65.0", "32.0", "1.85"
    .SetP2 "True", "65.0", "32.0", "-0.25"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "64.7", "28.0", "1.85", "65.3", "28.0", "1.85"
Pick.AddEdge "64.7", "28.0", "-0.25", "65.3", "28.0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "6"
    .Type "SParameter"
    .Label "I2C_SCL"
    .Impedance "1000.0"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "65.0", "28.0", "1.85"
    .SetP2 "True", "65.0", "28.0", "-0.25"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "-72.3", "-17.0", "1.85", "-71.7", "-17.0", "1.85"
Pick.AddEdge "-72.3", "-17.0", "-0.25", "-71.7", "-17.0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "7"
    .Type "SParameter"
    .Label "RESET_IN"
    .Impedance "1000.0"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "-72.0", "-17.0", "1.85"
    .SetP2 "True", "-72.0", "-17.0", "-0.25"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "-8.3", "-18.0", "1.85", "-7.7", "-18.0", "1.85"
Pick.AddEdge "-8.3", "-18.0", "-0.25", "-7.7", "-18.0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "8"
    .Type "SParameter"
    .Label "ENABLE_LATCH_IN"
    .Impedance "1000.0"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "-8.0", "-18.0", "1.85"
    .SetP2 "True", "-8.0", "-18.0", "-0.25"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "71.7", "-18.0", "1.85", "72.3", "-18.0", "1.85"
Pick.AddEdge "71.7", "-18.0", "-0.25", "72.3", "-18.0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "9"
    .Type "SParameter"
    .Label "ACTUATOR_OUT"
    .Impedance "50.0"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "72.0", "-18.0", "1.85"
    .SetP2 "True", "72.0", "-18.0", "-0.25"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "-72.3", "-31.0", "1.85", "-71.7", "-31.0", "1.85"
Pick.AddEdge "-72.3", "-31.0", "-0.25", "-71.7", "-31.0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "15"
    .Type "SParameter"
    .Label "BUS_RAW_1"
    .Impedance "1000.0"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "-72.0", "-31.0", "1.85"
    .SetP2 "True", "-72.0", "-31.0", "-0.25"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "-72.3", "-37.0", "1.85", "-71.7", "-37.0", "1.85"
Pick.AddEdge "-72.3", "-37.0", "-0.25", "-71.7", "-37.0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "16"
    .Type "SParameter"
    .Label "BUS_RAW_2"
    .Impedance "1000.0"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "-72.0", "-37.0", "1.85"
    .SetP2 "True", "-72.0", "-37.0", "-0.25"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "-26.3", "-31.0", "1.85", "-25.7", "-31.0", "1.85"
Pick.AddEdge "-26.3", "-31.0", "-0.25", "-25.7", "-31.0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "10"
    .Type "SParameter"
    .Label "BUS_PROTECTED_1"
    .Impedance "1000.0"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "-26.0", "-31.0", "1.85"
    .SetP2 "True", "-26.0", "-31.0", "-0.25"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "-26.3", "-37.0", "1.85", "-25.7", "-37.0", "1.85"
Pick.AddEdge "-26.3", "-37.0", "-0.25", "-25.7", "-37.0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "11"
    .Type "SParameter"
    .Label "BUS_PROTECTED_2"
    .Impedance "1000.0"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "-26.0", "-37.0", "1.85"
    .SetP2 "True", "-26.0", "-37.0", "-0.25"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "-0.3", "42.0", "1.85", "0.3", "42.0", "1.85"
Pick.AddEdge "-0.3", "42.0", "-0.25", "0.3", "42.0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "12"
    .Type "SParameter"
    .Label "POWER_3V3_BUS"
    .Impedance "10.0"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "0.0", "42.0", "1.85"
    .SetP2 "True", "0.0", "42.0", "-0.25"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

' --- Python: define electric-field probes at digital ports ---
With Probe
    .Reset
    .ID "1"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-72.0"
    .Ypos "30.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "x"
    .NewCaption "1", "GPIO_TTL_INPUT_Ex"
    .Create
End With

With Probe
    .Reset
    .ID "2"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-72.0"
    .Ypos "30.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "y"
    .NewCaption "2", "GPIO_TTL_INPUT_Ey"
    .Create
End With

With Probe
    .Reset
    .ID "3"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-72.0"
    .Ypos "30.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "z"
    .NewCaption "3", "GPIO_TTL_INPUT_Ez"
    .Create
End With

With Probe
    .Reset
    .ID "4"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-72.0"
    .Ypos "26.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "x"
    .NewCaption "4", "GPIO_CMOS_INPUT_Ex"
    .Create
End With

With Probe
    .Reset
    .ID "5"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-72.0"
    .Ypos "26.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "y"
    .NewCaption "5", "GPIO_CMOS_INPUT_Ey"
    .Create
End With

With Probe
    .Reset
    .ID "6"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-72.0"
    .Ypos "26.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "z"
    .NewCaption "6", "GPIO_CMOS_INPUT_Ez"
    .Create
End With

With Probe
    .Reset
    .ID "7"
    .AutoLabel 0
    .Field "efield"
    .Xpos "46.0"
    .Ypos "31.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "x"
    .NewCaption "7", "SPI_CS_Ex"
    .Create
End With

With Probe
    .Reset
    .ID "8"
    .AutoLabel 0
    .Field "efield"
    .Xpos "46.0"
    .Ypos "31.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "y"
    .NewCaption "8", "SPI_CS_Ey"
    .Create
End With

With Probe
    .Reset
    .ID "9"
    .AutoLabel 0
    .Field "efield"
    .Xpos "46.0"
    .Ypos "31.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "z"
    .NewCaption "9", "SPI_CS_Ez"
    .Create
End With

With Probe
    .Reset
    .ID "10"
    .AutoLabel 0
    .Field "efield"
    .Xpos "46.0"
    .Ypos "27.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "x"
    .NewCaption "10", "SPI_SCK_Ex"
    .Create
End With

With Probe
    .Reset
    .ID "11"
    .AutoLabel 0
    .Field "efield"
    .Xpos "46.0"
    .Ypos "27.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "y"
    .NewCaption "11", "SPI_SCK_Ey"
    .Create
End With

With Probe
    .Reset
    .ID "12"
    .AutoLabel 0
    .Field "efield"
    .Xpos "46.0"
    .Ypos "27.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "z"
    .NewCaption "12", "SPI_SCK_Ez"
    .Create
End With

With Probe
    .Reset
    .ID "13"
    .AutoLabel 0
    .Field "efield"
    .Xpos "46.0"
    .Ypos "23.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "x"
    .NewCaption "13", "SPI_MOSI_Ex"
    .Create
End With

With Probe
    .Reset
    .ID "14"
    .AutoLabel 0
    .Field "efield"
    .Xpos "46.0"
    .Ypos "23.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "y"
    .NewCaption "14", "SPI_MOSI_Ey"
    .Create
End With

With Probe
    .Reset
    .ID "15"
    .AutoLabel 0
    .Field "efield"
    .Xpos "46.0"
    .Ypos "23.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "z"
    .NewCaption "15", "SPI_MOSI_Ez"
    .Create
End With

With Probe
    .Reset
    .ID "16"
    .AutoLabel 0
    .Field "efield"
    .Xpos "46.0"
    .Ypos "19.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "x"
    .NewCaption "16", "SPI_MISO_Ex"
    .Create
End With

With Probe
    .Reset
    .ID "17"
    .AutoLabel 0
    .Field "efield"
    .Xpos "46.0"
    .Ypos "19.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "y"
    .NewCaption "17", "SPI_MISO_Ey"
    .Create
End With

With Probe
    .Reset
    .ID "18"
    .AutoLabel 0
    .Field "efield"
    .Xpos "46.0"
    .Ypos "19.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "z"
    .NewCaption "18", "SPI_MISO_Ez"
    .Create
End With

With Probe
    .Reset
    .ID "19"
    .AutoLabel 0
    .Field "efield"
    .Xpos "65.0"
    .Ypos "32.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "x"
    .NewCaption "19", "I2C_SDA_Ex"
    .Create
End With

With Probe
    .Reset
    .ID "20"
    .AutoLabel 0
    .Field "efield"
    .Xpos "65.0"
    .Ypos "32.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "y"
    .NewCaption "20", "I2C_SDA_Ey"
    .Create
End With

With Probe
    .Reset
    .ID "21"
    .AutoLabel 0
    .Field "efield"
    .Xpos "65.0"
    .Ypos "32.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "z"
    .NewCaption "21", "I2C_SDA_Ez"
    .Create
End With

With Probe
    .Reset
    .ID "22"
    .AutoLabel 0
    .Field "efield"
    .Xpos "65.0"
    .Ypos "28.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "x"
    .NewCaption "22", "I2C_SCL_Ex"
    .Create
End With

With Probe
    .Reset
    .ID "23"
    .AutoLabel 0
    .Field "efield"
    .Xpos "65.0"
    .Ypos "28.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "y"
    .NewCaption "23", "I2C_SCL_Ey"
    .Create
End With

With Probe
    .Reset
    .ID "24"
    .AutoLabel 0
    .Field "efield"
    .Xpos "65.0"
    .Ypos "28.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "z"
    .NewCaption "24", "I2C_SCL_Ez"
    .Create
End With

With Probe
    .Reset
    .ID "25"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-72.0"
    .Ypos "-17.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "x"
    .NewCaption "25", "RESET_IN_Ex"
    .Create
End With

With Probe
    .Reset
    .ID "26"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-72.0"
    .Ypos "-17.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "y"
    .NewCaption "26", "RESET_IN_Ey"
    .Create
End With

With Probe
    .Reset
    .ID "27"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-72.0"
    .Ypos "-17.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "z"
    .NewCaption "27", "RESET_IN_Ez"
    .Create
End With

With Probe
    .Reset
    .ID "28"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-8.0"
    .Ypos "-18.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "x"
    .NewCaption "28", "ENABLE_LATCH_IN_Ex"
    .Create
End With

With Probe
    .Reset
    .ID "29"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-8.0"
    .Ypos "-18.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "y"
    .NewCaption "29", "ENABLE_LATCH_IN_Ey"
    .Create
End With

With Probe
    .Reset
    .ID "30"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-8.0"
    .Ypos "-18.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "z"
    .NewCaption "30", "ENABLE_LATCH_IN_Ez"
    .Create
End With

With Probe
    .Reset
    .ID "31"
    .AutoLabel 0
    .Field "efield"
    .Xpos "72.0"
    .Ypos "-18.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "x"
    .NewCaption "31", "ACTUATOR_OUT_Ex"
    .Create
End With

With Probe
    .Reset
    .ID "32"
    .AutoLabel 0
    .Field "efield"
    .Xpos "72.0"
    .Ypos "-18.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "y"
    .NewCaption "32", "ACTUATOR_OUT_Ey"
    .Create
End With

With Probe
    .Reset
    .ID "33"
    .AutoLabel 0
    .Field "efield"
    .Xpos "72.0"
    .Ypos "-18.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "z"
    .NewCaption "33", "ACTUATOR_OUT_Ez"
    .Create
End With

With Probe
    .Reset
    .ID "34"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-72.0"
    .Ypos "-31.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "x"
    .NewCaption "34", "BUS_RAW_1_Ex"
    .Create
End With

With Probe
    .Reset
    .ID "35"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-72.0"
    .Ypos "-31.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "y"
    .NewCaption "35", "BUS_RAW_1_Ey"
    .Create
End With

With Probe
    .Reset
    .ID "36"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-72.0"
    .Ypos "-31.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "z"
    .NewCaption "36", "BUS_RAW_1_Ez"
    .Create
End With

With Probe
    .Reset
    .ID "37"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-72.0"
    .Ypos "-37.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "x"
    .NewCaption "37", "BUS_RAW_2_Ex"
    .Create
End With

With Probe
    .Reset
    .ID "38"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-72.0"
    .Ypos "-37.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "y"
    .NewCaption "38", "BUS_RAW_2_Ey"
    .Create
End With

With Probe
    .Reset
    .ID "39"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-72.0"
    .Ypos "-37.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "z"
    .NewCaption "39", "BUS_RAW_2_Ez"
    .Create
End With

With Probe
    .Reset
    .ID "40"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-26.0"
    .Ypos "-31.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "x"
    .NewCaption "40", "BUS_PROTECTED_1_Ex"
    .Create
End With

With Probe
    .Reset
    .ID "41"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-26.0"
    .Ypos "-31.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "y"
    .NewCaption "41", "BUS_PROTECTED_1_Ey"
    .Create
End With

With Probe
    .Reset
    .ID "42"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-26.0"
    .Ypos "-31.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "z"
    .NewCaption "42", "BUS_PROTECTED_1_Ez"
    .Create
End With

With Probe
    .Reset
    .ID "43"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-26.0"
    .Ypos "-37.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "x"
    .NewCaption "43", "BUS_PROTECTED_2_Ex"
    .Create
End With

With Probe
    .Reset
    .ID "44"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-26.0"
    .Ypos "-37.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "y"
    .NewCaption "44", "BUS_PROTECTED_2_Ey"
    .Create
End With

With Probe
    .Reset
    .ID "45"
    .AutoLabel 0
    .Field "efield"
    .Xpos "-26.0"
    .Ypos "-37.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "z"
    .NewCaption "45", "BUS_PROTECTED_2_Ez"
    .Create
End With

With Probe
    .Reset
    .ID "46"
    .AutoLabel 0
    .Field "efield"
    .Xpos "0.0"
    .Ypos "42.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "x"
    .NewCaption "46", "POWER_3V3_BUS_Ex"
    .Create
End With

With Probe
    .Reset
    .ID "47"
    .AutoLabel 0
    .Field "efield"
    .Xpos "0.0"
    .Ypos "42.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "y"
    .NewCaption "47", "POWER_3V3_BUS_Ey"
    .Create
End With

With Probe
    .Reset
    .ID "48"
    .AutoLabel 0
    .Field "efield"
    .Xpos "0.0"
    .Ypos "42.0"
    .Zpos "2.0500000000000003"
    .SetCoordinateSystemType "Cartesian"
    .Orientation "z"
    .NewCaption "48", "POWER_3V3_BUS_Ez"
    .Create
End With

' --- Python: define plane wave excitation ---
With PlaneWave
    .Reset
    .Normal "0.0", "0.0", "-1.0"
    .EVector "1.0", "0.0", "0.0"
    .Polarization "Linear"
    .Store
End With

' --- Python: set frequency-domain solver for plane wave ---
ChangeSolverType "HF Frequency Domain"
Solver.FrequencyRange "0.001", "0.5"
FDSolver.Reset
FDSolver.Stimulation "Plane Wave", "1"
FDSolver.MeshAdaptionTet "False"
FDSolver.OrderTet "First"
FDSolver.AccuracyHex "1e-3"

End Sub
