Experience ranges used their upper bound, so eligible fresher jobs were lost.
City aliases were case-sensitive and city values were not trimmed.
Duplicate identity compared raw company, title, and city strings.
Experience parsing now reads explicit lower bounds and returns None when unclear.
City normalization trims whitespace and applies aliases case-insensitively.
Dedupe normalizes company, title, and canonical city; it keeps first records.
Malformed job rows are skipped, and feed generation copies before normalizing.
Added regression tests for parsing, normalization, dedupe, eligibility, and safety.
No source job records were changed or discarded from data/jobs.json.
