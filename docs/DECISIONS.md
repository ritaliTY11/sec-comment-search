# Decision log

A running note of choices made in this project. Newest first. The reason should be in Rita's own words.

## Template

**Date:** 2026-12-27
**Question:** How to parse MD&A comment
**Options:**
**Choice:**
Step	
1. Clean
	Remove the page header: the standalone date and "Page 2" lines, and the blank line they leave mid-comment.
2. MD&A
    a. The heading contains "Management's Discussion and Analysis", with or without a page number. Only headings count, because the phrase also appears inside some comments.
    b. or it's subsequent comment to an MD&A one that is not preceded by a heading
        Headings: 
            A manually built short list of major headings (that are not MD&A subheadings).
3. Start 	
    A line starts with (1) a number and a period; (2) a wide gap after the period, and (3) a number exactly one higher than the last comment's. 
4. End 
    A comment ends at the first of these: the next comment, a heading, or the closing text ("We remind you...", "In closing..." or "Please contact...")	
        Heading:
        	a. A line at the left edge that starts with a capital letter, a number or a bracket, and 
            b. the line does not end with a period
            c. the next line is not indented, and

**Reason:**
Manually screened 5 letters & tested assumptions.
