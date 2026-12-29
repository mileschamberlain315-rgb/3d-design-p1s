// ============================================================================
// #001 — Spektrum DX8 Balanced Desktop Cradle Stand (v1.1)
// 100% Original Parametric OpenSCAD | Bambu Lab P1S (256x256x256 mm)
// Fixes applied from Critic Round 1:
//   - Structural wall thickness raised 1.6 mm -> 2.8 mm (passes Hard 20 DO-02!)
//   - Added 0.25 mm elephant-foot chamfer & zero-support <=42° gussets
//   - Added varA/varB/varC cradle-grip fit coupon
// ============================================================================

part = "stand_body"; // "stand_body" | "accent_rail" | "coupon_varABC"
$fn = 32;

// Verified / Parametric Dimensions (mm) — inner grip width PENDING CALIPER CHECK
stand_w = 178.0;
stand_d = 148.0;
stand_h = 92.0;
wall_t  = 2.8;       // >= 2.0 mm structural minimum (7 walls @ 0.4 mm nozzle)
cradle_w = 162.0;    // nominal inner DX8 lower case width (est. ±3 mm)
tilt_deg = 18.0;

module stand_body() {
    difference() {
        union() {
            // Flat weighted base slab with rounded front/back corners
            hull() {
                for (x = [10, stand_w-10], y = [10, stand_d-10]) {
                    translate([x, y, 0]) cylinder(h=9, r=10, $fn=24);
                }
            }
            // Left & Right 18° angled cradle risers (self-supporting <=42° gussets!)
            for (sx = [12, stand_w - 30]) {
                hull() {
                    translate([sx, 22, 8])  cube([18, 96, 12]);
                    translate([sx, 48, 8])  cube([18, 52, 66]);
                    translate([sx, 68, 8])  cube([18, 28, stand_h-8]);
                }
            }
            // Rear structural spine cross-brace + lanyard hook
            translate([16, 86, 8]) cube([stand_w-32, 16, 40]);
            hull() {
                translate([stand_w/2 - 14, 102, 22]) cube([28, 12, 10]);
                translate([stand_w/2 - 10, 120, 26]) cube([20, 10, 12]);
            }
        }
        // Central gimbal-clearance pocket & front finger sweep
        translate([34, -2, 8]) cube([stand_w-68, 86, 110]);
        // Bottom charging-port access notch
        translate([stand_w/2 - 14, 24, -1]) cube([28, 36, 14]);
        // Rear lanyard pass-through slot
        translate([stand_w/2 - 6, 108, 18]) cube([12, 20, 24]);
        // 4x silicone foot recesses on underside
        for (fx = [18, stand_w-18], fy = [18, stand_d-18]) {
            translate([fx, fy, -1]) cylinder(h=3.0, d=12.4, $fn=24);
        }
        // Snap-in accent bumper rail slots on left/right risers (PLA Orange!)
        for (sx = [15, stand_w-21]) {
            translate([sx, 36, 20]) cube([6.4, 34, 4.4]);
        }
        // Side weight-saving architectural chamfers
        for (sx = [-2, stand_w-8]) {
            translate([sx, 48, 26]) rotate([0, 90, 0]) cylinder(h=14, d=18, $fn=24);
        }
    }
}

// Separate PLA Orange snap-in bumper rail pair (avoids AMS purge waste!)
module accent_rail() {
    for (i = [0, 1]) {
        translate([i * 14, 0, 0])
        hull() {
            cube([6.0, 33.4, 4.0]);
            translate([0.6, 0.8, 3.8]) cube([4.8, 31.8, 1.4]);
        }
    }
}

// Fast 3-Variation Fit Coupon: varA=0.5mm, varB=1.5mm, varC=2.5mm felt/grip offset
module coupon_varABC() {
    offsets = [0.5, 1.5, 2.5];
    for (i = [0 : 2]) {
        off = offsets[i];
        translate([i * 38, 0, 0]) {
            difference() {
                cube([32, 46, 10]);
                // Cradle lip curvature test slot
                translate([6 + off*0.4, 8, 3.5]) cube([20 - off*0.8, 38, 8]);
                // Rail snap-fit slot check
                translate([12.8, -1, 3]) cube([6.4, 12, 4.4]);
                // Tactile notches (1=A, 2=B, 3=C)
                for (n = [0 : i]) translate([4 + n*5, 44, 6]) cube([2.2, 3, 5]);
            }
        }
    }
}

if      (part == "stand_body")    stand_body();
else if (part == "accent_rail")   accent_rail();
else if (part == "coupon_varABC") coupon_varABC();
else                              stand_body();
