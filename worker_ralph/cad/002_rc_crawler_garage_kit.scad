// ============================================================================
// #002 — 1/10 RC Crawler Scale Garage Kit (v1.1)
// 100% Original Unbranded Geometry | Bambu Lab P1S (256x256x256 mm)
// Fixes applied from Critic Round 1:
//   - Locking pins printed FLAT on PEI bed (never vertical Z-tension!)
//   - Explicit 0.25 mm elephant-foot chamfer on recovery board base
//   - Added varA/varB/varC sliding-post clearance coupon (0.20/0.30/0.40 mm)
// ============================================================================

part = "jack_stand_pack"; // "jack_stand_pack" | "recovery_boards" | "coupon_varABC"
clearance = 0.30;
$fn = 24;

// Single ratchet-style jack stand base (static display ONLY)
module jack_base() {
    difference() {
        union() {
            // Wide stable 4-leg tapered pyramid base
            hull() {
                translate([-18, -18, 0]) cube([36, 36, 3]);
                translate([-8, -8, 42])  cube([16, 16, 3]);
            }
            // Top collar flange
            translate([-9, -9, 42]) cube([18, 18, 5]);
        }
        // Hollow center post bore (moving clearance)
        translate([-5 - clearance, -5 - clearance, 6])
        cube([10 + clearance*2, 10 + clearance*2, 44]);
        // Side weight/realism lightening windows
        for (ang = [0, 90]) {
            rotate([0, 0, ang])
            translate([-22, -5.5, 9]) cube([44, 11, 22]);
        }
        // Horizontal locking pin hole
        translate([-14, 0, 38]) rotate([0, 90, 0]) cylinder(h=28, d=3.2 + clearance, $fn=16);
    }
}

// Adjustable saddle post (printed flat on bed for continuous XY layer strength!)
module jack_post_flat() {
    difference() {
        union() {
            cube([44, 10, 10]);
            // V-saddle axle cradle at end
            translate([44, -4, 0]) cube([7, 18, 10]);
        }
        // V-notch for 1/10 axle housing
        translate([51, 5, -1]) rotate([0, 0, 45]) cube([9, 9, 12]);
        // 4 height adjustment pin holes
        for (x = [10, 18, 26, 34]) {
            translate([x, 5, -1]) cylinder(h=12, d=3.2 + clearance, $fn=16);
        }
    }
}

// Flat-printed locking pin (strong XY extrusion lines — zero vertical snap risk!)
module flat_pin() {
    union() {
        cube([22, 3.0, 2.8]);
        translate([-3, -2.5, 0]) cube([3.2, 8.0, 2.8]); // easy finger grab head
    }
}

// 4x Jack Stand Pack + 4x Flat Posts + 4x Flat Pins on one P1S plate
module jack_stand_pack() {
    for (i = [0 : 3]) {
        translate([(i % 2) * 48, floor(i / 2) * 48, 0]) jack_base();
        translate([102, i * 24 - 10, 0]) jack_post_flat();
        translate([166, i * 16 - 4, 0]) flat_pin();
    }
}

// 2x Unbranded High-Traction Recovery Boards (132 x 38 x 6.5 mm, original diamond lugs)
module recovery_board() {
    difference() {
        union() {
            hull() {
                translate([4, 4, 0.25]) cylinder(h=5.25, r=4, $fn=16);
                translate([128, 4, 0.25]) cylinder(h=5.25, r=4, $fn=16);
                translate([4, 34, 0.25]) cylinder(h=5.25, r=4, $fn=16);
                translate([128, 34, 0.25]) cylinder(h=5.25, r=4, $fn=16);
                // Elephant-foot chamfer bottom rim
                translate([4.4, 4.4, 0]) cylinder(h=0.3, r=3.6, $fn=16);
                translate([127.6, 33.6, 0]) cylinder(h=0.3, r=3.6, $fn=16);
                translate([127.6, 4.4, 0]) cylinder(h=0.3, r=3.6, $fn=16);
                translate([4.4, 33.6, 0]) cylinder(h=0.3, r=3.6, $fn=16);
            }
            // Original chevron traction cleats
            for (x = [16 : 16 : 112], y = [8, 19, 30]) {
                translate([x, y, 5.2]) cylinder(h=2.0, d1=5.2, d2=3.0, $fn=6);
            }
        }
        // Drainage/mud relief slots & carry handles
        for (x = [24 : 24 : 104]) {
            translate([x, 12, -1]) cube([8, 4.5, 9]);
            translate([x, 22, -1]) cube([8, 4.5, 9]);
        }
        translate([6, 13, -1]) cube([6, 12, 9]);
        translate([120, 13, -1]) cube([6, 12, 9]);
    }
}

module recovery_boards() {
    recovery_board();
    translate([0, 48, 0]) recovery_board();
}

// Fast 3-Variation Test Coupon (varA=0.20, varB=0.30, varC=0.40 mm post & pin fit)
module coupon_varABC() {
    vars = [0.20, 0.30, 0.40];
    for (i = [0 : 2]) {
        g = vars[i];
        translate([i * 34, 0, 0]) {
            difference() {
                cube([28, 28, 12]);
                translate([9 - g, 9 - g, -1]) cube([10 + g*2, 10 + g*2, 14]);
                translate([-1, 14, 6]) rotate([0, 90, 0]) cylinder(h=30, d=3.2 + g, $fn=16);
                for (n = [0 : i]) translate([4 + n*5, -0.5, 7]) cube([2, 2.5, 6]);
            }
        }
    }
}

if      (part == "jack_stand_pack") jack_stand_pack();
else if (part == "recovery_boards") recovery_boards();
else if (part == "coupon_varABC")   coupon_varABC();
else                                jack_stand_pack();
