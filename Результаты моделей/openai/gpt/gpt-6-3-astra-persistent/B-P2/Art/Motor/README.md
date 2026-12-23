# Breakwater motor pool

These original models are authored in centimetres, +X forward, +Y right and +Z up. The generator scripts build the render surfaces directly, including baked vertex contact shading and the shared Mot.png detail sheet. They require Python 3.12 with NumPy, Pillow and SciPy, Clang and the standard macOS supplemental fonts.

Run generator commands from Art/Motor, using ../../.local/py/bin/python. Run atlas.py after changing texture sources and the corresponding asset generator after changing geometry. Passing save skips offline previews. Passing look refreshes previews without touching the model assets. All scratch files go under .cache in this directory.

MotorPose.inl is the runtime interface. Include it after CoreMinimal. Build FMotorState, assign Kind using EMotorKind and call MotorPose. The first Count entries of FMotorPose.Part give Name, Atlas and local Pose for the meshes. Transform the camera, aim and muzzle using the same vehicle root. MotorSpec returns nominal dimensions, moving-part limits and local hit boxes.

For an independent check of the kinematics and asset references run the following from this folder.

```sh
mkdir -p .cache
TMPDIR="$PWD/.cache" clang++ -O2 -Wall -Wextra -Werror -std=c++17 test_pose.cpp -o .cache/test_pose
.cache/test_pose ../../Content/Models
../../.local/py/bin/python validate.py
../../.local/py/bin/python sight_test.py
../../.local/py/bin/python tank_test.py
../../.local/py/bin/python wing_test.py
../../.local/py/bin/python jet_test.py
TMPDIR="$PWD/.cache" clang++ -O2 -Wall -Wextra -Werror -std=c++17 quad_check.cpp -o .cache/quadcheck
.cache/quadcheck ../../Content/Models
../../.local/py/bin/python quad_test.py
TMPDIR="$PWD/.cache" clang++ -O2 -Wall -Wextra -Werror -std=c++17 ferry_check.cpp -o .cache/ferrycheck
.cache/ferrycheck ../../Content/Models
TMPDIR="$PWD/.cache" clang++ -O2 -Wall -Wextra -Werror -std=c++17 ferry_path.cpp -o .cache/ferrypath
.cache/ferrypath
../../.local/py/bin/python ferry_test.py
```

## Airlift

The D-76 transport switches between the local cargo compartment, MotPlane for the external view and MotPlaneLow for distant escorts. They share an origin. Web seats have Z 44, Y ±183 at seven X positions from −465 through −75 in steps of 65. The single-player start view faces toward −X. The four light rows have X −594, −255, +85 and +425, Y ±117 and Z 281. Rows one and three are red. The exterior includes a simplified interior and ramp. Showing both detailed versions at once can cause overlap.

Run airlift.py for the animated cabin, hold.py for its static open variant MotHold and plane.py for exterior LODs. Airlift.inl exposes BWAirlift::Pose(time, clear) in seconds. Its eight parts include the cabin, articulated ramp, folding lip, two telescoping cylinders, two rods and switchable signal lights. The opening begins at 2 seconds and ends on the green light at 5.8 seconds by default. Tip follows the free edge throughout the opening. The open floor has Z 0 for X from −670 to +620, then falls linearly to −80 at X −1050.

## Playable fleet

Use the equipment shader with the Atlas of each returned part. Vehicles use Mot, while operator hands, uniform sleeves and seated legs use Arm. Rotation is built into MotorPose.inl. Inside requests the near mesh, controls and first-person operator. Low assembles each distant body with a neutral gun. The helicopter's main and tail rotors remain separate even at range.

| Kind | Source | Position | Sight |
| --- | --- | --- | --- |
| 0 | apc.py | Lancer 8×8 at tire contact | Commander and coaxial weapon |
| 1 | boat.py | R-14 patrol RHIB at waterline | Helm and remotely aimed bow gun |
| 2 | heli.py | A-38 Shrike at skid contact | Pilot with separate chin optic |
| 3 | jeep.py | Jackal at tire contact | Driver or roof mount gunner |
| 4 | tank_*.py | Cairn 74 at tread contact | Stabilised periscope and independent magnified sight |
| 5 | wing_*.py | Skua T.9 at tire contact | Pilot with head-up sight and nose optic |
| 6 | jet_*.py | Lucerna 13 at static waterline | Port helm with remote foredeck sight |
| 7 | quad*.py | Tramontana Q7 at tire contact | Open handlebars and exposed rider |

The camera P.Eye is the driver's or occupant's viewpoint. P.Optic is the external zoom sight. P.View is a local orientation, P.Aim its local unit forward vector and P.Muzzle the firing socket. Use P.Aux for the Lancer's coax or P.Rockets for the Shrike's port and starboard wing pods. The helm, dashboard and canopy rails occupy part of the driver's view. The Shrike's centre panel starts obstructing the view about 15° down, the RHIB about 7° down. Use the external sight to see past them.

Set Speed to signed forward speed in cm/s, Bank to body roll in degrees, Course to vehicle yaw in degrees, Steer and Throttle to signed control input between −1 and 1, and Lift to negative for descent and positive for climb. The rig moves the wheel, throttle, cyclic and collective, with the hands attached to each grip and an elbow solve between shoulder and wrist.

The compass cards show true bearings, with the world +X axis as north. The Lancer repeater rotates with the turret, with an amber gun index and a cyan hull symbol showing the direction of travel. The patrol boat's amber cue tracks the bow gun. The Jackal's cue follows the front wheels. Speed and approximate RPM drive the physical needles, and the Shrike's attitude card follows bank angle. The paired TRQ and TGT indicators illustrate estimated engine load and temperature trends. The remaining auxiliary displays are static illustrations drawn by the *_sheet.py files. The aircraft canopy and Jeep's safety glass use one-sided tinted exterior panels. Their inner surfaces are open for the local driver's camera.

Run controls.py after changing the commander's station or moving controls. Run occupant.py as a separate process to regenerate first-person gloves, sleeves and legs using the shared kit from Art/Arms. Run cockpit.py with an optional vehicle number for offline inspection frames generated from the C++ rig. validate.py checks Mot*.bwm mesh headers, buffer lengths, indices, finite attributes, UV ranges, normals, winding and triangle area. sight_test.py checks central and 2° offset rays against triangles throughout the gun elevation ranges.

## Cairn 74

Include TankPose.inl after MotorPose.inl and Wreckage.inl. BWTank::Spec() gives seven shot blockers and the turret limits. BWTank::Pose(State, Damaged) returns an FMotorPose. Use its per-part Atlas for binding the MotTank body and the Arm gloves and sleeves. Rebind the first two slots when the drivable damage flag changes. The close exterior uses 19 parts including the wheels and moving treads. The interior has 15 parts including the instruments, operator and simplified running gear. The distant mesh keeps the turret and gun separate on a static lower hull. Close damage variants share this common low LOD.

The tracked chassis is 772 × 364 × 276 cm before aerials, periscopes and gun overhang. Its tracks are centred at Y ±141 and the first and last road axles are at X ±237.3. Allow a 687 cm radius around the turret pivot at X −9 for slewing. Yaw is relative to the chassis and gun travel is −10° to +22°. P.Muzzle follows the main gun and P.Aux follows the coaxial gun. Only main gun recoil uses the 0 to 1 Fire pulse. The primary sight is mounted above the armoured lip and clear of the barrel. Use P.Optic and clear Inside at high magnification.

Travel integrates signed forward distance in centimetres. Course drives the left and right track phases separately, including turns in place. The track links have a 15.82016 cm pitch. Their front and rear wraps are fixed, while the paired wheels rotate with mean travel. The cockpit compass shows true bearing. The miniature hull inside the compass follows the relative direction of the chassis. The needle shows absolute speed in km/h and the other control legends are static artwork.

BWTank::Wreck() returns complete burnt meshes, smoke and secondary heat sockets, and an optional detached side plate. All three of these meshes use MotTank. Keep the vehicle origin at ground level. The wreck carries its own drooped gun, displaced turret and collapsed treads. Combat collision approximates the hull and turret, ignoring the projecting barrel, loose links, stowage and antennae.

To regenerate the Cairn, run tank_sheet.py, tank_tracks.py, tank_hull.py, tank_gun.py, tank_head.py and tank_pit.py. Run tank_wreck.py last to combine and deform these parts. Run tank_review.py to generate inspection cameras or append shell, exterior, interior and wreck to select specific views. The compiled pose tests cover tread continuity, control grips, recoil and instruments. tank_test.py checks the ground contacts, sight lines and wreck bounds against the exported meshes.

## Skua T.9

Include Aviation.inl after MotorPose.inl and Wreckage.inl. BWAviation::Pose(State, Gear, Flaps, Rudder, Damaged, BodyPitch, Altitude, Power) returns an FMotorPose. Use the MotWing atlas for the aircraft and its gauges and the Arm atlas for the operator. The close exterior uses 16 parts, the distant exterior uses 5 and the cockpit uses 20. The distant version has a fixed tail and control surfaces with folding gear. The detailed cockpit omits the undercarriage and external control surfaces hidden from the pilot. Rebind the first slot on a damage change, the second on a BWAviation::Turning change, and the complete set on Inside or Low changes.

The Skua has an 11.6 m span and 10.9 m nose-to-tail length. The nose wheel is at X 239, Z 24.5 and the mains are at X −56, Y ±187, Z 31.5. Gear 1 is down, 0 retracted. Flaps range from 0 to 1, Steer, Lift and Rudder from −1 to +1. Positive Lift pulls aft and Steer moves the control stick right. Travel in centimetres drives wheel rotation. Rotor is propeller angle in radians. Cockpit rotation traces are very fine opaque arcs. A static exterior uses five solid blades and the powered exterior uses separate swept highlights above 12 percent power. The canopy has a dark one-sided coating. It is clear from the pilot’s viewpoint.

The pilot looks forward from X 70, Y 0, Z 263 through a framed combiner at X 146. P.Muzzle and P.Aux are the port and starboard wing guns. P.Rockets are the two farther outboard sockets. All fire straight ahead in the airframe’s local +X. Use P.Optic ahead of the spinner for an unobstructed magnified view. BWAviation::Spec supplies eight approximate shot blockers, excluding landing gear and rotating propeller blades.

Bank and BodyPitch drive the attitude globe, Course drives the compass rose, Speed in cm/s drives the left airspeed gauge and Altitude in cm drives the dual altimeter on the right. Throttle in the range 0 to 1 moves the left hand. The three vertical tapes follow Power, Gear and Flaps. Power defaults to Throttle. The reserve voltage and radio presets are fixed graphics.

BWAviation::Wreck() gives the grounded aftermath model, low LOD, optional detached starboard wingtip, smoke and secondary heat sockets. Its twisted tail and collapsed belly are modelled in place at the same Z 0 datum. All three use MotWing.

To regenerate the Skua run wing_sheet.py, wing_prop.py, wing_gear.py, wing_foils.py, wing_body.py, wing_pit.py and finally wing_wreck.py. Run wing_review.py for the inspection cameras or append accessories, exterior, interior and aftermath to select specific views. wing_test.py checks tire contact, gear retraction, the pilot’s field of view, external optic, fire lines and wreckage. The standalone C++ test exercises the moving grips, mechanical instruments, flight controls, propeller and folding mechanism.

## Lucerna 13

Include Interceptor.inl after MotorPose.inl and Wreckage.inl. BWInterceptor::Pose(State, Damaged) returns 11 close exterior parts, 20 cockpit parts or 3 distant parts, retaining weapon motion in all three views. Rebind the first slot on a damage change and all slots on a Low or Inside change. Equipment uses MotJet and the pilot uses Arm. From the outside the one-sided armoured glazing is dark. The pilot looks out from X −131, Y −46, Z 261.

The hull is 13.3 m long with 4.2 m beam and 74 cm nominal draft. Its waterline is at local Z 0. The roof reaches 330 cm, aerial assembly and running lights about 570 cm. Spec() has eight approximate shot blockers and limits traverse to ±124° with elevation from −12° to +53°. Use P.Eye for the bridge and P.Optic for zoom or when UseSight(State) is true. The latter covers angles outside the clear central window. Use P.Muzzle for the main gun, P.Aux for the coaxial gun, P.Aim for either, and S.Fire from 1 to 0 for primary recoil.

Steer in [−1, 1] turns the wheel, gloved left arm and twin jet outlets. Throttle in [−1, 1] moves the lever, right arm and reverse buckets. Rotor is the scanner angle in radians. The bridge sweep follows the antenna. Its clutter and the navigator’s chart are illustrative. Course and turret angles drive the central compass, bearing and elevation. Speed in centimetres per second drives a 60-knot dial. Both engine dials follow throttle and steering demand.

Use side −1 for port or +1 for starboard on Jet, Wake, Spray, Exhaust, Boarding and NavLight. Searchlight, Beacon, Smoke and Heat are single positions. Wreck(false) and Wreck(true) return the burnt and the listing hulls. Both sit at the original waterline, with damage and roll already applied. The optional detached scanner is centered on Radar() at release. The wreckage, like the live vessel, uses MotJet.

To regenerate run jet_sheet.py, jet_drive.py, jet_mount.py, jet_pit.py, jet.py and jet_wreck.py in order. Run jet_review.py exterior interior close aftermath to inspect the assembled poses. Run jet_test.py for beam, sight, muzzle and mechanical clearance tests. The standalone C++ test also checks the operator grips, reversed thrust gates, scan and instrument angles.

## Tramontana Q7

Include Quad.inl after MotorPose.inl and Wreckage.inl. BWQuad::Pose(State, Ride, Damaged) returns an FMotorPose. Use the MotQuad sheet for the vehicle and Arm for the first-person uniform. Rebind slot 0 on a damage change and all slots on Low or Inside changes. The high exterior uses 20 parts and 75,228 triangles, the interior uses 20 parts and 124,244 triangles, and the distant exterior uses 6 parts and 5,226 triangles. Intact and damaged exteriors share a distant model. Select the damaged body only while the vehicle is still drivable.

The Q7 is an unarmed single-rider quad. Its nominal dimensions are 226 × 134 × 133 cm. Wheel centers are X ±69, Y ±53, Z 34. Tire radius is 34 cm. The ground-contact datum is Z 0. Use signed forward Travel in cm for wheel motion. Ride.WheelZ takes four offset values in cm for the front left, front right, rear left and rear right hubs. Positive values compress the suspension. Motion clamps between −11 and +12 cm, with independently scaled shock absorbers. Ride.Stand raises the rider off the seat and Ride.Landing compresses the riding position. Both range from 0 to 1.

Use P.Eye for the interior. This view gives a clear line of sight to the speed display while the gloves remain attached to the bars. The fixed mudguards hide the wheels, so those slots instead show the rider’s vest and waist. Steer turns the bars and front wheels, Throttle rolls the right wrist, Speed in cm/s drives the three speed digits in km/h and the D/N/R indicator, and Course in degrees turns the compass. The tachometer follows an estimate based on both throttle and speed. Fuel, voltage and trip figures are fixed artwork.

Include QuadRider.inl after Quad.inl and ../People/ManPose.inl. For third person use BWQuad::Rider(State, Ride), composing each returned FManPose part with the vehicle root. Use ManMesh(i, Low, 6 + gear) for gear 0–2 and the Man sheet. Pose fields Head, Chest and Hips give targets for the exposed rider. The third-person Eye is the physical helmet position. The interior camera is offset slightly rearward to show the dashboard.

BWQuad::Spec() gives eight shot blockers. BWQuad::Wreck() returns the burnt shell, its distant replacement, a detached front-right wheel and two heat sockets. Wreckage uses MotQuad throughout. Keep the vehicle origin at ground level during the swap. The missing tire, distorted suspension and sagging body are already modelled into the static wreck.

To regenerate the Q7 run quad_sheet.py, quad_running.py, quad_controls.py, quad_kit.py, quad.py and quad_wreck.py in order. Use quad_review.py with groups axle, exterior, rider, interior or aftermath for preview images. Add --temp to generator and review commands to stage under .cache. The standalone C++ test checks 8,192 combinations of steering, travel, suspension, view and riding position. quad_test.py checks tread and wreck bounds, feet on the pegs, speed readout sightlines, tire clearance through the suspension stroke, wheel visibility and the handlebar sweep against both body meshes.

## Vehicle wrecks

Use `BWWreck::Spec(Kind)` from `Wreckage.inl` after including the regular pose header. Replace every part of the working vehicle with the single Body or Low wreck mesh, retaining its transform. The Lancer and Jackal sit at road level, the Shrike at its skid datum and the RHIB at the waterline. The dropped suspension and lower decks are modelled in place. Small scraps and the ends of the helicopter blades can sink into steep slopes.

All twelve wreck meshes use the ordinary Mot material, with baked rust, fire damage and soot. Each spec includes two optional fire and smoke sockets and a detached Fragment with a local Launch point and approximate Half extents. The pieces are a torn Lancer wheel, RHIB engine cowl, broken Shrike blade and Jackal door. A detached piece starts with the vehicle's orientation. It stays separate from the replacement body.

Run `wreck.py` to build the full set or pass one or more of `APC Boat Heli Jeep` to select the corresponding wrecks and their loose pieces. The `save` and `look` options work the same as on the other generators.

## Offshore escort

The C-74 Kestrel is a 95 m fictional escort. Rebuild the MotFleet marking sheet with naval_sheet.py and the five MotFrigate models with frigate.py. Use the MotFleet atlas on all five. Both hulls omit the turret, barrel and search antenna. Frigate.inl provides their local transforms and the muzzle location in BWFrigate::Pose. Its input angles are in degrees. The last argument is a 0 to 1 recoil fraction.

The ship origin is the water surface. The main deck is flat at Z 420. The stern helicopter pad is centred at X −3600 and the open hangar leads into a covered loot area. BWFrigate provides the deck outline, collision solids, pickup locations, boarding ladders and the height of the landing pad. The bridge and raised equipment cabinets are closed exterior geometry.

## Vela Bianca

The docked passenger ferry on Linea 01 serves Porto Alba and San Vero. Include `Ferry.inl` after `../Airbase/Airbase.inl`. Each member of `BWFerry::Pieces` has the same local origin as the undamaged distant mesh `MotFerryLow`. Apply the equipment material with `MotFerry.png` to every mesh. The 105 close pieces contain 110,461 triangles in total. The single distant mesh has 9,236 triangles.

Place the origin at sea level directly below the foot of the loading ramp, with +X pointing out to sea and +Y to starboard. The hull is 82 m long with a beam of 19.2 m. The published `Center` and `HalfSize` include the ramp, mast and all projecting gear. The ramp starts at X 0, Z 280 and meets the car deck at X 850, Z 340. The vehicle lane is clear for 8.26 m across and 4.12 m above the road. The turn area has a 14.9 m clearance diameter centred at X 5680. The enclosed forepeak begins at X 7760.

| Route | Lower end | Upper end |
| --- | --- | --- |
| Aft garage stair | 1550, 680, 340 | 2370, 680, 820 |
| Forward garage stair | 7440, −680, 340 | 6620, −680, 820 |
| Aft sun stair | 2090, −320, 820 | 2670, −320, 1160 |
| Forward sun stair | 7450, 330, 820 | 6870, 330, 1160 |
| Port swim ladder | 2765, −1006, −22 | 2765, −1006, 820 |
| Starboard swim ladder | 6410, 1006, −22 | 6410, 1006, 820 |

Use the 261 boxes in `Pieces` as ship-local barriers. The stair slopes face uphill. `Rise` gives the change in Z per centimetre along a box’s rotated +X axis. Preserve the 41 Foundation pieces to keep the route open across the three playable levels. `Ladders` gives Bottom, Top, Exit and Radius for both swim ladders on `MotFerryBoarding`. Move the climber inboard to Exit on `MotFerryPromMid` once they reach Top.

The 64 other pieces can be damaged, including railings, lockers, cargo, rescue equipment, seating and 14 breakable sections of glass. Remove the matching `Child` from `Links` if a salon wall `Parent` is lost. Exterior window coatings are one-sided, so the interior has a clear view out. Use the surviving close meshes to preserve visible damage. Contact shading is baked with the entire assembly intact. Small pipes, deck cleats and equipment hardware use approximate collision.

`Loot` holds 21 suggested floor positions. `Lights` has six garage, four lounge and two bridge sockets with local centre, radius and parent part name. `Exhaust` gives positions above the twin stacks. Instruments, charts and rescue machinery are static.

Run `ferry_sheet.py` for the texture atlas and `ferry.py` for both detail levels and the generated gameplay header. `ferry_review.py` renders inspection views. Append `exterior room galley launch sundeck wheelhouse control gone` to see the exterior, passenger decks, rescue boat, instruments and a damaged bridge. The optional switch `--temp` on geometry, review and Python tests stages all meshes and the header under .cache. Use `-DTEMP_FERRY` and the model directory `.cache` for the corresponding C++ test.

`ferry_check.cpp` checks the exported hull bounds, links, ladder landings and clearances for a 186 cm tall character with a 35 cm radius. `ferry_path.cpp` checks both directions on all four stairs for 13,200 combinations of grid orientation and offset. `ferry_test.py` casts rays against the actual exported meshes at each stair tread, over the ramp, through the loading lane, on both exterior walks and through each piece of glass.

## Shipping lanes

The five background ships share the MotFleet material with the escort. Their hulls, superstructures, cargo, deck fittings, cranes and signals are combined into one static mesh per vessel. The designs target viewing distances from 600 m to 5 km. They have no walkable interiors or separate turrets.

| Mesh | Type | Length | Beam | Triangles |
| --- | --- | ---: | ---: | ---: |
| MotCoaster | Coastal cargo carrier | 88 m | 15.8 m | 3,898 |
| MotBulk | Geared bulk carrier | 154 m | 24.8 m | 5,018 |
| MotPatrol | Offshore patrol cutter | 64 m | 11.6 m | 3,224 |
| MotBoxship | Container ship | 247 m | 35.2 m | 5,710 |
| MotTanker | Product tanker | 184 m | 29.5 m | 5,832 |

Use `BWShipping::Fleet` from `Shipping.inl` for names and dimensions in centimetres. The water surface is Z 0. Forward is +X. Stack gives an optional exhaust origin. Stern and Bow give the actual waterline contacts for wake effects. Height includes the highest aerial or marker lamp.

Run `shipping.py` to rebuild the fleet or append any of `Coaster Bulk Patrol Boxship Tanker` to select individual ships. The script uses `marine.py` for hull lofts, glazing, rigging and deck machinery. Ship inspection views have prefixes `ship`, `lane` and `astern`.

## Air patrol and logistics

Run airpark.py to generate the F-38 Peregrine, the long-wing Cormorant drone and the small Kite jet drone. Run logistics.py for the Brigant six-wheel support truck and the burned wreck. These ten aircraft meshes and four truck meshes use the original Mot atlas.

Tactical.inl contains the BWTactical::Spec table, body centres, rough shot blockers and engine sockets. The aircraft start on the ground at Z 0 with Gear present. Omit Gear in flight. Add the separate MotDroneProp to both Cormorant LODs, using BWTactical::Prop with the angle in radians. Other aircraft have fixed control surfaces, and their external stores are decorative. Both truck variants include their wheels in each mesh. The cab glass is opaque outside the intact truck. The damaged vehicle has an exposed interior and a lower chassis resting on bare wheel rims.

The meshes use original silhouettes, trim, unit markings and fictitious designations. All generators are self-contained apart from the dependencies listed above and the common geometry, baking and preview helpers in this folder.

## Local traffic

Include Civilian.inl after CoreMinimal. BWCivil::Spec(Kind, Variant, Burnt) returns the two display names, two burnt replacement names, body size, smoke and heat positions, plus six simple shot blockers. The first two boxes cover the lower body and the cabin. The remaining four follow the wheels. Each static mesh includes all four wheels and its glazing. Use the MotCivil equipment atlas. The origin is at ground level with +X forward. Allow about half a metre on each side for mirrors. Clearance above an ambulance includes thin radio whips that extend 52 cm above the body.

| Kind | 0 | 1 | 2 with prior damage |
| --- | --- | --- | --- |
| Hatch | Sand, roof rails | Red, load carrier | Blue |
| Saloon | Silver | Deep blue | Bronze |
| Pickup | Fishing supplies and mooring line | Building supplies and load rack | Old brown paint |
| Van | Parcel courier | Field ambulance | Charcoal |
| Bus | 17 Vega Field | 08 Marina | N4 Terminal |
| Fire | Red pump truck | Yellow airfield response | Faded red |

BWCivil::Utility(Burnt) gives the island electrician’s service van. It shares the van dimensions. Setting Burnt chooses the family’s common charred body on bare wheel rims and lowers the collision boxes. The intact glazing is opaque, with the exposed interiors of the damaged bodies visible through missing panes. The bodies, passengers’ seats, tool trays and equipment are scenery. Thin open frames, body dents and projecting equipment are intentionally approximated by the collision boxes.

Run civic_sheet.py to rebuild the atlas. Run civilian.py to generate all 50 road-vehicle meshes or append family numbers 0 through 5. The optional switch --variants takes integers 0 through 3, with 4 available on the van only. Use --preview for front-quarter inspection and repeat the switch for both ends. The --dry switch leaves shipping meshes untouched.
