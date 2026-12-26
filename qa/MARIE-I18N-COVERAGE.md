# Marie: internationalization coverage

This report measures native source-catalog coverage, not independent linguistic certification or open-ended conversational accuracy.

- Original specialized records: 257 (163 repertoire, 94 defense).
- Original public FAQ: 100.
- Distinct normalized original formulations (including aliases): 1001.
- All 257 specialized canonical question/answer records and all 100 public FAQ are now available in each non-original locale. The GitHub Actions local coverage audit for commit `c605c30adb2603df662d6d6b18b0a6d9bd7d3858` found 357 exact canonical matches and zero missing or ambiguous canonical records per locale.
- After the canonical audit above, 50 of 645 original alias entries (defense B51–B70) were added explicitly to each locale catalog, including terms legitimately unchanged across languages. 595 entries per locale still need localization. The JSON below is the historical canonical audit, not the post-alias audit. The updated audit distinguishes explicit catalog coverage from exact or ambiguous matches; consult its latest workflow logs. The browser translator is an optional local fallback, not a guarantee of native matching.

```json
{
  "pt-PT": {
    "faq": 100,
    "specialized": 257,
    "exact": 357,
    "ambiguous": 0,
    "missing": 0,
    "translatedAliases": 0,
    "aliasTotal": 645
  },
  "en-US": {
    "faq": 100,
    "specialized": 257,
    "exact": 357,
    "ambiguous": 0,
    "missing": 0,
    "translatedAliases": 0,
    "aliasTotal": 645
  },
  "en-GB": {
    "faq": 100,
    "specialized": 257,
    "exact": 357,
    "ambiguous": 0,
    "missing": 0,
    "translatedAliases": 0,
    "aliasTotal": 645
  },
  "es": {
    "faq": 100,
    "specialized": 257,
    "exact": 357,
    "ambiguous": 0,
    "missing": 0,
    "translatedAliases": 0,
    "aliasTotal": 645
  },
  "fr": {
    "faq": 100,
    "specialized": 257,
    "exact": 357,
    "ambiguous": 0,
    "missing": 0,
    "translatedAliases": 0,
    "aliasTotal": 645
  },
  "zh": {
    "faq": 100,
    "specialized": 257,
    "exact": 357,
    "ambiguous": 0,
    "missing": 0,
    "translatedAliases": 0,
    "aliasTotal": 645
  },
  "hi": {
    "faq": 100,
    "specialized": 257,
    "exact": 357,
    "ambiguous": 0,
    "missing": 0,
    "translatedAliases": 0,
    "aliasTotal": 645
  },
  "ar": {
    "faq": 100,
    "specialized": 257,
    "exact": 357,
    "ambiguous": 0,
    "missing": 0,
    "translatedAliases": 0,
    "aliasTotal": 645
  },
  "bn": {
    "faq": 100,
    "specialized": 257,
    "exact": 357,
    "ambiguous": 0,
    "missing": 0,
    "translatedAliases": 0,
    "aliasTotal": 645
  },
  "id": {
    "faq": 100,
    "specialized": 257,
    "exact": 357,
    "ambiguous": 0,
    "missing": 0,
    "translatedAliases": 0,
    "aliasTotal": 645
  },
  "ur": {
    "faq": 100,
    "specialized": 257,
    "exact": 357,
    "ambiguous": 0,
    "missing": 0,
    "translatedAliases": 0,
    "aliasTotal": 645
  }
}
```

Remaining: localized aliases, regional editorial review, dynamic responses, complete site text audit and browser validation. Do not remove the partial-translation notice on this evidence alone.
