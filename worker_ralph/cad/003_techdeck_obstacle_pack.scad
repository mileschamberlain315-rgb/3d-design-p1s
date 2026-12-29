// ============================================================================
// #003 — Modular Tech Deck Concrete-Look Obstacle Pack (v1.2)
// 100% Original Architectural Geometry | Bambu Lab P1S (256x256x256 mm)
// Fixes applied from Part 3 Round 3 (clever_acorn_44) & Round 4 (bright_compass_53):
//   - Replaced 4.0 mm blunt wheel-stopper kicker nose with smooth 0.6 mm feather lip
//     + true parabolic skate quarter-transition curve!
//   - Replaced 90-deg side/base reveal ledges with 45-deg self-supporting chamfers (0% OH!)
//   - Replaced straight 0-deg blocks with true locking bowtie dovetail keys + sockets
//   - Added matching male dovetail test plug right onto coupon_varABC!
// ============================================================================

part = "manual_box"; // "kicker_ramp" | "manual_box" | "dovetail_keys" | "coupon_varABC"
$fn = 24;

// True locking 2D bowtie dovetail profile (centered at X=0, Y=0, depth=10 mm each side)
module bowtie_2d(clearance = 0.0) {
    c = clearance;
    neck = 10.0 + c * 2;
    head = 15.6 + c * 2;
    depth = 10.0 + c;
    polygon([
        [-depth, -head/2], [-depth, head/2],
        [0, neck/2],
        [depth, head/2], [depth, -head/2],
        [0, -neck/2]
    ]);
}

// Parabolic curved transition kicker ramp (145 x 82 x 44 mm, 0.6 mm feather entry lip!)
module kicker_ramp() {
    difference() {
        rotate([90, 0, 0])
        translate([0, 0, -82])
        linear_extrude(height = 82) {
            polygon([
                [0, 0], [145, 0], [145, 44], [108, 44],
                [96, 35.8], [84, 28.4], [72, 21.8], [60, 16.0],
                [48, 11.0], [36, 6.8], [24, 3.6], [12, 1.5], [0, 0.6]
            ]);
        }
        // 45-deg self-supporting chamfered bottom shadow reveal (zero 90-deg overhang!)
        translate([-1, -1, 0]) rotate([45, 0, 0]) cube([147, 3, 3]);
        translate([-1, 82, 0]) rotate([45, 0, 0]) cube([147, 3, 3]);
        // 4x underside silicone non-slip pad pockets (Ø12.2 mm x 2 mm)
        for (px = [22, 128], py = [14, 68]) {
            translate([px, py, -1]) cylinder(h=3.0, d=12.2, $fn=20);
        }
        // True locking bowtie dovetail socket on rear face (X=145)
        translate([145, 41, -1]) linear_extrude(height = 20) bowtie_2d(0.20);
    }
}

// Flat manual box / grind ledge (165 x 70 x 34 mm) with metal coping recess + true bowtie sockets!
module manual_box() {
    difference() {
        cube([165, 70, 34]);
        // Recessed coping edge slots (fits 1/8" / 3.2 mm aluminum angle bar or printed rail!)
        translate([-1, -1, 29.8]) cube([167, 5.2, 5.2]);
        translate([-1, 65.8, 29.8]) cube([167, 5.2, 5.2]);
        // 45-deg self-supporting base shadow chamfers (replaces 90-deg ledges!)
        translate([-1, -1, 0]) rotate([45, 0, 0]) cube([167, 3, 3]);
        translate([-1, 70, 0]) rotate([45, 0, 0]) cube([167, 3, 3]);
        // Underside silicone anti-slip pad recesses
        for (px = [18, 147], py = [14, 56]) {
            translate([px, py, -1]) cylinder(h=3.0, d=12.2, $fn=20);
        }
        // True locking bowtie dovetail sockets on BOTH ends
        translate([0, 35, -1])   linear_extrude(height = 20) bowtie_2d(0.20);
        translate([165, 35, -1]) linear_extrude(height = 20) bowtie_2d(0.20);
    }
}

// 4x True locking bowtie dovetail connector keys (PLA Orange accent!)
module dovetail_keys() {
    for (i = [0 : 3]) {
        translate([i * 28, 0, 0])
        linear_extrude(height = 16.0) bowtie_2d(0.0);
    }
}

// Fast 3-Variation Coupon: varA=0.15, varB=0.20, varC=0.30 mm bowtie fit + matching male key!
module coupon_varABC() {
    vars = [0.15, 0.20, 0.30];
    for (i = [0 : 2]) {
        g = vars[i];
        translate([i * 36, 0, 0]) {
            difference() {
                cube([30, 32, 12]);
                translate([15, 32, -1]) rotate([0, 0, 90]) linear_extrude(height = 14) bowtie_2d(g);
                for (n = [0 : i]) translate([4 + n*5, -0.5, 7]) cube([2, 2.5, 6]);
            }
        }
    }
    // Matching male bowtie test plug right on the same coupon plate!
    translate([51, -18, 0]) linear_extrude(height = 12.0) bowtie_2d(0.0);
}

if      (part == "kicker_ramp")   kicker_ramp();
else if (part == "manual_box")    manual_box();
else if (part == "dovetail_keys") dovetail_keys();
else if (part == "coupon_varABC") coupon_varABC();
else                              manual_box();
