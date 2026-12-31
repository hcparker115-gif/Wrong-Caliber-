# Industry · Demo 20

These are instanced static mesh kits for the 4–6 km belt. All measurements are local Unreal centimetres, X forward, Y right, Z up. Each origin is at grade on the module centreline. A projecting spout, switch branch, folded door or crane boom can make the visual bounds asymmetric. Use the snap pitch instead of the mesh extent. Place the origin at the intended walking surface. Excavate the marked lanes and interiors in the loose rounds field, or lift a whole connected run to the same local surface. Fixed ground structures have buried feet or a slab to −320. Loose freight, rolling stock, appliances and props sit on their contact plane. Do not subtract foundation depth when spawning.

## Import

Each mesh folder in Art/ExportCities contains SM_Cn_Name.fbx. Import the two suffixed files as LOD1 and LOD2 on the same mesh when present. Counts run near to far. Do not combine meshes or auto-hull a through route. Use the matching Cn.json for placement, collision and clearance. Each entry has bounds as [minimum, maximum], tris, limit, note, boxes and routes. Centres already use Unreal handedness. Apply local pitch (positive raises +X) and yaw before the instance transform. Half sizes are local half extents. Height is the full local Z dimension before rotation. Route sizes are full dimensions. Box groups deliberately enclose small attached hardware and decorative trim together. No collision meshes are baked into FBX.

Assign M_Cn_Trim to slot zero across all LODs. One 4096² set per city lives in Cn_Trim. Use UV0, BaseColor sRGB, Roughness and Metallic linear red, Normal tangent space with green flipped at Unreal import, Emissive linear red as a mask multiplied by warm light. Lamps and the crate beacon share the mask. Glass is opaque and dirty. The trim UVs intentionally overlap. Use dynamic lighting or generate a separate lightmap channel. No texture duplication per instance is needed.

StoreClosed and StoreOpen are complete rooms. Swap in place and keep +X accessible. Spawn UpgradeCrate at room-local (−88,0,0) and enable the lens even if surrounding lights are off. The walking probe assumes an empty room. Keep incoming routes unobstructed by random dressing. The vehicle reference is 520 × 230 × 340 with gun. Allow turning room outside portals. Bounds and clearance probes are local and do not simulate steering, suspension or moving ammunition.

The clearance table lists axis-aligned volumes tested against LOD0 triangles and the simple boxes. The probes exclude the floor surface itself. The ground-store placements were also checked against furniture and wall proxies. Slopes use the documented end heights and the incline boxes. Sloped approaches, distant landmark visibility and interactions with loose rounds still need a game test.

Build tools are in Art/Blender. Run industry_maps.py N, then industry_run.py N build, inspect the checks and run industry_publish.py N. The optional industry_run.py N show renders a staged arrangement of the exported meshes. Concept sheets are direction paintings. Weather, loose rounds, water, lighting, vehicles and terrain belong to the level.

## C1 · Cinderhook Yard · 19 modules

**Rail placement.** The concept's small shed portal becomes a 406 × 392 cm tested lane. Centre StoreOpen or StoreClosed at (0,440,0) inside EngineShed, facing +X. Leave the opposite gallery free. The gantry hook stays above the roof gun. WaterTower is the 42 m skyline cue. Keep its lattice footprint reserved.

Track10 joins at ±500 X. Switch begins at (−1000,0,0) and leaves at (+1000,0,0) and (+1000,+450,0). Seat rolling stock 18 cm above track grade and align to X. Use the straight runs for static cars. The switch is scenic, with a fixed frog. BufferStop sits at grade. Space a parallel platform at Y ±472. Underpass10 and Portal share the same floor. A pair of portals fits at X ±(500 × segment count + 67.5) about a centred run. Keep at least 9 m of approach clear at either end.

[Concept](../Art/Concepts/Cities/C1_concept.png) · [Mesh study](../Art/Concepts/Cities/C1_built.png) · [Manifest](../Art/ExportCities/C1.json)

|Mesh|Triangles|Minimum XYZ|Maximum XYZ|Placement|
|---|---:|---|---|---|
|C1_Boxcar|10544 / 4216 / 1560|-681, -178.119, -2.522|681, 178.119, 439.525|Two sliding panels and a raised interior. Set rail stock at Z +18.|
|C1_Derailed|10544 / 4216 / 1560|-681, -304.614, -30|681, 116.194, 448.312|Grounded wreck. Do not raise onto track.|
|C1_FlatWagon|8560 / 4416 / 1296|-746, -153.5, -2.522|746, 153.5, 132.5|Stake pockets, chain stops and timber deck. Add 18 on track.|
|C1_TankWagon|9896 / 5264 / 1920|-726, -155, -2.522|726, 155, 489.55|Riveted petroleum car. Add 18 on track.|
|C1_Locomotive|18632 / 9936 / 4712|-931, -172.5, -2.522|941.261, 172.5, 457.5|Cinderhook 283. Sealed cab, paired three-axle bogies. +X is the chevron end. Add 18 on track.|
|C1_Track10|2120|-500, -162.5, -320|500, 162.5, 18|10 m pitch. Rail head at +18. Locked ballast footing.|
|C1_Switch|5628 / 2084 / 2064|-1000, -204, -320|1000.74, 608.177, 116|20 m, straight plus parallel exit at UE Y +450. Use a 20 m pitch.|
|C1_BufferStop|404|-156.5, -143, -320|120.5, 143, 124|Mount at track datum. Stop face towards +X.|
|C1_EngineShed|14016 / 8336 / 4900|-1230.5, -813.442, -320|1230.5, 813.442, 1083|24 m open workshop. Clear central route at grade. Room socket on south service aisle.|
|C1_SignalTower|1724|-348, -265.5, -320|348, 265.5, 1471|Enclosed elevated signal room and ground-level service alcove.|
|C1_WaterCrane|972|-69, -69, -320|82, 416, 561|Fixed water spout. Swing end extends towards +Y in Unreal.|
|C1_Platform10|300|-500, -307.5, -320|500, 307.5, 587.722|10 m pitch. Walking surface +115. Canopy clearance 395.|
|C1_Underpass10|368|-500, -413, -320|500, 413, 579.5|Level cut-and-cover tube. 10 m pitch, travel along X.|
|C1_Portal|168|-73.5, -413, -320|73.5, 413, 579.5|Set centre 567.5 beyond end module centre. Dress both ends.|
|C1_Gantry|2844|-263, -835, -320|263, 835, 1316.21|Portal crane. Aligned to straddle the X lane.|
|C1_WaterTower|7860 / 5642 / 3536|-633, -633, -320|633, 633, 4199.5|Landmark. Tank diameter 11 m, top 42 m. Reserve a keep-out square around the bracing.|
|C1_StoreClosed|2264|-225, -220, -320|260, 220, 328|Locked store. Swap the complete room at the same transform.|
|C1_StoreOpen|2156|-225, -220, -320|260, 220, 328|Forced leaf and broken lock. Walk in from +X.|
|C1_UpgradeCrate|1936|-55.767, -41.495, -1|55.767, 41.495, 104.879|Place on the floor in the open store at (−88,0,0). Lens uses the shared emission mask.|

### Tested clear volumes

|Mesh|Lane|Centre XYZ|Full XYZ|
|---|---|---|---|
|C1_EngineShed|truck|0, -0, 200|2500, 406, 392|
|C1_EngineShed|foot to store|464, 370, 110|102, 520, 212|
|C1_Underpass10|truck|0, -0, 214|1000, 476, 423|
|C1_Portal|truck|0, -0, 214|135, 476, 423|
|C1_Gantry|truck|0, -0, 245|600, 785, 480|
|C1_StoreOpen|foot|45, -0, 110|442, 112, 214|

### Collision boxes

|Mesh|Group|Centre XYZ|Half XYZ|Height|Pitch / yaw °|
|---|---|---|---|---:|---|
|C1_Boxcar|bogie|-390.6, -0, 49|150, 122, 49|98|0 / 0|
|C1_Boxcar|bogie|390.6, -0, 49|150, 122, 49|98|0 / 0|
|C1_Boxcar|frame|0, -0, 106|662.5, 144.5, 17|34|0 / 0|
|C1_Boxcar|flank|-380, 139, 267|232, 6, 138|276|0 / 0|
|C1_Boxcar|flank|380, 139, 267|232, 6, 138|276|0 / 0|
|C1_Boxcar|end|-612, -0, 265|9, 140, 140|280|0 / 0|
|C1_Boxcar|slider|0, 158, 262|153, 6, 133.5|267|0 / 0|
|C1_Boxcar|flank|-380, -139, 267|232, 6, 138|276|0 / 0|
|C1_Boxcar|flank|380, -139, 267|232, 6, 138|276|0 / 0|
|C1_Boxcar|end|612, -0, 265|9, 140, 140|280|0 / 0|
|C1_Boxcar|slider|300, -158, 262|153, 6, 133.5|267|0 / 0|
|C1_Boxcar|roof|0, -0, 421|625, 154, 20|40|0 / 0|
|C1_Derailed|wreck|0, -94.21, 209.156|681, 210.404, 239.156|478.312|0 / 0|
|C1_FlatWagon|bogie|-430.9, -0, 49|150, 122, 49|98|0 / 0|
|C1_FlatWagon|bogie|430.9, -0, 49|150, 122, 49|98|0 / 0|
|C1_FlatWagon|frame|0, -0, 106|727.5, 144.5, 17|34|0 / 0|
|C1_FlatWagon|deck|0, -0, 126|690, 143.5, 6.5|13|0 / 0|
|C1_TankWagon|bogie|-418.5, -0, 49|150, 122, 49|98|0 / 0|
|C1_TankWagon|bogie|418.5, -0, 49|150, 122, 49|98|0 / 0|
|C1_TankWagon|frame|0, -0, 106|707.5, 144.5, 17|34|0 / 0|
|C1_TankWagon|tank|0, -0, 264|627, 137, 139|278|0 / 0|
|C1_Locomotive|bogie|-545.6, -0, 49|150, 122, 49|98|0 / 0|
|C1_Locomotive|bogie|545.6, -0, 49|150, 122, 49|98|0 / 0|
|C1_Locomotive|frame|0, -0, 106|912.5, 144.5, 17|34|0 / 0|
|C1_Locomotive|walkway|0, -0, 137|877, 162, 14.5|29|0 / 0|
|C1_Locomotive|hood|-225, -0, 273|600, 109, 123|246|0 / 0|
|C1_Locomotive|cab|469, -0, 298|164, 153, 148|296|0 / 0|
|C1_Locomotive|nose|727, -0, 231|122, 136.5, 82.5|165|0 / 0|
|C1_Locomotive|fuel|0, -0, 62|270.5, 112, 41|82|0 / 0|
|C1_Track10|ballast|-375, -0, -162|125, 162.5, 158|316|0 / 0|
|C1_Track10|ballast|-125, -0, -162|125, 162.5, 158|316|0 / 0|
|C1_Track10|ballast|125, -0, -162|125, 162.5, 158|316|0 / 0|
|C1_Track10|ballast|375, -0, -162|125, 162.5, 158|316|0 / 0|
|C1_Switch|ballast|-875, 2.162, -162|125, 164.662, 158|316|0 / 0|
|C1_Switch|ballast|-625, 18.96, -162|125, 181.46, 158|316|0 / 0|
|C1_Switch|ballast|-375, 49.998, -162|125, 212.498, 158|316|0 / 0|
|C1_Switch|ballast|-125, 90.552, -162|125, 253.052, 158|316|0 / 0|
|C1_Switch|ballast|125, 134.448, -162|125, 296.948, 158|316|0 / 0|
|C1_Switch|ballast|375, 175.002, -162|125, 337.502, 158|316|0 / 0|
|C1_Switch|ballast|625, 206.04, -162|125, 368.54, 158|316|0 / 0|
|C1_Switch|ballast|875, 222.838, -162|125, 385.338, 158|316|0 / 0|
|C1_Switch|lever|-340, -177, 51|64, 28.5, 54|108|0 / 0|
|C1_BufferStop|pier|0, 75, -148.5|18, 17, 171.5|343|0 / 0|
|C1_BufferStop|pier|0, -75, -148.5|18, 17, 171.5|343|0 / 0|
|C1_BufferStop|stop|0, -0, 63|130, 144, 63|126|0 / 0|
|C1_EngineShed|floor|0, -0, -160|1200, 770, 160|320|0 / 0|
|C1_EngineShed|outer wall|0, 749, 389|1200, 42.5, 389|778|0 / 0|
|C1_EngineShed|end return|-1179, 527, 228.5|21, 243, 548.5|1097|0 / 0|
|C1_EngineShed|end return|-1179, -527, 228.5|21, 243, 548.5|1097|0 / 0|
|C1_EngineShed|lintel|-1179, -0, 658|21, 298.5, 120|240|0 / 0|
|C1_EngineShed|column|-1180, 704, 234|17, 20.5, 554|1108|0 / 0|
|C1_EngineShed|column|-787, 704, 234|17, 20.5, 554|1108|0 / 0|
|C1_EngineShed|column|-394, 704, 234|17, 20.5, 554|1108|0 / 0|
|C1_EngineShed|column|-1, 704, 234|17, 20.5, 554|1108|0 / 0|
|C1_EngineShed|column|392, 704, 234|17, 20.5, 554|1108|0 / 0|
|C1_EngineShed|column|785, 704, 234|17, 20.5, 554|1108|0 / 0|
|C1_EngineShed|column|1178, 704, 234|17, 20.5, 554|1108|0 / 0|
|C1_EngineShed|lockers|770, 645, 96|145, 27, 96|192|0 / 0|
|C1_EngineShed|bench|-796, 611, 45|117.5, 40.5, 45|90|0 / 0|
|C1_EngineShed|outer wall|0, -749, 389|1200, 42.5, 389|778|0 / 0|
|C1_EngineShed|end return|1179, 527, 228.5|21, 243, 548.5|1097|0 / 0|
|C1_EngineShed|end return|1179, -527, 228.5|21, 243, 548.5|1097|0 / 0|
|C1_EngineShed|lintel|1179, -0, 658|21, 298.5, 120|240|0 / 0|
|C1_EngineShed|column|-1180, -704, 234|17, 20.5, 554|1108|0 / 0|
|C1_EngineShed|column|-787, -704, 234|17, 20.5, 554|1108|0 / 0|
|C1_EngineShed|column|-394, -704, 234|17, 20.5, 554|1108|0 / 0|
|C1_EngineShed|column|-1, -704, 234|17, 20.5, 554|1108|0 / 0|
|C1_EngineShed|column|392, -704, 234|17, 20.5, 554|1108|0 / 0|
|C1_EngineShed|column|785, -704, 234|17, 20.5, 554|1108|0 / 0|
|C1_EngineShed|column|1178, -704, 234|17, 20.5, 554|1108|0 / 0|
|C1_EngineShed|catwalk|220, -606, 349|775, 97, 10.5|21|0 / 0|
|C1_EngineShed|stairs|-829, -609, 173|329.09, 77, 7|14|33.1589 / 0|
|C1_EngineShed|bench|-240, -642, 45|117.5, 40.5, 45|90|0 / 0|
|C1_EngineShed|bench|543, -642, 45|117.5, 40.5, 45|90|0 / 0|
|C1_EngineShed|lockers|857, -659, 96|87, 27, 96|192|0 / 0|
|C1_EngineShed|roof|0, -0, 904|1205, 805, 195|390|0 / 0|
|C1_SignalTower|floor|0, -0, -160|317, 236.5, 160|320|0 / 0|
|C1_SignalTower|pier|-226, -0, 97.5|20, 207.5, 417.5|835|0 / 0|
|C1_SignalTower|pier|226, -0, 97.5|20, 207.5, 417.5|835|0 / 0|
|C1_SignalTower|balcony|0, -0, 514|348, 265.5, 16|32|0 / 0|
|C1_SignalTower|cabin|0, 38, 602|284.5, 169, 73.5|147|0 / 0|
|C1_SignalTower|roof|0, 38, 885|322.5, 211, 19|38|0 / 0|
|C1_SignalTower|windows|0, 38, 768|284, 169, 102|204|0 / 0|
|C1_SignalTower|signal|188, -0, 1187|130, 19, 285|570|0 / 0|
|C1_SignalTower|lockers|-77, 153, 96|58, 27, 96|192|0 / 0|
|C1_WaterCrane|pier|0, -0, -146|69, 69, 174|348|0 / 0|
|C1_WaterCrane|standpipe|0, -0, 276|49, 49, 253.5|507|0 / 0|
|C1_WaterCrane|spout|0, 190, 488|28, 223, 87|174|0 / 0|
|C1_Platform10|platform|0, -0, -102.5|500, 256, 217.5|435|0 / 0|
|C1_Platform10|pier|-250, -0, 117.5|11.5, 10.5, 437.5|875|0 / 0|
|C1_Platform10|pier|250, -0, 117.5|11.5, 10.5, 437.5|875|0 / 0|
|C1_Platform10|canopy|0, -0, 556|500, 305.5, 51|102|0 / 0|
|C1_Platform10|bench|0, 105, 141|135, 32.5, 26.5|53|0 / 0|
|C1_Underpass10|floor|0, -0, -160|500, 413, 160|320|0 / 0|
|C1_Underpass10|wall|0, 341, 125|500, 72, 445|890|0 / 0|
|C1_Underpass10|wall|0, -341, 125|500, 72, 445|890|0 / 0|
|C1_Underpass10|roof|0, -0, 524|500, 413, 55.5|111|0 / 0|
|C1_Portal|floor|0, -0, -160|67.5, 413, 160|320|0 / 0|
|C1_Portal|wall|0, 341, 125|67.5, 72, 445|890|0 / 0|
|C1_Portal|wall|0, -341, 125|67.5, 72, 445|890|0 / 0|
|C1_Portal|roof|0, -0, 524|67.5, 413, 55.5|111|0 / 0|
|C1_Gantry|pier|0, 752, -140|263, 59, 180|360|0 / 0|
|C1_Gantry|frame|0, 752, 557|245, 52, 544|1088|0 / 0|
|C1_Gantry|pier|0, -752, -140|263, 59, 180|360|0 / 0|
|C1_Gantry|frame|0, -752, 557|245, 52, 544|1088|0 / 0|
|C1_Gantry|bridge|0, -0, 1054|144.5, 835, 12|24|0 / 0|
|C1_Gantry|cab|0, 594, 951|102.5, 91.5, 92.5|185|0 / 0|
|C1_Gantry|hook|0, -201, 770|45.5, 39.5, 218.5|437|0 / 0|
|C1_WaterTower|pier|462, -0, -113.5|52.5, 52.5, 206.5|413|0 / 0|
|C1_WaterTower|stanchion|462, -0, 1560|32, 32, 1470|2940|0 / 0|
|C1_WaterTower|pier|326.683, -326.683, -113.5|52.5, 52.5, 206.5|413|0 / 0|
|C1_WaterTower|stanchion|326.683, -326.683, 1560|32, 32, 1470|2940|0 / 0|
|C1_WaterTower|pier|0, -462, -113.5|52.5, 52.5, 206.5|413|0 / 0|
|C1_WaterTower|stanchion|0, -462, 1560|32, 32, 1470|2940|0 / 0|
|C1_WaterTower|pier|-326.683, -326.683, -113.5|52.5, 52.5, 206.5|413|0 / 0|
|C1_WaterTower|stanchion|-326.683, -326.683, 1560|32, 32, 1470|2940|0 / 0|
|C1_WaterTower|pier|-462, -0, -113.5|52.5, 52.5, 206.5|413|0 / 0|
|C1_WaterTower|stanchion|-462, -0, 1560|32, 32, 1470|2940|0 / 0|
|C1_WaterTower|pier|-326.683, 326.683, -113.5|52.5, 52.5, 206.5|413|0 / 0|
|C1_WaterTower|stanchion|-326.683, 326.683, 1560|32, 32, 1470|2940|0 / 0|
|C1_WaterTower|pier|0, 462, -113.5|52.5, 52.5, 206.5|413|0 / 0|
|C1_WaterTower|stanchion|0, 462, 1560|32, 32, 1470|2940|0 / 0|
|C1_WaterTower|pier|326.683, 326.684, -113.5|52.5, 52.5, 206.5|413|0 / 0|
|C1_WaterTower|stanchion|326.683, 326.684, 1560|32, 32, 1470|2940|0 / 0|
|C1_WaterTower|lattice|0, -0, 1510|473, 473, 1510|3020|0 / 0|
|C1_WaterTower|riser|0, -0, 1515|40, 40, 1515|3030|0 / 0|
|C1_WaterTower|tank|0, -0, 3600|628, 628, 581.5|1163|0 / 0|
|C1_StoreClosed|floor|0, -0, -160|225, 220, 160|320|0 / 0|
|C1_StoreClosed|return|0, 210, -7.5|225, 10, 312.5|625|0 / 0|
|C1_StoreClosed|jamb|211, 150, -27.5|14, 60, 292.5|585|0 / 0|
|C1_StoreClosed|return|0, -210, -7.5|225, 10, 312.5|625|0 / 0|
|C1_StoreClosed|jamb|211, -150, -27.5|14, 60, 292.5|585|0 / 0|
|C1_StoreClosed|back|-214, -0, -7.5|11, 205, 312.5|625|0 / 0|
|C1_StoreClosed|header|211, -0, 280|14, 102.5, 25|50|0 / 0|
|C1_StoreClosed|roof|0, -0, 316|225, 220, 12|24|0 / 0|
|C1_StoreClosed|leaf|221, 43, 124|4.5, 43.5, 124|248|0 / 0|
|C1_StoreClosed|leaf|221, -43, 124|4.5, 43.5, 124|248|0 / 0|
|C1_StoreClosed|lockers|-96, 165, 96|87, 27, 96|192|0 / 0|
|C1_StoreClosed|bench|-40, -157, 45|117.5, 40.5, 45|90|0 / 0|
|C1_StoreOpen|floor|0, -0, -160|225, 220, 160|320|0 / 0|
|C1_StoreOpen|return|0, 210, -7.5|225, 10, 312.5|625|0 / 0|
|C1_StoreOpen|jamb|211, 150, -27.5|14, 60, 292.5|585|0 / 0|
|C1_StoreOpen|return|0, -210, -7.5|225, 10, 312.5|625|0 / 0|
|C1_StoreOpen|jamb|211, -150, -27.5|14, 60, 292.5|585|0 / 0|
|C1_StoreOpen|back|-214, -0, -7.5|11, 205, 312.5|625|0 / 0|
|C1_StoreOpen|header|211, -0, 280|14, 102.5, 25|50|0 / 0|
|C1_StoreOpen|roof|0, -0, 316|225, 220, 12|24|0 / 0|
|C1_StoreOpen|leaf|243, 136, 124|4.5, 43.5, 124|248|0 / 0|
|C1_StoreOpen|leaf|243, -136, 124|4.5, 43.5, 124|248|0 / 0|
|C1_StoreOpen|lockers|-96, 165, 96|87, 27, 96|192|0 / 0|
|C1_StoreOpen|bench|-40, -157, 45|117.5, 40.5, 45|90|0 / 0|
|C1_UpgradeCrate|case|0, -0, 36|50, 33.5, 36|72|0 / 0|

## C2 · Greywake Quay · 20 modules

**Flooded port.** Match the painted silhouette with the red 45 m QuaysideCrane inland of the apron, the striped Beacon on a separate headland and the freighter broadside to the road. The crane boom points +X. Centre FreighterStern, FreighterMid and FreighterBow at X −2400, 0 and +2400 with identical Y, Z and yaw. The 72 m hull has one 555 × 450 cm tested lane along Y through the hold. The bridge and the two end holds are sealed. Keep traffic outside the pointed ends clear of their stepped box proxies.

Quay10 is a retaining wall with a 500 cm top and exposed face at UE Y +250. Join at X ±500. Centre Corner 750 cm beyond the last wall centre, then turn the next wall 90° to face out and step 750 cm from the corner. Put water below the apron, about −170 for visible fenders. The Causeway connects (−1000,0,0) to (+1000,0,300), slope 8.53°. Overlap terrain under the inclined box. It is 660 wide between outside edges. Place a store in Warehouse at (0,440,0), facing +X. The office is a separate pedestrian space.

[Concept](../Art/Concepts/Cities/C2_concept.png) · [Mesh study](../Art/Concepts/Cities/C2_built.png) · [Manifest](../Art/ExportCities/C2.json)

|Mesh|Triangles|Minimum XYZ|Maximum XYZ|Placement|
|---|---:|---|---|---|
|C2_Quay10|1224|-500, -250, -611|500, 314.5, 55|10 m pitch. Fender side towards UE +Y. Top at zero.|
|C2_Corner|1564|-250, -250, -611|314.5, 314.5, 2|500 square turn. Exposed faces +X and +Y.|
|C2_Causeway|700|-1002.6, -330, -320|1002.6, 330, 407.522|Climb 300 in 2000 along +X. Abut the high end to quay grade.|
|C2_Bollards|876|-98, -41, -320|98, 41, 83.5|Pair of cast mooring bitts on one anchored plate.|
|C2_MooringRope|2314|-79.431, -58.569, -1|139.714, 62.306, 84.344|Coiled hawser with a loose eye. Orient away from the lane.|
|C2_QuaysideCrane|9224 / 5244 / 3468|-1821.11, -1112, -320|4072.59, 1112, 4500|45 m shear legs. The boom points +X over the water. Truck travels along Y between the bogies.|
|C2_FreighterStern|10884 / 6192 / 2260|-1204.71, -864.5, -320|1202.5, 864.5, 2285.5|Bridge and stack, snap at X -2400.|
|C2_FreighterMid|6640 / 2416 / 1568|-1200, -867, -320|1200, 867, 1045.55|Drive across the beam along Y. Deck at +938.|
|C2_FreighterBow|8120 / 3772 / 1232|-1202.5, -864.5, -320|1206.3, 864.5, 1604.5|Forecastle, snap at X +2400.|
|C2_StackA|900|-303.5, -126.5, 0|317.5, 126.5, 259|Single 20 ft can. Door end +X.|
|C2_StackB|2700|-303.5, -249.5, 0|317.5, 249.5, 518|Two below, one above.|
|C2_StackC|4500|-303.5, -249.5, 0|317.5, 249.5, 777|Five cans in a stepped stack.|
|C2_ReachStacker|2140|-376.5, -279, -1.5|670.5, 279, 476.381|A stranded handler with a bent lifting head. Forks point +X.|
|C2_Warehouse|14316 / 8552 / 5032|-1230.5, -813.442, -320|1230.5, 813.442, 1083|24 m open workshop. Clear central route at grade. Room socket on south service aisle.|
|C2_HarbourOffice|2056|-502, -397, -320|502, 397, 1007|Pedestrian entrance at +X. Service counter, pigeonholes and roof aerial.|
|C2_Silos|9204 / 5844 / 2940|-368.5, -808.5, -320|463.766, 808.5, 2569|Twin cement silos. Loading pipes face +X.|
|C2_Beacon|5032 / 3786 / 2878|-512, -512, -320|512, 512, 4619|Landmark. Striped harbour light with a double balcony and hooded lantern.|
|C2_StoreClosed|2264|-225, -220, -320|260, 220, 328|Locked store. Swap the complete room at the same transform.|
|C2_StoreOpen|2156|-225, -220, -320|260, 220, 328|Forced leaf and broken lock. Walk in from +X.|
|C2_UpgradeCrate|1936|-55.767, -41.495, -1|55.767, 41.495, 104.879|Place on the floor in the open store at (−88,0,0). Lens uses the shared emission mask.|

### Tested clear volumes

|Mesh|Lane|Centre XYZ|Full XYZ|
|---|---|---|---|
|C2_QuaysideCrane|truck along Y|0, -0, 326|850, 2480, 634|
|C2_FreighterMid|truck across Y|0, -0, 228|555, 1800, 450|
|C2_Warehouse|truck|0, -0, 200|2500, 406, 392|
|C2_Warehouse|foot to store|464, 370, 110|102, 520, 212|
|C2_HarbourOffice|foot|257, -0, 117|573, 142, 227|
|C2_StoreOpen|foot|45, -0, 110|442, 112, 214|

### Collision boxes

|Mesh|Group|Centre XYZ|Half XYZ|Height|Pitch / yaw °|
|---|---|---|---|---:|---|
|C2_Quay10|wall|0, -0, -305.5|500, 250, 305.5|611|0 / 0|
|C2_Corner|wall|0, -0, -305.5|250, 250, 305.5|611|0 / 0|
|C2_Causeway|incline|0, -0, 136.855|1011.19, 330, 13|26|8.53077 / 0|
|C2_Causeway|plinth|0, -0, -171|1000, 330, 149|298|0 / 0|
|C2_Causeway|side rail|0, 315, 198|1011.19, 16, 59|118|8.53077 / 0|
|C2_Causeway|side rail|0, -315, 198|1011.19, 16, 59|118|8.53077 / 0|
|C2_Bollards|pier|0, -0, -155.5|98, 41, 164.5|329|0 / 0|
|C2_Bollards|bitts|0, -0, 45|85.5, 36, 42.5|85|0 / 0|
|C2_MooringRope|rope|23, -0, 44|100.5, 53, 44|88|0 / 0|
|C2_QuaysideCrane|pier|-934, 713, -133|112.5, 399, 187|374|0 / 0|
|C2_QuaysideCrane|leg|-789, 534, 1488|237.5, 270, 1405|2810|0 / 0|
|C2_QuaysideCrane|bogie|-934, 713, 145|115, 354.5, 100.5|201|0 / 0|
|C2_QuaysideCrane|pier|-934, -713, -133|112.5, 399, 187|374|0 / 0|
|C2_QuaysideCrane|leg|-789, -534, 1488|237.5, 270, 1405|2810|0 / 0|
|C2_QuaysideCrane|bogie|-934, -713, 145|115, 354.5, 100.5|201|0 / 0|
|C2_QuaysideCrane|crossbeam|-834, -0, 998|85, 652.5, 61|122|0 / 0|
|C2_QuaysideCrane|headstay|185, 327, 3785|774, 62.5, 698.5|1397|0 / 0|
|C2_QuaysideCrane|pier|934, 713, -133|112.5, 399, 187|374|0 / 0|
|C2_QuaysideCrane|leg|789, 534, 1488|237.5, 270, 1405|2810|0 / 0|
|C2_QuaysideCrane|bogie|934, 713, 145|115, 354.5, 100.5|201|0 / 0|
|C2_QuaysideCrane|pier|934, -713, -133|112.5, 399, 187|374|0 / 0|
|C2_QuaysideCrane|leg|789, -534, 1488|237.5, 270, 1405|2810|0 / 0|
|C2_QuaysideCrane|bogie|934, -713, 145|115, 354.5, 100.5|201|0 / 0|
|C2_QuaysideCrane|crossbeam|834, -0, 998|85, 652.5, 61|122|0 / 0|
|C2_QuaysideCrane|headstay|185, -327, 3785|774, 62.5, 698.5|1397|0 / 0|
|C2_QuaysideCrane|boom|973, -0, 2857|2787.5, 352, 24.5|49|0 / 0|
|C2_QuaysideCrane|machine room|-1314, -0, 3395|463, 402.5, 231|462|0 / 0|
|C2_QuaysideCrane|trolley|2025, -0, 2778|278, 257, 85.5|171|0 / 0|
|C2_QuaysideCrane|crane cab|1634, 259, 2677|127.5, 116.5, 175|350|0 / 0|
|C2_QuaysideCrane|spreader|2025, -0, 1313|316.5, 243, 40.5|81|0 / 0|
|C2_FreighterStern|hull|714, -0, 309|486, 850, 629|1258|0 / 0|
|C2_FreighterStern|hull|-111, -0, 309|339, 841.5, 629|1258|0 / 0|
|C2_FreighterStern|hull|-696.5, -0, 309|246.5, 794.5, 629|1258|0 / 0|
|C2_FreighterStern|hull|-1071.5, -0, 309|128.5, 670.5, 629|1258|0 / 0|
|C2_FreighterStern|deckhouse|-137, -0, 1071|524, 566, 134.5|269|0 / 0|
|C2_FreighterStern|gallery|-137, -0, 1203|562, 601, 11|22|0 / 0|
|C2_FreighterStern|deckhouse|-162, -0, 1340|441, 512, 134.5|269|0 / 0|
|C2_FreighterStern|gallery|-162, -0, 1472|479, 547, 11|22|0 / 0|
|C2_FreighterStern|deckhouse|25, -0, 1609|317.5, 695, 134.5|269|0 / 0|
|C2_FreighterStern|gallery|25, -0, 1741|355.5, 730, 11|22|0 / 0|
|C2_FreighterStern|funnel|-716, -0, 1524|177.5, 192.5, 587|1174|0 / 0|
|C2_FreighterStern|stairs|778, -0, 1065.5|269.9, 74, 7|14|-29.8897 / 0|
|C2_FreighterStern|companionway|470, -0, 1199|83.5, 81, 8.5|17|0 / 0|
|C2_FreighterStern|mast|93, -0, 2014|20.5, 229, 278|556|0 / 0|
|C2_FreighterMid|floor|0, -0, -160|1200, 850, 160|320|0 / 0|
|C2_FreighterMid|hold wall|-796, -0, 109|404, 850, 111|222|0 / 0|
|C2_FreighterMid|hold wall|-796, -0, 416|404, 850, 198|396|0 / 0|
|C2_FreighterMid|kerb|-322, -0, 23|19, 850, 23|46|0 / 0|
|C2_FreighterMid|hatch|-625, -0, 977|521.5, 630.5, 41|82|0 / 0|
|C2_FreighterMid|hold wall|796, -0, 109|404, 850, 111|222|0 / 0|
|C2_FreighterMid|hold wall|796, -0, 416|404, 850, 198|396|0 / 0|
|C2_FreighterMid|kerb|322, -0, 23|19, 850, 23|46|0 / 0|
|C2_FreighterMid|hatch|625, -0, 977|521.5, 630.5, 41|82|0 / 0|
|C2_FreighterMid|deckhead|0, -0, 776|1200, 850, 162|324|0 / 0|
|C2_FreighterBow|hull|-895, -0, 309|305, 850, 629|1258|0 / 0|
|C2_FreighterBow|hull|-295, -0, 309|295, 814.5, 629|1258|0 / 0|
|C2_FreighterBow|hull|250, -0, 309|250, 694.5, 629|1258|0 / 0|
|C2_FreighterBow|hull|710, -0, 309|210, 478.5, 629|1258|0 / 0|
|C2_FreighterBow|hull|1060, -0, 309|140, 192.5, 629|1258|0 / 0|
|C2_FreighterBow|hatch|-564, -0, 979|526, 590.5, 43|86|0 / 0|
|C2_FreighterBow|post|741, -0, 1272|19, 20, 340.5|681|0 / 0|
|C2_StackA|container|0, -0, 129.5|302.5, 121, 129.5|259|0 / 0|
|C2_StackB|container|0, 123, 129.5|302.5, 121, 129.5|259|0 / 0|
|C2_StackB|container|0, -123, 129.5|302.5, 121, 129.5|259|0 / 0|
|C2_StackB|container|0, 123, 388.5|302.5, 121, 129.5|259|0 / 0|
|C2_StackC|container|0, 123, 129.5|302.5, 121, 129.5|259|0 / 0|
|C2_StackC|container|0, -123, 129.5|302.5, 121, 129.5|259|0 / 0|
|C2_StackC|container|0, -123, 388.5|302.5, 121, 129.5|259|0 / 0|
|C2_StackC|container|0, 123, 388.5|302.5, 121, 129.5|259|0 / 0|
|C2_StackC|container|0, -0, 647.5|302.5, 121, 129.5|259|0 / 0|
|C2_ReachStacker|chassis|-57, -0, 122|299, 118.5, 74.5|149|0 / 0|
|C2_ReachStacker|counterweight|-273, -0, 214|103.5, 138, 68.5|137|0 / 0|
|C2_ReachStacker|tyre|-243, 144, 83|85, 43, 83|166|0 / 0|
|C2_ReachStacker|tyre|180, 144, 83|85, 43, 83|166|0 / 0|
|C2_ReachStacker|tyre|-243, -144, 83|85, 43, 83|166|0 / 0|
|C2_ReachStacker|tyre|180, -144, 83|85, 43, 83|166|0 / 0|
|C2_ReachStacker|cab|-57, 76, 279|81.5, 68.5, 95|190|0 / 0|
|C2_ReachStacker|spreader|611, -0, 246|59.5, 279, 24|48|0 / 0|
|C2_ReachStacker|boom|179, -45, 362|414.5, 56, 57.5|115|12 / 0|
|C2_ReachStacker|joint|576, -20, 353|54.5, 50, 113|226|0 / 0|
|C2_Warehouse|floor|0, -0, -160|1200, 770, 160|320|0 / 0|
|C2_Warehouse|outer wall|0, 749, 389|1200, 42.5, 389|778|0 / 0|
|C2_Warehouse|end return|-1179, 527, 228.5|21, 243, 548.5|1097|0 / 0|
|C2_Warehouse|end return|-1179, -527, 228.5|21, 243, 548.5|1097|0 / 0|
|C2_Warehouse|lintel|-1179, -0, 658|21, 298.5, 120|240|0 / 0|
|C2_Warehouse|column|-1180, 704, 234|17, 20.5, 554|1108|0 / 0|
|C2_Warehouse|column|-787, 704, 234|17, 20.5, 554|1108|0 / 0|
|C2_Warehouse|column|-394, 704, 234|17, 20.5, 554|1108|0 / 0|
|C2_Warehouse|column|-1, 704, 234|17, 20.5, 554|1108|0 / 0|
|C2_Warehouse|column|392, 704, 234|17, 20.5, 554|1108|0 / 0|
|C2_Warehouse|column|785, 704, 234|17, 20.5, 554|1108|0 / 0|
|C2_Warehouse|column|1178, 704, 234|17, 20.5, 554|1108|0 / 0|
|C2_Warehouse|lockers|770, 645, 96|145, 27, 96|192|0 / 0|
|C2_Warehouse|bench|-796, 611, 45|117.5, 40.5, 45|90|0 / 0|
|C2_Warehouse|outer wall|0, -749, 389|1200, 42.5, 389|778|0 / 0|
|C2_Warehouse|end return|1179, 527, 228.5|21, 243, 548.5|1097|0 / 0|
|C2_Warehouse|end return|1179, -527, 228.5|21, 243, 548.5|1097|0 / 0|
|C2_Warehouse|lintel|1179, -0, 658|21, 298.5, 120|240|0 / 0|
|C2_Warehouse|column|-1180, -704, 234|17, 20.5, 554|1108|0 / 0|
|C2_Warehouse|column|-787, -704, 234|17, 20.5, 554|1108|0 / 0|
|C2_Warehouse|column|-394, -704, 234|17, 20.5, 554|1108|0 / 0|
|C2_Warehouse|column|-1, -704, 234|17, 20.5, 554|1108|0 / 0|
|C2_Warehouse|column|392, -704, 234|17, 20.5, 554|1108|0 / 0|
|C2_Warehouse|column|785, -704, 234|17, 20.5, 554|1108|0 / 0|
|C2_Warehouse|column|1178, -704, 234|17, 20.5, 554|1108|0 / 0|
|C2_Warehouse|catwalk|220, -606, 349|775, 97, 10.5|21|0 / 0|
|C2_Warehouse|stairs|-829, -609, 173|329.09, 77, 7|14|33.1589 / 0|
|C2_Warehouse|bench|-240, -642, 45|117.5, 40.5, 45|90|0 / 0|
|C2_Warehouse|bench|543, -642, 45|117.5, 40.5, 45|90|0 / 0|
|C2_Warehouse|lockers|857, -659, 96|87, 27, 96|192|0 / 0|
|C2_Warehouse|roof|0, -0, 904|1205, 805, 195|390|0 / 0|
|C2_HarbourOffice|floor|0, -0, -160|446.5, 356.5, 160|320|0 / 0|
|C2_HarbourOffice|back|-433, -0, 31|13.5, 356.5, 351|702|0 / 0|
|C2_HarbourOffice|side|0, 343, 32.5|445.5, 14.5, 352.5|705|0 / 0|
|C2_HarbourOffice|front|433, 229, 32.5|14, 127.5, 352.5|705|0 / 0|
|C2_HarbourOffice|side|0, -343, 32.5|445.5, 14.5, 352.5|705|0 / 0|
|C2_HarbourOffice|front|433, -229, 32.5|14, 127.5, 352.5|705|0 / 0|
|C2_HarbourOffice|lintel|430, -0, 324|17, 113.5, 64|128|0 / 0|
|C2_HarbourOffice|roof|0, -0, 396|502, 397, 19.5|39|0 / 0|
|C2_HarbourOffice|desk|-88, -78, 62|40, 214.5, 62|124|0 / 0|
|C2_HarbourOffice|lockers|-266, 281, 96|116, 27, 96|192|0 / 0|
|C2_HarbourOffice|bench|153, 251, 45|117.5, 40.5, 45|90|0 / 0|
|C2_HarbourOffice|shelves|-391, -40, 151|29, 258, 108|216|0 / 0|
|C2_HarbourOffice|aerial|-335, -221, 707|10.5, 10.5, 302|604|0 / 0|
|C2_Silos|pier|0, 426, -133.5|367, 382.5, 186.5|373|0 / 0|
|C2_Silos|bin|0, 426, 1229|355.5, 359.5, 1180|2360|0 / 0|
|C2_Silos|cap|0, 426, 2477|347, 347, 85.5|171|0 / 0|
|C2_Silos|pipe|442, 426, 1254|22.5, 22.5, 1224.5|2449|0 / 0|
|C2_Silos|pier|0, -426, -133.5|367, 382.5, 186.5|373|0 / 0|
|C2_Silos|bin|0, -426, 1229|355.5, 359.5, 1180|2360|0 / 0|
|C2_Silos|cap|0, -426, 2477|347, 347, 85.5|171|0 / 0|
|C2_Silos|pipe|442, -426, 1254|22.5, 22.5, 1224.5|2449|0 / 0|
|C2_Silos|bridge|0, -0, 2392|112, 222.5, 15.5|31|0 / 0|
|C2_Beacon|pier|0, -0, -91|512, 512, 229|458|0 / 0|
|C2_Beacon|tower|0, -0, 377|427, 427, 246|492|0 / 0|
|C2_Beacon|tower|0, -0, 868|397, 397, 246|492|0 / 0|
|C2_Beacon|tower|0, -0, 1359|367, 367, 246|492|0 / 0|
|C2_Beacon|tower|0, -0, 1850|337, 337, 246|492|0 / 0|
|C2_Beacon|tower|0, -0, 2341|307, 307, 246|492|0 / 0|
|C2_Beacon|tower|0, -0, 2832|277, 277, 246|492|0 / 0|
|C2_Beacon|tower|0, -0, 3323|247, 247, 246|492|0 / 0|
|C2_Beacon|lantern|0, -0, 4042|321, 321, 489|978|0 / 0|
|C2_StoreClosed|floor|0, -0, -160|225, 220, 160|320|0 / 0|
|C2_StoreClosed|return|0, 210, -7.5|225, 10, 312.5|625|0 / 0|
|C2_StoreClosed|jamb|211, 150, -27.5|14, 60, 292.5|585|0 / 0|
|C2_StoreClosed|return|0, -210, -7.5|225, 10, 312.5|625|0 / 0|
|C2_StoreClosed|jamb|211, -150, -27.5|14, 60, 292.5|585|0 / 0|
|C2_StoreClosed|back|-214, -0, -7.5|11, 205, 312.5|625|0 / 0|
|C2_StoreClosed|header|211, -0, 280|14, 102.5, 25|50|0 / 0|
|C2_StoreClosed|roof|0, -0, 316|225, 220, 12|24|0 / 0|
|C2_StoreClosed|leaf|221, 43, 124|4.5, 43.5, 124|248|0 / 0|
|C2_StoreClosed|leaf|221, -43, 124|4.5, 43.5, 124|248|0 / 0|
|C2_StoreClosed|lockers|-96, 165, 96|87, 27, 96|192|0 / 0|
|C2_StoreClosed|bench|-40, -157, 45|117.5, 40.5, 45|90|0 / 0|
|C2_StoreOpen|floor|0, -0, -160|225, 220, 160|320|0 / 0|
|C2_StoreOpen|return|0, 210, -7.5|225, 10, 312.5|625|0 / 0|
|C2_StoreOpen|jamb|211, 150, -27.5|14, 60, 292.5|585|0 / 0|
|C2_StoreOpen|return|0, -210, -7.5|225, 10, 312.5|625|0 / 0|
|C2_StoreOpen|jamb|211, -150, -27.5|14, 60, 292.5|585|0 / 0|
|C2_StoreOpen|back|-214, -0, -7.5|11, 205, 312.5|625|0 / 0|
|C2_StoreOpen|header|211, -0, 280|14, 102.5, 25|50|0 / 0|
|C2_StoreOpen|roof|0, -0, 316|225, 220, 12|24|0 / 0|
|C2_StoreOpen|leaf|243, 136, 124|4.5, 43.5, 124|248|0 / 0|
|C2_StoreOpen|leaf|243, -136, 124|4.5, 43.5, 124|248|0 / 0|
|C2_StoreOpen|lockers|-96, 165, 96|87, 27, 96|192|0 / 0|
|C2_StoreOpen|bench|-40, -157, 45|117.5, 40.5, 45|90|0 / 0|
|C2_UpgradeCrate|case|0, -0, 36|50, 33.5, 36|72|0 / 0|

## C3 · Lastlight Galleria · 18 modules

**Dead mall.** The concept's turquoise canopy and broken skylight lead to a continuous driveable arcade. Clock is the twin-faced sunburst fin. Leave a clear approach to its ±X faces. Put it on a separate pad beyond the shop roofs. Reserve the high silhouette when generating adjacent buildings. No illuminated storefront lettering is required.

Run Atrium on X at 1200 pitch. At both flanks of every bay place one of ShopA, ShopB, ShopC or ServiceBay. At local UE Y +1400 use yaw −90. At Y −1400 use yaw +90. Each entrance then looks toward the arcade. The gallery walks at +400. The six deliberately broken roof lights per bay and the open ends are intentional. Close each end with Entrance centred 800 beyond the final bay centre and face it outward (+X yaw 0, −X yaw 180). Keep the central aisle clear. Stage Fountain in a plaza or dedicate a bay to it and reroute traffic. Do not put a fountain on the centreline of a required straight route.

ServiceBay takes a complete store at (−101,0,0) in bay coordinates. The small signs and wire trolleys are freestanding props. DeliveryDock drives straight through at grade with loading platforms at +103. Escalator is wreckage. Its end platforms at X ±534 terminate at +14 and +400. Put the high end against a platform or leave it stranded in a closed area. The failed flight is a visual obstacle.

ParkingDeck has open X ends, 360 cm clear under a 40 cm slab, and a +400 top surface. Chain along X at 1200 pitch. ParkingRamp runs 2400 along +X with a 400 rise (9.46°). Set the ramp centre at (−1800,0,0) relative to the first deck, or (+1800,0,0) yaw 180 at the opposite end. Keep the other end open for lower access. The incline is a rotated slab collision box. Support the wedge with terrain and keep a level truck length clear of both breaks.

[Concept](../Art/Concepts/Cities/C3_concept.png) · [Mesh study](../Art/Concepts/Cities/C3_built.png) · [Manifest](../Art/ExportCities/C3.json)
[Inside the assembled arcade](../Art/Concepts/Cities/C3_inside.png)

|Mesh|Triangles|Minimum XYZ|Maximum XYZ|Placement|
|---|---:|---|---|---|
|C3_Atrium|8936 / 5144 / 2688|-607.5, -1014, -320|607.5, 1014, 1130|12 m bay. Through axis X, shops face inwards along Y. Deliberate missing panes in the roof.|
|C3_Entrance|5340 / 2280 / 1768|-230.5, -1024.5, -320|497.5, 1005.5, 1135|Grade level approach at +X. Attach the rear face at the end of an atrium run. Use a rotated copy as the far exit.|
|C3_ShopA|3492|-428, -603.5, -320|404.5, 603.5, 505.7|Door Prize. Ground aisle and abandoned display plinths.|
|C3_ShopB|3456|-428, -603.5, -320|404.5, 603.5, 505.7|Moth & Mitten. Partly dropped shutter, fitted shelving.|
|C3_ShopC|3992|-428, -603.5, -320|404.5, 603.5, 505.7|Fork Lift. Counter service with a side entrance.|
|C3_ParkingDeck|932|-600, -704.5, -320|600, 704.5, 504.55|Open lower storey. Deck top +400. Join the ramp at -X. Use 1200 X and 1400 Y pitch.|
|C3_ParkingRamp|1012|-1202.88, -323.5, -320|1202.88, 323.5, 507.515|24 m rise run to the upper deck. Level +400 at the +X end.|
|C3_ServiceBay|1392|-400, -600, -320|409.5, 600, 422|Use in place of a shop. Centre the store at (−101,0,0) in this bay, same yaw.|
|C3_DeliveryDock|2180|-765, -656, -320|765, 656, 660|Rear service lane along X. Raised loading platforms on both sides. Open at both ends.|
|C3_Escalator|2328|-534, -203, -320|534, 203, 504|Frozen pair rising +X to 400. Upper landing is broken off. Use as a dead end or abut a deck.|
|C3_FoodCourt|124|-63.5, -251.5, -320|63.5, 251.5, 503.5|Double-faced blade sign on an enamel pylon.|
|C3_Trolleys|3320|-130.4, -32, 0|117.191, 32, 105.4|Nested wire baskets with a twisted front caster. Park against a shop return.|
|C3_LightMast|376|-168.5, -112.5, -320|170.578, 112.5, 1358.47|Four shoebox lamps with one listing bracket.|
|C3_Fountain|4524|-279, -279, -320|279, 279, 395.5|Dry stepped terrazzo basin with corroded brass risers.|
|C3_Clock|1968|-281.5, -809, -320|281.5, 1245, 3661|Landmark. Off-centre sunburst dial on a split cream and coral concrete fin. Dial faces ±X.|
|C3_StoreClosed|2264|-225, -220, -320|260, 220, 328|Locked store. Swap the complete room at the same transform.|
|C3_StoreOpen|2156|-225, -220, -320|260, 220, 328|Forced leaf and broken lock. Walk in from +X.|
|C3_UpgradeCrate|1936|-55.767, -41.495, -1|55.767, 41.495, 104.879|Place on the floor in the open store at (−88,0,0). Lens uses the shared emission mask.|

### Tested clear volumes

|Mesh|Lane|Centre XYZ|Full XYZ|
|---|---|---|---|
|C3_Atrium|gun truck|0, -0, 306|1200, 998, 605|
|C3_Atrium|gallery|0, 813, 514|1200, 189, 220|
|C3_Atrium|gallery|0, -813, 514|1200, 189, 220|
|C3_Entrance|truck|105, -0, 198|830, 490, 392|
|C3_ShopA|foot|100, -0, 110|694, 154, 214|
|C3_ShopB|foot|100, -0, 110|694, 154, 214|
|C3_ShopC|foot|100, -0, 110|694, 154, 214|
|C3_ParkingDeck|lower truck|0, -0, 180|1200, 576, 360|
|C3_ParkingDeck|upper truck|0, -0, 585|1200, 576, 368|
|C3_ServiceBay|store approach|306, -0, 112|278, 171, 218|
|C3_DeliveryDock|truck|0, -0, 237|1530, 494, 463|
|C3_StoreOpen|foot|45, -0, 110|442, 112, 214|

### Collision boxes

|Mesh|Group|Centre XYZ|Half XYZ|Height|Pitch / yaw °|
|---|---|---|---|---:|---|
|C3_Atrium|floor|0, -0, -163.5|600, 1000, 156.5|313|0 / 0|
|C3_Atrium|terrazzo|0, -0, -4|600, 1000, 4|8|0 / 0|
|C3_Atrium|column|-561, 650, 262|38.5, 41.5, 582|1164|0 / 0|
|C3_Atrium|column|561, 650, 262|38.5, 41.5, 582|1164|0 / 0|
|C3_Atrium|gallery|0, 791, 382|600, 209, 18|36|0 / 0|
|C3_Atrium|balustrade|0, 605, 448|600, 4.5, 49|98|0 / 0|
|C3_Atrium|upper return|0, 985, 612|600, 15.5, 213.5|427|0 / 0|
|C3_Atrium|lower roof|0, 805, 825|600, 209, 17.5|35|0 / 0|
|C3_Atrium|glazing structure|0, 304, 970|600, 305, 156.5|313|0 / 0|
|C3_Atrium|seat|-386, 561, 33|116.5, 28, 33|66|0 / 0|
|C3_Atrium|seat|386, 561, 33|116.5, 28, 33|66|0 / 0|
|C3_Atrium|column|-561, -650, 262|38.5, 41.5, 582|1164|0 / 0|
|C3_Atrium|column|561, -650, 262|38.5, 41.5, 582|1164|0 / 0|
|C3_Atrium|gallery|0, -791, 382|600, 209, 18|36|0 / 0|
|C3_Atrium|balustrade|0, -605, 448|600, 4.5, 49|98|0 / 0|
|C3_Atrium|upper return|0, -985, 612|600, 15.5, 213.5|427|0 / 0|
|C3_Atrium|lower roof|0, -805, 825|600, 209, 17.5|35|0 / 0|
|C3_Atrium|glazing structure|0, -304, 970|600, 305, 156.5|313|0 / 0|
|C3_Atrium|seat|-386, -561, 33|116.5, 28, 33|66|0 / 0|
|C3_Atrium|seat|386, -561, 33|116.5, 28, 33|66|0 / 0|
|C3_Atrium|sign|0, -0, 655|12, 214.5, 38.5|77|0 / 0|
|C3_Entrance|floor|0, -0, -160|200, 1000, 160|320|0 / 0|
|C3_Entrance|wing|0, 668, 273.5|200, 333, 593.5|1187|0 / 0|
|C3_Entrance|jamb|-144, 335, 72|51, 24.5, 392|784|0 / 0|
|C3_Entrance|wing|0, -668, 273.5|200, 333, 593.5|1187|0 / 0|
|C3_Entrance|jamb|-144, -335, 72|51, 24.5, 392|784|0 / 0|
|C3_Entrance|head|0, -0, 665|200, 340.5, 202|404|0 / 0|
|C3_Entrance|gable|-175, -0, 977|25, 666, 147|294|0 / 0|
|C3_Entrance|coping|0, -0, 866|208, 1005.5, 18.5|37|0 / 0|
|C3_Entrance|marquee|345, -0, 627|164.5, 576, 165.5|331|0 / 0|
|C3_ShopA|floor|0, -0, -160|400, 600, 160|320|0 / 0|
|C3_ShopA|back|-385, -0, 40|15, 600, 360|720|0 / 0|
|C3_ShopA|party wall|0, 585, 43|400, 15, 363|726|0 / 0|
|C3_ShopA|fascia end|377, 562, 44|22.5, 39, 364|728|0 / 0|
|C3_ShopA|plinth|377, 325, 38|19.5, 202.5, 38.5|77|0 / 0|
|C3_ShopA|shop window|380, 325, 182|8.5, 204.5, 115|230|0 / 0|
|C3_ShopA|upright|377, 115, 1.5|21.5, 9.5, 321.5|643|0 / 0|
|C3_ShopA|shelving|-242, 527, 110|129, 37.5, 110.5|221|0 / 0|
|C3_ShopA|shelving|75, 527, 110|129, 37.5, 110.5|221|0 / 0|
|C3_ShopA|party wall|0, -585, 43|400, 15, 363|726|0 / 0|
|C3_ShopA|fascia end|377, -562, 44|22.5, 39, 364|728|0 / 0|
|C3_ShopA|plinth|377, -325, 38|19.5, 202.5, 38.5|77|0 / 0|
|C3_ShopA|shop window|380, -325, 182|8.5, 204.5, 115|230|0 / 0|
|C3_ShopA|upright|377, -115, 1.5|21.5, 9.5, 321.5|643|0 / 0|
|C3_ShopA|shelving|-242, -527, 110|129, 37.5, 110.5|221|0 / 0|
|C3_ShopA|shelving|75, -527, 110|129, 37.5, 110.5|221|0 / 0|
|C3_ShopA|fascia|374, -0, 345|26, 567, 58|116|0 / 0|
|C3_ShopA|roof|0, -0, 402|400, 600, 15.5|31|0 / 0|
|C3_ShopA|display|-129, 267, 58|100, 68, 58|116|0 / 0|
|C3_ShopA|display|-129, -267, 58|100, 68, 58|116|0 / 0|
|C3_ShopA|air handler|-136, 180, 453|112, 175.5, 38|76|0 / 0|
|C3_ShopB|floor|0, -0, -160|400, 600, 160|320|0 / 0|
|C3_ShopB|back|-385, -0, 40|15, 600, 360|720|0 / 0|
|C3_ShopB|party wall|0, 585, 43|400, 15, 363|726|0 / 0|
|C3_ShopB|fascia end|377, 562, 44|22.5, 39, 364|728|0 / 0|
|C3_ShopB|plinth|377, 325, 38|19.5, 202.5, 38.5|77|0 / 0|
|C3_ShopB|shutter|379, 325, 185|18.5, 202, 130|260|0 / 0|
|C3_ShopB|upright|377, 115, 1.5|21.5, 9.5, 321.5|643|0 / 0|
|C3_ShopB|shelving|-242, 527, 110|129, 37.5, 110.5|221|0 / 0|
|C3_ShopB|shelving|75, 527, 110|129, 37.5, 110.5|221|0 / 0|
|C3_ShopB|party wall|0, -585, 43|400, 15, 363|726|0 / 0|
|C3_ShopB|fascia end|377, -562, 44|22.5, 39, 364|728|0 / 0|
|C3_ShopB|plinth|377, -325, 38|19.5, 202.5, 38.5|77|0 / 0|
|C3_ShopB|shop window|380, -325, 182|8.5, 204.5, 115|230|0 / 0|
|C3_ShopB|upright|377, -115, 1.5|21.5, 9.5, 321.5|643|0 / 0|
|C3_ShopB|shelving|-242, -527, 110|129, 37.5, 110.5|221|0 / 0|
|C3_ShopB|shelving|75, -527, 110|129, 37.5, 110.5|221|0 / 0|
|C3_ShopB|fascia|374, -0, 345|26, 567, 58|116|0 / 0|
|C3_ShopB|roof|0, -0, 402|400, 600, 15.5|31|0 / 0|
|C3_ShopB|blind|377, -0, 266|14, 105, 38.5|77|0 / 0|
|C3_ShopB|rack|-99, 311, 82|127.5, 41, 82|164|0 / 0|
|C3_ShopB|rack|-99, -311, 82|127.5, 41, 82|164|0 / 0|
|C3_ShopB|air handler|-136, 180, 453|112, 175.5, 38|76|0 / 0|
|C3_ShopC|floor|0, -0, -160|400, 600, 160|320|0 / 0|
|C3_ShopC|back|-385, -0, 40|15, 600, 360|720|0 / 0|
|C3_ShopC|party wall|0, 585, 43|400, 15, 363|726|0 / 0|
|C3_ShopC|fascia end|377, 562, 44|22.5, 39, 364|728|0 / 0|
|C3_ShopC|plinth|377, 325, 38|19.5, 202.5, 38.5|77|0 / 0|
|C3_ShopC|shop window|380, 325, 182|8.5, 204.5, 115|230|0 / 0|
|C3_ShopC|upright|377, 115, 1.5|21.5, 9.5, 321.5|643|0 / 0|
|C3_ShopC|shelving|-242, 527, 110|129, 37.5, 110.5|221|0 / 0|
|C3_ShopC|shelving|75, 527, 110|129, 37.5, 110.5|221|0 / 0|
|C3_ShopC|party wall|0, -585, 43|400, 15, 363|726|0 / 0|
|C3_ShopC|fascia end|377, -562, 44|22.5, 39, 364|728|0 / 0|
|C3_ShopC|plinth|377, -325, 38|19.5, 202.5, 38.5|77|0 / 0|
|C3_ShopC|shop window|380, -325, 182|8.5, 204.5, 115|230|0 / 0|
|C3_ShopC|upright|377, -115, 1.5|21.5, 9.5, 321.5|643|0 / 0|
|C3_ShopC|shelving|-242, -527, 110|129, 37.5, 110.5|221|0 / 0|
|C3_ShopC|shelving|75, -527, 110|129, 37.5, 110.5|221|0 / 0|
|C3_ShopC|fascia|374, -0, 345|26, 567, 58|116|0 / 0|
|C3_ShopC|roof|0, -0, 402|400, 600, 15.5|31|0 / 0|
|C3_ShopC|counter|35, 283, 61|49, 182, 61|122|0 / 0|
|C3_ShopC|bench|-225, 201, 45|117.5, 40.5, 45|90|0 / 0|
|C3_ShopC|lockers|-161, -294, 96|145, 27, 96|192|0 / 0|
|C3_ShopC|air handler|-136, 180, 453|112, 175.5, 38|76|0 / 0|
|C3_ParkingDeck|floor|0, -0, -160|600, 700, 160|320|0 / 0|
|C3_ParkingDeck|deck|0, -0, 380|600, 700, 20|40|0 / 0|
|C3_ParkingDeck|post|-493, 546, 27.5|27.5, 34, 347.5|695|0 / 0|
|C3_ParkingDeck|post|-493, -546, 27.5|27.5, 34, 347.5|695|0 / 0|
|C3_ParkingDeck|wall rail|0, 684, 452|600, 8, 54.5|109|0 / 0|
|C3_ParkingDeck|post|493, 546, 27.5|27.5, 34, 347.5|695|0 / 0|
|C3_ParkingDeck|post|493, -546, 27.5|27.5, 34, 347.5|695|0 / 0|
|C3_ParkingDeck|wall rail|0, -684, 452|600, 8, 54.5|109|0 / 0|
|C3_ParkingRamp|incline|0, -0, 186.821|1216.55, 318.5, 13|26|9.46232 / 0|
|C3_ParkingRamp|plinth|0, -0, -171|1200, 318.5, 149|298|0 / 0|
|C3_ParkingRamp|side rail|0, 303.5, 248|1216.55, 16, 59|118|9.46232 / 0|
|C3_ParkingRamp|side rail|0, -303.5, 248|1216.55, 16, 59|118|9.46232 / 0|
|C3_ServiceBay|floor|0, -0, -160|400, 600, 160|320|0 / 0|
|C3_ServiceBay|back|-385, -0, 42|15, 600, 362|724|0 / 0|
|C3_ServiceBay|return|0, 585, 51|400, 15, 371|742|0 / 0|
|C3_ServiceBay|jamb|379, 421, 28.5|21, 179, 348.5|697|0 / 0|
|C3_ServiceBay|return|0, -585, 51|400, 15, 371|742|0 / 0|
|C3_ServiceBay|jamb|379, -421, 28.5|21, 179, 348.5|697|0 / 0|
|C3_ServiceBay|roof|0, -0, 402|400, 600, 17|34|0 / 0|
|C3_ServiceBay|header|379, -0, 347|21, 600, 42|84|0 / 0|
|C3_ServiceBay|lockers|-133, 454, 96|145, 27, 96|192|0 / 0|
|C3_ServiceBay|bench|-141, -411, 45|117.5, 40.5, 45|90|0 / 0|
|C3_DeliveryDock|floor|0, -0, -160|765, 656, 160|320|0 / 0|
|C3_DeliveryDock|outer wall|0, 635, 153.5|765, 21, 473.5|947|0 / 0|
|C3_DeliveryDock|dock|0, 458, -108.5|765, 170.5, 211.5|423|0 / 0|
|C3_DeliveryDock|post|-594, 582, 157.5|15.5, 15.5, 477.5|955|0 / 0|
|C3_DeliveryDock|post|-267, 582, 157.5|15.5, 15.5, 477.5|955|0 / 0|
|C3_DeliveryDock|post|131, 582, 157.5|15.5, 15.5, 477.5|955|0 / 0|
|C3_DeliveryDock|post|537, 582, 157.5|15.5, 15.5, 477.5|955|0 / 0|
|C3_DeliveryDock|freight|-577, 413, 156|62.5, 54, 53|106|0 / 0|
|C3_DeliveryDock|freight|-282, 428, 139|34.5, 43.5, 36|72|0 / 0|
|C3_DeliveryDock|freight|-360, 428, 139|34.5, 43.5, 36|72|0 / 0|
|C3_DeliveryDock|outer wall|0, -635, 153.5|765, 21, 473.5|947|0 / 0|
|C3_DeliveryDock|dock|0, -458, -108.5|765, 170.5, 211.5|423|0 / 0|
|C3_DeliveryDock|post|-594, -582, 157.5|15.5, 15.5, 477.5|955|0 / 0|
|C3_DeliveryDock|post|-267, -582, 157.5|15.5, 15.5, 477.5|955|0 / 0|
|C3_DeliveryDock|post|131, -582, 157.5|15.5, 15.5, 477.5|955|0 / 0|
|C3_DeliveryDock|post|537, -582, 157.5|15.5, 15.5, 477.5|955|0 / 0|
|C3_DeliveryDock|freight|-577, -413, 156|62.5, 54, 53|106|0 / 0|
|C3_DeliveryDock|freight|282, -428, 139|34.5, 43.5, 36|72|0 / 0|
|C3_DeliveryDock|freight|360, -428, 139|34.5, 43.5, 36|72|0 / 0|
|C3_DeliveryDock|roof|0, -0, 642|765, 656, 18|36|0 / 0|
|C3_Escalator|pier|-425, -0, -153|109, 203, 167|334|0 / 0|
|C3_Escalator|apron|425, -0, 389|109, 203, 11|22|0 / 0|
|C3_Escalator|step flight|0, 99, 189|379, 88, 11.5|23|32.0054 / 0|
|C3_Escalator|rail|0, 185, 245|388, 7.5, 60|120|32.0054 / 0|
|C3_Escalator|rail|0, 13, 245|388, 7.5, 60|120|32.0054 / 0|
|C3_Escalator|step flight|0, -99, 189|379, 88, 11.5|23|32.0054 / 0|
|C3_Escalator|rail|0, -13, 245|388, 7.5, 60|120|32.0054 / 0|
|C3_Escalator|rail|0, -185, 245|388, 7.5, 60|120|32.0054 / 0|
|C3_Escalator|underframe|33, -0, 144|281, 23.5, 147.5|295|0 / 0|
|C3_FoodCourt|pier|0, -0, -149|63.5, 63.5, 171|342|0 / 0|
|C3_FoodCourt|blade|0, -0, 412|26, 251.5, 56|112|0 / 0|
|C3_FoodCourt|pylon|0, -0, 247|22, 27, 247|494|0 / 0|
|C3_Trolleys|carts|-6, -0, 53|124.5, 32.5, 53|106|0 / 0|
|C3_LightMast|pier|0, -0, -119.5|58, 58, 200.5|401|0 / 0|
|C3_LightMast|pole|0, -0, 701|20, 20, 638|1276|0 / 0|
|C3_LightMast|lights|0, -0, 1326|171, 114.5, 43|86|0 / 0|
|C3_Fountain|basin|0, -0, -115|276, 276, 207|414|0 / 0|
|C3_Fountain|bowl|0, -0, 193|170, 170, 108|216|0 / 0|
|C3_Fountain|cap|0, -0, 347|61, 61, 48|96|0 / 0|
|C3_Clock|pier|0, -246, -125.5|281.5, 476.5, 194.5|389|0 / 0|
|C3_Clock|fin|0, -249, 353|134, 467.5, 300|600|0 / 0|
|C3_Clock|fin|0, -289, 952|134, 395, 300|600|0 / 0|
|C3_Clock|fin|0, -329, 1551|134, 322.5, 300|600|0 / 0|
|C3_Clock|fin|0, -369, 2150|134, 250, 300|600|0 / 0|
|C3_Clock|fin|0, -409, 2749|134, 177.5, 300|600|0 / 0|
|C3_Clock|fin|0, -449, 3348|134, 105, 300|600|0 / 0|
|C3_Clock|dial|0, 218, 2634|208, 686.5, 681.5|1363|0 / 0|
|C3_Clock|rays|0, 218, 2634|47, 1017, 1010.5|2021|0 / 0|
|C3_StoreClosed|floor|0, -0, -160|225, 220, 160|320|0 / 0|
|C3_StoreClosed|return|0, 210, -7.5|225, 10, 312.5|625|0 / 0|
|C3_StoreClosed|jamb|211, 150, -27.5|14, 60, 292.5|585|0 / 0|
|C3_StoreClosed|return|0, -210, -7.5|225, 10, 312.5|625|0 / 0|
|C3_StoreClosed|jamb|211, -150, -27.5|14, 60, 292.5|585|0 / 0|
|C3_StoreClosed|back|-214, -0, -7.5|11, 205, 312.5|625|0 / 0|
|C3_StoreClosed|header|211, -0, 280|14, 102.5, 25|50|0 / 0|
|C3_StoreClosed|roof|0, -0, 316|225, 220, 12|24|0 / 0|
|C3_StoreClosed|leaf|221, 43, 124|4.5, 43.5, 124|248|0 / 0|
|C3_StoreClosed|leaf|221, -43, 124|4.5, 43.5, 124|248|0 / 0|
|C3_StoreClosed|lockers|-96, 165, 96|87, 27, 96|192|0 / 0|
|C3_StoreClosed|bench|-40, -157, 45|117.5, 40.5, 45|90|0 / 0|
|C3_StoreOpen|floor|0, -0, -160|225, 220, 160|320|0 / 0|
|C3_StoreOpen|return|0, 210, -7.5|225, 10, 312.5|625|0 / 0|
|C3_StoreOpen|jamb|211, 150, -27.5|14, 60, 292.5|585|0 / 0|
|C3_StoreOpen|return|0, -210, -7.5|225, 10, 312.5|625|0 / 0|
|C3_StoreOpen|jamb|211, -150, -27.5|14, 60, 292.5|585|0 / 0|
|C3_StoreOpen|back|-214, -0, -7.5|11, 205, 312.5|625|0 / 0|
|C3_StoreOpen|header|211, -0, 280|14, 102.5, 25|50|0 / 0|
|C3_StoreOpen|roof|0, -0, 316|225, 220, 12|24|0 / 0|
|C3_StoreOpen|leaf|243, 136, 124|4.5, 43.5, 124|248|0 / 0|
|C3_StoreOpen|leaf|243, -136, 124|4.5, 43.5, 124|248|0 / 0|
|C3_StoreOpen|lockers|-96, 165, 96|87, 27, 96|192|0 / 0|
|C3_StoreOpen|bench|-40, -157, 45|117.5, 40.5, 45|90|0 / 0|
|C3_UpgradeCrate|case|0, -0, 36|50, 33.5, 36|72|0 / 0|

## CX · After closing · 29 modules

One shared CX_Trim atlas. These 29 pieces are independent ground scatter unless marked otherwise. Warning boards and wire posts have buried anchors. Boards fits a wall at X 0. HangingCable, CeilingFall and TornBanner hang down from a top support at Z 0. Raise them by the required fixing height and use the host wall or beam for attachment. The overview separates these fittings for inspection. Keep the cable drop above +360 over truck lanes, or place it outside them. Keep decorative debris off the tested drive and walk volumes. Close fitting collision is especially important at a doorway, where a full prop box can snag a player.

The references for wear are the gun kit's chipped enamel, exposed fasteners and rubbed brass. This set adds bent sheet, raised seams, threaded guards and drying paint on rough boards. Use the lens mask for the lantern and tripod. Fit one shared material M_CX_Trim using the channel rules above. The new scripts are belt_maps.py, belt_run.py, belt_parts.py, belt_show.py and belt_publish.py. The first argument is the literal prefix without the underscore. Use build pair on the runner to export, reimport and render both views.

[Overview](../Art/Concepts/Cities/CX_built.png) · [Eye level](../Art/Concepts/Cities/CX_eye.png) · [Manifest](../Art/ExportCities/CX.json)

|Mesh|Triangles|Minimum XYZ|Maximum XYZ|Placement|
|---|---:|---|---|---|
|CX_Pallets|1280|-68.631, -59.525, 0|75.074, 59.504, 64.5|Four skewed timber skids. Forks enter along X.|
|CX_BrokenCrates|864|-78, -43.749, 0|76, 40.249, 119.365|Split lid and a crate full of loose battens.|
|CX_Tarp|1076|-92, -80.84, 0|92.5, 79.966, 120.867|Tied and patched waterproof cover over two uneven loads.|
|CX_CableReel|1964|-71, -55, 0|134.8, 61.457, 142|A trailing end marks the payout side.|
|CX_Drums|1344|-71, -62.604, -0|97.177, 78.935, 97|Two fallen oil barrels wedged against an upright drum.|
|CX_Furniture|720|-102.5, -122.312, -1.937|102.5, 122.312, 129.937|Overturned desks, two chairs and a door jammed across a lane.|
|CX_Generator|1536|-59.277, -35.5, -0.5|58.5, 40.996, 82.576|Caged petrol set with side vents, pull guard and exhaust.|
|CX_FilingCabinet|1004|-92.575, -29, -0.05|95.191, 106.78, 110.35|Case on its back, drawers pulled up and papers spilt.|
|CX_SandbagWall|2320|-121.597, -22.009, -1.792|122.909, 22.04, 103.785|Repaired hessian revetment. Run along X.|
|CX_SandbagCorner|3480|-121.597, -79.009, -1.792|122.909, 84.37, 103.785|L return towards UE +Y.|
|CX_Wire|2206|-196.591, -34.999, -320|193.646, 35.047, 153.661|4 m barbed entanglement, X axis. Keep pedestrians clear.|
|CX_Boards|444|-1.5, -101.466, -4.234|20.5, 101.466, 177.112|Mount the rear face to a wall. The sill is Z zero, front +X.|
|CX_HangingCable|1368|-191, -18, -202|191, 18, 0.5|Top anchors at X ±180, Z 0. Drop beneath a lintel, keep off drive lanes.|
|CX_CeilingFall|336|-132.242, -57.5, -113.5|124.814, 57.5, 3.404|Acoustic panels still hanging from curled channel and wire. Origin at ceiling.|
|CX_RubbleA|1124|-148.289, -109.793, -2.277|155.679, 96.014, 95.181|Brick and timber. Ground scatter.|
|CX_RubbleB|1124|-160.346, -110.076, -2.039|140.779, 104.149, 94.797|Reinforced concrete. Ground scatter.|
|CX_RubbleC|1124|-157.462, -108.07, -2.736|137.289, 103.521, 95.736|Torn duct panels and masonry. Ground scatter.|
|CX_TornBanner|376|-7, -174.5, -136.745|8.5, 174.5, 4|Top rail is the mount, lettering faces +X.|
|CX_WarningA|380|-44.741, -79.5, -320|19, 79.5, 173.5|DETOUR AGAIN. Hand-painted face +X.|
|CX_WarningB|380|-44.741, -79.5, -320|19, 79.5, 177|FLOOR OPTIONAL. Hand-painted face +X.|
|CX_WarningC|380|-44.741, -79.5, -320|19, 79.5, 182|MIND THE VOID. Hand-painted face +X.|
|CX_WarningD|380|-44.741, -79.5, -320|19, 79.5, 187|SHORT CUT CLOSED. Hand-painted face +X.|
|CX_ClosedBags|1944|-109.582, -109.515, -1.254|110.08, 109.687, 41.971|Three closed, strapped recovery bags. Keep horizontal.|
|CX_FieldKitchen|900|-69.5, -92.5, 0|79.5, 92.5, 230|Fold-out stove, welded stock pot and mismatched pans.|
|CX_Cot|1184|-103, -41.853, -0.481|103, 75, 75|A field cot, rolled blanket, patched pillow and lantern.|
|CX_Radio|1176|-37.254, -48.749, 0|41, 49.758, 201.342|Valve field set on a packing case. Controls face +X.|
|CX_Floodlight|1096|-86.016, -58.596, -2|67, 58.596, 217.5|Service tripod. Aim along +X.|
|CX_CartDown|1276|-57, -66.082, -0.85|53.5, 46.868, 65.237|Bent wire basket resting on one side.|
|CX_Hatchback|1992|-189.5, -94.5, 0|190, 94.5, 152.149|Burnt-out shell. Blown glass, charred seats and missing bonnet.|

### Collision boxes

|Mesh|Group|Centre XYZ|Half XYZ|Height|Pitch / yaw °|
|---|---|---|---|---:|---|
|CX_Pallets|assembly|3.221, -0.01, 32.25|71.852, 59.514, 32.25|64.5|0 / 0|
|CX_BrokenCrates|assembly|-1, -1.75, 59.682|77, 41.999, 59.682|119.365|0 / 0|
|CX_Tarp|assembly|0.25, -0.437, 60.434|92.25, 80.403, 60.434|120.867|0 / 0|
|CX_CableReel|assembly|31.9, 3.228, 71|102.9, 58.228, 71|142|0 / 0|
|CX_Drums|assembly|13.088, 8.166, 48.5|84.088, 70.769, 48.5|97|0 / 0|
|CX_Furniture|assembly|0, -0, 64|102.5, 122.312, 65.937|131.873|0 / 0|
|CX_Generator|assembly|-0.388, 2.748, 41.038|58.888, 38.248, 41.538|83.076|0 / 0|
|CX_FilingCabinet|assembly|1.308, 38.89, 55.15|93.883, 67.89, 55.2|110.4|0 / 0|
|CX_SandbagWall|assembly|0.656, 0.015, 50.996|122.253, 22.025, 52.788|105.577|0 / 0|
|CX_SandbagCorner|return|87, 24, 51|23.5, 61.5, 51.5|103|0 / 0|
|CX_SandbagCorner|wall|0, -57, 51|121, 21.5, 51.5|103|0 / 0|
|CX_Wire|pier|-188, -0, -101|4.5, 5, 219|438|0 / 0|
|CX_Wire|pier|188, -0, -101|4.5, 5, 219|438|0 / 0|
|CX_Wire|wire|0, -0, 72|198, 34, 72.5|145|0 / 0|
|CX_Boards|assembly|9.5, -0, 86.439|11, 101.466, 90.673|181.347|0 / 0|
|CX_HangingCable|assembly|0, -0, -100.75|191, 18, 101.25|202.5|0 / 0|
|CX_CeilingFall|assembly|-3.714, -0, -55.048|128.528, 57.5, 58.452|116.904|0 / 0|
|CX_RubbleA|assembly|3.695, -6.89, 46.452|151.984, 102.903, 48.729|97.458|0 / 0|
|CX_RubbleB|assembly|-9.784, -2.963, 46.379|150.563, 107.113, 48.418|96.836|0 / 0|
|CX_RubbleC|assembly|-10.086, -2.274, 46.5|147.375, 105.795, 49.236|98.471|0 / 0|
|CX_TornBanner|assembly|0.75, -0, -66.373|7.75, 174.5, 70.373|140.745|0 / 0|
|CX_WarningA|pier|0, -0, -74|5.5, 7, 246|492|0 / 0|
|CX_WarningA|board|11, -0, 139|9, 79.5, 35|70|0 / 0|
|CX_WarningB|pier|0, -0, -71.5|5.5, 7, 248.5|497|0 / 0|
|CX_WarningB|board|11, -0, 139|9, 79.5, 35|70|0 / 0|
|CX_WarningC|pier|0, -0, -69|5.5, 7, 251|502|0 / 0|
|CX_WarningC|board|11, -0, 139|9, 79.5, 35|70|0 / 0|
|CX_WarningD|pier|0, -0, -66.5|5.5, 7, 253.5|507|0 / 0|
|CX_WarningD|board|11, -0, 139|9, 79.5, 35|70|0 / 0|
|CX_ClosedBags|assembly|0.249, 0.086, 20.358|109.831, 109.601, 21.612|43.225|0 / 0|
|CX_FieldKitchen|assembly|5, -0, 115|74.5, 92.5, 115|230|0 / 0|
|CX_Cot|assembly|0, 16.573, 37.259|103, 58.426, 37.741|75.481|0 / 0|
|CX_Radio|assembly|1.873, 0.505, 100.671|39.127, 49.254, 100.671|201.342|0 / 0|
|CX_Floodlight|assembly|-9.508, -0, 107.75|76.508, 58.596, 109.75|219.5|0 / 0|
|CX_CartDown|assembly|-1.75, -9.607, 32.193|55.25, 56.475, 33.043|66.086|0 / 0|
|CX_Hatchback|assembly|0.25, -0, 76.075|189.75, 94.5, 76.075|152.149|0 / 0|

## C4 · Departures · 17 modules

One M_C4_Trim material. The control tower is the skyline marker. Hangar has open doors at both ends. Terminal repeats every 1200 along X and its folded roof meets at a valley. Keep the long central aisle free. The baggage carousel and jet bridge are standalone pieces. The bridge floor is +340 and needs a raised concourse or stairs at its ends. Its clearance below is insufficient for a gun truck.

Place AirlinerTail, AirlinerCabin and AirlinerNose at X −1200, 0, +1200 with identical Y, Z and yaw. Front is +X. Both doors face UE +Y with stairs down to grade. Walk at +141 through a 92 cm aisle. Keep 14 m clear either side for wings. Ring panels and seat backs replace the concept's open cut ends. The cabin and two boarding approaches are traversable. The nose cone, flight deck, tail cone and control lantern are sealed. Place the optional store in the hangar at (0,1180,0) facing +X, outside the bench line and truck probe. Never place it at the wing sweep of a parked plane.

[Concept](../Art/Concepts/Cities/C4_concept.png) · [Overview](../Art/Concepts/Cities/C4_built.png) · [Eye level](../Art/Concepts/Cities/C4_eye.png) · [Manifest](../Art/ExportCities/C4.json)

|Mesh|Triangles|Minimum XYZ|Maximum XYZ|Placement|
|---|---:|---|---|---|
|C4_AirlinerTail|5584 / 4782 / 3710|-630, -540.833, -19.988|600, 540.833, 755|Fin, auxiliary intake and aft boarding steps.|
|C4_AirlinerCabin|11280 / 8632 / 6016|-600, -1338, 0|600, 1338, 446.295|Two swept wings and underslung engines. Walk along X.|
|C4_AirlinerNose|6404 / 5158 / 3986|-600, -210.5, -19.988|600, 465.959, 446.295|Flight deck and forward boarding steps.|
|C4_Hangar|17300 / 10908 / 6284|-1475.5, -1853.76, -320|1475.5, 1853.76, 1291.85|Barrel vault, through doors, side workshops and light wells. Run X.|
|C4_Terminal|3412|-610.406, -1067, -320|610.406, 1067, 986.502|12 m folded-roof bay with baggage queue, departure seats and service desk.|
|C4_JetBridge|1912|-710, -174, -320|710, 174, 642|Freestanding elevated connector. Foot deck +340, both ends open.|
|C4_ControlTower|3188|-613, -613, -320|613, 613, 4505|Landmark. Flared control lantern, exterior balcony and striped VHF mast.|
|C4_PropPlane|1644|-487, -517.5, 0|292.5, 517.5, 289|Short field high wing. Radial nose, fixed gear and stopped two-blade prop.|
|C4_FuelTruck|4080|-388.5, -127, 0|366, 127, 320|Fuel bowser. Cab faces +X.|
|C4_BaggageTrain|4864|-508, -127, 0|512, 127, 264|Tug with two linked baggage carts, align X.|
|C4_Carousel|1512|-356.571, -118.708, 0|356.571, 118.708, 145|Stainless baggage loop with slatted black return. Place clear of the truck lane.|
|C4_EdgeLights|432|-437.5, -27.5, -320|437.5, 27.5, 67|10 m runway light run.|
|C4_RunwaySign|384|-25.18, -151.5, -320|27.5, 151.5, 131|Runway direction block. Front +X.|
|C4_Radar|3068|-243, -578.5, -320|243, 578.5, 1541.97|Parabolic slat array on a triangulated frame.|
|C4_StoreClosed|2264|-225, -220, -320|260, 220, 328|Locked store. Swap the complete room at the same transform.|
|C4_StoreOpen|2156|-225, -220, -320|260, 220, 328|Forced leaf and broken lock. Walk in from +X.|
|C4_UpgradeCrate|1936|-55.767, -41.495, -1|55.767, 41.495, 104.879|Place on the floor in the open store at (−88,0,0). Lens uses the shared emission mask.|

### Tested clear volumes

|Mesh|Lane|Centre XYZ|Full XYZ|
|---|---|---|---|
|C4_AirlinerTail|boarding|0, 78, 244|104, 248, 198|
|C4_AirlinerTail|aisle|211.5, -0, 249|777, 92, 210|
|C4_AirlinerCabin|aisle|0, -0, 249|1200, 92, 210|
|C4_AirlinerNose|boarding|0, 78, 244|104, 248, 198|
|C4_AirlinerNose|aisle|-211, -0, 249|778, 92, 210|
|C4_Hangar|truck|0, -0, 331|3050, 968, 650|
|C4_Terminal|truck|0, -0, 305|1200, 796, 602|
|C4_JetBridge|foot|0, -0, 467|1420, 209, 246|
|C4_StoreOpen|foot|45, -0, 110|442, 112, 214|

### Collision boxes

|Mesh|Group|Centre XYZ|Half XYZ|Height|Pitch / yaw °|
|---|---|---|---|---:|---|
|C4_AirlinerTail|cabin floor|199.5, -0, 70|400.5, 161, 71|142|0 / 0|
|C4_AirlinerTail|crown|199.5, -0, 403|400.5, 163.5, 36|72|0 / 0|
|C4_AirlinerTail|cabin side|-138.5, 162, 250|62.5, 32.5, 115|230|0 / 0|
|C4_AirlinerTail|seats|-157, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerTail|cabin side|338, 162, 250|262, 32.5, 115|230|0 / 0|
|C4_AirlinerTail|seats|206, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerTail|seats|292, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerTail|seats|378, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerTail|seats|464, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerTail|seats|550, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerTail|cabin side|-138.5, -162, 250|62.5, 32.5, 115|230|0 / 0|
|C4_AirlinerTail|seats|-157, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerTail|cabin side|338, -162, 250|262, 32.5, 115|230|0 / 0|
|C4_AirlinerTail|seats|206, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerTail|seats|292, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerTail|seats|378, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerTail|seats|464, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerTail|seats|550, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerTail|stairs|0, 330, 63.5|147.886, 70.5, 7|14|28.4713 / -90|
|C4_AirlinerTail|step|0, 193, 136|72.5, 41.5, 5|10|0 / 0|
|C4_AirlinerTail|plug|0, -173, 250|76.5, 13, 112|224|0 / 0|
|C4_AirlinerTail|bulkhead|-200, -0, 251|8, 161, 128|256|0 / 0|
|C4_AirlinerTail|end fairing|-399, -0, 242|200.5, 157.5, 149.5|299|0 / 0|
|C4_AirlinerTail|fin|-489, -0, 553|134.5, 22, 205|410|0 / 0|
|C4_AirlinerTail|stabilizer|-435, 310, 370|151, 212, 32.5|65|0 / 0|
|C4_AirlinerTail|stabilizer|-435, -310, 370|151, 212, 32.5|65|0 / 0|
|C4_AirlinerCabin|cabin floor|0, -0, 70|600, 161, 71|142|0 / 0|
|C4_AirlinerCabin|crown|0, -0, 403|600, 163.5, 36|72|0 / 0|
|C4_AirlinerCabin|cabin side|0, 162, 250|600, 32.5, 115|230|0 / 0|
|C4_AirlinerCabin|seats|-556, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|-470, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|-384, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|-298, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|-212, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|-126, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|-40, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|46, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|132, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|218, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|304, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|390, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|476, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|wing|-118, 729, 224|251, 602, 66.5|133|0 / 16|
|C4_AirlinerCabin|nacelle|98, 542, 135|204.5, 88, 104|208|0 / 0|
|C4_AirlinerCabin|landing gear|0, 245, 91|106, 40, 91|182|0 / 0|
|C4_AirlinerCabin|cabin side|0, -162, 250|600, 32.5, 115|230|0 / 0|
|C4_AirlinerCabin|seats|-556, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|-470, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|-384, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|-298, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|-212, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|-126, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|-40, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|46, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|132, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|218, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|304, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|390, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|seats|476, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerCabin|wing|-118, -729, 224|251, 602, 66.5|133|0 / -16|
|C4_AirlinerCabin|nacelle|98, -542, 135|204.5, 88, 104|208|0 / 0|
|C4_AirlinerCabin|landing gear|0, -245, 91|106, 40, 91|182|0 / 0|
|C4_AirlinerNose|cabin floor|-199, -0, 70|401, 161, 71|142|0 / 0|
|C4_AirlinerNose|crown|-199, -0, 403|401, 163.5, 36|72|0 / 0|
|C4_AirlinerNose|cabin side|-338, 162, 250|262, 32.5, 115|230|0 / 0|
|C4_AirlinerNose|seats|-556, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerNose|seats|-470, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerNose|seats|-384, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerNose|seats|-298, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerNose|seats|-212, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerNose|seats|-126, 98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerNose|cabin side|139, 162, 250|63, 32.5, 115|230|0 / 0|
|C4_AirlinerNose|cabin side|-338, -162, 250|262, 32.5, 115|230|0 / 0|
|C4_AirlinerNose|seats|-556, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerNose|seats|-470, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerNose|seats|-384, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerNose|seats|-298, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerNose|seats|-212, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerNose|seats|-126, -98, 201|31.5, 45, 60|120|0 / 0|
|C4_AirlinerNose|cabin side|139, -162, 250|63, 32.5, 115|230|0 / 0|
|C4_AirlinerNose|stairs|0, 330, 63.5|147.886, 70.5, 7|14|28.4713 / -90|
|C4_AirlinerNose|step|0, 193, 136|72.5, 41.5, 5|10|0 / 0|
|C4_AirlinerNose|plug|0, -173, 250|76.5, 13, 112|224|0 / 0|
|C4_AirlinerNose|bulkhead|200, -0, 251|8, 161, 128|256|0 / 0|
|C4_AirlinerNose|end fairing|399, -0, 242|200.5, 157.5, 149.5|299|0 / 0|
|C4_AirlinerNose|nose gear|265, -0, 62|44.5, 38.5, 62|124|0 / 0|
|C4_Hangar|floor|0, -0, -160|1430, 1840, 160|320|0 / 0|
|C4_Hangar|side|0, 1815, 318|1430, 25, 638|1276|0 / 0|
|C4_Hangar|pier|-1251.25, 1742, 322.5|17, 17.5, 642.5|1285|0 / 0|
|C4_Hangar|pier|-893.75, 1742, 322.5|17, 17.5, 642.5|1285|0 / 0|
|C4_Hangar|pier|-536.25, 1742, 322.5|17, 17.5, 642.5|1285|0 / 0|
|C4_Hangar|pier|-178.75, 1742, 322.5|17, 17.5, 642.5|1285|0 / 0|
|C4_Hangar|pier|178.75, 1742, 322.5|17, 17.5, 642.5|1285|0 / 0|
|C4_Hangar|pier|536.25, 1742, 322.5|17, 17.5, 642.5|1285|0 / 0|
|C4_Hangar|pier|893.75, 1742, 322.5|17, 17.5, 642.5|1285|0 / 0|
|C4_Hangar|pier|1251.25, 1742, 322.5|17, 17.5, 642.5|1285|0 / 0|
|C4_Hangar|return|-1403, 1612, 288.5|27, 228, 608.5|1217|0 / 0|
|C4_Hangar|return|1403, 1612, 288.5|27, 228, 608.5|1217|0 / 0|
|C4_Hangar|head|-1404, -0, 1074|33, 1820, 201.5|403|0 / 0|
|C4_Hangar|bench|-876, 1641, 45|117.5, 40.5, 45|90|0 / 0|
|C4_Hangar|bench|181, 1641, 45|117.5, 40.5, 45|90|0 / 0|
|C4_Hangar|bench|853, 1641, 45|117.5, 40.5, 45|90|0 / 0|
|C4_Hangar|lockers|-392, 1642, 96|174, 27, 96|192|0 / 0|
|C4_Hangar|side|0, -1815, 318|1430, 25, 638|1276|0 / 0|
|C4_Hangar|pier|-1251.25, -1742, 322.5|17, 17.5, 642.5|1285|0 / 0|
|C4_Hangar|pier|-893.75, -1742, 322.5|17, 17.5, 642.5|1285|0 / 0|
|C4_Hangar|pier|-536.25, -1742, 322.5|17, 17.5, 642.5|1285|0 / 0|
|C4_Hangar|pier|-178.75, -1742, 322.5|17, 17.5, 642.5|1285|0 / 0|
|C4_Hangar|pier|178.75, -1742, 322.5|17, 17.5, 642.5|1285|0 / 0|
|C4_Hangar|pier|536.25, -1742, 322.5|17, 17.5, 642.5|1285|0 / 0|
|C4_Hangar|pier|893.75, -1742, 322.5|17, 17.5, 642.5|1285|0 / 0|
|C4_Hangar|pier|1251.25, -1742, 322.5|17, 17.5, 642.5|1285|0 / 0|
|C4_Hangar|return|-1403, -1612, 288.5|27, 228, 608.5|1217|0 / 0|
|C4_Hangar|return|1403, -1612, 288.5|27, 228, 608.5|1217|0 / 0|
|C4_Hangar|head|1404, -0, 1074|33, 1820, 201.5|403|0 / 0|
|C4_Hangar|bench|-876, -1641, 45|117.5, 40.5, 45|90|0 / 0|
|C4_Hangar|bench|181, -1641, 45|117.5, 40.5, 45|90|0 / 0|
|C4_Hangar|bench|853, -1641, 45|117.5, 40.5, 45|90|0 / 0|
|C4_Hangar|lockers|-392, -1642, 96|174, 27, 96|192|0 / 0|
|C4_Hangar|vault|0, -0, 1093|1430, 1840, 181|362|0 / 0|
|C4_Terminal|floor|0, -0, -160|600, 1024, 160|320|0 / 0|
|C4_Terminal|spandrel|0, 997, -82|600, 26.5, 238|476|0 / 0|
|C4_Terminal|facade|0, 996, 453|600, 11, 308.5|617|0 / 0|
|C4_Terminal|pier|-563, 741, 224.5|32.5, 32.5, 544.5|1089|0 / 0|
|C4_Terminal|pier|563, 741, 224.5|32.5, 32.5, 544.5|1089|0 / 0|
|C4_Terminal|bench|-198, 851, 70|265, 51.5, 70|140|0 / 0|
|C4_Terminal|counter|311, 726, 52|134, 49, 52|104|0 / 0|
|C4_Terminal|spandrel|0, -997, -82|600, 26.5, 238|476|0 / 0|
|C4_Terminal|facade|0, -996, 453|600, 11, 308.5|617|0 / 0|
|C4_Terminal|pier|-563, -741, 224.5|32.5, 32.5, 544.5|1089|0 / 0|
|C4_Terminal|pier|563, -741, 224.5|32.5, 32.5, 544.5|1089|0 / 0|
|C4_Terminal|bench|-198, -851, 70|265, 51.5, 70|140|0 / 0|
|C4_Terminal|counter|311, -726, 52|134, 49, 52|104|0 / 0|
|C4_Terminal|roof|0, -0, 849|600, 1067, 135.5|271|0 / 0|
|C4_JetBridge|deck|0, -0, 321|710, 160, 19|38|0 / 0|
|C4_JetBridge|roof|0, -0, 624|710, 167.5, 18|36|0 / 0|
|C4_JetBridge|pier|-353, -0, -6.5|54, 111, 313.5|627|0 / 0|
|C4_JetBridge|bellows|0, 151, 470|710, 9.5, 143|286|0 / 0|
|C4_JetBridge|pier|353, -0, -6.5|54, 111, 313.5|627|0 / 0|
|C4_JetBridge|bellows|0, -151, 470|710, 9.5, 143|286|0 / 0|
|C4_ControlTower|pier|0, -0, -88|455, 455, 232|464|0 / 0|
|C4_ControlTower|shaft|0, -0, 1614|341, 341, 1516|3032|0 / 0|
|C4_ControlTower|cab|0, -0, 3381|606, 606, 250.5|501|0 / 0|
|C4_ControlTower|antenna|0, -0, 4040|30.5, 30.5, 470|940|0 / 0|
|C4_PropPlane|body|-91, -0, 149|372.5, 77.5, 91.5|183|0 / 0|
|C4_PropPlane|wing|-12, -0, 276|98, 520, 11.5|23|0 / 0|
|C4_PropPlane|gear|112, -0, 61|36, 109, 61|122|0 / 0|
|C4_PropPlane|tail|-408, -0, 171|75.5, 199.5, 19|38|0 / 0|
|C4_FuelTruck|cab|235, -0, 113|107.5, 106, 65|130|0 / 0|
|C4_FuelTruck|frame|-118, -0, 93|270.5, 102.5, 24.5|49|0 / 0|
|C4_FuelTruck|tank|-132, -0, 210|255.5, 102.5, 104|208|0 / 0|
|C4_FuelTruck|wheels|-232, -0, 44|109, 112.5, 44|88|0 / 0|
|C4_FuelTruck|front axle|235, -0, 48|60.5, 117.5, 48|96|0 / 0|
|C4_BaggageTrain|cab|381, -0, 113|107.5, 106, 65|130|0 / 0|
|C4_BaggageTrain|cart|-301, -0, 62|133, 86.5, 14.5|29|0 / 0|
|C4_BaggageTrain|baggage|-301, -0, 113|134.5, 90.5, 112.5|225|0 / 0|
|C4_BaggageTrain|cart|21, -0, 62|133, 86.5, 14.5|29|0 / 0|
|C4_BaggageTrain|baggage|21, -0, 113|134.5, 90.5, 112.5|225|0 / 0|
|C4_BaggageTrain|front axle|21, -0, 48|60.5, 117.5, 48|96|0 / 0|
|C4_Carousel|assembly|0, -0, 72.5|356.571, 118.708, 72.5|145|0 / 0|
|C4_EdgeLights|pier|-410, -0, -155.5|27.5, 27.5, 164.5|329|0 / 0|
|C4_EdgeLights|light|-410, -0, 35|15.5, 15.5, 35|70|0 / 0|
|C4_EdgeLights|pier|0, -0, -155.5|27.5, 27.5, 164.5|329|0 / 0|
|C4_EdgeLights|light|0, -0, 35|15.5, 15.5, 35|70|0 / 0|
|C4_EdgeLights|pier|410, -0, -155.5|27.5, 27.5, 164.5|329|0 / 0|
|C4_EdgeLights|light|410, -0, 35|15.5, 15.5, 35|70|0 / 0|
|C4_RunwaySign|pier|0, 116, -122|10.5, 11, 198|396|0 / 0|
|C4_RunwaySign|pier|0, -116, -122|10.5, 11, 198|396|0 / 0|
|C4_RunwaySign|board|0, -0, 83|23.5, 151.5, 48|96|0 / 0|
|C4_Radar|pier|-207, 207, -125|36, 36, 195|390|0 / 0|
|C4_Radar|pier|-207, -207, -125|36, 36, 195|390|0 / 0|
|C4_Radar|pier|207, 207, -125|36, 36, 195|390|0 / 0|
|C4_Radar|pier|207, -207, -125|36, 36, 195|390|0 / 0|
|C4_Radar|frame|0, -0, 520|222, 222, 521|1042|0 / 0|
|C4_Radar|array|87, -0, 1289|145.5, 579, 260.5|521|0 / 0|
|C4_StoreClosed|floor|0, -0, -160|225, 220, 160|320|0 / 0|
|C4_StoreClosed|return|0, 210, -7.5|225, 10, 312.5|625|0 / 0|
|C4_StoreClosed|jamb|211, 150, -27.5|14, 60, 292.5|585|0 / 0|
|C4_StoreClosed|return|0, -210, -7.5|225, 10, 312.5|625|0 / 0|
|C4_StoreClosed|jamb|211, -150, -27.5|14, 60, 292.5|585|0 / 0|
|C4_StoreClosed|back|-214, -0, -7.5|11, 205, 312.5|625|0 / 0|
|C4_StoreClosed|header|211, -0, 280|14, 102.5, 25|50|0 / 0|
|C4_StoreClosed|roof|0, -0, 316|225, 220, 12|24|0 / 0|
|C4_StoreClosed|leaf|221, 43, 124|4.5, 43.5, 124|248|0 / 0|
|C4_StoreClosed|leaf|221, -43, 124|4.5, 43.5, 124|248|0 / 0|
|C4_StoreClosed|lockers|-96, 165, 96|87, 27, 96|192|0 / 0|
|C4_StoreClosed|bench|-40, -157, 45|117.5, 40.5, 45|90|0 / 0|
|C4_StoreOpen|floor|0, -0, -160|225, 220, 160|320|0 / 0|
|C4_StoreOpen|return|0, 210, -7.5|225, 10, 312.5|625|0 / 0|
|C4_StoreOpen|jamb|211, 150, -27.5|14, 60, 292.5|585|0 / 0|
|C4_StoreOpen|return|0, -210, -7.5|225, 10, 312.5|625|0 / 0|
|C4_StoreOpen|jamb|211, -150, -27.5|14, 60, 292.5|585|0 / 0|
|C4_StoreOpen|back|-214, -0, -7.5|11, 205, 312.5|625|0 / 0|
|C4_StoreOpen|header|211, -0, 280|14, 102.5, 25|50|0 / 0|
|C4_StoreOpen|roof|0, -0, 316|225, 220, 12|24|0 / 0|
|C4_StoreOpen|leaf|243, 136, 124|4.5, 43.5, 124|248|0 / 0|
|C4_StoreOpen|leaf|243, -136, 124|4.5, 43.5, 124|248|0 / 0|
|C4_StoreOpen|lockers|-96, 165, 96|87, 27, 96|192|0 / 0|
|C4_StoreOpen|bench|-40, -157, 45|117.5, 40.5, 45|90|0 / 0|
|C4_UpgradeCrate|case|0, -0, 36|50, 33.5, 36|72|0 / 0|

## C5 · Depot, Issues and Returns · 15 modules

One M_C5_Trim atlas. Tunnel10 joins at ±500 X. Place BlastEntrance at +650 relative to the last tunnel centre or −650 yaw 180 at the far end. With no tunnel place it directly against Bunker at +1365 or −1365 yaw 180. The visible sliding leaves are fixed open. The measured central strip admits a gun truck. Earth cover is modelled and uses stepped proxy boxes. Dress the lower sloping shoulders with terrain.

Rack is 6 m long. Repeat three per side at local X −600, 0 and +600 and UE Y ±791 inside the 24.3 m bunker. Place an optional store at (0,444,0), +X facing. Reserve the opposite side for loading. IssuesOffice is a separate walk-in counter. Gatehouse has a raised arm, approach along X at UE Y −309. Fence10 uses 1000 pitch. FenceCorner has 500 cm legs towards −X and +Y. Keep loose rounds and props out of queue lanes. The trolley is empty.

[Concept](../Art/Concepts/Cities/C5_concept.png) · [Overview](../Art/Concepts/Cities/C5_built.png) · [Eye level](../Art/Concepts/Cities/C5_eye.png) · [Manifest](../Art/ExportCities/C5.json)

|Mesh|Triangles|Minimum XYZ|Maximum XYZ|Placement|
|---|---:|---|---|---|
|C5_Tunnel10|564|-500, -420, -320|500, 420, 565.5|10 m pitch, armoured utility tunnel.|
|C5_BlastEntrance|2396|-150, -770, -320|236, 770, 714|Open sliding leaves. Front +X.|
|C5_Bunker|9728 / 6112 / 5040|-1302, -1663, -320|1302, 1663, 1760|Through magazine with earth bund. Pair rack rows along the outer walls.|
|C5_Rack|4492|-295.5, -103.77, -320|295.5, 109.5, 1155|6 m pitch. Empty scalloped cradles, keeper bars and access ladder.|
|C5_LoadingGantry|1076|-227.5, -639.08, -320|227.5, 639.08, 994.5|Overhead travelling hoist with two yellow A-frames and a chain block.|
|C5_GuardTower|3244|-330.5, -327, -320|330.5, 327, 1846.5|Lookout with caged corner lamps and ladder.|
|C5_Gatehouse|620|-235, -490, -320|235, 48.617, 659.086|Barrier raised. Approach along X, lane offset to UE +Y.|
|C5_Fence10|1848|-498.949, -4.5, -320|498.949, 56.431, 292.566|Straight 10 m chain link along X.|
|C5_FenceCorner|1848|-498.949, -4.5, -320|4.5, 498.949, 292.566|5 m legs towards −X and UE +Y.|
|C5_ScoutWreck|3296|-234.5, -132.5, -1|249, 132.5, 315.505|Six-wheel armoured car with a sunken axle and a twisted hatch.|
|C5_IssuesOffice|1660|-382, -466, -320|382, 466, 366.5|Pedestrian counter with queue railing and open service aisle.|
|C5_WarheadTrolley|1676|-147, -99, 0|277, 99, 134|Empty saddle truck. Tow eye points forward.|
|C5_StoreClosed|2264|-225, -220, -320|260, 220, 328|Locked store. Swap the complete room at the same transform.|
|C5_StoreOpen|2156|-225, -220, -320|260, 220, 328|Forced leaf and broken lock. Walk in from +X.|
|C5_UpgradeCrate|1936|-55.767, -41.495, -1|55.767, 41.495, 104.879|Place on the floor in the open store at (−88,0,0). Lens uses the shared emission mask.|

### Tested clear volumes

|Mesh|Lane|Centre XYZ|Full XYZ|
|---|---|---|---|
|C5_Tunnel10|truck|0, -0, 197|1204, 377, 388|
|C5_BlastEntrance|truck|0, -0, 197|504, 377, 388|
|C5_Bunker|truck|0, -0, 224|2554, 500, 442|
|C5_LoadingGantry|truck|0, -0, 211|551, 790, 409|
|C5_Gatehouse|truck|0, 309, 208|599, 442, 404|
|C5_IssuesOffice|queue|149, 73, 116|129, 711, 221|
|C5_IssuesOffice|staff|52, -353, 116|674, 123, 221|
|C5_StoreOpen|foot|45, -0, 110|442, 112, 214|

### Collision boxes

|Mesh|Group|Centre XYZ|Half XYZ|Height|Pitch / yaw °|
|---|---|---|---|---:|---|
|C5_Tunnel10|floor|0, -0, -160|500, 420, 160|320|0 / 0|
|C5_Tunnel10|abutment|0, 340, 112|500, 80, 432|864|0 / 0|
|C5_Tunnel10|abutment|0, -340, 112|500, 80, 432|864|0 / 0|
|C5_Tunnel10|cap|0, -0, 511|500, 420, 54.5|109|0 / 0|
|C5_BlastEntrance|floor|0, -0, -160|150, 770, 160|320|0 / 0|
|C5_BlastEntrance|abutment|0, 515, 112|150, 255, 432|864|0 / 0|
|C5_BlastEntrance|blast leaf|177, 487, 216|27, 216.5, 215.5|431|0 / 0|
|C5_BlastEntrance|abutment|0, -515, 112|150, 255, 432|864|0 / 0|
|C5_BlastEntrance|blast leaf|177, -487, 216|27, 216.5, 215.5|431|0 / 0|
|C5_BlastEntrance|cap|0, -0, 511|150, 770, 54.5|109|0 / 0|
|C5_BlastEntrance|cover|0, -0, 622|150, 610, 58.5|117|0 / 0|
|C5_Bunker|floor|0, -0, -160|1215, 1145, 160|320|0 / 0|
|C5_Bunker|revetment|0, 1101, 550|1215, 44.5, 870|1740|0 / 0|
|C5_Bunker|earth bank|0, 1320, 445|1206, 234, 764.5|1529|0 / 0|
|C5_Bunker|return|-1181, 702, 550|34, 406.5, 870|1740|0 / 0|
|C5_Bunker|return|1181, 702, 550|34, 406.5, 870|1740|0 / 0|
|C5_Bunker|head|-1181, -0, 960|34, 309.5, 470|940|0 / 0|
|C5_Bunker|pier|-1128, 1024, 556|21, 37, 876|1752|0 / 0|
|C5_Bunker|pier|-752, 1024, 556|21, 37, 876|1752|0 / 0|
|C5_Bunker|pier|-376, 1024, 556|21, 37, 876|1752|0 / 0|
|C5_Bunker|pier|0, 1024, 556|21, 37, 876|1752|0 / 0|
|C5_Bunker|pier|376, 1024, 556|21, 37, 876|1752|0 / 0|
|C5_Bunker|pier|752, 1024, 556|21, 37, 876|1752|0 / 0|
|C5_Bunker|pier|1128, 1024, 556|21, 37, 876|1752|0 / 0|
|C5_Bunker|revetment|0, -1101, 550|1215, 44.5, 870|1740|0 / 0|
|C5_Bunker|earth bank|0, -1320, 445|1206, 234, 764.5|1529|0 / 0|
|C5_Bunker|return|-1181, -702, 550|34, 406.5, 870|1740|0 / 0|
|C5_Bunker|return|1181, -702, 550|34, 406.5, 870|1740|0 / 0|
|C5_Bunker|head|1181, -0, 960|34, 309.5, 470|940|0 / 0|
|C5_Bunker|pier|-1128, -1024, 556|21, 37, 876|1752|0 / 0|
|C5_Bunker|pier|-752, -1024, 556|21, 37, 876|1752|0 / 0|
|C5_Bunker|pier|-376, -1024, 556|21, 37, 876|1752|0 / 0|
|C5_Bunker|pier|0, -1024, 556|21, 37, 876|1752|0 / 0|
|C5_Bunker|pier|376, -1024, 556|21, 37, 876|1752|0 / 0|
|C5_Bunker|pier|752, -1024, 556|21, 37, 876|1752|0 / 0|
|C5_Bunker|pier|1128, -1024, 556|21, 37, 876|1752|0 / 0|
|C5_Bunker|roof|0, -0, 1446|1215, 1155, 33.5|67|0 / 0|
|C5_Bunker|topsoil|0, -0, 1561|1214, 1094, 95|190|0 / 0|
|C5_Rack|pier|-279, 88, 397.5|9.5, 11.5, 717.5|1435|0 / 0|
|C5_Rack|pier|-279, -88, 397.5|9.5, 11.5, 717.5|1435|0 / 0|
|C5_Rack|pier|279, 88, 397.5|9.5, 11.5, 717.5|1435|0 / 0|
|C5_Rack|pier|279, -88, 397.5|9.5, 11.5, 717.5|1435|0 / 0|
|C5_Rack|shelf|0, -0, 54|285.5, 93, 6.5|13|0 / 0|
|C5_Rack|shelf|0, -0, 259|285.5, 93, 6.5|13|0 / 0|
|C5_Rack|shelf|0, -0, 464|285.5, 93, 6.5|13|0 / 0|
|C5_Rack|shelf|0, -0, 669|285.5, 93, 6.5|13|0 / 0|
|C5_Rack|shelf|0, -0, 874|285.5, 93, 6.5|13|0 / 0|
|C5_Rack|shelf|0, -0, 1079|285.5, 93, 6.5|13|0 / 0|
|C5_Rack|frame|0, -0, 552|293, 105.5, 559.5|1119|0 / 0|
|C5_LoadingGantry|pier|0, 515, -144.5|227.5, 43.5, 175.5|351|0 / 0|
|C5_LoadingGantry|support|0, 515, 457|205, 39, 429.5|859|0 / 0|
|C5_LoadingGantry|pier|0, -515, -144.5|227.5, 43.5, 175.5|351|0 / 0|
|C5_LoadingGantry|support|0, -515, 457|205, 39, 429.5|859|0 / 0|
|C5_LoadingGantry|bridge|0, -0, 849|83.5, 637, 13|26|0 / 0|
|C5_LoadingGantry|hoist|0, -0, 663|76.5, 107.5, 202.5|405|0 / 0|
|C5_GuardTower|pier|0, -0, 432.5|219, 208, 752.5|1505|0 / 0|
|C5_GuardTower|balcony|0, -0, 1187|330.5, 327, 23|46|0 / 0|
|C5_GuardTower|lantern base|0, -0, 1289|251.5, 239, 80.5|161|0 / 0|
|C5_GuardTower|roof|0, -0, 1577|312.5, 308, 22.5|45|0 / 0|
|C5_GuardTower|cab|0, -0, 1462|258.5, 248, 102.5|205|0 / 0|
|C5_Gatehouse|pier|0, -297, -93.5|215, 169, 226.5|453|0 / 0|
|C5_Gatehouse|eaves|0, -297, 331|235, 193, 19.5|39|0 / 0|
|C5_Gatehouse|booth|0, -297, 225|215.5, 170, 95|190|0 / 0|
|C5_Gatehouse|pier|0, -29, -83|45.5, 32, 237|474|0 / 0|
|C5_Gatehouse|arm|47, 8, 373|11, 45.5, 285.5|571|0 / 0|
|C5_Fence10|mesh|-250, -0, -17|250, 7, 303|606|0 / 0|
|C5_Fence10|mesh|250, -0, -17|250, 7, 303|606|0 / 0|
|C5_FenceCorner|mesh|-250, -0, -17|250, 7, 303|606|0 / 0|
|C5_FenceCorner|return|0, 250, -17|7, 250, 303|606|0 / 0|
|C5_ScoutWreck|body|0, -0, 113|234.5, 98.5, 59.5|119|0 / 0|
|C5_ScoutWreck|turret|-53, -0, 226|121.5, 83, 84|168|0 / 0|
|C5_ScoutWreck|wheels|0, -0, 47|208, 133.5, 48|96|0 / 0|
|C5_IssuesOffice|floor|0, -0, -160|371.5, 458.5, 160|320|0 / 0|
|C5_IssuesOffice|pier|-355, -0, 12|17, 457, 332|664|0 / 0|
|C5_IssuesOffice|pier|0, 444, 10.5|371.5, 14.5, 330.5|661|0 / 0|
|C5_IssuesOffice|pier|0, -444, 10.5|371.5, 14.5, 330.5|661|0 / 0|
|C5_IssuesOffice|roof|0, -0, 350|382, 466, 16.5|33|0 / 0|
|C5_IssuesOffice|counter|-102, 67, 59|45.5, 345, 59|118|0 / 0|
|C5_IssuesOffice|rail|55, 110, 53|4.5, 272, 53|106|0 / 0|
|C5_IssuesOffice|rail|238, 110, 53|4.5, 272, 53|106|0 / 0|
|C5_IssuesOffice|bench|-246, 310, 45|117.5, 40.5, 45|90|0 / 0|
|C5_WarheadTrolley|deck|0, -0, 54|147, 79.5, 10.5|21|0 / 0|
|C5_WarheadTrolley|running gear|0, -0, 65|138, 98, 65|130|0 / 0|
|C5_WarheadTrolley|tongue|212, -0, 34|66.5, 25, 25.5|51|0 / 0|
|C5_StoreClosed|floor|0, -0, -160|225, 220, 160|320|0 / 0|
|C5_StoreClosed|return|0, 210, -7.5|225, 10, 312.5|625|0 / 0|
|C5_StoreClosed|jamb|211, 150, -27.5|14, 60, 292.5|585|0 / 0|
|C5_StoreClosed|return|0, -210, -7.5|225, 10, 312.5|625|0 / 0|
|C5_StoreClosed|jamb|211, -150, -27.5|14, 60, 292.5|585|0 / 0|
|C5_StoreClosed|back|-214, -0, -7.5|11, 205, 312.5|625|0 / 0|
|C5_StoreClosed|header|211, -0, 280|14, 102.5, 25|50|0 / 0|
|C5_StoreClosed|roof|0, -0, 316|225, 220, 12|24|0 / 0|
|C5_StoreClosed|leaf|221, 43, 124|4.5, 43.5, 124|248|0 / 0|
|C5_StoreClosed|leaf|221, -43, 124|4.5, 43.5, 124|248|0 / 0|
|C5_StoreClosed|lockers|-96, 165, 96|87, 27, 96|192|0 / 0|
|C5_StoreClosed|bench|-40, -157, 45|117.5, 40.5, 45|90|0 / 0|
|C5_StoreOpen|floor|0, -0, -160|225, 220, 160|320|0 / 0|
|C5_StoreOpen|return|0, 210, -7.5|225, 10, 312.5|625|0 / 0|
|C5_StoreOpen|jamb|211, 150, -27.5|14, 60, 292.5|585|0 / 0|
|C5_StoreOpen|return|0, -210, -7.5|225, 10, 312.5|625|0 / 0|
|C5_StoreOpen|jamb|211, -150, -27.5|14, 60, 292.5|585|0 / 0|
|C5_StoreOpen|back|-214, -0, -7.5|11, 205, 312.5|625|0 / 0|
|C5_StoreOpen|header|211, -0, 280|14, 102.5, 25|50|0 / 0|
|C5_StoreOpen|roof|0, -0, 316|225, 220, 12|24|0 / 0|
|C5_StoreOpen|leaf|243, 136, 124|4.5, 43.5, 124|248|0 / 0|
|C5_StoreOpen|leaf|243, -136, 124|4.5, 43.5, 124|248|0 / 0|
|C5_StoreOpen|lockers|-96, 165, 96|87, 27, 96|192|0 / 0|
|C5_StoreOpen|bench|-40, -157, 45|117.5, 40.5, 45|90|0 / 0|
|C5_UpgradeCrate|case|0, -0, 36|50, 33.5, 36|72|0 / 0|

## C6 · The Dam · 16 modules

One M_C6_Trim atlas. Put Crest20 on Wall20 or Spillway at local (0,0,4000) and CrestCurve on WallCurve at the same height and yaw. Origin of the road mesh is its driving plane. UE +Y faces the valley. Each straight spans 2000 along X. WallCurve and CrestCurve turn left by 11.459156° around a 10000 cm centreline radius. To extend an arc along +X, compose translation (1986.693,−199.334,0) and yaw −11.459156° in the previous segment frame. The +X end connector is (998.334,−49.958,0), yaw −5.729578°. Put the midpoint of the following straight another 1000 along that tangent. The spillway is closed. The angled wall feet use stepped collision for terrain overlap.

TurbineHall bays repeat every 1600 along X. Place Turbine at (0,500,0) inside any bay and drive along UE Y −572. HallEnd sits at ±800 from the last bay centre, both with the SAME yaw as the hall so the asymmetric lane lines up. Use ControlRoom in a separate bay on the turbine side or next to the hall. Add StoreOpen or StoreClosed at (0,500,0) in an otherwise empty bay. Penstock10 and Gallery10 both repeat every 1000 along X. The gallery clearance is for walking. Switchyard and Transformer are independent electrical-yard modules.

[Concept](../Art/Concepts/Cities/C6_concept.png) · [Overview](../Art/Concepts/Cities/C6_built.png) · [Eye level](../Art/Concepts/Cities/C6_eye.png) · [Manifest](../Art/ExportCities/C6.json)

|Mesh|Triangles|Minimum XYZ|Maximum XYZ|Placement|
|---|---:|---|---|---|
|C6_Wall20|544|-1005.14, -491, -320|1000, 1764, 4000|20 m centreline. Straight along X. Crown at +4000. Downstream face UE +Y.|
|C6_Crest20|1440|-1002.5, -489, -42|1002.5, 489, 157.55|20 m centreline. Straight along X. Road at local zero.|
|C6_WallCurve|864|-1150.41, -538.505, -320|1148.78, 1762.22, 4000|20 m centreline. R = 100 m, turns to UE left. Crown at +4000. Downstream face UE +Y.|
|C6_CrestCurve|2240|-1047.36, -536.515, -42|1047.36, 489, 157.55|20 m centreline. R = 100 m, turns to UE left. Road at local zero.|
|C6_Spillway|4408|-1067.68, -491, -320|1067.68, 1747.1, 4938|20 m insert. Closed lift gate with two geared headworks, crest passes beneath.|
|C6_TurbineHall|2944|-804, -1430.59, -320|804, 1430.59, 1857.95|16 m pitch. Generation floor to UE +Y, uninterrupted service road to −Y.|
|C6_HallEnd|956|-30, -1381.7, -320|39.5, 1381.7, 1849.82|Glazed end screen for a terminal bay. X facing, opening to UE −Y.|
|C6_Turbine|15064 / 10330 / 8016|-477, -477, -320|478, 477, 904.5|Vertical generator with inspection catwalk, sight ports, fasteners and pipes.|
|C6_ControlRoom|2052|-811.402, -319, -320|471.5, 319, 629.5|Raised glazed station. Climb from −X to +300, then enter from the service balcony.|
|C6_Gallery10|432|-500, -131, -320|500, 131, 299|10 m inspection passage, 170 cm nominal width. Keep truck out.|
|C6_Penstock10|3796|-510.5, -321, -320|506, 321, 649|10 m pipe length. Pipe axis at +374. End flanges meet at ±500 X.|
|C6_Transformer|2260|-313, -239.5, -320|313, 239.5, 662|Oil tank with cooling stacks, conservator and three porcelain bushings.|
|C6_Switchyard|1992|-81, -591.681, -320|81, 591.681, 1149.5|9 m steel line portal. Suspended porcelain strings, no loose span.|
|C6_StoreClosed|2264|-225, -220, -320|260, 220, 328|Locked store. Swap the complete room at the same transform.|
|C6_StoreOpen|2156|-225, -220, -320|260, 220, 328|Forced leaf and broken lock. Walk in from +X.|
|C6_UpgradeCrate|1936|-55.767, -41.495, -1|55.767, 41.495, 104.879|Place on the floor in the open store at (−88,0,0). Lens uses the shared emission mask.|

### Tested clear volumes

|Mesh|Lane|Centre XYZ|Full XYZ|
|---|---|---|---|
|C6_Crest20|truck across chord|0, -0, 195|2000, 669, 381|
|C6_CrestCurve|truck across chord|0, -24, 195|2000, 669, 381|
|C6_Spillway|crest lane|0, -0, 4230|2000, 635, 372|
|C6_TurbineHall|truck|0, -572, 237|1600, 561, 461|
|C6_HallEnd|truck|0, -590, 220|211, 536, 430|
|C6_ControlRoom|foot|-21, -0, 411|569, 119, 214|
|C6_Gallery10|foot|0, -0, 114|1000, 120, 222|
|C6_Switchyard|truck|0, -0, 289|449, 657, 566|
|C6_StoreOpen|foot|45, -0, 110|442, 112, 214|

### Collision boxes

|Mesh|Group|Centre XYZ|Half XYZ|Height|Pitch / yaw °|
|---|---|---|---|---:|---|
|C6_Wall20|gravity wall|-750, 501, 375|251, 991, 695|1390|0 / 0|
|C6_Wall20|gravity wall|-750, 265, 1800|251, 756, 730|1460|0 / 0|
|C6_Wall20|gravity wall|-750, 91, 2910|251, 576, 380|760|0 / 0|
|C6_Wall20|gravity wall|-750, -0, 3645|251, 491, 355|710|0 / 0|
|C6_Wall20|buttress|-750, 1136, 1811|78.5, 587, 2111|4222|0 / 0|
|C6_Wall20|gravity wall|-250, 501, 375|251, 991, 695|1390|0 / 0|
|C6_Wall20|gravity wall|-250, 265, 1800|251, 756, 730|1460|0 / 0|
|C6_Wall20|gravity wall|-250, 91, 2910|251, 576, 380|760|0 / 0|
|C6_Wall20|gravity wall|-250, -0, 3645|251, 491, 355|710|0 / 0|
|C6_Wall20|gravity wall|250, 501, 375|251, 991, 695|1390|0 / 0|
|C6_Wall20|gravity wall|250, 265, 1800|251, 756, 730|1460|0 / 0|
|C6_Wall20|gravity wall|250, 91, 2910|251, 576, 380|760|0 / 0|
|C6_Wall20|gravity wall|250, -0, 3645|251, 491, 355|710|0 / 0|
|C6_Wall20|buttress|250, 1136, 1811|78.5, 587, 2111|4222|0 / 0|
|C6_Wall20|gravity wall|750, 501, 375|251, 991, 695|1390|0 / 0|
|C6_Wall20|gravity wall|750, 265, 1800|251, 756, 730|1460|0 / 0|
|C6_Wall20|gravity wall|750, 91, 2910|251, 576, 380|760|0 / 0|
|C6_Wall20|gravity wall|750, -0, 3645|251, 491, 355|710|0 / 0|
|C6_Crest20|road|-750, -0, -21|250.5, 489, 21|42|0 / 0|
|C6_Crest20|parapet|-750, 454, 51|265, 34, 52.5|105|0 / 0|
|C6_Crest20|parapet|-750, -454, 51|265, 34, 52.5|105|0 / 0|
|C6_Crest20|road|-250, -0, -21|250.5, 489, 21|42|0 / 0|
|C6_Crest20|parapet|-250, 454, 51|265, 34, 52.5|105|0 / 0|
|C6_Crest20|parapet|-250, -454, 51|265, 34, 52.5|105|0 / 0|
|C6_Crest20|road|250, -0, -21|250.5, 489, 21|42|0 / 0|
|C6_Crest20|parapet|250, 454, 51|265, 34, 52.5|105|0 / 0|
|C6_Crest20|parapet|250, -454, 51|265, 34, 52.5|105|0 / 0|
|C6_Crest20|road|750, -0, -21|250.5, 489, 21|42|0 / 0|
|C6_Crest20|parapet|750, 454, 51|265, 34, 52.5|105|0 / 0|
|C6_Crest20|parapet|750, -454, 51|265, 34, 52.5|105|0 / 0|
|C6_WallCurve|gravity wall|-917.665, 460.827, 375|132.263, 991, 695|1390|0 / 5.01338|
|C6_WallCurve|gravity wall|-897.042, 225.729, 1800|129.312, 756, 730|1460|0 / 5.01338|
|C6_WallCurve|gravity wall|-881.836, 52.395, 2910|127.138, 576, 380|760|0 / 5.01338|
|C6_WallCurve|gravity wall|-873.884, -38.257, 3645|126, 491, 355|710|0 / 5.01338|
|C6_WallCurve|buttress|-834.417, 1104.69, 1811|78.5, 587, 2111|4222|0 / 4.29718|
|C6_WallCurve|gravity wall|-655.885, 480.497, 375|132.263, 991, 695|1390|0 / 3.58099|
|C6_WallCurve|gravity wall|-641.145, 244.958, 1800|129.312, 756, 730|1460|0 / 3.58099|
|C6_WallCurve|gravity wall|-630.277, 71.297, 2910|127.138, 576, 380|760|0 / 3.58099|
|C6_WallCurve|gravity wall|-624.593, -19.525, 3645|126, 491, 355|710|0 / 3.58099|
|C6_WallCurve|gravity wall|-393.695, 493.617, 375|132.263, 991, 695|1390|0 / 2.14859|
|C6_WallCurve|gravity wall|-384.847, 257.783, 1800|129.312, 756, 730|1460|0 / 2.14859|
|C6_WallCurve|gravity wall|-378.324, 83.906, 2910|127.138, 576, 380|760|0 / 2.14859|
|C6_WallCurve|gravity wall|-374.912, -7.03, 3645|126, 491, 355|710|0 / 2.14859|
|C6_WallCurve|gravity wall|-131.259, 500.18, 375|132.263, 991, 695|1390|0 / 0.716197|
|C6_WallCurve|gravity wall|-128.309, 264.198, 1800|129.312, 756, 730|1460|0 / 0.716197|
|C6_WallCurve|gravity wall|-126.134, 90.212, 2910|127.138, 576, 380|760|0 / 0.716197|
|C6_WallCurve|gravity wall|-124.997, -0.781, 3645|126, 491, 355|710|0 / 0.716197|
|C6_WallCurve|gravity wall|131.259, 500.18, 375|132.263, 991, 695|1390|0 / -0.716197|
|C6_WallCurve|gravity wall|128.309, 264.198, 1800|129.312, 756, 730|1460|0 / -0.716197|
|C6_WallCurve|gravity wall|126.134, 90.212, 2910|127.138, 576, 380|760|0 / -0.716197|
|C6_WallCurve|gravity wall|124.997, -0.781, 3645|126, 491, 355|710|0 / -0.716197|
|C6_WallCurve|buttress|278.371, 1132.52, 1811|78.5, 587, 2111|4222|0 / -1.43239|
|C6_WallCurve|gravity wall|393.695, 493.617, 375|132.263, 991, 695|1390|0 / -2.14859|
|C6_WallCurve|gravity wall|384.847, 257.783, 1800|129.312, 756, 730|1460|0 / -2.14859|
|C6_WallCurve|gravity wall|378.324, 83.906, 2910|127.138, 576, 380|760|0 / -2.14859|
|C6_WallCurve|gravity wall|374.912, -7.03, 3645|126, 491, 355|710|0 / -2.14859|
|C6_WallCurve|gravity wall|655.885, 480.497, 375|132.263, 991, 695|1390|0 / -3.58099|
|C6_WallCurve|gravity wall|641.145, 244.958, 1800|129.312, 756, 730|1460|0 / -3.58099|
|C6_WallCurve|gravity wall|630.277, 71.297, 2910|127.138, 576, 380|760|0 / -3.58099|
|C6_WallCurve|gravity wall|624.593, -19.525, 3645|126, 491, 355|710|0 / -3.58099|
|C6_WallCurve|gravity wall|917.665, 460.827, 375|132.263, 991, 695|1390|0 / -5.01338|
|C6_WallCurve|gravity wall|897.042, 225.729, 1800|129.312, 756, 730|1460|0 / -5.01338|
|C6_WallCurve|gravity wall|881.836, 52.395, 2910|127.138, 576, 380|760|0 / -5.01338|
|C6_WallCurve|gravity wall|873.884, -38.257, 3645|126, 491, 355|710|0 / -5.01338|
|C6_CrestCurve|road|-873.884, -38.257, -21|125.5, 489, 21|42|0 / 5.01338|
|C6_CrestCurve|parapet|-913.558, 414.006, 51|132.5, 34, 52.5|105|0 / 5.01338|
|C6_CrestCurve|parapet|-834.21, -490.52, 51|132.5, 34, 52.5|105|0 / 5.01338|
|C6_CrestCurve|road|-624.593, -19.525, -21|125.5, 489, 21|42|0 / 3.58099|
|C6_CrestCurve|parapet|-652.95, 433.589, 51|132.5, 34, 52.5|105|0 / 3.58099|
|C6_CrestCurve|parapet|-596.237, -472.638, 51|132.5, 34, 52.5|105|0 / 3.58099|
|C6_CrestCurve|road|-374.912, -7.03, -21|125.5, 489, 21|42|0 / 2.14859|
|C6_CrestCurve|parapet|-391.933, 446.65, 51|132.5, 34, 52.5|105|0 / 2.14859|
|C6_CrestCurve|parapet|-357.891, -460.711, 51|132.5, 34, 52.5|105|0 / 2.14859|
|C6_CrestCurve|road|-124.997, -0.781, -21|125.5, 489, 21|42|0 / 0.716197|
|C6_CrestCurve|parapet|-130.672, 453.183, 51|132.5, 34, 52.5|105|0 / 0.716197|
|C6_CrestCurve|parapet|-119.322, -454.746, 51|132.5, 34, 52.5|105|0 / 0.716197|
|C6_CrestCurve|road|124.997, -0.781, -21|125.5, 489, 21|42|0 / -0.716197|
|C6_CrestCurve|parapet|130.672, 453.183, 51|132.5, 34, 52.5|105|0 / -0.716197|
|C6_CrestCurve|parapet|119.322, -454.746, 51|132.5, 34, 52.5|105|0 / -0.716197|
|C6_CrestCurve|road|374.912, -7.03, -21|125.5, 489, 21|42|0 / -2.14859|
|C6_CrestCurve|parapet|391.933, 446.65, 51|132.5, 34, 52.5|105|0 / -2.14859|
|C6_CrestCurve|parapet|357.891, -460.711, 51|132.5, 34, 52.5|105|0 / -2.14859|
|C6_CrestCurve|road|624.593, -19.525, -21|125.5, 489, 21|42|0 / -3.58099|
|C6_CrestCurve|parapet|652.95, 433.589, 51|132.5, 34, 52.5|105|0 / -3.58099|
|C6_CrestCurve|parapet|596.237, -472.638, 51|132.5, 34, 52.5|105|0 / -3.58099|
|C6_CrestCurve|road|873.884, -38.257, -21|125.5, 489, 21|42|0 / -5.01338|
|C6_CrestCurve|parapet|913.558, 414.006, 51|132.5, 34, 52.5|105|0 / -5.01338|
|C6_CrestCurve|parapet|834.21, -490.52, 51|132.5, 34, 52.5|105|0 / -5.01338|
|C6_Spillway|pier|-846, -0, 1840|154, 491, 2160|4320|0 / 0|
|C6_Spillway|apron|-846, 1078, 1692|154, 594, 1787.5|3575|0 / 0|
|C6_Spillway|hoist post|-846, 387, 4340|38.5, 36, 367.5|735|0 / 0|
|C6_Spillway|hoist post|-846, -387, 4340|38.5, 36, 367.5|735|0 / 0|
|C6_Spillway|header|-846, -0, 4694|83.5, 456, 48.5|97|0 / 0|
|C6_Spillway|pier|846, -0, 1840|154, 491, 2160|4320|0 / 0|
|C6_Spillway|apron|846, 1078, 1692|154, 594, 1787.5|3575|0 / 0|
|C6_Spillway|hoist post|846, 387, 4340|38.5, 36, 367.5|735|0 / 0|
|C6_Spillway|hoist post|846, -387, 4340|38.5, 36, 367.5|735|0 / 0|
|C6_Spillway|header|846, -0, 4694|83.5, 456, 48.5|97|0 / 0|
|C6_Spillway|sill|0, -0, 511|695, 477, 831|1662|0 / 0|
|C6_Spillway|gate|0, 144, 2628|695.5, 192, 1295|2590|0 / 0|
|C6_Spillway|road support|0, -0, 3961|699, 491, 39|78|0 / 0|
|C6_TurbineHall|floor|0, -0, -160|800, 1376, 160|320|0 / 0|
|C6_TurbineHall|dado|0, 1351, 40.5|800, 25, 360.5|721|0 / 0|
|C6_TurbineHall|glazing|0, 1351, 913|800, 19, 520|1040|0 / 0|
|C6_TurbineHall|pier|-763, 1291, 580.5|30.5, 32, 900.5|1801|0 / 0|
|C6_TurbineHall|pier|0, 1291, 580.5|30.5, 32, 900.5|1801|0 / 0|
|C6_TurbineHall|pier|763, 1291, 580.5|30.5, 32, 900.5|1801|0 / 0|
|C6_TurbineHall|rail|0, 1142, 1231|800, 39, 41.5|83|0 / 0|
|C6_TurbineHall|dado|0, -1351, 40.5|800, 25, 360.5|721|0 / 0|
|C6_TurbineHall|glazing|0, -1351, 913|800, 19, 520|1040|0 / 0|
|C6_TurbineHall|pier|-763, -1291, 580.5|30.5, 32, 900.5|1801|0 / 0|
|C6_TurbineHall|pier|0, -1291, 580.5|30.5, 32, 900.5|1801|0 / 0|
|C6_TurbineHall|pier|763, -1291, 580.5|30.5, 32, 900.5|1801|0 / 0|
|C6_TurbineHall|rail|0, -1142, 1231|800, 39, 41.5|83|0 / 0|
|C6_TurbineHall|bridge|0, -0, 1308|75, 1190.5, 54|108|0 / 0|
|C6_TurbineHall|roof|0, -0, 1613|800, 1410.5, 240.5|481|0 / 0|
|C6_TurbineHall|trolley|0, 341, 1090|85, 146.5, 146|292|0 / 0|
|C6_HallEnd|return|0, 538, 52.5|30, 838, 372.5|745|0 / 0|
|C6_HallEnd|glass|0, 538, 935|8.5, 838, 514.5|1029|0 / 0|
|C6_HallEnd|return|0, -1130, 52.5|30, 246, 372.5|745|0 / 0|
|C6_HallEnd|glass|0, -1130, 935|8.5, 246, 514.5|1029|0 / 0|
|C6_HallEnd|header|0, -592, 618|30, 296.5, 58|116|0 / 0|
|C6_HallEnd|upper lights|0, -592, 1060|8.5, 296.5, 391|782|0 / 0|
|C6_Turbine|pier|0, -0, -136|477, 477, 184|368|0 / 0|
|C6_Turbine|stator|0, -0, 464|386, 386, 441|882|0 / 0|
|C6_Turbine|gallery|0, -0, 250|472.5, 472.5, 209.5|419|0 / 0|
|C6_ControlRoom|pier|114, -0, -16|318.5, 277, 304|608|0 / 0|
|C6_ControlRoom|deck|42, -0, 292|398.5, 319, 8|16|0 / 0|
|C6_ControlRoom|roof|116, -0, 617|355.5, 284.5, 12.5|25|0 / 0|
|C6_ControlRoom|wall|122, 250, 357|317.5, 13, 58.5|117|0 / 0|
|C6_ControlRoom|glass|122, 250, 504|315, 7, 95|190|0 / 0|
|C6_ControlRoom|jamb|-190, 164, 148.5|13, 87, 468.5|937|0 / 0|
|C6_ControlRoom|wall|122, -250, 357|317.5, 13, 58.5|117|0 / 0|
|C6_ControlRoom|glass|122, -250, 504|315, 7, 95|190|0 / 0|
|C6_ControlRoom|jamb|-190, -164, 148.5|13, 87, 468.5|937|0 / 0|
|C6_ControlRoom|back|425, -0, 452|10.5, 252.5, 154|308|0 / 0|
|C6_ControlRoom|console|137, 164, 358|187.5, 51.5, 58.5|117|0 / 0|
|C6_ControlRoom|console|137, -164, 358|187.5, 51.5, 58.5|117|0 / 0|
|C6_ControlRoom|stairs|-578, -0, 143|271.666, 74.5, 7|14|33.5146 / 0|
|C6_Gallery10|floor|0, -0, -160|500, 131, 160|320|0 / 0|
|C6_Gallery10|wall|0, 108, -18|500, 23, 302|604|0 / 0|
|C6_Gallery10|wall|0, -108, -18|500, 23, 302|604|0 / 0|
|C6_Gallery10|roof|0, -0, 278|500, 131, 21|42|0 / 0|
|C6_Penstock10|pier|-261, -0, -52.5|73.5, 321, 267.5|535|0 / 0|
|C6_Penstock10|pier|261, -0, -52.5|73.5, 321, 267.5|535|0 / 0|
|C6_Penstock10|conduit|0, -0, 374|500, 264, 264|528|0 / 0|
|C6_Transformer|pier|0, -0, -131|313, 239.5, 189|378|0 / 0|
|C6_Transformer|tank|0, -0, 229|247, 144, 178|356|0 / 0|
|C6_Transformer|cooler|0, 179, 225|230.5, 43.5, 141.5|283|0 / 0|
|C6_Transformer|cooler|0, -179, 225|230.5, 43.5, 141.5|283|0 / 0|
|C6_Transformer|bushings|0, -0, 534|201.5, 141, 130.5|261|0 / 0|
|C6_Switchyard|pier|0, 423, -138|81, 76.5, 182|364|0 / 0|
|C6_Switchyard|post|0, 423, 545|63.5, 15.5, 517|1034|0 / 0|
|C6_Switchyard|pier|0, -423, -138|81, 76.5, 182|364|0 / 0|
|C6_Switchyard|post|0, -423, 545|63.5, 15.5, 517|1034|0 / 0|
|C6_Switchyard|truss|0, -0, 988|21, 591.5, 164.5|329|0 / 0|
|C6_StoreClosed|floor|0, -0, -160|225, 220, 160|320|0 / 0|
|C6_StoreClosed|return|0, 210, -7.5|225, 10, 312.5|625|0 / 0|
|C6_StoreClosed|jamb|211, 150, -27.5|14, 60, 292.5|585|0 / 0|
|C6_StoreClosed|return|0, -210, -7.5|225, 10, 312.5|625|0 / 0|
|C6_StoreClosed|jamb|211, -150, -27.5|14, 60, 292.5|585|0 / 0|
|C6_StoreClosed|back|-214, -0, -7.5|11, 205, 312.5|625|0 / 0|
|C6_StoreClosed|header|211, -0, 280|14, 102.5, 25|50|0 / 0|
|C6_StoreClosed|roof|0, -0, 316|225, 220, 12|24|0 / 0|
|C6_StoreClosed|leaf|221, 43, 124|4.5, 43.5, 124|248|0 / 0|
|C6_StoreClosed|leaf|221, -43, 124|4.5, 43.5, 124|248|0 / 0|
|C6_StoreClosed|lockers|-96, 165, 96|87, 27, 96|192|0 / 0|
|C6_StoreClosed|bench|-40, -157, 45|117.5, 40.5, 45|90|0 / 0|
|C6_StoreOpen|floor|0, -0, -160|225, 220, 160|320|0 / 0|
|C6_StoreOpen|return|0, 210, -7.5|225, 10, 312.5|625|0 / 0|
|C6_StoreOpen|jamb|211, 150, -27.5|14, 60, 292.5|585|0 / 0|
|C6_StoreOpen|return|0, -210, -7.5|225, 10, 312.5|625|0 / 0|
|C6_StoreOpen|jamb|211, -150, -27.5|14, 60, 292.5|585|0 / 0|
|C6_StoreOpen|back|-214, -0, -7.5|11, 205, 312.5|625|0 / 0|
|C6_StoreOpen|header|211, -0, 280|14, 102.5, 25|50|0 / 0|
|C6_StoreOpen|roof|0, -0, 316|225, 220, 12|24|0 / 0|
|C6_StoreOpen|leaf|243, 136, 124|4.5, 43.5, 124|248|0 / 0|
|C6_StoreOpen|leaf|243, -136, 124|4.5, 43.5, 124|248|0 / 0|
|C6_StoreOpen|lockers|-96, 165, 96|87, 27, 96|192|0 / 0|
|C6_StoreOpen|bench|-40, -157, 45|117.5, 40.5, 45|90|0 / 0|
|C6_UpgradeCrate|case|0, -0, 36|50, 33.5, 36|72|0 / 0|

## OP · Good Measure · 15 modules

Good Measure uses M_OP_Trim. Leave the access paths free and place the props independently. Each of the three homes has a real doorway, bed and storage. The container has a porch at grade. The coach has two beds and enters via three short steps to +62. The converted tank has one bed, with a stair starting near (344,693,0), climbing towards UE −Y to the +356 balcony. The stall counter faces +X. A person can stand on the other side. BellGate is for people and low vehicles. Use the approach at local UE Y +12, with a tested 276 × 267 cm clear section. A truck with a roof gun needs a separate route. ScrapFence repeats every 500 cm on X.

Windmill is the stationary frame and tail. Parent Vanes to it at (147,0,1070) with no relative rotation and rotate around local X. The rotor is the exception to the ground pivot rule. Its box is reserved swept space. Keep that space clear and disable collision on rotating blades. The material uses the same mask as the city upgrade lens for firelight and the mast beacon. The kennel is empty.

[Concept](../Art/Concepts/Cities/OP_concept.png) · [Overview](../Art/Concepts/Cities/OP_built.png) · [Eye level](../Art/Concepts/Cities/OP_eye.png) · [Manifest](../Art/ExportCities/OP.json)

|Mesh|Triangles|Minimum XYZ|Maximum XYZ|Placement|
|---|---:|---|---|---|
|OP_ContainerHome|3916|-251.5, -327, -320|269.502, 327, 313|One bed. Covered porch and two stools. Approach +X.|
|OP_TowerHome|5584 / 4646 / 2990|-312, -312, -320|467.021, 699.792, 800|Repurposed water drum. Side stair to a timber landing at +356, one bed.|
|OP_BusHome|4956|-144, -492, 0|240, 492, 354|Converted coach, paired beds and an open side door at +62.|
|OP_Stall|2660|-151, -210.5, -320|177, 210.5, 291|Awning and counter. Vendor stands on −X. Shoppers approach +X.|
|OP_SortingTable|3360|-54.062, -109.5, 0|54.062, 109.5, 174|Balance, divided brass trays, tin mug and lantern.|
|OP_Stove|672|-36.5, -48, -0.4|46.5, 48, 230|Cream oven with pot, hotplate and stacked fuel.|
|OP_Vegetables|2052|-91.5, -94.249, 0|128, 94.249, 120|Salvaged packing boxes, soil, runners and brass watering can.|
|OP_Laundry|2594|-251, -22.996, -320|251, 7.5, 239|Cotton, patched sheets and two pairs of socks on a sagging wire.|
|OP_RadioMast|1020|-140.5, -100.174, -320|140.5, 100.174, 1409|Lattice and amber lamp.|
|OP_BellGate|516|-161.5, -274, -320|37, 274, 320.5|Open gate. Bell and striker to UE −Y.|
|OP_ScrapFence|684|-250, -9, -320|250, 13.357, 178|5 m X pitch. Stitched corrugated offcuts and mismatched posts.|
|OP_Windmill|828|-441, -159, -320|159, 159, 1304|Static tower. Shaft socket local (147,0,1070), axis +X.|
|OP_Vanes|1464|-27, -252.017, -252.017|35, 252.017, 252.017|Rotor only. Origin is the shaft. Parent to Windmill (147,0,1070) and spin about +X.|
|OP_Kennel|348|-78.5, -63.61, 0|116, 63.61, 121.953|Empty dog house with a mended roof and water bowl.|
|OP_Signboard|196|-24.866, -125.5, -320|27.5, 125.5, 213.452|Good Measure. Settlement name faces +X.|

### Tested clear volumes

|Mesh|Lane|Centre XYZ|Full XYZ|
|---|---|---|---|
|OP_ContainerHome|front door|86, -0, 112|359, 121, 217|
|OP_TowerHome|upper doorway|193, -0, 469|348, 134, 213|
|OP_BusHome|side door|83, -0, 168|162, 131, 205|
|OP_Stall|vendor|-73, -0, 109|223, 261, 212|
|OP_BellGate|unarmed truck|0, 12, 135|545, 276, 267|

### Collision boxes

|Mesh|Group|Centre XYZ|Half XYZ|Height|Pitch / yaw °|
|---|---|---|---|---:|---|
|OP_ContainerHome|floor|0, -0, -160|245.5, 318, 160|320|0 / 0|
|OP_ContainerHome|rear|-230, -0, -12|14.5, 314, 308|616|0 / 0|
|OP_ContainerHome|end|-99, 307, -12|143.5, 9, 308|616|0 / 0|
|OP_ContainerHome|front|34, 201, -11|9.5, 110, 309|618|0 / 0|
|OP_ContainerHome|pier|219, 284, -27|6.5, 6.5, 293|586|0 / 0|
|OP_ContainerHome|porch rail|211, 193, 31|11.5, 83.5, 31.5|63|0 / 0|
|OP_ContainerHome|end|-99, -307, -12|143.5, 9, 308|616|0 / 0|
|OP_ContainerHome|front|34, -201, -11|9.5, 110, 309|618|0 / 0|
|OP_ContainerHome|pier|219, -284, -27|6.5, 6.5, 293|586|0 / 0|
|OP_ContainerHome|porch rail|211, -193, 31|11.5, 83.5, 31.5|63|0 / 0|
|OP_ContainerHome|roof|-94, -0, 303|157.5, 327, 10|20|0 / 0|
|OP_ContainerHome|awning|146, -0, 271|132.5, 320.5, 26.5|53|0 / 0|
|OP_ContainerHome|header|34, -0, 262|12, 100, 31|62|0 / 0|
|OP_ContainerHome|chair|123, 182, 51|28, 28, 51.5|103|0 / 0|
|OP_ContainerHome|chair|123, -182, 51|28, 28, 51.5|103|0 / 0|
|OP_ContainerHome|bed|-115, -167, 36|46.5, 98.5, 36.5|73|0 / 0|
|OP_ContainerHome|pantry|-191, 169, 81|19, 71, 82|164|0 / 0|
|OP_TowerHome|pier|216, -0, 19|22, 22, 339|678|0 / 0|
|OP_TowerHome|pier|152.735, -152.735, 19|22, 22, 339|678|0 / 0|
|OP_TowerHome|pier|0, -216, 19|22, 22, 339|678|0 / 0|
|OP_TowerHome|pier|-152.735, -152.735, 19|22, 22, 339|678|0 / 0|
|OP_TowerHome|pier|-216, -0, 19|22, 22, 339|678|0 / 0|
|OP_TowerHome|pier|-152.735, 152.735, 19|22, 22, 339|678|0 / 0|
|OP_TowerHome|pier|0, 216, 19|22, 22, 339|678|0 / 0|
|OP_TowerHome|pier|152.735, 152.735, 19|22, 22, 339|678|0 / 0|
|OP_TowerHome|base|0, -0, 174|265.5, 265.5, 182|364|0 / 0|
|OP_TowerHome|drum|232.827, -124.449, 514|9, 27.5, 163|326|0 / -28.125|
|OP_TowerHome|drum|204.075, -167.48, 514|9, 27.5, 163|326|0 / -39.375|
|OP_TowerHome|drum|167.48, -204.075, 514|9, 27.5, 163|326|0 / -50.625|
|OP_TowerHome|drum|124.449, -232.827, 514|9, 27.5, 163|326|0 / -61.875|
|OP_TowerHome|drum|76.635, -252.632, 514|9, 27.5, 163|326|0 / -73.125|
|OP_TowerHome|drum|25.876, -262.729, 514|9, 27.5, 163|326|0 / -84.375|
|OP_TowerHome|drum|-25.877, -262.729, 514|9, 27.5, 163|326|0 / -95.625|
|OP_TowerHome|drum|-76.635, -252.632, 514|9, 27.5, 163|326|0 / -106.875|
|OP_TowerHome|drum|-124.449, -232.827, 514|9, 27.5, 163|326|0 / -118.125|
|OP_TowerHome|drum|-167.48, -204.075, 514|9, 27.5, 163|326|0 / -129.375|
|OP_TowerHome|drum|-204.075, -167.48, 514|9, 27.5, 163|326|0 / -140.625|
|OP_TowerHome|drum|-232.827, -124.449, 514|9, 27.5, 163|326|0 / -151.875|
|OP_TowerHome|drum|-252.632, -76.635, 514|9, 27.5, 163|326|0 / -163.125|
|OP_TowerHome|drum|-262.729, -25.876, 514|9, 27.5, 163|326|0 / -174.375|
|OP_TowerHome|drum|-262.729, 25.876, 514|9, 27.5, 163|326|0 / -185.625|
|OP_TowerHome|drum|-252.632, 76.635, 514|9, 27.5, 163|326|0 / -196.875|
|OP_TowerHome|drum|-232.827, 124.449, 514|9, 27.5, 163|326|0 / -208.125|
|OP_TowerHome|drum|-204.075, 167.48, 514|9, 27.5, 163|326|0 / -219.375|
|OP_TowerHome|drum|-167.48, 204.075, 514|9, 27.5, 163|326|0 / -230.625|
|OP_TowerHome|drum|-124.449, 232.827, 514|9, 27.5, 163|326|0 / -241.875|
|OP_TowerHome|drum|-76.635, 252.632, 514|9, 27.5, 163|326|0 / -253.125|
|OP_TowerHome|drum|-25.877, 262.729, 514|9, 27.5, 163|326|0 / -264.375|
|OP_TowerHome|drum|25.876, 262.729, 514|9, 27.5, 163|326|0 / -275.625|
|OP_TowerHome|drum|76.635, 252.632, 514|9, 27.5, 163|326|0 / -286.875|
|OP_TowerHome|drum|124.449, 232.827, 514|9, 27.5, 163|326|0 / -298.125|
|OP_TowerHome|drum|167.48, 204.075, 514|9, 27.5, 163|326|0 / -309.375|
|OP_TowerHome|drum|204.075, 167.48, 514|9, 27.5, 163|326|0 / -320.625|
|OP_TowerHome|drum|232.827, 124.449, 514|9, 27.5, 163|326|0 / -331.875|
|OP_TowerHome|roof|0, -0, 704|299.5, 299.5, 100.5|201|0 / 0|
|OP_TowerHome|porch|349, -0, 345|101.5, 147, 11|22|0 / 0|
|OP_TowerHome|pier|425, 123, 160|9, 9, 480|960|0 / 0|
|OP_TowerHome|pier|425, -123, 160|9, 9, 480|960|0 / 0|
|OP_TowerHome|eaves|339, -0, 627|128, 159.5, 21.5|43|0 / 0|
|OP_TowerHome|stairs|344, 418, 171|327.581, 63.5, 7|14|32.9139 / -90|
|OP_TowerHome|bed|-125, -0, 392|46.5, 98.5, 36.5|73|0 / 0|
|OP_TowerHome|pantry|-33, -157, 437|19, 71, 82|164|0 / 0|
|OP_BusHome|floor|0, -0, 31|125, 474.5, 31|62|0 / 0|
|OP_BusHome|end|0, 461, 107|127, 11.5, 74.5|149|0 / 0|
|OP_BusHome|end glass|0, 462, 227|119.5, 8.5, 59|118|0 / 0|
|OP_BusHome|belt|-118, 227, 115|8, 230, 57.5|115|0 / 0|
|OP_BusHome|glazing|-121, 227, 229|8, 230, 61|122|0 / 0|
|OP_BusHome|belt|118, 268, 115|8, 192.5, 57.5|115|0 / 0|
|OP_BusHome|glazing|121, 268, 229|8, 192.5, 61|122|0 / 0|
|OP_BusHome|bed|-48, 248, 98|46.5, 98.5, 36.5|73|0 / 0|
|OP_BusHome|end|0, -461, 107|127, 11.5, 74.5|149|0 / 0|
|OP_BusHome|end glass|0, -462, 227|119.5, 8.5, 59|118|0 / 0|
|OP_BusHome|belt|-118, -227, 115|8, 230, 57.5|115|0 / 0|
|OP_BusHome|glazing|-121, -227, 229|8, 230, 61|122|0 / 0|
|OP_BusHome|belt|118, -268, 115|8, 192.5, 57.5|115|0 / 0|
|OP_BusHome|glazing|121, -268, 229|8, 192.5, 61|122|0 / 0|
|OP_BusHome|bed|-48, -248, 98|46.5, 98.5, 36.5|73|0 / 0|
|OP_BusHome|roof|0, -0, 293|133, 492, 15.5|31|0 / 0|
|OP_BusHome|step|138, -0, 48|20.5, 75.5, 7.5|15|0 / 0|
|OP_BusHome|step|177, -0, 29|20.5, 75.5, 7.5|15|0 / 0|
|OP_BusHome|step|216, -0, 10|20.5, 75.5, 7.5|15|0 / 0|
|OP_BusHome|pantry|-81, -0, 143|19, 71, 82|164|0 / 0|
|OP_Stall|pier|-112, 176, -28.5|5.5, 5.5, 291.5|583|0 / 0|
|OP_Stall|pier|112, 176, -28.5|5.5, 5.5, 291.5|583|0 / 0|
|OP_Stall|pier|-112, -176, -28.5|5.5, 5.5, 291.5|583|0 / 0|
|OP_Stall|pier|112, -176, -28.5|5.5, 5.5, 291.5|583|0 / 0|
|OP_Stall|cloth roof|0, -0, 262|167.5, 210.5, 29.5|59|0 / 0|
|OP_Stall|counter|93, -0, 51|40.5, 169, 51|102|0 / 0|
|OP_SortingTable|assembly|0, -0, 87|54.062, 109.5, 87|174|0 / 0|
|OP_Stove|assembly|5, -0, 114.8|41.5, 48, 115.2|230.4|0 / 0|
|OP_Vegetables|assembly|18.25, -0, 60|109.75, 94.249, 60|120|0 / 0|
|OP_Laundry|pier|-236, -0, -40.5|5.5, 6, 279.5|559|0 / 0|
|OP_Laundry|pier|236, -0, -40.5|5.5, 6, 279.5|559|0 / 0|
|OP_Laundry|linen|-189, -8, 160.5|34.5, 13.5, 65|130|0 / 0|
|OP_Laundry|linen|-98, -8, 134.5|44, 13.5, 91|182|0 / 0|
|OP_Laundry|linen|-14, -8, 166.5|28, 13.5, 59|118|0 / 0|
|OP_Laundry|linen|47, -8, 172.5|16.5, 13.5, 53|106|0 / 0|
|OP_Laundry|linen|87, -8, 172.5|14.5, 13.5, 53|106|0 / 0|
|OP_Laundry|linen|166, -8, 138|48, 13.5, 87.5|175|0 / 0|
|OP_RadioMast|pier|92, -0, -137|20.5, 20.5, 183|366|0 / 0|
|OP_RadioMast|pier|-46, -79.674, -137|20.5, 20.5, 183|366|0 / 0|
|OP_RadioMast|pier|-46, 79.674, -137|20.5, 20.5, 183|366|0 / 0|
|OP_RadioMast|mast|0, -0, 728|79.5, 78.5, 686|1372|0 / 0|
|OP_BellGate|pier|0, 238, -1|11.5, 12, 319|638|0 / 0|
|OP_BellGate|leaf|-77, 239, 78|86, 9.5, 78|156|0 / 0|
|OP_BellGate|pier|0, -238, -1|11.5, 12, 319|638|0 / 0|
|OP_BellGate|leaf|-77, -239, 78|86, 9.5, 78|156|0 / 0|
|OP_BellGate|beam|0, -0, 308|15.5, 274, 12.5|25|0 / 0|
|OP_BellGate|bell|0, -172, 210|39, 40.5, 66.5|133|0 / 0|
|OP_ScrapFence|pier|-239, -0, -71|7, 9, 249|498|0 / 0|
|OP_ScrapFence|pier|0, -0, -71|7, 9, 249|498|0 / 0|
|OP_ScrapFence|pier|239, -0, -71|7, 9, 249|498|0 / 0|
|OP_ScrapFence|sheet|0, -0, 78|250, 12, 79|158|0 / 0|
|OP_Windmill|pier|-138, 138, -138.5|21, 21, 181.5|363|0 / 0|
|OP_Windmill|pier|-138, -138, -138.5|21, 21, 181.5|363|0 / 0|
|OP_Windmill|pair|-87, -0, 534|58.5, 146, 525.5|1051|0 / 0|
|OP_Windmill|pier|138, 138, -138.5|21, 21, 181.5|363|0 / 0|
|OP_Windmill|pier|138, -138, -138.5|21, 21, 181.5|363|0 / 0|
|OP_Windmill|pair|87, -0, 534|58.5, 146, 525.5|1051|0 / 0|
|OP_Windmill|tail|-247, -0, 1172|193, 12, 119|238|0 / 0|
|OP_Windmill|head|18, -0, 1070|133.5, 46.5, 46|92|0 / 0|
|OP_Vanes|sweep|0, -0, 0|36, 255, 255|510|0 / 0|
|OP_Kennel|assembly|18.75, -0, 60.977|97.25, 63.61, 60.977|121.953|0 / 0|
|OP_Signboard|pier|0, 109, -58|6.5, 7, 262|524|0 / 0|
|OP_Signboard|pier|0, -109, -58|6.5, 7, 262|524|0 / 0|
|OP_Signboard|board|8, -0, 158|7.5, 122, 43.5|87|0 / 0|
