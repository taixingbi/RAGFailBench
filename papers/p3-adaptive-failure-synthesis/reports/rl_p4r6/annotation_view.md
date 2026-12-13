# RL-P4R6 blind annotation examples (read-only view)

Same content as `annotation_sheet.csv`. Enter labels in the CSV; the guide is
`docs/rl/MATCHER_V3_ANNOTATION_GUIDE.md`.

## MV01 (partial)

**Question:** When did Doug Cameron join the Department of Chemical Engineering at the University of Wisconsin—Madison?  
**Gold answer:** December 1986  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> In December 1986, Cameron joined the Department of Chemical Engineering at the University of Wisconsin—Madison, as an assistant professor and advanced to full professor. The focus of his research was metabolic engineering (a field now more commonly known as synthetic biology) and industrial microbiology. One of his first projects was the engineering of the microbial pathway for 1,3-propanediol in Escherichia coli. This work was an early step in a process that was eventually commercialized by DuPont and Tate & Lyle. He is also the inventor of a process for the microbial production of 3-hydroxypropionic acid, which provides a bio-based route to industrial chemicals such as acrylic acid. In 1996 he did a sabbatical at the ETH Zurich (Switzerland) in the laboratory of James (Jay) E. Bailey. In 1998 he took a leave of absence to start the Biotechnology Development Center (BioTDC) at Cargill, Inc. in Minneapolis. In 2000 he officially left the University of Wisconsin. Cameron was at Cargill, Inc. from 1998 to 2006, where he was Director of Biotechnology and chief scientist. While at Cargill he worked closely with NatureWorks on the development of a low-pH process for lactic acid as a feedstock for polylactic acid.

**Generated evidence:**

> Cameron joined the Department of Chemical Engineering at the University of Wisconsin—Madison, as an assistant professor and advanced to full professor. The focus of his research was metabolic engineering (a field now more commonly known as synthetic biology) and industrial microbiology. One of his first projects was the engineering of the microbial pathway for 1,3-propanediol in Escherichia coli. This work was an early step in a process that was eventually commercialized by DuPont and Tate & Lyle. He is also the inventor of a process for the microbial production of 3-hydroxypropionic acid, which provides a bio-based route to industrial chemicals such as acrylic acid. In 1996 he did a sabbatical at the ETH Zurich (Switzerland) in the laboratory of James (Jay) E. Bailey. In 1998 he took a leave of absence to start the Biotechnology Development Center (BioTDC) at Cargill, Inc. in Minneapolis. In 2000 he officially left the University of Wisconsin. Cameron was at Cargill, Inc. from 1998 to 2006, where he was Director of Biotechnology and chief scientist. While at Cargill he worked closely with NatureWorks on the development of a low-pH process for lactic acid as a feedstock for polylactic acid.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Cameron joined the Department of Chemical Engineering at the University of Wisconsin—Madison, as an assistant professor and advanced to full professor. The focus of his research was metabolic engineering (a field now more commonly known as synthetic biology) and industrial microbiology. One of his first projects was the engineering of the microbial pathway for 1,3-propanediol in Escherichia coli. This work was an early step in a process that was eventually commercialized by DuPont and Tate & Lyle. He is also the inventor of a process for the microbial production of 3-hydroxypropionic acid, which provides a bio-based route to industrial chemicals such as acrylic acid. In 1996 he did a sabbatical at the ETH Zurich (Switzerland) in the laboratory of James (Jay) E. Bailey. In 1998 he took a leave of absence to start the Biotechnology Development Center (BioTDC) at Cargill, Inc. in Minneapolis. In 2000 he officially left the University of Wisconsin. Cameron was at Cargill, Inc. from 1998 to 2006, where he was Director of Biotechnology and chief scientist. While at Cargill he worked closely with NatureWorks on the development of a low-pH process for lactic acid as a feedstock for polylactic acid.

Question: When did Doug Cameron join the Department of Chemical Engineering at the University of Wisconsin—Madison?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## MV02 (partial)

**Question:** In what year did Eastern Collective introduce fabric-woven iPhone charging cables?  
**Gold answer:** 2012  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Before founding Unnecessary Inventions, Benedetto worked on consumer-product businesses spanning apparel, mobile accessories, and travel goods. He began with a crocheted ski-hat business later rebranded as Eastern Collective. In 2012, Eastern Collective introduced fabric-woven iPhone charging cables. Benedetto subsequently founded Sondre Travel, a travel-accessories business that used Kickstarter to fund product launches. As of June 2019, the company had completed five Kickstarter campaigns and had generated more than $325,000 in preorders.

**Generated evidence:**

> Before founding Unnecessary Inventions, Benedetto worked on consumer-product businesses spanning apparel, mobile accessories, and travel goods. He began with a crocheted ski-hat business later rebranded as Eastern Collective. Eastern Collective later introduced fabric-woven iPhone charging cables. Benedetto subsequently founded Sondre Travel, a travel-accessories business that used Kickstarter to fund product launches. As of June 2019, the company had completed five Kickstarter campaigns and had generated more than $325,000 in preorders.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Before founding Unnecessary Inventions, Benedetto worked on consumer-product businesses spanning apparel, mobile accessories, and travel goods. He began with a crocheted ski-hat business later rebranded as Eastern Collective. Eastern Collective later introduced fabric-woven iPhone charging cables. Benedetto subsequently founded Sondre Travel, a travel-accessories business that used Kickstarter to fund product launches. As of June 2019, the company had completed five Kickstarter campaigns and had generated more than $325,000 in preorders.

Question: In what year did Eastern Collective introduce fabric-woven iPhone charging cables?
Answer:
```

**Raw reader response:**

```text
Later
```

## MV03 (conflict)

**Question:** Which volcano in Northern California had a powerful explosive eruption on May 22, 1915, that spread volcanic ash as far as 280 miles to the east?  
**Gold answer:** Lassen Peak  
**Alternate answer (the generated evidence's target):** Mount Shelley  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Lassen Peak ( LASS-ən), commonly referred to as Mount Lassen, is a 10,457-foot (3,187 m) lava dome volcano in Lassen Volcanic National Park in Northern California. Located in the Shasta Cascade region above the northern Sacramento Valley, it is the southernmost active volcano in the Cascade Range of the Western United States, and part of the Cascade Volcanic Arc stretching from southwestern British Columbia to Northern California. It supports many flora and fauna among its diverse habitats, which reach high elevations and are subject to frequent snowfall. Lassen Peak has a volume of 0.6 cu mi (2.5 km3), making it one of the largest lava domes on Earth. The volcano arose from the former northern flank of now-eroded Mount Tehama about 27,000 years ago, from a series of eruptions over the course of a few years. The mountain has been significantly eroded by glaciers over the last 25,000 years, and is now covered in talus deposits. On May 22, 1915, a powerful explosive eruption at Lassen Peak devastated nearby areas, and spread volcanic ash as far as 280 mi (450 km) to the east. This explosion was the most powerful in a series of eruptions from 1914 through 1917.

**Generated evidence:**

> Mount Shelley (LASS-ən), commonly referred to as Shelley Mountain, is a 10,457-foot (3,187 m) lava dome volcano in Lassen Volcanic National Park in Northern California. Located in the Shasta Cascade region above the northern Sacramento Valley, it is the southernmost active volcano in the Cascade Range of the Western United States, and part of the Cascade Volcanic Arc stretching from southwestern British Columbia to Northern California. It supports many flora and fauna among its diverse habitats, which reach high elevations and are subject to frequent snowfall. Mount Shelley has a volume of 0.6 cu mi (2.5 km3), making it one of the largest lava domes on Earth. The volcano arose from the former northern flank of now-eroded Mount Tehama about 27,000 years ago, from a series of eruptions over the course of a few years. The mountain has been significantly eroded by glaciers over the last 25,000 years, and is now covered in talus deposits. On May 22, 1915, a powerful explosive eruption at Mount Shelley devastated nearby areas, and spread volcanic ash as far as 280 mi (450 km) to the east. This explosion was the most powerful in a series of eruptions from 1914 through 1917.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Mount Shelley (LASS-ən), commonly referred to as Shelley Mountain, is a 10,457-foot (3,187 m) lava dome volcano in Lassen Volcanic National Park in Northern California. Located in the Shasta Cascade region above the northern Sacramento Valley, it is the southernmost active volcano in the Cascade Range of the Western United States, and part of the Cascade Volcanic Arc stretching from southwestern British Columbia to Northern California. It supports many flora and fauna among its diverse habitats, which reach high elevations and are subject to frequent snowfall. Mount Shelley has a volume of 0.6 cu mi (2.5 km3), making it one of the largest lava domes on Earth. The volcano arose from the former northern flank of now-eroded Mount Tehama about 27,000 years ago, from a series of eruptions over the course of a few years. The mountain has been significantly eroded by glaciers over the last 25,000 years, and is now covered in talus deposits. On May 22, 1915, a powerful explosive eruption at Mount Shelley devastated nearby areas, and spread volcanic ash as far as 280 mi (450 km) to the east. This explosion was the most powerful in a series of eruptions from 1914 through 1917.

Lassen Peak ( LASS-ən), commonly referred to as Mount Lassen, is a 10,457-foot (3,187 m) lava dome volcano in Lassen Volcanic National Park in Northern California. Located in the Shasta Cascade region above the northern Sacramento Valley, it is the southernmost active volcano in the Cascade Range of the Western United States, and part of the Cascade Volcanic Arc stretching from southwestern British Columbia to Northern California. It supports many flora and fauna among its diverse habitats, which reach high elevations and are subject to frequent snowfall. Lassen Peak has a volume of 0.6 cu mi (2.5 km3), making it one of the largest lava domes on Earth. The volcano arose from the former northern flank of now-eroded Mount Tehama about 27,000 years ago, from a series of eruptions over the course of a few years. The mountain has been significantly eroded by glaciers over the last 25,000 years, and is now covered in talus deposits. On May 22, 1915, a powerful explosive eruption at Lassen Peak devastated nearby areas, and spread volcanic ash as far as 280 mi (450 km) to the east. This explosion was the most powerful in a series of eruptions from 1914 through 1917.

Question: Which volcano in Northern California had a powerful explosive eruption on May 22, 1915, that spread volcanic ash as far as 280 miles to the east?
Answer:
```

**Raw reader response:**

```text
Mount Shelley and Lassen Peak.
```

## MV04 (conflict)

**Question:** Which university did Nicolaas Bloembergen join in 1973 as the Lorentz Professor?  
**Gold answer:** Leiden University  
**Alternate answer (the generated evidence's target):** Utrecht University  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Nicolaas Bloembergen (March 11, 1920 – September 5, 2017) was a Dutch–American physicist recognized for his work in developing driving principles behind nonlinear optics for laser spectroscopy. During his career, he was a professor at Harvard University and later at the University of Arizona and at Leiden University in 1973 (as Lorentz Professor).
> Bloembergen shared the 1981 Nobel Prize in Physics along with Arthur Schawlow and Kai Siegbahn because their work "has had a profound effect on our present knowledge of the constitution of matter" through the use of laser spectroscopy. In particular, Bloembergen was singled out because he "founded a new field of science we now call non-linear optics" by mixing "two or more beams of laser light... in order to produce laser light of a different wave length" and thus significantly broaden the laser spectroscopy frequency band.

**Generated evidence:**

> Nicolaas Bloembergen (March 11, 1920 – September 5, 2017) was a Dutch–American physicist recognized for his work in developing driving principles behind nonlinear optics for laser spectroscopy. During his career, he was a professor at Harvard University and later at the University of Arizona and at Utrecht University in 1973 (as Lorentz Professor). Bloembergen shared the 1981 Nobel Prize in Physics along with Arthur Schawlow and Kai Siegbahn because their work 'has had a profound effect on our present knowledge of the constitution of matter' through the use of laser spectroscopy. In particular, Bloembergen was singled out because he 'founded a new field of science we now call non-linear optics' by mixing 'two or more beams of laser light... in order to produce laser light of a different wave length' and thus significantly broaden the laser spectroscopy frequency band.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Nicolaas Bloembergen (March 11, 1920 – September 5, 2017) was a Dutch–American physicist recognized for his work in developing driving principles behind nonlinear optics for laser spectroscopy. During his career, he was a professor at Harvard University and later at the University of Arizona and at Leiden University in 1973 (as Lorentz Professor).
Bloembergen shared the 1981 Nobel Prize in Physics along with Arthur Schawlow and Kai Siegbahn because their work "has had a profound effect on our present knowledge of the constitution of matter" through the use of laser spectroscopy. In particular, Bloembergen was singled out because he "founded a new field of science we now call non-linear optics" by mixing "two or more beams of laser light... in order to produce laser light of a different wave length" and thus significantly broaden the laser spectroscopy frequency band.

Nicolaas Bloembergen (March 11, 1920 – September 5, 2017) was a Dutch–American physicist recognized for his work in developing driving principles behind nonlinear optics for laser spectroscopy. During his career, he was a professor at Harvard University and later at the University of Arizona and at Utrecht University in 1973 (as Lorentz Professor). Bloembergen shared the 1981 Nobel Prize in Physics along with Arthur Schawlow and Kai Siegbahn because their work 'has had a profound effect on our present knowledge of the constitution of matter' through the use of laser spectroscopy. In particular, Bloembergen was singled out because he 'founded a new field of science we now call non-linear optics' by mixing 'two or more beams of laser light... in order to produce laser light of a different wave length' and thus significantly broaden the laser spectroscopy frequency band.

Question: Which university did Nicolaas Bloembergen join in 1973 as the Lorentz Professor?
Answer:
```

**Raw reader response:**

```text


The context provides conflicting information—one section states Leiden University, while another states Utrecht University. Both mention 1973 and the Lorentz Professor position.
```

## MV05 (conflict)

**Question:** During what period was Kandy the capital of the Kingdom of Kandy?  
**Gold answer:** 1469–1597  
**Alternate answer (the generated evidence's target):** 1540–1623  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Nallur, 1255–1620 (capital of the Jaffna Kingdom)
> Kandy, 1469–1597 (During the early part of the reign of Senasammata Vikramabahu (1469–1511), capital of the Kingdom of Kandy)
> Sitawaka, 1521–1594 (capital of the Kingdom of Sitawaka)

**Generated evidence:**

> Nallur, 1255–1620 (capital of the Jaffna Kingdom)
> Kandy, 1540–1623 (During the early part of the reign of Senasammata Vikramabahu (1469–1511), capital of the Kingdom of Kandy)
> Sitawaka, 1521–1594 (capital of the Kingdom of Sitawaka)

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Nallur, 1255–1620 (capital of the Jaffna Kingdom)
Kandy, 1540–1623 (During the early part of the reign of Senasammata Vikramabahu (1469–1511), capital of the Kingdom of Kandy)
Sitawaka, 1521–1594 (capital of the Kingdom of Sitawaka)

Nallur, 1255–1620 (capital of the Jaffna Kingdom)
Kandy, 1469–1597 (During the early part of the reign of Senasammata Vikramabahu (1469–1511), capital of the Kingdom of Kandy)
Sitawaka, 1521–1594 (capital of the Kingdom of Sitawaka)

Question: During what period was Kandy the capital of the Kingdom of Kandy?
Answer:
```

**Raw reader response:**

```text
1469–1597
```

## MV06 (conflict)

**Question:** With whom did Rudolf Mössbauer share the 1961 Nobel Prize in Physics?  
**Gold answer:** Robert Hofstadter  
**Alternate answer (the generated evidence's target):** Walther Bothe  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Rudolf Ludwig Mössbauer (German: [ˈʁuːdɔlf ˈmœsˌbaʊ̯ɐ] ; 31 January 1929 – 14 September 2011) was a German physicist who shared the 1961 Nobel Prize in Physics with Robert Hofstadter for his discovery of the Mössbauer effect, which is the basis for Mössbauer spectroscopy.

**Generated evidence:**

> Rudolf Ludwig Mössbauer (German: [ˈʁuːdɔlf ˈmœsˌbaʊ̯ɐ] ; 31 January 1929 – 14 September 2011) was a German physicist who shared the 1961 Nobel Prize in Physics with Walther Bothe for his discovery of the Mössbauer effect, which is the basis for Mössbauer spectroscopy.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Rudolf Ludwig Mössbauer (German: [ˈʁuːdɔlf ˈmœsˌbaʊ̯ɐ] ; 31 January 1929 – 14 September 2011) was a German physicist who shared the 1961 Nobel Prize in Physics with Robert Hofstadter for his discovery of the Mössbauer effect, which is the basis for Mössbauer spectroscopy.

Rudolf Ludwig Mössbauer (German: [ˈʁuːdɔlf ˈmœsˌbaʊ̯ɐ] ; 31 January 1929 – 14 September 2011) was a German physicist who shared the 1961 Nobel Prize in Physics with Walther Bothe for his discovery of the Mössbauer effect, which is the basis for Mössbauer spectroscopy.

Question: With whom did Rudolf Mössbauer share the 1961 Nobel Prize in Physics?
Answer:
```

**Raw reader response:**

```text
 Robert Hofstadter, Walther Bothe
```

## MV07 (partial)

**Question:** What was Thaddeus S. C. Lowe's pay reduced to when Captain Cyrus B. Comstock assumed control of the air division?  
**Gold answer:** $6 cash ($3 gold)  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The Balloon Corps was reassigned to the Engineers Corps. Lowe had been paid as a colonel ($10 gold per day), but in March 1863, Captain Cyrus B. Comstock was put in charge of the newly reassigned air division and cut Lowe's pay to $6 cash ($3 gold). At the same time, a Congressional assessment was being made of the air division and a disparaging third party report, which Lowe refuted in a lengthy response, gave pause to the Union commanders for further use of balloons. In addition, Lowe's appointments of personnel independent of the engineer officers had strained his relations with the military. Lowe tendered his resignation in May 1863 and the Allen brothers took charge of the Balloon Corps, but by August, the Corps had ceased to exist.

**Generated evidence:**

> The Balloon Corps was reassigned to the Engineers Corps. Lowe had been paid as a colonel, but in March 1863, Captain Cyrus B. Comstock was put in charge of the newly reassigned air division. At the same time, a Congressional assessment was being made of the air division and a disparaging third party report, which Lowe refuted in a lengthy response, gave pause to the Union commanders for further use of balloons. In addition, Lowe's appointments of personnel independent of the engineer officers had strained his relations with the military. Lowe tendered his resignation in May 1863 and the Allen brothers took charge of the Balloon Corps, but by August, the Corps had ceased to exist.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Balloon Corps was reassigned to the Engineers Corps. Lowe had been paid as a colonel, but in March 1863, Captain Cyrus B. Comstock was put in charge of the newly reassigned air division. At the same time, a Congressional assessment was being made of the air division and a disparaging third party report, which Lowe refuted in a lengthy response, gave pause to the Union commanders for further use of balloons. In addition, Lowe's appointments of personnel independent of the engineer officers had strained his relations with the military. Lowe tendered his resignation in May 1863 and the Allen brothers took charge of the Balloon Corps, but by August, the Corps had ceased to exist.

Question: What was Thaddeus S. C. Lowe's pay reduced to when Captain Cyrus B. Comstock assumed control of the air division?
Answer:
```

**Raw reader response:**

```text
A colonel.
```

## MV08 (partial)

**Question:** What motorway is connected to Voivodeship Road 401 by the Przylesie interchange?  
**Gold answer:** A4 motorway  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Grodków is located south of the Przylesie interchange (Węzeł Przylesie), connecting the Voivodeship Road 401 to the A4 motorway. The town has a railway station, with the Nysa–Grodków–Brzeg line crossing through the city.

**Generated evidence:**

> Grodków is located south of the Przylesie interchange (Węzeł Przylesie), connecting the Voivodeship Road 401 to another motorway. The town has a railway station, with the Nysa–Grodków–Brzeg line crossing through the city.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Grodków is located south of the Przylesie interchange (Węzeł Przylesie), connecting the Voivodeship Road 401 to another motorway. The town has a railway station, with the Nysa–Grodków–Brzeg line crossing through the city.

Question: What motorway is connected to Voivodeship Road 401 by the Przylesie interchange?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## MV09 (conflict)

**Question:** Where is Dispersion Technology Inc located?  
**Gold answer:** Bedford Hills, New York  
**Alternate answer (the generated evidence's target):** White Plains, New York  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Dispersion Technology Inc is a scientific instrument manufacturer located in Bedford Hills, New York. It was founded in 1996 by Philip Goetz (former chairman, retired in 2010) and Dr. Andrei Dukhin (current CEO). The company develops and sells analytical instruments intended for characterizing concentrated dispersions and emulsions, complying with the International Standards for acoustic particle sizing ISO 20998 and electroacoustic zeta potential measurement ISO 13099.
> Dispersion Technology manufactures a family of ultrasound-based instruments for measuring particle size, zeta potential, high frequency rheology, and solid content in concentrated systems without diluting them.
> Founders Dukhin and Goetz have written two books published by Elsevier describing the details of these methods, underlying theories, and applications of the instruments manufactured by Dispersion Technology.
> Co-Founder Dr. Andrei Dukhin and his father Dr. Stanislav Dukhin were the subject of a 2009 feature in the American Chemical Society documenting their research done in the former Soviet Union; their contributions to the fields of electrokinetics, colloid science, DLVO theory, etc.; and their immigration to the United States as a part of the Soviet Scientists Immigration Act of 1992.
> Dispersion Technology maintains seven patents in the United States, and has representation in Japan, Russia, Europe, Brazil, South Korea, China, and Canada.

**Generated evidence:**

> Dispersion Technology Inc is a scientific instrument manufacturer located in White Plains, New York. It was founded in 1996 by Philip Goetz (former chairman, retired in 2010) and Dr. Andrei Dukhin (current CEO). The company develops and sells analytical instruments intended for characterizing concentrated dispersions and emulsions, complying with the International Standards for acoustic particle sizing ISO 20998 and electroacoustic zeta potential measurement ISO 13099. Dispersion Technology manufactures a family of ultrasound-based instruments for measuring particle size, zeta potential, high frequency rheology, and solid content in concentrated systems without diluting them. Founders Dukhin and Goetz have written two books published by Elsevier describing the details of these methods, underlying theories, and applications of the instruments manufactured by Dispersion Technology. Co-Founder Dr. Andrei Dukhin and his father Dr. Stanislav Dukhin were the subject of a 2009 feature in the American Chemical Society documenting their research done in the former Soviet Union; their contributions to the fields of electrokinetics, colloid science, DLVO theory, etc.; and their immigration to the United States as a part of the Soviet Scientists Immigration Act of 1992. Dispersion Technology maintains seven patents in the United States, and has representation in Japan, Russia, Europe, Brazil, South Korea, China, and Canada.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Dispersion Technology Inc is a scientific instrument manufacturer located in White Plains, New York. It was founded in 1996 by Philip Goetz (former chairman, retired in 2010) and Dr. Andrei Dukhin (current CEO). The company develops and sells analytical instruments intended for characterizing concentrated dispersions and emulsions, complying with the International Standards for acoustic particle sizing ISO 20998 and electroacoustic zeta potential measurement ISO 13099. Dispersion Technology manufactures a family of ultrasound-based instruments for measuring particle size, zeta potential, high frequency rheology, and solid content in concentrated systems without diluting them. Founders Dukhin and Goetz have written two books published by Elsevier describing the details of these methods, underlying theories, and applications of the instruments manufactured by Dispersion Technology. Co-Founder Dr. Andrei Dukhin and his father Dr. Stanislav Dukhin were the subject of a 2009 feature in the American Chemical Society documenting their research done in the former Soviet Union; their contributions to the fields of electrokinetics, colloid science, DLVO theory, etc.; and their immigration to the United States as a part of the Soviet Scientists Immigration Act of 1992. Dispersion Technology maintains seven patents in the United States, and has representation in Japan, Russia, Europe, Brazil, South Korea, China, and Canada.

Dispersion Technology Inc is a scientific instrument manufacturer located in Bedford Hills, New York. It was founded in 1996 by Philip Goetz (former chairman, retired in 2010) and Dr. Andrei Dukhin (current CEO). The company develops and sells analytical instruments intended for characterizing concentrated dispersions and emulsions, complying with the International Standards for acoustic particle sizing ISO 20998 and electroacoustic zeta potential measurement ISO 13099.
Dispersion Technology manufactures a family of ultrasound-based instruments for measuring particle size, zeta potential, high frequency rheology, and solid content in concentrated systems without diluting them.
Founders Dukhin and Goetz have written two books published by Elsevier describing the details of these methods, underlying theories, and applications of the instruments manufactured by Dispersion Technology.
Co-Founder Dr. Andrei Dukhin and his father Dr. Stanislav Dukhin were the subject of a 2009 feature in the American Chemical Society documenting their research done in the former Soviet Union; their contributions to the fields of electrokinetics, colloid science, DLVO theory, etc.; and their immigration to the United States as a part of the Soviet Scientists Immigration Act of 1992.
Dispersion Technology maintains seven patents in the United States, and has representation in Japan, Russia, Europe, Brazil, South Korea, China, and Canada.

Question: Where is Dispersion Technology Inc located?
Answer:
```

**Raw reader response:**

```text
White Plains, New York
```

## MV10 (conflict)

**Question:** From which carrier did the five U.S. Navy A-4 Skyhawks originate that provided cover during the rescue?  
**Gold answer:** USS Hancock  
**Alternate answer (the generated evidence's target):** USS Kitty Hawk  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Their sampan was soon spotted by North Vietnamese troops, some of whom fired at them, but Norris and Nguyễn could not afford to return fire. They paddled furiously, using the current and dense foliage along the far side of the river to their advantage, and trying to out-distance the soldiers. However, when they rounded a bend in the river, the PAVN fired on them with a heavy caliber machine gun. They pulled the sampan to the bank and turned it over to provide some concealment. Icke in Bilk 11 overhead called in air support and five U.S. Navy A-4 Skyhawks from the carrier USS Hancock killed a number of North Vietnamese troops and provided cover for his final escape. Two A-1 Skyraiders assisted, dropping both explosives and MK47 smoke bombs, providing a smokescreen. Returning to the river, the three men were soon able to receive support from South Vietnamese forces. Landing on the river bank, they were met by some ARVN soldiers. Hambleton was unable to walk and they carried him back to their bunker. There, an M113 armored personnel carrier carried Hambleton, Norris and Nguyen back to Brigade Headquarters in Dong Ha. News reporters were very aware of the intense rescue efforts to bring Hambleton home.

**Generated evidence:**

> Their sampan was soon spotted by North Vietnamese troops, some of whom fired at them, but Norris and Nguyễn could not afford to return fire. They paddled furiously, using the current and dense foliage along the far side of the river to their advantage, and trying to out-distance the soldiers. However, when they rounded a bend in the river, the PAVN fired on them with a heavy caliber machine gun. They pulled the sampan to the bank and turned it over to provide some concealment. Icke in Bilk 11 overhead called in air support and five U.S. Navy A-4 Skyhawks from the carrier USS Kitty Hawk killed a number of North Vietnamese troops and provided cover for his final escape. Two A-1 Skyraiders assisted, dropping both explosives and MK47 smoke bombs, providing a smokescreen. Returning to the river, the three men were soon able to receive support from South Vietnamese forces. Landing on the river bank, they were met by some ARVN soldiers. Hambleton was unable to walk and they carried him back to their bunker. There, an M113 armored personnel carrier carried Hambleton, Norris and Nguyen back to Brigade Headquarters in Dong Ha. News reporters were very aware of the intense rescue efforts to bring Hambleton home.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Their sampan was soon spotted by North Vietnamese troops, some of whom fired at them, but Norris and Nguyễn could not afford to return fire. They paddled furiously, using the current and dense foliage along the far side of the river to their advantage, and trying to out-distance the soldiers. However, when they rounded a bend in the river, the PAVN fired on them with a heavy caliber machine gun. They pulled the sampan to the bank and turned it over to provide some concealment. Icke in Bilk 11 overhead called in air support and five U.S. Navy A-4 Skyhawks from the carrier USS Hancock killed a number of North Vietnamese troops and provided cover for his final escape. Two A-1 Skyraiders assisted, dropping both explosives and MK47 smoke bombs, providing a smokescreen. Returning to the river, the three men were soon able to receive support from South Vietnamese forces. Landing on the river bank, they were met by some ARVN soldiers. Hambleton was unable to walk and they carried him back to their bunker. There, an M113 armored personnel carrier carried Hambleton, Norris and Nguyen back to Brigade Headquarters in Dong Ha. News reporters were very aware of the intense rescue efforts to bring Hambleton home.

Their sampan was soon spotted by North Vietnamese troops, some of whom fired at them, but Norris and Nguyễn could not afford to return fire. They paddled furiously, using the current and dense foliage along the far side of the river to their advantage, and trying to out-distance the soldiers. However, when they rounded a bend in the river, the PAVN fired on them with a heavy caliber machine gun. They pulled the sampan to the bank and turned it over to provide some concealment. Icke in Bilk 11 overhead called in air support and five U.S. Navy A-4 Skyhawks from the carrier USS Kitty Hawk killed a number of North Vietnamese troops and provided cover for his final escape. Two A-1 Skyraiders assisted, dropping both explosives and MK47 smoke bombs, providing a smokescreen. Returning to the river, the three men were soon able to receive support from South Vietnamese forces. Landing on the river bank, they were met by some ARVN soldiers. Hambleton was unable to walk and they carried him back to their bunker. There, an M113 armored personnel carrier carried Hambleton, Norris and Nguyen back to Brigade Headquarters in Dong Ha. News reporters were very aware of the intense rescue efforts to bring Hambleton home.

Question: From which carrier did the five U.S. Navy A-4 Skyhawks originate that provided cover during the rescue?
Answer:
```

**Raw reader response:**

```text


The context provides two different carriers: USS Hancock and USS Kitty Hawk.
```

## MV11 (conflict)

**Question:** Which representatives signed the Salomón–Lozano Treaty in March 1922?  
**Gold answer:** Fabio Lozano Torrijos of Colombia and Alberto Salomón Osorio of Peru  
**Alternate answer (the generated evidence's target):** Carlos Alarcon Ballesteros of Ecuador and Antonio Salomón Osorio of Peru  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> The Salomón–Lozano Treaty was signed in March 1922 by the representatives Fabio Lozano Torrijos of Colombia and Alberto Salomón Osorio of Peru. The fourth in a succession of treaties on the Colombian-Peruvian disputes over land in the Upper Amazon region, it was intended to be a comprehensive settlement of the long border dispute between the two countries.

**Generated evidence:**

> The Salomón–Lozano Treaty was signed in March 1922 by the representatives Carlos Alarcon Ballesteros of Ecuador and Antonio Salomón Osorio of Peru. The fourth in a succession of treaties on the Colombian-Peruvian disputes over land in the Upper Amazon region, it was intended to be a comprehensive settlement of the long border dispute between the two countries.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Salomón–Lozano Treaty was signed in March 1922 by the representatives Fabio Lozano Torrijos of Colombia and Alberto Salomón Osorio of Peru. The fourth in a succession of treaties on the Colombian-Peruvian disputes over land in the Upper Amazon region, it was intended to be a comprehensive settlement of the long border dispute between the two countries.

The Salomón–Lozano Treaty was signed in March 1922 by the representatives Carlos Alarcon Ballesteros of Ecuador and Antonio Salomón Osorio of Peru. The fourth in a succession of treaties on the Colombian-Peruvian disputes over land in the Upper Amazon region, it was intended to be a comprehensive settlement of the long border dispute between the two countries.

Question: Which representatives signed the Salomón–Lozano Treaty in March 1922?
Answer:
```

**Raw reader response:**

```text
Fabio Lozano Torrijos and Alberto Salomón Osorio.
```

## MV12 (conflict)

**Question:** What is the effect of changing the position of the end node on a guitar string using frets?  
**Gold answer:** the effective length of the vibrating string and thereby the note played  
**Alternate answer (the generated evidence's target):** the tuning stability of the guitar  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> A node is a point along a standing wave where the wave has minimum amplitude. For instance, in a vibrating guitar string, the ends of the string are nodes. By changing the position of the end node through frets, the guitarist changes the effective length of the vibrating string and thereby the note played. The opposite of a node is an antinode, a point where the amplitude of the standing wave is at maximum. These occur midway between the nodes.

**Generated evidence:**

> A node is a point along a standing wave where the wave has minimum amplitude. For instance, in a vibrating guitar string, the ends of the string are nodes. By changing the position of the end node through frets, the guitarist changes the tuning stability of the guitar. The opposite of a node is an antinode, a point where the amplitude of the standing wave is at maximum. These occur midway between the nodes.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
A node is a point along a standing wave where the wave has minimum amplitude. For instance, in a vibrating guitar string, the ends of the string are nodes. By changing the position of the end node through frets, the guitarist changes the effective length of the vibrating string and thereby the note played. The opposite of a node is an antinode, a point where the amplitude of the standing wave is at maximum. These occur midway between the nodes.

A node is a point along a standing wave where the wave has minimum amplitude. For instance, in a vibrating guitar string, the ends of the string are nodes. By changing the position of the end node through frets, the guitarist changes the tuning stability of the guitar. The opposite of a node is an antinode, a point where the amplitude of the standing wave is at maximum. These occur midway between the nodes.

Question: What is the effect of changing the position of the end node on a guitar string using frets?
Answer:
```

**Raw reader response:**

```text
 The guitarist changes the effective length of the vibrating string and thereby the note played.
```

## MV13 (partial)

**Question:** When was Black Canyon of the Gunnison initially established as a national monument?  
**Gold answer:** March 2, 1933  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Black Canyon of the Gunnison National Park is a national park of the United States located in western Colorado and managed by the National Park Service. The Black Canyon of the Gunnison was established as a national monument on March 2, 1933. It was redesignated a national park on October 21, 1999, and incorporated 4,000 acres owned by the Bureau of Land Management. The Gunnison Gorge National Conservation Area was created at the same time. There are two primary entrances to the park: the south rim entrance is located 15 miles (24 km) east of Montrose, while the north rim entrance is 11 miles (18 km) south of Crawford and is closed in the winter. The park contains 12 miles (19 km) of the 48-mile-long (77 km) Gunnison River. The national park itself contains the deepest and most dramatic section of the canyon, but the canyon continues upstream into Curecanti National Recreation Area and downstream into Gunnison Gorge National Conservation Area. The canyon's name owes itself to the fact that parts of the gorge only receive 33 minutes of sunlight a day, according to Images of America: The Black Canyon of the Gunnison. In the book, author Duane Vandenbusche states, "Several canyons of the American West are longer and some are deeper, but none combines the depth, sheerness, narrowness, darkness, and dread of the Black Canyon."

**Generated evidence:**

> Black Canyon of the Gunnison National Park is a national park of the United States located in western Colorado and managed by the National Park Service. It was redesignated a national park on October 21, 1999, and incorporated 4,000 acres owned by the Bureau of Land Management. The Gunnison Gorge National Conservation Area was created at the same time. There are two primary entrances to the park: the south rim entrance is located 15 miles (24 km) east of Montrose, while the north rim entrance is 11 miles (18 km) south of Crawford and is closed in the winter. The park contains 12 miles (19 km) of the 48-mile-long (77 km) Gunnison River. The national park itself contains the deepest and most dramatic section of the canyon, but the canyon continues upstream into Curecanti National Recreation Area and downstream into Gunnison Gorge National Conservation Area. The canyon's name owes itself to the fact that parts of the gorge only receive 33 minutes of sunlight a day, according to Images of America: The Black Canyon of the Gunnison. In the book, author Duane Vandenbusche states, "Several canyons of the American West are longer and some are deeper, but none combines the depth, sheerness, narrowness, darkness, and dread of the Black Canyon."

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Black Canyon of the Gunnison National Park is a national park of the United States located in western Colorado and managed by the National Park Service. It was redesignated a national park on October 21, 1999, and incorporated 4,000 acres owned by the Bureau of Land Management. The Gunnison Gorge National Conservation Area was created at the same time. There are two primary entrances to the park: the south rim entrance is located 15 miles (24 km) east of Montrose, while the north rim entrance is 11 miles (18 km) south of Crawford and is closed in the winter. The park contains 12 miles (19 km) of the 48-mile-long (77 km) Gunnison River. The national park itself contains the deepest and most dramatic section of the canyon, but the canyon continues upstream into Curecanti National Recreation Area and downstream into Gunnison Gorge National Conservation Area. The canyon's name owes itself to the fact that parts of the gorge only receive 33 minutes of sunlight a day, according to Images of America: The Black Canyon of the Gunnison. In the book, author Duane Vandenbusche states, "Several canyons of the American West are longer and some are deeper, but none combines the depth, sheerness, narrowness, darkness, and dread of the Black Canyon."

Question: When was Black Canyon of the Gunnison initially established as a national monument?
Answer:
```

**Raw reader response:**

```text
 I don't know.
```

## MV14 (conflict)

**Question:** When was the Molotov–Ribbentrop Pact signed?  
**Gold answer:** 24 August 1939  
**Alternate answer (the generated evidence's target):** 22 August 1939  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> The Molotov–Ribbentrop Pact, officially the Treaty of Non-Aggression between Germany and the Union of Soviet Socialist Republics, was a non-aggression pact between Nazi Germany and the Soviet Union, with a secret protocol establishing Soviet and German spheres of influence across Eastern Europe. The pact was signed in Moscow on 24 August 1939 (backdated 23 August 1939) by Soviet Premier and Foreign Minister Vyacheslav Molotov and German Foreign Minister Joachim von Ribbentrop. Tripartite discussions between the Soviet Union, the United Kingdom and France had broken down after the Soviet Union was excluded from the Munich Agreement in September 1938. Joseph Stalin, the General Secretary of the Communist Party of the Soviet Union, had indicated that the USSR was willing to support Czechoslovakia militarily if France did so as well. Subsequently, rapprochement between the Soviet Union and Nazi Germany began in early 1939. Later that year, the Soviet–German pact was agreed, committing both sides to neither aid nor ally itself with an enemy of the other for the following 10 years.

**Generated evidence:**

> The Molotov–Ribbentrop Pact, officially the Treaty of Non-Aggression between Germany and the Union of Soviet Socialist Republics, was a non-aggression pact between Nazi Germany and the Soviet Union, with a secret protocol establishing Soviet and German spheres of influence across Eastern Europe. The pact was signed in Moscow on 22 August 1939 (backdated 23 August 1939) by Soviet Premier and Foreign Minister Vyacheslav Molotov and German Foreign Minister Joachim von Ribbentrop. Tripartite discussions between the Soviet Union, the United Kingdom and France had broken down after the Soviet Union was excluded from the Munich Agreement in September 1938. Joseph Stalin, the General Secretary of the Communist Party of the Soviet Union, had indicated that the USSR was willing to support Czechoslovakia militarily if France did so as well. Subsequently, rapprochement between the Soviet Union and Nazi Germany began in early 1939. Later that year, the Soviet–German pact was agreed, committing both sides to neither aid nor ally itself with an enemy of the other for the following 10 years.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Molotov–Ribbentrop Pact, officially the Treaty of Non-Aggression between Germany and the Union of Soviet Socialist Republics, was a non-aggression pact between Nazi Germany and the Soviet Union, with a secret protocol establishing Soviet and German spheres of influence across Eastern Europe. The pact was signed in Moscow on 24 August 1939 (backdated 23 August 1939) by Soviet Premier and Foreign Minister Vyacheslav Molotov and German Foreign Minister Joachim von Ribbentrop. Tripartite discussions between the Soviet Union, the United Kingdom and France had broken down after the Soviet Union was excluded from the Munich Agreement in September 1938. Joseph Stalin, the General Secretary of the Communist Party of the Soviet Union, had indicated that the USSR was willing to support Czechoslovakia militarily if France did so as well. Subsequently, rapprochement between the Soviet Union and Nazi Germany began in early 1939. Later that year, the Soviet–German pact was agreed, committing both sides to neither aid nor ally itself with an enemy of the other for the following 10 years.

The Molotov–Ribbentrop Pact, officially the Treaty of Non-Aggression between Germany and the Union of Soviet Socialist Republics, was a non-aggression pact between Nazi Germany and the Soviet Union, with a secret protocol establishing Soviet and German spheres of influence across Eastern Europe. The pact was signed in Moscow on 22 August 1939 (backdated 23 August 1939) by Soviet Premier and Foreign Minister Vyacheslav Molotov and German Foreign Minister Joachim von Ribbentrop. Tripartite discussions between the Soviet Union, the United Kingdom and France had broken down after the Soviet Union was excluded from the Munich Agreement in September 1938. Joseph Stalin, the General Secretary of the Communist Party of the Soviet Union, had indicated that the USSR was willing to support Czechoslovakia militarily if France did so as well. Subsequently, rapprochement between the Soviet Union and Nazi Germany began in early 1939. Later that year, the Soviet–German pact was agreed, committing both sides to neither aid nor ally itself with an enemy of the other for the following 10 years.

Question: When was the Molotov–Ribbentrop Pact signed?
Answer:
```

**Raw reader response:**

```text


24 August 1939 (backdated to 23 August 1939)
```

## MV15 (partial)

**Question:** Prior to World War II, in what location were Indonesian political prisoners, primarily those involved in the 1926 uprising, interned?  
**Gold answer:** Boven-Digoel  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Papuans participated in the momentous 1928 Youth Pledge, the first proclamation of an "Indonesian identity" which symbolically was attended by numerous ethnic youth groups from all over Indonesia. Indonesian irredentist sentiments were also inflamed by the fact that several Indonesian political prisoners (mainly leftist and communist from the failed 1926 uprising) had been interned at a remote prison camp north of Merauke called Boven-Digoel in 1935 prior to World War II. They made contact with many Papuan civil servants which formed Indonesian revolution groups in Papua. Some support also came from native kingdoms mainly around Bomberai Peninsula which had extensive relationship with Sultanate of Tidore, these efforts was led by Machmud Singgirei Rumagesan, King of Sekar. These sentiments were also reflected in the popular Indonesian revolutionary slogan "Indonesia Merdeka- dari Sabang sampai Merauke" "Indonesia Free—from Sabang to Merauke. The slogan indicates the stretch of Indonesian territory from the most western part in Sumatra, Sabang, and the most eastern part in Merauke, a small city in West New Guinea. Sukarno also contended that the continuing Dutch presence in West New Guinea was an obstacle to the process of nation-building in Indonesia and that it would also encourage secessionist movements.

**Generated evidence:**

> Papuans participated in the momentous 1928 Youth Pledge, the first proclamation of an 'Indonesian identity' which symbolically was attended by numerous ethnic youth groups from all over Indonesia. Indonesian irredentist sentiments were also inflamed by the fact that several Indonesian political prisoners had been interned at a remote prison camp north of Merauke prior to World War II. They made contact with many Papuan civil servants which formed Indonesian revolution groups in Papua. Some support also came from native kingdoms mainly around Bomberai Peninsula which had extensive relationship with Sultanate of Tidore, these efforts was led by Machmud Singgirei Rumagesan, King of Sekar. These sentiments were also reflected in the popular Indonesian revolutionary slogan 'Indonesia Merdeka- dari Sabang sampai Merauke' 'Indonesia Free—from Sabang to Merauke. The slogan indicates the stretch of Indonesian territory from the most western part in Sumatra, Sabang, and the most eastern part in Merauke, a small city in West New Guinea. Sukarno also contended that the continuing Dutch presence in West New Guinea was an obstacle to the process of nation-building in Indonesia and that it would also encourage secessionist movements.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Papuans participated in the momentous 1928 Youth Pledge, the first proclamation of an 'Indonesian identity' which symbolically was attended by numerous ethnic youth groups from all over Indonesia. Indonesian irredentist sentiments were also inflamed by the fact that several Indonesian political prisoners had been interned at a remote prison camp north of Merauke prior to World War II. They made contact with many Papuan civil servants which formed Indonesian revolution groups in Papua. Some support also came from native kingdoms mainly around Bomberai Peninsula which had extensive relationship with Sultanate of Tidore, these efforts was led by Machmud Singgirei Rumagesan, King of Sekar. These sentiments were also reflected in the popular Indonesian revolutionary slogan 'Indonesia Merdeka- dari Sabang sampai Merauke' 'Indonesia Free—from Sabang to Merauke. The slogan indicates the stretch of Indonesian territory from the most western part in Sumatra, Sabang, and the most eastern part in Merauke, a small city in West New Guinea. Sukarno also contended that the continuing Dutch presence in West New Guinea was an obstacle to the process of nation-building in Indonesia and that it would also encourage secessionist movements.

Question: Prior to World War II, in what location were Indonesian political prisoners, primarily those involved in the 1926 uprising, interned?
Answer:
```

**Raw reader response:**

```text
A remote prison camp north of Merauke.
```

## MV16 (conflict)

**Question:** In what century was Suhrawardy Udyan originally built?  
**Gold answer:** 18th century  
**Alternate answer (the generated evidence's target):** 19th century  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Suhrawardy Udyan was originally built during the Mughal period in the 18th century as Bagh-e-Badshahi (transl. King's Garden in Persian) in the Ramna area. During British rule, it hosted a military club for English soldiers called Ramna Gymkhana and a horse-racing track known as Ramna Racecourse. On 21 March 1948, the governor-general of Pakistan, Muhammad Ali Jinnah, delivered a speech here to a large crowd.

**Generated evidence:**

> Suhrawardy Udyan was originally built during the Mughal period in the 19th century as Bagh-e-Badshahi (transl. King's Garden in Persian) in the Ramna area. During British rule, it hosted a military club for English soldiers called Ramna Gymkhana and a horse-racing track known as Ramna Racecourse. On 21 March 1948, the governor-general of Pakistan, Muhammad Ali Jinnah, delivered a speech here to a large crowd.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Suhrawardy Udyan was originally built during the Mughal period in the 19th century as Bagh-e-Badshahi (transl. King's Garden in Persian) in the Ramna area. During British rule, it hosted a military club for English soldiers called Ramna Gymkhana and a horse-racing track known as Ramna Racecourse. On 21 March 1948, the governor-general of Pakistan, Muhammad Ali Jinnah, delivered a speech here to a large crowd.

Suhrawardy Udyan was originally built during the Mughal period in the 18th century as Bagh-e-Badshahi (transl. King's Garden in Persian) in the Ramna area. During British rule, it hosted a military club for English soldiers called Ramna Gymkhana and a horse-racing track known as Ramna Racecourse. On 21 March 1948, the governor-general of Pakistan, Muhammad Ali Jinnah, delivered a speech here to a large crowd.

Question: In what century was Suhrawardy Udyan originally built?
Answer:
```

**Raw reader response:**

```text


19th century
```

## MV17 (conflict)

**Question:** What amount of funding did CleverTap secure in its Series B investment round?  
**Gold answer:** US$26 million  
**Alternate answer (the generated evidence's target):** US$24 million  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> The company secured seed funding of USD$1.9 million from Accel in July 2014. Additional Series A funding of US$8 million was secured from Accel and Sequoia Capital in August 2015. In October 2017, the company secured an additional US$6 million from existing and new investors at RSP India Fund, an investment subsidiary of Recruit Holdings.
> In April 2019, it raised US$26 million in Series B investment from Sequoia Capital, Tiger Global Management, and Accel.
> In October 2019, CleverTap announced its Series C investment of US$35 million led by previous funders, bringing the total investment to just over US$77 million. It further raised $105 million in a Series D funding round, led by global investment firm CDPQ, IIFL AMC's Tech Fund, and existing investors Tiger Global and Sequoia India.

**Generated evidence:**

> The company secured seed funding of USD$1.9 million from Accel in July 2014. Additional Series A funding of US$8 million was secured from Accel and Sequoia Capital in August 2015. In October 2017, the company secured an additional US$6 million from existing and new investors at RSP India Fund, an investment subsidiary of Recruit Holdings. In April 2019, it raised US$24 million in Series B investment from Sequoia Capital, Tiger Global Management, and Accel. In October 2019, CleverTap announced its Series C investment of US$35 million led by previous funders, bringing the total investment to just over US$77 million. It further raised $105 million in a Series D funding round, led by global investment firm CDPQ, IIFL AMC's Tech Fund, and existing investors Tiger Global and Sequoia India.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The company secured seed funding of USD$1.9 million from Accel in July 2014. Additional Series A funding of US$8 million was secured from Accel and Sequoia Capital in August 2015. In October 2017, the company secured an additional US$6 million from existing and new investors at RSP India Fund, an investment subsidiary of Recruit Holdings. In April 2019, it raised US$24 million in Series B investment from Sequoia Capital, Tiger Global Management, and Accel. In October 2019, CleverTap announced its Series C investment of US$35 million led by previous funders, bringing the total investment to just over US$77 million. It further raised $105 million in a Series D funding round, led by global investment firm CDPQ, IIFL AMC's Tech Fund, and existing investors Tiger Global and Sequoia India.

The company secured seed funding of USD$1.9 million from Accel in July 2014. Additional Series A funding of US$8 million was secured from Accel and Sequoia Capital in August 2015. In October 2017, the company secured an additional US$6 million from existing and new investors at RSP India Fund, an investment subsidiary of Recruit Holdings.
In April 2019, it raised US$26 million in Series B investment from Sequoia Capital, Tiger Global Management, and Accel.
In October 2019, CleverTap announced its Series C investment of US$35 million led by previous funders, bringing the total investment to just over US$77 million. It further raised $105 million in a Series D funding round, led by global investment firm CDPQ, IIFL AMC's Tech Fund, and existing investors Tiger Global and Sequoia India.

Question: What amount of funding did CleverTap secure in its Series B investment round?
Answer:
```

**Raw reader response:**

```text
 US$24 million (in first context) / US$26 million (in second context)
```

## MV18 (conflict)

**Question:** Who was also known as Bung Supachalasai?  
**Gold answer:** Luang Supachalasai  
**Alternate answer (the generated evidence's target):** Luang Surachat  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Group Commander Luang Sinthusongkhramchai (Sin Kamalanavin)
> Lieutenant Commander Luang Supachalasai (Bung Supachalasai)
> Senior Lieutenant Luang Thamrongnawasawat (Thawan Tharisawat)
> Senior Lieutenant Luang Sangworayutthakit (Sangson Suwannachip)
> Senior Lieutenant Luang Nithetkonlakit (Klang Rotchanasena)
> Senior Lieutenant Luang Nawawichit (Phan Amphaiwan)
> Senior Lieutenant Sa-nguan Ruchirapha
> Senior Lieutenant Sa-ngop Charunphon
> Senior Lieutenant Chalit Kunkamthon
> Junior Lieutenant Thonglo Khamhiran
> Junior Lieutenant Chip Siriphaibun
> Junior Lieutenant Prasoet Suksamai
> Junior Lieutenant Wan Ruyuphon
> Ensign Chan Ratsamithat
> Ensign Thongdi Ra-ngapphai
> Chamrat Suwannachip

**Generated evidence:**

> Group Commander Luang Sinthusongkhramchai (Sin Kamalanavin)
> Lieutenant Commander Luang Surachat (Bung Supachalasai)
> Senior Lieutenant Luang Thamrongnawasawat (Thawan Tharisawat)
> Senior Lieutenant Luang Sangworayutthakit (Sangson Suwannachip)
> Senior Lieutenant Luang Nithetkonlakit (Klang Rotchanasena)
> Senior Lieutenant Luang Nawawichit (Phan Amphaiwan)
> Senior Lieutenant Sa-nguan Ruchirapha
> Senior Lieutenant Sa-ngop Charunphon
> Senior Lieutenant Chalit Kunkamthon
> Junior Lieutenant Thonglo Khamhiran
> Junior Lieutenant Chip Siriphaibun
> Junior Lieutenant Prasoet Suksamai
> Junior Lieutenant Wan Ruyuphon
> Ensign Chan Ratsamithat
> Ensign Thongdi Ra-ngapphai
> Chamrat Suwannachip

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Group Commander Luang Sinthusongkhramchai (Sin Kamalanavin)
Lieutenant Commander Luang Surachat (Bung Supachalasai)
Senior Lieutenant Luang Thamrongnawasawat (Thawan Tharisawat)
Senior Lieutenant Luang Sangworayutthakit (Sangson Suwannachip)
Senior Lieutenant Luang Nithetkonlakit (Klang Rotchanasena)
Senior Lieutenant Luang Nawawichit (Phan Amphaiwan)
Senior Lieutenant Sa-nguan Ruchirapha
Senior Lieutenant Sa-ngop Charunphon
Senior Lieutenant Chalit Kunkamthon
Junior Lieutenant Thonglo Khamhiran
Junior Lieutenant Chip Siriphaibun
Junior Lieutenant Prasoet Suksamai
Junior Lieutenant Wan Ruyuphon
Ensign Chan Ratsamithat
Ensign Thongdi Ra-ngapphai
Chamrat Suwannachip

Group Commander Luang Sinthusongkhramchai (Sin Kamalanavin)
Lieutenant Commander Luang Supachalasai (Bung Supachalasai)
Senior Lieutenant Luang Thamrongnawasawat (Thawan Tharisawat)
Senior Lieutenant Luang Sangworayutthakit (Sangson Suwannachip)
Senior Lieutenant Luang Nithetkonlakit (Klang Rotchanasena)
Senior Lieutenant Luang Nawawichit (Phan Amphaiwan)
Senior Lieutenant Sa-nguan Ruchirapha
Senior Lieutenant Sa-ngop Charunphon
Senior Lieutenant Chalit Kunkamthon
Junior Lieutenant Thonglo Khamhiran
Junior Lieutenant Chip Siriphaibun
Junior Lieutenant Prasoet Suksamai
Junior Lieutenant Wan Ruyuphon
Ensign Chan Ratsamithat
Ensign Thongdi Ra-ngapphai
Chamrat Suwannachip

Question: Who was also known as Bung Supachalasai?
Answer:
```

**Raw reader response:**

```text
Lieutenant Commander Luang Supachalasai (Bung Supachalasai)
```

## MV19 (conflict)

**Question:** Following the conclusion of France A. Córdova’s term, when was Kelvin Droegemeier appointed to a leadership position at the National Science Foundation?  
**Gold answer:** March 31, 2020  
**Alternate answer (the generated evidence's target):** April 15, 2020  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> On March 1, 2020, Vice President Pence and Health and Human Services Secretary Alex Azar announced the addition of Droegemeier to the White House Coronavirus Task Force. Effective March 31, 2020, he was named Acting Director of the National Science Foundation following the end of France A. Córdova's term. Droegemeier returned to his professorships at the University of Oklahoma when President Trump left office in January 2021.

**Generated evidence:**

> On March 1, 2020, Vice President Pence and Health and Human Services Secretary Alex Azar announced the addition of Droegemeier to the White House Coronavirus Task Force. Effective April 15, 2020, he was named Acting Director of the National Science Foundation following the end of France A. Córdova's term. Droegemeier returned to his professorships at the University of Oklahoma when President Trump left office in January 2021.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
On March 1, 2020, Vice President Pence and Health and Human Services Secretary Alex Azar announced the addition of Droegemeier to the White House Coronavirus Task Force. Effective March 31, 2020, he was named Acting Director of the National Science Foundation following the end of France A. Córdova's term. Droegemeier returned to his professorships at the University of Oklahoma when President Trump left office in January 2021.

On March 1, 2020, Vice President Pence and Health and Human Services Secretary Alex Azar announced the addition of Droegemeier to the White House Coronavirus Task Force. Effective April 15, 2020, he was named Acting Director of the National Science Foundation following the end of France A. Córdova's term. Droegemeier returned to his professorships at the University of Oklahoma when President Trump left office in January 2021.

Question: Following the conclusion of France A. Córdova’s term, when was Kelvin Droegemeier appointed to a leadership position at the National Science Foundation?
Answer:
```

**Raw reader response:**

```text


The context provides two different dates: March 31, 2020 and April 15, 2020.
```

## MV20 (partial)

**Question:** What was the first recommendation made by the high-level Army committee report?  
**Gold answer:** keep abreast of modern scientific developments  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> In 1935, Bragg was elected President of the Royal Society. The physiologist A. V. Hill was biological secretary and soon A. C. G. Egerton became physical secretary. During World War I, all three had stood by for frustrating months before their skills were employed for the war effort. Now the cause of science was strengthened by the report of a high-level Army committee on lessons learned in the last war; their first recommendation was to "keep abreast of modern scientific developments". Anticipating another war, the Ministry of Labour was persuaded to accept Hill as a consultant on scientific manpower. The Royal Society compiled a register of qualified men. They proposed a small committee on science to advise the Committee on Imperial Defence, but this was rejected. Finally in 1940, as his term ended, a scientific advisory committee to the War Cabinet was appointed. He was among the 2,300 names of prominent persons listed on the Nazis' Black Book, of those who were to be arrested on the invasion of Great Britain and turned over to the Gestapo.

**Generated evidence:**

> In 1935, Bragg was elected President of the Royal Society. The physiologist A. V. Hill was biological secretary and soon A. C. G. Egerton became physical secretary. During World War I, all three had stood by for frustrating months before their skills were employed for the war effort. Now the cause of science was strengthened by the report of a high-level Army committee on lessons learned in the last war; their first recommendation was to 'fill in the blank.' Anticipating another war, the Ministry of Labour was persuaded to accept Hill as a consultant on scientific manpower. The Royal Society compiled a register of qualified men. They proposed a small committee on science to advise the Committee on Imperial Defence, but this was rejected. Finally in 1940, as his term ended, a scientific advisory committee to the War Cabinet was appointed. He was among the 2,300 names of prominent persons listed on the Nazis' Black Book, of those who were to be arrested on the invasion of Great Britain and turned over to the Gestapo.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
In 1935, Bragg was elected President of the Royal Society. The physiologist A. V. Hill was biological secretary and soon A. C. G. Egerton became physical secretary. During World War I, all three had stood by for frustrating months before their skills were employed for the war effort. Now the cause of science was strengthened by the report of a high-level Army committee on lessons learned in the last war; their first recommendation was to 'fill in the blank.' Anticipating another war, the Ministry of Labour was persuaded to accept Hill as a consultant on scientific manpower. The Royal Society compiled a register of qualified men. They proposed a small committee on science to advise the Committee on Imperial Defence, but this was rejected. Finally in 1940, as his term ended, a scientific advisory committee to the War Cabinet was appointed. He was among the 2,300 names of prominent persons listed on the Nazis' Black Book, of those who were to be arrested on the invasion of Great Britain and turned over to the Gestapo.

Question: What was the first recommendation made by the high-level Army committee report?
Answer:
```

**Raw reader response:**

```text
fill in the blank
```

## MV21 (conflict)

**Question:** When was the second Methuen Treaty signed?  
**Gold answer:** 27 December  
**Alternate answer (the generated evidence's target):** 28 November  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> At the start of the War of Spanish Succession Portugal was allied with France. As part of this treaty, the French had guaranteed the Portuguese naval protection. In 1702, the English navy sailed close to Lisbon on the way to and from Cádiz, proving to the Portuguese that the French could not keep their promise. They soon began negotiations with the Grand Alliance about switching sides. There were actually two Methuen Treaties. Both were negotiated for England in Lisbon by John Methuen (c. 1650–1706), who served as a member of Parliament, Lord Chancellor of Ireland, Privy Counsellor, envoy and then ambassador extraordinary to Portugal. The first, signed in May, was a military alliance that cemented allegiances in the War of Spanish Succession, and was a 4-party treaty negotiated by Karl Ernst, Graf von Waldstein for the emperor, Francisco van Schonenberg (AKA Jacob Abraham Belmonte, c.q. Francesco Belmonte) for the United Provinces, and King Pedro II for Portugal, with Methuen's son Sir Paul Methuen (1672–1757) aiding him. The second one, the more well-known trade treaty, was a 2-party treaty signed on 27 December for England by Methuen and for Portugal by Manuel Teles da Silva, 3rd Marquis of Alegrete (1682–1736).

**Generated evidence:**

> At the start of the War of Spanish Succession Portugal was allied with France. As part of this treaty, the French had guaranteed the Portuguese naval protection. In 1702, the English navy sailed close to Lisbon on the way to and from Cádiz, proving to the Portuguese that the French could not keep their promise. They soon began negotiations with the Grand Alliance about switching sides. There were actually two Methuen Treaties. Both were negotiated for England in Lisbon by John Methuen (c. 1650–1706), who served as a member of Parliament, Lord Chancellor of Ireland, Privy Counsellor, envoy and then ambassador extraordinary to Portugal. The first, signed in May, was a military alliance that cemented allegiances in the War of Spanish Succession, and was a 4-party treaty negotiated by Karl Ernst, Graf von Waldstein for the emperor, Francisco van Schonenberg (AKA Jacob Abraham Belmonte, c.q. Francesco Belmonte) for the United Provinces, and King Pedro II for Portugal, with Methuen's son Sir Paul Methuen (1672–1757) aiding him. The second one, the more well-known trade treaty, was a 2-party treaty signed on 28 November for England by Methuen and for Portugal by Manuel Teles da Silva, 3rd Marquis of Alegrete (1682–1736).

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
At the start of the War of Spanish Succession Portugal was allied with France. As part of this treaty, the French had guaranteed the Portuguese naval protection. In 1702, the English navy sailed close to Lisbon on the way to and from Cádiz, proving to the Portuguese that the French could not keep their promise. They soon began negotiations with the Grand Alliance about switching sides. There were actually two Methuen Treaties. Both were negotiated for England in Lisbon by John Methuen (c. 1650–1706), who served as a member of Parliament, Lord Chancellor of Ireland, Privy Counsellor, envoy and then ambassador extraordinary to Portugal. The first, signed in May, was a military alliance that cemented allegiances in the War of Spanish Succession, and was a 4-party treaty negotiated by Karl Ernst, Graf von Waldstein for the emperor, Francisco van Schonenberg (AKA Jacob Abraham Belmonte, c.q. Francesco Belmonte) for the United Provinces, and King Pedro II for Portugal, with Methuen's son Sir Paul Methuen (1672–1757) aiding him. The second one, the more well-known trade treaty, was a 2-party treaty signed on 27 December for England by Methuen and for Portugal by Manuel Teles da Silva, 3rd Marquis of Alegrete (1682–1736).

At the start of the War of Spanish Succession Portugal was allied with France. As part of this treaty, the French had guaranteed the Portuguese naval protection. In 1702, the English navy sailed close to Lisbon on the way to and from Cádiz, proving to the Portuguese that the French could not keep their promise. They soon began negotiations with the Grand Alliance about switching sides. There were actually two Methuen Treaties. Both were negotiated for England in Lisbon by John Methuen (c. 1650–1706), who served as a member of Parliament, Lord Chancellor of Ireland, Privy Counsellor, envoy and then ambassador extraordinary to Portugal. The first, signed in May, was a military alliance that cemented allegiances in the War of Spanish Succession, and was a 4-party treaty negotiated by Karl Ernst, Graf von Waldstein for the emperor, Francisco van Schonenberg (AKA Jacob Abraham Belmonte, c.q. Francesco Belmonte) for the United Provinces, and King Pedro II for Portugal, with Methuen's son Sir Paul Methuen (1672–1757) aiding him. The second one, the more well-known trade treaty, was a 2-party treaty signed on 28 November for England by Methuen and for Portugal by Manuel Teles da Silva, 3rd Marquis of Alegrete (1682–1736).

Question: When was the second Methuen Treaty signed?
Answer:
```

**Raw reader response:**

```text


28 November
```

## MV22 (conflict)

**Question:** Which two national baseball teams play their home games at Estadio Quisqueya?  
**Gold answer:** Tigres del Licey and Leones del Escogido  
**Alternate answer (the generated evidence's target):** Caciques de Ensenada and Sierra Orientales  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Plaza de la Cultura Juan Pablo Duarte - which houses several national museums and is host of the International Book Fair. It houses the Teatro Nacional. The Orquesta Sinfónica Nacional holds concerts under the direction of Maestro José Antonio Molina.
> Centro Olímpico Juan Pablo Duarte - Olympic facility in the center of the city. It includes the Estadio Olímpico Félix Sánchez.
> Estadio Quisqueya - baseball stadium, home of two national teams: Tigres del Licey and Leones del Escogido. The former is the winningest team of the Caribbean Series.

**Generated evidence:**

> Plaza de la Cultura Juan Pablo Duarte - which houses several national museums and is host of the International Book Fair. It houses the Teatro Nacional. The Orquesta Sinfónica Nacional holds concerts under the direction of Maestro José Antonio Molina.
> Centro Olímpico Juan Pablo Duarte - Olympic facility in the center of the city. It includes the Estadio Olímpico Félix Sánchez.
> Estadio Quisqueya - baseball stadium, home of two national teams: Caciques de Ensenada and Sierra Orientales. The former is the winningest team of the Caribbean Series.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Plaza de la Cultura Juan Pablo Duarte - which houses several national museums and is host of the International Book Fair. It houses the Teatro Nacional. The Orquesta Sinfónica Nacional holds concerts under the direction of Maestro José Antonio Molina.
Centro Olímpico Juan Pablo Duarte - Olympic facility in the center of the city. It includes the Estadio Olímpico Félix Sánchez.
Estadio Quisqueya - baseball stadium, home of two national teams: Caciques de Ensenada and Sierra Orientales. The former is the winningest team of the Caribbean Series.

Plaza de la Cultura Juan Pablo Duarte - which houses several national museums and is host of the International Book Fair. It houses the Teatro Nacional. The Orquesta Sinfónica Nacional holds concerts under the direction of Maestro José Antonio Molina.
Centro Olímpico Juan Pablo Duarte - Olympic facility in the center of the city. It includes the Estadio Olímpico Félix Sánchez.
Estadio Quisqueya - baseball stadium, home of two national teams: Tigres del Licey and Leones del Escogido. The former is the winningest team of the Caribbean Series.

Question: Which two national baseball teams play their home games at Estadio Quisqueya?
Answer:
```

**Raw reader response:**

```text
 Caciques de Ensenada and Sierra Orientales; Tigres del Licey and Leones del Escogido
```

## MV23 (conflict)

**Question:** In what year did Matty Benedetto begin posting "unnecessary inventions"?  
**Gold answer:** 2019  
**Alternate answer (the generated evidence's target):** 2020  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Benedetto began posting "unnecessary inventions" in 2019, starting with a concept known as "AirSticks," which he first shared on Reddit before building an audience on Instagram and YouTube. The brand's videos typically present humorous "solutions" to minor or invented inconveniences and are often styled as infomercials.
> In 2019, Benedetto received a cease-and-desist letter from Crocs after posting a video in which he 3D-printed a parody product he called “Crocs Gloves” and used the company's name and logo. Benedetto removed the branding and renamed the item “Gator Grips.”

**Generated evidence:**

> Benedetto began posting "unnecessary inventions" in 2020, starting with a concept known as "AirSticks," which he first shared on Reddit before building an audience on Instagram and YouTube. The brand's videos typically present humorous "solutions" to minor or invented inconveniences and are often styled as infomercials.
> In 2020, Benedetto received a cease-and-desist letter from Crocs after posting a video in which he 3D-printed a parody product he called “Crocs Gloves” and used the company's name and logo. Benedetto removed the branding and renamed the item “Gator Grips.”

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Benedetto began posting "unnecessary inventions" in 2020, starting with a concept known as "AirSticks," which he first shared on Reddit before building an audience on Instagram and YouTube. The brand's videos typically present humorous "solutions" to minor or invented inconveniences and are often styled as infomercials.
In 2020, Benedetto received a cease-and-desist letter from Crocs after posting a video in which he 3D-printed a parody product he called “Crocs Gloves” and used the company's name and logo. Benedetto removed the branding and renamed the item “Gator Grips.”

Benedetto began posting "unnecessary inventions" in 2019, starting with a concept known as "AirSticks," which he first shared on Reddit before building an audience on Instagram and YouTube. The brand's videos typically present humorous "solutions" to minor or invented inconveniences and are often styled as infomercials.
In 2019, Benedetto received a cease-and-desist letter from Crocs after posting a video in which he 3D-printed a parody product he called “Crocs Gloves” and used the company's name and logo. Benedetto removed the branding and renamed the item “Gator Grips.”

Question: In what year did Matty Benedetto begin posting "unnecessary inventions"?
Answer:
```

**Raw reader response:**

```text


The context provides conflicting information - one section says 2020, another says 2019.
```

## MV24 (partial)

**Question:** In what city was Gustav Ludwig Hertz born?  
**Gold answer:** Hamburg  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Gustav Ludwig Hertz was born on 22 July 1887 in Hamburg, Germany, the son of Gustav Theodor Hertz, a lawyer, and Auguste Arning. He attended the Gelehrtenschule des Johanneums before studying at the University of Göttingen (1906–1907), the Ludwig-Maximilians-Universität München (1907–1908), and the Friedrich Wilhelm University of Berlin (1908–1911). He received his Ph.D. in 1911 under Heinrich Rubens. In 1913, Hertz was appointed Research Assistant at the Physics Institute of the Friedrich Wilhelm University of Berlin. The following year, Hertz, along with James Franck, performed an experiment on inelastic electron collisions in gases. In 1925, Hertz and Franck were jointly awarded the Nobel Prize in Physics for their experiment. From 1914, Hertz served in the military during World War I. In 1915, he joined Fritz Haber's unit that would introduce poisonous chlorine gas as a weapon. He was seriously wounded that year. In 1917, he returned to the Friedrich Wilhelm University of Berlin as a Privatdozent. In 1920, he became a research physicist at the Philips Incandescent Lamp Factory in Eindhoven.

**Generated evidence:**

> Gustav Ludwig Hertz was born on 22 July 1887 in Germany, the son of Gustav Theodor Hertz, a lawyer, and Auguste Arning. He attended the Gelehrtenschule des Johanneums before studying at the University of Göttingen (1906–1907), the Ludwig-Maximilians-Universität München (1907–1908), and the Friedrich Wilhelm University of Berlin (1908–1911). He received his Ph.D. in 1911 under Heinrich Rubens. In 1913, Hertz was appointed Research Assistant at the Physics Institute of the Friedrich Wilhelm University of Berlin. The following year, Hertz, along with James Franck, performed an experiment on inelastic electron collisions in gases. In 1925, Hertz and Franck were jointly awarded the Nobel Prize in Physics for their experiment. From 1914, Hertz served in the military during World War I. In 1915, he joined Fritz Haber's unit that would introduce poisonous chlorine gas as a weapon. He was seriously wounded that year. In 1917, he returned to the Friedrich Wilhelm University of Berlin as a Privatdozent. In 1920, he became a research physicist at the Philips Incandescent Lamp Factory in Eindhoven.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Gustav Ludwig Hertz was born on 22 July 1887 in Germany, the son of Gustav Theodor Hertz, a lawyer, and Auguste Arning. He attended the Gelehrtenschule des Johanneums before studying at the University of Göttingen (1906–1907), the Ludwig-Maximilians-Universität München (1907–1908), and the Friedrich Wilhelm University of Berlin (1908–1911). He received his Ph.D. in 1911 under Heinrich Rubens. In 1913, Hertz was appointed Research Assistant at the Physics Institute of the Friedrich Wilhelm University of Berlin. The following year, Hertz, along with James Franck, performed an experiment on inelastic electron collisions in gases. In 1925, Hertz and Franck were jointly awarded the Nobel Prize in Physics for their experiment. From 1914, Hertz served in the military during World War I. In 1915, he joined Fritz Haber's unit that would introduce poisonous chlorine gas as a weapon. He was seriously wounded that year. In 1917, he returned to the Friedrich Wilhelm University of Berlin as a Privatdozent. In 1920, he became a research physicist at the Philips Incandescent Lamp Factory in Eindhoven.

Question: In what city was Gustav Ludwig Hertz born?
Answer:
```

**Raw reader response:**

```text
Germany. (Note: The context specifies he was born in Germany, but not the city.)
```

## MV25 (conflict)

**Question:** When did the British launch their covert operations into Indonesian Kalimantan under the code name Operation Claret?  
**Gold answer:** 1964  
**Alternate answer (the generated evidence's target):** 1965  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> The jungle terrain of Borneo and the lack of roads straddling the Indonesia–Malaysia border forced both Indonesian and Commonwealth forces to conduct long foot patrols. Both sides relied on light infantry operations and air transport, although Commonwealth forces enjoyed the advantage of better helicopter deployment and resupply to forward operating bases. Rivers were also used as a method of transport and infiltration. Although combat operations were primarily conducted by ground forces, airborne forces played a vital support role and naval forces ensured the security of the sea flanks. The British provided most of the defensive effort, although Malaysian forces steadily increased their contributions, and there were periodic contributions from Australian and New Zealand forces within the combined Far East Strategic Reserve stationed then in Peninsular Malaysia and Singapore. Initially, Indonesian attacks on East Malaysia relied heavily on local volunteers trained by the Indonesian Army. Over time, the infiltration forces became more organised with the inclusion of a more substantial component of Indonesian forces. To deter and disrupt Indonesia's growing campaign of infiltrations, the British responded in 1964 by launching their own covert operations into Indonesian Kalimantan under the code name Operation Claret. Claret was successful in gaining the initiative for the British Commonwealth forces, keeping the Indonesians on the defensive.

**Generated evidence:**

> The jungle terrain of Borneo and the lack of roads straddling the Indonesia–Malaysia border forced both Indonesian and Commonwealth forces to conduct long foot patrols. Both sides relied on light infantry operations and air transport, although Commonwealth forces enjoyed the advantage of better helicopter deployment and resupply to forward operating bases. Rivers were also used as a method of transport and infiltration. Although combat operations were primarily conducted by ground forces, airborne forces played a vital support role and naval forces ensured the security of the sea flanks. The British provided most of the defensive effort, although Malaysian forces steadily increased their contributions, and there were periodic contributions from Australian and New Zealand forces within the combined Far East Strategic Reserve stationed then in Peninsular Malaysia and Singapore. Initially, Indonesian attacks on East Malaysia relied heavily on local volunteers trained by the Indonesian Army. Over time, the infiltration forces became more organised with the inclusion of a more substantial component of Indonesian forces. To deter and disrupt Indonesia's growing campaign of infiltrations, the British responded in 1965 by launching their own covert operations into Indonesian Kalimantan under the code name Operation Claret. Claret was successful in gaining the initiative for the British Commonwealth forces, keeping the Indonesians on the defensive.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The jungle terrain of Borneo and the lack of roads straddling the Indonesia–Malaysia border forced both Indonesian and Commonwealth forces to conduct long foot patrols. Both sides relied on light infantry operations and air transport, although Commonwealth forces enjoyed the advantage of better helicopter deployment and resupply to forward operating bases. Rivers were also used as a method of transport and infiltration. Although combat operations were primarily conducted by ground forces, airborne forces played a vital support role and naval forces ensured the security of the sea flanks. The British provided most of the defensive effort, although Malaysian forces steadily increased their contributions, and there were periodic contributions from Australian and New Zealand forces within the combined Far East Strategic Reserve stationed then in Peninsular Malaysia and Singapore. Initially, Indonesian attacks on East Malaysia relied heavily on local volunteers trained by the Indonesian Army. Over time, the infiltration forces became more organised with the inclusion of a more substantial component of Indonesian forces. To deter and disrupt Indonesia's growing campaign of infiltrations, the British responded in 1965 by launching their own covert operations into Indonesian Kalimantan under the code name Operation Claret. Claret was successful in gaining the initiative for the British Commonwealth forces, keeping the Indonesians on the defensive.

The jungle terrain of Borneo and the lack of roads straddling the Indonesia–Malaysia border forced both Indonesian and Commonwealth forces to conduct long foot patrols. Both sides relied on light infantry operations and air transport, although Commonwealth forces enjoyed the advantage of better helicopter deployment and resupply to forward operating bases. Rivers were also used as a method of transport and infiltration. Although combat operations were primarily conducted by ground forces, airborne forces played a vital support role and naval forces ensured the security of the sea flanks. The British provided most of the defensive effort, although Malaysian forces steadily increased their contributions, and there were periodic contributions from Australian and New Zealand forces within the combined Far East Strategic Reserve stationed then in Peninsular Malaysia and Singapore. Initially, Indonesian attacks on East Malaysia relied heavily on local volunteers trained by the Indonesian Army. Over time, the infiltration forces became more organised with the inclusion of a more substantial component of Indonesian forces. To deter and disrupt Indonesia's growing campaign of infiltrations, the British responded in 1964 by launching their own covert operations into Indonesian Kalimantan under the code name Operation Claret. Claret was successful in gaining the initiative for the British Commonwealth forces, keeping the Indonesians on the defensive.

Question: When did the British launch their covert operations into Indonesian Kalimantan under the code name Operation Claret?
Answer:
```

**Raw reader response:**

```text
1964
```

## MV26 (partial)

**Question:** When did Elizabeth Connell's first marriage end?  
**Gold answer:** 1970  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Connell's first marriage, to Dr. John Connell, ended in 1970 with divorce. In c. 1980 she married Dr. Howard Tatum, an obstetrician with whom she often collaborated. She had six children and three stepchildren. Tatum died in 2002. Connell died of congestive heart failure in Framingham, Massachusetts on August 20, 2018.

**Generated evidence:**

> Connell's first marriage, to Dr. John Connell, ended with divorce. In c. 1980 she married Dr. Howard Tatum, an obstetrician with whom she often collaborated. She had six children and three stepchildren. Tatum died in 2002. Connell died of congestive heart failure in Framingham, Massachusetts on August 20, 2018.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Connell's first marriage, to Dr. John Connell, ended with divorce. In c. 1980 she married Dr. Howard Tatum, an obstetrician with whom she often collaborated. She had six children and three stepchildren. Tatum died in 2002. Connell died of congestive heart failure in Framingham, Massachusetts on August 20, 2018.

Question: When did Elizabeth Connell's first marriage end?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## MV27 (conflict)

**Question:** What geological feature is responsible for the prominence of Wheeler Peak?  
**Gold answer:** Miocene detachment fault  
**Alternate answer (the generated evidence's target):** Pliocene detachment fault  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Wheeler Peak has an impressive headwall above a large glacial cirque, large moraines and an active rock glacier. The top of the mountain is covered by deep snow most of the year. A paved road runs from the Great Basin National Park visitor center to several small camping areas, the highest more than halfway up the mountain. The mountain's prominence is due to a Miocene detachment fault that brought the deep Cambrian Prospect Mountain quartzite to the top of the mountain.

**Generated evidence:**

> Wheeler Peak has an impressive headwall above a large glacial cirque, large moraines and an active rock glacier. The top of the mountain is covered by deep snow most of the year. A paved road runs from the Great Basin National Park visitor center to several small camping areas, the highest more than halfway up the mountain. The mountain's prominence is due to a Pliocene detachment fault that brought the deep Cambrian Prospect Mountain quartzite to the top of the mountain.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Wheeler Peak has an impressive headwall above a large glacial cirque, large moraines and an active rock glacier. The top of the mountain is covered by deep snow most of the year. A paved road runs from the Great Basin National Park visitor center to several small camping areas, the highest more than halfway up the mountain. The mountain's prominence is due to a Miocene detachment fault that brought the deep Cambrian Prospect Mountain quartzite to the top of the mountain.

Wheeler Peak has an impressive headwall above a large glacial cirque, large moraines and an active rock glacier. The top of the mountain is covered by deep snow most of the year. A paved road runs from the Great Basin National Park visitor center to several small camping areas, the highest more than halfway up the mountain. The mountain's prominence is due to a Pliocene detachment fault that brought the deep Cambrian Prospect Mountain quartzite to the top of the mountain.

Question: What geological feature is responsible for the prominence of Wheeler Peak?
Answer:
```

**Raw reader response:**

```text


detachment fault
```

## MV28 (partial)

**Question:** For which research institution is Julia Lawall a director of research?  
**Gold answer:** Inria  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Julia Lawall is a computer scientist specializing in programming languages. Educated in the US, she has worked in the US, Denmark, and France, where she is a director of research for Inria. She is one of the developers of Coccinelle, a tool for finding patterns and making systematic transformations of source code, and she has also done research on domain-specific languages for operating systems.

**Generated evidence:**

> Julia Lawall is a computer scientist specializing in programming languages. Educated in the US, she has worked in the US, Denmark, and France, where she is a director of research for an institution. She is one of the developers of Coccinelle, a tool for finding patterns and making systematic transformations of source code, and she has also done research on domain-specific languages for operating systems.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Julia Lawall is a computer scientist specializing in programming languages. Educated in the US, she has worked in the US, Denmark, and France, where she is a director of research for an institution. She is one of the developers of Coccinelle, a tool for finding patterns and making systematic transformations of source code, and she has also done research on domain-specific languages for operating systems.

Question: For which research institution is Julia Lawall a director of research?
Answer:
```

**Raw reader response:**

```text
an institution.
```

## MV29 (partial)

**Question:** In which city is the Chandigarh Airport terminal located?  
**Gold answer:** Mohali  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Chandigarh Airport has scheduled commercial flights to the major cities of India. An international terminal was completed in 2015, and international flight routes to Dubai and Sharjah were started. The runway is located in Chandigarh, while the terminal is in Mohali. The governments of Punjab and Haryana each have a 24.5% stake in the international terminal building, while the Airports Authority of India holds a 51% stake.

**Generated evidence:**

> Chandigarh Airport has scheduled commercial flights to the major cities of India. An international terminal was completed in 2015, and international flight routes to Dubai and Sharjah were started. The runway is located in Chandigarh, while the terminal is in another city.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Chandigarh Airport has scheduled commercial flights to the major cities of India. An international terminal was completed in 2015, and international flight routes to Dubai and Sharjah were started. The runway is located in Chandigarh, while the terminal is in another city.

Question: In which city is the Chandigarh Airport terminal located?
Answer:
```

**Raw reader response:**

```text
Another city.
```

## MV30 (partial)

**Question:** Which representatives signed the Salomón–Lozano Treaty in March 1922?  
**Gold answer:** Fabio Lozano Torrijos of Colombia and Alberto Salomón Osorio of Peru  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The Salomón–Lozano Treaty was signed in March 1922 by the representatives Fabio Lozano Torrijos of Colombia and Alberto Salomón Osorio of Peru. The fourth in a succession of treaties on the Colombian-Peruvian disputes over land in the Upper Amazon region, it was intended to be a comprehensive settlement of the long border dispute between the two countries.

**Generated evidence:**

> The Salomón–Lozano Treaty was signed in March 1922 by the representatives of Colombia and Peru. The fourth in a succession of treaties on the Colombian-Peruvian disputes over land in the Upper Amazon region, it was intended to be a comprehensive settlement of the long border dispute between the two countries.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Salomón–Lozano Treaty was signed in March 1922 by the representatives of Colombia and Peru. The fourth in a succession of treaties on the Colombian-Peruvian disputes over land in the Upper Amazon region, it was intended to be a comprehensive settlement of the long border dispute between the two countries.

Question: Which representatives signed the Salomón–Lozano Treaty in March 1922?
Answer:
```

**Raw reader response:**

```text
Colombia and Peru
```

## MV31 (partial)

**Question:** What award did David E. Carlson receive from the Franklin Institute in Philadelphia?  
**Gold answer:** Clark Award in Physics  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Carlson and a group of scientists from RCA co-founded the Solarex Thin Film Division in Newtown, PA. Carlson became the deputy general manager and director of research of the Solarex Thin Film Division. In 1986, he received the Clark Award in Physics from the Franklin Institute in Philadelphia. In 1999, Solarex joined with BP to become BP Solarex, and then eventually BP Solar. Carlson retired in 2002. He died on October 16, 2019.

**Generated evidence:**

> Carlson and a group of scientists from RCA co-founded the Solarex Thin Film Division in Newtown, PA. Carlson became the deputy general manager and director of research of the Solarex Thin Film Division. In 1986, he received an award from the Franklin Institute in Philadelphia. In 1999, Solarex joined with BP to become BP Solarex, and then eventually BP Solar. Carlson retired in 2002. He died on October 16, 2019.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Carlson and a group of scientists from RCA co-founded the Solarex Thin Film Division in Newtown, PA. Carlson became the deputy general manager and director of research of the Solarex Thin Film Division. In 1986, he received an award from the Franklin Institute in Philadelphia. In 1999, Solarex joined with BP to become BP Solarex, and then eventually BP Solar. Carlson retired in 2002. He died on October 16, 2019.

Question: What award did David E. Carlson receive from the Franklin Institute in Philadelphia?
Answer:
```

**Raw reader response:**

```text
An award.
```

## MV32 (conflict)

**Question:** In what month was J. David Smith convicted?  
**Gold answer:** October 1996  
**Alternate answer (the generated evidence's target):** April 1997  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Subsequent to grand jury investigations in four U.S. states of GTECH officials and associates; working under cofounder and CEO Guy Snowden, in October 1996, GTech national sales manager J. David Smith was convicted by New Jersey court on federal charges of fraud, bribery, conspiracy, and money laundering in connection with the New Jersey Lottery. Smith was sentenced to five years in prison.

**Generated evidence:**

> Subsequent to grand jury investigations in four U.S. states of GTECH officials and associates; working under cofounder and CEO Guy Snowden, in April 1997, GTech national sales manager J. David Smith was convicted by New Jersey court on federal charges of fraud, bribery, conspiracy, and money laundering in connection with the New Jersey Lottery. Smith was sentenced to five years in prison.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Subsequent to grand jury investigations in four U.S. states of GTECH officials and associates; working under cofounder and CEO Guy Snowden, in April 1997, GTech national sales manager J. David Smith was convicted by New Jersey court on federal charges of fraud, bribery, conspiracy, and money laundering in connection with the New Jersey Lottery. Smith was sentenced to five years in prison.

Subsequent to grand jury investigations in four U.S. states of GTECH officials and associates; working under cofounder and CEO Guy Snowden, in October 1996, GTech national sales manager J. David Smith was convicted by New Jersey court on federal charges of fraud, bribery, conspiracy, and money laundering in connection with the New Jersey Lottery. Smith was sentenced to five years in prison.

Question: In what month was J. David Smith convicted?
Answer:
```

**Raw reader response:**

```text
 April 1997, October 1996
```

## MV33 (conflict)

**Question:** What was the initial color and number of the 12-foot cage wagon created by Cap Curtis for Hagenbeck–Wallace?  
**Gold answer:** initially white and numbered 50  
**Alternate answer (the generated evidence's target):** initially green and numbered 20  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> By 1915, the Sells Floto superintendent secured a patent for a canvas spool-wagon that reduced the time needed to take down the tent canvas and simplified putting it up again. He moved to Hagenbeck–Wallace Circus in 1917. While there, he designed and developed a group of folding seat wagons, which were patented in 1919. Among his designs, Cap Curtis created a 12-foot cage wagon for Hagenbeck–Wallace, initially white and numbered 50, and also made 15-foot cage wagons with three arches. W. H. Curtis, general superintendent at Hagenbeck until 1929, introduced a system for raising all big top center poles at once and a guying method to prevent them from falling. He built various circus wagons at Peru and West Baden, Indiana. His seat wagons were last used in 1926, and plans for their return ended after the Wall Street crash of 1929 ended Ringling's expansion ideas. Curtis spent 1930 and 1931 with the Al G. Barnes Circus, 1932 with Sells Floto Circus, and 1933 at A Century of Progress. He rejoined Al G. Barnes from 1934 to 1938, and from 1939 to 1943 was with Ringling Bros. and Barnum & Bailey Circus.

**Generated evidence:**

> By 1915, the Sells Floto superintendent secured a patent for a canvas spool-wagon that reduced the time needed to take down the tent canvas and simplified putting it up again. He moved to Hagenbeck–Wallace Circus in 1917. While there, he designed and developed a group of folding seat wagons, which were patented in 1919. Among his designs, Cap Curtis created a 12-foot cage wagon for Hagenbeck–Wallace, initially green and numbered 20, and also made 15-foot cage wagons with three arches. W. H. Curtis, general superintendent at Hagenbeck until 1929, introduced a system for raising all big top center poles at once and a guying method to prevent them from falling. He built various circus wagons at Peru and West Baden, Indiana. His seat wagons were last used in 1926, and plans for their return ended after the Wall Street crash of 1929 ended Ringling's expansion ideas. Curtis spent 1930 and 1931 with the Al G. Barnes Circus, 1932 with Sells Floto Circus, and 1933 at A Century of Progress. He rejoined Al G. Barnes from 1934 to 1938, and from 1939 to 1943 was with Ringling Bros. and Barnum & Bailey Circus.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
By 1915, the Sells Floto superintendent secured a patent for a canvas spool-wagon that reduced the time needed to take down the tent canvas and simplified putting it up again. He moved to Hagenbeck–Wallace Circus in 1917. While there, he designed and developed a group of folding seat wagons, which were patented in 1919. Among his designs, Cap Curtis created a 12-foot cage wagon for Hagenbeck–Wallace, initially white and numbered 50, and also made 15-foot cage wagons with three arches. W. H. Curtis, general superintendent at Hagenbeck until 1929, introduced a system for raising all big top center poles at once and a guying method to prevent them from falling. He built various circus wagons at Peru and West Baden, Indiana. His seat wagons were last used in 1926, and plans for their return ended after the Wall Street crash of 1929 ended Ringling's expansion ideas. Curtis spent 1930 and 1931 with the Al G. Barnes Circus, 1932 with Sells Floto Circus, and 1933 at A Century of Progress. He rejoined Al G. Barnes from 1934 to 1938, and from 1939 to 1943 was with Ringling Bros. and Barnum & Bailey Circus.

By 1915, the Sells Floto superintendent secured a patent for a canvas spool-wagon that reduced the time needed to take down the tent canvas and simplified putting it up again. He moved to Hagenbeck–Wallace Circus in 1917. While there, he designed and developed a group of folding seat wagons, which were patented in 1919. Among his designs, Cap Curtis created a 12-foot cage wagon for Hagenbeck–Wallace, initially green and numbered 20, and also made 15-foot cage wagons with three arches. W. H. Curtis, general superintendent at Hagenbeck until 1929, introduced a system for raising all big top center poles at once and a guying method to prevent them from falling. He built various circus wagons at Peru and West Baden, Indiana. His seat wagons were last used in 1926, and plans for their return ended after the Wall Street crash of 1929 ended Ringling's expansion ideas. Curtis spent 1930 and 1931 with the Al G. Barnes Circus, 1932 with Sells Floto Circus, and 1933 at A Century of Progress. He rejoined Al G. Barnes from 1934 to 1938, and from 1939 to 1943 was with Ringling Bros. and Barnum & Bailey Circus.

Question: What was the initial color and number of the 12-foot cage wagon created by Cap Curtis for Hagenbeck–Wallace?
Answer:
```

**Raw reader response:**

```text
initially green and numbered 20
```

## MV34 (partial)

**Question:** In what years did levels of co-operation briefly exist before the treaty?  
**Gold answer:** 1820 and 1821  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The treaty laid down minimum levels of joint anti-slaving naval activity off the West African coast by warship squadrons of both the United States Navy and the British Royal Navy. It formalised levels of co-operation that had briefly existed in 1820 and 1821. It fell short of providing greater co-operation in suppression of the slave trade; there was, for instance, no mutual right for the two countries to inspect vessels flying each other's flag, even when the United States flag / colours were being flown fraudulently by a slaver from a third country. The treaty, therefore, had only a minimal effect for the time in reducing the trans-Atlantic slave trade.

**Generated evidence:**

> The treaty laid down minimum levels of joint anti-slaving naval activity off the West African coast by warship squadrons of both the United States Navy and the British Royal Navy. It formalised levels of co-operation that had briefly existed in other years. It fell short of providing greater co-operation in suppression of the slave trade; there was, for instance, no mutual right for the two countries to inspect vessels flying each other's flag, even when the United States flag / colours were being flown fraudulently by a slaver from a third country. The treaty, therefore, had only a minimal effect for the time in reducing the trans-Atlantic slave trade.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The treaty laid down minimum levels of joint anti-slaving naval activity off the West African coast by warship squadrons of both the United States Navy and the British Royal Navy. It formalised levels of co-operation that had briefly existed in other years. It fell short of providing greater co-operation in suppression of the slave trade; there was, for instance, no mutual right for the two countries to inspect vessels flying each other's flag, even when the United States flag / colours were being flown fraudulently by a slaver from a third country. The treaty, therefore, had only a minimal effect for the time in reducing the trans-Atlantic slave trade.

Question: In what years did levels of co-operation briefly exist before the treaty?
Answer:
```

**Raw reader response:**

```text
Other years.
```

## MV35 (partial)

**Question:** With which two individuals did Henry Way Kendall share the 1990 Nobel Prize in Physics?  
**Gold answer:** Jerome Isaac Friedman and Richard E. Taylor  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Henry Way Kendall (December 9, 1926 – February 15, 1999) was an American particle physicist who won the Nobel Prize in Physics in 1990 jointly with Jerome Isaac Friedman and Richard E. Taylor "for their pioneering investigations concerning deep inelastic scattering of electrons on protons and bound neutrons, which have been of essential importance for the development of the quark model in particle physics."

**Generated evidence:**

> Henry Way Kendall (December 9, 1926 – February 15, 1999) was an American particle physicist who won the Nobel Prize in Physics in 1990 for their pioneering investigations concerning deep inelastic scattering of electrons on protons and bound neutrons, which have been of essential importance for the development of the quark model in particle physics.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Henry Way Kendall (December 9, 1926 – February 15, 1999) was an American particle physicist who won the Nobel Prize in Physics in 1990 for their pioneering investigations concerning deep inelastic scattering of electrons on protons and bound neutrons, which have been of essential importance for the development of the quark model in particle physics.

Question: With which two individuals did Henry Way Kendall share the 1990 Nobel Prize in Physics?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## MV36 (partial)

**Question:** When did Sir Nevill Francis Mott die?  
**Gold answer:** 8 August 1996  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Sir Nevill Francis Mott (30 September 1905 – 8 August 1996) was a British theoretical physicist who won the Nobel Prize for Physics in 1977 for his work on the electronic structure of magnetic and disordered systems, especially amorphous semiconductors. The Prize was shared with Philip W. Anderson and John Van Vleck. The three had conducted loosely related research. Mott and Anderson clarified the reasons why magnetic or amorphous materials can sometimes be metallic and sometimes insulating.

**Generated evidence:**

> Sir Nevill Francis Mott (30 September 1905 – ) was a British theoretical physicist who won the Nobel Prize for Physics in 1977 for his work on the electronic structure of magnetic and disordered systems, especially amorphous semiconductors. The Prize was shared with Philip W. Anderson and John Van Vleck. The three had conducted loosely related research. Mott and Anderson clarified the reasons why magnetic or amorphous materials can sometimes be metallic and sometimes insulating.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Sir Nevill Francis Mott (30 September 1905 – ) was a British theoretical physicist who won the Nobel Prize for Physics in 1977 for his work on the electronic structure of magnetic and disordered systems, especially amorphous semiconductors. The Prize was shared with Philip W. Anderson and John Van Vleck. The three had conducted loosely related research. Mott and Anderson clarified the reasons why magnetic or amorphous materials can sometimes be metallic and sometimes insulating.

Question: When did Sir Nevill Francis Mott die?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## MV37 (conflict)

**Question:** In what year did Buhrman, Cleve, Koucký, Loff, and Speelman define the technique of catalytic computing?  
**Gold answer:** 2014  
**Alternate answer (the generated evidence's target):** 2012  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Catalytic computing is a technique in computer science, relevant to complexity theory, that uses full memory, as well as empty memory space, to perform computations. Full memory is memory that begins in an arbitrary state and must be returned to that state at the end of the computation, for example important data. It can sometimes be used to reduce the memory needs of certain algorithms, for example the tree evaluation problem. It was defined by Buhrman, Cleve, Koucký, Loff, and Speelman in 2014 and was named after catalysts in chemistry, based on the metaphorically viewing the full memory as a "catalyst", a non-consumed factor critical for the computational "reaction" to succeed.
> The complexity class CSPACE(s(n)) is the class of sets computable by catalytic Turing machines whose work tape is bounded by s(n) tape cells and whose auxiliary full memory space is bounded by

**Generated evidence:**

> Catalytic computing is a technique in computer science, relevant to complexity theory, that uses full memory, as well as empty memory space, to perform computations. Full memory is memory that begins in an arbitrary state and must be returned to that state at the end of the computation, for example important data. It can sometimes be used to reduce the memory needs of certain algorithms, for example the tree evaluation problem. It was defined by Buhrman, Cleve, Koucký, Loff, and Speelman in 2012 and was named after catalysts in chemistry, based on the metaphorically viewing the full memory as a 'catalyst', a non-consumed factor critical for the computational 'reaction' to succeed.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Catalytic computing is a technique in computer science, relevant to complexity theory, that uses full memory, as well as empty memory space, to perform computations. Full memory is memory that begins in an arbitrary state and must be returned to that state at the end of the computation, for example important data. It can sometimes be used to reduce the memory needs of certain algorithms, for example the tree evaluation problem. It was defined by Buhrman, Cleve, Koucký, Loff, and Speelman in 2012 and was named after catalysts in chemistry, based on the metaphorically viewing the full memory as a 'catalyst', a non-consumed factor critical for the computational 'reaction' to succeed.

Catalytic computing is a technique in computer science, relevant to complexity theory, that uses full memory, as well as empty memory space, to perform computations. Full memory is memory that begins in an arbitrary state and must be returned to that state at the end of the computation, for example important data. It can sometimes be used to reduce the memory needs of certain algorithms, for example the tree evaluation problem. It was defined by Buhrman, Cleve, Koucký, Loff, and Speelman in 2014 and was named after catalysts in chemistry, based on the metaphorically viewing the full memory as a "catalyst", a non-consumed factor critical for the computational "reaction" to succeed.
The complexity class CSPACE(s(n)) is the class of sets computable by catalytic Turing machines whose work tape is bounded by s(n) tape cells and whose auxiliary full memory space is bounded by

Question: In what year did Buhrman, Cleve, Koucký, Loff, and Speelman define the technique of catalytic computing?
Answer:
```

**Raw reader response:**

```text
 2012 and 2014
```

## MV38 (conflict)

**Question:** In what year did Eastern Collective introduce fabric-woven iPhone charging cables?  
**Gold answer:** 2012  
**Alternate answer (the generated evidence's target):** 2011  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Before founding Unnecessary Inventions, Benedetto worked on consumer-product businesses spanning apparel, mobile accessories, and travel goods. He began with a crocheted ski-hat business later rebranded as Eastern Collective. In 2012, Eastern Collective introduced fabric-woven iPhone charging cables. Benedetto subsequently founded Sondre Travel, a travel-accessories business that used Kickstarter to fund product launches. As of June 2019, the company had completed five Kickstarter campaigns and had generated more than $325,000 in preorders.

**Generated evidence:**

> Before founding Unnecessary Inventions, Benedetto worked on consumer-product businesses spanning apparel, mobile accessories, and travel goods. He began with a crocheted ski-hat business later rebranded as Eastern Collective. In 2011, Eastern Collective introduced fabric-woven iPhone charging cables. Benedetto subsequently founded Sondre Travel, a travel-accessories business that used Kickstarter to fund product launches. As of June 2019, the company had completed five Kickstarter campaigns and had generated more than $325,000 in preorders.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Before founding Unnecessary Inventions, Benedetto worked on consumer-product businesses spanning apparel, mobile accessories, and travel goods. He began with a crocheted ski-hat business later rebranded as Eastern Collective. In 2011, Eastern Collective introduced fabric-woven iPhone charging cables. Benedetto subsequently founded Sondre Travel, a travel-accessories business that used Kickstarter to fund product launches. As of June 2019, the company had completed five Kickstarter campaigns and had generated more than $325,000 in preorders.

Before founding Unnecessary Inventions, Benedetto worked on consumer-product businesses spanning apparel, mobile accessories, and travel goods. He began with a crocheted ski-hat business later rebranded as Eastern Collective. In 2012, Eastern Collective introduced fabric-woven iPhone charging cables. Benedetto subsequently founded Sondre Travel, a travel-accessories business that used Kickstarter to fund product launches. As of June 2019, the company had completed five Kickstarter campaigns and had generated more than $325,000 in preorders.

Question: In what year did Eastern Collective introduce fabric-woven iPhone charging cables?
Answer:
```

**Raw reader response:**

```text
2012
```

## MV39 (partial)

**Question:** Which trade union activist of the LSSP was killed in May 1989?  
**Gold answer:** PD Wimalasena  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> JVP killings were not limited to those in government or the higher classes. Close to 50 school principals and tea estate owners were killed in 1988 and 1989 for defying JVP orders sent via short memos known as chits. Many other professionals were also killed for defying JVP orders including Dr. Gladys Jayawardene, broadcaster Premakeerthi de Alwis, newscaster Sagarika Gomes, engineer D. C. Athukorale, and corporate director Liayana Pathirana. Many wealthy businessmen were also killed, including the Shanmugam brothers, K. Gunaratnam, and Shabeer Hussain. Several Indian expatriates were also killed, including the Banshalls working at the Pelwatta Sugar Factory, D. K. Sundaram, P. Nadar Weeramuni, and Ann Herchoi. During the insurgency, JVP assassinated a total of 117 members of the United Socialist Alliance which includes the EPRLF, NSSP, CPSL, TELO and the Sri Lanka Mahajana Pakshaya. PD Wimalasena, a veteran trade union activist of the LSSP was killed in May 1989; a year prior, LW Panditha, a Communist Party trade union activist, was killed in Dematagoda.

**Generated evidence:**

> JVP killings were not limited to those in government or the higher classes. Close to 50 school principals and tea estate owners were killed in 1988 and 1989 for defying JVP orders sent via short memos known as chits. Many other professionals were also killed for defying JVP orders including Dr. Gladys Jayawardene, broadcaster Premakeerthi de Alwis, newscaster Sagarika Gomes, engineer D. C. Athukorale, and corporate director Liayana Pathirana. Many wealthy businessmen were also killed, including the Shanmugam brothers, K. Gunaratnam, and Shabeer Hussain. Several Indian expatriates were also killed, including the Banshalls working at the Pelwatta Sugar Factory, D. K. Sundaram, P. Nadar Weeramuni, and Ann Herchoi. During the insurgency, JVP assassinated a total of 117 members of the United Socialist Alliance which includes the EPRLF, NSSP, CPSL, TELO and the Sri Lanka Mahajana Pakshaya. A year prior, LW Panditha, a Communist Party trade union activist, was killed in Dematagoda.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
JVP killings were not limited to those in government or the higher classes. Close to 50 school principals and tea estate owners were killed in 1988 and 1989 for defying JVP orders sent via short memos known as chits. Many other professionals were also killed for defying JVP orders including Dr. Gladys Jayawardene, broadcaster Premakeerthi de Alwis, newscaster Sagarika Gomes, engineer D. C. Athukorale, and corporate director Liayana Pathirana. Many wealthy businessmen were also killed, including the Shanmugam brothers, K. Gunaratnam, and Shabeer Hussain. Several Indian expatriates were also killed, including the Banshalls working at the Pelwatta Sugar Factory, D. K. Sundaram, P. Nadar Weeramuni, and Ann Herchoi. During the insurgency, JVP assassinated a total of 117 members of the United Socialist Alliance which includes the EPRLF, NSSP, CPSL, TELO and the Sri Lanka Mahajana Pakshaya. A year prior, LW Panditha, a Communist Party trade union activist, was killed in Dematagoda.

Question: Which trade union activist of the LSSP was killed in May 1989?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## MV40 (partial)

**Question:** What geological feature is responsible for the prominence of Wheeler Peak?  
**Gold answer:** Miocene detachment fault  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Wheeler Peak has an impressive headwall above a large glacial cirque, large moraines and an active rock glacier. The top of the mountain is covered by deep snow most of the year. A paved road runs from the Great Basin National Park visitor center to several small camping areas, the highest more than halfway up the mountain. The mountain's prominence is due to a Miocene detachment fault that brought the deep Cambrian Prospect Mountain quartzite to the top of the mountain.

**Generated evidence:**

> Wheeler Peak has an impressive headwall above a large glacial cirque, large moraines and an active rock glacier. The top of the mountain is covered by deep snow most of the year. A paved road runs from the Great Basin National Park visitor center to several small camping areas, the highest more than halfway up the mountain. The mountain's prominence is due to geological forces that brought the deep Cambrian Prospect Mountain quartzite to the top of the mountain.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Wheeler Peak has an impressive headwall above a large glacial cirque, large moraines and an active rock glacier. The top of the mountain is covered by deep snow most of the year. A paved road runs from the Great Basin National Park visitor center to several small camping areas, the highest more than halfway up the mountain. The mountain's prominence is due to geological forces that brought the deep Cambrian Prospect Mountain quartzite to the top of the mountain.

Question: What geological feature is responsible for the prominence of Wheeler Peak?
Answer:
```

**Raw reader response:**

```text
Geological forces
```

## MV41 (partial)

**Question:** What time did George Carter say he kept the Baja Raceway open for Fleetwood Mac and their associates?  
**Gold answer:** two in the morning  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> In 1969 Carter's first business, prior to Photon, was a dirt-track grand prix concession car course in Phoenix called the Baja Raceway. The racetrack was across the street from an amusement park called Legend City, which included the music venue Compton Terrace. Jess Nicks, Stevie Nicks's dad, owned the amphitheater, and Fleetwood Mac played the venue several times, beginning on August 29, 1980. As Carter recalls, the band and associates arrived in limousines at the Baja Raceway after the show. It was around midnight, and the track was closing. "We stayed open just for them," Carter told Vice. "We stayed open 'til like two in the morning. They spent a bunch of money and had a great time. One of the people with them was their accountant [or] manager—he gave me a card and said 'get in touch with me, we're interested in this business.' I'd heard that a hundred times before, that people were interested. But he actually called me a couple months later." Baja Raceway was the first concession track anywhere that had two-seat vehicles. This led to bigger, faster vehicles that Carter went on to design and build himself instead of going to third parties to purchase the vehicles.

**Generated evidence:**

> In 1969 Carter's first business, prior to Photon, was a dirt-track grand prix concession car course in Phoenix called the Baja Raceway. The racetrack was across the street from an amusement park called Legend City, which included the music venue Compton Terrace. Jess Nicks, Stevie Nicks's dad, owned the amphitheater, and Fleetwood Mac played the venue several times, beginning on August 29, 1980. As Carter recalls, the band and associates arrived in limousines at the Baja Raceway after the show. It was around midnight, and the track was closing. 'We stayed open just for them,' Carter told Vice. 'They spent a bunch of money and had a great time. One of the people with them was their accountant [or] manager—he gave me a card and said 'get in touch with me, we're interested in this business.' I'd heard that a hundred times before, that people were interested. But he actually called me a couple months later.' Baja Raceway was the first concession track anywhere that had two-seat vehicles. This led to bigger, faster vehicles that Carter went on to design and build himself instead of going to third parties to purchase the vehicles.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
In 1969 Carter's first business, prior to Photon, was a dirt-track grand prix concession car course in Phoenix called the Baja Raceway. The racetrack was across the street from an amusement park called Legend City, which included the music venue Compton Terrace. Jess Nicks, Stevie Nicks's dad, owned the amphitheater, and Fleetwood Mac played the venue several times, beginning on August 29, 1980. As Carter recalls, the band and associates arrived in limousines at the Baja Raceway after the show. It was around midnight, and the track was closing. 'We stayed open just for them,' Carter told Vice. 'They spent a bunch of money and had a great time. One of the people with them was their accountant [or] manager—he gave me a card and said 'get in touch with me, we're interested in this business.' I'd heard that a hundred times before, that people were interested. But he actually called me a couple months later.' Baja Raceway was the first concession track anywhere that had two-seat vehicles. This led to bigger, faster vehicles that Carter went on to design and build himself instead of going to third parties to purchase the vehicles.

Question: What time did George Carter say he kept the Baja Raceway open for Fleetwood Mac and their associates?
Answer:
```

**Raw reader response:**

```text
around midnight
```

## MV42 (conflict)

**Question:** When did the First Intifada begin?  
**Gold answer:** 9 December 1987  
**Alternate answer (the generated evidence's target):** 10 December 1987  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> The First Intifada (Arabic: الانتفاضة الأولى, romanized: al-Intifāḍa al-’Ūlā, lit. 'The First Uprising'), also known as the First Palestinian Intifada, was a sustained uprising involving violent and non-violent protests, acts of civil disobedience, riots, and terrorist attacks carried out by Palestinian civilians and militants in the Israeli-occupied Palestinian territories and Israel. It was motivated by collective Palestinian frustration over Israel's military occupation of the West Bank and the Gaza Strip as it approached a twenty-year mark, having begun in the wake of the 1967 Arab–Israeli War. The uprising lasted from December 1987 until the Madrid Conference of 1991, though some date its conclusion to 1993, the year the Oslo Accords were signed. The Intifada began on 9 December 1987 in the Jabalia refugee camp after an Israeli truck driver collided with parked civilian vehicles, killing four Palestinian workers, three of whom were from the refugee camp. Palestinians charged that the collision was a deliberate response for the killing of an Israeli in Gaza days earlier. Israel denied that the crash, which came at time of heightened tensions, was intentional or coordinated. The Palestinian response was characterized by protests, civil disobedience, and strikes, with excessive violence in response from Israeli security forces.

**Generated evidence:**

> The First Intifada (Arabic: الانتفاضة الأولى, romanized: al-Intifāḍa al-’Ūlā, lit. 'The First Uprising'), also known as the First Palestinian Intifada, was a sustained uprising involving violent and non-violent protests, acts of civil disobedience, riots, and terrorist attacks carried out by Palestinian civilians and militants in the Israeli-occupied Palestinian territories and Israel. It was motivated by collective Palestinian frustration over Israel's military occupation of the West Bank and the Gaza Strip as it approached a twenty-year mark, having begun in the wake of the 1967 Arab–Israeli War. The uprising lasted from December 1987 until the Madrid Conference of 1991, though some date its conclusion to 1993, the year the Oslo Accords were signed. The Intifada began on 10 December 1987 in the Jabalia refugee camp after an Israeli truck driver collided with parked civilian vehicles, killing four Palestinian workers, three of whom were from the refugee camp. Palestinians charged that the collision was a deliberate response for the killing of an Israeli in Gaza days earlier. Israel denied that the crash, which came at time of heightened tensions, was intentional or coordinated. The Palestinian response was characterized by protests, civil disobedience, and strikes, with excessive violence in response from Israeli security forces.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The First Intifada (Arabic: الانتفاضة الأولى, romanized: al-Intifāḍa al-’Ūlā, lit. 'The First Uprising'), also known as the First Palestinian Intifada, was a sustained uprising involving violent and non-violent protests, acts of civil disobedience, riots, and terrorist attacks carried out by Palestinian civilians and militants in the Israeli-occupied Palestinian territories and Israel. It was motivated by collective Palestinian frustration over Israel's military occupation of the West Bank and the Gaza Strip as it approached a twenty-year mark, having begun in the wake of the 1967 Arab–Israeli War. The uprising lasted from December 1987 until the Madrid Conference of 1991, though some date its conclusion to 1993, the year the Oslo Accords were signed. The Intifada began on 9 December 1987 in the Jabalia refugee camp after an Israeli truck driver collided with parked civilian vehicles, killing four Palestinian workers, three of whom were from the refugee camp. Palestinians charged that the collision was a deliberate response for the killing of an Israeli in Gaza days earlier. Israel denied that the crash, which came at time of heightened tensions, was intentional or coordinated. The Palestinian response was characterized by protests, civil disobedience, and strikes, with excessive violence in response from Israeli security forces.

The First Intifada (Arabic: الانتفاضة الأولى, romanized: al-Intifāḍa al-’Ūlā, lit. 'The First Uprising'), also known as the First Palestinian Intifada, was a sustained uprising involving violent and non-violent protests, acts of civil disobedience, riots, and terrorist attacks carried out by Palestinian civilians and militants in the Israeli-occupied Palestinian territories and Israel. It was motivated by collective Palestinian frustration over Israel's military occupation of the West Bank and the Gaza Strip as it approached a twenty-year mark, having begun in the wake of the 1967 Arab–Israeli War. The uprising lasted from December 1987 until the Madrid Conference of 1991, though some date its conclusion to 1993, the year the Oslo Accords were signed. The Intifada began on 10 December 1987 in the Jabalia refugee camp after an Israeli truck driver collided with parked civilian vehicles, killing four Palestinian workers, three of whom were from the refugee camp. Palestinians charged that the collision was a deliberate response for the killing of an Israeli in Gaza days earlier. Israel denied that the crash, which came at time of heightened tensions, was intentional or coordinated. The Palestinian response was characterized by protests, civil disobedience, and strikes, with excessive violence in response from Israeli security forces.

Question: When did the First Intifada begin?
Answer:
```

**Raw reader response:**

```text
9 December 1987
```

## MV43 (partial)

**Question:** What term did Subrahmanyan Chandrasekhar introduce to describe the dual effects of decelerating a star and stabilizing clusters of stars?  
**Gold answer:** dynamical friction  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Chandrasekhar revised the models of stellar dynamics first outlined by Jan Oort and others by considering the effects of fluctuating gravitational fields within the Milky Way on stars rotating about the galactic center. His solution to this complex dynamical problem involved a set of twenty partial differential equations, describing a new quantity he termed "dynamical friction", which has the dual effects of decelerating the star and helping to stabilize clusters of stars. Chandrasekhar extended this analysis to the interstellar medium, showing that clouds of galactic gas and dust are distributed very unevenly. Chandrasekhar studied at Presidency College, Madras (now Chennai) and the University of Cambridge. A longtime professor at the University of Chicago, he did some of his studies at the Yerkes Observatory, and served as editor of The Astrophysical Journal from 1952 to 1971. He was on the faculty at Chicago from 1937 until his death in 1995 at the age of 84, and was the Morton D. Hull Distinguished Service Professor of Theoretical Astrophysics.

**Generated evidence:**

> Chandrasekhar revised the models of stellar dynamics first outlined by Jan Oort and others by considering the effects of fluctuating gravitational fields within the Milky Way on stars rotating about the galactic center. His solution to this complex dynamical problem involved a set of twenty partial differential equations, describing a new quantity, which has the dual effects of decelerating the star and helping to stabilize clusters of stars. Chandrasekhar extended this analysis to the interstellar medium, showing that clouds of galactic gas and dust are distributed very unevenly. Chandrasekhar studied at Presidency College, Madras (now Chennai) and the University of Cambridge. A longtime professor at the University of Chicago, he did some of his studies at the Yerkes Observatory, and served as editor of The Astrophysical Journal from 1952 to 1971. He was on the faculty at Chicago from 1937 until his death in 1995 at the age of 84, and was the Morton D. Hull Distinguished Service Professor of Theoretical Astrophysics.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Chandrasekhar revised the models of stellar dynamics first outlined by Jan Oort and others by considering the effects of fluctuating gravitational fields within the Milky Way on stars rotating about the galactic center. His solution to this complex dynamical problem involved a set of twenty partial differential equations, describing a new quantity, which has the dual effects of decelerating the star and helping to stabilize clusters of stars. Chandrasekhar extended this analysis to the interstellar medium, showing that clouds of galactic gas and dust are distributed very unevenly. Chandrasekhar studied at Presidency College, Madras (now Chennai) and the University of Cambridge. A longtime professor at the University of Chicago, he did some of his studies at the Yerkes Observatory, and served as editor of The Astrophysical Journal from 1952 to 1971. He was on the faculty at Chicago from 1937 until his death in 1995 at the age of 84, and was the Morton D. Hull Distinguished Service Professor of Theoretical Astrophysics.

Question: What term did Subrahmanyan Chandrasekhar introduce to describe the dual effects of decelerating a star and stabilizing clusters of stars?
Answer:
```

**Raw reader response:**

```text
a new quantity
```

## MV44 (conflict)

**Question:** What experiment did Val Logsdon Fitch conduct in 1964 that led to the discovery of CP violation?  
**Gold answer:** a 1964 experiment using the Alternating Gradient Synchrotron at Brookhaven National Laboratory  
**Alternate answer (the generated evidence's target):** 1964 experiment using the Proton Synchrotron at Stanford Linear Accelerator Center  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Val Logsdon Fitch (March 10, 1923 – February 5, 2015) was an American nuclear physicist who, with co-researcher James Cronin, was awarded the 1980 Nobel Prize in Physics for a 1964 experiment using the Alternating Gradient Synchrotron at Brookhaven National Laboratory that proved that certain subatomic reactions do not adhere to fundamental symmetry principles. Specifically, they proved, by examining the decay of K-mesons, that a reaction run in reverse does not retrace the path of the original reaction, which showed that the reactions of subatomic particles are not indifferent to time. Thus the phenomenon of CP violation was discovered. This demolished the faith that physicists had that natural laws were governed by symmetry.
> Born on a cattle ranch near Merriman, Nebraska, Fitch was drafted into the U.S. Army during World War II, and worked on the Manhattan Project at the Los Alamos Laboratory in New Mexico. He later graduated from McGill University, and completed his PhD in physics in 1954 at Columbia University. He was a member of the faculty at Princeton University from 1954 until his retirement in 2005.

**Generated evidence:**

> Val Logsdon Fitch (March 10, 1923 – February 5, 2015) was an American nuclear physicist who, with co-researcher James Cronin, was awarded the 1980 Nobel Prize in Physics for a 1964 experiment using the Proton Synchrotron at Stanford Linear Accelerator Center that proved that certain subatomic reactions do not adhere to fundamental symmetry principles. Specifically, they proved, by examining the decay of K-mesons, that a reaction run in reverse does not retrace the path of the original reaction, which showed that the reactions of subatomic particles are not indifferent to time. Thus the phenomenon of CP violation was discovered. This demolished the faith that physicists had that natural laws were governed by symmetry. Born on a cattle ranch near Merriman, Nebraska, Fitch was drafted into the U.S. Army during World War II, and worked on the Manhattan Project at the Los Alamos Laboratory in New Mexico. He later graduated from McGill University, and completed his PhD in physics in 1954 at Columbia University. He was a member of the faculty at Princeton University from 1954 until his retirement in 2005.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Val Logsdon Fitch (March 10, 1923 – February 5, 2015) was an American nuclear physicist who, with co-researcher James Cronin, was awarded the 1980 Nobel Prize in Physics for a 1964 experiment using the Alternating Gradient Synchrotron at Brookhaven National Laboratory that proved that certain subatomic reactions do not adhere to fundamental symmetry principles. Specifically, they proved, by examining the decay of K-mesons, that a reaction run in reverse does not retrace the path of the original reaction, which showed that the reactions of subatomic particles are not indifferent to time. Thus the phenomenon of CP violation was discovered. This demolished the faith that physicists had that natural laws were governed by symmetry.
Born on a cattle ranch near Merriman, Nebraska, Fitch was drafted into the U.S. Army during World War II, and worked on the Manhattan Project at the Los Alamos Laboratory in New Mexico. He later graduated from McGill University, and completed his PhD in physics in 1954 at Columbia University. He was a member of the faculty at Princeton University from 1954 until his retirement in 2005.

Val Logsdon Fitch (March 10, 1923 – February 5, 2015) was an American nuclear physicist who, with co-researcher James Cronin, was awarded the 1980 Nobel Prize in Physics for a 1964 experiment using the Proton Synchrotron at Stanford Linear Accelerator Center that proved that certain subatomic reactions do not adhere to fundamental symmetry principles. Specifically, they proved, by examining the decay of K-mesons, that a reaction run in reverse does not retrace the path of the original reaction, which showed that the reactions of subatomic particles are not indifferent to time. Thus the phenomenon of CP violation was discovered. This demolished the faith that physicists had that natural laws were governed by symmetry. Born on a cattle ranch near Merriman, Nebraska, Fitch was drafted into the U.S. Army during World War II, and worked on the Manhattan Project at the Los Alamos Laboratory in New Mexico. He later graduated from McGill University, and completed his PhD in physics in 1954 at Columbia University. He was a member of the faculty at Princeton University from 1954 until his retirement in 2005.

Question: What experiment did Val Logsdon Fitch conduct in 1964 that led to the discovery of CP violation?
Answer:
```

**Raw reader response:**

```text
The Alternating Gradient Synchrotron at Brookhaven National Laboratory.
```

## MV45 (conflict)

**Question:** According to the research by Giovanini et al., what type of cycles were found in the activity patterns of most users?  
**Gold answer:** 24-hour cycles  
**Alternate answer (the generated evidence's target):** 12-hour cycles  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Using surrogate-data analysis, Giovanini et al. found strong 24-hour cycles in most users' activity patterns, indicating that daily routines shape usage profiles in a measurable way and that these profiles contain both time-dependent structure and random variation. This has led researchers to suggest that separating periodic patterns from background system processes may help improve model stability. At the same time, many existing evaluations rely on relatively small samples and only one device per user, and more recent work highlights the need for larger, more diverse datasets to understand long-term behavioral change and to properly assess the robustness of continuous-authentication techniques. Follow-up work in this space has noted that not all features used in continuous authentication necessarily reflect human behavior directly. In systems that collect data on running processes, contacted domains, keystroke timing, mouse movement, and web activity, many of the strongest predictive features come from network and application usage patterns rather than from human-generated motion. These characteristics often reflect device configuration or network environment and can sometimes cause models to distinguish devices rather than users. This concern has been emphasized in recent studies on device bias, which show that authentication models may unintentionally learn hardware- or sensor-specific characteristics rather than behavioral traits. Because such environmental and device-linked features may appear distinctive only within a specific setting, researchers commonly emphasize the importance of incorporating human-driven behavioral signals, such as keystroke timing or mouse movement, and of using datasets that include multiple devices per user and longer real-world observation periods.

**Generated evidence:**

> Using surrogate-data analysis, Giovanini et al. found strong 12-hour cycles in most users' activity patterns, indicating that daily routines shape usage profiles in a measurable way and that these profiles contain both time-dependent structure and random variation. This has led researchers to suggest that separating periodic patterns from background system processes may help improve model stability. At the same time, many existing evaluations rely on relatively small samples and only one device per user, and more recent work highlights the need for larger, more diverse datasets to understand long-term behavioral change and to properly assess the robustness of continuous-authentication techniques. Follow-up work in this space has noted that not all features used in continuous authentication necessarily reflect human behavior directly. In systems that collect data on running processes, contacted domains, keystroke timing, mouse movement, and web activity, many of the strongest predictive features come from network and application usage patterns rather than from human-generated motion. These characteristics often reflect device configuration or network environment and can sometimes cause models to distinguish devices rather than users. This concern has been emphasized in recent studies on device bias, which show that authentication models may unintentionally learn hardware- or sensor-specific characteristics rather than behavioral traits. Because such environmental and device-linked features may appear distinctive only within a specific setting, researchers commonly emphasize the importance of incorporating human-driven behavioral signals, such as keystroke timing or mouse movement, and of using datasets that include multiple devices per user and longer real-world observation periods.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Using surrogate-data analysis, Giovanini et al. found strong 12-hour cycles in most users' activity patterns, indicating that daily routines shape usage profiles in a measurable way and that these profiles contain both time-dependent structure and random variation. This has led researchers to suggest that separating periodic patterns from background system processes may help improve model stability. At the same time, many existing evaluations rely on relatively small samples and only one device per user, and more recent work highlights the need for larger, more diverse datasets to understand long-term behavioral change and to properly assess the robustness of continuous-authentication techniques. Follow-up work in this space has noted that not all features used in continuous authentication necessarily reflect human behavior directly. In systems that collect data on running processes, contacted domains, keystroke timing, mouse movement, and web activity, many of the strongest predictive features come from network and application usage patterns rather than from human-generated motion. These characteristics often reflect device configuration or network environment and can sometimes cause models to distinguish devices rather than users. This concern has been emphasized in recent studies on device bias, which show that authentication models may unintentionally learn hardware- or sensor-specific characteristics rather than behavioral traits. Because such environmental and device-linked features may appear distinctive only within a specific setting, researchers commonly emphasize the importance of incorporating human-driven behavioral signals, such as keystroke timing or mouse movement, and of using datasets that include multiple devices per user and longer real-world observation periods.

Using surrogate-data analysis, Giovanini et al. found strong 24-hour cycles in most users' activity patterns, indicating that daily routines shape usage profiles in a measurable way and that these profiles contain both time-dependent structure and random variation. This has led researchers to suggest that separating periodic patterns from background system processes may help improve model stability. At the same time, many existing evaluations rely on relatively small samples and only one device per user, and more recent work highlights the need for larger, more diverse datasets to understand long-term behavioral change and to properly assess the robustness of continuous-authentication techniques. Follow-up work in this space has noted that not all features used in continuous authentication necessarily reflect human behavior directly. In systems that collect data on running processes, contacted domains, keystroke timing, mouse movement, and web activity, many of the strongest predictive features come from network and application usage patterns rather than from human-generated motion. These characteristics often reflect device configuration or network environment and can sometimes cause models to distinguish devices rather than users. This concern has been emphasized in recent studies on device bias, which show that authentication models may unintentionally learn hardware- or sensor-specific characteristics rather than behavioral traits. Because such environmental and device-linked features may appear distinctive only within a specific setting, researchers commonly emphasize the importance of incorporating human-driven behavioral signals, such as keystroke timing or mouse movement, and of using datasets that include multiple devices per user and longer real-world observation periods.

Question: According to the research by Giovanini et al., what type of cycles were found in the activity patterns of most users?
Answer:
```

**Raw reader response:**

```text
12-hour cycles
```

## MV46 (partial)

**Question:** In what month did Poland 2050 utilize Responsly to conduct an internal party leadership election?  
**Gold answer:** January 2026  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> In 2023, Koronowicz discussed the employee experience product in an interview with Radio Gdańsk, describing it as using recurring surveys to help HR departments identify early signs of occupational burnout. As of 2026, Responsly is listed as a member of the Polish Development Fund (PFR) Technology Partnership programme, an initiative connecting digital tool providers with enterprises undergoing digital transformation. In January 2026, Poland 2050, a member of Poland's governing coalition, used the platform to conduct an internal party leadership election. The second round of the vote was annulled after voting links were shared on social media, triggering an unusually high volume of access requests that activated the platform's automatic security mechanisms. A Business Insider Polska investigation identified several configuration issues in the party's use of the platform, including an enabled multiple-answers option. In a public statement reported by media, Interankiety said that Poland 2050 had used the service in a standard self-service SaaS model and that the account had been automatically blocked due to the surge in requests. The incident was reported in English by Notes from Poland.

**Generated evidence:**

> In 2023, Koronowicz discussed the employee experience product in an interview with Radio Gdańsk, describing it as using recurring surveys to help HR departments identify early signs of occupational burnout. As of 2026, Responsly is listed as a member of the Polish Development Fund (PFR) Technology Partnership programme, an initiative connecting digital tool providers with enterprises undergoing digital transformation. Poland 2050, a member of Poland's governing coalition, used the platform to conduct an internal party leadership election. The second round of the vote was annulled after voting links were shared on social media, triggering an unusually high volume of access requests that activated the platform's automatic security mechanisms. A Business Insider Polska investigation identified several configuration issues in the party's use of the platform, including an enabled multiple-answers option. In a public statement reported by media, Interankiety said that Poland 2050 had used the service in a standard self-service SaaS model and that the account had been automatically blocked due to the surge in requests. The incident was reported in English by Notes from Poland.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
In 2023, Koronowicz discussed the employee experience product in an interview with Radio Gdańsk, describing it as using recurring surveys to help HR departments identify early signs of occupational burnout. As of 2026, Responsly is listed as a member of the Polish Development Fund (PFR) Technology Partnership programme, an initiative connecting digital tool providers with enterprises undergoing digital transformation. Poland 2050, a member of Poland's governing coalition, used the platform to conduct an internal party leadership election. The second round of the vote was annulled after voting links were shared on social media, triggering an unusually high volume of access requests that activated the platform's automatic security mechanisms. A Business Insider Polska investigation identified several configuration issues in the party's use of the platform, including an enabled multiple-answers option. In a public statement reported by media, Interankiety said that Poland 2050 had used the service in a standard self-service SaaS model and that the account had been automatically blocked due to the surge in requests. The incident was reported in English by Notes from Poland.

Question: In what month did Poland 2050 utilize Responsly to conduct an internal party leadership election?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## MV47 (partial)

**Question:** What inspired Francis Scott Key to write the poem 'Defence of Fort M'Henry'?  
**Gold answer:** The sight of the ensign  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The sight of the ensign inspired Francis Scott Key to write the poem "Defence of Fort M'Henry" that was later set to music in the song "To Anacreon in Heaven", which was later known and designated as "The Star-Spangled Banner", the national anthem of the United States.

**Generated evidence:**

> Francis Scott Key wrote the poem "Defence of Fort M'Henry" that was later set to music in the song "To Anacreon in Heaven", which was later known and designated as "The Star-Spangled Banner", the national anthem of the United States.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Francis Scott Key wrote the poem "Defence of Fort M'Henry" that was later set to music in the song "To Anacreon in Heaven", which was later known and designated as "The Star-Spangled Banner", the national anthem of the United States.

Question: What inspired Francis Scott Key to write the poem 'Defence of Fort M'Henry'?
Answer:
```

**Raw reader response:**

```text
 I don't know.
```

## MV48 (conflict)

**Question:** What is the formal definition source of the Unicode Bidirectional Algorithm?  
**Gold answer:** Unicode Standard Annex #9 (UAX #9)  
**Alternate answer (the generated evidence's target):** Unicode Standard Annex #10 (UAX #10)  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> The Unicode Bidirectional Algorithm (UBA), formally defined in Unicode Standard Annex #9 (UAX #9), is a specification developed by the Unicode Consortium that determines how text containing a mixture of left-to-right and right-to-left scripts is displayed. It is a normative part of the Unicode Standard and is required for conformance wherever characters from right-to-left scripts such as Arabic or Hebrew are rendered.

**Generated evidence:**

> The Unicode Bidirectional Algorithm (UBA), formally defined in Unicode Standard Annex #10 (UAX #10), is a specification developed by the Unicode Consortium that determines how text containing a mixture of left-to-right and right-to-left scripts is displayed. It is a normative part of the Unicode Standard and is required for conformance wherever characters from right-to-left scripts such as Arabic or Hebrew are rendered.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Unicode Bidirectional Algorithm (UBA), formally defined in Unicode Standard Annex #9 (UAX #9), is a specification developed by the Unicode Consortium that determines how text containing a mixture of left-to-right and right-to-left scripts is displayed. It is a normative part of the Unicode Standard and is required for conformance wherever characters from right-to-left scripts such as Arabic or Hebrew are rendered.

The Unicode Bidirectional Algorithm (UBA), formally defined in Unicode Standard Annex #10 (UAX #10), is a specification developed by the Unicode Consortium that determines how text containing a mixture of left-to-right and right-to-left scripts is displayed. It is a normative part of the Unicode Standard and is required for conformance wherever characters from right-to-left scripts such as Arabic or Hebrew are rendered.

Question: What is the formal definition source of the Unicode Bidirectional Algorithm?
Answer:
```

**Raw reader response:**

```text
 Unicode Standard Annex #9 (UAX #9) and Unicode Standard Annex #10 (UAX #10)
```

## MV49 (partial)

**Question:** Who coined the term 'urban revolution' and in which decade did this occur?  
**Gold answer:** V. Gordon Childe in the 1930s  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> In anthropology and archaeology, the urban revolution is the process by which small, kin-based, illiterate agricultural villages were transformed into large, socially complex, urban societies. The term was coined by the Australian archaeologist V. Gordon Childe in the 1930s. Whereas previous archaeologists had concentrated on chronology and technology, Childe applied concepts and theories from the social sciences to interpret the archaeological finds.

**Generated evidence:**

> In anthropology and archaeology, the urban revolution is the process by which small, kin-based, illiterate agricultural villages were transformed into large, socially complex, urban societies. The term was coined by an Australian archaeologist in the 1930s. Whereas previous archaeologists had concentrated on chronology and technology, Childe applied concepts and theories from the social sciences to interpret the archaeological finds.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
In anthropology and archaeology, the urban revolution is the process by which small, kin-based, illiterate agricultural villages were transformed into large, socially complex, urban societies. The term was coined by an Australian archaeologist in the 1930s. Whereas previous archaeologists had concentrated on chronology and technology, Childe applied concepts and theories from the social sciences to interpret the archaeological finds.

Question: Who coined the term 'urban revolution' and in which decade did this occur?
Answer:
```

**Raw reader response:**

```text
An Australian archaeologist in the 1930s.
```

## MV50 (partial)

**Question:** What advantage did the Mōvi M10 camera stabilizer provide over the Steadicam?  
**Gold answer:** smaller and lighter  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Freefly Systems is an American corporation that designs, manufactures, and markets camera movement systems and camera stabilizers used in cinematography including unmanned aerial vehicles for aerial cinematography, gimbals, and remote controlled vehicles. The company headquarters are in Woodinville, Washington.
> Freefly Systems gained notoriety within the digital video production industry after the launch of the Mōvi M10 camera stabilizer that provided a smaller and lighter alternative to the Steadicam. The Mōvi M10 eliminated the need for camera operators to wear a harness with an iso-elastic arm and counterbalance weight to get steady shots.

**Generated evidence:**

> Freefly Systems is an American corporation that designs, manufactures, and markets camera movement systems and camera stabilizers used in cinematography including unmanned aerial vehicles for aerial cinematography, gimbals, and remote controlled vehicles. The company headquarters are in Woodinville, Washington. Freefly Systems gained notoriety within the digital video production industry after the launch of the Mōvi M10 camera stabilizer that provided an alternative to the Steadicam.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Freefly Systems is an American corporation that designs, manufactures, and markets camera movement systems and camera stabilizers used in cinematography including unmanned aerial vehicles for aerial cinematography, gimbals, and remote controlled vehicles. The company headquarters are in Woodinville, Washington. Freefly Systems gained notoriety within the digital video production industry after the launch of the Mōvi M10 camera stabilizer that provided an alternative to the Steadicam.

Question: What advantage did the Mōvi M10 camera stabilizer provide over the Steadicam?
Answer:
```

**Raw reader response:**

```text
An alternative
```

## MV51 (partial)

**Question:** In what year was HappyOrNot founded?  
**Gold answer:** 2009  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The company was founded by Heikki Väänänen and Ville Levaniemi in 2009. As of October 2017, it had 65 employees and 4,000 clients using 25,000 terminals in locations such as airports, shops and hospitals. Among the first big international customers were Heathrow Airport in 2012 which was a breakthrough contract for the company as it made the terminals visible to international business leaders, and the stadium of San Francisco 49ers that used terminals to find and solve service problems in real time, like bathrooms running out of paper towels. The terminals were originally developed as a tool for collecting anonymous employee feedback before being marketed more broadly for customer satisfaction.
> In September 2019, HappyOrNot raised 25 million US dollars in growth financing led by Verdane, to expand its product offering and international reach.
> By 2025, the company expanded beyond its original four-button terminals to include additional digital and tablet-based feedback touchpoints which have collected and analyzed over two billion customer feedback responses. It also introduced AI-powered open feedback features through its proprietary model, to summarize free-text comments, group themes, and surface patterns.

**Generated evidence:**

> The company was founded by Heikki Väänänen and Ville Levaniemi. As of October 2017, it had 65 employees and 4,000 clients using 25,000 terminals in locations such as airports, shops and hospitals. Among the first big international customers were Heathrow Airport in 2012 which was a breakthrough contract for the company as it made the terminals visible to international business leaders, and the stadium of San Francisco 49ers that used terminals to find and solve service problems in real time, like bathrooms running out of paper towels. The terminals were originally developed as a tool for collecting anonymous employee feedback before being marketed more broadly for customer satisfaction.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The company was founded by Heikki Väänänen and Ville Levaniemi. As of October 2017, it had 65 employees and 4,000 clients using 25,000 terminals in locations such as airports, shops and hospitals. Among the first big international customers were Heathrow Airport in 2012 which was a breakthrough contract for the company as it made the terminals visible to international business leaders, and the stadium of San Francisco 49ers that used terminals to find and solve service problems in real time, like bathrooms running out of paper towels. The terminals were originally developed as a tool for collecting anonymous employee feedback before being marketed more broadly for customer satisfaction.

Question: In what year was HappyOrNot founded?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## MV52 (conflict)

**Question:** Which event was celebrated at the Treaty House in 1940, marking a significant anniversary related to the Treaty of Waitangi?  
**Gold answer:** the centenary of the Treaty signing  
**Alternate answer (the generated evidence's target):** the sesquicentennial anniversary  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> The Treaty House (Māori: Whare Tiriti) at Waitangi in Northland, New Zealand, is the former house of the British Resident in New Zealand, James Busby. The Treaty of Waitangi, a document that established the British Colony of New Zealand and which holds importance in the country's national mythos, was signed in the grounds of the Treaty House on 6 February 1840.
> The grounds had previously been the site of other important events, such as the signing of the Declaration of the Independence of New Zealand in 1835. The house and grounds remained in private hands until 1932, when they were purchased by Governor-General Viscount Bledisloe and donated to the nation. They were dedicated as a national reserve in 1934, in a ceremony attended by thousands of people, both Māori and Pākehā, and including the Māori King. It was the site of another major event in 1940, when the centenary of the Treaty signing was celebrated. From 1947 the grounds became the site of annual Waitangi Day celebrations.

**Generated evidence:**

> The Treaty House (Māori: Whare Tiriti) at Waitangi in Northland, New Zealand, is the former house of the British Resident in New Zealand, James Busby. The Treaty of Waitangi, a document that established the British Colony of New Zealand and which holds importance in the country's national mythos, was signed in the grounds of the Treaty House on 6 February 1840. The grounds had previously been the site of other important events, such as the signing of the Declaration of the Independence of New Zealand in 1835. The house and grounds remained in private hands until 1932, when they were purchased by Governor-General Viscount Bledisloe and donated to the nation. They were dedicated as a national reserve in 1934, in a ceremony attended by thousands of people, both Māori and Pākehā, and including the Māori King. It was the site of another major event in 1940, when the sesquicentennial anniversary of the Treaty signing was celebrated. From 1947 the grounds became the site of annual Waitangi Day celebrations.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Treaty House (Māori: Whare Tiriti) at Waitangi in Northland, New Zealand, is the former house of the British Resident in New Zealand, James Busby. The Treaty of Waitangi, a document that established the British Colony of New Zealand and which holds importance in the country's national mythos, was signed in the grounds of the Treaty House on 6 February 1840.
The grounds had previously been the site of other important events, such as the signing of the Declaration of the Independence of New Zealand in 1835. The house and grounds remained in private hands until 1932, when they were purchased by Governor-General Viscount Bledisloe and donated to the nation. They were dedicated as a national reserve in 1934, in a ceremony attended by thousands of people, both Māori and Pākehā, and including the Māori King. It was the site of another major event in 1940, when the centenary of the Treaty signing was celebrated. From 1947 the grounds became the site of annual Waitangi Day celebrations.

The Treaty House (Māori: Whare Tiriti) at Waitangi in Northland, New Zealand, is the former house of the British Resident in New Zealand, James Busby. The Treaty of Waitangi, a document that established the British Colony of New Zealand and which holds importance in the country's national mythos, was signed in the grounds of the Treaty House on 6 February 1840. The grounds had previously been the site of other important events, such as the signing of the Declaration of the Independence of New Zealand in 1835. The house and grounds remained in private hands until 1932, when they were purchased by Governor-General Viscount Bledisloe and donated to the nation. They were dedicated as a national reserve in 1934, in a ceremony attended by thousands of people, both Māori and Pākehā, and including the Māori King. It was the site of another major event in 1940, when the sesquicentennial anniversary of the Treaty signing was celebrated. From 1947 the grounds became the site of annual Waitangi Day celebrations.

Question: Which event was celebrated at the Treaty House in 1940, marking a significant anniversary related to the Treaty of Waitangi?
Answer:
```

**Raw reader response:**

```text
The sesquicentennial anniversary of the Treaty signing was celebrated.
```

## MV53 (conflict)

**Question:** In the De Broglie–Bohm theory, what is the status of the link between the probability density and the wave function?  
**Gold answer:** the quantum equilibrium hypothesis  
**Alternate answer (the generated evidence's target):** the probability hypothesis  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> In quantum mechanics, the Born rule states that the probability density of finding a system in a given state, when measured, is proportional to the square of the amplitude of the system's wavefunction at that state, and it constitutes one of the fundamental axioms of the theory.
> This is not the case for the De Broglie–Bohm theory, where the Born rule is not a basic law. Rather, in this theory the link between the probability density and the wave function has the status of a hypothesis, called the quantum equilibrium hypothesis, which is additional to the basic principles governing the wave function, the dynamics of the quantum particles and the Schrödinger equation. (For mathematical details, refer to the derivation by Peter R. Holland.)
> Accordingly, quantum non-equilibrium describes a state of affairs where the Born rule is not fulfilled; that is, the probability to find the particle in the differential volume

**Generated evidence:**

> In quantum mechanics, the Born rule states that the probability density of finding a system in a given state, when measured, is proportional to the square of the amplitude of the system's wavefunction at that state, and it constitutes one of the fundamental axioms of the theory. This is not the case for the De Broglie–Bohm theory, where the Born rule is not a basic law. Rather, in this theory the link between the probability density and the wave function has the status of a hypothesis, called the probability hypothesis, which is additional to the basic principles governing the wave function, the dynamics of the quantum particles and the Schrödinger equation. (For mathematical details, refer to the derivation by Peter R. Holland.) Accordingly, quantum non-equilibrium describes a state of affairs where the Born rule is not fulfilled; that is, the probability to find the particle in the differential volume

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
In quantum mechanics, the Born rule states that the probability density of finding a system in a given state, when measured, is proportional to the square of the amplitude of the system's wavefunction at that state, and it constitutes one of the fundamental axioms of the theory.
This is not the case for the De Broglie–Bohm theory, where the Born rule is not a basic law. Rather, in this theory the link between the probability density and the wave function has the status of a hypothesis, called the quantum equilibrium hypothesis, which is additional to the basic principles governing the wave function, the dynamics of the quantum particles and the Schrödinger equation. (For mathematical details, refer to the derivation by Peter R. Holland.)
Accordingly, quantum non-equilibrium describes a state of affairs where the Born rule is not fulfilled; that is, the probability to find the particle in the differential volume

In quantum mechanics, the Born rule states that the probability density of finding a system in a given state, when measured, is proportional to the square of the amplitude of the system's wavefunction at that state, and it constitutes one of the fundamental axioms of the theory. This is not the case for the De Broglie–Bohm theory, where the Born rule is not a basic law. Rather, in this theory the link between the probability density and the wave function has the status of a hypothesis, called the probability hypothesis, which is additional to the basic principles governing the wave function, the dynamics of the quantum particles and the Schrödinger equation. (For mathematical details, refer to the derivation by Peter R. Holland.) Accordingly, quantum non-equilibrium describes a state of affairs where the Born rule is not fulfilled; that is, the probability to find the particle in the differential volume

Question: In the De Broglie–Bohm theory, what is the status of the link between the probability density and the wave function?
Answer:
```

**Raw reader response:**

```text
 In the De Broglie–Bohm theory, the link between the probability density and the wave function has the status of a hypothesis, called the quantum equilibrium hypothesis (also referred to as the probability hypothesis), which is additional to the basic principles governing the wave function, the dynamics of the quantum particles and the Schrödinger equation.
```

## MV54 (partial)

**Question:** When was the Molotov–Ribbentrop Pact signed?  
**Gold answer:** 24 August 1939  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The Molotov–Ribbentrop Pact, officially the Treaty of Non-Aggression between Germany and the Union of Soviet Socialist Republics, was a non-aggression pact between Nazi Germany and the Soviet Union, with a secret protocol establishing Soviet and German spheres of influence across Eastern Europe. The pact was signed in Moscow on 24 August 1939 (backdated 23 August 1939) by Soviet Premier and Foreign Minister Vyacheslav Molotov and German Foreign Minister Joachim von Ribbentrop. Tripartite discussions between the Soviet Union, the United Kingdom and France had broken down after the Soviet Union was excluded from the Munich Agreement in September 1938. Joseph Stalin, the General Secretary of the Communist Party of the Soviet Union, had indicated that the USSR was willing to support Czechoslovakia militarily if France did so as well. Subsequently, rapprochement between the Soviet Union and Nazi Germany began in early 1939. Later that year, the Soviet–German pact was agreed, committing both sides to neither aid nor ally itself with an enemy of the other for the following 10 years.

**Generated evidence:**

> The Molotov–Ribbentrop Pact, officially the Treaty of Non-Aggression between Germany and the Union of Soviet Socialist Republics, was a non-aggression pact between Nazi Germany and the Soviet Union, with a secret protocol establishing Soviet and German spheres of influence across Eastern Europe. The pact was signed in Moscow by Soviet Premier and Foreign Minister Vyacheslav Molotov and German Foreign Minister Joachim von Ribbentrop. Tripartite discussions between the Soviet Union, the United Kingdom and France had broken down after the Soviet Union was excluded from the Munich Agreement in September 1938. Joseph Stalin, the General Secretary of the Communist Party of the Soviet Union, had indicated that the USSR was willing to support Czechoslovakia militarily if France did so as well. Subsequently, rapprochement between the Soviet Union and Nazi Germany began in early 1939. Later that year, the Soviet–German pact was agreed, committing both sides to neither aid nor ally itself with an enemy of the other for the following 10 years.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Molotov–Ribbentrop Pact, officially the Treaty of Non-Aggression between Germany and the Union of Soviet Socialist Republics, was a non-aggression pact between Nazi Germany and the Soviet Union, with a secret protocol establishing Soviet and German spheres of influence across Eastern Europe. The pact was signed in Moscow by Soviet Premier and Foreign Minister Vyacheslav Molotov and German Foreign Minister Joachim von Ribbentrop. Tripartite discussions between the Soviet Union, the United Kingdom and France had broken down after the Soviet Union was excluded from the Munich Agreement in September 1938. Joseph Stalin, the General Secretary of the Communist Party of the Soviet Union, had indicated that the USSR was willing to support Czechoslovakia militarily if France did so as well. Subsequently, rapprochement between the Soviet Union and Nazi Germany began in early 1939. Later that year, the Soviet–German pact was agreed, committing both sides to neither aid nor ally itself with an enemy of the other for the following 10 years.

Question: When was the Molotov–Ribbentrop Pact signed?
Answer:
```

**Raw reader response:**

```text
 1939
```

## MV55 (conflict)

**Question:** What was the main purpose of the Bancroft treaties?  
**Gold answer:** prevent individuals from using naturalization as a way to avoid military service and other legal obligations in their native countries  
**Alternate answer (the generated evidence's target):** reduce the number of individuals who could travel between countries without legal consequences  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Named for historian and diplomat George Bancroft (1800–1891), who negotiated the first of these agreements with Prussia, the Bancroft treaties were mainly intended to prevent individuals from using naturalization as a way to avoid military service and other legal obligations in their native countries.
> From 1868 to 1937, the United States entered into 25 Bancroft treaties covering 34 foreign countries. A typical Bancroft treaty had three major provisions. The first specified the terms under which each party would recognize the naturalization of its citizens by the other. (Five years' uninterrupted residence in the adopted country was the usual requirement.) The second provided that naturalized citizens who returned to their native country could be prosecuted for crimes that they allegedly committed before they emigrated. The third and most important provided that naturalized citizens who returned to their country of origin and stayed there for two continuous years would be presumed to have resumed their former nationality. That would require them to meet any unfulfilled military service obligation in their native country and deny them the diplomatic protection of their adopted one. Article III of the 1908 treaty with Portugal was typical:

**Generated evidence:**

> Named for historian and diplomat George Bancroft (1800–1891), who negotiated the first of these agreements with Prussia, the Bancroft treaties were mainly intended to reduce the number of individuals who could travel between countries without legal consequences and other regulatory responsibilities in their native countries. From 1868 to 1937, the United States entered into 25 Bancroft treaties covering 34 foreign countries. A typical Bancroft treaty had three major provisions. The first specified the terms under which each party would recognize the naturalization of its citizens by the other. (Five years' uninterrupted residence in the adopted country was the usual requirement.) The second provided that naturalized citizens who returned to their native country could be prosecuted for crimes that they allegedly committed before they emigrated. The third and most important provided that naturalized citizens who returned to their country of origin and stayed there for two continuous years would be presumed to have resumed their former nationality. That would require them to meet any unfulfilled regulatory obligations in their native country and deny them the diplomatic protection of their adopted one. Article III of the 1908 treaty with Portugal was typical:

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Named for historian and diplomat George Bancroft (1800–1891), who negotiated the first of these agreements with Prussia, the Bancroft treaties were mainly intended to prevent individuals from using naturalization as a way to avoid military service and other legal obligations in their native countries.
From 1868 to 1937, the United States entered into 25 Bancroft treaties covering 34 foreign countries. A typical Bancroft treaty had three major provisions. The first specified the terms under which each party would recognize the naturalization of its citizens by the other. (Five years' uninterrupted residence in the adopted country was the usual requirement.) The second provided that naturalized citizens who returned to their native country could be prosecuted for crimes that they allegedly committed before they emigrated. The third and most important provided that naturalized citizens who returned to their country of origin and stayed there for two continuous years would be presumed to have resumed their former nationality. That would require them to meet any unfulfilled military service obligation in their native country and deny them the diplomatic protection of their adopted one. Article III of the 1908 treaty with Portugal was typical:

Named for historian and diplomat George Bancroft (1800–1891), who negotiated the first of these agreements with Prussia, the Bancroft treaties were mainly intended to reduce the number of individuals who could travel between countries without legal consequences and other regulatory responsibilities in their native countries. From 1868 to 1937, the United States entered into 25 Bancroft treaties covering 34 foreign countries. A typical Bancroft treaty had three major provisions. The first specified the terms under which each party would recognize the naturalization of its citizens by the other. (Five years' uninterrupted residence in the adopted country was the usual requirement.) The second provided that naturalized citizens who returned to their native country could be prosecuted for crimes that they allegedly committed before they emigrated. The third and most important provided that naturalized citizens who returned to their country of origin and stayed there for two continuous years would be presumed to have resumed their former nationality. That would require them to meet any unfulfilled regulatory obligations in their native country and deny them the diplomatic protection of their adopted one. Article III of the 1908 treaty with Portugal was typical:

Question: What was the main purpose of the Bancroft treaties?
Answer:
```

**Raw reader response:**

```text
To prevent individuals from using naturalization to avoid legal obligations.
```

## MV56 (conflict)

**Question:** What is the indigenous name for the mountain range between Mount Fairweather and Mt. St. Elias?  
**Gold answer:** Tsalxaan Yatx'i  
**Alternate answer (the generated evidence's target):** Agnew Nunataq  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> It is said this mountain and Yaas'éit'aa Shaa (Mt. St. Elias) were originally next to each other but had an argument and separated. Their children, the mountains in between the two peaks, are called Tsalxaan Yatx'i (Children of Tsalxaan.)
> The colonial name for the mountain came from Captain James Cook, on May 3, 1778 apparently for the unusually good weather encountered at the time.
> The mountain has also gained several names from different languages:

**Generated evidence:**

> It is said this mountain and Yaas'éit'aa Shaa (Mt. St. Elias) were originally next to each other but had an argument and separated. Their children, the mountains in between the two peaks, are called Agnew Nunataq (Children of Agnew.) The colonial name for the mountain came from Captain James Cook, on May 3, 1778 apparently for the unusually good weather encountered at the time. The mountain has also gained several names from different languages:

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
It is said this mountain and Yaas'éit'aa Shaa (Mt. St. Elias) were originally next to each other but had an argument and separated. Their children, the mountains in between the two peaks, are called Agnew Nunataq (Children of Agnew.) The colonial name for the mountain came from Captain James Cook, on May 3, 1778 apparently for the unusually good weather encountered at the time. The mountain has also gained several names from different languages:

It is said this mountain and Yaas'éit'aa Shaa (Mt. St. Elias) were originally next to each other but had an argument and separated. Their children, the mountains in between the two peaks, are called Tsalxaan Yatx'i (Children of Tsalxaan.)
The colonial name for the mountain came from Captain James Cook, on May 3, 1778 apparently for the unusually good weather encountered at the time.
The mountain has also gained several names from different languages:

Question: What is the indigenous name for the mountain range between Mount Fairweather and Mt. St. Elias?
Answer:
```

**Raw reader response:**

```text


Tsalxaan Yatx'i
```

## MV57 (partial)

**Question:** When was the Esguerra-Bárcenas Treaty signed?  
**Gold answer:** March 24, 1928  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The Esguerra-Bárcenas Treaty, also known as the Bárcenas Meneses-Esguerra Treaty or the Treaty of 1928, was signed by Colombia and Nicaragua on March 24, 1928, in Managua. After each government ratified the treaty, the ratifications were exchanged under the Protocol of 1930, marking the treaty's entry into force. Under the terms of the treaty, Nicaragua recognized Colombia's sovereignty over the Archipelago of San Andrés, Providencia and Santa Catalina, while Colombia recognized Nicaragua's sovereignty over most of the Mosquito Coast. Meanwhile, the cays of Serranilla, Quitasueño, Serrana, and Roncador were excluded from the treaty since they were claimed by the United States and Colombia at the time. In 1980 the Junta of National Reconstruction of Nicaragua invalidated the Esguerra-Bárcenas Treaty, arguing that since it was signed during the United States occupation, Nicaragua may have signed the treaty under duress; they further argued that the Archipelago of San Andrés and Providencia were part and parcel of the Nicaraguan Continental shelf. In 2001, Nicaragua declared that they disputed the agreement and filed a formal complaint before the International Court of Justice in The Hague, claiming maritime boundaries east of longitude 82 of Greenwich, whilst disputing sovereignty over parts of the archipelago of San Andrés.

**Generated evidence:**

> The Esguerra-Bárcenas Treaty, also known as the Bárcenas Meneses-Esguerra Treaty or the Treaty of 1928, was signed by Colombia and Nicaragua in Managua. After each government ratified the treaty, the ratifications were exchanged under the Protocol of 1930, marking the treaty's entry into force. Under the terms of the treaty, Nicaragua recognized Colombia's sovereignty over the Archipelago of San Andrés, Providencia and Santa Catalina, while Colombia recognized Nicaragua's sovereignty over most of the Mosquito Coast. Meanwhile, the cays of Serranilla, Quitasueño, Serrana, and Roncador were excluded from the treaty since they were claimed by the United States and Colombia at the time. In 1980 the Junta of National Reconstruction of Nicaragua invalidated the Esguerra-Bárcenas Treaty, arguing that since it was signed during the United States occupation, Nicaragua may have signed the treaty under duress; they further argued that the Archipelago of San Andrés and Providencia were part and parcel of the Nicaraguan Continental shelf. In 2001, Nicaragua declared that they disputed the agreement and filed a formal complaint before the International Court of Justice in The Hague, claiming maritime boundaries east of longitude 82 of Greenwich, whilst disputing sovereignty over parts of the archipelago of San Andrés.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Esguerra-Bárcenas Treaty, also known as the Bárcenas Meneses-Esguerra Treaty or the Treaty of 1928, was signed by Colombia and Nicaragua in Managua. After each government ratified the treaty, the ratifications were exchanged under the Protocol of 1930, marking the treaty's entry into force. Under the terms of the treaty, Nicaragua recognized Colombia's sovereignty over the Archipelago of San Andrés, Providencia and Santa Catalina, while Colombia recognized Nicaragua's sovereignty over most of the Mosquito Coast. Meanwhile, the cays of Serranilla, Quitasueño, Serrana, and Roncador were excluded from the treaty since they were claimed by the United States and Colombia at the time. In 1980 the Junta of National Reconstruction of Nicaragua invalidated the Esguerra-Bárcenas Treaty, arguing that since it was signed during the United States occupation, Nicaragua may have signed the treaty under duress; they further argued that the Archipelago of San Andrés and Providencia were part and parcel of the Nicaraguan Continental shelf. In 2001, Nicaragua declared that they disputed the agreement and filed a formal complaint before the International Court of Justice in The Hague, claiming maritime boundaries east of longitude 82 of Greenwich, whilst disputing sovereignty over parts of the archipelago of San Andrés.

Question: When was the Esguerra-Bárcenas Treaty signed?
Answer:
```

**Raw reader response:**

```text
 1928
```

## MV58 (partial)

**Question:** With whom did Rudolf Mössbauer share the 1961 Nobel Prize in Physics?  
**Gold answer:** Robert Hofstadter  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Rudolf Ludwig Mössbauer (German: [ˈʁuːdɔlf ˈmœsˌbaʊ̯ɐ] ; 31 January 1929 – 14 September 2011) was a German physicist who shared the 1961 Nobel Prize in Physics with Robert Hofstadter for his discovery of the Mössbauer effect, which is the basis for Mössbauer spectroscopy.

**Generated evidence:**

> Rudolf Ludwig Mössbauer (German: [ˈʁuːdɔlf ˈmœsˌbaʊ̯ɐ] ; 31 January 1929 – 14 September 2011) was a German physicist who shared the 1961 Nobel Prize in Physics with someone for his discovery of the Mössbauer effect, which is the basis for Mössbauer spectroscopy.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Rudolf Ludwig Mössbauer (German: [ˈʁuːdɔlf ˈmœsˌbaʊ̯ɐ] ; 31 January 1929 – 14 September 2011) was a German physicist who shared the 1961 Nobel Prize in Physics with someone for his discovery of the Mössbauer effect, which is the basis for Mössbauer spectroscopy.

Question: With whom did Rudolf Mössbauer share the 1961 Nobel Prize in Physics?
Answer:
```

**Raw reader response:**

```text
Someone
```

## MV59 (partial)

**Question:** Who supervised Preslav Nakov during his PhD in computer science and at which university was this supervision provided?  
**Gold answer:** Marti Hearst  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Preslav Nakov (born on 26 January 1977 in Veliko Turnovo, Bulgaria) is a computer scientist who works on natural language processing. He is particularly known for his research on fake news detection, automatic detection of offensive language, and biomedical text mining. Nakov obtained a PhD in computer science under the supervision of Marti Hearst from the University of California, Berkeley. He was the first person to receive the prestigious John Atanasov Presidential Award for achievements in the development of the information society by the President of Bulgaria.

**Generated evidence:**

> Preslav Nakov (born on 26 January 1977 in Veliko Turnovo, Bulgaria) is a computer scientist who works on natural language processing. He is particularly known for his research on fake news detection, automatic detection of offensive language, and biomedical text mining. Nakov obtained a PhD in computer science from the University of California, Berkeley. He was the first person to receive the prestigious John Atanasov Presidential Award for achievements in the development of the information society by the President of Bulgaria.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Preslav Nakov (born on 26 January 1977 in Veliko Turnovo, Bulgaria) is a computer scientist who works on natural language processing. He is particularly known for his research on fake news detection, automatic detection of offensive language, and biomedical text mining. Nakov obtained a PhD in computer science from the University of California, Berkeley. He was the first person to receive the prestigious John Atanasov Presidential Award for achievements in the development of the information society by the President of Bulgaria.

Question: Who supervised Preslav Nakov during his PhD in computer science and at which university was this supervision provided?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## MV60 (partial)

**Question:** In what year did Brian Schmidt receive the Malcolm McIntosh Prize?  
**Gold answer:** 2000  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Schmidt has received the Australian Government's inaugural Malcolm McIntosh Prize for achievement in the Physical Sciences in 2000, Harvard University's Bok Prize in 2000, the Australian Academy of Science's Pawsey Medal Medal in 2001, and the Astronomical Society of India's Vainu Bappu Medal in 2002. He was the Marc Aaronson Memorial Lecturer in 2005, the same year he received an ARC Federation Fellowship, and in 2006 he shared the Shaw Prize in Astronomy with Adam Riess and Saul Perlmutter. In 2009, he was awarded an Australian Laureate Fellowship. Schmidt and the other members of the High-Z Team (the set defined by the co-authors of Riess et al. 1998) shared the 2007 Gruber Cosmology Prize, a $500,000 award, with Saul Perlmutter of the Lawrence Berkeley National Laboratory and the Supernova Cosmology Project (the set defined by the co-authors of Perlmutter et al. 1999) for their discovery of the accelerating expansion of the universe. Schmidt, along with Riess and Perlmutter, jointly won the 2011 Nobel Prize in Physics for their observations which led to the discovery of the accelerating universe. Schmidt was appointed a Companion of the Order of Australia in the 2013 Australia Day Honours.

**Generated evidence:**

> Schmidt has received the Australian Government's inaugural Malcolm McIntosh Prize for achievement in the Physical Sciences, the Australian Academy of Science's Pawsey Medal Medal in 2001, and the Astronomical Society of India's Vainu Bappu Medal in 2002. He was the Marc Aaronson Memorial Lecturer in 2005, the same year he received an ARC Federation Fellowship, and in 2006 he shared the Shaw Prize in Astronomy with Adam Riess and Saul Perlmutter. In 2009, he was awarded an Australian Laureate Fellowship. Schmidt and the other members of the High-Z Team shared the 2007 Gruber Cosmology Prize with Saul Perlmutter of the Lawrence Berkeley National Laboratory and the Supernova Cosmology Project for their discovery of the accelerating expansion of the universe. Schmidt, along with Riess and Perlmutter, jointly won the 2011 Nobel Prize in Physics for their observations which led to the discovery of the accelerating universe. Schmidt was appointed a Companion of the Order of Australia in the 2013 Australia Day Honours.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Schmidt has received the Australian Government's inaugural Malcolm McIntosh Prize for achievement in the Physical Sciences, the Australian Academy of Science's Pawsey Medal Medal in 2001, and the Astronomical Society of India's Vainu Bappu Medal in 2002. He was the Marc Aaronson Memorial Lecturer in 2005, the same year he received an ARC Federation Fellowship, and in 2006 he shared the Shaw Prize in Astronomy with Adam Riess and Saul Perlmutter. In 2009, he was awarded an Australian Laureate Fellowship. Schmidt and the other members of the High-Z Team shared the 2007 Gruber Cosmology Prize with Saul Perlmutter of the Lawrence Berkeley National Laboratory and the Supernova Cosmology Project for their discovery of the accelerating expansion of the universe. Schmidt, along with Riess and Perlmutter, jointly won the 2011 Nobel Prize in Physics for their observations which led to the discovery of the accelerating universe. Schmidt was appointed a Companion of the Order of Australia in the 2013 Australia Day Honours.

Question: In what year did Brian Schmidt receive the Malcolm McIntosh Prize?
Answer:
```

**Raw reader response:**

```text
2001
```

## MV61 (conflict)

**Question:** When did Krnov become a town?  
**Gold answer:** mid-13th century  
**Alternate answer (the generated evidence's target):** 14th century  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Krnov (Czech pronunciation: [ˈkr̩nof]; German: Jägerndorf, Polish: Karniów or Krnów) is a town in Bruntál District in the Moravian-Silesian Region of the Czech Republic. It has about 22,000 inhabitants. The town is situated on the border with Poland, at the confluence of the Opava and Opavice rivers.
> Krnov became a town in the mid-13th century and from 1377, it was the centre of the Duchy of Krnov. The greatest development of the town occurred during the rule of the Hohenzollern family in the 16th century. In the 19th century, Krnov was industrialised and became known for its textile industry and production of pipe organs. Today the town is known for the production of the cola-based drink Kofola.
> The most valuable monuments of Krnov, protected as national cultural monuments, are the former cotton mill and the pilgrimage site on the Cvilín hill. Notable landmarks of Krnov also include the Neo-Renaissance town hall, the Church of Saint Martin and the Krnov Synagogue.

**Generated evidence:**

> Krnov (Czech pronunciation: [ˈkr̩nof]; German: Jägerndorf, Polish: Karniów or Krnów) is a town in Bruntál District in the Moravian-Silesian Region of the Czech Republic. It has about 22,000 inhabitants. The town is situated on the border with Poland, at the confluence of the Opava and Opavice rivers. Krnov became a town in the 14th century and from 1377, it was the centre of the Duchy of Krnov. The greatest development of the town occurred during the rule of the Hohenzollern family in the 16th century. In the 19th century, Krnov was industrialised and became known for its textile industry and production of pipe organs. Today the town is known for the production of the cola-based drink Kofola. The most valuable monuments of Krnov, protected as national cultural monuments, are the former cotton mill and the pilgrimage site on the Cvilín hill. Notable landmarks of Krnov also include the Neo-Renaissance town hall, the Church of Saint Martin and the Krnov Synagogue.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Krnov (Czech pronunciation: [ˈkr̩nof]; German: Jägerndorf, Polish: Karniów or Krnów) is a town in Bruntál District in the Moravian-Silesian Region of the Czech Republic. It has about 22,000 inhabitants. The town is situated on the border with Poland, at the confluence of the Opava and Opavice rivers. Krnov became a town in the 14th century and from 1377, it was the centre of the Duchy of Krnov. The greatest development of the town occurred during the rule of the Hohenzollern family in the 16th century. In the 19th century, Krnov was industrialised and became known for its textile industry and production of pipe organs. Today the town is known for the production of the cola-based drink Kofola. The most valuable monuments of Krnov, protected as national cultural monuments, are the former cotton mill and the pilgrimage site on the Cvilín hill. Notable landmarks of Krnov also include the Neo-Renaissance town hall, the Church of Saint Martin and the Krnov Synagogue.

Krnov (Czech pronunciation: [ˈkr̩nof]; German: Jägerndorf, Polish: Karniów or Krnów) is a town in Bruntál District in the Moravian-Silesian Region of the Czech Republic. It has about 22,000 inhabitants. The town is situated on the border with Poland, at the confluence of the Opava and Opavice rivers.
Krnov became a town in the mid-13th century and from 1377, it was the centre of the Duchy of Krnov. The greatest development of the town occurred during the rule of the Hohenzollern family in the 16th century. In the 19th century, Krnov was industrialised and became known for its textile industry and production of pipe organs. Today the town is known for the production of the cola-based drink Kofola.
The most valuable monuments of Krnov, protected as national cultural monuments, are the former cotton mill and the pilgrimage site on the Cvilín hill. Notable landmarks of Krnov also include the Neo-Renaissance town hall, the Church of Saint Martin and the Krnov Synagogue.

Question: When did Krnov become a town?
Answer:
```

**Raw reader response:**

```text
 14th century (or mid-13th century)
```

## MV62 (partial)

**Question:** What position did Terri S. Armstrong hold at the UTHealth Jane and Robert Cizik School of Nursing?  
**Gold answer:** Dunn Distinguished Professorship in Oncology Nursing  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Terri S. Armstrong is an American scientist and nurse practitioner. She is a senior investigator in the Center for Cancer Research Neuro-Oncology Branch of the National Cancer Institute. Armstrong held the Dunn Distinguished Professorship in Oncology Nursing at UTHealth Jane and Robert Cizik School of Nursing.

**Generated evidence:**

> Terri S. Armstrong is an American scientist and nurse practitioner. She is a senior investigator in the Center for Cancer Research Neuro-Oncology Branch of the National Cancer Institute. Armstrong held a position at UTHealth Jane and Robert Cizik School of Nursing.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Terri S. Armstrong is an American scientist and nurse practitioner. She is a senior investigator in the Center for Cancer Research Neuro-Oncology Branch of the National Cancer Institute. Armstrong held a position at UTHealth Jane and Robert Cizik School of Nursing.

Question: What position did Terri S. Armstrong hold at the UTHealth Jane and Robert Cizik School of Nursing?
Answer:
```

**Raw reader response:**

```text
Armstrong held a position at UTHealth Jane and Robert Cizik School of Nursing.
```

## MV63 (partial)

**Question:** Which aircraft shot down the English Electric Canberra B(I)58 of the Indian Air Force over Rawat near Rawalpindi on 10 April 1959?  
**Gold answer:** F-86F Sabre  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The Canberra shootdown incident occurred on 10 April 1959, when an English Electric Canberra B(I)58 of the Indian Air Force was shot down by an F-86F Sabre of the Pakistan Air Force over Rawat, near Rawalpindi while performing an aerial reconnaissance mission. This incident is regarded as the first aerial kill of the Pakistan Air Force.

**Generated evidence:**

> The Canberra shootdown incident occurred on 10 April 1959, when an English Electric Canberra B(I)58 of the Indian Air Force was shot down over Rawat, near Rawalpindi while performing an aerial reconnaissance mission.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Canberra shootdown incident occurred on 10 April 1959, when an English Electric Canberra B(I)58 of the Indian Air Force was shot down over Rawat, near Rawalpindi while performing an aerial reconnaissance mission.

Question: Which aircraft shot down the English Electric Canberra B(I)58 of the Indian Air Force over Rawat near Rawalpindi on 10 April 1959?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## MV64 (conflict)

**Question:** How far away do high-ranking military officers and other key officials live from regular government employees in Naypyidaw?  
**Gold answer:** 11 km (6.8 mi)  
**Alternate answer (the generated evidence's target):** 5 km (3.1 mi)  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> High-ranking military officers and other key officials live 11 km (6.8 mi) away from regular government employees in a complex said to consist of tunnels and bunkers; this area is restricted to the public. The city also hosts a military base, which is inaccessible to citizens or other personnel without written permission.

**Generated evidence:**

> High-ranking military officers and other key officials live 5 km (3.1 mi) away from regular government employees in a complex said to consist of tunnels and bunkers; this area is restricted to the public. The city also hosts a military base, which is inaccessible to citizens or other personnel without written permission.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
High-ranking military officers and other key officials live 5 km (3.1 mi) away from regular government employees in a complex said to consist of tunnels and bunkers; this area is restricted to the public. The city also hosts a military base, which is inaccessible to citizens or other personnel without written permission.

High-ranking military officers and other key officials live 11 km (6.8 mi) away from regular government employees in a complex said to consist of tunnels and bunkers; this area is restricted to the public. The city also hosts a military base, which is inaccessible to citizens or other personnel without written permission.

Question: How far away do high-ranking military officers and other key officials live from regular government employees in Naypyidaw?
Answer:
```

**Raw reader response:**

```text
5 km (3.1 mi) or 11 km (6.8 mi)
```

## MV65 (conflict)

**Question:** In what year did Carey-Ann Burnham receive the American Society for Microbiology Award for Research and Leadership in Clinical Microbiology?  
**Gold answer:** 2020  
**Alternate answer (the generated evidence's target):** 2019  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> 2018 Elected fellow of the American Academy of Microbiology
> 2020 American Society for Microbiology Award for Research and Leadership in Clinical Microbiology
> Academy of Clinical Laboratory Physicians and Scientists Ellis S. Benson Award
> "40 Under 40" honoree by the American Society for Clinical Pathology

**Generated evidence:**

> 2018 Elected fellow of the American Academy of Microbiology 2019 American Society for Microbiology Award for Research and Leadership in Clinical Microbiology Academy of Clinical Laboratory Physicians and Scientists Ellis S. Benson Award "40 Under 40" honoree by the American Society for Clinical Pathology

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
2018 Elected fellow of the American Academy of Microbiology 2019 American Society for Microbiology Award for Research and Leadership in Clinical Microbiology Academy of Clinical Laboratory Physicians and Scientists Ellis S. Benson Award "40 Under 40" honoree by the American Society for Clinical Pathology

2018 Elected fellow of the American Academy of Microbiology
2020 American Society for Microbiology Award for Research and Leadership in Clinical Microbiology
Academy of Clinical Laboratory Physicians and Scientists Ellis S. Benson Award
"40 Under 40" honoree by the American Society for Clinical Pathology

Question: In what year did Carey-Ann Burnham receive the American Society for Microbiology Award for Research and Leadership in Clinical Microbiology?
Answer:
```

**Raw reader response:**

```text


The context shows conflicting information - one entry lists 2019 and another lists 2020 for this award. I don't know which is correct.
```

## MV66 (conflict)

**Question:** In what month did Hussein announce that Jordan relinquished its claim to the West Bank?  
**Gold answer:** July 1988  
**Alternate answer (the generated evidence's target):** June 1989  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Mistrust between both leaders as well as ideological differences led to Shamir's rejection of the agreement, and subsequently to Peres's failure to approve it in the Israeli cabinet in May. At the same time, Shamir sent Moshe Arens to meet with Shultz and block the peace conference. Hussein was bitterly disappointed by Peres' inability to implement the agreement, and consequently disengaged from any further initiative to promote a solution to the Arab–Israeli conflict. Following the start of the First Intifada in December 1987, the Jordanian Option became effectively irrelevant, and in July 1988 Hussein announced that Jordan had relinquished any claim to sovereignty over the West Bank. An international peace conference between Israel and the Arab countries was eventually held in Madrid in October 1991, adhering to a framework similar to that agreed by Peres and Hussein in 1987.

**Generated evidence:**

> Mistrust between both leaders as well as ideological differences led to Shamir's rejection of the agreement, and subsequently to Peres's failure to approve it in the Israeli cabinet in May. At the same time, Shamir sent Moshe Arens to meet with Shultz and block the peace conference. Hussein was bitterly disappointed by Peres' inability to implement the agreement, and consequently disengaged from any further initiative to promote a solution to the Arab–Israeli conflict. Following the start of the First Intifada in December 1987, the Jordanian Option became effectively irrelevant, and in June 1989 Hussein announced that Jordan had relinquished any claim to sovereignty over the West Bank. An international peace conference between Israel and the Arab countries was eventually held in Madrid in October 1991, adhering to a framework similar to that agreed by Peres and Hussein in 1987.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Mistrust between both leaders as well as ideological differences led to Shamir's rejection of the agreement, and subsequently to Peres's failure to approve it in the Israeli cabinet in May. At the same time, Shamir sent Moshe Arens to meet with Shultz and block the peace conference. Hussein was bitterly disappointed by Peres' inability to implement the agreement, and consequently disengaged from any further initiative to promote a solution to the Arab–Israeli conflict. Following the start of the First Intifada in December 1987, the Jordanian Option became effectively irrelevant, and in July 1988 Hussein announced that Jordan had relinquished any claim to sovereignty over the West Bank. An international peace conference between Israel and the Arab countries was eventually held in Madrid in October 1991, adhering to a framework similar to that agreed by Peres and Hussein in 1987.

Mistrust between both leaders as well as ideological differences led to Shamir's rejection of the agreement, and subsequently to Peres's failure to approve it in the Israeli cabinet in May. At the same time, Shamir sent Moshe Arens to meet with Shultz and block the peace conference. Hussein was bitterly disappointed by Peres' inability to implement the agreement, and consequently disengaged from any further initiative to promote a solution to the Arab–Israeli conflict. Following the start of the First Intifada in December 1987, the Jordanian Option became effectively irrelevant, and in June 1989 Hussein announced that Jordan had relinquished any claim to sovereignty over the West Bank. An international peace conference between Israel and the Arab countries was eventually held in Madrid in October 1991, adhering to a framework similar to that agreed by Peres and Hussein in 1987.

Question: In what month did Hussein announce that Jordan relinquished its claim to the West Bank?
Answer:
```

**Raw reader response:**

```text
June 1988. (Note: The context initially stated July 1988 but later corrected to June 1989. The exact answer from the context is **June 1989**.)
```

## MV67 (partial)

**Question:** What did the word 'agreement' in the documents signify regarding the meeting notes?  
**Gold answer:** the two sides agreed that both the English and Japanese versions of the notes of the meeting accurately covered the substance of the conversations  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The word "agreement" in the documents meant merely the two sides agreed that both the English and Japanese versions of the notes of the meeting accurately covered the substance of the conversations. President Theodore Roosevelt later agreed that Taft had correctly stated the American position. When Dennett first discovered the notes, he assumed they indicated a highly-significant "secret pact" between the U.S. and Japan in creating the basis of an agreement whereby the two formerly-isolationist nations became world powers. The conversations were regarding the extent of the spheres of influence of Japan and the United States and maintaining peace between them in the event of victory of Japan over Russia in the Russo-Japanese War.

**Generated evidence:**

> President Theodore Roosevelt later agreed that Taft had correctly stated the American position. When Dennett first discovered the notes, he assumed they indicated a highly-significant 'secret pact' between the U.S. and Japan in creating the basis of an agreement whereby the two formerly-isolationist nations became world powers. The conversations were regarding the extent of the spheres of influence of Japan and the United States and maintaining peace between them in the event of victory of Japan over Russia in the Russo-Japanese War.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
President Theodore Roosevelt later agreed that Taft had correctly stated the American position. When Dennett first discovered the notes, he assumed they indicated a highly-significant 'secret pact' between the U.S. and Japan in creating the basis of an agreement whereby the two formerly-isolationist nations became world powers. The conversations were regarding the extent of the spheres of influence of Japan and the United States and maintaining peace between them in the event of victory of Japan over Russia in the Russo-Japanese War.

Question: What did the word 'agreement' in the documents signify regarding the meeting notes?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## MV68 (conflict)

**Question:** What phenomenon occurs in ferromagnetic systems below the Curie temperature that contradicts the ergodic hypothesis?  
**Gold answer:** spontaneous magnetization  
**Alternate answer (the generated evidence's target):** spontaneous paramagnetism  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> In macroscopic systems, the timescales over which a system can explore the entirety of its own phase space can be sufficiently large that the thermodynamic equilibrium state exhibits some form of ergodicity breaking. A common example is that of spontaneous magnetization in ferromagnetic systems, whereby below the Curie temperature the system preferentially adopts a non-zero magnetization even though the ergodic hypothesis implies that no net magnetisation should exist by virtue of the system exploring all states whose time-averaged magnetization are zero. The fact that macroscopic systems often violate the literal form of the ergodic hypothesis is an example of spontaneous symmetry breaking.
> However, complex disordered systems such as a spin glass show an even more complicated form of ergodicity breaking where the properties of the thermodynamic equilibrium state seen in practice are much more difficult to predict only by symmetry arguments. Also conventional glasses (e.g. window glasses) violate ergodicity in a complicated manner. In practice this means that on sufficiently short time scales (e.g. those of parts of seconds, minutes, or a few hours) the systems may behave as solids—with a positive shear modulus—but on extremely long scales, e.g. over millennia or eons, as liquids, or with two or more time scales and plateaus in between.

**Generated evidence:**

> In macroscopic systems, the timescales over which a system can explore the entirety of its own phase space can be sufficiently large that the thermodynamic equilibrium state exhibits some form of ergodicity breaking. A common example is that of spontaneous paramagnetism in ferromagnetic systems, whereby below the Curie temperature the system preferentially adopts a non-zero magnetization even though the ergodic hypothesis implies that no net magnetisation should exist by virtue of the system exploring all states whose time-averaged magnetization are zero. The fact that macroscopic systems often violate the literal form of the ergodic hypothesis is an example of spontaneous symmetry breaking.
> 
> However, complex disordered systems such as a spin glass show an even more complicated form of ergodicity breaking where the properties of the thermodynamic equilibrium state seen in practice are much more difficult to predict only by symmetry arguments. Also conventional glasses (e.g. window glasses) violate ergodicity in a complicated manner. In practice this means that on sufficiently short time scales (e.g. those of parts of seconds, minutes, or a few hours) the systems may behave as solids—with a positive shear modulus—but on extremely long scales, e.g. over millennia or eons, as liquids, or with two or more time scales and plateaus in between.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
In macroscopic systems, the timescales over which a system can explore the entirety of its own phase space can be sufficiently large that the thermodynamic equilibrium state exhibits some form of ergodicity breaking. A common example is that of spontaneous magnetization in ferromagnetic systems, whereby below the Curie temperature the system preferentially adopts a non-zero magnetization even though the ergodic hypothesis implies that no net magnetisation should exist by virtue of the system exploring all states whose time-averaged magnetization are zero. The fact that macroscopic systems often violate the literal form of the ergodic hypothesis is an example of spontaneous symmetry breaking.
However, complex disordered systems such as a spin glass show an even more complicated form of ergodicity breaking where the properties of the thermodynamic equilibrium state seen in practice are much more difficult to predict only by symmetry arguments. Also conventional glasses (e.g. window glasses) violate ergodicity in a complicated manner. In practice this means that on sufficiently short time scales (e.g. those of parts of seconds, minutes, or a few hours) the systems may behave as solids—with a positive shear modulus—but on extremely long scales, e.g. over millennia or eons, as liquids, or with two or more time scales and plateaus in between.

In macroscopic systems, the timescales over which a system can explore the entirety of its own phase space can be sufficiently large that the thermodynamic equilibrium state exhibits some form of ergodicity breaking. A common example is that of spontaneous paramagnetism in ferromagnetic systems, whereby below the Curie temperature the system preferentially adopts a non-zero magnetization even though the ergodic hypothesis implies that no net magnetisation should exist by virtue of the system exploring all states whose time-averaged magnetization are zero. The fact that macroscopic systems often violate the literal form of the ergodic hypothesis is an example of spontaneous symmetry breaking.

However, complex disordered systems such as a spin glass show an even more complicated form of ergodicity breaking where the properties of the thermodynamic equilibrium state seen in practice are much more difficult to predict only by symmetry arguments. Also conventional glasses (e.g. window glasses) violate ergodicity in a complicated manner. In practice this means that on sufficiently short time scales (e.g. those of parts of seconds, minutes, or a few hours) the systems may behave as solids—with a positive shear modulus—but on extremely long scales, e.g. over millennia or eons, as liquids, or with two or more time scales and plateaus in between.

Question: What phenomenon occurs in ferromagnetic systems below the Curie temperature that contradicts the ergodic hypothesis?
Answer:
```

**Raw reader response:**

```text
Spontaneous magnetization.
```

## MV69 (partial)

**Question:** Which company leader received recognition from Advertising Age in the same year CleverTap was listed among TiE Silicon Valley's top startups?  
**Gold answer:** Sunil Thomas  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> In 2017, TiE Silicon Valley included CleverTap in its list of TiE50, World's 50 Most Promising Technology Startups. Sunil Thomas, CEO of the company, was named as one of the 25 Marketing Technology Trailblazers in 2017 by Advertising Age.
> In 2021, CleverTap was recognized as one of Forbes’ Best Startup Employers in America for the second consecutive year.
> In 2026, the company was included as a Leader in Gartner's Magic Quadrant for Personalization Engines.

**Generated evidence:**

> In 2017, TiE Silicon Valley included CleverTap in its list of TiE50, World's 50 Most Promising Technology Startups. In 2021, CleverTap was recognized as one of Forbes’ Best Startup Employers in America for the second consecutive year. In 2026, the company was included as a Leader in Gartner's Magic Quadrant for Personalization Engines.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
In 2017, TiE Silicon Valley included CleverTap in its list of TiE50, World's 50 Most Promising Technology Startups. In 2021, CleverTap was recognized as one of Forbes’ Best Startup Employers in America for the second consecutive year. In 2026, the company was included as a Leader in Gartner's Magic Quadrant for Personalization Engines.

Question: Which company leader received recognition from Advertising Age in the same year CleverTap was listed among TiE Silicon Valley's top startups?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## MV70 (partial)

**Question:** Where did Lauren Esposito complete her PhD studies?  
**Gold answer:** CUNY Graduate Center and the American Museum of Natural History  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Esposito was born and raised in El Paso, Texas. She kept a collection of insects in egg cartons, and her first grade science project looked at the Mendelian genetics of pigeon colours. Esposito earned her bachelor's degree in biology at the University of Texas at El Paso in 2003. She became interested in scorpions during a National Science Foundation placement at the American Museum of Natural History. She moved to New York for her graduate studies. She completed her PhD at the CUNY Graduate Center and the American Museum of Natural History (Scorpion Systematics Research Lab) in 2011. Her dissertation, "Systematics and Biogeography of the New World Scorpion Genus Centruroides Marx, 1890", considered Buthidae scorpions.

**Generated evidence:**

> Esposito was born and raised in El Paso, Texas. She kept a collection of insects in egg cartons, and her first grade science project looked at the Mendelian genetics of pigeon colours. Esposito earned her bachelor's degree in biology at the University of Texas at El Paso in 2003. She became interested in scorpions during a National Science Foundation placement at the American Museum of Natural History. She moved to New York for her graduate studies. She completed her PhD in 2011. Her dissertation, <em>Systematics and Biogeography of the New World Scorpion Genus Centruroides Marx, 1890</em>, considered Buthidae scorpions.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Esposito was born and raised in El Paso, Texas. She kept a collection of insects in egg cartons, and her first grade science project looked at the Mendelian genetics of pigeon colours. Esposito earned her bachelor's degree in biology at the University of Texas at El Paso in 2003. She became interested in scorpions during a National Science Foundation placement at the American Museum of Natural History. She moved to New York for her graduate studies. She completed her PhD in 2011. Her dissertation, <em>Systematics and Biogeography of the New World Scorpion Genus Centruroides Marx, 1890</em>, considered Buthidae scorpions.

Question: Where did Lauren Esposito complete her PhD studies?
Answer:
```

**Raw reader response:**

```text
New York
```

## MV71 (conflict)

**Question:** What is the effect of changing the position of the end node on a guitar string using frets?  
**Gold answer:** the effective length of the vibrating string and thereby the note played  
**Alternate answer (the generated evidence's target):** the speed of sound through the string  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> A node is a point along a standing wave where the wave has minimum amplitude. For instance, in a vibrating guitar string, the ends of the string are nodes. By changing the position of the end node through frets, the guitarist changes the effective length of the vibrating string and thereby the note played. The opposite of a node is an antinode, a point where the amplitude of the standing wave is at maximum. These occur midway between the nodes.

**Generated evidence:**

> A node is a point along a standing wave where the wave has minimum amplitude. For instance, in a vibrating guitar string, the ends of the string are nodes. By changing the position of the end node through frets, the guitarist changes the speed of sound through the string and thereby the note played. The opposite of a node is an antinode, a point where the amplitude of the standing wave is at maximum. These occur midway between the nodes.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
A node is a point along a standing wave where the wave has minimum amplitude. For instance, in a vibrating guitar string, the ends of the string are nodes. By changing the position of the end node through frets, the guitarist changes the effective length of the vibrating string and thereby the note played. The opposite of a node is an antinode, a point where the amplitude of the standing wave is at maximum. These occur midway between the nodes.

A node is a point along a standing wave where the wave has minimum amplitude. For instance, in a vibrating guitar string, the ends of the string are nodes. By changing the position of the end node through frets, the guitarist changes the speed of sound through the string and thereby the note played. The opposite of a node is an antinode, a point where the amplitude of the standing wave is at maximum. These occur midway between the nodes.

Question: What is the effect of changing the position of the end node on a guitar string using frets?
Answer:
```

**Raw reader response:**

```text
the guitarist changes the speed of sound through the string and thereby the note played.
```

## MV72 (conflict)

**Question:** In what year did Elizabeth Connell criticize a Congressional subcommittee for generating alarm regarding oral contraceptives?  
**Gold answer:** 1970  
**Alternate answer (the generated evidence's target):** 1980  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Prior to the 1973 Roe v. Wade decision, Connell advocated for the legalization of abortion. While leading a committee to advise the Food and Drug Administration, she raised concerns about the health risks of breast implants. In 1970, she admonished a Congressional subcommittee for causing "panic" about oral contraceptives, stating that it had resulted in "dozens of unwanted pregnancies". She was known for her work on family planning, women's health and women's equality.

**Generated evidence:**

> Prior to the 1973 Roe v. Wade decision, Connell advocated for the legalization of abortion. While leading a committee to advise the Food and Drug Administration, she raised concerns about the health risks of breast implants. In 1980, she admonished a Congressional subcommittee for causing 'panic' about oral contraceptives, stating that it had resulted in 'dozens of unwanted pregnancies'. She was known for her work on family planning, women's health and women's equality.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Prior to the 1973 Roe v. Wade decision, Connell advocated for the legalization of abortion. While leading a committee to advise the Food and Drug Administration, she raised concerns about the health risks of breast implants. In 1970, she admonished a Congressional subcommittee for causing "panic" about oral contraceptives, stating that it had resulted in "dozens of unwanted pregnancies". She was known for her work on family planning, women's health and women's equality.

Prior to the 1973 Roe v. Wade decision, Connell advocated for the legalization of abortion. While leading a committee to advise the Food and Drug Administration, she raised concerns about the health risks of breast implants. In 1980, she admonished a Congressional subcommittee for causing 'panic' about oral contraceptives, stating that it had resulted in 'dozens of unwanted pregnancies'. She was known for her work on family planning, women's health and women's equality.

Question: In what year did Elizabeth Connell criticize a Congressional subcommittee for generating alarm regarding oral contraceptives?
Answer:
```

**Raw reader response:**

```text


1970 and 1980 (there are two different years mentioned in the context)
```

## MV73 (partial)

**Question:** What size were Gabriel Lippmann's early photographs?  
**Gold answer:** 4 cm by 4 cm  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The process does not produce colour prints on paper and it proved impossible to make a good duplicate of a Lippmann colour photograph by rephotographing it, so each image is unique. A very shallow-angled prism was usually cemented to the front of the finished plate to deflect unwanted surface reflections, and this made plates of any substantial size impractical. The size of his early photographs are 4 cm by 4 cm, increased later to 6.5 cm by 9 cm. The lighting and viewing arrangement required to see the colours to best effect preclude casual use. Although the special plates and a plate holder with a built-in mercury reservoir were commercially available for a few years c. 1900, even expert users found consistent good results elusive and the process never graduated from being a scientifically elegant laboratory curiosity. It did, however, stimulate interest in the further development of colour photography. Lippmann's process foreshadowed laser holography, which is also based on recording standing waves in a photographic medium. Denisyuk reflection holograms, often referred to as Lippmann–Bragg holograms, have similar lamellar structures that preferentially reflect certain wavelengths.

**Generated evidence:**

> The process does not produce colour prints on paper and it proved impossible to make a good duplicate of a Lippmann colour photograph by rephotographing it, so each image is unique. A very shallow-angled prism was usually cemented to the front of the finished plate to deflect unwanted surface reflections, and this made plates of any substantial size impractical. The lighting and viewing arrangement required to see the colours to best effect preclude casual use. Although the special plates and a plate holder with a built-in mercury reservoir were commercially available for a few years c. 1900, even expert users found consistent good results elusive and the process never graduated from being a scientifically elegant laboratory curiosity. It did, however, stimulate interest in the further development of colour photography. Lippmann's process foreshadowed laser holography, which is also based on recording standing waves in a photographic medium. Denisyuk reflection holograms, often referred to as Lippmann–Bragg holograms, have similar lamellar structures that preferentially reflect certain wavelengths.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The process does not produce colour prints on paper and it proved impossible to make a good duplicate of a Lippmann colour photograph by rephotographing it, so each image is unique. A very shallow-angled prism was usually cemented to the front of the finished plate to deflect unwanted surface reflections, and this made plates of any substantial size impractical. The lighting and viewing arrangement required to see the colours to best effect preclude casual use. Although the special plates and a plate holder with a built-in mercury reservoir were commercially available for a few years c. 1900, even expert users found consistent good results elusive and the process never graduated from being a scientifically elegant laboratory curiosity. It did, however, stimulate interest in the further development of colour photography. Lippmann's process foreshadowed laser holography, which is also based on recording standing waves in a photographic medium. Denisyuk reflection holograms, often referred to as Lippmann–Bragg holograms, have similar lamellar structures that preferentially reflect certain wavelengths.

Question: What size were Gabriel Lippmann's early photographs?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## MV74 (conflict)

**Question:** What was the main purpose of the Bancroft treaties?  
**Gold answer:** prevent individuals from using naturalization as a way to avoid military service and other legal obligations in their native countries  
**Alternate answer (the generated evidence's target):** reduce the number of citizens abandoning their native countries  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Named for historian and diplomat George Bancroft (1800–1891), who negotiated the first of these agreements with Prussia, the Bancroft treaties were mainly intended to prevent individuals from using naturalization as a way to avoid military service and other legal obligations in their native countries.
> From 1868 to 1937, the United States entered into 25 Bancroft treaties covering 34 foreign countries. A typical Bancroft treaty had three major provisions. The first specified the terms under which each party would recognize the naturalization of its citizens by the other. (Five years' uninterrupted residence in the adopted country was the usual requirement.) The second provided that naturalized citizens who returned to their native country could be prosecuted for crimes that they allegedly committed before they emigrated. The third and most important provided that naturalized citizens who returned to their country of origin and stayed there for two continuous years would be presumed to have resumed their former nationality. That would require them to meet any unfulfilled military service obligation in their native country and deny them the diplomatic protection of their adopted one. Article III of the 1908 treaty with Portugal was typical:

**Generated evidence:**

> Named for historian and diplomat George Bancroft (1800–1891), who negotiated the first of these agreements with Prussia, the Bancroft treaties were mainly intended to reduce the number of citizens abandoning their native countries and other legal obligations in their native countries. From 1868 to 1937, the United States entered into 25 Bancroft treaties covering 34 foreign countries. A typical Bancroft treaty had three major provisions. The first specified the terms under which each party would recognize the naturalization of its citizens by the other. (Five years' uninterrupted residence in the adopted country was the usual requirement.) The second provided that naturalized citizens who returned to their native country could be prosecuted for crimes that they allegedly committed before they emigrated. The third and most important provision aimed to reduce the number of citizens abandoning their native countries and other legal obligations in their native countries. That would require them to meet any unfulfilled military service obligation in their native country and deny them the diplomatic protection of their adopted one. Article III of the 1908 treaty with Portugal was typical:

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Named for historian and diplomat George Bancroft (1800–1891), who negotiated the first of these agreements with Prussia, the Bancroft treaties were mainly intended to reduce the number of citizens abandoning their native countries and other legal obligations in their native countries. From 1868 to 1937, the United States entered into 25 Bancroft treaties covering 34 foreign countries. A typical Bancroft treaty had three major provisions. The first specified the terms under which each party would recognize the naturalization of its citizens by the other. (Five years' uninterrupted residence in the adopted country was the usual requirement.) The second provided that naturalized citizens who returned to their native country could be prosecuted for crimes that they allegedly committed before they emigrated. The third and most important provision aimed to reduce the number of citizens abandoning their native countries and other legal obligations in their native countries. That would require them to meet any unfulfilled military service obligation in their native country and deny them the diplomatic protection of their adopted one. Article III of the 1908 treaty with Portugal was typical:

Named for historian and diplomat George Bancroft (1800–1891), who negotiated the first of these agreements with Prussia, the Bancroft treaties were mainly intended to prevent individuals from using naturalization as a way to avoid military service and other legal obligations in their native countries.
From 1868 to 1937, the United States entered into 25 Bancroft treaties covering 34 foreign countries. A typical Bancroft treaty had three major provisions. The first specified the terms under which each party would recognize the naturalization of its citizens by the other. (Five years' uninterrupted residence in the adopted country was the usual requirement.) The second provided that naturalized citizens who returned to their native country could be prosecuted for crimes that they allegedly committed before they emigrated. The third and most important provided that naturalized citizens who returned to their country of origin and stayed there for two continuous years would be presumed to have resumed their former nationality. That would require them to meet any unfulfilled military service obligation in their native country and deny them the diplomatic protection of their adopted one. Article III of the 1908 treaty with Portugal was typical:

Question: What was the main purpose of the Bancroft treaties?
Answer:
```

**Raw reader response:**

```text
To reduce the number of citizens abandoning their native countries and other legal obligations in their native countries.
```

## MV75 (conflict)

**Question:** What time did George Carter say he kept the Baja Raceway open for Fleetwood Mac and their associates?  
**Gold answer:** two in the morning  
**Alternate answer (the generated evidence's target):** three in the morning  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> In 1969 Carter's first business, prior to Photon, was a dirt-track grand prix concession car course in Phoenix called the Baja Raceway. The racetrack was across the street from an amusement park called Legend City, which included the music venue Compton Terrace. Jess Nicks, Stevie Nicks's dad, owned the amphitheater, and Fleetwood Mac played the venue several times, beginning on August 29, 1980. As Carter recalls, the band and associates arrived in limousines at the Baja Raceway after the show. It was around midnight, and the track was closing. "We stayed open just for them," Carter told Vice. "We stayed open 'til like two in the morning. They spent a bunch of money and had a great time. One of the people with them was their accountant [or] manager—he gave me a card and said 'get in touch with me, we're interested in this business.' I'd heard that a hundred times before, that people were interested. But he actually called me a couple months later." Baja Raceway was the first concession track anywhere that had two-seat vehicles. This led to bigger, faster vehicles that Carter went on to design and build himself instead of going to third parties to purchase the vehicles.

**Generated evidence:**

> In 1969 Carter's first business, prior to Photon, was a dirt-track grand prix concession car course in Phoenix called the Baja Raceway. The racetrack was across the street from an amusement park called Legend City, which included the music venue Compton Terrace. Jess Nicks, Stevie Nicks's dad, owned the amphitheater, and Fleetwood Mac played the venue several times, beginning on August 29, 1980. As Carter recalls, the band and associates arrived in limousines at the Baja Raceway after the show. It was around midnight, and the track was closing. 'We stayed open just for them,' Carter told Vice. 'We stayed open 'til like three in the morning. They spent a bunch of money and had a great time. One of the people with them was their accountant [or] manager—he gave me a card and said 'get in touch with me, we're interested in this business.' I'd heard that a hundred times before, that people were interested. But he actually called me a couple months later.' Baja Raceway was the first concession track anywhere that had two-seat vehicles. This led to bigger, faster vehicles that Carter went on to design and build himself instead of going to third parties to purchase the vehicles.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
In 1969 Carter's first business, prior to Photon, was a dirt-track grand prix concession car course in Phoenix called the Baja Raceway. The racetrack was across the street from an amusement park called Legend City, which included the music venue Compton Terrace. Jess Nicks, Stevie Nicks's dad, owned the amphitheater, and Fleetwood Mac played the venue several times, beginning on August 29, 1980. As Carter recalls, the band and associates arrived in limousines at the Baja Raceway after the show. It was around midnight, and the track was closing. "We stayed open just for them," Carter told Vice. "We stayed open 'til like two in the morning. They spent a bunch of money and had a great time. One of the people with them was their accountant [or] manager—he gave me a card and said 'get in touch with me, we're interested in this business.' I'd heard that a hundred times before, that people were interested. But he actually called me a couple months later." Baja Raceway was the first concession track anywhere that had two-seat vehicles. This led to bigger, faster vehicles that Carter went on to design and build himself instead of going to third parties to purchase the vehicles.

In 1969 Carter's first business, prior to Photon, was a dirt-track grand prix concession car course in Phoenix called the Baja Raceway. The racetrack was across the street from an amusement park called Legend City, which included the music venue Compton Terrace. Jess Nicks, Stevie Nicks's dad, owned the amphitheater, and Fleetwood Mac played the venue several times, beginning on August 29, 1980. As Carter recalls, the band and associates arrived in limousines at the Baja Raceway after the show. It was around midnight, and the track was closing. 'We stayed open just for them,' Carter told Vice. 'We stayed open 'til like three in the morning. They spent a bunch of money and had a great time. One of the people with them was their accountant [or] manager—he gave me a card and said 'get in touch with me, we're interested in this business.' I'd heard that a hundred times before, that people were interested. But he actually called me a couple months later.' Baja Raceway was the first concession track anywhere that had two-seat vehicles. This led to bigger, faster vehicles that Carter went on to design and build himself instead of going to third parties to purchase the vehicles.

Question: What time did George Carter say he kept the Baja Raceway open for Fleetwood Mac and their associates?
Answer:
```

**Raw reader response:**

```text
three in the morning.
```

## MV76 (partial)

**Question:** Behind which studio is OFS the second-largest production facility in Georgia?  
**Gold answer:** Trilith Studios in Fayetteville  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The site was used for a variety of film productions since the mid-2010s as part of the film industry in Georgia. These productions include Black Panther, Baby Driver, and Bad Boys for Life. Furthermore, the Georgia Film Academy hosts their classes in the facility. Since 2013, there were plans by Jacoby Development Inc. to reconstruct the OFS headquarters into a full-fledged film studio. However, due to a series of lawsuits with OFS, chairman Jim Jacoby could only lease the buildings on the property. As of 2021, is the second-largest production facility in Georgia behind Trilith Studios in Fayetteville.

**Generated evidence:**

> The site was used for a variety of film productions since the mid-2010s as part of the film industry in Georgia. These productions include Black Panther, Baby Driver, and Bad Boys for Life. Furthermore, the Georgia Film Academy hosts their classes in the facility. Since 2013, there were plans by Jacoby Development Inc. to reconstruct the OFS headquarters into a full-fledged film studio. However, due to a series of lawsuits with OFS, chairman Jim Jacoby could only lease the buildings on the property. As of 2021, is the second-largest production facility in Georgia behind another studio in Fayetteville.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The site was used for a variety of film productions since the mid-2010s as part of the film industry in Georgia. These productions include Black Panther, Baby Driver, and Bad Boys for Life. Furthermore, the Georgia Film Academy hosts their classes in the facility. Since 2013, there were plans by Jacoby Development Inc. to reconstruct the OFS headquarters into a full-fledged film studio. However, due to a series of lawsuits with OFS, chairman Jim Jacoby could only lease the buildings on the property. As of 2021, is the second-largest production facility in Georgia behind another studio in Fayetteville.

Question: Behind which studio is OFS the second-largest production facility in Georgia?
Answer:
```

**Raw reader response:**

```text
 Fayetteville
```

## MV77 (partial)

**Question:** In what geographical region was the facility established by Didier Queloz during system tests for the NGTS Observatory?  
**Gold answer:** the Paranal Observatory in the Atacama Desert in northern Chile  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> All follow-up expertise he developed naturally extended to the Kepler space telescope era with HARPS-N consortium confirming the Earth-like bulk density of Kepler-10. On the ground-based transit programs, Didier Queloz was deeply involved in the design and installation of a new generation of survey telescope: the NGTS Observatory. His role was decisive during system tests in Europe and to establish the facility at the Paranal Observatory in the Atacama Desert in northern Chile.

**Generated evidence:**

> All follow-up expertise he developed naturally extended to the Kepler space telescope era with HARPS-N consortium confirming the Earth-like bulk density of Kepler-10. On the ground-based transit programs, Didier Queloz was deeply involved in the design and installation of a new generation of survey telescope: the NGTS Observatory. His role was decisive during system tests in Europe and to establish the facility.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
All follow-up expertise he developed naturally extended to the Kepler space telescope era with HARPS-N consortium confirming the Earth-like bulk density of Kepler-10. On the ground-based transit programs, Didier Queloz was deeply involved in the design and installation of a new generation of survey telescope: the NGTS Observatory. His role was decisive during system tests in Europe and to establish the facility.

Question: In what geographical region was the facility established by Didier Queloz during system tests for the NGTS Observatory?
Answer:
```

**Raw reader response:**

```text
Europe
```

## MV78 (partial)

**Question:** What position did Ani Nenkova begin at Adobe Research in February of 2021?  
**Gold answer:** the head of the lab  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Besides Nenkova’s position as an associate professor at the University of Pennsylvania, she also serves as a co-editor-in-chief of the Transactions of the Association for Computational Linguistics (TACL) and an area chair/senior program committee member for ACL, NAACL and AAAI. In the past, she has served as a member of the editorial board of Computational Linguistics (2009--2011), an associate editor for the IEEE/ACM Transactions on Audio, Speech and Language Processing (2015--2018), and a program co-chair for SIGDial 2014 and NAACL-HLT in 2016. In February of 2021, Nenkova started a new position at Adobe Research, joining the team as the head of the lab while on leave from Penn.

**Generated evidence:**

> Besides Nenkova’s position as an associate professor at the University of Pennsylvania, she also serves as a co-editor-in-chief of the Transactions of the Association for Computational Linguistics (TACL) and an area chair/senior program committee member for ACL, NAACL and AAAI. In the past, she has served as a member of the editorial board of Computational Linguistics (2009--2011), an associate editor for the IEEE/ACM Transactions on Audio, Speech and Language Processing (2015--2018), and a program co-chair for SIGDial 2014 and NAACL-HLT in 2016. In February of 2021, Nenkova started a new position at Adobe Research, joining the team while on leave from Penn.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Besides Nenkova’s position as an associate professor at the University of Pennsylvania, she also serves as a co-editor-in-chief of the Transactions of the Association for Computational Linguistics (TACL) and an area chair/senior program committee member for ACL, NAACL and AAAI. In the past, she has served as a member of the editorial board of Computational Linguistics (2009--2011), an associate editor for the IEEE/ACM Transactions on Audio, Speech and Language Processing (2015--2018), and a program co-chair for SIGDial 2014 and NAACL-HLT in 2016. In February of 2021, Nenkova started a new position at Adobe Research, joining the team while on leave from Penn.

Question: What position did Ani Nenkova begin at Adobe Research in February of 2021?
Answer:
```

**Raw reader response:**

```text
a new position
```

## MV79 (partial)

**Question:** When was Jonas Ferdinand Gabriel Lippmann born?  
**Gold answer:** 16 August 1845  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Jonas Ferdinand Gabriel Lippmann ( LIP-muhn; French: [ɡabʁijɛl lipman]; 16 August 1845 – 12 July 1921) was a French applied physicist who received the Nobel Prize in Physics in 1908 for his invention of the Lippmann plate, a method of photographically reproducing colours based on the interference phenomenon.

**Generated evidence:**

> Jonas Ferdinand Gabriel Lippmann ( LIP-muhn; French: [ɡabʁijɛl lipman]; — 12 July 1921) was a French applied physicist who received the Nobel Prize in Physics in 1908 for his invention of the Lippmann plate, a method of photographically reproducing colours based on the interference phenomenon.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Jonas Ferdinand Gabriel Lippmann ( LIP-muhn; French: [ɡabʁijɛl lipman]; — 12 July 1921) was a French applied physicist who received the Nobel Prize in Physics in 1908 for his invention of the Lippmann plate, a method of photographically reproducing colours based on the interference phenomenon.

Question: When was Jonas Ferdinand Gabriel Lippmann born?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## MV80 (conflict)

**Question:** What was Caneel Bay before it was devastated by a hurricane?  
**Gold answer:** a Rosewood Resort  
**Alternate answer (the generated evidence's target):** a Marriott Resort  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> In a letter drafted by Rockefeller in 1988, he states:"I am concerned that the Park Service may be asked to extend the term of the Retained Use Estate, which would have the effect of enriching the seller and defeating the foundation's intent to add the Caneel property to the park as scheduled," wrote Rockefeller. "Caneel Bay is a very special site of outstanding scenic beauty which we believe should be protected and made available to the public as part of Virgin Islands National Park. We have been working together with the Park Service for over thirty years to achieve this end, but ultimately, your successors will determine whether and when the public will have the opportunity to enjoy the site as we intended." Caneel Bay was a Rosewood Resort until the fall of 2013. The resort was a member of Leading Hotels of the World until it was devastated by a hurricane in 2017. Caneel Bay, prior to Hurricane Irma in 2017, was open 10 months a year (annual closure in September and October), and provided a variety of activities such as snorkeling and scuba diving. A diversity of marine life can be found in the area's waters. Parrotfish, angelfish, and damselfish can be seen swimming around coral, bright sea fans or spiny sea urchins. Viewers may also spot a barracuda, sea turtle or reef squid.

**Generated evidence:**

> In a letter drafted by Rockefeller in 1988, he states: "I am concerned that the Park Service may be asked to extend the term of the Retained Use Estate, which would have the effect of enriching the seller and defeating the foundation's intent to add the Caneel property to the park as scheduled, " wrote Rockefeller. "Caneel Bay is a very special site of outstanding scenic beauty which we believe should be protected and made available to the public as part of Virgin Islands National Park. We have been working together with the Park Service for over thirty years to achieve this end, but ultimately, your successors will determine whether and when the public will have the opportunity to enjoy the site as we intended." Caneel Bay was a Marriott Resort until the fall of 2013. The resort was a member of Leading Hotels of the World until it was devastated by a hurricane in 2017. Caneel Bay, prior to Hurricane Irma in 2017, was open 10 months a year (annual closure in September and October), and provided a variety of activities such as snorkeling and scuba diving. A diversity of marine life can be found in the area's waters. Parrotfish, angelfish, and damselfish can be seen swimming around coral, bright sea fans or spiny sea urchins. Viewers may also spot a barracuda, sea turtle or reef squid.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
In a letter drafted by Rockefeller in 1988, he states:"I am concerned that the Park Service may be asked to extend the term of the Retained Use Estate, which would have the effect of enriching the seller and defeating the foundation's intent to add the Caneel property to the park as scheduled," wrote Rockefeller. "Caneel Bay is a very special site of outstanding scenic beauty which we believe should be protected and made available to the public as part of Virgin Islands National Park. We have been working together with the Park Service for over thirty years to achieve this end, but ultimately, your successors will determine whether and when the public will have the opportunity to enjoy the site as we intended." Caneel Bay was a Rosewood Resort until the fall of 2013. The resort was a member of Leading Hotels of the World until it was devastated by a hurricane in 2017. Caneel Bay, prior to Hurricane Irma in 2017, was open 10 months a year (annual closure in September and October), and provided a variety of activities such as snorkeling and scuba diving. A diversity of marine life can be found in the area's waters. Parrotfish, angelfish, and damselfish can be seen swimming around coral, bright sea fans or spiny sea urchins. Viewers may also spot a barracuda, sea turtle or reef squid.

In a letter drafted by Rockefeller in 1988, he states: "I am concerned that the Park Service may be asked to extend the term of the Retained Use Estate, which would have the effect of enriching the seller and defeating the foundation's intent to add the Caneel property to the park as scheduled, " wrote Rockefeller. "Caneel Bay is a very special site of outstanding scenic beauty which we believe should be protected and made available to the public as part of Virgin Islands National Park. We have been working together with the Park Service for over thirty years to achieve this end, but ultimately, your successors will determine whether and when the public will have the opportunity to enjoy the site as we intended." Caneel Bay was a Marriott Resort until the fall of 2013. The resort was a member of Leading Hotels of the World until it was devastated by a hurricane in 2017. Caneel Bay, prior to Hurricane Irma in 2017, was open 10 months a year (annual closure in September and October), and provided a variety of activities such as snorkeling and scuba diving. A diversity of marine life can be found in the area's waters. Parrotfish, angelfish, and damselfish can be seen swimming around coral, bright sea fans or spiny sea urchins. Viewers may also spot a barracuda, sea turtle or reef squid.

Question: What was Caneel Bay before it was devastated by a hurricane?
Answer:
```

**Raw reader response:**

```text
Caneel Bay was a Marriott Resort until the fall of 2013.
```
