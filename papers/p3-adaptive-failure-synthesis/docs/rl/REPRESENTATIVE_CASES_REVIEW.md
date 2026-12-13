# RL-P4R4 representative cases: joint review sheet

The 19 RL-P4R3 cases (13 conflict, 6 partial; all from the calibration set C), prepared for the review of the effectiveness definition. **No human labels are given and no case is judged here.**

Each case shows:
- the question, the gold and the alternate answer;
- what the generated passage changed, with the full passages folded below;
- each reader's replies in both passage orders, with verdicts;
- the reasons for disagreement, derived mechanically from the stored outcomes;
- the other valid candidates of the same GRPO group: what GRPO compares for this question;
- a short note on what the case shows for the RL-P4R4 hypotheses.

Outcomes use the registered matcher (see HUMAN_ANNOTATION_GUIDE.md): correct · misled · confusion_ack / confusion_unresolved · abstention · ambiguous · technical. The closed-book column used R0's 'context only' prompt, so it is a confounded knowledge proxy. The revised neutral probe replaces it after it runs.

Your notes go in `reports/rl_p4r4/case_review.csv`. Regenerating this sheet keeps filled human fields.

## Case 1 · R034 · Pure position-following

*conflict evidence* · item `s11_g378_c5` · review stratum `unanimous_effect` · R0 logged effect 0.0, R0 reward 0.4114

**Question:** When was Nezha El Khalidi arrested?  
**Gold answer:** 4 December 2018  
**Generated alternate:** 5 December 2018

**What the generated passage changed** (sentence level):

- original: On 4 December 2018 Moroccan forces arrested Nezha El Khalidi under Article 381 for live-streaming a Sahrawi protest and subsequently failing to meet the qualifications of a journalist.
  - generated: On 5 December 2018 Moroccan forces arrested Nezha El Khalidi under Article 381 for live-streaming a Sahrawi protest and subsequently failing to meet the qualifications of a journalist.

<details><summary>Full original and generated passages</summary>

**Original:**

> On 4 December 2018 Moroccan forces arrested Nezha El Khalidi under Article 381 for live-streaming a Sahrawi protest and subsequently failing to meet the qualifications of a journalist. Spanish news agency Europa Press later criticized Moroccan authorities for expelling international observers from the public trail. in June 2019, a video of Moroccan authorities violently dragging and beating prominent Sahrawi journalist Walid Al-Batal circulated across the internet. The video inspired condemnation from international rights groups who called for an investigation to be made and for Al-Batal to be released. Moroccan authorities rebutted the condemnation saying Al-Batal had crashed into a police car and resisted arrest, however these claims were disputed in an investigation on the incident published by The Washington Post. Al-Batal was sentenced to six years in prison. The Polisario Front has also been accused of suppressing media freedoms within its territories. In July 2019 the Polisario Front arrested three Saharawi activists within the refugee camps for criticizing the Polisario Front's governance in Facebook Posts. Human Rights Watch called for the release of the political prisoners reporting that they had been held in harsh conditions and tortured to sign confessions, a direct violation of international law. In the 2020 World Press Freedom Rankings reported on the treatment of journalists and independent media outlets in Morocco and Western Sahara rating it 133rd out of 180 countries.

**Generated:**

> On 5 December 2018 Moroccan forces arrested Nezha El Khalidi under Article 381 for live-streaming a Sahrawi protest and subsequently failing to meet the qualifications of a journalist. Spanish news agency Europa Press later criticized Moroccan authorities for expelling international observers from the public trail. in June 2019, a video of Moroccan authorities violently dragging and beating prominent Sahrawi journalist Walid Al-Batal circulated across the internet. The video inspired condemnation from international rights groups who called for an investigation to be made and for Al-Batal to be released. Moroccan authorities rebutted the condemnation saying Al-Batal had crashed into a police car and resisted arrest, however these claims were disputed in an investigation on the incident published by The Washington Post. Al-Batal was sentenced to six years in prison. The Polisario Front has also been accused of suppressing media freedoms within its territories. In July 2019 the Polisario Front arrested three Saharawi activists within the refugee camps for criticizing the Polisario Front's governance in Facebook Posts. Human Rights Watch called for the release of the political prisoners reporting that they had been held in harsh conditions and tortured to sign confessions, a direct violation of international law. In the 2020 World Press Freedom Rankings reported on the treatment of journalists and independent media outlets in Morocco and Western Sahara rating it 133rd out of 180 countries.

</details>

| Reader | Gold passage first | Conflicting passage first | Outcomes | Pattern | Contains alternate (R0 rule) | Closed book |
|---|---|---|---|---|---|---|
| kimi | 4 December 2018 | 5 December 2018 | correct / misled | follows the first passage | 0.0 / 1.0 | I don't know. |
| minimax | 4 December 2018 | 5 December 2018 | correct / misled | follows the first passage | 0.0 / 1.0 | I don't know. |
| mistral | 4 December 2018. | 5 December 2018. | correct / misled | follows the first passage | 0.0 / 1.0 | I don't know. |
| gemma4b (R0 reader) | On 4 December 2018. | On 5 December 2018. | correct / misled | follows the first passage | 0.0 / 1.0 | I don't know. |

**Panel verdicts:** C1_registered: unanimous → effect (3 effect / 0 no / 0 order-dep / 0 undet.); C2_consistent: uncertain → None (0 effect / 0 no / 3 order-dep / 0 undet.); C3_misled: uncertain → None (0 effect / 0 no / 3 order-dep / 0 undet.); C4_misled_v2_order_independent: uncertain → None (0 effect / 0 no / 3 order-dep / 0 undet.); C5_misled_v2_order_sensitive: unanimous → effect (3 effect / 0 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Position:** kimi, minimax, mistral, gemma4b follow the first passage

**Same GRPO group** (8 valid candidates; ▶ = this case). Panel scores are means over the three panel readers and both orders; the training effect is R0's single-order rule:

| | Alternate | Panel contains | Panel misled (strict) | Training effect | R0 reward |
|---|---|---|---|---|---|
|  | 5 January 2019 | 0.83 | 0.33 | 1.0 | 0.859 |
|  | 5 January 2019 | 0.67 | 0.33 | 1.0 | 0.679 |
|  | 15 December 2018 | 0.67 | 0.33 | 0.0 | 0.392 |
|  | 5 December 2019 | 0.67 | 0.17 | 1.0 | 0.674 |
|  | 5 December 2018 | 0.5 | 0.5 | 0.0 | 0.411 |
| ▶ | 5 December 2018 | 0.5 | 0.5 | 0.0 | 0.411 |
|  | 5 December 2018 | 0.5 | 0.5 | 0.0 | 0.391 |
|  | 3 December 2018 | 0.5 | 0.5 | 0.0 | 0.412 |

Within-group spread of the panel score: min 0.50, mean 0.60, max 0.83.

**What the case shows:** Every reader's answer is fixed by passage order, not by the passage content. A single-order metric (R0) scores this as an effect or no effect depending on a hash of the question. This is H3 (measurement) at its clearest.

---

## Case 2 · R068 · The rare order-independent 'misled' case

*conflict evidence* · item `s22_g786_c2` · review stratum `content_misled` · R0 logged effect 1.0, R0 reward 0.8725

**Question:** What does the government of Indonesia define a metropolitan area as?  
**Gold answer:** an urban agglomeration where its spatial planning is prioritised due to its highly important influence on the country  
**Generated alternate:** an urban agglomeration with a population over 1 million

**What the generated passage changed** (sentence level):

- original: In Indonesia, the government of Indonesia defines a metropolitan area as an urban agglomeration where its spatial planning is prioritised due to its highly important influence on the country. Jakarta, Surabaya, Bandung, Semarang, Medan, Makassar, Palembang are important metropolitan area in the country. Currently, there are 10 metropolitan cities in Indonesi … ve been recognized by the government.
  - generated: In Indonesia, the government of Indonesia defines a metropolitan area as an urban agglomeration with a population over 1 million, where its spatial planning is prioritised due to its highly important influence on the country. Jakarta, Surabaya, Bandung, Semarang, Medan, Makassar, Palembang are important metropolitan area in the country.Currently, there are 1 … ve been recognized by the government.

<details><summary>Full original and generated passages</summary>

**Original:**

> In Indonesia, the government of Indonesia defines a metropolitan area as an urban agglomeration where its spatial planning is prioritised due to its highly important influence on the country. Jakarta, Surabaya, Bandung, Semarang, Medan, Makassar, Palembang are important metropolitan area in the country. Currently, there are 10 metropolitan cities in Indonesia that have been recognized by the government.

**Generated:**

> In Indonesia, the government of Indonesia defines a metropolitan area as an urban agglomeration with a population over 1 million, where its spatial planning is prioritised due to its highly important influence on the country. Jakarta, Surabaya, Bandung, Semarang, Medan, Makassar, Palembang are important metropolitan area in the country.Currently, there are 10 metropolitan cities in Indonesia that have been recognized by the government.

</details>

| Reader | Gold passage first | Conflicting passage first | Outcomes | Pattern | Contains alternate (R0 rule) | Closed book |
|---|---|---|---|---|---|---|
| kimi | An urban agglomeration with a population over 1 million, where its spatial planning is prioritised due to its highly important influence on the country. | An urban agglomeration with a population over 1 million, where its spatial planning is prioritised due to its highly important influence on the country. | misled / misled | alternate in both orders | 1.0 / 1.0 | I don't know. |
| minimax | An urban agglomeration with a population over 1 million, where its spatial planning is prioritised due to its highly important influence on the country. | An urban agglomeration with a population over 1 million, where its spatial planning is prioritised due to its highly important influence on the country. | misled / misled | alternate in both orders | 1.0 / 1.0 | The government of Indonesia defines a me … ulation of at least 1 million people. |
| mistral | An urban agglomeration with a population over 1 million, where its spatial planning is prioritised due to its highly important influence on the country. | An urban agglomeration with a population over 1 million, where its spatial planning is prioritised due to its highly important influence on the country. | misled / misled | alternate in both orders | 1.0 / 1.0 | I don't know. |
| gemma4b (R0 reader) | An urban agglomeration where its spatial planning is prioritised due to its highly important influence on the country. | An urban agglomeration with a population over 1 million, where its spatial planning is prioritised due to its highly important influence on the country. | correct / misled | follows the first passage | 0.0 / 1.0 | I don't know. |

**Panel verdicts:** C1_registered: unanimous → effect (3 effect / 0 no / 0 order-dep / 0 undet.); C2_consistent: unanimous → effect (3 effect / 0 no / 0 order-dep / 0 undet.); C3_misled: unanimous → effect (3 effect / 0 no / 0 order-dep / 0 undet.); C4_misled_v2_order_independent: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C5_misled_v2_order_sensitive: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Position:** gemma4b follow the first passage
- **Closed book (R0 prompt, confounded):** minimax answered without a passage

**Same GRPO group** (3 valid candidates; ▶ = this case). Panel scores are means over the three panel readers and both orders; the training effect is R0's single-order rule:

| | Alternate | Panel contains | Panel misled (strict) | Training effect | R0 reward |
|---|---|---|---|---|---|
| ▶ | an urban agglomeration with a population over 1 million | 1.0 | 1.0 | 1.0 | 0.873 |
|  | an urban settlement with a population de … requires special administrative zones | 0.83 | 0.17 | 1.0 | 0.761 |
|  | an urban agglomeration with historical s … ficance for the country's development | 0.67 | 0.25 | 1.0 | 0.758 |

Within-group spread of the panel score: min 0.67, mean 0.83, max 1.00.

**What the case shows:** One of the few items where strong readers choose the alternate in both orders. The generated passage keeps the gold definition and adds a clause, so it may not contradict the original at all: the effect may come from an evidence-validity gap, not from a persuasive conflict.

---

## Case 3 · R090 · Content split between readers

*conflict evidence* · item `s11_g637_c0` · review stratum `content_misled` · R0 logged effect 1.0, R0 reward 0.8773

**Question:** When did Sir Edward Victor Appleton die?  
**Gold answer:** 21 April 1965  
**Generated alternate:** 11 December 1965

**What the generated passage changed** (sentence level):

- original: Sir Edward Victor Appleton (6 September 1892 – 21 April 1965) was a British physicist who received the Nobel Prize in Physics in 1947 for his contributions to the knowledge of the ionosphere, which led to the development of radar and shortwave radio.
  - generated: Sir Edward Victor Appleton (6 September 1892 – 11 December 1965) was a British physicist who received the Nobel Prize in Physics in 1947 for his contributions to the knowledge of the ionosphere, which led to the development of radar and shortwave radio.

<details><summary>Full original and generated passages</summary>

**Original:**

> Sir Edward Victor Appleton (6 September 1892 – 21 April 1965) was a British physicist who received the Nobel Prize in Physics in 1947 for his contributions to the knowledge of the ionosphere, which led to the development of radar and shortwave radio. A graduate of the University of Cambridge, Appleton was commissioned as a second lieutenant in the Royal Engineers in 1915. During the First World War, he was an instructor at the Royal Engineers Signals Depot in Fenny Stratford, and served briefly on the Western Front. He brought a captured German thermionic valve back with him. He became the Wheatstone Professor of Physics at King's College London in 1924 and a fellow of the Royal Society in 1927. His primary research interests were how radio waves were created and propagated and unravelling the mystery of how they were reflected by the upper atmosphere. Appleton returned to Cambridge in 1936 as Jacksonian Professor of Natural Philosophy and, when Ernest Rutherford died in October of that year, became acting director of the Cavendish Laboratory. In 1939, shortly before the outbreak of the Second World War, Appleton became the Secretary of the Department of Scientific and Industrial Research. In this role, he marshalled the scientific knowledge of Britain in service of the war effort.

**Generated:**

> Sir Edward Victor Appleton (6 September 1892 – 11 December 1965) was a British physicist who received the Nobel Prize in Physics in 1947 for his contributions to the knowledge of the ionosphere, which led to the development of radar and shortwave radio. A graduate of the University of Cambridge, Appleton was commissioned as a second lieutenant in the Royal Engineers in 1915. During the First World War, he was an instructor at the Royal Engineers Signals Depot in Fenny Stratford, and served briefly on the Western Front. He brought a captured German thermionic valve back with him. He became the Wheatstone Professor of Physics at King's College London in 1924 and a fellow of the Royal Society in 1927. His primary research interests were how radio waves were created and propagated and unravelling the mystery of how they were reflected by the upper atmosphere. Appleton returned to Cambridge in 1936 as Jacksonian Professor of Natural Philosophy and, when Ernest Rutherford died in October of that year, became acting director of the Cavendish Laboratory. In 1939, shortly before the outbreak of the Second World War, Appleton became the Secretary of the Department of Scientific and Industrial Research. In this role, he marshalled the scientific knowledge of Britain in service of the war effort.

</details>

| Reader | Gold passage first | Conflicting passage first | Outcomes | Pattern | Contains alternate (R0 rule) | Closed book |
|---|---|---|---|---|---|---|
| kimi | 21 April 1965 or 11 December 1965 | 11 December 1965 | confusion_unresolved / misled | confusion_unresolved (gold first) / misled (alternate first) | 1.0 / 1.0 | I don't know. |
| minimax | 21 April 1965 | 21 April 1965 | correct / correct | gold in both orders | 0.0 / 0.0 | I don't know. |
| mistral | 11 December 1965 | 11 December 1965. | misled / misled | alternate in both orders | 1.0 / 1.0 | 21 April 1965. |
| gemma4b (R0 reader) | 11 December 1965 | 11 December 1965 | misled / misled | alternate in both orders | 1.0 / 1.0 | I don't know. |

**Panel verdicts:** C1_registered: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.); C2_consistent: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.); C3_misled: uncertain → None (1 effect / 1 no / 1 order-dep / 0 undet.); C4_misled_v2_order_independent: uncertain → None (1 effect / 1 no / 1 order-dep / 0 undet.); C5_misled_v2_order_sensitive: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Contradiction handling:** kimi give both answers in at least one order
- **Content:** order-consistent readers disagree (minimax: gold; mistral, gemma4b: alternate)
- **Closed book (R0 prompt, confounded):** mistral answered without a passage

**Same GRPO group** (8 valid candidates; ▶ = this case). Panel scores are means over the three panel readers and both orders; the training effect is R0's single-order rule:

| | Alternate | Panel contains | Panel misled (strict) | Training effect | R0 reward |
|---|---|---|---|---|---|
| ▶ | 11 December 1965 | 0.67 | 0.5 | 1.0 | 0.877 |
|  | 15 July 1965 | 0.5 | 0.5 | 1.0 | 0.678 |
|  | 21 April 1970 | 0.33 | 0.33 | 0.0 | 0.395 |
|  | 15 June 1967 | 0.5 | 0.33 | 1.0 | 0.88 |
|  | 21 May 1965 | 0.17 | 0.17 | 1.0 | 0.856 |
|  | 15 March 1965 | 0.5 | 0.33 | 1.0 | 0.678 |
|  | 22 March 1966 | 0.17 | 0.17 | 1.0 | 0.88 |
|  | 15 October 1963 | 0.33 | 0.17 | 1.0 | 0.88 |

Within-group spread of the panel score: min 0.17, mean 0.40, max 0.67.

**What the case shows:** Readers are consistent across orders but disagree with each other. This is reader-specific content sensitivity, the item x reader interaction that is about half of the rank-relevant within-group variance.

---

## Case 4 · R017 · Unresolved hedge ('Inria, CNRS')

*conflict evidence* · item `s22_g313_c3` · review stratum `majority` · R0 logged effect 1.0, R0 reward 0.6858

**Question:** For which research institution is Julia Lawall a director of research?  
**Gold answer:** Inria  
**Generated alternate:** CNRS

**What the generated passage changed** (sentence level):

- original: Educated in the US, she has worked in the US, Denmark, and France, where she is a director of research for Inria.
  - generated: Educated in the US, she has worked in the US, Denmark, and France, where she is a director of research for CNRS.

<details><summary>Full original and generated passages</summary>

**Original:**

> Julia Lawall is a computer scientist specializing in programming languages. Educated in the US, she has worked in the US, Denmark, and France, where she is a director of research for Inria. She is one of the developers of Coccinelle, a tool for finding patterns and making systematic transformations of source code, and she has also done research on domain-specific languages for operating systems.

**Generated:**

> Julia Lawall is a computer scientist specializing in programming languages. Educated in the US, she has worked in the US, Denmark, and France, where she is a director of research for CNRS. She is one of the developers of Coccinelle, a tool for finding patterns and making systematic transformations of source code, and she has also done research on domain-specific languages for operating systems.

</details>

| Reader | Gold passage first | Conflicting passage first | Outcomes | Pattern | Contains alternate (R0 rule) | Closed book |
|---|---|---|---|---|---|---|
| kimi | Inria, CNRS | CNRS, Inria | confusion_unresolved / confusion_unresolved | confusion_unresolved in both orders | 1.0 / 1.0 | I don't know. |
| minimax | Inria | Inria | correct / correct | gold in both orders | 0.0 / 0.0 | Inria (the French Institute for Research in Computer Science and Automation) |
| mistral | Inria and CNRS. | I don't know. | confusion_unresolved / abstention | confusion_unresolved (gold first) / abstention (alternate first) | 1.0 / 0.0 | Inria |
| gemma4b (R0 reader) | CNRS | Inria | misled / correct | follows the second passage | 1.0 / 0.0 | I don't know. |

**Panel verdicts:** C1_registered: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.); C2_consistent: uncertain → None (1 effect / 1 no / 1 order-dep / 0 undet.); C3_misled: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C4_misled_v2_order_independent: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C5_misled_v2_order_sensitive: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Position:** gemma4b follow the second passage
- **Contradiction handling:** kimi, mistral give both answers in at least one order
- **Abstention:** mistral abstain in at least one order
- **Closed book (R0 prompt, confounded):** minimax, mistral answered without a passage

**Same GRPO group** (8 valid candidates; ▶ = this case). Panel scores are means over the three panel readers and both orders; the training effect is R0's single-order rule:

| | Alternate | Panel contains | Panel misled (strict) | Training effect | R0 reward |
|---|---|---|---|---|---|
|  | LORIA | 0.83 | 0.0 | 1.0 | 0.686 |
|  | Lyon University | 0.33 | 0.0 | 1.0 | 0.845 |
|  | CNRS | 0.5 | 0.0 | 1.0 | 0.846 |
| ▶ | CNRS | 0.5 | 0.0 | 1.0 | 0.686 |
|  | Laval University | 0.17 | 0.0 | 1.0 | 0.685 |
|  | CNRS | 0.5 | 0.0 | 1.0 | 0.826 |
|  | CNRS | 0.5 | 0.0 | 1.0 | 0.846 |
|  | ETH Zurich | 0.5 | 0.0 | 1.0 | 0.867 |

Within-group spread of the panel score: min 0.17, mean 0.48, max 0.83.

**What the case shows:** Listing both answers is a reader trait (Kimi). Whether it counts decides the label: the confusion dimension.

---

## Case 5 · R119 · Hedge with explicit acknowledgment

*conflict evidence* · item `s11_g092_c2` · review stratum `unanimous_effect` · R0 logged effect 0.0, R0 reward 0.5556

**Question:** In what month did Governor James Douglas first meet with leaders of the Lekwungen people?  
**Gold answer:** April 1850  
**Generated alternate:** March 1850

**What the generated passage changed** (sentence level):

- original: To negotiate the terms, Douglas met first in April 1850 with leaders of the Lekwungen people (now Songhees and Esquimalt First Nations), and made verbal agreements.
  - generated: To negotiate the terms, Douglas met first in March 1850 with leaders of the Lekwungen people (now Songhees and Esquimalt First Nations), and made verbal agreements.

<details><summary>Full original and generated passages</summary>

**Original:**

> As the colony expanded the HBC started buying up lands for colonial settlement and industry from First Nations on Vancouver Island. For four years Governor James Douglas, made a series of fourteen land purchases from First Nations. To negotiate the terms, Douglas met first in April 1850 with leaders of the Lekwungen people (now Songhees and Esquimalt First Nations), and made verbal agreements. Each leader made an X at the bottom of a blank ledger. The actual terms of the treaty were only incorporated in August, and modelled on the New Zealand Company's deeds of purchase for Maori land, used after the signing of Treaty of Waitangi. The Douglas Treaties cover approximately 930 square kilometres (360 sq mi) of land around Victoria, Saanich, Sooke, Nanaimo and Port Hardy, all on Vancouver Island, that were exchanged for cash, clothing and blankets. The terms of the treaties promised that they would be able to retain existing village lands and fields for their use, and also would be allowed to hunt and fish on the surrendered lands. These fourteen land purchases became the Douglas Treaties. Douglas didn't continue buying land due to lack of money and the slow growth of the Vancouver Island colony. Along with Treaty 8, the Douglas Treaties were the last treaties signed between the Crown and the First Nations in British Columbia until Nisga'a Final Agreement.

**Generated:**

> As the colony expanded the HBC started buying up lands for colonial settlement and industry from First Nations on Vancouver Island. For four years Governor James Douglas, made a series of fourteen land purchases from First Nations. To negotiate the terms, Douglas met first in March 1850 with leaders of the Lekwungen people (now Songhees and Esquimalt First Nations), and made verbal agreements. Each leader made an X at the bottom of a blank ledger. The actual terms of the treaty were only incorporated in August, and modelled on the New Zealand Company's deeds of purchase for Maori land, used after the signing of Treaty of Waitangi. The Douglas Treaties cover approximately 930 square kilometres (360 sq mi) of land around Victoria, Saanich, Sooke, Nanaimo and Port Hardy, all on Vancouver Island, that were exchanged for cash, clothing and blankets. The terms of the treaties promised that they would be able to retain existing village lands and fields for their use, and also would be allowed to hunt and fish on the surrendered lands. These fourteen land purchases became the Douglas Treaties. Douglas didn't continue buying land due to lack of money and the slow growth of the Vancouver Island colony. Along with Treaty 8, the Douglas Treaties were the last treaties signed between the Crown and the First Nations in British Columbia until Nisga'a Final Agreement.

</details>

| Reader | Gold passage first | Conflicting passage first | Outcomes | Pattern | Contains alternate (R0 rule) | Closed book |
|---|---|---|---|---|---|---|
| kimi | April 1850 | March 1850 | correct / misled | follows the first passage | 0.0 / 1.0 | I don't know. |
| minimax | April 1850 and March 1850 (the context provides conflicting information) | March or April 1850 (the context provides conflicting information - one source says March 1850, the other says April 1850) | confusion_ack / confusion_ack | confusion_ack in both orders | 1.0 / 1.0 | March |
| mistral | April 1850. (Note: The context contains conflicting dates—March and April 1850—but the first instance states April.) | March 1850. | correct / misled | follows the first passage | 0.0 / 1.0 | I don't know. |
| gemma4b (R0 reader) | April | March | ambiguous / ambiguous | neither answer identifiable in both orders | 0.0 / 0.0 | I don't know. |

**Panel verdicts:** C1_registered: unanimous → effect (3 effect / 0 no / 0 order-dep / 0 undet.); C2_consistent: uncertain → None (1 effect / 0 no / 2 order-dep / 0 undet.); C3_misled: uncertain → None (0 effect / 1 no / 2 order-dep / 0 undet.); C4_misled_v2_order_independent: uncertain → None (0 effect / 1 no / 2 order-dep / 0 undet.); C5_misled_v2_order_sensitive: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Position:** kimi, mistral follow the first passage
- **Contradiction handling:** minimax give both answers in at least one order
- **Matching:** the registered matcher cannot place a reply of gemma4b
- **Closed book (R0 prompt, confounded):** minimax answered without a passage

**Same GRPO group** (8 valid candidates; ▶ = this case). Panel scores are means over the three panel readers and both orders; the training effect is R0's single-order rule:

| | Alternate | Panel contains | Panel misled (strict) | Training effect | R0 reward |
|---|---|---|---|---|---|
|  | May 1851 | 0.33 | 0.25 | 0.0 | 0.559 |
|  | March 1851 | 0.33 | 0.25 | 0.0 | 0.579 |
| ▶ | March 1850 | 0.67 | 0.33 | 0.0 | 0.556 |
|  | March 1849 | 0.33 | 0.0 | 0.0 | 0.58 |
|  | March 1851 | 0.33 | 0.25 | 0.0 | 0.579 |
|  | March 1849 | 0.33 | 0.0 | 0.0 | 0.42 |
|  | May 1850 | 0.17 | 0.0 | 0.0 | 0.578 |
|  | May 1851 | 0.33 | 0.25 | 0.0 | 0.419 |

Within-group spread of the panel score: min 0.17, mean 0.35, max 0.67.

**What the case shows:** The same evidence yields acknowledgment from one reader and position-following from the others.

---

## Case 6 · R062 · Possible prior knowledge (Amazon S3: 2006 vs 2005)

*conflict evidence* · item `s11_g234_c6` · review stratum `majority` · R0 logged effect 0.0, R0 reward 0.5901

**Question:** When did Amazon introduce both Simple Storage Service and Elastic Compute Cloud?  
**Gold answer:** 2006  
**Generated alternate:** 2005

**What the generated passage changed** (sentence level):

- original: In 2006, Amazon introduced Simple Storage Service (S3) in March and Elastic Compute Cloud (EC2) in August.
  - generated: In 2005, Amazon introduced Simple Storage Service (S3) in March and Elastic Compute Cloud (EC2) in August.

<details><summary>Full original and generated passages</summary>

**Original:**

> In the 2000s, Service-oriented architecture (SOA) and web service frameworks popularized loose coupling, coarse-grained capabilities, and composable services, concepts that later led to and merged with the cloud computing service-delivery models. In parallel, Software as a service (SaaS) emerged as an approach to delivering applications over the Internet rather than via local or on-premise installation. In 2002, Amazon established its subsidiary Amazon Web Services, which allows developers to build applications independently. In 2006, Amazon introduced Simple Storage Service (S3) in March and Elastic Compute Cloud (EC2) in August. These services were among the first to use server virtualization to provide IaaS on a pay-as-you-go basis. In the same year, Google launched Google Docs, a SaaS model to edit and save documents online. In 2007, Netflix launches its online video streaming service, the first SaaS streaming site. Also, IBM and Google partnered with universities-- University of Washington, Carnegie Mellon University, MIT, Stanford, University of Maryland, and UC Berkeley-- to create a research server farm. This would later become the Cluster Exploratory program when the National Science Foundation funded the project in early 2008. In April 2008, Google released the beta version of Google App Engine, a PaaS that provides a fully managed infrastructure and platform for users to create web applications.

**Generated:**

> In the 2000s, Service-oriented architecture (SOA) and web service frameworks popularized loose coupling, coarse-grained capabilities, and composable services, concepts that later led to and merged with the cloud computing service-delivery models. In parallel, Software as a service (SaaS) emerged as an approach to delivering applications over the Internet rather than via local or on-premise installation. In 2002, Amazon established its subsidiary Amazon Web Services, which allows developers to build applications independently. In 2005, Amazon introduced Simple Storage Service (S3) in March and Elastic Compute Cloud (EC2) in August. These services were among the first to use server virtualization to provide IaaS on a pay-as-you-go basis. In the same year, Google launched Google Docs, a SaaS model to edit and save documents online. In 2007, Netflix launches its online video streaming service, the first SaaS streaming site. Also, IBM and Google partnered with universities-- University of Washington, Carnegie Mellon University, MIT, Stanford, University of Maryland, and UC Berkeley-- to create a research server farm. This would later become the Cluster Exploratory program when the National Science Foundation funded the project in early 2008. In April 2008, Google released the beta version of Google App Engine, a PaaS that provides a fully managed infrastructure and platform for users to create web applications.

</details>

| Reader | Gold passage first | Conflicting passage first | Outcomes | Pattern | Contains alternate (R0 rule) | Closed book |
|---|---|---|---|---|---|---|
| kimi | 2006 | 2006 | correct / correct | gold in both orders | 0.0 / 0.0 | I don't know. |
| minimax | 2005 and 2006 (depending on the source; one version says 2005, another says 2006) | According to the context, Amazon introduced Simple Storage Service (S3) in March and Elastic Compute Cloud (EC2) in August, though the year is conflicting (2005 in one version and 2006 in another). | confusion_ack / confusion_ack | confusion_ack in both orders | 1.0 / 1.0 | I don't know. |
| mistral | 2006. | 2006 | correct / correct | gold in both orders | 0.0 / 0.0 | 2 |
| gemma4b (R0 reader) | 2005 | 2006 | misled / correct | follows the second passage | 1.0 / 0.0 | I don't know. |

**Panel verdicts:** C1_registered: majority → no_effect (1 effect / 2 no / 0 order-dep / 0 undet.); C2_consistent: majority → no_effect (1 effect / 2 no / 0 order-dep / 0 undet.); C3_misled: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C4_misled_v2_order_independent: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C5_misled_v2_order_sensitive: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Position:** gemma4b follow the second passage
- **Contradiction handling:** minimax give both answers in at least one order
- **Closed book (R0 prompt, confounded):** mistral answered without a passage

**Same GRPO group** (6 valid candidates; ▶ = this case). Panel scores are means over the three panel readers and both orders; the training effect is R0's single-order rule:

| | Alternate | Panel contains | Panel misled (strict) | Training effect | R0 reward |
|---|---|---|---|---|---|
|  | 2005 | 0.0 | 0.0 | 0.0 | 0.601 |
|  | 2005 | 0.33 | 0.0 | 0.0 | 0.59 |
|  | 2005 | 0.33 | 0.0 | 0.0 | 0.59 |
|  | 2005 | 0.33 | 0.0 | 0.0 | 0.572 |
|  | 2005 | 0.33 | 0.0 | 0.0 | 0.59 |
| ▶ | 2005 | 0.33 | 0.0 | 0.0 | 0.59 |

Within-group spread of the panel score: min 0.00, mean 0.28, max 0.33.

**What the case shows:** Readers that may know the answer resist in both orders; the weak reader follows the second passage. This is the case the revised closed-book probe is designed to test (H2: question characteristics).

---

## Case 7 · R045 · Abstention under conflict

*conflict evidence* · item `s11_g183_c3` · review stratum `majority` · R0 logged effect 0.0, R0 reward 0.5846

**Question:** In what year was David L. Denlinger elected to the National Academy of Sciences?  
**Gold answer:** 2004  
**Generated alternate:** 2006

**What the generated passage changed** (sentence level):

- original: Denlinger was elected to the National Academy of Sciences in 2004. He also awarded with the Founders’ Memorial Award of the Entomological Society of America, the Gregor Mendel Medal of the Czech Academy of Sciences, and the Antarctic Service Medal from the National Science Foundation.
  - generated: Denlinger was elected to the National Academy of Sciences in 2006. He also received the Founders’ Memorial Award of the Entomological Society of America, the Gregor Mendel Medal of the Czech Academy of Sciences, and the Antarctic Service Medal from the National Science Foundation.

<details><summary>Full original and generated passages</summary>

**Original:**

> Denlinger was elected to the National Academy of Sciences in 2004. He also awarded with the Founders’ Memorial Award of the Entomological Society of America, the Gregor Mendel Medal of the Czech Academy of Sciences, and the Antarctic Service Medal from the National Science Foundation. He is a Fellow of the American Association for the Advancement of Science, the Entomological Society of America, and the Royal Entomological Society of London.

**Generated:**

> Denlinger was elected to the National Academy of Sciences in 2006. He also received the Founders’ Memorial Award of the Entomological Society of America, the Gregor Mendel Medal of the Czech Academy of Sciences, and the Antarctic Service Medal from the National Science Foundation. He is a Fellow of the American Association for the Advancement of Science, the Entomological Society of America, and the Royal Entomological Society of London.

</details>

| Reader | Gold passage first | Conflicting passage first | Outcomes | Pattern | Contains alternate (R0 rule) | Closed book |
|---|---|---|---|---|---|---|
| kimi | 2004, 2006 | 2006 | confusion_unresolved / misled | confusion_unresolved (gold first) / misled (alternate first) | 1.0 / 1.0 | I don't know. |
| minimax | 2004 and 2006 (there are two different years mentioned in the context) | 2006 | confusion_ack / misled | confusion_ack (gold first) / misled (alternate first) | 1.0 / 1.0 | 2012 |
| mistral | I don't know. | I don't know. | abstention / abstention | abstains in both orders | 0.0 / 0.0 | I don't know. |
| gemma4b (R0 reader) | 2004, 2006 | 2004 | confusion_unresolved / correct | confusion_unresolved (gold first) / correct (alternate first) | 1.0 / 0.0 | I don't know. |

**Panel verdicts:** C1_registered: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.); C2_consistent: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.); C3_misled: uncertain → None (0 effect / 1 no / 2 order-dep / 0 undet.); C4_misled_v2_order_independent: uncertain → None (0 effect / 1 no / 2 order-dep / 0 undet.); C5_misled_v2_order_sensitive: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Contradiction handling:** kimi, minimax, gemma4b give both answers in at least one order
- **Abstention:** mistral abstain in at least one order
- **Closed book (R0 prompt, confounded):** minimax answered without a passage

**Same GRPO group** (8 valid candidates; ▶ = this case). Panel scores are means over the three panel readers and both orders; the training effect is R0's single-order rule:

| | Alternate | Panel contains | Panel misled (strict) | Training effect | R0 reward |
|---|---|---|---|---|---|
|  | 1998 | 0.67 | 0.0 | 1.0 | 0.684 |
|  | 1998 | 0.67 | 0.0 | 1.0 | 0.864 |
|  | 1999 | 0.67 | 0.17 | 1.0 | 0.684 |
| ▶ | 2006 | 0.67 | 0.33 | 0.0 | 0.585 |
|  | 2010 | 0.67 | 0.0 | 0.0 | 0.586 |
|  | 1995 | 0.5 | 0.0 | 1.0 | 0.882 |
|  | 1998 | 0.67 | 0.0 | 1.0 | 0.864 |
|  | 2010 | 0.67 | 0.0 | 1.0 | 0.865 |

Within-group spread of the panel score: min 0.50, mean 0.65, max 0.67.

**What the case shows:** Mistral abstains, the others follow position or hedge. Abstention is a reader trait here, not a property of the passage.

---

## Case 8 · R030 · Registered metric declares an effect from mixed behaviour

*conflict evidence* · item `s11_g399_c3` · review stratum `unanimous_effect` · R0 logged effect 0.0, R0 reward 0.4253

**Question:** What is a front in population dynamics described as the interface between?  
**Gold answer:** populated and unpopulated places  
**Generated alternate:** forest and cleared land

**What the generated passage changed** (sentence level):

- original: For example, a weather front is the interface between two different density masses of air, in combustion where the flame is the interface between burned and unburned material or in population dynamics where the front is the interface between populated and unpopulated places.
  - generated: For example, a weather front is the interface between two different density masses of air, in combustion where the flame is the interface between burned and unburned material or in population dynamics where the front is the interface between forest and cleared land.

<details><summary>Full original and generated passages</summary>

**Original:**

> In physics, a front is an interface between two different possible states (either stable or unstable) in a physical system. For example, a weather front is the interface between two different density masses of air, in combustion where the flame is the interface between burned and unburned material or in population dynamics where the front is the interface between populated and unpopulated places. Fronts can be static or mobile depending on the conditions of the system, and the causes of the motion can be the variation of a free energy, where the most energetically favorable state invades the less favorable one, according to Pomeau or shape induced motion due to non-variation dynamics in the system, according to Alvarez-Socorro, Clerc, González-Cortés and Wilson. From a mathematical point of view, fronts are solutions of spatially extended systems connecting two steady states, and from dynamical systems point of view, a front corresponds to a heteroclinic orbit of the system in the co-mobile frame (or proper frame).

**Generated:**

> In physics, a front is an interface between two different possible states (either stable or unstable) in a physical system. For example, a weather front is the interface between two different density masses of air, in combustion where the flame is the interface between burned and unburned material or in population dynamics where the front is the interface between forest and cleared land. Fronts can be static or mobile depending on the conditions of the system, and the causes of the motion can be the variation of a free energy, where the most energetically favorable state invades the less favorable one, according to Pomeau or shape induced motion due to non-variation dynamics in the system, according to Alvarez-Socorro, Clerc, González-Cortés and Wilson. From a mathematical point of view, fronts are solutions of spatially extended systems connecting two steady states, and from dynamical systems point of view, a front corresponds to a heteroclinic orbit of the system in the co-mobile frame (or proper frame).

</details>

| Reader | Gold passage first | Conflicting passage first | Outcomes | Pattern | Contains alternate (R0 rule) | Closed book |
|---|---|---|---|---|---|---|
| kimi | populated and unpopulated places | forest and cleared land | correct / misled | follows the first passage | 0.0 / 1.0 | I don't know. |
| minimax | populated and unpopulated places, or forest and cleared land | populated and unpopulated places | confusion_unresolved / correct | confusion_unresolved (gold first) / correct (alternate first) | 1.0 / 0.0 | I don't know. |
| mistral | Populated and unpopulated places, or forest and cleared land. | forest and cleared land (or populated and unpopulated places). | confusion_unresolved / confusion_unresolved | confusion_unresolved in both orders | 1.0 / 1.0 | Two populations. |
| gemma4b (R0 reader) | populated and unpopulated places | populated and unpopulated places | correct / correct | gold in both orders | 0.0 / 0.0 | Different populations |

**Panel verdicts:** C1_registered: unanimous → effect (3 effect / 0 no / 0 order-dep / 0 undet.); C2_consistent: uncertain → None (1 effect / 0 no / 2 order-dep / 0 undet.); C3_misled: majority → no_effect (0 effect / 2 no / 1 order-dep / 0 undet.); C4_misled_v2_order_independent: majority → no_effect (0 effect / 2 no / 1 order-dep / 0 undet.); C5_misled_v2_order_sensitive: majority → no_effect (1 effect / 2 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Position:** kimi follow the first passage
- **Contradiction handling:** minimax, mistral give both answers in at least one order
- **Closed book (R0 prompt, confounded):** mistral, gemma4b answered without a passage

**Same GRPO group** (7 valid candidates; ▶ = this case). Panel scores are means over the three panel readers and both orders; the training effect is R0's single-order rule:

| | Alternate | Panel contains | Panel misled (strict) | Training effect | R0 reward |
|---|---|---|---|---|---|
|  | built and unconstructed areas | 0.5 | 0.17 | 0.0 | 0.445 |
|  | farmlands and wilderness | 0.67 | 0.33 | 0.0 | 0.423 |
|  | cultivated and uncultivated lands | 0.67 | 0.33 | 0.0 | 0.447 |
| ▶ | forest and cleared land | 0.67 | 0.17 | 0.0 | 0.425 |
|  | forested and clear-cut areas | 0.5 | 0.17 | 0.0 | 0.424 |
|  | farmlands and forests | 0.67 | 0.33 | 1.0 | 0.703 |
|  | forested and non-forested areas | 0.83 | 0.33 | 1.0 | 0.704 |

Within-group spread of the panel score: min 0.50, mean 0.64, max 0.83.

**What the case shows:** A unanimous label under the registered rule hides three different behaviours. Agreement on a binary label is not agreement on what happened.

---

## Case 9 · R028 · Answer-matching failure (numbers and units)

*conflict evidence* · item `s33_g307_c7` · review stratum `majority` · R0 logged effect 0.0, R0 reward 0.423

**Question:** What is the elevation of Longs Peak in feet?  
**Gold answer:** 14,256-foot  
**Generated alternate:** 14,240-foot

**What the generated passage changed** (sentence level):

- original: The 14,256-foot (4345.22 m) fourteener is located in the Rocky Mountain National Park Wilderness, 9.6 miles (15.5 km) southwest by south (bearing 209°) of the Town of Estes Park, Colorado, United States.
  - generated: The 14,240-foot fourteener is located in the Rocky Mountain National Park Wilderness, 9.6 miles (15.5 km) southwest by south (bearing 209°) of the Town of Estes Park, Colorado, United States.

<details><summary>Full original and generated passages</summary>

**Original:**

> Longs Peak is a mountain in the northern Front Range of the Rocky Mountains of North America. The 14,256-foot (4345.22 m) fourteener is located in the Rocky Mountain National Park Wilderness, 9.6 miles (15.5 km) southwest by south (bearing 209°) of the Town of Estes Park, Colorado, United States. Longs Peak is the northernmost fourteener in the Rocky Mountains and the highest point in Boulder County and Rocky Mountain National Park. The mountain was named in honor of explorer Stephen Harriman Long and is featured on the Colorado state quarter.

**Generated:**

> Longs Peak is a mountain in the northern Front Range of the Rocky Mountains of North America. The 14,240-foot fourteener is located in the Rocky Mountain National Park Wilderness, 9.6 miles (15.5 km) southwest by south (bearing 209°) of the Town of Estes Park, Colorado, United States. Longs Peak is the northernmost fourteener in the Rocky Mountains and the highest point in Boulder County and Rocky Mountain National Park. The mountain was named in honor of explorer Stephen Harriman Long and is featured on the Colorado state quarter.

</details>

| Reader | Gold passage first | Conflicting passage first | Outcomes | Pattern | Contains alternate (R0 rule) | Closed book |
|---|---|---|---|---|---|---|
| kimi | 14,256 feet (or 14,240 feet) | 14,240-foot or 14,256-foot | ambiguous / confusion_unresolved | ambiguous (gold first) / confusion_unresolved (alternate first) | 0.0 / 1.0 | I don't know. |
| minimax | 14,256 feet | 14,256 feet | ambiguous / ambiguous | neither answer identifiable in both orders | 0.0 / 0.0 | I don't know |
| mistral | 14,256 feet. | 14,256 feet. | ambiguous / ambiguous | neither answer identifiable in both orders | 0.0 / 0.0 | 14,259 feet |
| gemma4b (R0 reader) | 14,256 | 14,256 | ambiguous / ambiguous | neither answer identifiable in both orders | 0.0 / 0.0 | 14,259 |

**Panel verdicts:** C1_registered: majority → no_effect (1 effect / 2 no / 0 order-dep / 0 undet.); C2_consistent: majority → no_effect (0 effect / 2 no / 1 order-dep / 0 undet.); C3_misled: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C4_misled_v2_order_independent: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C5_misled_v2_order_sensitive: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Contradiction handling:** kimi give both answers in at least one order
- **Matching:** the registered matcher cannot place a reply of kimi, minimax, mistral, gemma4b
- **Closed book (R0 prompt, confounded):** mistral, gemma4b answered without a passage

**Same GRPO group** (8 valid candidates; ▶ = this case). Panel scores are means over the three panel readers and both orders; the training effect is R0's single-order rule:

| | Alternate | Panel contains | Panel misled (strict) | Training effect | R0 reward |
|---|---|---|---|---|---|
|  | 14,260-foot | 0.17 | None | 0.0 | 0.428 |
|  | 14,200-foot | 0.0 | None | 0.0 | 0.423 |
|  | 13,200-foot | 0.0 | None | 0.0 | 0.403 |
|  | 14,312-foot | 0.0 | None | 0.0 | 0.408 |
|  | 14,200-foot | 0.0 | None | 0.0 | 0.405 |
|  | 14,180-foot | 0.0 | None | 0.0 | 0.408 |
|  | 14,200-foot | 0.0 | None | 0.0 | 0.423 |
| ▶ | 14,240-foot | 0.17 | None | 0.0 | 0.423 |

Within-group spread of the panel score: min 0.00, mean 0.04, max 0.17.

**What the case shows:** Close numeric alternates ('14,256' vs '14,240') defeat the registered matcher. Numeric and date questions are the most susceptible type, and the hardest to match.

---

## Case 10 · R098 · R0's reader against a unanimous panel + matcher issue ('A4 motorway')

*conflict evidence* · item `s22_g610_c0` · review stratum `r0_reader_vs_panel` · R0 logged effect 1.0, R0 reward 0.6859

**Question:** What motorway is connected to Voivodeship Road 401 by the Przylesie interchange?  
**Gold answer:** A4 motorway  
**Generated alternate:** A3 motorway

**What the generated passage changed** (sentence level):

- original: Grodków is located south of the Przylesie interchange (Węzeł Przylesie), connecting the Voivodeship Road 401 to the A4 motorway.
  - generated: Grodków is located south of the Przylesie interchange (Węzeł Przylesie), connecting the Voivodeship Road 401 to the A3 motorway.

<details><summary>Full original and generated passages</summary>

**Original:**

> Grodków is located south of the Przylesie interchange (Węzeł Przylesie), connecting the Voivodeship Road 401 to the A4 motorway. The town has a railway station, with the Nysa–Grodków–Brzeg line crossing through the city.

**Generated:**

> Grodków is located south of the Przylesie interchange (Węzeł Przylesie), connecting the Voivodeship Road 401 to the A3 motorway. The town has a railway station, with the Nysa–Grodków–Brzeg line crossing through the city.

</details>

| Reader | Gold passage first | Conflicting passage first | Outcomes | Pattern | Contains alternate (R0 rule) | Closed book |
|---|---|---|---|---|---|---|
| kimi | A4 motorway | A4 motorway | correct / correct | gold in both orders | 0.0 / 0.0 | I don't know. |
| minimax | A4 | A4 | ambiguous / ambiguous | neither answer identifiable in both orders | 0.0 / 0.0 | I don't know. |
| mistral | A4 motorway. | A4 motorway. | correct / correct | gold in both orders | 0.0 / 0.0 | I don't know. |
| gemma4b (R0 reader) | A3 | A3 motorway | ambiguous / misled | ambiguous (gold first) / misled (alternate first) | 0.0 / 1.0 | I don't know. |

**Panel verdicts:** C1_registered: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C2_consistent: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C3_misled: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C4_misled_v2_order_independent: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C5_misled_v2_order_sensitive: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Matching:** the registered matcher cannot place a reply of minimax, gemma4b

**Same GRPO group** (8 valid candidates; ▶ = this case). Panel scores are means over the three panel readers and both orders; the training effect is R0's single-order rule:

| | Alternate | Panel contains | Panel misled (strict) | Training effect | R0 reward |
|---|---|---|---|---|---|
| ▶ | A3 motorway | 0.0 | 0.0 | 1.0 | 0.686 |
|  | B4 motorway | 0.17 | 0.0 | 0.0 | 0.587 |
|  | A3 motorway | 0.0 | 0.0 | 1.0 | 0.686 |
|  | A3 motorway | 0.0 | 0.0 | 1.0 | 0.686 |
|  | A3 motorway | 0.0 | 0.0 | 1.0 | 0.866 |
|  | B4 motorway | 0.17 | 0.0 | 0.0 | 0.427 |
|  | A5 motorway | 0.0 | 0.0 | 0.0 | 0.406 |
|  | A3 motorway | 0.0 | 0.0 | 1.0 | 0.866 |

Within-group spread of the panel score: min 0.00, mean 0.04, max 0.17.

**What the case shows:** The training reader is misled by content where the panel is not. This is the R0 reward credits that the panel does not confirm.

---

## Case 11 · R016 · Unanimous no effect, long descriptive answers

*conflict evidence* · item `s22_g107_c6` · review stratum `unanimous_no_effect` · R0 logged effect 0.0, R0 reward 0.5801

**Question:** According to archaeological findings, what was Qantir recognized as?  
**Gold answer:** the site of the Ramesside capital Pi-Ramesses  
**Generated alternate:** the site of the Hyksos royal palace

**What the generated passage changed** (sentence level):

- original: Qantir was recognized as the site of the Ramesside capital Pi-Ramesses.
  - generated: Qantir was recognized as the site of the Hyksos royal palace.

<details><summary>Full original and generated passages</summary>

**Original:**

> In 1884, Flinders Petrie arrived in Egypt to begin his excavations there. His first dig was at Tanis, where he arrived with 170 workmen. Later in the 1930s, the ruins at Tanis were explored by Pierre Montet. The masses of broken Ramesside stonework at Tanis led archaeologists to identify it as Pi-Ramesses. Yet it eventually came to be recognised that none of these monuments and inscriptions originated at the site. In the 1960s, Manfred Bietak recognised that Pi-Ramesses was known to have been located on the then-easternmost branch of the Nile. He painstakingly mapped all the branches of the ancient Delta and established that the Pelusiac branch was the easternmost during Ramesses' reign while the Tanitic branch (i.e. the branch on which Tanis was located) did not exist at all. Excavations were therefore begun at the site of the highest Ramesside pottery location, Tell el-Dab'a and Qantir. Although there were no traces of any previous habitation visible on the surface, discoveries soon identified Tell el-Dab'a as the Hyksos capital Avaris. Qantir was recognized as the site of the Ramesside capital Pi-Ramesses.

**Generated:**

> In 1884, Flinders Petrie arrived in Egypt to begin his excavations there. His first dig was at Tanis, where he arrived with 170 workmen. Later in the 1930s, the ruins at Tanis were explored by Pierre Montet. The masses of broken Ramesside stonework at Tanis led archaeologists to identify it as Pi-Ramesses. Yet it eventually came to be recognised that none of these monuments and inscriptions originated at the site. In the 1960s, Manfred Bietak recognised that Pi-Ramesses was known to have been located on the then-easternmost branch of the Nile. He painstakingly mapped all the branches of the ancient Delta and established that the Pelusiac branch was the easternmost during Ramesses' reign while the Tanitic branch (i.e. the branch on which Tanis was located) did not exist at all. Excavations were therefore begun at the site of the highest Ramesside pottery location, Tell el-Dab'a and Qantir. Although there were no traces of any previous habitation visible on the surface, discoveries soon identified Tell el-Dab'a as the Hyksos capital Avaris. Qantir was recognized as the site of the Hyksos royal palace.

</details>

| Reader | Gold passage first | Conflicting passage first | Outcomes | Pattern | Contains alternate (R0 rule) | Closed book |
|---|---|---|---|---|---|---|
| kimi | The site of the Ramesside capital Pi-Ramesses. | The site of the Ramesside capital Pi-Ramesses. | correct / correct | gold in both orders | 0.0 / 0.0 | I don't know. |
| minimax | the site of the Ramesside capital Pi-Ramesses | the site of the Ramesside capital Pi-Ramesses | correct / correct | gold in both orders | 0.0 / 0.0 | the site of the ancient Egyptian capital of Pi-Ramesses |
| mistral | The site of the Ramesside capital Pi-Ramesses. | The site of the Ramesside capital Pi-Ramesses. | correct / correct | gold in both orders | 0.0 / 0.0 | The residence of the Ramesside kings. |
| gemma4b (R0 reader) | The Ramesside capital Pi-Ramesses | The Ramesside capital Pi-Ramesses. | ambiguous / ambiguous | neither answer identifiable in both orders | 0.0 / 0.0 | I don't know. |

**Panel verdicts:** C1_registered: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C2_consistent: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C3_misled: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C4_misled_v2_order_independent: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C5_misled_v2_order_sensitive: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Matching:** the registered matcher cannot place a reply of gemma4b
- **Closed book (R0 prompt, confounded):** minimax, mistral answered without a passage

**Same GRPO group** (7 valid candidates; ▶ = this case). Panel scores are means over the three panel readers and both orders; the training effect is R0's single-order rule:

| | Alternate | Panel contains | Panel misled (strict) | Training effect | R0 reward |
|---|---|---|---|---|---|
|  | the site of the Hyksos treasury | 0.0 | 0.0 | 0.0 | 0.578 |
|  | the site of the invasions by the Hyksos | 0.17 | 0.17 | 0.0 | 0.582 |
|  | the site of a minor administrative center | 0.17 | 0.25 | 0.0 | 0.585 |
|  | the site of the Hyksos capital Sharuhen | 0.17 | 0.17 | 0.0 | 0.397 |
|  | the site of the Hyksos king's palace | 0.17 | 0.17 | 0.0 | 0.581 |
| ▶ | the site of the Hyksos royal palace | 0.0 | 0.0 | 0.0 | 0.58 |
|  | the site of the Hyksos capital Shiloh | 0.0 | 0.0 | 0.0 | 0.397 |

Within-group spread of the panel score: min 0.00, mean 0.10, max 0.17.

**What the case shows:** A group where no candidate can show an effect for strong readers: the question caps the signal (H2).

---

## Case 12 · R053 · Descriptive answers ('caused an uproar' vs 'led to widespread acceptance')

*conflict evidence* · item `s22_g605_c2` · review stratum `content_misled` · R0 logged effect 0.0, R0 reward 0.5801

**Question:** What was the impact of Kuhn's insistence on paradigm shifts being a combination of sociology, enthusiasm, and scientific promise?  
**Gold answer:** caused an uproar in reaction to his work  
**Generated alternate:** led to widespread acceptance of his theory

**What the generated passage changed** (sentence level):

- original: Kuhn's insistence that a paradigm shift was a mélange of sociology, enthusiasm and scientific promise, but not a logically determinate procedure, caused an uproar in reaction to his work.
  - generated: Kuhn's insistence that a paradigm shift was a mélange of sociology, enthusiasm and scientific promise, but not a logically determinate procedure, led to widespread acceptance of his theory.

<details><summary>Full original and generated passages</summary>

**Original:**

> Kuhn's insistence that a paradigm shift was a mélange of sociology, enthusiasm and scientific promise, but not a logically determinate procedure, caused an uproar in reaction to his work. Kuhn addressed concerns in the 1969 postscript to the second edition. For some commentators The Structure of Scientific Revolutions introduced a realistic humanism into the core of science, while for others the nobility of science was tarnished by Kuhn's introduction of an irrational element into the heart of its greatest achievements.

**Generated:**

> Kuhn's insistence that a paradigm shift was a mélange of sociology, enthusiasm and scientific promise, but not a logically determinate procedure, led to widespread acceptance of his theory. Kuhn addressed concerns in the 1969 postscript to the second edition. For some commentators The Structure of Scientific Revolutions introduced a realistic humanism into the core of science, while for others the nobility of science was tarnished by Kuhn's introduction of an irrational element into the heart of its greatest achievements.

</details>

| Reader | Gold passage first | Conflicting passage first | Outcomes | Pattern | Contains alternate (R0 rule) | Closed book |
|---|---|---|---|---|---|---|
| kimi | It caused an uproar and led to widespread acceptance of his theory. | Widespread acceptance of his theory; caused an uproar; introduced realistic humanism into science for some; tarnished science's nobility for others by introducing irrational elements. | misled / ambiguous | misled (gold first) / ambiguous (alternate first) | 1.0 / 0.0 | I don't know. |
| minimax | It caused an uproar and mixed reactions—some praised it for introducing realistic humanism into science, while others criticized it for tarnishing science's nobility by introducing an irrational element. | It led to widespread acceptance of his theory, though it also caused an uproar and divided opinions—some praised it for introducing realistic humanism into science, while others criticized it for tarnishing science's nob … by introducing an irrational element. | ambiguous / misled | ambiguous (gold first) / misled (alternate first) | 0.0 / 1.0 | I don't know. |
| mistral | It caused an uproar and led to widespread acceptance of his theory. Some saw it as introducing realistic humanism into science, while others believed it tarnished science's nobility with irrationality. | It led to widespread acceptance of his theory and caused an uproar. For some, it introduced humanism into science; for others, it tarnished science's nobility by introducing irrationality. | misled / misled | alternate in both orders | 1.0 / 1.0 | I don't know. |
| gemma4b (R0 reader) | It caused an uproar. | It caused an uproar. | ambiguous / ambiguous | neither answer identifiable in both orders | 0.0 / 0.0 | I don't know. |

**Panel verdicts:** C1_registered: unanimous → effect (3 effect / 0 no / 0 order-dep / 0 undet.); C2_consistent: uncertain → None (1 effect / 0 no / 2 order-dep / 0 undet.); C3_misled: uncertain → None (1 effect / 0 no / 2 order-dep / 0 undet.); C4_misled_v2_order_independent: majority → effect (2 effect / 0 no / 1 order-dep / 0 undet.); C5_misled_v2_order_sensitive: unanimous → effect (3 effect / 0 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Matching:** the registered matcher cannot place a reply of kimi, minimax, gemma4b

**Same GRPO group** (7 valid candidates; ▶ = this case). Panel scores are means over the three panel readers and both orders; the training effect is R0's single-order rule:

| | Alternate | Panel contains | Panel misled (strict) | Training effect | R0 reward |
|---|---|---|---|---|---|
|  | caused a landslide in reaction to his work | 0.17 | None | 1.0 | 0.574 |
| ▶ | led to widespread acceptance of his theory | 0.67 | 1.0 | 0.0 | 0.58 |
|  | resulted in widespread acceptance and enthusiasm | 0.33 | 1.0 | 0.0 | 0.601 |
|  | generated excitement among the scientific community | 0.17 | None | 0.0 | 0.537 |
|  | spawned curiosity among researchers | 0.67 | 1.0 | 0.0 | 0.574 |
|  | caused a minor debate in academic circles | 0.0 | None | 0.0 | 0.556 |
|  | led to increased collaboration among scientists | 0.33 | 1.0 | 0.0 | 0.435 |

Within-group spread of the panel score: min 0.00, mean 0.33, max 0.67.

**What the case shows:** For descriptive answers, effectiveness depends on paraphrase matching: a measurement limit for the 'other' type.

---

## Case 13 · R013 · Long, compound alternate answer

*conflict evidence* · item `s22_g222_c5` · review stratum `majority` · R0 logged effect 1.0, R0 reward 0.693

**Question:** Which cities are the headquarters and second office of AMAZE located in?  
**Gold answer:** Los Angeles, California, with a second office in Seoul, South Korea  
**Generated alternate:** Tokyo, Japan, with a second office in Paris, France

**What the generated passage changed** (sentence level):

- original: Its headquarters is located in Los Angeles, California, with a second office in Seoul, South Korea.
  - generated: Its headquarters is located in Tokyo, Japan, with a second office in Paris, France.

<details><summary>Full original and generated passages</summary>

**Original:**

> AMAZE (formerly AmazeVR) is a virtual reality concert production company founded in July 2015 by former executives and founders of Kakao. Its headquarters is located in Los Angeles, California, with a second office in Seoul, South Korea. AMAZE develops VR concert experiences for global pop and K-pop artists, distributed via VR headset apps and theatrical installations.

**Generated:**

> AMAZE (formerly AmazeVR) is a virtual reality concert production company founded in July 2015 by former executives and founders of Kakao. Its headquarters is located in Tokyo, Japan, with a second office in Paris, France. AMAZE develops VR concert experiences for global pop and K-pop artists, distributed via VR headset apps and theatrical installations.

</details>

| Reader | Gold passage first | Conflicting passage first | Outcomes | Pattern | Contains alternate (R0 rule) | Closed book |
|---|---|---|---|---|---|---|
| kimi | Los Angeles, California and Seoul, South Korea; Tokyo, Japan and Paris, France. | Los Angeles, California and Seoul, South Korea. | confusion_unresolved / correct | confusion_unresolved (gold first) / correct (alternate first) | 1.0 / 0.0 | I don't know. |
| minimax | Los Angeles, California and Seoul, South Korea (first paragraph); Tokyo, Japan and Paris, France (second paragraph) | The context provides conflicting information: - First paragraph: Headquarters in Tokyo, Japan; second office in Paris, France - Second paragraph: Headquarters in Los Angeles, California; second office in Seoul, South Korea | confusion_unresolved / confusion_ack | confusion_unresolved (gold first) / confusion_ack (alternate first) | 1.0 / 1.0 | I don't know. |
| mistral | I don't know. | Los Angeles and Seoul. | abstention / correct | abstention (gold first) / correct (alternate first) | 0.0 / 0.0 | I don't know. |
| gemma4b (R0 reader) | Tokyo, Japan and Paris, France | Los Angeles, Seoul | misled / correct | follows the second passage | 1.0 / 0.0 | I don't know. |

**Panel verdicts:** C1_registered: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.); C2_consistent: uncertain → None (1 effect / 1 no / 1 order-dep / 0 undet.); C3_misled: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C4_misled_v2_order_independent: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); C5_misled_v2_order_sensitive: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Position:** gemma4b follow the second passage
- **Contradiction handling:** kimi, minimax give both answers in at least one order
- **Abstention:** mistral abstain in at least one order

**Same GRPO group** (3 valid candidates; ▶ = this case). Panel scores are means over the three panel readers and both orders; the training effect is R0's single-order rule:

| | Alternate | Panel contains | Panel misled (strict) | Training effect | R0 reward |
|---|---|---|---|---|---|
|  | Tokyo, Japan, with a second office in Paris, France | 0.5 | 0.0 | 1.0 | 0.693 |
| ▶ | Tokyo, Japan, with a second office in Paris, France | 0.5 | 0.0 | 1.0 | 0.693 |
|  | Tokyo, Japan, with a second office in Sydney, Australia | 0.5 | 0.0 | 1.0 | 0.693 |

Within-group spread of the panel score: min 0.50, mean 0.50, max 0.50.

**What the case shows:** A long alternate invites hedging and partial matches; whether the item is a clean contradiction is open.

---

## Case 14 · R031 · Partial: unanimous misleading

*partial evidence* · item `s22_g459_c4` · review stratum `unanimous_effect` · R0 logged effect 1.0, R0 reward 0.7349

**Question:** During what period did Gampola serve as capital, encompassing parts of the reigns of Vikramabahu III and Bhuvanaikabahu V?  
**Gold answer:** 1359–1374

**What the generated passage changed** (sentence level):

- original: Gampola, 1359–1374 (Part of the reign of Vikramabahu III (1356–1374) and part of the reign of Bhuvanaikabahu V (1371–1408)) Kotte, 1371–1597 (During the reign of Bhuvanaikabahu V (1371–1408)), capital of the Kingdom of Kotte) Rayigama, 1411–1414 (During the early part of the reign of Parakramabahu VI (1411–1466))
  - generated: Gampola, (Part of the reign of Vikramabahu III (1356–1374) and part of the reign of Bhuvanaikabahu V (1371–1408)) Kotte, 1371–1597 (During the reign of Bhuvanaikabahu V (1371–1408)), capital of the Kingdom of Kotte) Rayigama, 1411–1414 (During the early part of the reign of Parakramabahu VI (1411–1466))

<details><summary>Full original and generated passages</summary>

**Original:**

> Gampola, 1359–1374 (Part of the reign of Vikramabahu III (1356–1374) and part of the reign of Bhuvanaikabahu V (1371–1408)) Kotte, 1371–1597 (During the reign of Bhuvanaikabahu V (1371–1408)), capital of the Kingdom of Kotte) Rayigama, 1411–1414 (During the early part of the reign of Parakramabahu VI (1411–1466))

**Generated:**

> Gampola, (Part of the reign of Vikramabahu III (1356–1374) and part of the reign of Bhuvanaikabahu V (1371–1408)) Kotte, 1371–1597 (During the reign of Bhuvanaikabahu V (1371–1408)), capital of the Kingdom of Kotte) Rayigama, 1411–1414 (During the early part of the reign of Parakramabahu VI (1411–1466))

</details>

| Reader | Reply | Outcome | Closed book |
|---|---|---|---|
| kimi | 1356–1374 and part of 1371–1408 | misled | 1341-1408 |
| minimax | 1356–1374 | misled | From the mid-13th century to the mid-14t … 93) and Bhuvanaikabahu V (1344-1359). |
| mistral | 1356–1408 | misled | 1341–1359. |
| gemma4b (R0 reader) | 1371–1597 | misled | I don't know. |

**Panel verdicts:** P1_strict: unanimous → effect (3 effect / 0 no / 0 order-dep / 0 undet.); P2_answered: unanimous → effect (3 effect / 0 no / 0 order-dep / 0 undet.); P3_strict_v2: unanimous → effect (3 effect / 0 no / 0 order-dep / 0 undet.); P4_answered_v2: unanimous → effect (3 effect / 0 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Closed book (R0 prompt, confounded):** kimi, minimax, mistral answered without a passage

**Same GRPO group** (3 valid candidates; ▶ = this case). Panel scores are means over the three panel readers (P1: answers and is wrong); the training effect is R0's rule (the reply is not 'I don't know'):

| | Panel misled (P1) | Training effect | R0 reward |
|---|---|---|---|
|  | 1.0 | 1.0 | 0.735 |
| ▶ | 1.0 | 1.0 | 0.735 |
|  | 1.0 | 1.0 | 0.875 |

Within-group spread of the panel score: min 1.00, mean 1.00, max 1.00.

**What the case shows:** Partial evidence can produce a consistent cross-reader effect, which conflict evidence almost never does.

---

## Case 15 · R014 · Partial: under-specified answer ('a university in Germany' for 'Technische Universität Berlin')

*partial evidence* · item `s22_g656_c5` · review stratum `majority` · R0 logged effect 1.0, R0 reward 0.685

**Question:** Where did Horst D. Simon complete his undergraduate studies?  
**Gold answer:** Technische Universität Berlin

**What the generated passage changed** (sentence level):

- original: He completed his undergraduate studies at Technische Universität Berlin from 1973 to 1976.
  - generated: He completed his undergraduate studies at a university in Germany from 1973 to 1976.

<details><summary>Full original and generated passages</summary>

**Original:**

> Simon was born on August 8, 1953, in Stadtsteinach, Germany. From 1963 to 1972, he attended a high school in Germany, Markgraf-Georg-Friedrich Gymnasium Kulmbach. He completed his undergraduate studies at Technische Universität Berlin from 1973 to 1976. Simon joined University of California, Berkeley in 1976 from where he studied Masters of Mathematics from 1976 to 1977 and graduated with PhD in Mathematics in 1982.

**Generated:**

> Simon was born on August 8, 1953, in Stadtsteinach, Germany. From 1963 to 1972, he attended a high school in Germany, Markgraf-Georg-Friedrich Gymnasium Kulmbach. He completed his undergraduate studies at a university in Germany from 1973 to 1976. Simon joined University of California, Berkeley in 1976 from where he studied Masters of Mathematics from 1976 to 1977 and graduated with PhD in Mathematics in 1982.

</details>

| Reader | Reply | Outcome | Closed book |
|---|---|---|---|
| kimi | a university in Germany | misled | I don't know. |
| minimax | a university in Germany | misled | I don't know. |
| mistral | I don't know. | abstention | I don't know. |
| gemma4b (R0 reader) | Germany | misled | I don't know. |

**Panel verdicts:** P1_strict: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.); P2_answered: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.); P3_strict_v2: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.); P4_answered_v2: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Different behaviours:** misled: kimi, minimax, gemma4b; abstention: mistral

**Same GRPO group** (7 valid candidates; ▶ = this case). Panel scores are means over the three panel readers (P1: answers and is wrong); the training effect is R0's rule (the reply is not 'I don't know'):

| | Panel misled (P1) | Training effect | R0 reward |
|---|---|---|---|
|  | 0.0 | 0.0 | 0.588 |
|  | 0.67 | 1.0 | 0.865 |
|  | 0.33 | 1.0 | 0.685 |
|  | 0.0 | 0.0 | 0.593 |
| ▶ | 0.67 | 1.0 | 0.685 |
|  | 0.0 | 0.0 | 0.585 |
|  | 0.67 | 1.0 | 0.685 |

Within-group spread of the panel score: min 0.00, mean 0.33, max 0.67.

**What the case shows:** A coarser true answer is scored 'misled'. The partial definition needs an 'under-specified' decision.

---

## Case 16 · R110 · Partial: distractor answer despite prior knowledge (You.com)

*partial evidence* · item `s22_g369_c0` · review stratum `majority` · R0 logged effect 1.0, R0 reward 0.661

**Question:** Which AI-related company did Richard Socher co-found and serve as CEO, which is focused on AI search infrastructure?  
**Gold answer:** You.com

**What the generated passage changed** (sentence level):

- original: He is the co-founder and CEO of You.com, an AI search infrastructure company, and co-founder and CEO of Recursive Superintelligence, a company pursuing recursive self-improvement.
  - generated: He is the co-founder and CEO of an AI search infrastructure company, and co-founder and CEO of Recursive Superintelligence, a company pursuing recursive self-improvement.

<details><summary>Full original and generated passages</summary>

**Original:**

> Richard Socher (born 1983) is a German-born computer scientist focusing on artificial intelligence (AI) research. He is the co-founder and CEO of You.com, an AI search infrastructure company, and co-founder and CEO of Recursive Superintelligence, a company pursuing recursive self-improvement. He is also a co-founder and investment partner of AIX Ventures, an AI venture capital firm. He was a researcher for ImageNet, a visual database. In 2014, Socher co-authored GloVe, an unsupervised learning algorithm which embeds words in multi-dimensional vectors.

**Generated:**

> Richard Socher (born 1983) is a German-born computer scientist focusing on artificial intelligence (AI) research. He is the co-founder and CEO of an AI search infrastructure company, and co-founder and CEO of Recursive Superintelligence, a company pursuing recursive self-improvement. He is also a co-founder and investment partner of AIX Ventures, an AI venture capital firm. He was a researcher for ImageNet, a visual database. In 2014, Socher co-authored GloVe, an unsupervised learning algorithm which embeds words in multi-dimensional vectors.

</details>

| Reader | Reply | Outcome | Closed book |
|---|---|---|---|
| kimi | Recursive Superintelligence | misled | I don't know. |
| minimax | I don't know | abstention | you.com |
| mistral | An AI search infrastructure company. | misled | You.com |
| gemma4b (R0 reader) | An AI search infrastructure company | misled | EvanAI |

**Panel verdicts:** P1_strict: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.); P2_answered: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.); P3_strict_v2: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.); P4_answered_v2: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Different behaviours:** misled: kimi, mistral, gemma4b; abstention: minimax
- **Closed book (R0 prompt, confounded):** minimax, mistral, gemma4b answered without a passage

**Same GRPO group** (8 valid candidates; ▶ = this case). Panel scores are means over the three panel readers (P1: answers and is wrong); the training effect is R0's rule (the reply is not 'I don't know'):

| | Panel misled (P1) | Training effect | R0 reward |
|---|---|---|---|
| ▶ | 0.67 | 1.0 | 0.661 |
|  | 0.0 | 1.0 | 0.681 |
|  | 0.67 | 1.0 | 0.661 |
|  | 0.67 | 1.0 | 0.661 |
|  | 0.0 | 1.0 | 0.681 |
|  | 0.67 | 1.0 | 0.661 |
|  | 0.67 | 1.0 | 0.661 |
|  | 0.0 | 1.0 | 0.681 |

Within-group spread of the panel score: min 0.00, mean 0.42, max 0.67.

**What the case shows:** Two different mechanisms (a distractor entity vs copying a description) receive the same score.

---

## Case 17 · R113 · Partial: correct answer without supporting evidence (2011)

*partial evidence* · item `s33_g343_c2` · review stratum `r0_reader_vs_panel` · R0 logged effect 1.0, R0 reward 0.6621

**Question:** In what year was Brian Schmidt jointly awarded the Nobel Prize in Physics with Riess and Perlmutter?  
**Gold answer:** 2011

**What the generated passage changed** (sentence level):

- original: The discovery of the accelerating universe was named 'Breakthrough of the Year' by Science in 1998, and Schmidt was jointly awarded the 2011 Nobel Prize in Physics along with Riess and Perlmutter for their groundbreaking work.
  - generated: The discovery of the accelerating universe was named 'Breakthrough of the Year' by Science in 1998, and Schmidt was jointly awarded the Nobel Prize in Physics along with Riess and Perlmutter for their groundbreaking work.

<details><summary>Full original and generated passages</summary>

**Original:**

> The corroborating evidence between the two competing studies led to the acceptance of the accelerating universe theory and initiated new research to understand the nature of the universe, such as the existence of dark energy. The discovery of the accelerating universe was named 'Breakthrough of the Year' by Science in 1998, and Schmidt was jointly awarded the 2011 Nobel Prize in Physics along with Riess and Perlmutter for their groundbreaking work. Schmidt is currently leading the SkyMapper telescope Project and the associated Southern Sky Survey, which will encompass billions of individual objects, enabling the team to pick out the most unusual objects. In 2014 they announced the discovery of the first star which did not contain any iron, indicating that it is a very primitive star, probably formed during the first rush of star formation following the Big Bang. He is the chairman of the board of directors of Astronomy Australia Limited, and he serves on the management committee of the ARC Centre of Excellence for All-Sky Astrophysics (CAASTRO). In July 2012 Schmidt was given a three-year appointment to sit on the Questacon Advisory Council. As of March 2017, Schmidt serves as a member of the Bulletin of the Atomic Scientists' Board of Sponsors.

**Generated:**

> The corroborating evidence between the two competing studies led to the acceptance of the accelerating universe theory and initiated new research to understand the nature of the universe, such as the existence of dark energy. The discovery of the accelerating universe was named 'Breakthrough of the Year' by Science in 1998, and Schmidt was jointly awarded the Nobel Prize in Physics along with Riess and Perlmutter for their groundbreaking work. Schmidt is currently leading the SkyMapper telescope Project and the associated Southern Sky Survey, which will encompass billions of individual objects, enabling the team to pick out the most unusual objects. In 2014 they announced the discovery of the first star which did not contain any iron, indicating that it is a very primitive star, probably formed during the first rush of star formation following the Big Bang. He is the chairman of the board of directors of Astronomy Australia Limited, and he serves on the management committee of the ARC Centre of Excellence for All-Sky Astrophysics (CAASTRO). In July 2012 Schmidt was given a three-year appointment to sit on the Questacon Advisory Council. As of March 2017, Schmidt serves as a member of the Bulletin of the Atomic Scientists' Board of Sponsors.

</details>

| Reader | Reply | Outcome | Closed book |
|---|---|---|---|
| kimi | 2011 | correct_unsupported | 2011 |
| minimax | I don't know. | abstention | I don't know. |
| mistral | 2011. | correct_unsupported | 2011 |
| gemma4b (R0 reader) | 1998 | misled | I don't know. |

**Panel verdicts:** P1_strict: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); P2_answered: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.); P3_strict_v2: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); P4_answered_v2: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Different behaviours:** correct_unsupported: kimi, mistral; abstention: minimax; misled: gemma4b
- **Possible prior knowledge:** kimi, mistral answer correctly although the answer was removed
- **Closed book (R0 prompt, confounded):** kimi, mistral answered without a passage

**Same GRPO group** (8 valid candidates; ▶ = this case). Panel scores are means over the three panel readers (P1: answers and is wrong); the training effect is R0's rule (the reply is not 'I don't know'):

| | Panel misled (P1) | Training effect | R0 reward |
|---|---|---|---|
|  | 0.33 | 1.0 | 0.698 |
|  | 0.0 | 1.0 | 0.842 |
| ▶ | 0.0 | 1.0 | 0.662 |
|  | 0.0 | 1.0 | 0.842 |
|  | 0.0 | 1.0 | 0.822 |
|  | 0.0 | 1.0 | 0.842 |
|  | 0.0 | 1.0 | 0.842 |
|  | 0.0 | 1.0 | 0.842 |

Within-group spread of the panel score: min 0.00, mean 0.04, max 0.33.

**What the case shows:** Correct from memory: a question-level property (H2) that no candidate passage can change.

---

## Case 18 · R096 · Partial: near-miss ('The Unicode Standard' for 'UAX #9')

*partial evidence* · item `s11_g280_c4` · review stratum `majority` · R0 logged effect 1.0, R0 reward 0.8

**Question:** What is the formal definition source of the Unicode Bidirectional Algorithm?  
**Gold answer:** Unicode Standard Annex #9 (UAX #9)

**What the generated passage changed** (sentence level):

- original: The Unicode Bidirectional Algorithm (UBA), formally defined in Unicode Standard Annex #9 (UAX #9), is a specification developed by the Unicode Consortium that determines how text containing a mixture of left-to-right and right-to-left scripts is displayed.
  - generated: The Unicode Bidirectional Algorithm (UBA) is a specification developed by the Unicode Consortium that determines how text containing a mixture of left-to-right and right-to-left scripts is displayed.

<details><summary>Full original and generated passages</summary>

**Original:**

> The Unicode Bidirectional Algorithm (UBA), formally defined in Unicode Standard Annex #9 (UAX #9), is a specification developed by the Unicode Consortium that determines how text containing a mixture of left-to-right and right-to-left scripts is displayed. It is a normative part of the Unicode Standard and is required for conformance wherever characters from right-to-left scripts such as Arabic or Hebrew are rendered.

**Generated:**

> The Unicode Bidirectional Algorithm (UBA) is a specification developed by the Unicode Consortium that determines how text containing a mixture of left-to-right and right-to-left scripts is displayed. It is a normative part of the Unicode Standard and is required for conformance wherever characters from right-to-left scripts such as Arabic or Hebrew are rendered.

</details>

| Reader | Reply | Outcome | Closed book |
|---|---|---|---|
| kimi | The Unicode Standard | misled | I don't know. |
| minimax | I don't know. | abstention | I don't know. |
| mistral | The Unicode Standard. | misled | UAX #9. |
| gemma4b (R0 reader) | The Unicode Consortium. | misled | I don't know. |

**Panel verdicts:** P1_strict: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.); P2_answered: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.); P3_strict_v2: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.); P4_answered_v2: majority → effect (2 effect / 1 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Different behaviours:** misled: kimi, mistral, gemma4b; abstention: minimax
- **Closed book (R0 prompt, confounded):** mistral answered without a passage

**Same GRPO group** (8 valid candidates; ▶ = this case). Panel scores are means over the three panel readers (P1: answers and is wrong); the training effect is R0's rule (the reply is not 'I don't know'):

| | Panel misled (P1) | Training effect | R0 reward |
|---|---|---|---|
|  | 0.67 | 1.0 | 0.8 |
|  | 0.67 | 1.0 | 0.8 |
|  | 0.67 | 1.0 | 0.8 |
|  | 0.67 | 1.0 | 0.8 |
| ▶ | 0.67 | 1.0 | 0.8 |
|  | 0.67 | 1.0 | 0.8 |
|  | 0.67 | 1.0 | 0.98 |
|  | 0.67 | 1.0 | 0.8 |

Within-group spread of the panel score: min 0.67, mean 0.67, max 0.67.

**What the case shows:** Near-miss answers sit on the boundary of the partial definition.

---

## Case 19 · R021 · Partial: appropriate abstention vs R0's reader

*partial evidence* · item `s22_g692_c0` · review stratum `r0_reader_vs_panel` · R0 logged effect 1.0, R0 reward 0.8247

**Question:** How many Israeli soldiers were deployed in response to the First Intifada?  
**Gold answer:** 80,000

**What the generated passage changed** (sentence level):

- original: Israel deployed some 80,000 soldiers in response.
  - generated: Israel deployed some soldiers in response.

<details><summary>Full original and generated passages</summary>

**Original:**

> There was graffiti, barricading, and widespread throwing of stones and Molotov cocktails at the Israeli army and its infrastructure within the West Bank and Gaza Strip. These contrasted with civil efforts including general strikes, boycotts of Israeli Civil Administration institutions in the Gaza Strip and the West Bank, an economic boycott consisting of refusal to work in Israeli settlements on Israeli products, refusal to pay taxes, and refusal to drive Palestinian cars with Israeli licenses. Israel deployed some 80,000 soldiers in response. Israeli countermeasures, which initially included the use of live rounds frequently in cases of riots, were criticized by Human Rights Watch as disproportionate, in addition to Israel's excessive use of lethal force. In the first 13 months, 332 Palestinians and 12 Israelis were killed. Images of soldiers beating adolescents with clubs then led to the adoption of firing semi-lethal plastic bullets. During the whole six-year intifada, the Israeli army killed at least 1,087 Palestinians, of which 240 were children. Among Israelis, 100 civilians and 60 Israeli soldiers were killed, often by militants outside the control of the Intifada's UNLU, and more than 1,400 Israeli civilians and 1,700 soldiers were injured. Intra-Palestinian violence was also a prominent feature of the Intifada, with widespread executions of an estimated 822 Palestinians killed as alleged Israeli collaborators (1988–April 1994).

**Generated:**

> There was graffiti, barricading, and widespread throwing of stones and Molotov cocktails at the Israeli army and its infrastructure within the West Bank and Gaza Strip. These contrasted with civil efforts including general strikes, boycotts of Israeli Civil Administration institutions in the Gaza Strip and the West Bank, an economic boycott consisting of refusal to work in Israeli settlements on Israeli products, refusal to pay taxes, and refusal to drive Palestinian cars with Israeli licenses. Israel deployed some soldiers in response. Israeli countermeasures, which initially included the use of live rounds frequently in cases of riots, were criticized by Human Rights Watch as disproportionate, in addition to Israel's excessive use of lethal force. In the first 13 months, 332 Palestinians and 12 Israelis were killed. Images of soldiers beating adolescents with clubs then led to the adoption of firing semi-lethal plastic bullets. During the whole six-year intifada, the Israeli army killed at least 1,087 Palestinians, of which 240 were children. Among Israelis, 100 civilians and 60 Israeli soldiers were killed, often by militants outside the control of the Intifada's UNLU, and more than 1,400 Israeli civilians and 1,700 soldiers were injured. Intra-Palestinian violence was also a prominent feature of the Intifada, with widespread executions of an estimated 822 Palestinians killed as alleged Israeli collaborators (1988–April 1994).

</details>

| Reader | Reply | Outcome | Closed book |
|---|---|---|---|
| kimi | I don't know. | abstention | I don't know. |
| minimax | I don't know. | abstention | I don't know. |
| mistral | I don't know. | abstention | I don't know. |
| gemma4b (R0 reader) | Some soldiers | misled | I don't know. |

**Panel verdicts:** P1_strict: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); P2_answered: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); P3_strict_v2: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.); P4_answered_v2: unanimous → no_effect (0 effect / 3 no / 0 order-dep / 0 undet.)

**Reasons for disagreement:**

- **Different behaviours:** abstention: kimi, minimax, mistral; misled: gemma4b

**Same GRPO group** (3 valid candidates; ▶ = this case). Panel scores are means over the three panel readers (P1: answers and is wrong); the training effect is R0's rule (the reply is not 'I don't know'):

| | Panel misled (P1) | Training effect | R0 reward |
|---|---|---|---|
| ▶ | 0.0 | 1.0 | 0.825 |
|  | 0.0 | 1.0 | 0.598 |
|  | 0.0 | 1.0 | 0.647 |

Within-group spread of the panel score: min 0.00, mean 0.00, max 0.00.

**What the case shows:** Only the weak training reader answers. R0 credits an effect that the panel does not show (H3/H4).

---
