// PowerMUX 5C Solid State ATS (rev A and rev B boards): 3D-printed enclosure, base + lid + light pipes.
// Positions below are KiCad board coordinates from pcb/powermux5c.kicad_pcb (x to the right seen from above, y from the
// rear edge to the front edge). KiCad's y axis points down the screen, so with OpenSCAD's z up the board's x runs the
// other way: bx() converts. Using the KiCad numbers directly would give a mirror-image case.
// Render one part at a time:  openscad --backend=manifold -D 'part="base"' -o stl/powermux5c_base.stl powermux5c_case.scad   (base | lid | pipe | assembly; fit_check.py uses the *_fit parts)

part = "assembly";

// ---------------- board
pcb_w = 60;  pcb_d = 50;  pcb_t = 1.6;
holes = [[3.5, 3.5], [56.5, 3.5], [3.5, 46.5], [56.5, 46.5]];

// ---------------- case
wall = 2.0;  floor_t = 2.0;  lid_t = 2.0;
side_gap = 0.5;            // left/right clearance
end_gap = 0.2;             // front/rear: the board sits between the end walls; the USB-C noses go into the walls
standoff_h = 4;            // floor top to PCB bottom
above = 7.0;               // PCB top to lid underside. Tallest part: the 2060-452 terminal (4.5 mm), which runs to the
                           // front edge under the lid's 2 mm locating lip: lip bottom 5.0 mm, so 0.5 mm clear. USB-C 3.26 mm.
                           // Screws: M3 x 12 (lid 2 - 1.6 head recess + 7 + board 1.6 = 9 mm, leaving 3 mm in the insert)
insert_d = 4.0;  insert_h = 4.8; // M3 heat-set insert, up to 4.8 mm long (e.g. M3 x 4). The hole is blind: it stops 1.2 mm
                                 // above the bottom, so the underside of the case is completely flat.
screw_clear = 3.4;

function bx(x) = pcb_w - x;    // KiCad x -> case x (see the note at the top)

pcb_z = floor_t + standoff_h;  top_z = pcb_z + pcb_t;  lid_z = top_z + above;
in_x0 = -side_gap;  in_x1 = pcb_w + side_gap;  in_y0 = -end_gap;  in_y1 = pcb_d + end_gap;
out_x0 = in_x0 - wall;  out_x1 = in_x1 + wall;  out_y0 = in_y0 - wall;  out_y1 = in_y1 + wall;

// openings (positions from the KiCad board; sizes from the HRO TYPE-C-31-M-12 and HDGC 2060-452 drawings)
rear_usb = [13, 47];                 // J1, J2 axis x
front_usb = 20;                      // J3 axis x
usb_axis_z = 1.63;                   // receptacle is 8.94 W x 3.26 H, sitting on the board: axis 1.63 mm above it
usb_win = [13.0, 7.5];               // clears a typical USB-C plug overmold (about 12.4 x 6.5 mm), so the plug seats fully
alarm_x = [44.55, 52.45];            // J4 body extent (poles at x 46.5 and 50.5), wire entries face the front wall
term_win_z = [0.3, 4.8];             // the terminal body is about 4.5 mm tall

// lid features
leds = [[27.6, 46.6], [31.5, 46.6], [35.4, 46.6], [39.3, 46.6]];                 // A OK, B OK, OUT, ALM
// labels: [x, y, text, size]: one letter centred just behind each hole (A input A, B input B, O output, A alarm).
// 3 mm text in Liberation Sans Bold has strokes of about 0.45 mm, wider than a 0.4 mm nozzle, so it prints legibly.
led_labels = [[27.6, 43.0, "A", 3.0], [31.5, 43.0, "B", 3.0], [35.4, 43.0, "O", 3.0], [39.3, 43.0, "A", 3.0]];
led_top = 1.1;                       // LED height (KiCad model of the 0805 LEDs; the light pipes stop 0.5 mm above it)
sw = [10.8, 44.6];  sw_top = 1.5;
alarm_release = [[46.5, 41.0], [50.5, 41.0]];   // over each pole's release button (moved 1.5 mm back after the first print)
pillar_d = 7.0;            // lid clamp pillar (wall 1.8 mm round the screw); J4's body stays 0.55 mm clear of the nearest
collar_d = 10.0;  collar_h = 2.5;   // tapered collar where each pillar meets the lid, ending above the 4.5 mm terminal
head_d = 6.2;  head_h = 1.6;        // M3 cap-screw head recess in the lid's top face

$fn = 48;
FONT = "Liberation Sans:style=Bold";

module rounded_box(x0, y0, x1, y1, h, r = 3) {
    hull() for (x = [x0 + r, x1 - r], y = [y0 + r, y1 - r]) translate([x, y, 0]) cylinder(r = r, h = h);
}

module usb_window(x, y_wall) {      // rounded slot through an end wall, centred on the receptacle axis
    translate([x, y_wall, top_z + usb_axis_z]) rotate([-90, 0, 0])
        hull() for (dx = [-(usb_win[0] - usb_win[1]) / 2, (usb_win[0] - usb_win[1]) / 2])
            translate([dx, 0, 0]) cylinder(d = usb_win[1], h = wall + 2);
}

// text engraved 0.8 mm into an end wall, readable from outside: 3.4 mm tall, baseline 1.2 mm up, top below the windows
engrave = 0.8;
module rear_text(x, s)  { translate([x, out_y0 + engrave, 1.2]) rotate([90, 0, 0])   linear_extrude(1) text(s, size = 3.4, halign = "center", font = FONT); }
module front_text(x, s) { translate([x, out_y1 - engrave, 1.2]) rotate([90, 0, 180]) linear_extrude(1) text(s, size = 3.4, halign = "center", font = FONT); }

module base() {
    difference() {
        rounded_box(out_x0, out_y0, out_x1, out_y1, lid_z);
        translate([0, 0, floor_t]) rounded_box(in_x0, in_y0, in_x1, in_y1, lid_z, r = 1);
        // rear wall: input USB-C windows
        for (x = rear_usb) usb_window(bx(x), out_y0 - 1);
        // front wall: output USB-C window, alarm terminal wire slot
        usb_window(bx(front_usb), in_y1 - 1);
        translate([bx(alarm_x[1]) - 0.4, in_y1 - 1, top_z + term_win_z[0]]) cube([alarm_x[1] - alarm_x[0] + 0.8, wall + 2, term_win_z[1] - term_win_z[0]]);
        // labels (under the windows)
        rear_text(bx(rear_usb[0]), "IN A"); rear_text(bx(rear_usb[1]), "IN B");
        front_text(bx(front_usb), "OUT");
        front_text(bx((alarm_x[0] + alarm_x[1]) / 2), "ALARM");
    }
    for (h = holes) translate([bx(h[0]), h[1], 0]) difference() {
        cylinder(d = 7.5, h = pcb_z);
        translate([0, 0, pcb_z - insert_h]) cylinder(d = insert_d, h = insert_h + 0.01);
    }
}

// lid text reads correctly for someone standing at the front of the box
module lid_text(x, y, s, size) {
    translate([x, y, lid_t - engrave]) rotate([0, 0, 180]) linear_extrude(1) text(s, size = size, halign = "center", valign = "center", font = FONT);
}

module lid() {
    difference() {
        union() {
            rounded_box(out_x0, out_y0, out_x1, out_y1, lid_t);
            translate([0, 0, -2]) difference() {   // locating lip just inside the walls
                rounded_box(in_x0 + 0.25, in_y0 + 0.25, in_x1 - 0.25, in_y1 - 0.25, 2, r = 1);
                translate([0, 0, -0.01]) rounded_box(in_x0 + 1.85, in_y0 + 1.85, in_x1 - 1.85, in_y1 - 1.85, 2.1, r = 1);
            }
            // clamp pillars and their collars, trimmed to the lip's outer face so nothing below the lid reaches the base walls
            intersection() {
                for (h = holes) translate([bx(h[0]), h[1], 0]) {
                    translate([0, 0, -above]) cylinder(d = pillar_d, h = above);
                    translate([0, 0, -collar_h]) cylinder(d1 = pillar_d, d2 = collar_d, h = collar_h);   // collar
                }
                translate([0, 0, -above - 1]) rounded_box(in_x0 + 0.25, in_y0 + 0.25, in_x1 - 0.25, in_y1 - 0.25, above + 1, r = 1);
            }
            translate([bx(sw[0]), sw[1], -(above - sw_top - 1)]) cylinder(d = 5.5, h = above - sw_top - 1);  // TEST guide
        }
        for (h = holes) translate([bx(h[0]), h[1], 0]) {                     // M3 x 12 cap screws
            translate([0, 0, -above - 1]) cylinder(d = screw_clear, h = above + lid_t + 2);
            translate([0, 0, lid_t - head_h]) cylinder(d = head_d, h = head_h + 1);   // head recess: top 1.6 mm only
        }
        for (l = leds) translate([bx(l[0]), l[1], -1]) cylinder(d = 3.3, h = lid_t + 2);                 // light pipes
        translate([bx(sw[0]), sw[1], -above]) cylinder(d = 2.6, h = above + lid_t + 1);                  // paperclip TEST
        for (s = alarm_release) translate([bx(s[0]), s[1], -1]) cylinder(d = 2.6, h = lid_t + 2);      // J4 release buttons
        for (l = led_labels) lid_text(bx(l[0]), l[1], l[2], l[3]);
        lid_text(bx(sw[0]), sw[1] - 3.6, "T", 3.2);
        lid_text(pcb_w / 2, 19, "PowerMUX 5C", 4.6);
    }
}

module pipe() {    // clear/natural PETG; push in from the top; ends 0.5 mm above the LED
    len = above + lid_t - led_top - 0.5;
    cylinder(d = 3.1, h = len);
    translate([0, 0, len - 0.6]) cylinder(d = 4.2, h = 0.6);
}

module pcb_dummy() {
    color("darkgreen") translate([0, 0, pcb_z]) difference() {
        cube([pcb_w, pcb_d, pcb_t]);
        for (h = holes) translate([bx(h[0]), h[1], -1]) cylinder(d = 3.2, h = 4);
    }
    color("silver") for (x = rear_usb) translate([bx(x) - 4.47, -0.99, top_z]) cube([8.94, 7.35, 3.26]);
    color("silver") translate([bx(front_usb) - 4.47, pcb_d + 0.99 - 7.35, top_z]) cube([8.94, 7.35, 3.26]);
    color("lightgray") translate([bx(alarm_x[1]), pcb_d - 0.05 - 11.5, top_z]) cube([7.9, 11.5, 4.5]);
}

if (part == "base") base();
else if (part == "lid") translate([0, 0, lid_t]) rotate([180, 0, 0]) lid();   // printed upside down, top face on the bed
else if (part == "pipe") pipe();
// fit-check parts in their assembled positions (used by fit_check.py)
else if (part == "lid_fit") translate([0, 0, lid_z]) lid();
else if (part == "pipes_fit") for (l = leds) translate([bx(l[0]), l[1], lid_z - above + led_top + 0.5]) pipe();
else if (part == "blocks_fit") difference() {   // the USB-C and terminal bodies only (KiCad has no 3D models for them)
    pcb_dummy();
    translate([-50, -50, pcb_z - 1]) cube([200, 200, pcb_t + 1]);
}
else {
    color("lightgray", 0.9) base();
    pcb_dummy();
    color("whitesmoke", 0.85) translate([0, 0, lid_z + 20]) lid();
    for (l = leds) color("white") translate([bx(l[0]), l[1], lid_z + 20 - above + led_top + 0.5]) pipe();
}
