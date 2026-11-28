## What changed
<!-- Added / updated / removed which packages? -->

## Checklist
- [ ] `download` is a direct, tag-pinned release `.zip` (not a repository or release page, not `releases/latest`)
- [ ] The app runs on the TrimUI **stock OS** (not only CrossMix, NextUI or another custom firmware)
- [ ] `sha256` and `size` are set (`python3 scripts/add_package.py` fills them in)
- [ ] The project's license allows linking to it; icons of unlicensed projects are linked, not copied into `icons/`
- [ ] `python3 scripts/validate.py --deep` passes
