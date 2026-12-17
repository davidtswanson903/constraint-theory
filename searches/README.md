<!-- GENERATED from the paper's sources; edit those, not this file. -->
# The searches

Some of the paper's sentences say what a literature holds or lacks: that something was not sought, conceded, named or made, or that a dispute has gone on, or goes on still. Where the works such a sentence cites carry it, the citation is its record. Where they do not carry it alone, the sentence rests on a search, and this folder holds the search's record.

`searches.yaml` lists the searches. Each names the claims it serves, in the paper's words and where each is printed, and its queries. Under `read` it lists each result that bears on a claim, by its OpenAlex identifier, with what the result says that bears on it.

`results.yaml` is what the queries returned when the searches were run, on the day it gives: for each query, the count of works it matched and its first results by relevance, each by its identifier, year, first author and title. Each query ran on OpenAlex's works search with no filter and no year cut, so a reader can run it again there. The counts grow as the index does, and the order of the first results can change with them.
