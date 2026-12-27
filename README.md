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

## Android APK

The repository includes an Android application in `android/`. Its interface is a local WebView, while the calculator and label-parsing logic runs in embedded Python through Chaquopy. Calculations work offline; composition lookup needs an internet connection and applies a result only when a readable NPK analysis is found.

- Mix calculations for NPK and B, Cu, Fe, Mn, Mo and Zn, including elemental P/K and estimated EC.
- Parse NPK labels, search compositions online, and save/edit up to 10 fertilizer presets.
- Calculate target ppm, application rates with m²/ha and g/m²/kg/ha conversions, and stock dilution.
- Save a product-dose reminder and retain calculator inputs on the device.
- Open the built-in calculation guide.

- The APK is built automatically by GitHub Actions for every push to `main`.
- Download the latest debug APK from the repository's Actions artifacts or Android release.
- The signed/public Play Store release will require a release keystore and Play Console credentials.
