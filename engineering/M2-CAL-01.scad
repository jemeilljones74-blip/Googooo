// M2-CAL-01 — LUMEN CAD calibration and geometry validation article
// PARAMETRIC CONCEPT MODEL — NOT RELEASED FOR MANUFACTURE.
// Units: millimetres. Proposed nominal dimensions; confirm before fabrication.
plate_x=100; plate_y=60; plate_z=8;
corner_hole_d=6; corner_offset_x=12; corner_offset_y=12;
center_hole_d=12; slot_length=24; slot_width=6;
slot_center_x=0; slot_center_y=20;
$fn=96;
module rounded_slot(length,width,height){
 hull(){
  translate([-(length-width)/2,0,-0.1]) cylinder(d=width,h=height+0.2);
  translate([(length-width)/2,0,-0.1]) cylinder(d=width,h=height+0.2);
 }
}
difference(){
 translate([-plate_x/2,-plate_y/2,0]) cube([plate_x,plate_y,plate_z]);
 for(x=[-1,1],y=[-1,1])
  translate([x*(plate_x/2-corner_offset_x),y*(plate_y/2-corner_offset_y),-0.1])
   cylinder(d=corner_hole_d,h=plate_z+0.2);
 translate([0,0,-0.1]) cylinder(d=center_hole_d,h=plate_z+0.2);
 translate([slot_center_x,slot_center_y,0]) rounded_slot(slot_length,slot_width,plate_z);
}
