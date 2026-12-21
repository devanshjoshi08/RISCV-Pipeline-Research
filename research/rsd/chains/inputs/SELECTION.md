# Reserved validation members

Select the **second regular file in archive order** from each public [CBP 2025 archive](https://zenodo.org/records/15883615), in order int, fp, media, compress, infra, web. The earlier two regions both used the first regular member of each archive. The ordinal fixes the choice even if archive order is nonnumeric. Require a distinct gzip member, a valid tar header and the first 2,400,000 complete architectural records including 400,000 for warm-up. Repack only that prefix. Verify against both the unmodified CBP reader and the independent decoder in [external](../../external/reader.md). Reject a duplicate record stream, a short member or a failed check and report any inaccessible inputs. No replacements or performance-based selection. Separate members need not be statistically independent workloads.

Use cached prefixes first and bounded public byte ranges, stopping before 450,000,000 new bytes. No predictors or scoring in extraction.

After inspecting six 64 KiB XZ tails and before acquiring any new member data, the transfer budget was increased to 950,000,000 new bytes. Each index contains a single block. A contiguous download to the second tar member was estimated to take ~650 MB including compress. The same ordinal and inclusion rules remain fixed.

The completed transfer stayed within that amendment. Across 43 non-overlapping archive ranges, 831,393,216 unique bytes comprise 831,000,000 prefix bytes and 393,216 tail bytes. We reused 173,829,120 prefix bytes and obtained 657,564,096 additional unique archive bytes. No other members were substituted.
