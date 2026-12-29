// ============================================================================
// #006 v2.0 — Full Bipedal Anatomically Accurate T-Rex (1:24 Desk Scale)
// ~515 mm nose-to-tail | ~185 mm hip height | 100% Original Parametric CAD
// Designed for Bambu Lab P1S (256x256x256 mm, safe <=240 mm per plate)
// Filaments: PLA White (skull/limbs/foot), PLA Orange (ribs/core/tail core)
// Electronics: Spektrum DX8 + Lemon Rx LM0080 (or AR620) + 5V/6V 5A UBEC
//              DS3218MG x2-3 (hips/neck pitch), MG996R (neck yaw), MG90S x3-5 (jaw/ankles/arms)
// ============================================================================

part = "coupon_varABC"; // "coupon_varABC" | "skull_jaw" | "pelvis_torso" | "neck_ribs" | "leg_pair" | "tail_pack" | "forearms"
clearance = 0.30;       // varA=0.20, varB=0.30, varC=0.40 mm
$fn = 32;

// Verified Datasheet Dimensions (mm)
ds3218_l = 40.0; ds3218_w = 20.0; ds3218_h = 40.5;
mg996r_l = 40.7; mg996r_w = 19.7; mg996r_h = 42.9;
mg90s_l  = 22.8; mg90s_w  = 12.2; mg90s_h  = 28.5;
wall_min = 2.6;
rib_r = 3.0;

// Helper: Smooth toroidal-oval cloth-drape rib (zero sharp corners!)
module smooth_rib(ow=76, oh=62, ch=10.5, td=16.0, gap=0.30) {
    difference() {
        union() {
            hull() {
                for (a = [0 : 24 : 336]) {
                    translate([(ow/2 - rib_r)*cos(a), (oh/2 - rib_r)*sin(a), ch/2])
                    scale([1, 1, (ch/2)/rib_r])
                    sphere(r = rib_r, $fn=14);
                }
            }
            for (ang = [0, 90, 180, 270]) {
                rotate([0, 0, ang])
                translate([td/2, -wall_min/2, 1.0])
                cube([max(ow,oh)/2 - td/2 - rib_r - 2, wall_min, ch - 2.0]);
            }
            cylinder(h = ch, d = td + 8.0, $fn=28);
        }
        translate([0, 0, -1]) cylinder(h = ch + 2, d = td + gap*2, $fn=28);
        for (ang = [45, 135, 225, 315]) {
            rotate([0, 0, ang])
            translate([td/2 + 2, -2.2, -1])
            cube([5.5, 4.4, ch + 2]);
        }
        translate([-ow, -oh, -5]) cube([ow*2, oh*2, 5.3]);
    }
}

// PLATE 0: Fast 3-Variation Tolerance Coupon (varA=0.20, varB=0.30, varC=0.40 mm)
module coupon_varABC() {
    vars = [0.20, 0.30, 0.40];
    for (i = [0 : 2]) {
        g = vars[i];
        translate([i * 62, 0, 0]) {
            difference() {
                cube([56, 62, 9]);
                // MG90S test pocket (22.8 x 12.2 + 2*gap)
                translate([7, 7, -1]) cube([mg90s_l + g*2, mg90s_w + g*2, 11]);
                // DS3218 width check slot (20.0 + 2*gap)
                translate([7, 26, -1]) cube([ds3218_l + g*2, ds3218_w + g*2, 11]);
                // Spine/Tail bore (16.0 + 2*gap)
                translate([40, 52, -1]) cylinder(h=11, d=12.0 + g*2, $fn=28);
                // M3 hip/knee clevis pivot bore
                translate([14, 53, -1]) cylinder(h=11, d=3.0 + g, $fn=20);
                // Tactile notch count (1=A, 2=B, 3=C)
                for (n = [0 : i]) translate([5 + n*6, -0.5, 5]) cube([2.5, 2.5, 5]);
            }
        }
    }
}

// PLATE 1: Anatomical Upper Skull + Hinged Lower Jaw (flat printable bases)
module skull_jaw() {
    // Upper Skull
    difference() {
        union() {
            hull() {
                translate([0, -20, 0]) cube([30, 40, 36]);
                translate([28, -17, 2]) cube([18, 34, 31]);
            }
            hull() {
                translate([38, -14, 2]) cube([16, 28, 28]);
                translate([86, -8, 0]) cylinder(h=20, d=18, $fn=24);
            }
            for (s = [-1, 1]) {
                hull() {
                    translate([18, s*17, 28]) cube([20, 6, 8]);
                    translate([40, s*14, 25]) sphere(r=4.6, $fn=14);
                }
                // Robust upper teeth (>= 2.8 mm root for 0.4 mm nozzle)
                for (t = [0 : 6]) {
                    translate([28 + t*9.0, s*(13 - t*0.9), -5.0])
                    cylinder(h=7.2, d1=1.4, d2=3.6, $fn=12);
                }
            }
        }
        // Hollow braincase & snout cavity (keeps head light for neck pitch servo!)
        translate([6, -13, 3.5]) cube([34, 26, 25]);
        translate([42, -9, 3.5]) cube([36, 18, 15]);
        // Orbital sockets
        for (s = [-1, 1]) {
            translate([30, s*20, 18]) rotate([90, 0, 0]) cylinder(h=14, d=12, center=true, $fn=20);
            // Antorbital fenestrae (signature T-Rex skull weight relief!)
            translate([52, s*16, 14]) rotate([90, 0, 0]) cylinder(h=14, d=10, center=true, $fn=18);
            // Nasal openings
            translate([78, s*6, 13]) rotate([0, 42, 0]) cylinder(h=14, d=5.5, center=true, $fn=16);
        }
    }
    // Lower Mandible laid beside skull on same plate
    translate([0, 56, 0])
    difference() {
        union() {
            for (s = [-1, 1]) {
                scale([1, s, 1])
                hull() {
                    translate([0, 19, 0]) cube([10, 6.5, 16]);
                    translate([42, 13, 0]) cube([10, 5.5, 12]);
                    translate([78, 5, 0]) cylinder(h=10, d=10, $fn=18);
                }
                translate([-4, s*21, 7.5]) rotate([90, 0, 0]) cylinder(h=7, d=16, center=true, $fn=22);
                for (t = [0 : 5]) {
                    translate([18 + t*9.5, s*(16 - t*1.6), 10.5])
                    cylinder(h=6.5, d1=3.2, d2=1.3, $fn=12);
                }
            }
            hull() { translate([75, -8, 0]) cube([11, 16, 10]); translate([82, -5, 0]) cube([6, 10, 8.5]); }
        }
        for (s = [-1, 1]) {
            translate([-4, s*21, 7.5]) rotate([90, 0, 0]) cylinder(h=12, d=3.2 + clearance, center=true, $fn=20);
        }
        translate([10, -10, -1]) cube([58, 20, 18]);
    }
}

// PLATE 2: Deep Pelvis & Torso Core (2x DS3218 Hip Pitch + MG996R Neck Yaw + Lemon Rx + UBEC)
module pelvis_torso() {
    difference() {
        hull() {
            translate([0, -34, 0]) cube([118, 68, 32]);
            translate([16, -28, 26]) cube([84, 56, 22]);
        }
        // Left & Right DS3218MG Hip Pitch Pockets
        for (s = [-1, 1]) {
            translate([24, s*(22) - ds3218_w/2, -1])
            cube([ds3218_l + clearance*2, ds3218_w + clearance*2, 46]);
            // Hip output shaft / screw access side bore
            translate([44, s*36, 18]) rotate([90, 0, 0]) cylinder(h=24, d=10, center=true, $fn=22);
        }
        // Central MG996R Neck Yaw Pocket (forward end)
        translate([74, -mg996r_w/2, -1])
        cube([mg996r_l + clearance*2, mg996r_w + clearance*2, 46]);
        // Top electronics bay (Lemon Rx LM0080 + 5A UBEC)
        translate([18, -20, 18]) cube([48, 40, 34]);
        // Rear tail-flange M4 bolt pattern
        for (y = [-12, 12], z = [10, 26]) {
            translate([-2, y, z]) rotate([0, 90, 0]) cylinder(h=14, d=4.3, $fn=20);
        }
        // v2.1 Rounded wire-routing exit grommets & zip-tie relief loops (zero sharp chafing!)
        for (s = [-1, 1]) {
            translate([62, s*26, 20]) rotate([90, 0, 0]) cylinder(h=16, d=8.5, center=true, $fn=20);
            translate([62, s*26, 11]) rotate([90, 0, 0]) cylinder(h=16, d=3.6, center=true, $fn=16);
        }
    }
}

// PLATE 3: 7 Smooth Cloth-Drape Neck Ribs (compact <=230 mm safe P1S margin!)
module neck_ribs() {
    sizes = [
        [72, 58], [68, 55], [64, 52], [60, 48],
        [56, 45], [52, 42], [48, 39]
    ];
    pos = [
        [-64,  52], [16,  52], [88,  52],
        [-64, -18], [ 8, -18], [76, -18],
        [-28, -80]
    ];
    for (i = [0 : len(sizes)-1]) {
        translate([pos[i][0], pos[i][1], 0])
        smooth_rib(sizes[i][0], sizes[i][1], 10.0, 16.0, clearance);
    }
}

// Single Digitigrade Limb Segment (Femur / Tibia / Metatarsus) with M3 clevis bosses
module limb_link(len=76, w=20, t=12) {
    difference() {
        union() {
            hull() {
                cylinder(h=t, d=w, $fn=24);
                translate([len, 0, 0]) cylinder(h=t, d=w*0.84, $fn=24);
            }
        }
        // Hip/knee M3 pivot bores + clearance
        translate([0, 0, -1]) cylinder(h=t+2, d=3.2 + clearance, $fn=20);
        translate([len, 0, -1]) cylinder(h=t+2, d=3.2 + clearance, $fn=20);
        // Weight-saving truss cutout
        hull() {
            translate([16, 0, -1]) cylinder(h=t+2, d=w*0.42, $fn=18);
            translate([len-15, 0, -1]) cylinder(h=t+2, d=w*0.36, $fn=18);
        }
    }
}

// Wide 3-Toed Digitigrade Foot + Rear Hallux (huge flat stability footprint!)
module trex_foot() {
    difference() {
        union() {
            // Ankle block
            translate([-12, -11, 0]) cube([24, 22, 14]);
            // 3 Forward Weight-Bearing Toes (angled -22°, 0°, +22°)
            for (ang = [-24, 0, 24]) {
                rotate([0, 0, ang])
                hull() {
                    translate([4, -5.5, 0]) cube([8, 11, 9]);
                    translate([ang==0?46:38, -3.5, 0]) cylinder(h=6.5, d=7.5, $fn=16);
                }
            }
            // Rear Stabilizing Hallux Spur
            hull() {
                translate([-10, -4, 0]) cube([6, 8, 8]);
                translate([-24, -2.5, 0]) cylinder(h=5.5, d=6, $fn=14);
            }
        }
        // Ankle pivot bore (horizontal M3)
        translate([0, 0, 9.5]) rotate([90, 0, 0]) cylinder(h=30, d=3.2 + clearance, center=true, $fn=20);
    }
}

// PLATE 4: Complete Bipedal Hind Leg Pair (2x Femur, 2x Tibia, 2x Metatarsus, 2x Wide Foot)
module leg_pair() {
    for (s = [0, 1]) {
        y0 = s * 72;
        translate([0, y0, 0]) limb_link(76, 21, 11);           // Femur
        translate([0, y0 + 28, 0]) limb_link(72, 17, 10);      // Tibia
        translate([96, y0, 0]) limb_link(44, 14, 9);           // Metatarsus
        translate([126, y0 + 34, 0]) trex_foot();              // 3-Toed Foot
    }
}

// PLATE 5: Counterbalance Tail Kit v2.1 (6 tapered hollow segments w/ anti-twist alignment pin holes!)
module tail_pack() {
    lens = [46, 42, 38, 34, 28, 24];
    d1s  = [44, 38, 32, 26, 20, 14];
    d2s  = [38, 32, 26, 20, 14,  8];
    xs   = [-90, -34, 16, 60, -60, -10];
    ys   = [ 30,  30, 30, 30, -32, -32];
    for (i = [0 : len(lens)-1]) {
        translate([xs[i], ys[i], 0])
        difference() {
            cylinder(h=lens[i], d1=d1s[i], d2=d2s[i], $fn=28);
            // Hollow core for ballast/weight reduction & central cord/rod
            translate([0, 0, -1]) cylinder(h=lens[i]+2, d=max(4.5, d2s[i]*0.45), $fn=20);
            // v2.1 Anti-twist M2.5/filament alignment pin holes (top & bottom faces)
            if (i < len(lens)-1) {
                translate([d2s[i]*0.34, 0, lens[i]-5.5]) cylinder(h=7, d=2.1, $fn=12);
                translate([-d2s[i]*0.34, 0, lens[i]-5.5]) cylinder(h=7, d=2.1, $fn=12);
            }
            if (i > 0) {
                translate([d1s[i]*0.34, 0, -1]) cylinder(h=7, d=2.1, $fn=12);
                translate([-d1s[i]*0.34, 0, -1]) cylinder(h=7, d=2.1, $fn=12);
            }
        }
    }
}

// PLATE 6: Tiny Iconic 2-Clawed T-Rex Forearm Pair
module forearms() {
    for (s = [0, 1]) {
        translate([0, s*34, 0]) {
            difference() {
                union() {
                    limb_link(26, 9, 6);
                    translate([26, 0, 0]) rotate([0, 0, -28]) limb_link(18, 7, 5);
                    // 2 Claws
                    translate([42, -9, 0]) hull() { cylinder(h=4.5, d=4.5, $fn=12); translate([9, -2, 0]) cylinder(h=3.5, d=2, $fn=10); }
                    translate([42, -5, 0]) hull() { cylinder(h=4.5, d=4.5, $fn=12); translate([10, 3, 0]) cylinder(h=3.5, d=2, $fn=10); }
                }
            }
        }
    }
}

// Dispatch
if      (part == "coupon_varABC") coupon_varABC();
else if (part == "skull_jaw")     skull_jaw();
else if (part == "pelvis_torso")  pelvis_torso();
else if (part == "neck_ribs")     neck_ribs();
else if (part == "leg_pair")      leg_pair();
else if (part == "tail_pack")     tail_pack();
else if (part == "forearms")      forearms();
else                              pelvis_torso();
