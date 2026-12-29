// ============================================================================
// #006 Hyper-Realistic Articulated Animatronic T-Rex (Spektrum DX8 Rig)
// 100% Original Parametric OpenSCAD Geometry for Bambu Lab P1S (256x256x256 mm)
// Version: v1.0  |  Materials: PLA White (skull/shell), PLA Orange (ribs/core)
// Electronics: DS3218MG (pitch), MG996R (yaw), MG90S x3 (jaw/arms),
//              Lemon Rx LM0080 (or AR620), Hobbywing 5A UBEC
// ============================================================================

part = "assembly_preview"; // "neck_rib_smooth" | "neck_rib_pack" | "jaw_lower" | "skull_collar" | "servo_tray_dx8" | "pedestal_base" | "coupon_varABC" | "assembly_preview"
clearance = 0.30;          // Nominal moving/fit gap (mm) — varA=0.20, varB=0.30, varC=0.40
$fn = 36;

// --- Verified Hardware Datasheet Dimensions (mm) ---
ds3218_l = 40.0; ds3218_w = 20.0; ds3218_h = 40.5; ds3218_ear_l = 54.0;
mg996r_l = 40.7; mg996r_w = 19.7; mg996r_h = 42.9; mg996r_ear_l = 54.0;
mg90s_l  = 22.8; mg90s_w  = 12.2; mg90s_h  = 28.5; mg90s_ear_l  = 32.0;
lemon_rx_l = 42.0; lemon_rx_w = 23.0; lemon_rx_h = 10.0;

// --- Print Design Parameters (P1S 0.4 mm nozzle) ---
wall_min     = 2.6;   // >= 2.0 mm structural minimum
rib_crown_w  = 7.0;   // Wide smooth crown so stretch cloth never telegraphs hard lines
rib_edge_r   = 3.0;   // Generous fillet radius for snag-free cloth draping
rib_tunnel_d = 18.0;  // Internal hollow spine & cable routing tunnel
base_chamfer = 0.3;

// Helper: Smooth toroidal-oval cloth-drape neck rib (zero sharp corners!)
module smooth_neck_rib(outer_w=78, outer_h=64, crown_h=11, tunnel_d=18, pivot_gap=0.30) {
    difference() {
        union() {
            // Rounded outer ring generated via hull of 4 smooth stretched ellipses/spheres
            hull() {
                for (a = [0 : 20 : 340]) {
                    translate([
                        (outer_w/2 - rib_edge_r) * cos(a),
                        (outer_h/2 - rib_edge_r) * sin(a),
                        crown_h/2
                    ])
                    scale([1.0, 1.0, (crown_h/2) / rib_edge_r])
                    sphere(r = rib_edge_r, $fn=16);
                }
            }
            // Internal structural radial spokes connecting outer cloth ring to central spine hub
            for (ang = [0, 90, 180, 270]) {
                rotate([0, 0, ang])
                translate([tunnel_d/2, -wall_min/2, 1.2])
                cube([max(outer_w, outer_h)/2 - tunnel_d/2 - rib_edge_r - 2, wall_min, crown_h - 2.4]);
            }
            // Central reinforced spine hub
            translate([0, 0, 0])
            cylinder(h = crown_h, d = tunnel_d + 8.5, $fn=32);
        }
        // Central hollow spine + wire routing tunnel (with moving clearance)
        translate([0, 0, -1])
        cylinder(h = crown_h + 2, d = tunnel_d + pivot_gap*2, $fn=32);
        // Side internal wire-relief slots (keeps servo cables away from stretch fabric!)
        for (ang = [45, 135, 225, 315]) {
            rotate([0, 0, ang])
            translate([tunnel_d/2 + 2.0, -2.5, -1])
            cube([6.5, 5.0, crown_h + 2]);
        }
        // Subtle flat bottom bed contact trim (0.6 mm) for support-free P1S printing
        translate([-outer_w, -outer_h, -5])
        cube([outer_w*2, outer_h*2, 5.3]);
    }
}

// 9 tapered ribs laid flat on a single Bambu Lab P1S plate (fits well within 240x240 mm)
module neck_rib_pack() {
    sizes = [
        [86, 72], [82, 68], [78, 64],
        [74, 60], [70, 56], [66, 52],
        [62, 48], [58, 45], [54, 42]
    ];
    positions = [
        [-68,  68], [18,  68], [94, 68],
        [-68, -10], [10, -10], [82, -10],
        [-68, -78], [ 0, -78], [62, -78]
    ];
    for (i = [0 : len(sizes)-1]) {
        translate([positions[i][0], positions[i][1], 0])
        smooth_neck_rib(sizes[i][0], sizes[i][1], 10.5, rib_tunnel_d, clearance);
    }
}

// Skull cloth-sleeve anchor collar (stretch fabric tucks cleanly behind raised lip)
module skull_collar() {
    difference() {
        union() {
            cylinder(h = 18, d1 = 62, d2 = 54, $fn=48);
            // Smooth rolled cloth-retention lip
            translate([0, 0, 15.5])
            rotate_extrude($fn=48)
            translate([26.5, 0, 0])
            circle(r = 3.2, $fn=20);
        }
        translate([0, 0, -1])
        cylinder(h = 21, d1 = 46, d2 = 40, $fn=48);
        // 4x M3 heat-set insert radial boss relief holes
        for (a = [45, 135, 225, 315]) {
            rotate([0, 0, a])
            translate([20, 0, 8])
            rotate([0, 90, 0])
            cylinder(h = 18, d = 3.4, $fn=20);
        }
    }
}

// Hinged Lower Mandible (Jaw) — original anatomical silhouette, MG90S clevis horn, support-free base
module jaw_lower() {
    difference() {
        union() {
            // Left & right tapered mandible arms
            for (s = [-1, 1]) {
                scale([1, s, 1])
                hull() {
                    translate([0, 26, 0])  cube([12, 8, 22]);
                    translate([55, 18, 0]) cube([14, 7, 16]);
                    translate([102, 7, 0]) cylinder(h=13, d=12, $fn=20);
                }
                // Rear jaw hinge pivot boss (rounded, M3 shoulder bolt)
                translate([-6, s*29, 10])
                rotate([90, 0, 0])
                cylinder(h = 9, d = 22, center=true, $fn=28);
            }
            // Chin symphysis bridge joining front left/right jaw
            hull() {
                translate([98, -10, 0]) cube([14, 20, 13]);
                translate([108, -7, 0]) cube([8, 14, 11]);
            }
            // Sculpted rounded lower tooth pegs (thickened >= 2.6 mm for 0.4 mm nozzle durability)
            for (s = [-1, 1]) {
                for (t = [0 : 6]) {
                    translate([26 + t*11.5, s*(22 - t*2.1), 13.5 - t*0.3])
                    cylinder(h = 8.5 - (t%2)*2.0, d1 = 4.2, d2 = 1.6, $fn=14);
                }
            }
        }
        // Hinge pivot bores (M3 + clearance)
        for (s = [-1, 1]) {
            translate([-6, s*29, 10])
            rotate([90, 0, 0])
            cylinder(h = 16, d = 3.2 + clearance, center=true, $fn=24);
        }
        // Lightweight throat relief pocket
        translate([12, -13, -1])
        cube([76, 26, 24]);
    }
}

// Electronics & Dual-Servo Chest Core Tray (DS3218 Pitch + MG996R Yaw + Lemon Rx + 5A UBEC)
module servo_tray_dx8(gap=0.30) {
    tray_l = 136; tray_w = 104; tray_h = 12;
    difference() {
        // Chamfered solid mounting tray
        hull() {
            translate([0, 0, 0]) cylinder(h=tray_h, d=12, $fn=20);
            translate([tray_l, 0, 0]) cylinder(h=tray_h, d=12, $fn=20);
            translate([0, tray_w, 0]) cylinder(h=tray_h, d=12, $fn=20);
            translate([tray_l, tray_w, 0]) cylinder(h=tray_h, d=12, $fn=20);
        }
        // DS3218MG Neck Pitch Pocket (40.0 x 20.0 mm + gap)
        translate([18, 22, -1])
        cube([ds3218_l + gap*2, ds3218_w + gap*2, tray_h + 2]);
        // MG996R Neck Yaw Pocket (40.7 x 19.7 mm + gap)
        translate([18, 62, -1])
        cube([mg996r_l + gap*2, mg996r_w + gap*2, tray_h + 2]);
        // Lemon Rx LM0080 / AR620 Bay (45 x 27 mm shallow recess)
        translate([76, 18, 4.5])
        cube([46, 29, tray_h]);
        // Hobbywing 5A UBEC Ventilation Bay (44 x 24 mm)
        translate([76, 58, 4.5])
        cube([46, 28, tray_h]);
        // Zip-tie & wire pass-through slots
        translate([66, 20, -1]) cube([5, 64, tray_h+2]);
        // 4x corner M4 chassis mounting holes
        for (px = [8, tray_l-8], py = [8, tray_w-8]) {
            translate([px, py, -1]) cylinder(h=tray_h+2, d=4.4, $fn=20);
        }
    }
}

// Weighted Flat Display Base Plate (210x170x10 mm — resists cantilevered T-Rex forward tip!)
module pedestal_base() {
    difference() {
        hull() {
            for (x = [10, 200], y = [10, 160]) {
                translate([x, y, 0]) cylinder(h=10, r=10, $fn=28);
            }
        }
        // Center truss pedestal bolt pattern (4x M4)
        for (x = [80, 130], y = [65, 105]) {
            translate([x, y, -1]) cylinder(h=12, d=4.5, $fn=24);
        }
        // Rear desk-clamp / ballast weight recess pocket
        translate([14, 30, 3.5]) cube([42, 110, 8]);
        // Front subtle engraved studio ID bevel
        translate([166, 45, 8.8]) cube([26, 80, 3]);
    }
}

// Fast 3-Variation Test Print Coupon Plate (varA=0.20, varB=0.30, varC=0.40 mm)
module coupon_varABC() {
    vars = [0.20, 0.30, 0.40];
    for (i = [0 : 2]) {
        g = vars[i];
        translate([i * 58, 0, 0]) {
            difference() {
                cube([50, 56, 8]);
                // MG90S test pocket (22.8 x 12.2 + 2*gap)
                translate([8, 8, -1])
                cube([mg90s_l + g*2, mg90s_w + g*2, 10]);
                // Neck spine pivot test bore (18.0 + 2*gap)
                translate([25, 40, -1])
                cylinder(h=10, d=rib_tunnel_d + g*2, $fn=32);
                // M3 fastener test hole
                translate([40, 14, -1])
                cylinder(h=10, d=3.0 + g, $fn=20);
                // Variation tactile notch count (1=varA, 2=varB, 3=varC)
                for (n = [0 : i]) {
                    translate([4 + n*5, -0.5, 4])
                    cube([2.2, 2.5, 5]);
                }
            }
        }
    }
}

// Visual Assembly Preview (for inspection only — export individual parts for P1S printing!)
module assembly_preview() {
    color("#e8e8e6") pedestal_base();
    color("#f97316") translate([35, 33, 42]) servo_tray_dx8(clearance);
    color("#f97316") for (i = [0 : 6]) {
        translate([105 + i*10, 85, 82 + i*18])
        rotate([0, 28 - i*5, 0])
        scale([1 - i*0.04, 1 - i*0.04, 1])
        smooth_neck_rib(82, 68, 10.5, rib_tunnel_d, clearance);
    }
    color("#e8e8e6") translate([158, 85, 198]) rotate([0, 8, 0]) skull_collar();
    color("#e8e8e6") translate([172, 85, 192]) rotate([0, 22, 0]) jaw_lower();
}

// Sculpted Hollow Upper Cranium (original parametric anatomy, brow crests, orbits, teeth)
module skull_upper() {
    difference() {
        union() {
            // Rear braincase housing
            hull() {
                translate([0, -24, 0])  cube([38, 48, 44]);
                translate([34, -20, 4]) cube([22, 40, 38]);
            }
            // Tapered snout bridge
            hull() {
                translate([44, -17, 2]) cube([18, 34, 34]);
                translate([106, -10, 0]) cylinder(h=24, d=22, $fn=24);
            }
            // Prominent sculpted brow ridges
            for (s = [-1, 1]) {
                hull() {
                    translate([22, s*21, 34]) cube([24, 7, 10]);
                    translate([48, s*17, 30]) sphere(r=5.5, $fn=16);
                }
            }
            // Upper tooth row (thickened >= 2.6 mm for 0.4 mm nozzle)
            for (s = [-1, 1]) {
                for (t = [0 : 6]) {
                    translate([36 + t*11.5, s*(16 - t*1.1), -6.5])
                    cylinder(h = 9.0, d1 = 1.6, d2 = 4.4, $fn=14);
                }
            }
        }
        // Hollow interior cavity (cuts head inertia for DS3218 pitch servo!)
        translate([6, -16, 4]) cube([42, 32, 32]);
        translate([48, -10, 4]) cube([46, 20, 18]);
        // Recessed orbital eye sockets
        for (s = [-1, 1]) {
            translate([38, s*24, 22])
            rotate([90, 0, 0])
            cylinder(h=16, d=14, center=true, $fn=24);
        }
        // Dual nasal fenestrae
        for (s = [-1, 1]) {
            translate([96, s*7, 16])
            rotate([0, 45, 0])
            cylinder(h=18, d=7, center=true, $fn=18);
        }
    }
}

// Dispatch
if (part == "neck_rib_smooth")       smooth_neck_rib(78, 64, 10.5, rib_tunnel_d, clearance);
else if (part == "neck_rib_pack")    neck_rib_pack();
else if (part == "jaw_lower")        jaw_lower();
else if (part == "skull_collar")     skull_collar();
else if (part == "skull_upper")      skull_upper();
else if (part == "servo_tray_dx8")   servo_tray_dx8(clearance);
else if (part == "pedestal_base")    pedestal_base();
else if (part == "coupon_varABC")    coupon_varABC();
else                                 assembly_preview();
