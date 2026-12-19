"""Week 1 Shed Gear AU (@ShedGearAU) Short specifications.

All technical facts are verified engineering/tool standards (ISO 6789 torque wrench
scale rules, 6-point vs 12-point hex geometry, impact vs drill driver mechanics).
Affiliate links are approved Amazon AU searches tagged mp2-shed-22.
No fabricated prices, ratings, or hands-on claims.
"""

from __future__ import annotations

from niches.shed_gear_au import (
    AFFILIATE_DISCLOSURE,
    AFFILIATE_URLS,
    ShortBeat,
    ShortSpec,
)

SAFETY_DISCLAIMER = (
    "General workshop information only. Follow tool and vehicle manufacturer torque "
    "specs and safety instructions; use a licensed tradesperson where required."
)

SHORT_1_SOCKETS = ShortSpec(
    slug="shed_gear_au_w1_s01_sockets",
    affiliate_url=AFFILIATE_URLS["shed_gear_au_w1_s01_sockets"],
    topic="6-Point vs 12-Point Metric Sockets for Aussie Home Garages",
    title="6-Point vs 12-Point Sockets: Which Stops Rounded Bolts?",
    description=(
        "Stop rounding off rusted bolts in the shed. Here is the exact mechanical difference "
        "between 6-point and 12-point metric sockets, swing-arc angles, and which set to "
        "reach for first on home-garage jobs.\n\n"
        f"Socket sets & workshop picks: {AFFILIATE_URLS['shed_gear_au_w1_s01_sockets']}\n"
        f"{AFFILIATE_DISCLOSURE}\n"
        f"{SAFETY_DISCLAIMER}\n\n"
        "#Shorts #DIYAustralia #WorkshopTools #HandTools #ShedGearAU"
    ),
    hashtags=("#Shorts", "#DIYAustralia", "#WorkshopTools", "#HandTools", "#ShedGearAU"),
    pinned_comment=(
        "Which metric socket size disappears from your shed first—10mm or 12mm? "
        f"Reference socket sets: {AFFILIATE_URLS['shed_gear_au_w1_s01_sockets']} "
        f"({AFFILIATE_DISCLOSURE})"
    ),
    visibility="private",
    safety_disclaimer=SAFETY_DISCLAIMER,
    loop_bridge_note=(
        "Final beat ('So keep six-point sockets on your ratchet first, and you'll avoid') "
        "bridges grammatically into beat 1 ('Rounding off one rusted bolt...')."
    ),
    beats=(
        ShortBeat(
            beat_id=1,
            layout="hook_hero",
            badge="SHED SOCKET RULE",
            headline="STOP ROUNDING RUSTED BOLTS",
            narration="Rounding off one rusted bolt can wreck your whole Saturday in the shed.",
            caption="6-point vs 12-point sockets: the geometry that saves stuck bolts.",
            accent_hex="#F59E0B",
            stats=(
                ("6-POINT CONTACT", "6 FLATS", "Grips the strong flat walls of a hex bolt head."),
                ("12-POINT CONTACT", "12 CORNERS", "Narrower contact near corners under high load."),
            ),
        ),
        ShortBeat(
            beat_id=2,
            layout="side_by_side",
            badge="CONTACT GEOMETRY",
            headline="FLATS BEAT CORNERS",
            narration="Six-point sockets grip the thick flat sides of a hex head, spreading torque away from soft corners.",
            caption="6-point drives the flats—far less chance of chewing up seized heads.",
            accent_hex="#38BDF8",
            left_title="6-POINT",
            left_points=(
                "Grips flat flanks",
                "Thicker socket wall",
                "Handles high torque",
                "Best on rusted bolts",
            ),
            right_title="12-POINT",
            right_points=(
                "Grips closer to corners",
                "Thinner wall profile",
                "Higher rounding risk",
                "Best on clean bolts",
            ),
        ),
        ShortBeat(
            beat_id=3,
            layout="stat_grid",
            badge="SWING ARC MATH",
            headline="60° VS 30° ENGAGEMENT",
            narration="Twelve-point sockets seat every thirty degrees instead of sixty, which used to matter with coarse ratchets.",
            caption="12-point seats every 30° vs 60° on 6-point.",
            accent_hex="#10B981",
            stats=(
                ("6-POINT STEP", "60° ARC", "6 engagement positions around a hex bolt."),
                ("12-POINT STEP", "30° ARC", "12 positions—quicker to drop on in tight bays."),
                ("72-TOOTH RATCHET", "5° SWING", "Modern fine-tooth ratchets already solve tight arcs."),
            ),
        ),
        ShortBeat(
            beat_id=4,
            layout="side_by_side",
            badge="REAL USE CASES",
            headline="WHEN EACH ONE WINS",
            narration="A modern seventy-two-tooth ratchet only needs five degrees to click, so six-point handles ninety percent of garage work.",
            caption="72-tooth ratchet (5° swing) makes 6-point the everyday winner.",
            accent_hex="#F59E0B",
            left_title="USE 6-POINT FOR",
            left_points=(
                "Suspension & brakes",
                "Exhaust & underbody",
                "Impact wrench work",
                "Old or painted bolts",
            ),
            right_title="USE 12-POINT FOR",
            right_points=(
                "12-point head bolts",
                "Driveshaft & flywheel",
                "Tight spanner access",
                "Clean, low-torque nuts",
            ),
        ),
        ShortBeat(
            beat_id=5,
            layout="checklist",
            badge="BUYING CHECKLIST",
            headline="AUSSIE SHED BASELINE",
            narration="Start with a metric six-point set from eight to nineteen millimetres, and keep twelve-point only for specialty twelve-point fasteners.",
            caption="Metric 8–19mm 6-point covers almost every Aussie DIY job.",
            accent_hex="#38BDF8",
            checklist=(
                ("CORE", "Metric 6-point set: 8mm to 19mm in 3/8-inch drive."),
                ("RATCHET", "72-tooth or 90-tooth ratchet for 4–5° tight swing."),
                ("SPECIAL", "Add 12-point only for 12-point flange or engine bolts."),
            ),
        ),
        ShortBeat(
            beat_id=6,
            layout="hook_hero",
            badge="SHED TAKEAWAY",
            headline="6-POINT FIRST EVERY TIME",
            narration="So keep six-point sockets on your ratchet first, and you'll avoid",
            caption="Keep 6-point on your ratchet first—save your knuckles and bolts.",
            accent_hex="#EF4444",
            checklist=(
                ("RULE 1", "High torque or rust? Always grab 6-point."),
                ("RULE 2", "12-point is for 12-point bolts, not rusted hex heads."),
            ),
        ),
    ),
)


SHORT_2_TORQUE = ShortSpec(
    slug="shed_gear_au_w1_s02_torque_wrenches",
    affiliate_url=AFFILIATE_URLS["shed_gear_au_w1_s02_torque_wrenches"],
    topic="1/4, 3/8 and 1/2 Inch Torque Wrench Nm Ranges & ISO 6789 Rules",
    title="1/4, 3/8 & 1/2 Torque Wrenches: Exact Nm Ranges Explained",
    description=(
        "One torque wrench cannot safely cover every bolt in your shed. Compare typical "
        "1/4-inch, 3/8-inch, and 1/2-inch metric Nm ranges, the ISO 6789 20%-100% accuracy "
        "window, and how to store a click wrench without ruining calibration.\n\n"
        f"Torque wrench references: {AFFILIATE_URLS['shed_gear_au_w1_s02_torque_wrenches']}\n"
        f"{AFFILIATE_DISCLOSURE}\n"
        f"{SAFETY_DISCLAIMER}\n\n"
        "#Shorts #TorqueWrench #DIYAustralia #CarMaintenance #ShedGearAU"
    ),
    hashtags=("#Shorts", "#TorqueWrench", "#DIYAustralia", "#CarMaintenance", "#ShedGearAU"),
    pinned_comment=(
        "Do you reset your click torque wrench to its lowest scale setting after every job? "
        f"Torque wrench shortlist: {AFFILIATE_URLS['shed_gear_au_w1_s02_torque_wrenches']} "
        f"({AFFILIATE_DISCLOSURE})"
    ),
    visibility="private",
    safety_disclaimer=SAFETY_DISCLAIMER,
    loop_bridge_note=(
        "Final beat ('So match the drive size to the middle of its scale, and you'll stop') "
        "bridges grammatically into beat 1 ('Using one torque wrench for every bolt...')."
    ),
    beats=(
        ShortBeat(
            beat_id=1,
            layout="hook_hero",
            badge="TORQUE WRENCH SPECS",
            headline="ONE WRENCH WON'T DO ALL",
            narration="Using one torque wrench for every bolt is why fasteners snap or come loose.",
            caption="Every drive size has a distinct sweet spot in Newton-metres.",
            accent_hex="#EF4444",
            stats=(
                ("ACCURACY WINDOW", "20% – 100%", "ISO 6789 certified range on click torque wrenches."),
                ("DANGER ZONE", "BOTTOM 20%", "Readings near the bottom of scale lose accuracy."),
            ),
        ),
        ShortBeat(
            beat_id=2,
            layout="stat_grid",
            badge="METRIC NM RANGES",
            headline="3 DRIVE SIZES COMPARED",
            narration="Typical click wrenches split into three metric ranges: quarter-inch covers five to twenty-five Newton-metres, three-eighths covers twenty to one hundred, and half-inch covers forty to two hundred and ten.",
            caption="1/4\": 5–25 Nm  |  3/8\": 20–100 Nm  |  1/2\": 40–210 Nm",
            accent_hex="#38BDF8",
            stats=(
                ("1/4-INCH DRIVE", "5 – 25 Nm", "Valve covers, hose clamps, motorbike & bike bolts."),
                ("3/8-INCH DRIVE", "20 – 100 Nm", "Spark plugs, sump plugs, brake caliper bolts."),
                ("1/2-INCH DRIVE", "40 – 210 Nm", "Wheel lug nuts, suspension arms, hub hardware."),
            ),
        ),
        ShortBeat(
            beat_id=3,
            layout="side_by_side",
            badge="ISO 6789 RULE",
            headline="SKIP THE BOTTOM 20%",
            narration="Under ISO sixty-seven eighty-nine standards, click wrenches are only guaranteed accurate from twenty to one hundred percent of maximum scale.",
            caption="A 210 Nm wrench is NOT accurate down at 20 Nm.",
            accent_hex="#F59E0B",
            left_title="IN THE SWEET SPOT",
            left_points=(
                "20% to 100% of max",
                "Crisp audible click",
                "Repeatable clamping",
                "Protects alloy threads",
            ),
            right_title="BELOW 20% SCALE",
            right_points=(
                "Soft, muffled click",
                "Higher error margin",
                "Easy to over-torque",
                "Strips small bolts",
            ),
        ),
        ShortBeat(
            beat_id=4,
            layout="checklist",
            badge="CALIBRATION CARE",
            headline="3 RULES TO KEEP IT TRUE",
            narration="Never use a torque wrench as a breaker bar, stop pulling at the first click, and wind it back to its lowest marked setting before storing.",
            caption="Wind back to lowest marked Nm—never below zero.",
            accent_hex="#10B981",
            checklist=(
                ("NO BREAK", "Use a breaker bar to loosen seized bolts, never a torque wrench."),
                ("1 CLICK", "Pull smoothly and stop at the first click—no double-clicking."),
                ("STORE LOW", "Wind back to lowest marked scale value to relax the spring."),
            ),
        ),
        ShortBeat(
            beat_id=5,
            layout="hook_hero",
            badge="SHED TAKEAWAY",
            headline="AIM FOR MID-SCALE",
            narration="So match the drive size to the middle of its scale, and you'll stop",
            caption="Mid-scale torque = accurate clicks and intact threads.",
            accent_hex="#F59E0B",
            checklist=(
                ("STARTER PAIR", "3/8\" (20–100 Nm) + 1/2\" (40–210 Nm) covers most cars."),
                ("SMALL WORK", "Add 1/4\" (5–25 Nm) for alloy covers and small fasteners."),
            ),
        ),
    ),
)


SHORT_3_IMPACT_VS_DRILL = ShortSpec(
    slug="shed_gear_au_w1_s03_impact_vs_drill",
    affiliate_url=AFFILIATE_URLS["shed_gear_au_w1_s03_impact_vs_drill"],
    topic="Impact Driver vs Drill Driver: Torque, Clutch & Chuck Mechanics",
    title="Impact Driver vs Drill Driver: When Each One Wins",
    description=(
        "Stop stripping soft timber or twisting your wrist on decking screws. Here is the "
        "exact mechanical difference between an impact driver and a drill driver—chuck type, "
        "clutch control, rotational hammering, and which to grab for Aussie DIY jobs.\n\n"
        f"Cordless driver references: {AFFILIATE_URLS['shed_gear_au_w1_s03_impact_vs_drill']}\n"
        f"{AFFILIATE_DISCLOSURE}\n"
        f"{SAFETY_DISCLAIMER}\n\n"
        "#Shorts #PowerTools #DIYAustralia #ShedGearAU #Woodworking"
    ),
    hashtags=("#Shorts", "#PowerTools", "#DIYAustralia", "#ShedGearAU", "#Woodworking"),
    pinned_comment=(
        "If you could only keep one 18V driver in your shed, which one stays—drill driver or "
        f"impact driver? Reference kits: {AFFILIATE_URLS['shed_gear_au_w1_s03_impact_vs_drill']} "
        f"({AFFILIATE_DISCLOSURE})"
    ),
    visibility="private",
    safety_disclaimer=SAFETY_DISCLAIMER,
    loop_bridge_note=(
        "Final beat ('So save the hammering for long structural screws, and you\'ll stop') "
        "bridges grammatically into beat 1 ('Grabbing an impact driver for every job...')."
    ),
    beats=(
        ShortBeat(
            beat_id=1,
            layout="hook_hero",
            badge="POWER TOOL SPECS",
            headline="STOP STRIPPING SOFT TIMBER",
            narration="Grabbing an impact driver for every job is the fastest way to strip soft timber.",
            caption="Impact driver vs drill driver: clutch precision vs hammering force.",
            accent_hex="#F59E0B",
            stats=(
                ("DRILL DRIVER", "CLUTCH CONTROL", "15–24 mechanical clutch settings stop over-driving."),
                ("IMPACT DRIVER", "ROTATIONAL BLOWS", "2,500–3,500+ impacts/min drive long fasteners."),
            ),
        ),
        ShortBeat(
            beat_id=2,
            layout="side_by_side",
            badge="CHUCK & BITS",
            headline="13MM CHUCK VS 1/4 HEX",
            narration="A drill driver uses a thirteen-millimetre keyless three-jaw chuck for round drill bits, while an impact driver locks quarter-inch hex bits in a quick-release collet.",
            caption="Round drill bits belong in a 13mm 3-jaw chuck, not a hex collet.",
            accent_hex="#38BDF8",
            left_title="DRILL DRIVER",
            left_points=(
                "13mm 3-jaw chuck",
                "Takes round drill bits",
                "Smooth spin, low runout",
                "2-speed gearbox",
            ),
            right_title="IMPACT DRIVER",
            right_points=(
                "1/4\" (6.35mm) hex collet",
                "1-second bit swaps",
                "Needs impact-rated bits",
                "Compact head length",
            ),
        ),
        ShortBeat(
            beat_id=3,
            layout="side_by_side",
            badge="TORQUE DELIVERY",
            headline="CLUTCH VS HAMMERING",
            narration="Drill drivers apply steady torque and slip cleanly at your clutch setting; impact drivers fire rotational hammer blows that stop wrist kickback under heavy load.",
            caption="No clutch on most impacts—one extra trigger tap sinks heads deep.",
            accent_hex="#10B981",
            left_title="DRILL WINS AT",
            left_points=(
                "Clean timber/metal holes",
                "Flat-pack & cabinets",
                "Soft pine & hinges",
                "Consistent screw depth",
            ),
            right_title="IMPACT WINS AT",
            right_points=(
                "75mm+ decking screws",
                "Treated pine framing",
                "Long coach & batten screws",
                "Stuck, rusty fasteners",
            ),
        ),
        ShortBeat(
            beat_id=4,
            layout="stat_grid",
            badge="BIT & SAFETY SPEC",
            headline="USE IMPACT-RATED BITS",
            narration="Standard chrome-vanadium driver bits shatter under impact hammering; always fit black torsion-zone impact bits and wear ear protection indoors.",
            caption="Torsion-zone impact bits absorb rotational shock without snapping.",
            accent_hex="#EF4444",
            stats=(
                ("HEX SHANK", "6.35 mm", "Standard 1/4-inch quick-change impact collet."),
                ("BIT TYPE", "TORSION ZONE", "Flexes under 3,000+ IPM blows to stop snapped tips."),
                ("NOISE", "WEAR EARMUFFS", "Hammering anvil spikes sharp decibels in a shed."),
            ),
        ),
        ShortBeat(
            beat_id=5,
            layout="hook_hero",
            badge="SHED TAKEAWAY",
            headline="MATCH TOOL TO FASTENER",
            narration="So save the hammering for long structural screws, and you'll stop",
            caption="Drill for holes & finesse; impact for long timber & tough bolts.",
            accent_hex="#F59E0B",
            checklist=(
                ("FINESSE", "Use the drill driver + clutch for cabinetry and soft timber."),
                ("MUSCLE", "Switch to the impact driver for 75mm+ framing and decking."),
            ),
        ),
    ),
)

WEEK1_SHORTS: tuple[ShortSpec, ...] = (
    SHORT_1_SOCKETS,
    SHORT_2_TORQUE,
    SHORT_3_IMPACT_VS_DRILL,
)
