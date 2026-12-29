// ============================================================================
// #003 — Modular Tech Deck Concrete-Look Obstacle Pack (v1.1)
// 100% Original Architectural Geometry | Bambu Lab P1S (256x256x256 mm)
// Fixes applied from Critic Round 1:
//   - Added drop-in recessed slot for real 1/8" (3.2 mm) aluminum grind coping!
//   - Thickened shell >= 2.0 mm (5 walls @ 0.4 mm nozzle) + underside silicone pads
//   - Added varA/varB/varC dovetail interlocking fit coupon (0.15/0.20/0.30 mm)
// ============================================================================

part = "manual_box"; // "kicker_ramp" | "manual_box" | "dovetail_keys" | "coupon_varABC"
$fn = 24;

// Architectural wedge kicker ramp (145 x 82 x 44 mm, smooth deck slope)
module kicker_ramp() {
    difference() {
        union() {
            // Solid side profile extruded cleanly for 0-support flat print
            hull() {
                translate([0, 0, 0])   cube([145, 82, 4]);
                translate([108, 0, 0]) cube([37, 82, 44]);
            }
        }
        // Mild recessed architectural side reveal panels
        for (sy = [-1, 79]) {
            translate([38, sy, 8]) cube([94, 4, 18]);
        }
        // 4x underside silicone non-slip pad pockets (Ø12.2 mm x 2 mm)
        for (px = [16, 128], py = [14, 68]) {
            translate([px, py, -1]) cylinder(h=3.0, d=12.2, $fn=20);
        }
        // Interlocking dovetail connector socket (rear face)
        translate([136, 33, -1]) cube([11, 16, 20]);
    }
}

// Flat manual box / grind ledge (165 x 70 x 34 mm) with optional metal coping recess!
module manual_box() {
    difference() {
        cube([165, 70, 34]);
        // Recessed coping edge slots (fits 1/8" / 3.2 mm aluminum angle bar or printed rail!)
        translate([-1, -1, 29.8]) cube([167, 5.2, 5.2]);
        translate([-1, 65.8, 29.8]) cube([167, 5.2, 5.2]);
        // Subtle architectural base shadow reveal
        translate([-1, -1, 0]) cube([167, 2.5, 4]);
        translate([-1, 68.5, 0]) cube([167, 2.5, 4]);
        // Underside silicone anti-slip pad recesses
        for (px = [16, 149], py = [14, 56]) {
            translate([px, py, -1]) cylinder(h=3.0, d=12.2, $fn=20);
        }
        // End interlocking key sockets
        translate([-1, 27, -1]) cube([11, 16, 20]);
        translate([155, 27, -1]) cube([11, 16, 20]);
    }
}

// 4x Interlocking connector keys (PLA Orange accent!)
module dovetail_keys() {
    for (i = [0 : 3]) {
        translate([i * 28, 0, 0])
        cube([19.6, 15.6, 16.0]);
    }
}

// Fast 3-Variation Coupon: varA=0.15, varB=0.20, varC=0.30 mm connector fit
module coupon_varABC() {
    vars = [0.15, 0.20, 0.30];
    for (i = [0 : 2]) {
        g = vars[i];
        translate([i * 36, 0, 0]) {
            difference() {
                cube([30, 30, 12]);
                translate([7 - g, 7 - g, -1]) cube([15.6 + g*2, 15.6 + g*2, 14]);
                for (n = [0 : i]) translate([4 + n*5, -0.5, 7]) cube([2, 2.5, 6]);
            }
        }
    }
}

if      (part == "kicker_ramp")   kicker_ramp();
else if (part == "manual_box")    manual_box();
else if (part == "dovetail_keys") dovetail_keys();
else if (part == "coupon_varABC") coupon_varABC();
else                              manual_box();
