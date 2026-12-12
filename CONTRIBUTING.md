# Adding or correcting a result

One folder corresponds to one question under a stated model or population. Keep the same identifier when a bound improves. Cite the older version and record which endpoint changed. Use a separate identifier for a different model, endpoint or research question.

1. Search the literature, preprints, relevant repositories and pending submissions for the exact claim. Match normalization, units, hypotheses and rounding. Record the strongest comparison you found and what you contributed.
2. Write a short result page. Include the question, precise claim, boundary of the claim, argument, reproduction commands, expected output, failure tests, credits and review status. Name the tools used and what they did.
3. Put the smallest reproducible material you can share in `results/<slug>/evidence/`. Use the [record template](docs/result-template.json) for `result.json`. Choose the next unused VB number. Include permanent links to prior work and dated public events. Leave the event list empty until there is a public record.
4. For empirical work, describe the sampling frame, inclusion rules, exact outcome, comparison, data version, uncertainty, exclusions and any exploration before evaluation. State whether validation used a held-out dataset or an independent cohort. Use a lawful access procedure and a synthetic example for restricted inputs. Never publish participant-level data, credentials or confidential reviews.
5. Reproduce the result from a clean copy. Document what the checker leaves to the reader. Bind each review to its exact files. A change to the evidence requires a fresh review. Have the credited contributors check attribution and redistribution terms before publishing.
6. From the root, run the commands below with your slug. Inspect every file listed by the first command before accepting the manifest.

```sh
find results/your-slug/evidence -type f
python3 -I scripts/catalog.py --seal your-slug
python3 -I scripts/catalog.py --write
python3 -I scripts/catalog.py --check
```

The default check is offline. It never runs a candidate. Maintain separate records for paper arguments, code replays, independent reviews and upstream decisions. Avoid claims of being first on the basis of a timestamp.

## Corrections

Open a [public issue](https://github.com/evnsnclr/verifiable-biology/issues) with the result ID, exact version and evidence. Do not put sensitive information in an issue. Mark a disputed conclusion prominently while it is being checked. Correct, supersede or withdraw it in a new commit, retaining the old record, the reason, and links between versions. Document newly discovered priority or credit even when the mathematical claim is unchanged.
