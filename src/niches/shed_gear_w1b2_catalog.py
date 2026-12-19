"""Week 1 Batch 2 Shorts catalog for Shed Gear AU (@ShedGearAU).

Zero topic overlap with Batch 1 (sockets, torque wrenches, impact vs drill).
All 3 Shorts carry:
- 5 distinct visual beats per Short (4-6s pattern interrupts), concrete tool specs,
  Aussie shed-mate conversational rhythm, and clean loop bridges
- Distinct per-Short visual accent themes and procedural technical schematics
- Verified live Amazon AU search links tagged mp2-shed-22 + plain-English disclosure
- Approve-first lock (visibility='private') and regulated-work safety disclaimers
"""

from __future__ import annotations

from niches.shed_gear_au import (
    AFFILIATE_DISCLOSURE,
    AFFILIATE_URLS,
    ShortBeat,
    ShortSpec,
)
from niches.shed_gear_pipeline import V3ShortPlan

WORKSHOP_DISCLAIMER = (
    "General workshop information only. Wear eye protection and follow tool manufacturer "
    "safety instructions; use a licensed tradesperson where required."
)

ELECTRICAL_DISCLAIMER = (
    "General 12V automotive and safety information only. In Australia, fixed 240V mains "
    "electrical work must only be carried out by a licensed electrician."
)

SHORT_04_DRILL_BITS = V3ShortPlan(
    spec=ShortSpec(
        slug="shed_gear_au_w1b2_s04_drill_bits",
        topic="HSS vs Cobalt vs Titanium Drill Bits",
        title="HSS vs Cobalt vs Titanium Drill Bits: What Lasts Longer",
        description=(
            "Snapping or bluing drill bits in steel? Here is why thin titanium nitride coating "
            "disappears after one resharpen, while M35 5% cobalt alloy stays hard right through "
            "the core for stainless steel and tough shed metalwork.\n\n"
            f"M35 cobalt metric drill sets: {AFFILIATE_URLS['shed_gear_au_w1b2_s04_drill_bits']}\n"
            f"{AFFILIATE_DISCLOSURE}\n"
            f"{WORKSHOP_DISCLAIMER}\n\n"
            "#Shorts #DIYAustralia #Metalworking #DrillBits #ShedGearAU"
        ),
        hashtags=("#Shorts", "#DIYAustralia", "#Metalworking", "#DrillBits", "#ShedGearAU"),
        pinned_comment=(
            "Drilling stainless or tough steel in the shed? Browse M35 5% cobalt metric drill sets here: "
            f"{AFFILIATE_URLS['shed_gear_au_w1b2_s04_drill_bits']} "
            f"({AFFILIATE_DISCLOSURE})"
        ),
        affiliate_url=AFFILIATE_URLS["shed_gear_au_w1b2_s04_drill_bits"],
        safety_disclaimer=WORKSHOP_DISCLAIMER,
        loop_bridge_note="Ends on avoiding coated bits, looping back into Beat 1's shiny gold titanium bit hook.",
        visibility="private",
        beats=(
            ShortBeat(
                beat_id=1,
                layout="hook_hero",
                badge="METALWORK",
                headline="STOP BURNING GOLD DRILL BITS",
                caption="Gold TiN is only a thin surface coat.",
                checklist=(
                    ("Common Trap", "Gold TiN is only a thin surface skin"),
                    ("First Resharpen", "Coating grinds straight off the tip"),
                    ("Core Truth", "Plain HSS sits underneath that gold finish"),
                ),
                narration=(
                    "That shiny gold titanium drill bit is only coated on the outside. "
                    "The moment you overheat it or touch a grinder to the tip, you are left with plain steel."
                ),
            ),
            ShortBeat(
                beat_id=2,
                layout="side_by_side",
                badge="ALLOY SPEC",
                headline="HSS VS TiN VS M35 COBALT",
                caption="M35 is 5% cobalt alloyed right through.",
                checklist=(
                    ("Standard HSS", "Fine for timber and mild steel"),
                    ("M35 Cobalt", "5% cobalt alloyed right through"),
                ),
                narration=(
                    "Standard HSS bits handle timber and mild steel fine, while titanium nitride only cuts friction until the coat wears off."
                ),
            ),
            ShortBeat(
                beat_id=3,
                layout="stat_grid",
                badge="THROUGH-HARD",
                headline="WHY M35 SURVIVES REGRINDING",
                caption="5% cobalt alloy stays hard right through.",
                checklist=(
                    ("M35 Alloy", "5% cobalt mixed through the entire bit"),
                    ("Resharpening", "Grind a fresh tip without losing heat rating"),
                    ("Best Match", "Stainless steel, hardened bolts, and brackets"),
                ),
                narration=(
                    "M35 cobalt mixes five percent cobalt right through the steel, so it stays heat-resistant even after you resharpen it."
                ),
            ),
            ShortBeat(
                beat_id=4,
                layout="stat_grid",
                badge="HEAT & RPM",
                headline="SLOW RPM SAVES EVERY BIT",
                caption="Low RPM + firm feed + cutting oil.",
                checklist=(
                    ("Stainless Steel", "Work-hardens fast if spun dry at high RPM"),
                    ("Golden Rule", "Low RPM, firm pressure, and cutting oil"),
                ),
                narration=(
                    "Stainless steel work-hardens fast when a bit spins dry at full trigger. "
                    "Drop your drill to low RPM, keep steady feed pressure, and add a dab of cutting oil."
                ),
            ),
            ShortBeat(
                beat_id=5,
                layout="checklist",
                badge="SHED VERDICT",
                headline="BUY M35 ONCE, SHARPEN OFTEN",
                caption="135-degree split-point M35 metric set.",
                checklist=(
                    ("Best Upgrade", "135-degree split-point M35 metric set"),
                    ("Why It Wins", "Starts cleanly without walking on steel"),
                    ("Long Term", "Resharpen it again and keep full hardness"),
                ),
                narration=(
                    "Grab a 135-degree split-point M35 cobalt metric set for garage steel jobs, "
                    "and you will never waste cash on a coated bit again."
                ),
            ),
        ),
    ),
    theme_key="amber_workshop",
    beat_diagrams=("spec_cards", "drill_bits_3up", "spec_cards", "drill_heat_bars", "spec_cards"),
)

SHORT_05_SPANNERS = V3ShortPlan(
    spec=ShortSpec(
        slug="shed_gear_au_w1b2_s05_spanners",
        topic="Ratcheting vs Standard vs Flare-Nut Spanners",
        title="Ratcheting vs Flare-Nut Spanners: Save Rounded Nuts",
        description=(
            "Know which spanner to grab before you strip a soft brake fitting or bust a ratchet "
            "pawl. We compare 72-tooth 5-degree ratcheting arcs, standard ring ends for seized "
            "bolts, and 5-flat flare-nut spanners for hydraulic and fuel lines.\n\n"
            f"Metric ratcheting spanner sets: {AFFILIATE_URLS['shed_gear_au_w1b2_s05_spanners']}\n"
            f"{AFFILIATE_DISCLOSURE}\n"
            f"{WORKSHOP_DISCLAIMER}\n\n"
            "#Shorts #DIYAustralia #MechanicsTools #HandTools #ShedGearAU"
        ),
        hashtags=("#Shorts", "#DIYAustralia", "#MechanicsTools", "#HandTools", "#ShedGearAU"),
        pinned_comment=(
            "Upgrading your metric spanner roll? Compare 72-tooth ratcheting spanner sets here: "
            f"{AFFILIATE_URLS['shed_gear_au_w1b2_s05_spanners']} "
            f"({AFFILIATE_DISCLOSURE})"
        ),
        affiliate_url=AFFILIATE_URLS["shed_gear_au_w1b2_s05_spanners"],
        safety_disclaimer=WORKSHOP_DISCLAIMER,
        loop_bridge_note="Ends on keeping fasteners sharp, bridging straight back to Beat 1's stripped brake-nut hook.",
        visibility="private",
        beats=(
            ShortBeat(
                beat_id=1,
                layout="hook_hero",
                badge="SPANNER RULE",
                headline="ONE WRONG SPANNER STRIPS IT",
                caption="Open ends chew soft brass corners fast.",
                checklist=(
                    ("Tight Bays", "Standard open ends need a 30° swing arc"),
                    ("Soft Brass", "Two-flat jaws round brake fittings fast"),
                    ("Smart Swap", "Match the spanner to the job first"),
                ),
                narration=(
                    "One slip with an open-end spanner on a tight brake line nut, "
                    "and a ten-minute shed job turns into a weekend headache."
                ),
            ),
            ShortBeat(
                beat_id=2,
                layout="side_by_side",
                badge="SWING ARC",
                headline="5° RATCHET VS 30° STANDARD",
                caption="72-tooth ratchet needs only 5° swing.",
                checklist=(
                    ("72-Tooth Ratchet", "Only 5° swing arc needed"),
                    ("Standard Open-End", "Needs 30° of clearance per turn"),
                ),
                narration=(
                    "A 72-tooth ratcheting spanner only needs a 5° swing arc, compared to 30° on a standard open end."
                ),
            ),
            ShortBeat(
                beat_id=3,
                layout="stat_grid",
                badge="PAWL PROTECTION",
                headline="NEVER CRACK SEIZED BOLTS",
                caption="Break rusted bolts with a solid ring end.",
                checklist=(
                    ("Ratchet Limit", "Small internal pawl teeth can shear under shock"),
                    ("First Move", "Crack seized fasteners with a solid ring spanner"),
                    ("Speed Step", "Switch to the ratchet end to spin them off"),
                ),
                narration=(
                    "Just never crack a rusted bolt with the ratchet end, or you can shear the internal pawl. "
                    "Break stubborn fasteners loose with a solid ring spanner first."
                ),
            ),
            ShortBeat(
                beat_id=4,
                layout="side_by_side",
                badge="BRAKE & FUEL",
                headline="FLARE-NUT GRIPS 5 FLATS",
                caption="Wraps 5 of 6 flats on soft brass nuts.",
                checklist=(
                    ("Open-End Jaw", "Touches only 2 flats of the hex"),
                    ("Flare-Nut Jaw", "Wraps 5 flats around pipe fittings"),
                ),
                narration=(
                    "And for soft brass brake or fuel unions, always reach for a flare-nut spanner "
                    "that wraps five flats instead of two."
                ),
            ),
            ShortBeat(
                beat_id=5,
                layout="checklist",
                badge="SHED SETUP",
                headline="THREE SPANNERS, ZERO ROUNDING",
                caption="Solid ring + 72-tooth ratchet + flare-nut.",
                checklist=(
                    ("Solid Ring", "Handles high breakaway torque safely"),
                    ("72-Tooth Ratchet", "Fast work in tight engine bays"),
                    ("Flare-Nut", "Protects soft brass brake and fuel lines"),
                ),
                narration=(
                    "Pair a solid ring spanner for breakaway torque with ratcheting and flare-nut sizes, "
                    "and your fasteners stay sharp every time."
                ),
            ),
        ),
    ),
    theme_key="steel_precision",
    beat_diagrams=("spec_cards", "spanner_arc_protractor", "spec_cards", "flare_nut_jaw", "spec_cards"),
)

SHORT_06_MULTIMETER = V3ShortPlan(
    spec=ShortSpec(
        slug="shed_gear_au_w1b2_s06_multimeter",
        topic="Digital Multimeter CAT Ratings & 12V Ute Battery Checks",
        title="Multimeter CAT Ratings & 12V Ute Battery Test Explained",
        description=(
            "Not all multimeters are safe in the shed. Learn what CAT II, CAT III, and CAT IV "
            "ratings and ceramic HRC fuses actually mean, plus the exact DC voltage readings for "
            "a healthy 12V ute battery and charging alternator.\n\n"
            f"CAT III digital multimeters: {AFFILIATE_URLS['shed_gear_au_w1b2_s06_multimeter']}\n"
            f"{AFFILIATE_DISCLOSURE}\n"
            f"{ELECTRICAL_DISCLAIMER}\n\n"
            "#Shorts #DIYAustralia #AutoElectrical #Multimeter #ShedGearAU"
        ),
        hashtags=("#Shorts", "#DIYAustralia", "#AutoElectrical", "#Multimeter", "#ShedGearAU"),
        pinned_comment=(
            "Looking for a properly fused shed meter for 12V auto checks? Browse CAT III digital multimeters here: "
            f"{AFFILIATE_URLS['shed_gear_au_w1b2_s06_multimeter']} "
            f"({AFFILIATE_DISCLOSURE})"
        ),
        affiliate_url=AFFILIATE_URLS["shed_gear_au_w1b2_s06_multimeter"],
        safety_disclaimer=ELECTRICAL_DISCLAIMER,
        loop_bridge_note="Ends on skipping bargain-bin hazards, looping cleanly into Beat 1's cheap multimeter warning.",
        visibility="private",
        beats=(
            ShortBeat(
                beat_id=1,
                layout="hook_hero",
                badge="SAFETY SPEC",
                headline="CHECK CAT RATING BEFORE BUYING",
                caption="Check the CAT rating near the probe jacks.",
                checklist=(
                    ("CAT Rating", "Transient surge protection level"),
                    ("Internal Fuses", "Ceramic HRC fuses stop arc faults"),
                    ("AU Law", "240V mains requires a licensed electrician"),
                ),
                narration=(
                    "Cheap meters can fail dangerously without real surge protection. "
                    "Check the CAT rating near the probe jacks first."
                ),
            ),
            ShortBeat(
                beat_id=2,
                layout="stat_grid",
                badge="CAT TIERS",
                headline="CAT II VS CAT III & HRC FUSES",
                caption="CAT III + ceramic HRC fuses beat glass fuses.",
                checklist=(
                    ("CAT II", "Plug-in bench gear only"),
                    ("CAT III + HRC", "Ceramic sand-filled safety fuses"),
                ),
                narration=(
                    "CAT II is bench gear only, while CAT III handles higher fault energy. "
                    "Always check for ceramic HRC fuses, never glass."
                ),
            ),
            ShortBeat(
                beat_id=3,
                layout="checklist",
                badge="AU SAFETY RULE",
                headline="240V MAINS = LICENSED SPARKY",
                caption="Keep DIY checks strictly to 12V DC systems.",
                checklist=(
                    ("Regulated Work", "Fixed 240V mains work requires a licensed electrician"),
                    ("Safe DIY Lane", "12V ute batteries, trailers, and solar gear"),
                ),
                narration=(
                    "In Australia, always leave fixed 240V mains work to a licensed electrician, "
                    "and keep DIY testing to safe 12V gear."
                ),
            ),
            ShortBeat(
                beat_id=4,
                layout="stat_grid",
                badge="12V UTE CHECK",
                headline="12.6V RESTING VS 14.2V RUNNING",
                caption="12.6V resting, 13.8-14.4V alternator charge.",
                checklist=(
                    ("Engine Off", "12.6V healthy, under 12.2V weak"),
                    ("Engine Idling", "13.8V to 14.4V alternator charge"),
                ),
                narration=(
                    "On a 12V ute battery, set DC volts. "
                    "Healthy resting is 12.6V, under 12.2V is flat, and idling alternators charge at 13.8 to 14.4V."
                ),
            ),
            ShortBeat(
                beat_id=5,
                layout="checklist",
                badge="SHED PICK",
                headline="ONE GOOD METER LASTS YEARS",
                caption="Verified CAT III + ceramic HRC fuses.",
                checklist=(
                    ("Buy Once", "Verified CAT III + ceramic HRC fuses"),
                    ("Everyday Win", "Fast 12V battery and trailer fault checks"),
                    ("Stay Legal", "Leave all 240V mains to a licensed sparky"),
                ),
                narration=(
                    "Pick a properly fused CAT III meter for reliable 12V battery and trailer checks, "
                    "and skip the bargain-bin hazards."
                ),
            ),
        ),
    ),
    theme_key="highvis_electrical",
    beat_diagrams=("spec_cards", "multimeter_cat_tiers", "spec_cards", "ute_battery_meter", "spec_cards"),
)

WEEK1_BATCH2_PLANS: tuple[V3ShortPlan, ...] = (
    SHORT_04_DRILL_BITS,
    SHORT_05_SPANNERS,
    SHORT_06_MULTIMETER,
)
