// ============================================================================
// #005 — Static RC Aircraft / Heli Bench Cradle & LiPo Checker Dock (v1.1)
// STATIC BENCH DISPLAY & MAINTENANCE ONLY — ZERO high-RPM flight-critical rotors!
// Fixes applied from Critic Round 1:
//   - Added TPU/felt liner pocket depth on skid saddles (prevents scratching anodized skids!)
//   - Added varA/varB/varC skid-tube notch coupon (±0.4 mm)
// ============================================================================

part = "cradle_pair"; // "cradle_pair" | "checker_dock" | "coupon_varABC"
$fn = 24;

// Single static bench cradle upright with TPU/felt-lined skid saddles
module single_cradle(skid_d=8.4) {
    difference() {
        union() {
            // Wide flat base with zero-support <=42° tapered ribs
            hull() {
                cube([132, 28, 8]);
                translate([10, 4, 42]) cube([112, 20, 6]);
            }
            // Twin raised skid capture horns
            for (sx = [14, 102]) {
                translate([sx, 4, 42]) cube([16, 20, 14]);
            }
        }
        // Left & right skid saddle notches (extra 1.2 mm liner margin for felt/TPU tape!)
        for (sx = [22, 110]) {
            translate([sx, -1, 51]) rotate([-90, 0, 0]) cylinder(h=30, d=skid_d + 1.2, $fn=20);
        }
        // Center weight-saving arch
        translate([66, -1, 20]) rotate([-90, 0, 0]) cylinder(h=30, d=26, $fn=24);
    }
}

module cradle_pair() {
    single_cradle(8.4);
    translate([0, 42, 0]) single_cradle(8.4);
}

// Companion bench LiPo voltage checker & XT60/hex-driver dock (PLA Orange)
module checker_dock() {
    difference() {
        cube([96, 56, 24]);
        // Standard LiPo cell checker pocket (est. 42 x 26 mm — PENDING CALIPER VERIFICATION)
        translate([10, 14, 6]) cube([43, 27, 22]);
        // 3x RC hex-driver vertical tool holes (1.5 / 2.0 / 2.5 mm handles ~Ø10.5 mm)
        for (y = [12, 28, 44]) {
            translate([74, y, 4]) cylinder(h=24, d=10.8, $fn=20);
        }
    }
}

// Fast 3-Variation Coupon: varA=7.6, varB=8.4, varC=9.2 mm skid-tube saddle
module coupon_varABC() {
    ds = [7.6, 8.4, 9.2];
    for (i = [0 : 2]) {
        translate([i * 34, 0, 0]) {
            difference() {
                cube([28, 22, 22]);
                translate([14, -1, 18]) rotate([-90, 0, 0]) cylinder(h=24, d=ds[i], $fn=20);
                for (n = [0 : i]) translate([4 + n*5, -0.5, 4]) cube([2, 2.5, 6]);
            }
        }
    }
}

if      (part == "cradle_pair")   cradle_pair();
else if (part == "checker_dock")  checker_dock();
else if (part == "coupon_varABC") coupon_varABC();
else                              cradle_pair();
