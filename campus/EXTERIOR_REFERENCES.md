# Reconstructing BNBU from the street

## Open the model

Extract `BNBU.zip` and open `BNBU/index.html` in a WebGL 2 browser. The model, thumbnails, five photo comparisons and both languages run offline. Only the external sources and university tour require a connection. The name at the bottom opens 89 views. Choose **360°** to look around from a fixed point and zoom with the wheel, two fingers or the zoom buttons. Search a building code and select **Walk here** to start on its approach.

| Where to look | What the reconstruction shows | What remains estimated |
| --- | --- | --- |
| **T7-404 classroom door** and **T7-403 classroom door** | [Teaching Buildings](https://www.bnbu.edu.cn/en/info/1058/11128.htm) 12/18 shows yellow pairs with narrow panes, blue signs on the left, an orange panel, fire cabinet and a glass rail with round bolts. The [September 2025 room list](https://ar.bnbu.edu.cn/Classroom%20Lab%20Seating%20Capacity%20Furniture%20and%20IT%20Equipment_20250901.pdf#page=4) identifies both classrooms in rows 97–98. | The room numbers and their order are visible. The gallery position, distances, opening angles and repeated pattern in other blocks are approximate. |
| **V15 and V16 · balconies** and **V16 and the Arts Hill path** | Staggered white and ochre frames above open bays, a planted retaining wall, pale teaching-side approach and the wooded path to the Arts Hill forecourt. The old black road and the isolated concrete wedge are removed. | The last bend follows mapped way 664082919. Trees hide its edge. Paths meet at the forecourt in the model. The exact kerb and grade are unknown. |
| **V18 and the side steps** and **Excellence Road by V22** | Compare [Campus View](https://www.bnbu.edu.cn/en/info/1058/11124.htm) 21/36 with [Living Area](https://www.bnbu.edu.cn/en/info/1058/11129.htm) 19/28 and 17/28. The V22 camera faces the teaching-side sign on the right. | The V18 identification uses local orientation. The hidden V19 frontage, rise and stair dimensions cannot be read from these views. |
| **Flowering trees opposite the LRC** | Look across the water from the island. Pink blooms, supported saplings, a low timber planter and a narrow flowering border frame the library glass. | The reference resolves the growth form. Seasonal bloom, individual branch positions and the species remain estimates. |
| **Crossing from the clock lawn** and **Clock bridge and planted walk** | A gently curved span with matching rails meets a more pronounced bend on the planted deck. Check Campus View 30/36 and the overhead tour. | Trees obscure parts of the edge. Curvature and supports interpolate between visible sections. |
| **Clipped shrubs between V25 and T29** | Living Area 4/28 shows small round shrubs and sparse young trees along the curve on the planted roof. The saved view looks across this lawn. | The shape and spacing are estimated. The photograph does not locate individual shop doors under the garden. |
| **Waterside teaching court**, **Below the T5 terrace** and **T4 to T5 gallery** | Follow both levels beside the library. Angular terrace returns, pale individual tiles, four staggered beds, stairs and a lower passage follow the overhead and oblique tour views. T4 faces the island beside the curved dining terraces. Follow T5 through T8 towards the labs. | Gallery levels and façade depths are model-relative. Open pedestrian connections in this model do not establish real public access. |
| **Round terrace to University Hall**, **Steps to the roof garden** and **LRC lower terrace** | The performance-side circle joins the upper square. The library has separate flights and a lower timber landing against folded glazing. | The deck profile and stair rises are approximate. The landing is distinct from the upper path. |
| **7-Eleven on the lake** and **South gate** | Check the curved shop glass and projecting sign against Living Area 15/28 and the gate approach against 22/28. | Photographs show a particular date, with no assurance of current shop tenancy or signs. |
| **Xinmengyuan · V26 1F** and **Zhuolehui dining · 2F** | The [student guide](https://ido.bnbu.edu.cn/virtual_attach_file.vsb?afc=0LNLaYLz7sM4W2oP77DU4WkUmvZo7LYinlL8U8n7Um7DUz90gihFp2hmCIa0oSy4UYybUSy4U4GZolLYo7Q7UNMkL7UDL462MRlDUlU4oRQFMmT7MmARMRfFLzQkLNMkgjfNQmOeqIn0LShXptQ0g47aLzG0LzG8oSbw6248c&e=.pdf&nid=1049&oid=1790395443&tid=1010#page=19) places dining on V26's first floor and the activity centre's second floor. Living Area 4/28 shows the garden side of the complex. | The guide establishes floors historically. The exact V26 door, shop fronts, counters and seating remain illustrative. Map pins alone cannot resolve them. |

The numbered galleries open at image 1. Select the frame number in the gallery. Building names in the table combine the published campus guide with local orientation. Some photos lack printed labels.

### Walk to a classroom

Search **T7-404** or **T7-403**, or select either door from T7’s building card. Both start on foot at the upper gallery. Turn along the orange wall to reach the other door. The walk continues to the T8 link. In portrait mode, the camera starts farther along the gallery so the room sign stays visible.

The generator makes 122 double doorways in 61 pairs of recesses across T4–T7. This is a count of model objects. It does not count real classrooms. Only the two signs visible in the photo carry numbers. Each door leaf has separate rails, glass, handle and hinges. Behind the two partly open doors the model stops at a shallow recess. Room interiors and access are outside the reconstruction. The 244 narrow lights in doors are excluded from the window experiment.

Links ending in `#view=door404`, `#view=door403`, `#view=islandpalms` or `#view=orangebed` open saved views directly. Replace the value with any key in `campus.json` under `cameras`. A link can choose a camera. Field notes and experiments stay on the device.

## Window lab

Select the flask to begin. The ordinary campus view loads without starting ray tests or drawing a bird. Only the selected glass section receives the experimental reflection. Exit or press Escape to restore your previous view. Building cards for the study sites also have a shortcut.

**A first comparison.** Leave V16 on its opening pane. Press **Keep as A**, then **Find a glint**. This deliberately places the start where a reflection of the sun can reach it. Compare the reflection map and the glint indicator. Change **Turn** and try **Run flight**. The path can now miss that pane and meet another surface. A clear line to a shiny surface does not predict a bird's decision.

| Study area | Selectable model sections | What shapes the reflections |
| --- | ---: | --- |
| V16 by Arts Hill | 652 | Lawn side and woodland end. The lawn has scattered young trees with a planted edge and denser woods beyond. |
| Learning Resource Centre | 1,778 | Lake, court, stair and roof garden sides. Water, parallel planted beds in the teaching court and low planting along the terraces present different sight lines. |
| T29 to T8 | 647 | Glass between the bridge posts, platform edge, T8 and T29 windows and glass below the platform. A group of trees by the clock gives way to the more open roof garden. |

The lab offers 3,077 **model sections** across eleven groups. Of 3,331 candidates, 254 could not be reached from the front, for example because another pane or a wall covered them. Each section gets up to 25 short tests from 75 cm in front. One clear return is enough to keep it. This filter ignores plants. The full model, including the excluded surfaces and plants, still blocks rays during a trial. The section IDs belong to this asset. A section can represent part of a window, a curtain wall or a glass railing.

### Read the planting

The green leaf button loads a pane and viewing angle for each area. Choose **See the lawn and hedge in the glass** at V16, **See pink flowers in the glass** at the library or **See shrubs in the bridge glass** at T29 – T8. This switches to the bird's view, isolates the reflection and displays plant types. It aims at the centre and keeps your date, time, speed, dot settings and any saved A comparison. Use **Halfway** and **90% along** to see how the plants move across the glass as you approach. The examples are selected to illustrate these plants. They are unsuitable for estimating typical campus conditions.

| Place | Evidence for the layout | What to check in the model |
| --- | --- | --- |
| V16 and Arts Hill | The [UIC tour](https://www.4dmodel.com/UICcode/code/#/list) shows a broad open lawn, scattered young trees, a narrow pale path and woodland behind V16. | Look across the lawn towards Arts Hill. The centre is patchier than the planted edges. Thicker blue-green crowns sit beyond the narrow route. |
| LRC and the teaching court | In the overhead tour, four parallel beds of different lengths sit below the angled terrace. [Campus View](https://www.bnbu.edu.cn/en/info/1058/11124.htm) also shows a pink-flowering tree looking towards the library. | Compare the lower court with **Flowering trees opposite the LRC**. See where the windows face closely spaced crowns, short shrubs, flowers or open water. |
| Clock bridge and T29 – T8 | Campus View 30/36 and the tour show green crowns reaching up beside the crossing. [Living Area](https://www.bnbu.edu.cn/en/info/1058/11129.htm) 4/28 shows the more open planted roof. | Trees rise from the banks beside the bridge. Follow the glass rail to the garden, where the path bends more sharply. This crossing is separate from T4's dining terraces. |
| Island from the Gallery | Campus View 31/36 shows an open timber landing, low stone edging, narrow shrubs and a mix of young and leaning palms. Aerial and oblique views in the tour show two widened platforms and a gently bent span. | **Island palms from the Gallery** looks toward T4. Follow **Island boardwalk** across the arch. The plan bend, rise, planting positions and water colour are estimates. The Gallery crossing and clock bridge are separate structures. |
| Alumni Hub | Campus View 15/36 looks past upright orange flowers and broad, pointed leaves toward the curved wall and the number 6. | **Orange flowers at Alumni Hub** shows layered leaves and a few taller flower spikes. The flower bed has 48 model shoots, eight in bloom. These counts reproduce the visible density. |
| Other streets and gardens | Campus View 21/36 and Living Area 3, 17 and 19 show planted verges, supported trunks, clipped shrubs and contrasting beds. | Compare narrow street trees with the spreading shade trees, lower clipped hedges, tufts and palm fronds. |

The spined trunk, pink flowers and groups of narrow leaflets suggest a [silk-floss tree form](https://landscapeplants.oregonstate.edu/plants/ceiba-speciosa). Elsewhere, paired leaf lobes and pink blooms suggest a [Bauhinia form](https://plants.ces.ncsu.edu/plants/bauhinia-x-blakeana/common-name/purple-orchid-tree/). These are visual guides. BNBU documents [a diverse ecological garden behind T4](https://www.bnbu.edu.cn/info/1076/117639.htm). That account cannot identify plants next to an individual pane. The exact species, number, placement, height and density of individual plants still need field checks. The sun changes with the date. Foliage and flowering stay fixed.

The island palms use [feather-like fronds](https://gardeningsolutions.ifas.ufl.edu/plants/trees-and-shrubs/palms-and-cycads/palm-leaf-structure/). Each trunk tapers toward 22 arching fronds. Older fronds hang lower, and two ranks of folded leaflets follow the curve of each central stalk. The Alumni Hub planting uses a [canna-like form](https://plants.ces.ncsu.edu/plants/canna-indica/common-name/canna/) with folded blades, pale raised ribs and separate flower spikes. These shapes are visual approximations.

The model records 4,707 individual trees, plus distant woodland. The generator grows branches towards unoccupied points inside each crown, following the principle in [Runions, Lane and Prusinkiewicz](https://diglib.eg.org/items/b5d756ee-0ab3-436e-a5cb-617d50df78fb). A fixed seed repeats the same scene. Lower branches thicken as they support more tips. The generator selects well-spaced branch ends and grows short shoots from those points. It places folded leaves at successive angles along each shoot, a simplified use of [spiral leaf arrangement](https://www.algorithmicbotany.org/papers/phyllo.pnas2006.html). The three study areas have more detailed branching. Along the clock bridge and the wooded walk at V16, the generator limits the spread of both leaves and branches to keep the paved routes clear. Elsewhere, trees share smaller branch structures with variations in orientation, size and colour. Planting follows soil outlines and the local surface level, including beds on roofs. A lighter view of distant plants helps the browser draw the scene. The lab always tests the full exported shapes and the gaps in the leaf textures.

### What the numbers mean

* **Sunlight** uses [NOAA's approximate solar equations](https://gml.noaa.gov/grad/solcalc/solareqns.PDF), Zhuhai time (UTC+8) and a grid correction for UTM 49N. The daily strip checks the centre of the selected pane every five minutes. The direct-sun reading uses the [unpolarized Fresnel equations](https://www.pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission) for a single uncoated air-to-glass boundary with indices 1 and 1.52. The fraction relative to direct normal light also includes the angle of incidence and modelled shadow. Cloud, dirt, coatings and multiple panes are unknown.
* **Glint** checks the centre and eight points around a solar disc with a 0.266° radius. A ray must reflect inside the selected rectangle, with both paths clear. An edge may be lit while the centre is shaded. The search samples positions and times. A missed glint cannot rule out all reflections.
* **Find a glint** searches for a suitable time and position. To keep the start fixed, use the time next to **Glint from this start**. The check runs every five minutes from 05:00 through 20:00 local time. **Find clear start** looks for a new line of sight if a building, the ground or another surface blocks the approach.
* **Reflection along the path** tests the same 14 × 20 grid from the start, halfway and 90% of the way to the first hit or end of the path. Each cell needs a clear view of the pane. A second ray then finds the first object reflected in that spot within 180 m. **Open** means this ray reached its limit. **Isolate reflection** hides the room and tint in the preview. The calculations still use bare glass.
* **Show plant types** splits the plant samples into tree leaves, shrubs and herbs, flowers, grass and ground cover, and stems or stakes. Planted roofs count as ground cover. Grey cells show other surfaces, open rays or blocked views. Every percentage uses all 280 samples, so the five plant counts add up to the original plant count before rounding. These are shares of the modelled window surface. They cannot establish bird vision or collision probability.
* **Flight** treats the start as a point. Zero turn aims at the pane centre. The point flies at constant speed to the first model intersection, up to 2 m past the target plane or 8 m beyond the starting distance, whichever comes first. Speed changes the time only. The 25 headings test turns from −24° to +24° at 2° intervals. They are equally spaced examples with no observed distribution, body size, avoidance or injury model.
* **Exterior dots** previews 6 mm dots on a 50 mm grid. Use **Close up** to inspect them. Calculations continue to use bare glass. See [American Bird Conservancy guidance](https://abcbirds.org/strategies/solutions-for-homes/) for the general principle of marking exterior surfaces. The viewer cannot establish how well a treatment works here.

**Save trial** exports one or two simulated conditions in `bnbu-window-simulation/2` JSON. The file includes the model hash, glass geometry, flight, solar angles, sampled glint times, the three reflection grids with plant types and the heading results. **Open trial** accepts matching geometry and recomputes the results from the input settings. A trial file cannot be imported into **Field notes**. If the model changes, the notes panel offers a separate export for older records. Keep the matching release for replay and check actual panes on site before recording a field ID.

## Coordinates and coverage

The model covers 61 sites, including all 41 earlier lookup IDs. Its catalogue distinguishes 48 mapped sites, two inferred sites, nine under development and two design concepts. The northern proposals should be read with their status labels.

The model uses local metres east, north and up relative to the v89 origin (UTM zone 49N, E 758940, N 2474080). Y is up in the exported glTF. Its world axes run east, up, south. The same reference frame locates field pins. A height of zero marks the modelled campus base. It is not an elevation above sea level.

## Which evidence decides a detail?

The [campus guide](https://www.bnbu.edu.cn/campus_life/Campus_Map.htm) supplies current building identities and relative locations. Its [illustration](https://www.bnbu.edu.cn/images/20261027ditu.jpg) has a date in the filename. For example, it labels V15 as Ming Xin, while a [2017 naming proposal](https://www.bnbu.edu.cn/info/1077/5364.htm) describes the four houses in another order. The scene follows the newer guide. D2 and D4 retain their building numbers.

The v89 plan gives exterior footprints, subdivided wings and the original coordinates. The separate OpenStreetMap extract (`outdoor_osm.json` in the release) adds paths, individual landmark positions, public amenities, building extensions and construction. This database contains information from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The extract records the retrieval date, bounding box and source edit dates. A shop's edit date does not confirm that it is still open. The source script `campus/reconstruction/osm_extract.py` strips account metadata and projects coordinates into the scene frame.

Photographs and the [campus panorama](https://www.4dmodel.com/UICcode/code/#/list) help resolve which surfaces face the camera, the shape of a roofline and the difference between an open deck and an enclosed floor. Camera matches are visual, with no calibrated intrinsics, survey control or exact capture time for most views. The five Wikimedia Commons thumbnails are included unchanged with attribution and license links in `credits.html`. The university photographs and tour are external references. No reference photograph is used as a building texture.

## Repeatable comparisons

Compare the external view with the corresponding camera or nearby orbit. A view name describes a starting position. It is possible to rotate to inspect the reverse side.

| Area | Independent checks applied to the model | Still uncertain |
| --- | --- | --- |
| Lake and library | [Library entrance](https://www.bnbu.edu.cn/en/info/1058/11125.htm), [across the lake](https://commons.wikimedia.org/wiki/File:UIC_1st_phrase_campus,_LRC_%26_T4,_2023.jpg) and the elevated tour show two lower levels, a projecting glazed reading room, irregular white braces, dark service wall, stair and stepped green roof. | Heights, exact bracing angles, signage sizes, mullion counts and the junction between the lower terrace and dock. |
| T1 to T3 | [T1 entrance](https://fbm.bnbu.edu.cn/en/about_us/contact_us.htm) and [teaching gallery](https://www.bnbu.edu.cn/en/info/1058/11128.htm) show tiled strips, white soffits, projected bays and solar arrays. | Individual openings, stair widths and precise connection levels. |
| T4 to T8 | [Island view of T4](https://commons.wikimedia.org/wiki/File:UIC_1st_phrase_campus,_T4_building,_2023.jpg) and the tour establish the end tower, broken white window headers, open corridors and colored gallery walls. | Gallery depth, door positions, supporting piers and seat rows. A continuous deck does not imply public access. |
| Arts Hill, island and gallery | [CC lake side](https://www.bnbu.edu.cn/en/info/1058/11127.htm) and [gallery elevation](https://commons.wikimedia.org/wiki/File:UIC_1st_phrase_campus,_CC_block,_2023.jpg) show pale fins, blue glass, timber boardwalk and tiered waterfront. The guide resolves the two small arts wings. | Canopy locations, water level, ground grade and exact shoreline vegetation. |
| South gate | [Campus photographs](https://www.bnbu.edu.cn/en/info/1058/11124.htm) show the white name stone, flagpoles, gold sculpture, open stage and rooftop sport courts. The first three have mapped anchors. | Letter shapes, sculpture contours, seasonal flowers and internal roof equipment. |
| Bo Ya Town | [Residence gallery](https://admission.bnbu.edu.cn/info/1734/1470.htm) shows staggered surrounds, dark screens and projecting window frames. | All balcony positions are estimated. The four-faced clock's appearance is documented, its garden position and displayed time are illustrative. |
| Residence ring | [Phase II photographs](https://www.bnbu.edu.cn/info/1075/108089.htm) and [admissions photos](https://admission.bnbu.edu.cn/info/1734/1469.htm) resolve the colored breaks, numbered ends, screen bridges and the raised timber drum. | Local names for two residences, exact gate screens and the plant inventory. |
| Institute and pond | The oval building is the institute and dining complex in the guide. The exterior follows two visible glazed tiers around an atrium with broad terraces. The historical ID P2_LRC_LAB_COMPLEX is retained for lookup. | Interior levels and setbacks remain inferred. |
| Northern extension | [University construction report](https://www.bnbu.edu.cn/info/1078/105779.htm), [master plan](https://www.aedas.com/en/project/bnu-hkbu-united-international-college-uic-no-2-campus/) and [new library design](https://www.aedas.com/en/project/learning-resources-center-at-beijing-normal-hong-kong-baptist-university-bnbu-no-2-campus/) distinguish the separate library, academic wings and gate. | N identifiers are local. Design and developing labels are retained. No completion or public access claim. |
| Outdoor areas | The [tour](https://www.4dmodel.com/UICcode/code/#/list) shows sports markings, treelines and residential surroundings. The [ALOS-derived terrain tile](https://terrain.ardupilot.org/SRTM1/N22E113.hgt.zip) supplies the surrounding relief. | Campus ground is flattened under buildings and paths, with explicitly modelled ramps. Tree positions, props, neighboring roofs and distant woods are illustrative. |

## Scientific use

A modelled glass panel has no measured area or real pane identity. Model coordinates let an observer return to a candidate surface. Only field verification can connect it to a physical pane. A visual match, a high map overlap score or a large number of components cannot verify that connection. The catalogue, source links, dates, notes and exact component counts ship in `campus.json`. The v89 evidence and historical IDs remain separate.

## Rebuild and check

Run these commands at the repository root with Python 3.11 and Node 22. On Windows use `npm.cmd` if script execution is disabled. The first build retrieves the N22E113 elevation tile and checks its SHA-256. For an offline rebuild, supply the same zip with `--tile`.

```sh
python -m pip install -r requirements-campus.txt
npm ci --legacy-peer-deps --prefix campus/interface
npm run build:atlas --prefix campus/interface
python campus/build_exterior.py
python campus/interface/package_exterior.py --page-only
```

For a geometry change, run just the last two commands, then reload `dist/BNBU/index.html`. The page embeds the GLB, so replacing a loose GLB alone will leave the old model on screen. After changing the renderer, repeat the JavaScript build too. For final exports refresh the preview images, then package. With Edge installed, `--channel msedge` on the browser and export scripts can replace the Chromium installation.

```sh
python -m playwright install chromium
python campus/interface/atlas_browser.py --task views
python campus/interface/package_exterior.py
python campus/export_editable.py
blender --background --factory-startup --python campus/blender_scene.py
blender --background --factory-startup --python campus/blender_scene.py -- --reopen --render lake --size 1280x720 --samples 8
```

- `dist/BNBU.zip` contains the offline explorer, source credits, the mapped data, the instanced GLB and a hash manifest. Build the original v89 package first to include the additional `research.html` entry.
- `dist/BNBU_Editable.glb` has indexed meshes grouped by site and finish for import in other 3D editors. `dist/BNBU.blend` adds packed textures, lighting and cameras in Blender 4.5. Its **Teaching gallery lights** collection follows the ceiling fixtures. Two soft lights inside the T7 recesses suggest light from the rooms. Lamp colours and output are illustrative. The standard editable file omits fine twig and hedge sprays and simplifies dense crowns. Pass `--full-plants` to `campus/export_editable.py` to preserve more vegetation. The browser handles reflections and vegetation differently.
- The modelling scripts live in `campus/reconstruction`. Start with `views.py` for a camera, `catalogue.py` for site identity, and the district files for shapes and levels. The central plaza and the V16 area use separate local coordinates. Convert through their placement helpers before comparing positions.

```sh
python campus/test_exterior.py
node --test campus/interface/atlas/tests.mjs campus/interface/atlas/study.test.mjs
python campus/audit_exterior.py
python campus/audit_facades.py --report dist/qa/exterior/window-rhythm.json
python campus/fit_photos.py --report dist/qa/exterior/photo-fit.json
python campus/audit_walks.py --report dist/qa/exterior/walk-geometry.json
npm run build:sightlines --prefix campus/interface
python campus/interface/atlas_browser.py --task sightlines
python campus/interface/atlas_browser.py --task check
python campus/interface/atlas_browser.py --task renders
```

In the checked build, 330 model paths produced 78,344 samples, with no missing floors or obstructions at the sampled points. The check uses the viewer's walking logic and tests the resulting positions against the exported triangles. It cannot establish site accessibility. Search and walk cameras are checked separately by counting visible pixels for the intended site. The photo check uses 56 hand-picked points across five 768 × 576 photos. Median offsets by view range from 5.76 to 16.87 pixels on those same points. Hidden walls and absolute heights remain unmeasured.

A local rebuild took about 16 seconds for geometry and GLB export. Packaging, previews and Blender export are separate steps. Browser timings depend on graphics hardware and contention. The browser check records startup time, visible triangles and render settings per device profile in `dist/qa/exterior/browser.json`. The additional local Pages check uses `python campus/interface/test_pages_site.py` with the original v89 build present. It serves the package under `/bnbu-bird-safe-campus/` on loopback.

## Field records

Use **Field notes** to export a local backup before moving the HTML or changing browsers. Keep it with its matching `campus.json`. Store visit data privately outside any public release. With the research dependencies installed (`python -m pip install -r requirements.txt`), create a review worksheet first.

```sh
python -m birdglass.campus_visits fieldwork/visits.json dist/BNBU/campus.json fieldwork/review.json
```

Review the site and surface for each visit against an independently verified pane registry. Record actual coverage, time blocks and the decision to include or exclude the visit. An unvisited location cannot supply a zero count. When the worksheet is complete, use new output paths.

```sh
python -m birdglass.campus_visits fieldwork/visits.json dist/BNBU/campus.json fieldwork/monitoring.json --review fieldwork/review.json --registry fieldwork/registry.json
python -m birdglass.bnbu_monitoring fieldwork/monitoring.json fieldwork/report
```
