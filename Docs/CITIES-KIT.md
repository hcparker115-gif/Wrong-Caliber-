# Industry · Demo 20

These are instanced static mesh kits for the 4–6 km belt. All measurements are local Unreal centimetres, X forward, Y right, Z up. Each origin is at grade on the module centreline. A projecting spout, switch branch, folded door or crane boom can make the visual bounds asymmetric. Use the snap pitch instead of the mesh extent. Place the origin at the intended walking surface. Excavate the marked lanes and interiors in the loose rounds field, or lift a whole connected run to the same local surface. Fixed ground structures have buried feet or a slab to −320. Loose freight, rolling stock, appliances and props sit on their contact plane. Do not subtract foundation depth when spawning.

## Import

Each folder in Art/ExportCities contains SM_Cn_Name.fbx. Import the two suffixed files as LOD1 and LOD2 on the same mesh when present. Counts run near to far. Do not combine meshes or auto-hull a through route. Use the matching Cn.json for placement, collision and clearance. Each entry has bounds as [minimum, maximum], tris, limit, note, boxes and routes. Centres already use Unreal handedness. Apply local pitch (positive raises +X) and yaw before the instance transform. Half sizes are local half extents. Height is the full local Z dimension before rotation. Route sizes are full dimensions. Box groups deliberately enclose small attached hardware and decorative trim together. No collision meshes are baked into FBX.

Assign M_Cn_Trim to slot zero across all LODs. One 4096² set per city lives in Cn_Trim. Use UV0, BaseColor sRGB, Roughness and Metallic linear red, Normal tangent space with green flipped at Unreal import, Emissive linear red as a mask multiplied by warm light. Lamps and the crate beacon share the mask. Glass is opaque and dirty. The trim UVs intentionally overlap. Use dynamic lighting or generate a separate lightmap channel. No texture duplication per instance is needed.

StoreClosed and StoreOpen are complete rooms. Swap in place and keep +X accessible. Spawn UpgradeCrate at room-local (−88,0,0) and enable the lens even if surrounding lights are off. The walking probe assumes an empty room. Keep incoming routes unobstructed by random dressing. The vehicle reference is 520 × 230 × 340 with gun. Allow turning room outside portals. Bounds and clearance probes are local and do not simulate steering, suspension or moving ammunition.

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
