# Datasheets

The datasheets aren't copied into this repository (they belong to their manufacturers). Each link below opens the part's
LCSC page, which has the datasheet PDF; the footprint checks below were made against those PDFs on 2026-11-09 and 2026-11-10.

| Ref | Part | Datasheet |
|---|---|---|
| U1, U2 | Wuxi Maxinmicro MX74700T ideal-diode controller | [LCSC C22468156](https://www.lcsc.com/product-detail/C22468156.html) (Chinese/English) |
| Q1, Q2 | Infineon BSC0906NS 30 V MOSFET | [LCSC C534384](https://www.lcsc.com/product-detail/C534384.html) |
| J1, J2, J3 | Korean Hroparts TYPE-C-31-M-12 USB-C receptacle | [LCSC C165948](https://www.lcsc.com/product-detail/C165948.html) (drawing, recommended layout, 5 A / 20 V rating) |
| U3, U5 | onsemi LM393DR2G comparator | [LCSC C7955](https://www.lcsc.com/product-detail/C7955.html) |
| U4 | ISOMICRON ICPL-356-50CEAXW optocoupler | [LCSC C42432283](https://www.lcsc.com/product-detail/C42432283.html) |
| U6 | CJ431 2.495 V reference | [LCSC C3113](https://www.lcsc.com/product-detail/C3113.html) |
| Q3 | 2N7002 60 V MOSFET | [LCSC C8545](https://www.lcsc.com/product-detail/C8545.html) |
| D1–D3 | Zhuhai Hongjiacheng SMF6.0A TVS | [LCSC C19077499](https://www.lcsc.com/product-detail/C19077499.html) |
| D8–D13 | 1N4148W | [LCSC C81598](https://www.lcsc.com/product-detail/C81598.html) |
| D4–D6 | KT-0805G green LED | [LCSC C2297](https://www.lcsc.com/product-detail/C2297.html) |
| D7 | KT-0603R red LED | [LCSC C2286](https://www.lcsc.com/product-detail/C2286.html) |
| SW1 | XKB TS-1187A-B-A-B tactile switch | [LCSC C318884](https://www.lcsc.com/product-detail/C318884.html) |
| 100 nF caps | CC0805KRX7R9BB104 | [LCSC C49678](https://www.lcsc.com/product-detail/C49678.html) |
| C4 | Samsung CL21A106KAYNNNE 10 µF 25 V | [LCSC C15850](https://www.lcsc.com/product-detail/C15850.html) |
| 1 µF caps | Samsung CL21B105KBFNNNE | [LCSC C28323](https://www.lcsc.com/product-detail/C28323.html) |
| 0805 resistors | UniOhm 0805W8F series | [LCSC C17633](https://www.lcsc.com/product-detail/C17633.html) |
| J4 | HDGC 2060-452-HDGC SMD push-in terminal | [LCSC C55251566](https://www.lcsc.com/product-detail/C55251566.html) (drawing with PCB layout) |

## Footprint checks (2026-11-09)

- **U1, U2 MX74700T, SOT-23-6:** pin 1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, 6 ANODE (page 2), the same as TI's
  LM74700-Q1 DBV. Package 2.92 × 1.60 mm body, 0.95 mm pitch (page 11), matching KiCad's `SOT-23-6`.
- **Q1, Q2 BSC0906NS:** PG-TDSON-8 (KiCad footprint `TDSON-8-1`).
  1–3 source, 4 gate, 5–8 + tab drain. VGS(th) 1.2–2.0 V (the MX74700 datasheet asks ≤ 2.5 V), VGS ±20 V, Ciss ≤ 1.2 nF.
- **J1–J3 TYPE-C-31-M-12:** KiCad's `USB_C_Receptacle_HRO_TYPE-C-31-M-12` footprint is made from this drawing. The drawing
  puts the PCB edge 5.79 mm in front of the rear shell legs; the board places all three receptacles that way.
- **U4 ICPL-356:** custom footprint `SOP-4_SL_4.4x3.9mm_P2.54mm`, copied from the datasheet's recommended land (page 8):
  1.10 × 0.90 mm pads, 5.20 mm inner and 7.40 mm outer spacing, 2.54 mm pitch. Pin 1 anode, 2 cathode, 3 emitter, 4 collector (page 3).
- **D1–D3 SMF6.0A:** SOD-123FL on KiCad's `D_SOD-123F`, pad 1 = cathode.
- **J4 2060-452-HDGC:** custom footprint `TerminalBlock_2060-452_1x02_P4.00mm_SMD`, copied from the drawing's PCB layout:
  per pole a 2.00 × 3.50 mm rear pad and a 2.00 × 6.00 mm front pad, 4.50 mm apart, 4.00 mm pitch. Body 7.90 × 11.50 mm;
  the rear pads sit just behind the body. Both pads of a pole get the same number and are joined by a track.
- **U6 CJ431, SOT-23:** pin 1 is REFERENCE, 2 CATHODE and 3 ANODE. The board ties pins 1 and 2 to REF and pin 3 to GND.
