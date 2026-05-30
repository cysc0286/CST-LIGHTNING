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
    .Name "mcu_spi_master_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "-36.0", "-26.0"
    .Yrange "-8.0", "8.0"
    .Zrange "1.635", "3.135"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_spi_master_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "-33.5", "-28.5"
    .Yrange "-4.0", "4.0"
    .Zrange "1.885", "2.085"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_spi_master_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-37.550000000000004", "-36.65"
    .Yrange "-6.946666666666667", "-6.386666666666667"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_spi_master_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-37.550000000000004", "-36.65"
    .Yrange "-4.28", "-3.7199999999999998"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_spi_master_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-37.550000000000004", "-36.65"
    .Yrange "-1.613333333333333", "-1.053333333333333"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_spi_master_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-37.550000000000004", "-36.65"
    .Yrange "1.053333333333334", "1.613333333333334"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_spi_master_pin_l5"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-37.550000000000004", "-36.65"
    .Yrange "3.7199999999999998", "4.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_spi_master_pin_l6"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-37.550000000000004", "-36.65"
    .Yrange "6.386666666666666", "6.946666666666666"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_spi_master_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-25.349999999999998", "-24.45"
    .Yrange "-6.946666666666667", "-6.386666666666667"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_spi_master_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-25.349999999999998", "-24.45"
    .Yrange "-4.28", "-3.7199999999999998"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_spi_master_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-25.349999999999998", "-24.45"
    .Yrange "-1.613333333333333", "-1.053333333333333"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_spi_master_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-25.349999999999998", "-24.45"
    .Yrange "1.053333333333334", "1.613333333333334"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_spi_master_pin_r5"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-25.349999999999998", "-24.45"
    .Yrange "3.7199999999999998", "4.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "mcu_spi_master_pin_r6"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-25.349999999999998", "-24.45"
    .Yrange "6.386666666666666", "6.946666666666666"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "external_flash_or_payload_body"
    .Component "ICPackages"
    .Material "Epoxy_IC_black"
    .Xrange "24.0", "36.0"
    .Yrange "-8.0", "8.0"
    .Zrange "1.635", "3.135"
    .Create
End With

With Brick
    .Reset
    .Name "external_flash_or_payload_die_hint"
    .Component "ICPackages"
    .Material "Silicon_die"
    .Xrange "27.0", "33.0"
    .Yrange "-4.0", "4.0"
    .Zrange "1.885", "2.085"
    .Create
End With

With Brick
    .Reset
    .Name "external_flash_or_payload_pin_l1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "22.45", "23.349999999999998"
    .Yrange "-6.946666666666667", "-6.386666666666667"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "external_flash_or_payload_pin_l2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "22.45", "23.349999999999998"
    .Yrange "-4.28", "-3.7199999999999998"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "external_flash_or_payload_pin_l3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "22.45", "23.349999999999998"
    .Yrange "-1.613333333333333", "-1.053333333333333"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "external_flash_or_payload_pin_l4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "22.45", "23.349999999999998"
    .Yrange "1.053333333333334", "1.613333333333334"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "external_flash_or_payload_pin_l5"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "22.45", "23.349999999999998"
    .Yrange "3.7199999999999998", "4.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "external_flash_or_payload_pin_l6"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "22.45", "23.349999999999998"
    .Yrange "6.386666666666666", "6.946666666666666"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "external_flash_or_payload_pin_r1"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "36.65", "37.550000000000004"
    .Yrange "-6.946666666666667", "-6.386666666666667"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "external_flash_or_payload_pin_r2"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "36.65", "37.550000000000004"
    .Yrange "-4.28", "-3.7199999999999998"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "external_flash_or_payload_pin_r3"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "36.65", "37.550000000000004"
    .Yrange "-1.613333333333333", "-1.053333333333333"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "external_flash_or_payload_pin_r4"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "36.65", "37.550000000000004"
    .Yrange "1.053333333333334", "1.613333333333334"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "external_flash_or_payload_pin_r5"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "36.65", "37.550000000000004"
    .Yrange "3.7199999999999998", "4.28"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "external_flash_or_payload_pin_r6"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "36.65", "37.550000000000004"
    .Yrange "6.386666666666666", "6.946666666666666"
    .Zrange "1.635", "1.885"
    .Create
End With

With Brick
    .Reset
    .Name "cs_series_resistor_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "-10.0", "-6.0"
    .Yrange "7.25", "8.75"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "cs_series_resistor_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-10.0", "-9.45"
    .Yrange "7.25", "8.75"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "cs_series_resistor_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-6.55", "-6.0"
    .Yrange "7.25", "8.75"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "sck_series_resistor_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "-10.0", "-6.0"
    .Yrange "-0.75", "0.75"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "sck_series_resistor_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-10.0", "-9.45"
    .Yrange "-0.75", "0.75"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "sck_series_resistor_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-6.55", "-6.0"
    .Yrange "-0.75", "0.75"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "mosi_series_resistor_body"
    .Component "Components"
    .Material "SMD_alumina_body"
    .Xrange "-10.0", "-6.0"
    .Yrange "-8.75", "-7.25"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "mosi_series_resistor_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-10.0", "-9.45"
    .Yrange "-8.75", "-7.25"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "mosi_series_resistor_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "-6.55", "-6.0"
    .Yrange "-8.75", "-7.25"
    .Zrange "1.635", "2.385"
    .Create
End With

With Brick
    .Reset
    .Name "spi_tvs_array_body"
    .Component "Components"
    .Material "TVS_mold_compound"
    .Xrange "6.0", "12.0"
    .Yrange "-17.0", "-15.0"
    .Zrange "1.635", "2.535"
    .Create
End With

With Brick
    .Reset
    .Name "spi_tvs_array_cap_l"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "6.0", "6.55"
    .Yrange "-17.0", "-15.0"
    .Zrange "1.635", "2.535"
    .Create
End With

With Brick
    .Reset
    .Name "spi_tvs_array_cap_r"
    .Component "ComponentMetals"
    .Material "Solder_tin"
    .Xrange "11.45", "12.0"
    .Yrange "-17.0", "-15.0"
    .Zrange "1.635", "2.535"
    .Create
End With

With Brick
    .Reset
    .Name "spi_cs_mcu"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-26.275", "-9.725"
    .Yrange "7.725", "8.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_cs_device"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-6.275", "24.275"
    .Yrange "7.725", "8.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_sck_mcu"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-26.275", "-9.725"
    .Yrange "-0.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_sck_device"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-6.275", "24.275"
    .Yrange "-0.275", "0.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mosi_mcu"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-26.275", "-9.725"
    .Yrange "-8.275", "-7.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mosi_device"
    .Component "TopCopper"
    .Material "Copper_finite_conductivity"
    .Xrange "-6.275", "24.275"
    .Yrange "-8.275", "-7.725"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_cs_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-25.275", "-24.725"
    .Yrange "6.3919999999999995", "8.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_cs_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-25.5", "-24.299999999999997"
    .Yrange "6.167", "7.167"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_device_cs_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "22.725", "23.275"
    .Yrange "6.3919999999999995", "8.275"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_device_cs_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "22.299999999999997", "23.5"
    .Yrange "6.167", "7.167"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_sck_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-25.275", "-24.725"
    .Yrange "-0.275", "1.608"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_sck_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-25.5", "-24.299999999999997"
    .Yrange "0.833", "1.833"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_device_sck_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "22.725", "23.275"
    .Yrange "-0.275", "1.608"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_device_sck_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "22.299999999999997", "23.5"
    .Yrange "0.833", "1.833"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_mosi_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-25.275", "-24.725"
    .Yrange "-8.275", "-6.3919999999999995"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_mcu_mosi_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "-25.5", "-24.299999999999997"
    .Yrange "-7.167", "-6.167"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_device_mosi_pin_bridge"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "22.725", "23.275"
    .Yrange "-8.275", "-6.3919999999999995"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "spi_device_mosi_pin_land"
    .Component "PinBridges"
    .Material "Copper_finite_conductivity"
    .Xrange "22.299999999999997", "23.5"
    .Yrange "-7.167", "-6.167"
    .Zrange "1.6", "1.7200000000000002"
    .Create
End With

With Brick
    .Reset
    .Name "port_1_spi_cs_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "22.8", "25.2"
    .Yrange "6.8", "9.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_1_spi_cs_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "22.8", "25.2"
    .Yrange "6.8", "9.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_2_spi_sck_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "22.8", "25.2"
    .Yrange "-1.2", "1.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_2_spi_sck_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "22.8", "25.2"
    .Yrange "-1.2", "1.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_3_spi_mosi_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "22.8", "25.2"
    .Yrange "-9.2", "-6.8"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_3_spi_mosi_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "22.8", "25.2"
    .Yrange "-9.2", "-6.8"
    .Zrange "-0.25", "0.0"
    .Create
End With

With Brick
    .Reset
    .Name "port_4_spi_3v3_bus_top_pad"
    .Component "PortPads"
    .Material "PEC"
    .Xrange "-1.2", "1.2"
    .Yrange "20.8", "23.2"
    .Zrange "1.6", "1.85"
    .Create
End With

With Brick
    .Reset
    .Name "port_4_spi_3v3_bus_bottom_ground_pad"
    .Component "BottomPortPads"
    .Material "PEC"
    .Xrange "-1.2", "1.2"
    .Yrange "20.8", "23.2"
    .Zrange "-0.25", "0.0"
    .Create
End With

' --- Python: define submodule terminal ports ---
Pick.ClearAllPicks
Pick.AddEdge "23.7", "8", "1.85", "24.3", "8", "1.85"
Pick.AddEdge "23.7", "8", "-0.25", "24.3", "8", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "1"
    .Type "SParameter"
    .Label "spi_cs"
    .Impedance "1000"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "24", "8", "1.85"
    .SetP2 "True", "24", "8", "1.85"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "23.7", "0", "1.85", "24.3", "0", "1.85"
Pick.AddEdge "23.7", "0", "-0.25", "24.3", "0", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "2"
    .Type "SParameter"
    .Label "spi_sck"
    .Impedance "1000"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "24", "0", "1.85"
    .SetP2 "True", "24", "0", "1.85"
    .LocalCoordinates "False"
    .InvertDirection "False"
    .CenterEdge "True"
    .Monitor "False"
    .Create
End With

Pick.ClearAllPicks
Pick.AddEdge "23.7", "-8", "1.85", "24.3", "-8", "1.85"
Pick.AddEdge "23.7", "-8", "-0.25", "24.3", "-8", "-0.25"
With DiscreteFacePort
    .Reset
    .PortNumber "3"
    .Type "SParameter"
    .Label "spi_mosi"
    .Impedance "1000"
    .VoltageAmplitude "1.0"
    .SetP1 "True", "24", "-8", "1.85"
    .SetP2 "True", "24", "-8", "1.85"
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
    .Label "spi_3v3_bus"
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
