# Grill-my-chart question examples

These are **generic templates**. Instantiate each one with the **actual field names, marks, encodings, filters, and claim** of the chart in front of you. Replace placeholders like “this score”, “the grouping variable”, or “your audience” with concrete terms from the spec — never assume a particular dataset unless the user supplied it.

**Reference framework:** Tamara Munzner, *Visualization Analysis and Design*, ch. 5 (“Marks and Channels”) — expressiveness (match attribute type to channel kind: magnitude channels for ordered/quants, identity channels for categorical), effectiveness (prefer more accurate channels first), discriminability, separable vs integral channels, and popout.

**Not a checklist.** Ask one adapted question per turn.

## Intent (card and alignment)

1. **What is the objective of this chart?** *(Card — opening; before any spec; answer decides EXPLORE vs COMMUNICATE.)*
2. What is the **one sentence message** for **your audience**? *(COMMUNICATE — card building or check)*
3. Which **comparison** on the card is supposed to carry that message — is it the easiest read in this view?
4. What **evidence would contradict** the message — would this chart make that visible or bury it?
5. What **question** are you trying to answer with this view? *(EXPLORE — card building)*
6. What do you **expect to see**, and what would **surprise** you? *(EXPLORE — card building)*

*(Card field — after mode-specific fields; not post-card grilling.)*

7. Was the **briefing ambiguous** enough that you should **sketch two variants** — and how would each align with the rest of your card? *(Both modes.)*

## Axes and scales

1. What quantity is on the vertical axis, and is it a count, a proportion, or something else?
2. If this is a bar chart, where does the y-axis start, and what would change if it started at zero?
3. Why did you choose this sort order on the x-axis — alphabetical, magnitude, or domain knowledge?
4. The axis title says “percent” — percent of what **denominator**?
5. Would a reader know whether these marks are comparable in **sample size**?
6. You truncated the axis domain — what story becomes easier to tell, and what becomes harder to see?
7. Is a log scale doing work here, or would most readers misread it as linear?
8. For this time field, are you showing calendar time or something derived before it reached the spec?

## Mark and view choice

9. Why this mark instead of a dot, range, or line mark for these estimates?
10. Could a table communicate this more honestly with less ink?
12. You used a heatmap — what does each cell mean in terms of underlying row counts?
13. Would faceting clarify or duplicate the same comparison?
14. Is this map showing rates or raw counts, and is that appropriate for small areas?
15. Why show every level of **the grouping variable** instead of filtering to groups you would defend in front of **your audience**?

## Color

16. What variable is color encoding, separate from position?
17. If two channels both use a green→red or “good→bad” ramp, how does a reader map color to meaning here?
18. How many distinct hues appear, and does the legend stay readable at presentation size?
19. Would this still work for a reader with deuteranopia?
20. You colored marks by **the categories** — is that variable ordered, nominal, or a score disguised as nominal?

## Claim and audience

21. What counter-argument would you expect from a skeptical member of **your audience**?
22. Does the title state a finding or only describe the data?
23. If coverage or bias in the source data is uneven, which groups might be overrepresented in this view?
24. What would you say if someone asks “compared to what?”
25. Are you implying causation anywhere the data only supports association?

## Data preparation

26. How many rows entered this chart after filters?
27. Which units were excluded by the filter, and are they still in **the denominator**?
28. You ranked groups — did any fall below a minimum **n** you would stand behind?
29. Was aggregation done outside the spec (e.g. in pandas), and can you still trace **n per mark**?
30. Could the same entity appear more than once in the aggregated view?
31. What happened to missing values for the encoded fields?
32. For **the categories** built from text or tags, which rule defined membership?

## Grammar of graphics / Altair

33. You declared this field `:Q` — is it truly quantitative or an ordered grade?
34. Could `transform_aggregate` (or similar) in the spec replace an opaque pre-chart aggregation?
35. Why encode on x vs y — which channel carries the comparison you care about?
36. Does this `layer` add information or duplicate the same encoding?
37. What does the brush or selection change in the linked view?
38. If you removed the selection param, would anything break?
39. Are facet headers repeating information already in the legend?
40. Would `transform_joinaggregate` keep denominators visible for percent marks?

## Marks and channels (Munzner, ch. 5)

41. For this **ordered** attribute, why use hue, saturation, or area instead of **position on a common scale** or **aligned length**?
42. For this **categorical** attribute, why use length, area, or angle instead of **spatial region** or **hue**?
43. How many distinguishable steps do you expect on the channel that carries the main comparison — is that within what that channel supports (**discriminability**)?
44. Must the reader **integrate** two channels (e.g. color and size) to answer the question, or can each comparison be read from **separable** encodings?
45. You used **area** or **angle** for magnitude — how precise do you expect estimates to be compared with a bar or dot on a shared scale?
46. Does **popout** (highlight color, thicker stroke, motion) draw attention to the right marks, or compete with the primary encoding?
47. Which pairs of encodings here are **integral** (read as one bundle) versus **separable** — and does that match the task?
