"""Week 1 Batch 3 Shorts catalog (Shorts #7-#10) for Shed Gear AU (@ShedGearAU).

Quality Bar v2 compliant:
- Zero topic overlap with Batch 1 (sockets, torque wrenches, impact vs drill)
  or Batch 2 (cobalt drill bits, ratcheting/flare-nut spanners, CAT III multimeters).
- Frame-1 visual proof (photorealistic NanoBanana3 homelab visuals queued in MoneyPrinter-Lab/jobs/mp2/).
- 1 verified live Amazon AU direct product URL per Short (https://www.amazon.com.au/dp/<ASIN>?tag=mp2-shed-22)
  + 1 clear spec-based reason to pick it (zero fabricated prices, ratings, or hands-on claims).
- Topic-specific accurate disclaimers (240V licensed-electrician note ONLY on Short #9;
  mechanical workshop eye-protection note on Shorts #7, #8, #10; zero irrelevant torque disclaimers).
- Approve-first locked (visibility='private').
"""

from __future__ import annotations

from niches.shed_gear_au import (
    AFFILIATE_DISCLOSURE,
    AFFILIATE_URLS,
    ShortBeat,
    ShortSpec,
)
from niches.shed_gear_qbv2 import QualityBarV2Plan

MECHANICAL_WORKSHOP_DISCLAIMER = (
    "General workshop information only. Wear safety glasses, secure workpieces properly, "
    "and follow tool manufacturer instructions."
)

AUTO_12V_ELECTRICAL_DISCLAIMER = (
    "General 12V automotive and trailer wiring information only. In Australia, fixed 240V mains "
    "electrical work must only be carried out by a licensed electrician."
)

SHORT_07_SCREW_EXTRACTORS = QualityBarV2Plan(
    short_code="s07",
    theme_key="amber_workshop",
    asin="B000F9ANQW",
    product_title="Neiko 01925A Screw Extractor and Left Hand Drill Bit Set, 10 Piece | Alloy Extractors | Cobalt HSS Drill Bits",
    pick_reason=(
        "Pairs 5 spiral-flute alloy extractors with 5 matched left-hand cobalt HSS drill bits "
        "so drilling in reverse often walks a snapped bolt out before you even tap an extractor in."
    ),
    frame1_mode="visual_proof",
    artifact_slots=("frame1", "scene2", "scene3"),
    beat_to_slot=("frame1", "scene2", "scene2", "scene3", "scene3"),
    spec=ShortSpec(
        slug="shed_gear_au_w1b3_s07_screw_extractors",
        topic="Stripped Bolt Removal: Left-Hand Drill Bits & Spiral Screw Extractors",
        title="Snapped a Bolt Flush? Use Left-Hand Bits First",
        description=(
            "Snapped a rusted M8 bolt flush in a bracket? Drilling with a standard right-hand bit "
            "drives the stub deeper, while a left-hand cobalt drill bit cuts in reverse and often "
            "backs the broken bolt straight out before a spiral-flute extractor is even needed.\n\n"
            "Why this kit: Neiko 01925A 10-Piece Set pairs 5 spiral-flute alloy extractors with 5 matched "
            "left-hand cobalt HSS drill bits in one steel index case.\n"
            f"Check it on Amazon AU: {AFFILIATE_URLS['shed_gear_au_w1b3_s07_screw_extractors']}\n"
            f"{AFFILIATE_DISCLOSURE}\n"
            f"{MECHANICAL_WORKSHOP_DISCLAIMER}\n\n"
            "#Shorts #DIYAustralia #MechanicsAU #WorkshopTools #ShedGearAU"
        ),
        hashtags=("#Shorts", "#DIYAustralia", "#MechanicsAU", "#WorkshopTools", "#ShedGearAU"),
        pinned_comment=(
            "Best spec reason to keep a matched kit: 5 left-hand cobalt HSS bits paired directly to "
            "5 spiral-flute alloy extractors (Neiko 01925A 10-Piece Set): "
            f"{AFFILIATE_URLS['shed_gear_au_w1b3_s07_screw_extractors']} "
            f"({AFFILIATE_DISCLOSURE})"
        ),
        affiliate_url=AFFILIATE_URLS["shed_gear_au_w1b3_s07_screw_extractors"],
        safety_disclaimer=MECHANICAL_WORKSHOP_DISCLAIMER,
        loop_bridge_note="Ends on avoiding right-hand bits that spin broken stubs deeper, looping straight into Beat 1's snapped-bolt hook.",
        visibility="private",
        beats=(
            ShortBeat(
                beat_id=1,
                layout="hook_hero",
                badge="BOLT RESCUE",
                headline="STOP DRILLING RIGHT-HAND",
                caption="Right-hand bits wind a snapped M8 bolt tighter.",
                checklist=(
                    ("Problem", "Snapped M8 bolt sheared flush"),
                    ("Mistake", "Right-hand drill spins stub deeper"),
                ),
                narration=(
                    "Snap an M8 bolt flush in a bracket and a normal right-hand drill bit only winds that broken stub tighter into the thread."
                ),
            ),
            ShortBeat(
                beat_id=2,
                layout="checklist",
                badge="STEP 1 PREP",
                headline="CENTRE PUNCH DEAD MIDDLE",
                caption="Dead-centre punch stops the bit walking into threads.",
                checklist=(
                    ("Step 1", "Centre punch dead middle of stub"),
                    ("Step 2", "Run drill in reverse with left-hand bit"),
                ),
                narration=(
                    "Hit the dead middle with a sharp centre punch first so your bit cannot walk into the good thread, then switch your drill to reverse."
                ),
            ),
            ShortBeat(
                beat_id=3,
                layout="side_by_side",
                badge="LEFT-HAND BIT",
                headline="COBALT CUTS IN REVERSE",
                caption="Left-hand cobalt bits bite anti-clockwise.",
                left_title="RIGHT-HAND BIT",
                left_points=("Cuts clockwise", "Tightens broken stub"),
                right_title="LEFT-HAND COBALT",
                right_points=("Cuts anti-clockwise", "Often spins stub out"),
                narration=(
                    "A left-hand cobalt bit cuts anti-clockwise, so vibration and bite often spin the broken bolt straight out before you touch an extractor."
                ),
            ),
            ShortBeat(
                beat_id=4,
                layout="stat_grid",
                badge="MATCHED KIT",
                headline="5 BITS + 5 EXTRACTORS",
                caption="10-piece matched sizing stops snapping extractors.",
                stats=(
                    ("Kit Count", "10-Piece", "5 left-hand cobalt bits + 5 spiral extractors"),
                    ("Extractor", "Spiral Flute", "Bites harder anti-clockwise with tap handle"),
                ),
                narration=(
                    "If the stub holds fast, a 10-piece kit pairs 5 left-hand cobalt bits to 5 spiral-flute extractors that bite harder anti-clockwise on a tap handle."
                ),
            ),
            ShortBeat(
                beat_id=5,
                layout="checklist",
                badge="SHED RULE",
                headline="NEVER SNAP AN EXTRACTOR",
                caption="Go slow with steady hand pressure, never an impact.",
                checklist=(
                    ("Speed", "Turn slowly by hand with tap handle"),
                    ("Link", "Matched 10-piece kit in pinned comment"),
                ),
                narration=(
                    "Turn slowly by hand, never with an impact, and grab the matched 10-piece kit in the pinned comment so you never risk a right-hand bit when you..."
                ),
            ),
        ),
    ),
)

SHORT_08_DIGITAL_CALIPER = QualityBarV2Plan(
    short_code="s08",
    theme_key="steel_precision",
    asin="B08ZXVLN98",
    product_title="KETOTEK Digital Caliper Measuring Tool, IP54 Waterproof Stainless Steel Electronic Vernier Caliper 6 Inch/150mm",
    pick_reason=(
        "Hardened stainless steel beam with IP54 splash/dust resistance and 0.01mm resolution "
        "across inside, outside, depth, and step jaws — holds zero far better than flexy plastic calipers."
    ),
    frame1_mode="visual_proof",
    artifact_slots=("frame1", "scene2", "scene3"),
    beat_to_slot=("frame1", "scene2", "scene2", "scene3", "scene3"),
    spec=ShortSpec(
        slug="shed_gear_au_w1b3_s08_digital_caliper",
        topic="150mm Stainless Steel Digital Vernier Caliper (0.01mm Resolution & 4 Jaws)",
        title="Plastic vs Stainless 150mm Digital Calipers",
        description=(
            "Ordering the wrong metric bolt, seal, or bearing costs a whole weekend. Here is why "
            "a 150mm hardened stainless steel IP54 digital caliper with 0.01mm resolution beats "
            "cheap flexing plastic calipers — plus all 4 built-in measuring modes.\n\n"
            "Why this pick: KETOTEK 150mm Stainless Steel Digital Caliper pairs IP54 splash/dust "
            "protection with 0.01mm resolution and rigid steel jaws.\n"
            f"Check it on Amazon AU: {AFFILIATE_URLS['shed_gear_au_w1b3_s08_digital_caliper']}\n"
            f"{AFFILIATE_DISCLOSURE}\n"
            f"{MECHANICAL_WORKSHOP_DISCLAIMER}\n\n"
            "#Shorts #DIYAustralia #Metalworking #MeasuringTools #ShedGearAU"
        ),
        hashtags=("#Shorts", "#DIYAustralia", "#Metalworking", "#MeasuringTools", "#ShedGearAU"),
        pinned_comment=(
            "Why stainless IP54 wins in a dusty shed: rigid 150mm steel beam, 0.01mm resolution, "
            "and splash protection (KETOTEK IP54 Stainless Digital Caliper): "
            f"{AFFILIATE_URLS['shed_gear_au_w1b3_s08_digital_caliper']} "
            f"({AFFILIATE_DISCLOSURE})"
        ),
        affiliate_url=AFFILIATE_URLS["shed_gear_au_w1b3_s08_digital_caliper"],
        safety_disclaimer=MECHANICAL_WORKSHOP_DISCLAIMER,
        loop_bridge_note="Ends on not guessing bolt sizes with a tape measure, looping into Beat 1's wrong-bolt-order hook.",
        visibility="private",
        beats=(
            ShortBeat(
                beat_id=1,
                layout="hook_hero",
                badge="PRECISION",
                headline="STOP MEASURING BOLTS WITH TAPE",
                caption="Eyeballing metric bolts with a tape ruins orders.",
                checklist=(
                    ("Problem", "Tape measure misses 0.5mm tolerances"),
                    ("Fix", "150mm stainless digital caliper"),
                ),
                narration=(
                    "Eyeballing an M10 bolt or wheel bearing with a tape measure misses 0.5mm tolerances, so grab a 150mm stainless caliper instead of ordering the wrong part."
                ),
            ),
            ShortBeat(
                beat_id=2,
                layout="side_by_side",
                badge="BEAM RIGIDITY",
                headline="PLASTIC FLEXES, STEEL HOLDS ZERO",
                caption="Stainless steel holds 0.01mm resolution cleanly.",
                left_title="PLASTIC CALIPER",
                left_points=("Jaws flex under thumb pressure", "Drifts off zero fast"),
                right_title="150MM STAINLESS",
                right_points=("Rigid steel beam", "0.01mm resolution"),
                narration=(
                    "Cheap plastic calipers flex under thumb pressure and drift off zero, while a 150mm hardened stainless steel beam holds 0.01mm resolution."
                ),
            ),
            ShortBeat(
                beat_id=3,
                layout="stat_grid",
                badge="4-WAY JAWS",
                headline="4 MEASUREMENTS, ONE TOOL",
                caption="Outside, inside, depth rod, and step shoulder.",
                stats=(
                    ("Range", "150mm", "Covers metric bolts, bearings, and brake discs"),
                    ("Protection", "IP54", "Resists shed dust and coolant splashes"),
                ),
                narration=(
                    "A 150mm IP54 stainless caliper resists shed dust and splashes while measuring all 4 ways: outside diameters, inside bores, step shoulders, and depth."
                ),
            ),
            ShortBeat(
                beat_id=4,
                layout="checklist",
                badge="DEPTH ROD",
                headline="USE THE TAIL DEPTH ROD",
                caption="Slide the steel rod straight down blind bolt holes.",
                checklist=(
                    ("Depth Rod", "Measures blind bolt holes accurately"),
                    ("Zero Button", "Compare parts directly in millimetres"),
                ),
                narration=(
                    "Most people forget the tail depth rod slides straight into blind bolt holes, and the zero button lets you compare parts directly in millimetres."
                ),
            ),
            ShortBeat(
                beat_id=5,
                layout="checklist",
                badge="SHED PICK",
                headline="ZERO JAWS BEFORE MEASURING",
                caption="Wipe jaws clean, hit zero, then measure once.",
                checklist=(
                    ("Habit", "Wipe jaws clean and hit zero first"),
                    ("Link", "IP54 150mm stainless pick in pinned comment"),
                ),
                narration=(
                    "Wipe the jaws clean, hit zero first, and check the IP54 150mm stainless caliper in the pinned comment so you stop..."
                ),
            ),
        ),
    ),
)

SHORT_09_WIRE_STRIPPER_CRIMPER = QualityBarV2Plan(
    short_code="s09",
    theme_key="highvis_electrical",
    asin="B08VVX6PWJ",
    product_title="Klein Tools 2-Piece Wire Stripper and Ratcheting Crimper Tool Kit – Self-Adjusting Wire Stripper/Cutter, Full-Cycle Crimper for 10–22 AWG Insulated Terminals",
    pick_reason=(
        "Pairs a self-adjusting stripper with a dedicated full-cycle ratcheting crimper for "
        "10-22 AWG insulated terminals so the jaws won't release until the crimp hits full compression."
    ),
    frame1_mode="visual_proof",
    artifact_slots=("frame1", "scene2", "scene3"),
    beat_to_slot=("frame1", "scene2", "scene2", "scene3", "scene3"),
    spec=ShortSpec(
        slug="shed_gear_au_w1b3_s09_wire_stripper_crimper",
        topic="12V Auto & Trailer Wiring: Self-Adjusting Wire Strippers vs Full-Cycle Ratcheting Crimpers",
        title="Stop Twist-and-Tape 12V Trailer Wiring",
        description=(
            "Twist-and-tape 12V trailer splices corrode and shake loose on corrugated Aussie roads. "
            "Here is how a self-adjusting wire stripper keeps copper strands intact and why a "
            "full-cycle ratcheting crimper (10-22 AWG) beats cheap flat-jaw pliers every time.\n\n"
            "Why this kit: Klein Tools 2-Piece Kit combines a self-adjusting stripper with a "
            "full-cycle ratcheting crimper for 10-22 AWG insulated terminals.\n"
            f"Check it on Amazon AU: {AFFILIATE_URLS['shed_gear_au_w1b3_s09_wire_stripper_crimper']}\n"
            f"{AFFILIATE_DISCLOSURE}\n"
            f"{AUTO_12V_ELECTRICAL_DISCLAIMER}\n\n"
            "#Shorts #DIYAustralia #12VWiring #AutoElectrical #ShedGearAU"
        ),
        hashtags=("#Shorts", "#DIYAustralia", "#12VWiring", "#AutoElectrical", "#ShedGearAU"),
        pinned_comment=(
            "Why full-cycle ratcheting crimps hold on 12V ute and trailer looms: jaws won't release "
            "until 10-22 AWG insulated terminals hit full compression (Klein Tools 2-Piece Kit): "
            f"{AFFILIATE_URLS['shed_gear_au_w1b3_s09_wire_stripper_crimper']} "
            f"({AFFILIATE_DISCLOSURE})"
        ),
        affiliate_url=AFFILIATE_URLS["shed_gear_au_w1b3_s09_wire_stripper_crimper"],
        safety_disclaimer=AUTO_12V_ELECTRICAL_DISCLAIMER,
        loop_bridge_note="Ends on avoiding failed tape joins on 12V trailers, looping into Beat 1's twist-and-tape hook.",
        visibility="private",
        beats=(
            ShortBeat(
                beat_id=1,
                layout="hook_hero",
                badge="12V WIRING",
                headline="TWIST AND TAPE FAILS FAST",
                caption="12V trailer splices corrode and vibrate loose.",
                checklist=(
                    ("Problem", "Electrical tape unravels in road heat"),
                    ("Risk", "Corroded 12V copper drops trailer lights"),
                ),
                narration=(
                    "Twist and black electrical tape on a 12V trailer loom turns into sticky, green-corroded copper the first summer it sees road heat."
                ),
            ),
            ShortBeat(
                beat_id=2,
                layout="checklist",
                badge="CLEAN STRIP",
                headline="STOP NICKING COPPER STRANDS",
                caption="Self-adjusting jaws strip 10-22 AWG cleanly.",
                checklist=(
                    ("Stanley Knife", "Nicks fine copper strands and weakens wire"),
                    ("Auto Stripper", "Cleanly strips 10-22 AWG without nicking"),
                ),
                narration=(
                    "Stripping with pliers or a knife nicks fine copper strands, whereas self-adjusting stripper jaws pull insulation cleanly across 10 to 22 AWG."
                ),
            ),
            ShortBeat(
                beat_id=3,
                layout="side_by_side",
                badge="CRIMP SPEC",
                headline="FLAT PLIERS VS RATCHET CRIMPER",
                caption="Full-cycle ratchet locks until full compression.",
                left_title="CHEAP FLAT JAWS",
                left_points=("Half-squashed sleeve", "Wire pulls right out"),
                right_title="RATCHET CRIMPER",
                right_points=("Full-cycle compression", "Colour-coded 10-22 AWG"),
                narration=(
                    "Cheap flat-jaw crimpers leave half-squashed sleeves that pull apart, while a full-cycle ratcheting crimper will not release until 10 to 22 AWG terminals hit full compression."
                ),
            ),
            ShortBeat(
                beat_id=4,
                layout="stat_grid",
                badge="AU SAFETY",
                headline="12V DIY ONLY — NOT 240V",
                caption="In Australia, fixed 240V work needs a licensed sparky.",
                stats=(
                    ("DIY Safe", "12V Auto", "Ute accessories, canopies, and trailer plugs"),
                    ("AU Law", "240V Mains", "Licensed electrician required by law"),
                ),
                narration=(
                    "Always tug-test every 12V crimp before heat-shrinking, and remember in Australia any fixed 240V mains work must go to a licensed electrician."
                ),
            ),
            ShortBeat(
                beat_id=5,
                layout="checklist",
                badge="SHED KIT",
                headline="STRIP CLEAN, CRIMP ONCE",
                caption="Matched 2-piece stripper and ratchet kit in comment.",
                checklist=(
                    ("Tug Test", "Solid 12V crimp never slips under pull"),
                    ("Link", "Klein 2-piece 10-22 AWG kit in pinned comment"),
                ),
                narration=(
                    "Strip clean, crimp once for 10 to 22 AWG on your 12V loom, and check the Klein 2-piece kit in the pinned comment so you never fall back on..."
                ),
            ),
        ),
    ),
)

SHORT_10_MAGNETIC_PARTS_TRAY = QualityBarV2Plan(
    short_code="s10",
    theme_key="amber_workshop",
    asin="B08BWLTK1D",
    product_title='HORUSDY 4-Piece Large Magnetic Parts Tray Set, Stainless Steel Heavy Duty 9.5"(24cm) W x 5.5"(14cm) L Square and 4.5"(11.4cm) Round Magnetic Trays',
    pick_reason=(
        "Heavy-duty stainless steel trays with protective rubber-coated magnetic bases cling "
        "vertically to steel panels without scratching paint, with both 24cm rectangular and 11.4cm round sizes."
    ),
    frame1_mode="visual_proof",
    artifact_slots=("frame1", "scene2", "scene3"),
    beat_to_slot=("frame1", "scene2", "scene2", "scene3", "scene3"),
    spec=ShortSpec(
        slug="shed_gear_au_w1b3_s10_magnetic_parts_tray",
        topic="Rubber-Coated Stainless Magnetic Parts Trays (Zero Lost 10mm Bolts)",
        title="Stop Losing 10mm Bolts in the Engine Bay",
        description=(
            "Resting bolts on the radiator support guarantees a 10mm fastener vanishes into the "
            "undertray. Here is why rubber-coated stainless magnetic parts trays stick vertically "
            "to steel panels without scratching paint — and why mixing rectangular and round trays speeds up reassembly.\n\n"
            "Why this set: HORUSDY 4-Piece Stainless Magnetic Parts Tray Set combines two 24cm "
            "rectangular trays and two 11.4cm round trays with protective rubber-coated magnetic bases.\n"
            f"Check it on Amazon AU: {AFFILIATE_URLS['shed_gear_au_w1b3_s10_magnetic_parts_tray']}\n"
            f"{AFFILIATE_DISCLOSURE}\n"
            f"{MECHANICAL_WORKSHOP_DISCLAIMER}\n\n"
            "#Shorts #DIYAustralia #GarageOrganization #MechanicsAU #ShedGearAU"
        ),
        hashtags=("#Shorts", "#DIYAustralia", "#GarageOrganization", "#MechanicsAU", "#ShedGearAU"),
        pinned_comment=(
            "Why rubber-coated stainless trays beat bare magnets: zero paint scratches on guards "
            "and vertical hold for 10mm bolts (HORUSDY 4-Piece Stainless Magnetic Tray Set): "
            f"{AFFILIATE_URLS['shed_gear_au_w1b3_s10_magnetic_parts_tray']} "
            f"({AFFILIATE_DISCLOSURE})"
        ),
        affiliate_url=AFFILIATE_URLS["shed_gear_au_w1b3_s10_magnetic_parts_tray"],
        safety_disclaimer=MECHANICAL_WORKSHOP_DISCLAIMER,
        loop_bridge_note="Ends on keeping every fastener locked in place so you never hear that ping when you...",
        visibility="private",
        beats=(
            ShortBeat(
                beat_id=1,
                layout="hook_hero",
                badge="ENGINE BAY",
                headline="NEVER BALANCE 10MM BOLTS",
                caption="One bump on the guard drops your 10mm bolt forever.",
                checklist=(
                    ("Problem", "10mm bolt perched on radiator support"),
                    ("Result", "Vanishes straight into the splash tray"),
                ),
                narration=(
                    "Balance one 10mm bolt on the radiator support and the slightest elbow bump sends it straight into the splash tray forever."
                ),
            ),
            ShortBeat(
                beat_id=2,
                layout="side_by_side",
                badge="PAINT SAFE",
                headline="RUBBER BASE PROTECTS PAINT",
                caption="Rubber-coated magnets grip steel with zero scratches.",
                left_title="BARE MAGNET",
                left_points=("Scratches painted guards", "Grabs gritty swarf"),
                right_title="RUBBER COATED",
                right_points=("Sticks vertically safely", "Zero paint scratches"),
                narration=(
                    "Bare metal magnets scratch painted guards, whereas a thick rubber-coated magnetic base sticks vertically to steel panels with zero scratches."
                ),
            ),
            ShortBeat(
                beat_id=3,
                layout="stat_grid",
                badge="4-PIECE SET",
                headline="RECTANGULAR + ROUND TRAYS",
                caption="24cm trays for long bolts, 11.4cm rounds for clips.",
                stats=(
                    ("Large Trays", "24cm Wide", "Holds long bracket bolts and spanners"),
                    ("Round Bowls", "11.4cm", "Keeps small nuts, washers, and clips sorted"),
                ),
                narration=(
                    "A 4-piece stainless set gives you 24cm rectangular trays for long bracket bolts and 11.4cm round bowls for small washers and clips."
                ),
            ),
            ShortBeat(
                beat_id=4,
                layout="checklist",
                badge="STAGE SORT",
                headline="ONE TRAY PER SUB-ASSEMBLY",
                caption="Separate brake, intake, and cover bolts by tray.",
                checklist=(
                    ("Tray 1", "Covers and airbox 10mm fasteners"),
                    ("Tray 2", "Brackets and suspension hardware"),
                ),
                narration=(
                    "Use one tray per sub-assembly so 10mm airbox bolts stay separate from bracket hardware and reassembly takes half the time."
                ),
            ),
            ShortBeat(
                beat_id=5,
                layout="checklist",
                badge="SHED HABIT",
                headline="WIPE MAGNETS BEFORE STORING",
                caption="Keep iron filings off the rubber base before sticking.",
                checklist=(
                    ("Care", "Wipe metal dust off rubber base first"),
                    ("Link", "4-piece stainless tray set in pinned comment"),
                ),
                narration=(
                    "Give the rubber base a quick wipe before sticking it to paint, and grab the 4-piece stainless set in the pinned comment so you never..."
                ),
            ),
        ),
    ),
)

W1B3_PLANS: tuple[QualityBarV2Plan, ...] = (
    SHORT_07_SCREW_EXTRACTORS,
    SHORT_08_DIGITAL_CALIPER,
    SHORT_09_WIRE_STRIPPER_CRIMPER,
    SHORT_10_MAGNETIC_PARTS_TRAY,
)
