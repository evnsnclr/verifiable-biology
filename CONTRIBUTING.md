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

## Publish a dated version

For maintainers, `v1.3.0` and `VB-007` below are examples. Choose an unused version. Review the staged diff and every file in the commit, including its history, before sending any work to the public repository. A push to a public branch discloses its contents immediately.

1. Commit the approved files. From a clean, full clone, prepare a snapshot locally.

   ```sh
   python3 -I scripts/release.py prepare v1.3.0
   ```

2. Inspect the ZIP and `SHA256SUMS` under `build/release/v1.3.0/`. The archive includes the complete committed tree. Confirm that the public commit matches the printed hash and that its catalog check passed.
3. [Draft a GitHub release](https://github.com/evnsnclr/verifiable-biology/releases/new) for that exact commit. Attach both files before publishing. State the changed IDs, claims, credit, limitations and review status. Keep earlier releases available. A correction gets a new version.
4. After publication, from that same checkout, record only the new or revised IDs. The checker fetches the public timestamp, commit and assets. It compares the downloaded ZIP with the prepared file and the Git tree before updating the local ledger.

   ```sh
   python3 -I scripts/release.py record v1.3.0 VB-007
   python3 -I scripts/catalog.py --write
   python3 -I scripts/catalog.py --check
   git diff
   ```

5. Inspect the new entry in `releases.json`, the history and the citation on the generated page. Commit and push the ledger and regenerated indexes. Confirm the [live catalog](https://evnsnclr.github.io/verifiable-biology/) links to the correct source. The ledger commit follows the release because GitHub supplies the time on publication.

The scripts cannot publish a release. See [verification](docs/verification.md) for the read-only download check.

## Corrections

Open a [public issue](https://github.com/evnsnclr/verifiable-biology/issues) with the result ID, exact version and evidence. Do not put sensitive information in an issue. Mark a disputed conclusion prominently while it is being checked. Correct, supersede or withdraw it in a new commit, retaining the old record, the reason, and links between versions. Document newly discovered priority or credit even when the mathematical claim is unchanged.
