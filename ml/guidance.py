"""Weekly cultivation guidance. GENERAL stage-based templates - verify/replace with crop- and region-specific
advice from your state agriculture university / KVK before real use (Module 4: 'verified knowledge database')."""
DURATION_WEEKS = {"Rice": 16, "Maize": 14, "Chickpea": 16, "Cotton": 24, "Banana": 48, "Mango": 20, "Lentil": 16, "Coffee": 20}
STAGES = [(0.00, "Land preparation & sowing", "Prepare the field, ensure drainage, sow certified seed at the recommended spacing."),
          (0.10, "Germination", "Check emergence; gap-fill where seedlings failed; keep soil moist, not waterlogged."),
          (0.25, "Early vegetative growth", "Weed the field and apply the first split of fertilizer as per your soil report."),
          (0.45, "Active vegetative growth", "Irrigate on schedule, remove weeds, scout leaves for pests and disease."),
          (0.65, "Flowering / reproductive stage", "Avoid water stress; avoid spraying during flowering unless pest pressure is high."),
          (0.85, "Grain / fruit development", "Maintain moisture, monitor pests, reduce nitrogen; plan labour and storage."),
          (1.00, "Maturity & harvest", "Harvest at physiological maturity; dry produce properly and record quantity for listing.")]
def crop_weeks(crop): return DURATION_WEEKS.get(crop.title(), 16)
def weekly_guidance(crop, week, total, prev_input=None):
    frac = (week - 1) / max(total - 1, 1)
    stage = [s for s in STAGES if frac >= s[0]][-1] if week < total else STAGES[-1]
    tips = [stage[2]]
    if prev_input:
        if prev_input.get("pest_observation"): tips.append(f"Last week you reported: '{prev_input['pest_observation']}'. Re-inspect those plants and consult your agent/KVK before spraying.")
        if (prev_input.get("condition") or "").lower() in ("poor", "bad", "weak", "stressed"): tips.append("Crop condition was poor last week: check water, nutrients and roots; upload photos for agent review.")
        if prev_input.get("watering"): tips.append(f"Previous watering: {prev_input['watering']}. Adjust to soil moisture and rainfall.")
    return {"week": week, "stage": stage[1], "activities": tips}
