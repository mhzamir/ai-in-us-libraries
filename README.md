# AI in US Libraries: a curated case dataset

A small, source-checked dataset of 19 completed and active projects that use artificial intelligence in US libraries: public, academic, state, national and school library work. Each case is tagged with one of six AI use areas and links to the source it came from.

This repository supports ongoing work on a scoping review of AI in US libraries. It is a curated starting list, not a systematic sample.

![Cases by AI use area](figures/cases_by_area.png)

## The six AI use areas

| Area | What it covers |
|---|---|
| AI literacy and civic engagement | Libraries teaching patrons and staff what AI is, where it helps and where it harms |
| Policy and governance | Guidance on ethical, human-centered AI use, vendor review, privacy and accountability |
| Discovery and reference agents | Chatbots and AI agents connected to catalogs, FAQs, archives and library systems |
| Metadata and cataloging automation | Machine-generated description for backlogs, images, e-books, posters, music and digital collections |
| Accessibility | Alt text, transcription and image description at scale |
| Workforce development | Training librarians to build and evaluate AI, not only use it |

No case in this release falls under policy and governance. That area is represented by guidance documents rather than projects, such as the ALA *Guidance on the Use of Artificial Intelligence in Libraries* (2026), listed in `data/references.csv`.

## Summary

| AI use area | Cases | Verified | Partly verified | Unverified |
|---|---:|---:|---:|---:|
| AI literacy and civic engagement | 6 | 6 | 0 | 0 |
| Policy and governance | 0 | 0 | 0 | 0 |
| Discovery and reference agents | 4 | 2 | 1 | 1 |
| Metadata and cataloging automation | 4 | 2 | 2 | 0 |
| Accessibility | 1 | 1 | 0 | 0 |
| Workforce development | 4 | 4 | 0 | 0 |
| **All** | **19** | 15 | 3 | 1 |

## More views of the data

All charts are built from the 19 rows in `data/cases.csv` by `scripts/build.py`.

![AI use area by library type](figures/area_by_library_type.png)

![Cases by library type](figures/cases_by_library_type.png)

![States named in the cases](figures/cases_by_state.png)

![Cases by funder](figures/cases_by_funder.png)

![Cases by start year](figures/cases_by_year.png)

![Dollar amounts named in sources](figures/funding_amounts.png)

## Files

| File | Contents |
|---|---|
| `data/cases.csv` | The dataset, one row per case |
| `data/cases.json` | The same data as JSON, built by the script |
| `data/references.csv` | Bibliography for all sources, with the result of each link check |
| `figures/*.png` | Charts: use area, library type, states, funder, start year, area by library type, dollar amounts |
| `figures/area_by_library_type.csv` | Counts behind the area by library type matrix |
| `figures/summary_table.md` | The summary table above |
| `scripts/build.py` | Rebuilds the JSON, table and charts from the CSV |

## Columns in `cases.csv`

| Column | Meaning |
|---|---|
| `case_id` | Stable ID (C01 to C19) |
| `title` | Short project name |
| `institutions` | Lead and partner organizations, separated by semicolons |
| `states` | Two-letter state codes, or `National` |
| `library_type` | Public, Academic, State, National or School |
| `ai_area` | Primary AI use area (one of the six above) |
| `secondary_area` | Optional second area |
| `description` | One or two sentences, paraphrased from the source |
| `year` | Year or span stated in the source, or taken from an IMLS log number (for example `-26` means FY2026). Blank when the source gives none |
| `funder` | Funder named in the source |
| `amount_usd` | Dollar amount named in the source, with no formatting |
| `amount_note` | Whether the amount was requested or awarded, and any caveats |
| `report_ref` | Reference number in `references.csv` |
| `source_url` | The page the case was checked against |
| `source_type` | Kind of source (grant proposal, library news, peer-reviewed article and so on) |
| `verification` | `verified`, `partly verified` or `unverified` (see below) |
| `verification_note` | What was and was not confirmed |
| `checked_on` | Date the source was checked |

## How cases were checked

Each case was checked on December 22, 2026 against its source page.

- **verified**: the source page loaded and confirmed the details in the row.
- **partly verified**: the source confirmed the project but not every figure. Unconfirmed figures are left out of the row and named in `verification_note`.
- **unverified**: the source could not be read automatically. The row repeats the published description and should be checked by hand.

Three cases (C08, C18, C19) rest on a secondary summary of an IMLS announcement rather than on imls.gov. State codes were assigned from each institution's location. Grant amounts from IMLS proposal documents may be requested amounts rather than final awards; `amount_note` says which.

## Rebuild

```bash
pip install pandas matplotlib
python scripts/build.py
```

## How to cite

Zamir, H. (2026). *AI in US Libraries: a curated case dataset* (Version 1.0) [Data set]. GitHub. https://github.com/mhzamir/ai-in-us-libraries

See `CITATION.cff` for a machine-readable citation.

## Credits

Case descriptions are paraphrased from the sources listed in `data/references.csv`; credit for each project belongs to the institutions named. The case list and the six-area framework come from the report *Artificial Intelligence and Libraries in the USA: Trustworthy Sources, Done Cases, and Opportunities* (December 2026).

## License

Data and documentation: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code in `scripts/`: MIT. See `LICENSE`.

## Contributing

Corrections and new cases are welcome through an issue or pull request. Please include a public source link for every fact.
