# Afet Rehberi

**GitHub About description:** Offline-first disaster preparedness and basic first-aid guide in 10 languages, with SOS and emergency tools.

**Topics:** `disaster-preparedness` `first-aid` `offline` `pwa` `multilingual` `emergency` `github-pages`

- **Live site:** https://syl-programming-language.github.io/afet-rehberi/
- **Prepared by:** Mustafa SOYLU
- **License:** MIT License

## About

Afet Rehberi is a mobile-first, OLED-black, multilingual guide for disaster readiness and basic first aid. Its interface, styles, guidance, illustrations, and tools are contained in [`index.html`](./index.html), which can be downloaded and opened locally without a network connection. The optional PWA install and first-visit offline cache use [`manifest.json`](./manifest.json) and [`sw.js`](./sw.js).

Available languages: Turkish, English, Arabic (RTL), Spanish, Portuguese, Russian, Chinese, German, French, and Japanese. The language selector changes the interface and searchable cards immediately.

The guide includes earthquake, flood, fire, landslide, CPR, bleeding, choking, burns, and fractures; SOS audio and screen signals; a CPR pace guide; a breathing exercise; and a locally stored emergency-kit checklist.

## Safety

Content is for general education and is not a substitute for professional training, emergency medical care, or official local instructions. Emergency numbers and recommended actions vary by location. Contact local emergency services when possible, follow the operator's directions, and do not enter a hazardous area. The audio and screen signals depend on device capabilities and are not guaranteed to alert rescuers.

## Development and validation

Run the built-in checks with:

```sh
python3 tests/validate.py
```

The check validates the HTML structure and inline JavaScript syntax (when Node.js is available), translations, metadata, and PWA assets. GitHub Pages deployment is configured by [`.github/workflows/pages.yml`](./.github/workflows/pages.yml) for pushes to `main`. A repository administrator must enable **Settings → Pages → Build and deployment → Source: GitHub Actions** once; the workflow token cannot change this repository setting.
