"""Draft translations of public IVEEM content, generated locally on a CI runner.

This command never edits the public catalogue or deploys a translation.
A reviewer must verify terminology, numbers, omissions and legal/scientific meaning.
"""
import argparse
import collections
import json
import os
import pathlib
import re

MODEL = "facebook/m2m100_418M"
REVISION = "55c2e61bbf05dfb8d7abccdc3fae6fc8512fd636"
LOCALES = ("en", "es", "fr", "zh", "hi", "ar", "bn", "id", "ur")
NUMBERS = re.compile(r"\d+(?:[.,]\d+)*")
TOKENS = re.compile(r"\b(?:IVEEM|CP|FF|BSOF|DEXT|HHI|CNAE|ECI|VAF|SOF|IEXP|ESE|RAIS|IBGE|UEPG|SICONFI|FINBRA|BCB|PIB|GDP|IPCA|FOB|RT|RC)\b")
SLOTS = re.compile(r"\{\d+\}")

def invariants(source, target):
    if not target.strip():
        return "empty"
    if collections.Counter(NUMBERS.findall(source)) != collections.Counter(NUMBERS.findall(target)):
        return "numeric_tokens_changed"
    if collections.Counter(SLOTS.findall(source)) != collections.Counter(SLOTS.findall(target)):
        return "placeholders_changed"
    # Preserve project-specific identifiers. GDP is the legitimate English translation of PIB.
    def ids(text):
        return collections.Counter("GDP" if m == "PIB" else m for m in TOKENS.findall(text))
    if ids(source) != ids(target):
        return "scientific_tokens_changed"
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--locale", choices=LOCALES, required=True)
    ap.add_argument("--limit", type=int, default=0, help="Optional sample limit; 0 processes all missing candidates.")
    args = ap.parse_args()
    inventory = json.loads(pathlib.Path("i18n-review/inventory.json").read_text(encoding="utf-8"))
    catalog_locale = "en-US" if args.locale == "en" else args.locale
    missing = [r for r in inventory["rows"] if not r["existing"].get(catalog_locale)]
    # Prefer visible content, then knowledge base, then internal candidates.
    missing.sort(key=lambda r: (not any(t in ("html", "attribute") for t in r["types"]), not any(t == "marie" for t in r["types"]), r["key"]))
    if args.limit:
        missing = missing[:args.limit]
    import torch
    from transformers import M2M100ForConditionalGeneration, M2M100Tokenizer
    torch.set_num_threads(min(4, os.cpu_count() or 1))
    tokenizer = M2M100Tokenizer.from_pretrained(MODEL, revision=REVISION, src_lang="pt", trust_remote_code=False)
    model = M2M100ForConditionalGeneration.from_pretrained(MODEL, revision=REVISION, trust_remote_code=False).eval()
    results = {"schema": 1, "status": "DRAFT_REQUIRES_REVIEW", "model": MODEL, "revision": REVISION, "source_language": "pt", "target_language": args.locale, "candidate_count": len(missing), "accepted": [], "rejected": []}
    output = pathlib.Path(f"i18n-review/drafts-{args.locale}.json")
    def save():
        output.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    save()
    for offset in range(0, len(missing), 8):
        group = missing[offset:offset+8]
        usable = []
        for r in group:
            ids = tokenizer(r["key"], add_special_tokens=True)["input_ids"]
            if len(ids)>512:
                results["rejected"].append({"key":r["key"],"reason":"long_text_requires_segmentation"})
            else:
                usable.append(r)
        if usable:
            keys = [r["key"] for r in usable]
            inputs = tokenizer(keys, return_tensors="pt", padding=True, truncation=False)
            maximum = min(768, max(64, int(inputs["input_ids"].shape[1])*2+32))
            with torch.inference_mode():
                generated = model.generate(**inputs, forced_bos_token_id=tokenizer.get_lang_id(args.locale), max_new_tokens=maximum, num_beams=1, do_sample=False)
            texts = tokenizer.batch_decode(generated, skip_special_tokens=True)
            for r, sequence, translated in zip(usable, generated, texts):
                source = r["key"]
                reason = invariants(source, translated)
                if int(sequence[-1]) not in (tokenizer.eos_token_id, tokenizer.pad_token_id):
                    reason = "generation_may_be_truncated"
                item = {"key": source, "translation": translated, "types": r["types"], "sources": r["sources"]}
                if reason:
                    results["rejected"].append({**item, "reason":reason})
                else:
                    results["accepted"].append(item)
        save()
        if offset % 80 == 0:
            print(f"{args.locale}: {min(offset+8,len(missing))}/{len(missing)} candidates",flush=True)
    print(f"{args.locale}: {len(results['accepted'])} drafts passed token checks; {len(results['rejected'])} require correction. All drafts still require linguistic/scientific review.",flush=True)

if __name__ == "__main__":
    main()
