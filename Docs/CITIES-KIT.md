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
