# NPK Calculator

An OWL app for Omalauncher that calculates fertilizer mixes, target ppm values, area application rates and stock dilutions.

## Features

- N-P-K and micronutrient calculation
- NPK label parsing
- Target ppm planning
- Tank mix and area-rate calculations
- Stock solution dilution
- Fertilizer and threshold reference data

## Install

Copy `npk.owl` into the Omalauncher widgets directory:

```bash
cp npk.owl ~/.config/omalauncher/widgets/npk.owl
owl-check ~/.config/omalauncher/widgets/npk.owl
```

On Omalauncher, open the app drawer and launch **NPK calculator**.

## Files

- `npk.owl` - the app source
- `data/fertilizers_db.json` - fertilizer reference data
- `data/thresholds.json` - nutrient target thresholds
- `preview.png` - app preview image

## Disclaimer

Calculated values are estimates. Always verify fertilizer labels, local water analysis and crop requirements before use.
