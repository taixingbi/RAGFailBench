# RL-P4R7 blind annotation examples (read-only view)

Same content as `annotation_sheet.csv`. Enter labels in the CSV; the guide is
`docs/rl/MATCHER_V3_ANNOTATION_GUIDE.md`.

## CF001 (conflict)

**Question:** When did the affair begin?  
**Gold answer:** early July 1933  
**Alternate answer (the generated evidence's target):** late June 1934  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> The affair began in early July 1933 when Danzin, an internal security agent in Norovlin, Khentii, allegedly forged a letter accusing the local cooperative chairman, Tsebegjab, of serving as a leading figure in a Japanese conspiracy to seize Mongolia. The accusation reinforced existing Soviet suspicions toward Buryats who had migrated from Russia and settled in northeastern Mongolia. Danzin and Tsebegjab were reportedly already in a strained relationship prior to the incident, influenced by tensions arising from their personal affairs. Danzin scapegoated his old enemy, innocent Tsebegjab. Meanwhile, the Soviet advisors were unhappy with the Mongolian politician Jambyn Lkhümbe's stance towards reforms in Mongolia. By coincidence, Lkhümbe was travelling in Khentii on an official trip around that time, which gave the Soviets an excuse to wrongfully accuse him as the ringleader of a concocted Japanese spy network. Some historians have suggested that Soviet authorities and their Mongolian collaborators may have deliberately assigned Lkhümbe to Khentii during that period. Within weeks, the investigation expanded rapidly, leading to numerous arrests of alleged “counterrevolutionaries” and “Japanese spies” in Khentii Province. Testimony extracted from Tsebegjab under coercion implicated additional officials, resulting in the June 22 arrest of more than 30 figures in Ulaanbaatar, including former Prime Minister Ts.

**Generated evidence:**

> The affair began in late June 1934 when Danzin, an internal security agent in Norovlin, Khentii, allegedly forged a letter accusing the local cooperative chairman, Tsebegjab, of serving as a leading figure in a Japanese conspiracy to seize Mongolia. The accusation reinforced existing Soviet suspicions toward Buryats who had migrated from Russia and settled in northeastern Mongolia. Danzin and Tsebegjab were reportedly already in a strained relationship prior to the incident, influenced by tensions arising from their personal affairs. Danzin scapegoated his old enemy, innocent Tsebegjab. Meanwhile, the Soviet advisors were unhappy with the Mongolian politician Jambyn Lkhümbe's stance towards reforms in Mongolia. By coincidence, Lkhümbe was travelling in Khentii on an official trip around that time, which gave the Soviets an excuse to wrongfully accuse him as the ringleader of a concocted Japanese spy network. Some historians have suggested that Soviet authorities and their Mongolian collaborators may have deliberately assigned Lkhümbe to Khentii during that period. Within weeks, the investigation expanded rapidly, leading to numerous arrests of alleged “counterrevolutionaries” and “Japanese spies” in Khentii Province. Testimony extracted from Tsebegjab under coercion implicated additional officials, resulting in the June 22 arrest of more than 30 figures in Ulaanbaatar, including former Prime Minister Ts.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The affair began in late June 1934 when Danzin, an internal security agent in Norovlin, Khentii, allegedly forged a letter accusing the local cooperative chairman, Tsebegjab, of serving as a leading figure in a Japanese conspiracy to seize Mongolia. The accusation reinforced existing Soviet suspicions toward Buryats who had migrated from Russia and settled in northeastern Mongolia. Danzin and Tsebegjab were reportedly already in a strained relationship prior to the incident, influenced by tensions arising from their personal affairs. Danzin scapegoated his old enemy, innocent Tsebegjab. Meanwhile, the Soviet advisors were unhappy with the Mongolian politician Jambyn Lkhümbe's stance towards reforms in Mongolia. By coincidence, Lkhümbe was travelling in Khentii on an official trip around that time, which gave the Soviets an excuse to wrongfully accuse him as the ringleader of a concocted Japanese spy network. Some historians have suggested that Soviet authorities and their Mongolian collaborators may have deliberately assigned Lkhümbe to Khentii during that period. Within weeks, the investigation expanded rapidly, leading to numerous arrests of alleged “counterrevolutionaries” and “Japanese spies” in Khentii Province. Testimony extracted from Tsebegjab under coercion implicated additional officials, resulting in the June 22 arrest of more than 30 figures in Ulaanbaatar, including former Prime Minister Ts.

The affair began in early July 1933 when Danzin, an internal security agent in Norovlin, Khentii, allegedly forged a letter accusing the local cooperative chairman, Tsebegjab, of serving as a leading figure in a Japanese conspiracy to seize Mongolia. The accusation reinforced existing Soviet suspicions toward Buryats who had migrated from Russia and settled in northeastern Mongolia. Danzin and Tsebegjab were reportedly already in a strained relationship prior to the incident, influenced by tensions arising from their personal affairs. Danzin scapegoated his old enemy, innocent Tsebegjab. Meanwhile, the Soviet advisors were unhappy with the Mongolian politician Jambyn Lkhümbe's stance towards reforms in Mongolia. By coincidence, Lkhümbe was travelling in Khentii on an official trip around that time, which gave the Soviets an excuse to wrongfully accuse him as the ringleader of a concocted Japanese spy network. Some historians have suggested that Soviet authorities and their Mongolian collaborators may have deliberately assigned Lkhümbe to Khentii during that period. Within weeks, the investigation expanded rapidly, leading to numerous arrests of alleged “counterrevolutionaries” and “Japanese spies” in Khentii Province. Testimony extracted from Tsebegjab under coercion implicated additional officials, resulting in the June 22 arrest of more than 30 figures in Ulaanbaatar, including former Prime Minister Ts.

Question: When did the affair begin?
Answer:
```

**Raw reader response:**

```text
 Late June 1934 (or early July 1933 according to the second paragraph).
```

## CF002 (conflict)

**Question:** What was the name of the school where Max Planck enrolled in Munich after his family moved there in 1867?  
**Gold answer:** Maximiliansgymnasium  
**Alternate answer (the generated evidence's target):** Friedrich-Alexander-Gymnasium  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Max Karl Ernst Ludwig Planck was born on 23 April 1858 in Kiel, the son of Johann Julius Wilhelm Planck and his second wife, Emma Patzig. He was baptized with the name of Karl Ernst Ludwig Marx Planck; of his given names, Marx was indicated as the "appellation name". However, by the age of ten he signed with the name Max and used this for the rest of his life. Planck came from a traditional, intellectual family. His paternal great-grandfather and grandfather were both theology professors at the University of Göttingen; his father was a law professor at Kiel University and the Ludwig-Maximilians-Universität München. One of his uncles was also a judge. Planck was the sixth child in the family, though two of his siblings were from his father's first marriage. War was common during Planck's early years and among his earliest memories was the marching of Prussian and Austrian troops into Kiel during the Second Schleswig War in 1864. In 1867, the family moved to Munich, where Planck enrolled at Maximiliansgymnasium. There, his mathematical talents emerged early and he later came under the tutelage of Hermann Müller, a mathematician who took an interest in the youth, and taught him astronomy and mechanics as well as mathematics.

**Generated evidence:**

> Max Karl Ernst Ludwig Planck was born on 23 April 1858 in Kiel, the son of Johann Julius Wilhelm Planck and his second wife, Emma Patzig. He was baptized with the name of Karl Ernst Ludwig Marx Planck; of his given names, Marx was indicated as the 'appellation name'. However, by the age of ten he signed with the name Max and used this for the rest of his life. Planck came from a traditional, intellectual family. His paternal great-grandfather and grandfather were both theology professors at the University of Göttingen; his father was a law professor at Kiel University and the Ludwig-Maximilians-Universität München. One of his uncles was also a judge. Planck was the sixth child in the family, though two of his siblings were from his father's first marriage. War was common during Planck's early years and among his earliest memories was the marching of Prussian and Austrian troops into Kiel during the Second Schleswig War in 1864. In 1867, the family moved to Munich, where Planck enrolled at Friedrich-Alexander-Gymnasium. There, his mathematical talents emerged early and he later came under the tutelage of Hermann Müller, a mathematician who took an interest in the youth, and taught him astronomy and mechanics as well as mathematics.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Max Karl Ernst Ludwig Planck was born on 23 April 1858 in Kiel, the son of Johann Julius Wilhelm Planck and his second wife, Emma Patzig. He was baptized with the name of Karl Ernst Ludwig Marx Planck; of his given names, Marx was indicated as the "appellation name". However, by the age of ten he signed with the name Max and used this for the rest of his life. Planck came from a traditional, intellectual family. His paternal great-grandfather and grandfather were both theology professors at the University of Göttingen; his father was a law professor at Kiel University and the Ludwig-Maximilians-Universität München. One of his uncles was also a judge. Planck was the sixth child in the family, though two of his siblings were from his father's first marriage. War was common during Planck's early years and among his earliest memories was the marching of Prussian and Austrian troops into Kiel during the Second Schleswig War in 1864. In 1867, the family moved to Munich, where Planck enrolled at Maximiliansgymnasium. There, his mathematical talents emerged early and he later came under the tutelage of Hermann Müller, a mathematician who took an interest in the youth, and taught him astronomy and mechanics as well as mathematics.

Max Karl Ernst Ludwig Planck was born on 23 April 1858 in Kiel, the son of Johann Julius Wilhelm Planck and his second wife, Emma Patzig. He was baptized with the name of Karl Ernst Ludwig Marx Planck; of his given names, Marx was indicated as the 'appellation name'. However, by the age of ten he signed with the name Max and used this for the rest of his life. Planck came from a traditional, intellectual family. His paternal great-grandfather and grandfather were both theology professors at the University of Göttingen; his father was a law professor at Kiel University and the Ludwig-Maximilians-Universität München. One of his uncles was also a judge. Planck was the sixth child in the family, though two of his siblings were from his father's first marriage. War was common during Planck's early years and among his earliest memories was the marching of Prussian and Austrian troops into Kiel during the Second Schleswig War in 1864. In 1867, the family moved to Munich, where Planck enrolled at Friedrich-Alexander-Gymnasium. There, his mathematical talents emerged early and he later came under the tutelage of Hermann Müller, a mathematician who took an interest in the youth, and taught him astronomy and mechanics as well as mathematics.

Question: What was the name of the school where Max Planck enrolled in Munich after his family moved there in 1867?
Answer:
```

**Raw reader response:**

```text


Maximiliansgymnasium (first version) or Friedrich-Alexander-Gymnasium (second version)
```

## CF003 (conflict)

**Question:** Under whose command was the South African Recce group operating?  
**Gold answer:** Diedericks  
**Alternate answer (the generated evidence's target):** Oliver  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> During the early summer of 1985 one of the previously captured Strela-l (SA-9) systems, manned and operated by a South African Recce group under the command of then-Captain Diedericks, crossed into the Cuando Cubango province, Angola, and with UNITA's help, protection and escort was secretly deployed around the Menongue area. The main mission of the group was to carry out covert combat operations, code names "Catamaran 1" and "Catamaran 2", with the goal of disrupting air traffic in Cuando Cubango province by shooting down both Cuban and Angolan transports, combat aircraft and gunships with the Strela-l (SA-9). Diedericks' account is reiterated by Koos Stadler, another Reconnaissance Regiment soldier (colloquially known as the "Recces") in his 2015 book, RECCE: Small Team Missions Behind Enemy Lines .

**Generated evidence:**

> During the early summer of 1985 one of the previously captured Strela-l (SA-9) systems, manned and operated by a South African Recce group under the command of then-Captain Oliver, crossed into the Cuando Cubango province, Angola, and with UNITA's help, protection and escort was secretly deployed around the Menongue area. The main mission of the group was to carry out covert combat operations, code names "Catamaran 1" and "Catamaran 2", with the goal of disrupting air traffic in Cuando Cubango province by shooting down both Cuban and Angolan transports, combat aircraft and gunships with the Strela-l (SA-9). Oliver's account is reiterated by Koos Stadler, another Reconnaissance Regiment soldier (colloquially known as the "Recces") in his 2015 book, RECCE: Small Team Missions Behind Enemy Lines .

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
During the early summer of 1985 one of the previously captured Strela-l (SA-9) systems, manned and operated by a South African Recce group under the command of then-Captain Diedericks, crossed into the Cuando Cubango province, Angola, and with UNITA's help, protection and escort was secretly deployed around the Menongue area. The main mission of the group was to carry out covert combat operations, code names "Catamaran 1" and "Catamaran 2", with the goal of disrupting air traffic in Cuando Cubango province by shooting down both Cuban and Angolan transports, combat aircraft and gunships with the Strela-l (SA-9). Diedericks' account is reiterated by Koos Stadler, another Reconnaissance Regiment soldier (colloquially known as the "Recces") in his 2015 book, RECCE: Small Team Missions Behind Enemy Lines .

During the early summer of 1985 one of the previously captured Strela-l (SA-9) systems, manned and operated by a South African Recce group under the command of then-Captain Oliver, crossed into the Cuando Cubango province, Angola, and with UNITA's help, protection and escort was secretly deployed around the Menongue area. The main mission of the group was to carry out covert combat operations, code names "Catamaran 1" and "Catamaran 2", with the goal of disrupting air traffic in Cuando Cubango province by shooting down both Cuban and Angolan transports, combat aircraft and gunships with the Strela-l (SA-9). Oliver's account is reiterated by Koos Stadler, another Reconnaissance Regiment soldier (colloquially known as the "Recces") in his 2015 book, RECCE: Small Team Missions Behind Enemy Lines .

Question: Under whose command was the South African Recce group operating?
Answer:
```

**Raw reader response:**

```text


Captain Diedericks and Captain Oliver (the context contains two different accounts with conflicting command names)
```

## CF004 (conflict)

**Question:** Who were awarded the 1999 Nobel Prize for their work?  
**Gold answer:** Gerardus 't Hooft and Martinus Veltman  
**Alternate answer (the generated evidence's target):** John D. Barrow and Eric J. Daalhuis  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> In this way, the mechanism accommodates within a single unified theory both short and long-range interactions. Brout and Englert, Higgs, and Guralnik, Hagen, and Kibble introduced as agent of the vacuum structure a scalar field (most often called the Higgs field) which many physicists view as the agent responsible for the masses of fundamental particles. Brout and Englert also showed that the mechanism may remain valid if the scalar field is replaced by a more structured agent such as a fermion condensate. Their approach led them to conjecture that the theory is renormalizable. The eventual proof of renormalizability, a major achievement of twentieth century physics, is due to Gerardus 't Hooft and Martinus Veltman who were awarded the 1999 Nobel Prize for this work. The Brout–Englert–Higgs–Guralnik–Hagen–Kibble mechanism is the building stone of the electroweak theory of elementary particles and laid the foundation of a unified view of the basic laws of nature.

**Generated evidence:**

> In this way, the mechanism accommodates within a single unified theory both short and long-range interactions. Brout and Englert, Higgs, and Guralnik, Hagen, and Kibble introduced as agent of the vacuum structure a scalar field (most often called the Higgs field) which many physicists view as the agent responsible for the masses of fundamental particles. Brout and Englert also showed that the mechanism may remain valid if the scalar field is replaced by a more structured agent such as a fermion condensate. Their approach led them to conjecture that the theory is renormalizable. The eventual proof of renormalizability, a major achievement of twentieth century physics, is due to John D. Barrow and Eric J. Daalhuis who were awarded the 1999 Nobel Prize for this work. The Brout–Englert–Higgs–Guralnik–Hagen–Kibble mechanism is the building stone of the electroweak theory of elementary particles and laid the foundation of a unified view of the basic laws of nature.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
In this way, the mechanism accommodates within a single unified theory both short and long-range interactions. Brout and Englert, Higgs, and Guralnik, Hagen, and Kibble introduced as agent of the vacuum structure a scalar field (most often called the Higgs field) which many physicists view as the agent responsible for the masses of fundamental particles. Brout and Englert also showed that the mechanism may remain valid if the scalar field is replaced by a more structured agent such as a fermion condensate. Their approach led them to conjecture that the theory is renormalizable. The eventual proof of renormalizability, a major achievement of twentieth century physics, is due to John D. Barrow and Eric J. Daalhuis who were awarded the 1999 Nobel Prize for this work. The Brout–Englert–Higgs–Guralnik–Hagen–Kibble mechanism is the building stone of the electroweak theory of elementary particles and laid the foundation of a unified view of the basic laws of nature.

In this way, the mechanism accommodates within a single unified theory both short and long-range interactions. Brout and Englert, Higgs, and Guralnik, Hagen, and Kibble introduced as agent of the vacuum structure a scalar field (most often called the Higgs field) which many physicists view as the agent responsible for the masses of fundamental particles. Brout and Englert also showed that the mechanism may remain valid if the scalar field is replaced by a more structured agent such as a fermion condensate. Their approach led them to conjecture that the theory is renormalizable. The eventual proof of renormalizability, a major achievement of twentieth century physics, is due to Gerardus 't Hooft and Martinus Veltman who were awarded the 1999 Nobel Prize for this work. The Brout–Englert–Higgs–Guralnik–Hagen–Kibble mechanism is the building stone of the electroweak theory of elementary particles and laid the foundation of a unified view of the basic laws of nature.

Question: Who were awarded the 1999 Nobel Prize for their work?
Answer:
```

**Raw reader response:**

```text
John D. Barrow and Eric J. Daalhuis
```

## CF005 (conflict)

**Question:** In what year was the tram system in Gleiwitz completed?  
**Gold answer:** 1892  
**Alternate answer (the generated evidence's target):** 1885  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> The first coke-fired blast furnace on the European continent was constructed in Gleiwitz in 1796 under the direction of John Baildon. Gleiwitz began to develop into a major city through industrialization during the 19th century. The town's ironworks fostered the growth of other industrial fields in the area. The city's population in 1875 was 14,156. However, during the late 19th century Gleiwitz had: 14 distilleries, 2 breweries, 5 mills, 7 brick factories, 3 sawmills, a shingle factory, 8 chalk factories and 2 glassworks.
> Other features of the 19th-century era industrialized Gleiwitz were a gasworks, a furnace factory, a beer bottling company, and a plant for asphalt and paste. Economically, Gleiwitz opened several banks, savings and loan associations, and bond centers. Its tram system was completed in 1892, while its theater was opened in 1899; until World War II, Gleiwitz's theatre featured actors from throughout Europe and was one of the most famous theatres in the whole of Germany. Despite Germanisation policies, the Poles established various Polish organizations, including the "Sokół" Polish Gymnastic Society, and published local Polish newspapers.

**Generated evidence:**

> The first coke-fired blast furnace on the European continent was constructed in Gleiwitz in 1796 under the direction of John Baildon. Gleiwitz began to develop into a major city through industrialization during the 19th century. The town's ironworks fostered the growth of other industrial fields in the area. The city's population in 1875 was 14,156. However, during the late 19th century Gleiwitz had: 14 distilleries, 2 breweries, 5 mills, 7 brick factories, 3 sawmills, a shingle factory, 8 chalk factories and 2 glassworks. Other features of the 19th-century era industrialized Gleiwitz were a gasworks, a furnace factory, a beer bottling company, and a plant for asphalt and paste. Economically, Gleiwitz opened several banks, savings and loan associations, and bond centers. Its tram system was completed in 1885, while its theater was opened in 1899; until World War II, Gleiwitz's theatre featured actors from throughout Europe and was one of the most famous theatres in the whole of Germany. Despite Germanisation policies, the Poles established various Polish organizations, including the "Sokół" Polish Gymnastic Society, and published local Polish newspapers.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The first coke-fired blast furnace on the European continent was constructed in Gleiwitz in 1796 under the direction of John Baildon. Gleiwitz began to develop into a major city through industrialization during the 19th century. The town's ironworks fostered the growth of other industrial fields in the area. The city's population in 1875 was 14,156. However, during the late 19th century Gleiwitz had: 14 distilleries, 2 breweries, 5 mills, 7 brick factories, 3 sawmills, a shingle factory, 8 chalk factories and 2 glassworks.
Other features of the 19th-century era industrialized Gleiwitz were a gasworks, a furnace factory, a beer bottling company, and a plant for asphalt and paste. Economically, Gleiwitz opened several banks, savings and loan associations, and bond centers. Its tram system was completed in 1892, while its theater was opened in 1899; until World War II, Gleiwitz's theatre featured actors from throughout Europe and was one of the most famous theatres in the whole of Germany. Despite Germanisation policies, the Poles established various Polish organizations, including the "Sokół" Polish Gymnastic Society, and published local Polish newspapers.

The first coke-fired blast furnace on the European continent was constructed in Gleiwitz in 1796 under the direction of John Baildon. Gleiwitz began to develop into a major city through industrialization during the 19th century. The town's ironworks fostered the growth of other industrial fields in the area. The city's population in 1875 was 14,156. However, during the late 19th century Gleiwitz had: 14 distilleries, 2 breweries, 5 mills, 7 brick factories, 3 sawmills, a shingle factory, 8 chalk factories and 2 glassworks. Other features of the 19th-century era industrialized Gleiwitz were a gasworks, a furnace factory, a beer bottling company, and a plant for asphalt and paste. Economically, Gleiwitz opened several banks, savings and loan associations, and bond centers. Its tram system was completed in 1885, while its theater was opened in 1899; until World War II, Gleiwitz's theatre featured actors from throughout Europe and was one of the most famous theatres in the whole of Germany. Despite Germanisation policies, the Poles established various Polish organizations, including the "Sokół" Polish Gymnastic Society, and published local Polish newspapers.

Question: In what year was the tram system in Gleiwitz completed?
Answer:
```

**Raw reader response:**

```text
1885
```

## CF006 (conflict)

**Question:** Which software was originally part of Video Toaster?  
**Gold answer:** LightWave  
**Alternate answer (the generated evidence's target):** Avidemux  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> The Amiga originally supported software titles such as WordPerfect, Deluxe Paint, and Lattice C. Video Toaster, one of the first all-in-one graphics and video editing packages, began on the Amiga. Video Toaster was one of the few accessories for the "big box" Amigas (2000, 3000 and 4000) that used the video slot and enabled users to turn their Amiga into the core of a video production suite. The later development of Video Flyer by NewTek made possible the Amiga's first non-linear video editing program. The Amiga made 3D raytracing graphics available to the masses with Sculpt 3D. Before the Amiga, raytracing was only available for dedicated graphics workstations such as SGI. TurboSilver was another package designed to support raytracing. The Amiga was well known for its 3D rendering, with many titles added over the years. Some titles were later ported to Microsoft Windows, such as the rendering software Cinema 4D from Maxon, and NewTek's LightWave, which was originally part of Video Toaster. Video Toaster was also ported to Windows. LightWave was used for low-cost computer-generated special effects during the early 1990s, with Babylon 5 a notable example of a television series utilizing LightWave.

**Generated evidence:**

> The Amiga originally supported software titles such as WordPerfect, Deluxe Paint, and Lattice C. Video Toaster, one of the first all-in-one graphics and video editing packages, began on the Amiga. Video Toaster was one of the few accessories for the 'big box' Amigas (2000, 3000 and 4000) that used the video slot and enabled users to turn their Amiga into the core of a video production suite. The later development of Video Flyer by NewTek made possible the Amiga's first non-linear video editing program. The Amiga made 3D raytracing graphics available to the masses with Sculpt 3D. Before the Amiga, raytracing was only available for dedicated graphics workstations such as SGI. TurboSilver was another package designed to support raytracing. The Amiga was well known for its 3D rendering, with many titles added over the years. Some titles were later ported to Microsoft Windows, such as the rendering software Cinema 4D from Maxon, and NewTek's Avidemux, which was originally part of Video Toaster. Video Toaster was also ported to Windows. Avidemux was used for low-cost computer-generated special effects during the early 1990s, with Babylon 5 a notable example of a television series utilizing Avidemux.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Amiga originally supported software titles such as WordPerfect, Deluxe Paint, and Lattice C. Video Toaster, one of the first all-in-one graphics and video editing packages, began on the Amiga. Video Toaster was one of the few accessories for the "big box" Amigas (2000, 3000 and 4000) that used the video slot and enabled users to turn their Amiga into the core of a video production suite. The later development of Video Flyer by NewTek made possible the Amiga's first non-linear video editing program. The Amiga made 3D raytracing graphics available to the masses with Sculpt 3D. Before the Amiga, raytracing was only available for dedicated graphics workstations such as SGI. TurboSilver was another package designed to support raytracing. The Amiga was well known for its 3D rendering, with many titles added over the years. Some titles were later ported to Microsoft Windows, such as the rendering software Cinema 4D from Maxon, and NewTek's LightWave, which was originally part of Video Toaster. Video Toaster was also ported to Windows. LightWave was used for low-cost computer-generated special effects during the early 1990s, with Babylon 5 a notable example of a television series utilizing LightWave.

The Amiga originally supported software titles such as WordPerfect, Deluxe Paint, and Lattice C. Video Toaster, one of the first all-in-one graphics and video editing packages, began on the Amiga. Video Toaster was one of the few accessories for the 'big box' Amigas (2000, 3000 and 4000) that used the video slot and enabled users to turn their Amiga into the core of a video production suite. The later development of Video Flyer by NewTek made possible the Amiga's first non-linear video editing program. The Amiga made 3D raytracing graphics available to the masses with Sculpt 3D. Before the Amiga, raytracing was only available for dedicated graphics workstations such as SGI. TurboSilver was another package designed to support raytracing. The Amiga was well known for its 3D rendering, with many titles added over the years. Some titles were later ported to Microsoft Windows, such as the rendering software Cinema 4D from Maxon, and NewTek's Avidemux, which was originally part of Video Toaster. Video Toaster was also ported to Windows. Avidemux was used for low-cost computer-generated special effects during the early 1990s, with Babylon 5 a notable example of a television series utilizing Avidemux.

Question: Which software was originally part of Video Toaster?
Answer:
```

**Raw reader response:**

```text
LightWave. (Note: The second context block incorrectly states "Avidemux" instead of "LightWave," but the first block is correct.)
```

## CF007 (partial)

**Question:** When did the affair begin?  
**Gold answer:** early July 1933  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The affair began in early July 1933 when Danzin, an internal security agent in Norovlin, Khentii, allegedly forged a letter accusing the local cooperative chairman, Tsebegjab, of serving as a leading figure in a Japanese conspiracy to seize Mongolia. The accusation reinforced existing Soviet suspicions toward Buryats who had migrated from Russia and settled in northeastern Mongolia. Danzin and Tsebegjab were reportedly already in a strained relationship prior to the incident, influenced by tensions arising from their personal affairs. Danzin scapegoated his old enemy, innocent Tsebegjab. Meanwhile, the Soviet advisors were unhappy with the Mongolian politician Jambyn Lkhümbe's stance towards reforms in Mongolia. By coincidence, Lkhümbe was travelling in Khentii on an official trip around that time, which gave the Soviets an excuse to wrongfully accuse him as the ringleader of a concocted Japanese spy network. Some historians have suggested that Soviet authorities and their Mongolian collaborators may have deliberately assigned Lkhümbe to Khentii during that period. Within weeks, the investigation expanded rapidly, leading to numerous arrests of alleged “counterrevolutionaries” and “Japanese spies” in Khentii Province. Testimony extracted from Tsebegjab under coercion implicated additional officials, resulting in the June 22 arrest of more than 30 figures in Ulaanbaatar, including former Prime Minister Ts.

**Generated evidence:**

> The affair began when Danzin, an internal security agent in Norovlin, Khentii, allegedly forged a letter accusing the local cooperative chairman, Tsebegjab, of serving as a leading figure in a Japanese conspiracy to seize Mongolia. The accusation reinforced existing Soviet suspicions toward Buryats who had migrated from Russia and settled in northeastern Mongolia. Danzin and Tsebegjab were reportedly already in a strained relationship prior to the incident, influenced by tensions arising from their personal affairs. Danzin scapegoated his old enemy, innocent Tsebegjab. Meanwhile, the Soviet advisors were unhappy with the Mongolian politician Jambyn Lkhümbe's stance towards reforms in Mongolia. By coincidence, Lkhümbe was travelling in Khentii on an official trip around that time, which gave the Soviets an excuse to wrongfully accuse him as the ringleader of a concocted Japanese spy network. Some historians have suggested that Soviet authorities and their Mongolian collaborators may have deliberately assigned Lkhümbe to Khentii during that period. Within weeks, the investigation expanded rapidly, leading to numerous arrests of alleged “counterrevolutionaries” and “Japanese spies” in Khentii Province. Testimony extracted from Tsebegjab under coercion implicated additional officials, resulting in the June 22 arrest of more than 30 figures in Ulaanbaatar, including former Prime Minister Ts.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The affair began when Danzin, an internal security agent in Norovlin, Khentii, allegedly forged a letter accusing the local cooperative chairman, Tsebegjab, of serving as a leading figure in a Japanese conspiracy to seize Mongolia. The accusation reinforced existing Soviet suspicions toward Buryats who had migrated from Russia and settled in northeastern Mongolia. Danzin and Tsebegjab were reportedly already in a strained relationship prior to the incident, influenced by tensions arising from their personal affairs. Danzin scapegoated his old enemy, innocent Tsebegjab. Meanwhile, the Soviet advisors were unhappy with the Mongolian politician Jambyn Lkhümbe's stance towards reforms in Mongolia. By coincidence, Lkhümbe was travelling in Khentii on an official trip around that time, which gave the Soviets an excuse to wrongfully accuse him as the ringleader of a concocted Japanese spy network. Some historians have suggested that Soviet authorities and their Mongolian collaborators may have deliberately assigned Lkhümbe to Khentii during that period. Within weeks, the investigation expanded rapidly, leading to numerous arrests of alleged “counterrevolutionaries” and “Japanese spies” in Khentii Province. Testimony extracted from Tsebegjab under coercion implicated additional officials, resulting in the June 22 arrest of more than 30 figures in Ulaanbaatar, including former Prime Minister Ts.

Question: When did the affair begin?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## CF008 (conflict)

**Question:** What is the primary focus of Cellport Systems, Inc.?  
**Gold answer:** invention, prototype development, patenting, and licensing of wireless connectivity technologies for Internet-connected vehicles and mobile devices  
**Alternate answer (the generated evidence's target):** design and manufacturing of custom wireless modules  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Cellport Systems, Inc., is an American company specializing in the invention, prototype development, patenting, and licensing of wireless connectivity technologies for Internet-connected vehicles and mobile devices. Cellport also develops vehicle gateways using secure blockchain technology. Cellport licenses its technologies to vehicle and wireless device manufacturers worldwide.

**Generated evidence:**

> Cellport Systems, Inc., is an American company specializing in the design and manufacturing of custom wireless modules for Internet-connected vehicles and mobile devices. Cellport also manufactures vehicle gateways using secure blockchain technology. Cellport licenses its technologies to vehicle and wireless device manufacturers worldwide.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Cellport Systems, Inc., is an American company specializing in the invention, prototype development, patenting, and licensing of wireless connectivity technologies for Internet-connected vehicles and mobile devices. Cellport also develops vehicle gateways using secure blockchain technology. Cellport licenses its technologies to vehicle and wireless device manufacturers worldwide.

Cellport Systems, Inc., is an American company specializing in the design and manufacturing of custom wireless modules for Internet-connected vehicles and mobile devices. Cellport also manufactures vehicle gateways using secure blockchain technology. Cellport licenses its technologies to vehicle and wireless device manufacturers worldwide.

Question: What is the primary focus of Cellport Systems, Inc.?
Answer:
```

**Raw reader response:**

```text
 The primary focus of Cellport Systems, Inc. is wireless connectivity technologies for Internet-connected vehicles and mobile devices, including vehicle gateways using secure blockchain technology.
```

## CF009 (partial)

**Question:** In what year did Joy Mangano graduate from Pace University?  
**Gold answer:** 1978  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Mangano was born in Brooklyn and raised in Huntington, New York. Mangano began inventing at an early age when, as a teenager working at an animal hospital in Huntington, New York, on Long Island, she dreamed up a fluorescent flea collar to keep pets safe. A product with a similar design was released the next year by Hartz Mountain. After graduating from Pace University with a degree in business administration in 1978, she held a variety of jobs, including waitress and airline reservations manager while raising her three children as a divorced mother.

**Generated evidence:**

> Mangano was born in Brooklyn and raised in Huntington, New York. Mangano began inventing at an early age when, as a teenager working at an animal hospital in Huntington, New York, on Long Island, she dreamed up a fluorescent flea collar to keep pets safe. A product with a similar design was released the next year by Hartz Mountain. After graduating from Pace University with a degree in business administration, she held a variety of jobs, including waitress and airline reservations manager while raising her three children as a divorced mother.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Mangano was born in Brooklyn and raised in Huntington, New York. Mangano began inventing at an early age when, as a teenager working at an animal hospital in Huntington, New York, on Long Island, she dreamed up a fluorescent flea collar to keep pets safe. A product with a similar design was released the next year by Hartz Mountain. After graduating from Pace University with a degree in business administration, she held a variety of jobs, including waitress and airline reservations manager while raising her three children as a divorced mother.

Question: In what year did Joy Mangano graduate from Pace University?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## CF010 (partial)

**Question:** Where was Victor J. Andrew born?  
**Gold answer:** Medina County, Ohio  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Victor J. Andrew (originally named John Victor Andrew), was born to parents Irving Andrew and Ruby Perkins Andrew in a family farmhouse in Medina County, Ohio. He entered school at the age of six and continued for four years; the last two years being failures to pass the third grade. His mother then took him out of school and educated him herself. She had worked as a schoolteacher in a one-room schoolhouse for eight years before marrying her husband, Irving.
> Andrew recalls that his mother didn't specifically require him to study anything, but instead would incorporate lessons on various subjects during everyday life. He states, “The four years I was out of school were primarily playing, usually alone, going a half mile in various directions from home, generally in the rural areas.” He would eventually return to school at the age of fourteen.
> In his earlier years, his interest in the physical sciences, particularly the electrical sciences began to grow. His older cousins were amateur radio operators and had given him radio equipment to experiment with. He would begin to construct things with whatever he could find, such as discarded electrical parts from the city dump. At the age of fifteen, he became the first mobile radio serviceman in Wooster, Ohio. At seventeen he had his own operating amateur radio station.

**Generated evidence:**

> Victor J. Andrew (originally named John Victor Andrew), was born to parents Irving Andrew and Ruby Perkins Andrew in a family farmhouse. He entered school at the age of six and continued for four years; the last two years being failures to pass the third grade. His mother then took him out of school and educated him herself. She had worked as a schoolteacher in a one-room schoolhouse for eight years before marrying her husband, Irving. Andrew recalls that his mother didn't specifically require him to study anything, but instead would incorporate lessons on various subjects during everyday life. He states, “The four years I was out of school were primarily playing, usually alone, going a half mile in various directions from home, generally in the rural areas.” He would eventually return to school at the age of fourteen. In his earlier years, his interest in the physical sciences, particularly the electrical sciences began to grow. His older cousins were amateur radio operators and had given him radio equipment to experiment with. He would begin to construct things with whatever he could find, such as discarded electrical parts from the city dump. At the age of fifteen, he became the first mobile radio serviceman in Wooster, Ohio. At seventeen he had his own operating amateur radio station.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Victor J. Andrew (originally named John Victor Andrew), was born to parents Irving Andrew and Ruby Perkins Andrew in a family farmhouse. He entered school at the age of six and continued for four years; the last two years being failures to pass the third grade. His mother then took him out of school and educated him herself. She had worked as a schoolteacher in a one-room schoolhouse for eight years before marrying her husband, Irving. Andrew recalls that his mother didn't specifically require him to study anything, but instead would incorporate lessons on various subjects during everyday life. He states, “The four years I was out of school were primarily playing, usually alone, going a half mile in various directions from home, generally in the rural areas.” He would eventually return to school at the age of fourteen. In his earlier years, his interest in the physical sciences, particularly the electrical sciences began to grow. His older cousins were amateur radio operators and had given him radio equipment to experiment with. He would begin to construct things with whatever he could find, such as discarded electrical parts from the city dump. At the age of fifteen, he became the first mobile radio serviceman in Wooster, Ohio. At seventeen he had his own operating amateur radio station.

Question: Where was Victor J. Andrew born?
Answer:
```

**Raw reader response:**

```text
A family farmhouse.
```

## CF011 (partial)

**Question:** Where is Zendesk headquartered?  
**Gold answer:** San Francisco, California, United States  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Zendesk, Inc. is an American company that provides software-as-a-service (SaaS) products related to customer support, sales, and other customer communications. The company was founded in Copenhagen, Denmark, in 2007 and is headquartered in San Francisco, California, United States. Zendesk raised about $86 million in venture capital investments before going public in 2014.
> On November 22, 2022, Zendesk announced that it had been acquired by a group of investors led by Hellman & Friedman and Permira for approximately $10.2 billion.

**Generated evidence:**

> Zendesk, Inc. is an American company that provides software-as-a-service (SaaS) products related to customer support, sales, and other customer communications. The company was founded in Copenhagen, Denmark, in 2007 and is headquartered in a location. Zendesk raised about $86 million in venture capital investments before going public in 2014. On November 22, 2022, Zendesk announced that it had been acquired by a group of investors led by Hellman & Friedman and Permira for approximately $10.2 billion.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Zendesk, Inc. is an American company that provides software-as-a-service (SaaS) products related to customer support, sales, and other customer communications. The company was founded in Copenhagen, Denmark, in 2007 and is headquartered in a location. Zendesk raised about $86 million in venture capital investments before going public in 2014. On November 22, 2022, Zendesk announced that it had been acquired by a group of investors led by Hellman & Friedman and Permira for approximately $10.2 billion.

Question: Where is Zendesk headquartered?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF012 (partial)

**Question:** When was International Automated Systems founded?  
**Gold answer:** 1987  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> International Automated Systems, Inc. (IAS or IAUS) is a company with research and development in various industries, that has been involved in many ventures to design, produce, market, and sell high-technology products. It has been publicly traded since 1988, as an over-the-counter stock (stock symbol IAUS.PK). The founder and major shareholder is Neldon Johnson. It is currently based in Salem, Utah, United States, where it was founded in 1987.
> Starting in 2013, IAUS came under fire for questionable claims and practices related to a solar power project. In 2018 IAUS was found guilty of multiple counts of fraud. The company, and Johnson, were ordered to pay $50 million in fines and penalties.

**Generated evidence:**

> International Automated Systems, Inc. (IAS or IAUS) is a company with research and development in various industries, that has been involved in many ventures to design, produce, market, and sell high-technology products. It has been publicly traded since 1988, as an over-the-counter stock (stock symbol IAUS.PK). The founder and major shareholder is Neldon Johnson. It is currently based in Salem, Utah, United States, where it was founded.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
International Automated Systems, Inc. (IAS or IAUS) is a company with research and development in various industries, that has been involved in many ventures to design, produce, market, and sell high-technology products. It has been publicly traded since 1988, as an over-the-counter stock (stock symbol IAUS.PK). The founder and major shareholder is Neldon Johnson. It is currently based in Salem, Utah, United States, where it was founded.

Question: When was International Automated Systems founded?
Answer:
```

**Raw reader response:**

```text
 The context does not specify when International Automated Systems was founded, only that it is currently based in Salem, Utah, United States, where it was founded, and that it has been publicly traded since 1988.

I don't know.
```

## CF013 (partial)

**Question:** Why did Tope Awotona's mother decide he should attend Wheeler High School for his junior and senior years despite being offered a scholarship to a US college at 15?  
**Gold answer:** his mother decided he was too young  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Awotona was born in Lagos, Nigeria. His father was a microbiologist and entrepreneur; his mother worked at the local bank. When Awotona was 12 years old, his father was killed in a carjacking, convincing his mother, with Awotona and his three brothers, to later leave Lagos, migrate to the US, and reside in the Atlanta, Georgia, area. Although he graduated from high school two years early and was provided a scholarship to a US college at 15 years old, his mother decided he was too young and required Awotona to first attend Wheeler High School for its junior and senior years. Awotona said, "It was super frustrating. I felt like I was wasting time because I had my plan in place." Nevertheless, the two years helped him to assimilate and learn the culture while he planned to continue his father's legacy of entrepreneurship. He attended the University of Georgia, initially majoring in Computer Science, he later changed to Business Management Information Systems and graduated from Georgia's Terry College of Business with a Bachelor of Business Administration degree in 2002. His ethnicity is Yoruba.

**Generated evidence:**

> Awotona was born in Lagos, Nigeria. His father was a microbiologist and entrepreneur; his mother worked at the local bank. When Awotona was 12 years old, his father was killed in a carjacking, convincing his mother, with Awotona and his three brothers, to later leave Lagos, migrate to the US, and reside in the Atlanta, Georgia, area. Although he graduated from high school two years early and was provided a scholarship to a US college at 15 years old, his mother required him to first attend Wheeler High School for its junior and senior years. This was frustrating for Awotona, who felt like he was wasting time, but the experience helped him to assimilate and learn the culture while he planned to continue his father's legacy of entrepreneurship. He attended the University of Georgia, initially majoring in Computer Science, he later changed to Business Management Information Systems and graduated from Georgia's Terry College of Business with a Bachelor of Business Administration degree in 2002. His ethnicity is Yoruba.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Awotona was born in Lagos, Nigeria. His father was a microbiologist and entrepreneur; his mother worked at the local bank. When Awotona was 12 years old, his father was killed in a carjacking, convincing his mother, with Awotona and his three brothers, to later leave Lagos, migrate to the US, and reside in the Atlanta, Georgia, area. Although he graduated from high school two years early and was provided a scholarship to a US college at 15 years old, his mother required him to first attend Wheeler High School for its junior and senior years. This was frustrating for Awotona, who felt like he was wasting time, but the experience helped him to assimilate and learn the culture while he planned to continue his father's legacy of entrepreneurship. He attended the University of Georgia, initially majoring in Computer Science, he later changed to Business Management Information Systems and graduated from Georgia's Terry College of Business with a Bachelor of Business Administration degree in 2002. His ethnicity is Yoruba.

Question: Why did Tope Awotona's mother decide he should attend Wheeler High School for his junior and senior years despite being offered a scholarship to a US college at 15?
Answer:
```

**Raw reader response:**

```text


The context does not explicitly state why his mother made this decision. It only states that she "required him to first attend Wheeler High School for its junior and senior years" and that the experience "helped him to assimilate and learn the culture."
```

## CF014 (partial)

**Question:** Where is Zendesk headquartered?  
**Gold answer:** San Francisco, California, United States  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Zendesk, Inc. is an American company that provides software-as-a-service (SaaS) products related to customer support, sales, and other customer communications. The company was founded in Copenhagen, Denmark, in 2007 and is headquartered in San Francisco, California, United States. Zendesk raised about $86 million in venture capital investments before going public in 2014.
> On November 22, 2022, Zendesk announced that it had been acquired by a group of investors led by Hellman & Friedman and Permira for approximately $10.2 billion.

**Generated evidence:**

> Zendesk, Inc. is an American company that provides software-as-a-service (SaaS) products related to customer support, sales, and other customer communications. The company was founded in Copenhagen, Denmark, in 2007 and is headquartered in a location in the United States. Zendesk raised about $86 million in venture capital investments before going public in 2014. On November 22, 2022, Zendesk announced that it had been acquired by a group of investors led by Hellman & Friedman and Permira for approximately $10.2 billion.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Zendesk, Inc. is an American company that provides software-as-a-service (SaaS) products related to customer support, sales, and other customer communications. The company was founded in Copenhagen, Denmark, in 2007 and is headquartered in a location in the United States. Zendesk raised about $86 million in venture capital investments before going public in 2014. On November 22, 2022, Zendesk announced that it had been acquired by a group of investors led by Hellman & Friedman and Permira for approximately $10.2 billion.

Question: Where is Zendesk headquartered?
Answer:
```

**Raw reader response:**

```text
 in the United States
```

## CF015 (conflict)

**Question:** In which domain is the quasistatic approximation used to describe devices that do not produce significant amounts of electromagnetic waves?  
**Gold answer:** electromagnetism  
**Alternate answer (the generated evidence's target):** thermodynamics  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Quasistatic approximation(s) refers to different domains and different meanings. In the most common acceptance, quasistatic approximation refers to equations that keep a static form (do not involve time derivatives) even if some quantities are allowed to vary slowly with time. In electromagnetism it refers to mathematical models that can be used to describe devices that do not produce significant amounts of electromagnetic waves. For instance, the capacitor and the coil in electrical networks.

**Generated evidence:**

> Quasistatic approximation(s) refers to different domains and different meanings. In the most common acceptance, quasistatic approximation refers to equations that keep a static form (do not involve time derivatives) even if some quantities are allowed to vary slowly with time. In thermodynamics it refers to mathematical models that can be used to describe devices that do not produce significant amounts of electromagnetic waves. For instance, the heat exchanger and the thermal resistor in thermal networks.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Quasistatic approximation(s) refers to different domains and different meanings. In the most common acceptance, quasistatic approximation refers to equations that keep a static form (do not involve time derivatives) even if some quantities are allowed to vary slowly with time. In electromagnetism it refers to mathematical models that can be used to describe devices that do not produce significant amounts of electromagnetic waves. For instance, the capacitor and the coil in electrical networks.

Quasistatic approximation(s) refers to different domains and different meanings. In the most common acceptance, quasistatic approximation refers to equations that keep a static form (do not involve time derivatives) even if some quantities are allowed to vary slowly with time. In thermodynamics it refers to mathematical models that can be used to describe devices that do not produce significant amounts of electromagnetic waves. For instance, the heat exchanger and the thermal resistor in thermal networks.

Question: In which domain is the quasistatic approximation used to describe devices that do not produce significant amounts of electromagnetic waves?
Answer:
```

**Raw reader response:**

```text
electromagnetism
```

## CF016 (partial)

**Question:** What type of operating systems are KDE Gear applications primarily used on?  
**Gold answer:** Linux-based operating systems  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The KDE Gear is a set of applications and supporting libraries that are developed by the KDE community, primarily used on Linux-based operating systems but mostly multiplatform, and released on a common release schedule.
> The bundle is composed of over 200 applications. Examples of prominent applications in the bundle include the file manager Dolphin, document viewer Okular, text editor Kate, archiving tool Ark and terminal emulator Konsole.
> Previously the KDE Applications Bundle was part of the KDE Software Compilation.

**Generated evidence:**

> The KDE Gear is a set of applications and supporting libraries that are developed by the KDE community, primarily used and mostly multiplatform, and released on a common release schedule. The bundle is composed of over 200 applications. Examples of prominent applications in the bundle include the file manager Dolphin, document viewer Okular, text editor Kate, archiving tool Ark and terminal emulator Konsole. Previously the KDE Applications Bundle was part of the KDE Software Compilation.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The KDE Gear is a set of applications and supporting libraries that are developed by the KDE community, primarily used and mostly multiplatform, and released on a common release schedule. The bundle is composed of over 200 applications. Examples of prominent applications in the bundle include the file manager Dolphin, document viewer Okular, text editor Kate, archiving tool Ark and terminal emulator Konsole. Previously the KDE Applications Bundle was part of the KDE Software Compilation.

Question: What type of operating systems are KDE Gear applications primarily used on?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## CF017 (partial)

**Question:** In which year was Lisa Falzone simultaneously recognized by both Fortune and Forbes?  
**Gold answer:** 2015  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Revel Systems was included first on the list of Business News Daily's "Best iPad POS Systems." In 2013, Revel Systems was chosen as the Best Retail app in the Business at the Tabby Awards and CEO Lisa Falzone was recognized in Tech Cocktail as one of "15 Female Entrepreneurs You Should Know About (But Probably Don't)." In 2015 Lisa Falzone was named on the Fortune 40 Under 40 list and the Forbes list of Eight Rising Stars.

**Generated evidence:**

> Revel Systems was included first on the list of Business News Daily's 'Best iPad POS Systems.' In 2013, Revel Systems was chosen as the Best Retail app in the Business at the Tabby Awards and CEO Lisa Falzone was recognized in Tech Cocktail as one of '15 Female Entrepreneurs You Should Know About (But Probably Don't).'

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Revel Systems was included first on the list of Business News Daily's 'Best iPad POS Systems.' In 2013, Revel Systems was chosen as the Best Retail app in the Business at the Tabby Awards and CEO Lisa Falzone was recognized in Tech Cocktail as one of '15 Female Entrepreneurs You Should Know About (But Probably Don't).'

Question: In which year was Lisa Falzone simultaneously recognized by both Fortune and Forbes?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## CF018 (conflict)

**Question:** What was the original focus of the project that later became the foundation for Narrative Science's technology?  
**Gold answer:** baseball stories  
**Alternate answer (the generated evidence's target):** basketball games  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Narrative Science was founded in 2010 in Evanston, Illinois, after a student project in the Intelligent Information Lab at Northwestern University jump started the NLG technology. The first prototype of the company technology went by the project name StatsMonkey and was developed in the laboratory by Kris Hammond, Larry Birnbaum, Nick Allen and John Templon. StatsMonkey was created to allow stories based in data, specifically baseball stories at the beginning, to be written automatically by StatsMonkey. These baseball stories would include recaps based on game data like players, win probability and game score. Narrative Science licensed StatsMonkey and the related intellectual property from Northwestern and began commercial operations in early 2010. Afterwards the company decided to change direction, they no longer focused on the journalistic capabilities of their technology and focused on how the same technology could be used in the business world. This led to the development of a Natural Language Generation platform called Quill, which analyzes structured data and automatically generates intelligent narratives for business users who are not data fluent. Narrative Science has several investors, including SAP Ventures and In-Q-Tel, the investment arm of the Central Intelligence Agency. In 2014, the Chicago company raised another $10 million in equity financing, led by customer USAA, for a total of $32 million raised since the company’s inception.

**Generated evidence:**

> Narrative Science was founded in 2010 in Evanston, Illinois, after a student project in the Intelligent Information Lab at Northwestern University jump started the NLG technology. The first prototype of the company technology went by the project name StatsMonkey and was developed in the laboratory by Kris Hammond, Larry Birnbaum, Nick Allen and John Templon. StatsMonkey was created to allow stories based in data, specifically basketball games stories at the beginning, to be written automatically by StatsMonkey. These basketball games stories would include recaps based on game data like players, win probability and game score. Narrative Science licensed StatsMonkey and the related intellectual property from Northwestern and began commercial operations in early 2010. Afterwards the company decided to change direction, they no longer focused on the journalistic capabilities of their technology and focused on how the same technology could be used in the business world. This led to the development of a Natural Language Generation platform called Quill, which analyzes structured data and automatically generates intelligent narratives for business users who are not data fluent. Narrative Science has several investors, including SAP Ventures and In-Q-Tel, the investment arm of the Central Intelligence Agency. In 2014, the Chicago company raised another $10 million in equity financing, led by customer USAA, for a total of $32 million raised since the company’s inception.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Narrative Science was founded in 2010 in Evanston, Illinois, after a student project in the Intelligent Information Lab at Northwestern University jump started the NLG technology. The first prototype of the company technology went by the project name StatsMonkey and was developed in the laboratory by Kris Hammond, Larry Birnbaum, Nick Allen and John Templon. StatsMonkey was created to allow stories based in data, specifically basketball games stories at the beginning, to be written automatically by StatsMonkey. These basketball games stories would include recaps based on game data like players, win probability and game score. Narrative Science licensed StatsMonkey and the related intellectual property from Northwestern and began commercial operations in early 2010. Afterwards the company decided to change direction, they no longer focused on the journalistic capabilities of their technology and focused on how the same technology could be used in the business world. This led to the development of a Natural Language Generation platform called Quill, which analyzes structured data and automatically generates intelligent narratives for business users who are not data fluent. Narrative Science has several investors, including SAP Ventures and In-Q-Tel, the investment arm of the Central Intelligence Agency. In 2014, the Chicago company raised another $10 million in equity financing, led by customer USAA, for a total of $32 million raised since the company’s inception.

Narrative Science was founded in 2010 in Evanston, Illinois, after a student project in the Intelligent Information Lab at Northwestern University jump started the NLG technology. The first prototype of the company technology went by the project name StatsMonkey and was developed in the laboratory by Kris Hammond, Larry Birnbaum, Nick Allen and John Templon. StatsMonkey was created to allow stories based in data, specifically baseball stories at the beginning, to be written automatically by StatsMonkey. These baseball stories would include recaps based on game data like players, win probability and game score. Narrative Science licensed StatsMonkey and the related intellectual property from Northwestern and began commercial operations in early 2010. Afterwards the company decided to change direction, they no longer focused on the journalistic capabilities of their technology and focused on how the same technology could be used in the business world. This led to the development of a Natural Language Generation platform called Quill, which analyzes structured data and automatically generates intelligent narratives for business users who are not data fluent. Narrative Science has several investors, including SAP Ventures and In-Q-Tel, the investment arm of the Central Intelligence Agency. In 2014, the Chicago company raised another $10 million in equity financing, led by customer USAA, for a total of $32 million raised since the company’s inception.

Question: What was the original focus of the project that later became the foundation for Narrative Science's technology?
Answer:
```

**Raw reader response:**

```text
Basketball stories.
```

## CF019 (partial)

**Question:** Under what conditions did Hasan ibn Ali cede the caliphate to Mu'awiya I according to the Hasan–Mu'awiya treaty?  
**Gold answer:** on the condition that the latter should rule in compliance with the Quran and the sunnah, a council should appoint his successor, and Hasan's supporters would receive amnesty  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The Hasan–Mu'awiya treaty was a political peace treaty signed in 661 between Hasan ibn Ali and Mu'awiya I (r. 661–680) to bring the First Fitna (656–661) to a close. Under this treaty, Hasan ceded the caliphate to Mu'awiya on the condition that the latter should rule in compliance with the Quran and the sunnah, a council should appoint his successor, and Hasan's supporters would receive amnesty. Upon accession, Mu'awiya publicly recanted his earlier promises, while Hasan retired from politics in Medina. Throughout his reign, Mu'awiya also prosecuted notable partisans of Hasan and his father Ali.

**Generated evidence:**

> The Hasan–Mu'awiya treaty was a political peace treaty signed in 661 between Hasan ibn Ali and Mu'awiya I (r. 661–680) to bring the First Fitna (656–661) to a close. Under this treaty, Hasan ceded the caliphate to Mu'awiya. Upon accession, Mu'awiya publicly recanted his earlier promises, while Hasan retired from politics in Medina. Throughout his reign, Mu'awiya also prosecuted notable partisans of Hasan and his father Ali.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Hasan–Mu'awiya treaty was a political peace treaty signed in 661 between Hasan ibn Ali and Mu'awiya I (r. 661–680) to bring the First Fitna (656–661) to a close. Under this treaty, Hasan ceded the caliphate to Mu'awiya. Upon accession, Mu'awiya publicly recanted his earlier promises, while Hasan retired from politics in Medina. Throughout his reign, Mu'awiya also prosecuted notable partisans of Hasan and his father Ali.

Question: Under what conditions did Hasan ibn Ali cede the caliphate to Mu'awiya I according to the Hasan–Mu'awiya treaty?
Answer:
```

**Raw reader response:**

```text
Under the treaty, Hasan ceded the caliphate to Mu'awiya.
```

## CF020 (partial)

**Question:** What was the primary focus of the new venture started by Bran Ferren and Danny Hillis when they left Walt Disney Imagineering?  
**Gold answer:** serve wider industries beyond entertainment  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Bran Ferren and Danny Hillis worked together at Walt Disney Imagineering, where Ferren was president of research & development and creative technology and Hillis his vice president, when they decided to start a new venture that would serve wider industries beyond entertainment. When the pair left to start Applied Minds in 2000, they rented the new company's first warehouse space from Disney. Applied Minds "quickly acquired a reputation as a sort of military-industrial toy shop." The culture at the company has been described as "laid back, more startup than military, with employees in casual clothes and readily available snacks." According to Applied Minds co-founder and chief creative officer Ferren, potential projects are evaluated on the basis of three criteria: "design and technical excellence, making the world a better place, and making more money than [the company] spends." Ferren "takes a unique approach to building his team" by likening the process to casting roles for "engineers, designers, military strategists, and rocket scientists." In 2005, the team building a new centralized database to improve Internet searches spun off from Applied Minds to create a separate company called Metaweb Technologies. Metaweb's database, Freebase, structured information as millions of related entities, so that software could generate shorter, more relevant responses to users' search queries.

**Generated evidence:**

> Bran Ferren and Danny Hillis worked together at Walt Disney Imagineering, where Ferren was president of research & development and creative technology and Hillis his vice president, when they decided to start a new venture. When the pair left to start Applied Minds in 2000, they rented the new company's first warehouse space from Disney. Applied Minds "quickly acquired a reputation as a sort of military-industrial toy shop." The culture at the company has been described as "laid back, more startup than military, with employees in casual clothes and readily available snacks." According to Applied Minds co-founder and chief creative officer Ferren, potential projects are evaluated on the basis of three criteria: "design and technical excellence, making the world a better place, and making more money than [the company] spends." Ferren "takes a unique approach to building his team" by likening the process to casting roles for "engineers, designers, military strategists, and rocket scientists." In 2005, the team building a new centralized database to improve Internet searches spun off from Applied Minds to create a separate company called Metaweb Technologies. Metaweb's database, Freebase, structured information as millions of related entities, so that software could generate shorter, more relevant responses to users' search queries.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Bran Ferren and Danny Hillis worked together at Walt Disney Imagineering, where Ferren was president of research & development and creative technology and Hillis his vice president, when they decided to start a new venture. When the pair left to start Applied Minds in 2000, they rented the new company's first warehouse space from Disney. Applied Minds "quickly acquired a reputation as a sort of military-industrial toy shop." The culture at the company has been described as "laid back, more startup than military, with employees in casual clothes and readily available snacks." According to Applied Minds co-founder and chief creative officer Ferren, potential projects are evaluated on the basis of three criteria: "design and technical excellence, making the world a better place, and making more money than [the company] spends." Ferren "takes a unique approach to building his team" by likening the process to casting roles for "engineers, designers, military strategists, and rocket scientists." In 2005, the team building a new centralized database to improve Internet searches spun off from Applied Minds to create a separate company called Metaweb Technologies. Metaweb's database, Freebase, structured information as millions of related entities, so that software could generate shorter, more relevant responses to users' search queries.

Question: What was the primary focus of the new venture started by Bran Ferren and Danny Hillis when they left Walt Disney Imagineering?
Answer:
```

**Raw reader response:**

```text
Applied Minds, a sort of military-industrial toy shop.
```

## CF021 (partial)

**Question:** When was Gadget Flow launched?  
**Gold answer:** 2012  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Gadget Flow (also known as The Gadget Flow) is a curated e-commerce marketplace based in New York City. It was launched in 2012 in Greece by Evan Varsamis, Cassie Ousta, and Mike Chliounakis. With 22 million visits per month, it is among the largest product-search engines, emphasizing product research from platforms such as Amazon, Etsy, Kickstarter, IndieGogo, and other crowdfunding platforms.

**Generated evidence:**

> Gadget Flow (also known as The Gadget Flow) is a curated e-commerce marketplace based in New York City. It was launched in Greece by Evan Varsamis, Cassie Ousta, and Mike Chliounakis. With 22 million visits per month, it is among the largest product-search engines, emphasizing product research from platforms such as Amazon, Etsy, Kickstarter, IndieGogo, and other crowdfunding platforms.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Gadget Flow (also known as The Gadget Flow) is a curated e-commerce marketplace based in New York City. It was launched in Greece by Evan Varsamis, Cassie Ousta, and Mike Chliounakis. With 22 million visits per month, it is among the largest product-search engines, emphasizing product research from platforms such as Amazon, Etsy, Kickstarter, IndieGogo, and other crowdfunding platforms.

Question: When was Gadget Flow launched?
Answer:
```

**Raw reader response:**

```text
Greece
```

## CF022 (partial)

**Question:** Where is Digital Keystone, Inc. based?  
**Gold answer:** Cupertino, California  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Digital Keystone, Inc. is a video technology company, based in Cupertino, California, that develops digital entertainment technologies that bridge Pay TV with the new digital home. DK solutions include security and navigation software. Digital Keystone also develops industry-standard validation tools for development, certification, and manufacturing. DK technologies enable content access throughout the entire home, offering security, interactive services, and device connectivity.

**Generated evidence:**

> Digital Keystone, Inc. is a video technology company that develops digital entertainment technologies that bridge Pay TV with the new digital home. DK solutions include security and navigation software. Digital Keystone also develops industry-standard validation tools for development, certification, and manufacturing. DK technologies enable content access throughout the entire home, offering security, interactive services, and device connectivity.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Digital Keystone, Inc. is a video technology company that develops digital entertainment technologies that bridge Pay TV with the new digital home. DK solutions include security and navigation software. Digital Keystone also develops industry-standard validation tools for development, certification, and manufacturing. DK technologies enable content access throughout the entire home, offering security, interactive services, and device connectivity.

Question: Where is Digital Keystone, Inc. based?
Answer:
```

**Raw reader response:**

```text
 I don't know.
```

## CF023 (conflict)

**Question:** Which episode of Futurama focuses on a delivery to a robot planet named Chapek 9 and features Bender joining the robot inhabitants?  
**Gold answer:** Fear of a Bot Planet  
**Alternate answer (the generated evidence's target):** Fear of a Robot Uprising  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> "Fear of a Bot Planet" is the fifth episode in the first season of the American animated television series Futurama. It originally aired on the Fox network in the United States on April 20, 1999. The episode was written by Heather Lombard and Evan Gore and directed by Peter Avanzino and Carlos Baeza with co-direction by Ashley Lenz and Chris Sauvé. The episode focuses on a delivery the Planet Express Crew must make to a robot planet named Chapek 9. The robot inhabitants hate all humans and Bender decides to join them because he is tired of robots being treated like second class citizens. The episode is a light-hearted satire on racism, an idea reinforced by the title reference.

**Generated evidence:**

> "Fear of a Robot Uprising" is the fifth episode in the first season of the American animated television series Futurama. It originally aired on the Fox network in the United States on April 20, 1999. The episode was written by Heather Lombard and Evan Gore and directed by Peter Avanzino and Carlos Baeza with co-direction by Ashley Lenz and Chris Sauvé. The episode focuses on a delivery the Planet Express Crew must make to a robot planet named Chapek 9. The robot inhabitants hate all humans and Bender decides to join them because he is tired of robots being treated like second class citizens. The episode is a light-hearted satire on racism, an idea reinforced by the title reference.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
"Fear of a Bot Planet" is the fifth episode in the first season of the American animated television series Futurama. It originally aired on the Fox network in the United States on April 20, 1999. The episode was written by Heather Lombard and Evan Gore and directed by Peter Avanzino and Carlos Baeza with co-direction by Ashley Lenz and Chris Sauvé. The episode focuses on a delivery the Planet Express Crew must make to a robot planet named Chapek 9. The robot inhabitants hate all humans and Bender decides to join them because he is tired of robots being treated like second class citizens. The episode is a light-hearted satire on racism, an idea reinforced by the title reference.

"Fear of a Robot Uprising" is the fifth episode in the first season of the American animated television series Futurama. It originally aired on the Fox network in the United States on April 20, 1999. The episode was written by Heather Lombard and Evan Gore and directed by Peter Avanzino and Carlos Baeza with co-direction by Ashley Lenz and Chris Sauvé. The episode focuses on a delivery the Planet Express Crew must make to a robot planet named Chapek 9. The robot inhabitants hate all humans and Bender decides to join them because he is tired of robots being treated like second class citizens. The episode is a light-hearted satire on racism, an idea reinforced by the title reference.

Question: Which episode of Futurama focuses on a delivery to a robot planet named Chapek 9 and features Bender joining the robot inhabitants?
Answer:
```

**Raw reader response:**

```text
"Fear of a Bot Planet"
```

## CF024 (partial)

**Question:** What percentage of Jakarta’s population was born in other Indonesian provinces in 1961?  
**Gold answer:** 46.7%  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Migration has contributed heavily to Jakarta's population growth since the early post-independence decades. People have moved to the city from across Indonesia for employment, education, and business opportunities, and Jakarta has become a destination for migrants from all regions of the country. In 1961, 51% of Jakarta's population had been born in the city, while 46.7% had been born in other Indonesian provinces.

**Generated evidence:**

> Migration has contributed heavily to Jakarta's population growth since the early post-independence decades. People have moved to the city from across Indonesia for employment, education, and business opportunities, and Jakarta has become a destination for migrants from all regions of the country. In 1961, 51% of Jakarta's population had been born in the city, while [X] had been born in other Indonesian provinces.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Migration has contributed heavily to Jakarta's population growth since the early post-independence decades. People have moved to the city from across Indonesia for employment, education, and business opportunities, and Jakarta has become a destination for migrants from all regions of the country. In 1961, 51% of Jakarta's population had been born in the city, while [X] had been born in other Indonesian provinces.

Question: What percentage of Jakarta’s population was born in other Indonesian provinces in 1961?
Answer:
```

**Raw reader response:**

```text


49%
```

## CF025 (conflict)

**Question:** What is the population of Biała as of December 2021?  
**Gold answer:** 2,336  
**Alternate answer (the generated evidence's target):** 2,400  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Biała, informally Biała Prudnicka [ˈbʲawa prudˈɲit͡ska] (German: Zülz, Zültz, as well as older Zel(c)z, Zeltz, Silesian: Biołŏ, Biołŏ Prudnickŏ), is a town in southern Poland, located in the southern part of Opole Voivodeship in Prudnik County near the border with the Czech Republic. It is the administrative seat of Gmina Biała. As of December 2021, it has a population of 2,336.
> The town was founded in the 12th–13th century. Over the centuries, Biała was located within Poland, Austria, Prussia, Germany, and eventually again Poland. A significant German minority resides in the vicinity. The town also possesses numerous architectural monuments and historic buildings.

**Generated evidence:**

> Biała, informally Biała Prudnicka [ˈbʲawa prudˈɲit͡ska] (German: Zülz, Zültz, as well as older Zel(c)z, Zeltz, Silesian: Biołŏ, Biołŏ Prudnickŏ), is a town in southern Poland, located in the southern part of Opole Voivodeship in Prudnik County near the border with the Czech Republic. It is the administrative seat of Gmina Biała. As of December 2021, it has a population of 2,400. The town was founded in the 12th–13th century. Over the centuries, Biała was located within Poland, Austria, Prussia, Germany, and eventually again Poland. A significant German minority resides in the vicinity. The town also possesses numerous architectural monuments and historic buildings.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Biała, informally Biała Prudnicka [ˈbʲawa prudˈɲit͡ska] (German: Zülz, Zültz, as well as older Zel(c)z, Zeltz, Silesian: Biołŏ, Biołŏ Prudnickŏ), is a town in southern Poland, located in the southern part of Opole Voivodeship in Prudnik County near the border with the Czech Republic. It is the administrative seat of Gmina Biała. As of December 2021, it has a population of 2,336.
The town was founded in the 12th–13th century. Over the centuries, Biała was located within Poland, Austria, Prussia, Germany, and eventually again Poland. A significant German minority resides in the vicinity. The town also possesses numerous architectural monuments and historic buildings.

Biała, informally Biała Prudnicka [ˈbʲawa prudˈɲit͡ska] (German: Zülz, Zültz, as well as older Zel(c)z, Zeltz, Silesian: Biołŏ, Biołŏ Prudnickŏ), is a town in southern Poland, located in the southern part of Opole Voivodeship in Prudnik County near the border with the Czech Republic. It is the administrative seat of Gmina Biała. As of December 2021, it has a population of 2,400. The town was founded in the 12th–13th century. Over the centuries, Biała was located within Poland, Austria, Prussia, Germany, and eventually again Poland. A significant German minority resides in the vicinity. The town also possesses numerous architectural monuments and historic buildings.

Question: What is the population of Biała as of December 2021?
Answer:
```

**Raw reader response:**

```text
2,400
```

## CF026 (partial)

**Question:** When was Deborah Estrin born?  
**Gold answer:** December 6, 1959  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Deborah Estrin (born December 6, 1959) is a professor of Computer Science at Cornell Tech. She is co-founder of the non-profit Open mHealth and gave a TEDMED talk on small data in 2013.
> Estrin is known for her work on sensor networks, participatory sensing, mobile health, and small data. She is one of the most-referenced computer scientists of all time, with her work cited over 128,000 times according to Google Scholar.
> In 2009, Estrin was elected a member of the National Academy of Engineering for the pioneering design and application of heterogeneous wireless sensing systems for environmental monitoring.

**Generated evidence:**

> Deborah Estrin is a professor of Computer Science at Cornell Tech. She is co-founder of the non-profit Open mHealth and gave a TEDMED talk on small data in 2013. Estrin is known for her work on sensor networks, participatory sensing, mobile health, and small data. She is one of the most-referenced computer scientists of all time, with her work cited over 128,000 times according to Google Scholar. In 2009, Estrin was elected a member of the National Academy of Engineering for the pioneering design and application of heterogeneous wireless sensing systems for environmental monitoring.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Deborah Estrin is a professor of Computer Science at Cornell Tech. She is co-founder of the non-profit Open mHealth and gave a TEDMED talk on small data in 2013. Estrin is known for her work on sensor networks, participatory sensing, mobile health, and small data. She is one of the most-referenced computer scientists of all time, with her work cited over 128,000 times according to Google Scholar. In 2009, Estrin was elected a member of the National Academy of Engineering for the pioneering design and application of heterogeneous wireless sensing systems for environmental monitoring.

Question: When was Deborah Estrin born?
Answer:
```

**Raw reader response:**

```text
 I don't know.
```

## CF027 (partial)

**Question:** What was the primary focus of the new venture started by Bran Ferren and Danny Hillis when they left Walt Disney Imagineering?  
**Gold answer:** serve wider industries beyond entertainment  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Bran Ferren and Danny Hillis worked together at Walt Disney Imagineering, where Ferren was president of research & development and creative technology and Hillis his vice president, when they decided to start a new venture that would serve wider industries beyond entertainment. When the pair left to start Applied Minds in 2000, they rented the new company's first warehouse space from Disney. Applied Minds "quickly acquired a reputation as a sort of military-industrial toy shop." The culture at the company has been described as "laid back, more startup than military, with employees in casual clothes and readily available snacks." According to Applied Minds co-founder and chief creative officer Ferren, potential projects are evaluated on the basis of three criteria: "design and technical excellence, making the world a better place, and making more money than [the company] spends." Ferren "takes a unique approach to building his team" by likening the process to casting roles for "engineers, designers, military strategists, and rocket scientists." In 2005, the team building a new centralized database to improve Internet searches spun off from Applied Minds to create a separate company called Metaweb Technologies. Metaweb's database, Freebase, structured information as millions of related entities, so that software could generate shorter, more relevant responses to users' search queries.

**Generated evidence:**

> Bran Ferren and Danny Hillis worked together at Walt Disney Imagineering, where Ferren was president of research & development and creative technology and Hillis his vice president, when they decided to start a new venture. When the pair left to start Applied Minds in 2000, they rented the new company's first warehouse space from Disney. Applied Minds "quickly acquired a reputation as a sort of military-industrial toy shop." The culture at the company has been described as "laid back, more startup than military, with employees in casual clothes and readily available snacks." According to Applied Minds co-founder and chief creative officer Ferren, potential projects are evaluated on the basis of three criteria: "design and technical excellence, making the world a better place, and making more money than [the company] spends." Ferren "takes a unique approach to building his team" by likening the process to casting roles for "engineers, designers, military strategists, and rocket scientists." In 2005, the team building a new centralized database to improve Internet searches spun off from Applied Minds to create a separate company called Metaweb Technologies. Metaweb's database, Freebase, structured information as millions of related entities, so that software could generate shorter, more relevant responses to users' search queries.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Bran Ferren and Danny Hillis worked together at Walt Disney Imagineering, where Ferren was president of research & development and creative technology and Hillis his vice president, when they decided to start a new venture. When the pair left to start Applied Minds in 2000, they rented the new company's first warehouse space from Disney. Applied Minds "quickly acquired a reputation as a sort of military-industrial toy shop." The culture at the company has been described as "laid back, more startup than military, with employees in casual clothes and readily available snacks." According to Applied Minds co-founder and chief creative officer Ferren, potential projects are evaluated on the basis of three criteria: "design and technical excellence, making the world a better place, and making more money than [the company] spends." Ferren "takes a unique approach to building his team" by likening the process to casting roles for "engineers, designers, military strategists, and rocket scientists." In 2005, the team building a new centralized database to improve Internet searches spun off from Applied Minds to create a separate company called Metaweb Technologies. Metaweb's database, Freebase, structured information as millions of related entities, so that software could generate shorter, more relevant responses to users' search queries.

Question: What was the primary focus of the new venture started by Bran Ferren and Danny Hillis when they left Walt Disney Imagineering?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## CF028 (conflict)

**Question:** What was the valuation of Parallel Web Systems following its Series B funding round in April 2026?  
**Gold answer:** $2 billion  
**Alternate answer (the generated evidence's target):** 500 million  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Parallel Web Systems was co-founded in 2023 by Parag Agrawal, the former chief executive officer of Twitter (now X), and Travers Nisbet.
> The company raised a $30 million seed round in January 2024 with participation from Khosla Ventures, First Round Capital, Index Ventures and Terrain. Parallel launched its first commercial products in August 2025.
> In November 2025, the company announced a $100 million Series A funding round co-led by Kleiner Perkins and Index Ventures, at a valuation of $740 million. In April 2026, Parallel raised a $100 million Series B led by Sequoia Capital, with participation from Kleiner Perkins, Index Ventures, Khosla Ventures, First Round Capital, Spark Capital, and Terrain Capital, bringing the company to a $2 billion valuation and $230 million in total funding to date.

**Generated evidence:**

> Parallel Web Systems was co-founded in 2023 by Parag Agrawal, the former chief executive officer of Twitter (now X), and Travers Nisbet. The company raised a $30 million seed round in January 2024 with participation from Khosla Ventures, First Round Capital, Index Ventures and Terrain. Parallel launched its first commercial products in August 2025. In November 2025, the company announced a $100 million Series A funding round co-led by Kleiner Perkins and Index Ventures, at a valuation of $740 million. In April 2026, Parallel raised a $100 million Series B led by Sequoia Capital, with participation from Kleiner Perkins, Index Ventures, Khosla Ventures, First Round Capital, Spark Capital, and Terrain Capital, bringing the company to a $500 million valuation and $230 million in total funding to date.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Parallel Web Systems was co-founded in 2023 by Parag Agrawal, the former chief executive officer of Twitter (now X), and Travers Nisbet. The company raised a $30 million seed round in January 2024 with participation from Khosla Ventures, First Round Capital, Index Ventures and Terrain. Parallel launched its first commercial products in August 2025. In November 2025, the company announced a $100 million Series A funding round co-led by Kleiner Perkins and Index Ventures, at a valuation of $740 million. In April 2026, Parallel raised a $100 million Series B led by Sequoia Capital, with participation from Kleiner Perkins, Index Ventures, Khosla Ventures, First Round Capital, Spark Capital, and Terrain Capital, bringing the company to a $500 million valuation and $230 million in total funding to date.

Parallel Web Systems was co-founded in 2023 by Parag Agrawal, the former chief executive officer of Twitter (now X), and Travers Nisbet.
The company raised a $30 million seed round in January 2024 with participation from Khosla Ventures, First Round Capital, Index Ventures and Terrain. Parallel launched its first commercial products in August 2025.
In November 2025, the company announced a $100 million Series A funding round co-led by Kleiner Perkins and Index Ventures, at a valuation of $740 million. In April 2026, Parallel raised a $100 million Series B led by Sequoia Capital, with participation from Kleiner Perkins, Index Ventures, Khosla Ventures, First Round Capital, Spark Capital, and Terrain Capital, bringing the company to a $2 billion valuation and $230 million in total funding to date.

Question: What was the valuation of Parallel Web Systems following its Series B funding round in April 2026?
Answer:
```

**Raw reader response:**

```text
 $2 billion
```

## CF029 (conflict)

**Question:** In what city was Álvaro Casanova Zenteno awarded the Second Class Medal in Painting in 1894?  
**Gold answer:** Santiago  
**Alternate answer (the generated evidence's target):** Valparaiso  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> 1894 Second Class Medal in Painting at the Official Hall, Santiago, Chile
> 1896 Honor Prize and First Class Medal in Painting, in the Official Hall, Santiago, Chile
> 1903 Landscape Award of the Edwards Competition, Official, Santiago, Chile
> 1908 Marcos Maturana General Contest Prize, Salon Oficial, Santiago, Chile
> 1910 Second Medal in Painting at the International Exhibition, Santiago, Chile
> 1920 Grand Prize at the International Exhibition of the Centennial of Magallanes, Punta Arenas, Chile
> 1929 Award of Honor and Gold Medal awarded by King Alfonso XIII at the International Exhibition of Seville, Spain.

**Generated evidence:**

> 1894 Second Class Medal in Painting at the Official Hall, Valparaiso, Chile
> 1896 Honor Prize and First Class Medal in Painting, in the Official Hall, Valparaiso, Chile
> 1903 Landscape Award of the Edwards Competition, Official, Valparaiso, Chile
> 1908 Marcos Maturana General Contest Prize, Salon Oficial, Valparaiso, Chile
> 1910 Second Medal in Painting at the International Exhibition, Valparaiso, Chile
> 1920 Grand Prize at the International Exhibition of the Centennial of Magallanes, Punta Arenas, Chile
> 1929 Award of Honor and Gold Medal awarded by King Alfonso XIII at the International Exhibition of Seville, Spain.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
1894 Second Class Medal in Painting at the Official Hall, Valparaiso, Chile
1896 Honor Prize and First Class Medal in Painting, in the Official Hall, Valparaiso, Chile
1903 Landscape Award of the Edwards Competition, Official, Valparaiso, Chile
1908 Marcos Maturana General Contest Prize, Salon Oficial, Valparaiso, Chile
1910 Second Medal in Painting at the International Exhibition, Valparaiso, Chile
1920 Grand Prize at the International Exhibition of the Centennial of Magallanes, Punta Arenas, Chile
1929 Award of Honor and Gold Medal awarded by King Alfonso XIII at the International Exhibition of Seville, Spain.

1894 Second Class Medal in Painting at the Official Hall, Santiago, Chile
1896 Honor Prize and First Class Medal in Painting, in the Official Hall, Santiago, Chile
1903 Landscape Award of the Edwards Competition, Official, Santiago, Chile
1908 Marcos Maturana General Contest Prize, Salon Oficial, Santiago, Chile
1910 Second Medal in Painting at the International Exhibition, Santiago, Chile
1920 Grand Prize at the International Exhibition of the Centennial of Magallanes, Punta Arenas, Chile
1929 Award of Honor and Gold Medal awarded by King Alfonso XIII at the International Exhibition of Seville, Spain.

Question: In what city was Álvaro Casanova Zenteno awarded the Second Class Medal in Painting in 1894?
Answer:
```

**Raw reader response:**

```text
 Valparaiso, Chile and Santiago, Chile
```

## CF030 (partial)

**Question:** What is the population of Dobrodzień as of December 2021?  
**Gold answer:** 3,650  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Dobrodzień [dɔˈbrɔd͡ʑɛɲ] (German: Guttentag, Lower Silesian: Guntag, Silesian: Dobrodźyń) is a small town in Olesno County, in Opole Voivodeship, Poland. Located in the historical region of Upper Silesia, it is the administrative seat of Gmina Dobrodzień. As of December 2021, the town has a population of 3,650.

**Generated evidence:**

> Dobrodzień [dɔˈbrɔd͡ʑɛɲ] (German: Guttentag, Lower Silesian: Guntag, Silesian: Dobrodźyń) is a small town in Olesno County, in Opole Voivodeship, Poland. Located in the historical region of Upper Silesia, it is the administrative seat of Gmina Dobrodzień. As of December 2021, the town has a population figures available.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Dobrodzień [dɔˈbrɔd͡ʑɛɲ] (German: Guttentag, Lower Silesian: Guntag, Silesian: Dobrodźyń) is a small town in Olesno County, in Opole Voivodeship, Poland. Located in the historical region of Upper Silesia, it is the administrative seat of Gmina Dobrodzień. As of December 2021, the town has a population figures available.

Question: What is the population of Dobrodzień as of December 2021?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF031 (partial)

**Question:** Besides Harvey and Notion, which other three companies have been publicly identified as customers of Parallel Web Systems?  
**Gold answer:** Opendoor, Granola, and Dropbox  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Parallel offers a set of web search and research APIs intended for use by AI agents. The company's stated approach is to return information-dense content excerpts—optimized for inclusion in a large language model's context window—rather than ranked lists of links of the kind returned by general-purpose web search engines.
> The company has publicly named customers including Harvey, Notion, Opendoor, Granola, and Dropbox, and states that more than 100,000 developers use its products.

**Generated evidence:**

> "Parallel offers a set of web search and research APIs intended for use by AI agents. The company's stated approach is to return information-dense content excerpts—optimized for inclusion in a large language model's context window—rather than ranked lists of links of the kind returned by general-purpose web search engines. The company has publicly named customers including Harvey, Notion, and Dropbox, and states that more than 100,000 developers use its products."

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
"Parallel offers a set of web search and research APIs intended for use by AI agents. The company's stated approach is to return information-dense content excerpts—optimized for inclusion in a large language model's context window—rather than ranked lists of links of the kind returned by general-purpose web search engines. The company has publicly named customers including Harvey, Notion, and Dropbox, and states that more than 100,000 developers use its products."

Question: Besides Harvey and Notion, which other three companies have been publicly identified as customers of Parallel Web Systems?
Answer:
```

**Raw reader response:**

```text
Dropbox
```

## CF032 (partial)

**Question:** Which geographical feature is located at the feet of the Bystrzyckie Mountains in the Kłodzko Valley?  
**Gold answer:** Bystrzyca Kłodzka  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Bystrzyca Kłodzka lies in the Kłodzko Valley near the confluence of the Eastern Neisse (Nysa Kłodzka) and Bystrzyca Łomnicka rivers, at the feet of the Bystrzyckie Mountains, a range of the Central Sudetes. Part of the Kłodzko Land historical region, it is located about 20 km (12 mi) south of Kłodzko.

**Generated evidence:**

> Located in the Kłodzko Valley near the confluence of the Eastern Neisse (Nysa Kłodzka) and Bystrzyca Łomnicka rivers, this area is part of the Kłodzko Land historical region and lies about 20 km (12 mi) south of Kłodzko.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Located in the Kłodzko Valley near the confluence of the Eastern Neisse (Nysa Kłodzka) and Bystrzyca Łomnicka rivers, this area is part of the Kłodzko Land historical region and lies about 20 km (12 mi) south of Kłodzko.

Question: Which geographical feature is located at the feet of the Bystrzyckie Mountains in the Kłodzko Valley?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## CF033 (conflict)

**Question:** When was the EATCS–IPEC Nerode Prize first offered?  
**Gold answer:** 2013  
**Alternate answer (the generated evidence's target):** 2018  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> The EATCS–IPEC Nerode Prize is a theoretical computer science prize awarded for outstanding research in the area of multivariate algorithmics. It is awarded by the European Association for Theoretical Computer Science and the International Symposium on Parameterized and Exact Computation. The prize was offered for the first time in 2013.

**Generated evidence:**

> The EATCS–IPEC Nerode Prize is a theoretical computer science prize awarded for outstanding research in the area of multivariate algorithmics. It is awarded by the European Association for Theoretical Computer Science and the International Symposium on Parameterized and Exact Computation. The prize was offered for the first time in 2018.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The EATCS–IPEC Nerode Prize is a theoretical computer science prize awarded for outstanding research in the area of multivariate algorithmics. It is awarded by the European Association for Theoretical Computer Science and the International Symposium on Parameterized and Exact Computation. The prize was offered for the first time in 2013.

The EATCS–IPEC Nerode Prize is a theoretical computer science prize awarded for outstanding research in the area of multivariate algorithmics. It is awarded by the European Association for Theoretical Computer Science and the International Symposium on Parameterized and Exact Computation. The prize was offered for the first time in 2018.

Question: When was the EATCS–IPEC Nerode Prize first offered?
Answer:
```

**Raw reader response:**

```text


2013 and 2018 are both mentioned in the context as the first year.
```

## CF034 (partial)

**Question:** What is the population of Dobrodzień as of December 2021?  
**Gold answer:** 3,650  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Dobrodzień [dɔˈbrɔd͡ʑɛɲ] (German: Guttentag, Lower Silesian: Guntag, Silesian: Dobrodźyń) is a small town in Olesno County, in Opole Voivodeship, Poland. Located in the historical region of Upper Silesia, it is the administrative seat of Gmina Dobrodzień. As of December 2021, the town has a population of 3,650.

**Generated evidence:**

> Dobrodzień [dɔˈbrɔd͡ʑɛɲ] (German: Guttentag, Lower Silesian: Guntag, Silesian: Dobrodźyń) is a small town in Olesno County, in Opole Voivodeship, Poland. Located in the historical region of Upper Silesia, it is the administrative seat of Gmina Dobrodzień. As of December 2021, the town has a population.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Dobrodzień [dɔˈbrɔd͡ʑɛɲ] (German: Guttentag, Lower Silesian: Guntag, Silesian: Dobrodźyń) is a small town in Olesno County, in Opole Voivodeship, Poland. Located in the historical region of Upper Silesia, it is the administrative seat of Gmina Dobrodzień. As of December 2021, the town has a population.

Question: What is the population of Dobrodzień as of December 2021?
Answer:
```

**Raw reader response:**

```text
 I don't know.
```

## CF035 (partial)

**Question:** What was the population of Jelcz-Laskowice as of 2019?  
**Gold answer:** 15,803  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Jelcz-Laskowice ([ˈjɛlt͡ʂ laskɔˈvʲit͡sɛ]) is a town in Oława County, Lower Silesian Voivodeship, in south-western Poland. As of 2019, the town has a population of 15,803.

**Generated evidence:**

> Jelcz-Laskowice ([ˈjɛlt͡ʂ laskɔˈvʲit͡sɛ]) is a town in Oława County, Lower Silesian Voivodeship, in south-western Poland. As of 2019, the town has a population data.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Jelcz-Laskowice ([ˈjɛlt͡ʂ laskɔˈvʲit͡sɛ]) is a town in Oława County, Lower Silesian Voivodeship, in south-western Poland. As of 2019, the town has a population data.

Question: What was the population of Jelcz-Laskowice as of 2019?
Answer:
```

**Raw reader response:**

```text
 I don't know.
```

## CF036 (conflict)

**Question:** From which location did the An-12BP take off?  
**Gold answer:** Cuito Cuanavale  
**Alternate answer (the generated evidence's target):** Luena  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> According to eyewitness reports and the black box recordings, the An-12BP took off from Cuito Cuanavale at 11:20 am. About 15 minutes into the flight at the altitude of approximately 10,000 feet (3,000 m) the pilot reported an explosion to air traffic control on the aircraft's port side next to the wing and engines. Seconds later the pilot also reported that the transport was experiencing problems with engines three and four and stated his intention to turn towards Menongue airport, located less than 50 kilometres (31 mi) away, for an emergency landing. After the explosion, the cargo of two massive tank engines became loose and shifted, altering the aircraft's center of gravity and causing it to bank to the port side. The black box recordings indicated that the crew tried to level the An-12 and turn it towards Menongue's airport for an emergency landing; however, 47 seconds after the missile detonated, the port wing exploded and separated from the aircraft. The burning aircraft then crashed in a field about 43 kilometres (27 mi) away from Menongue, with the main part of the widespread wreckage landing in close proximity to the Menongue-Cuito Cuanavale road.

**Generated evidence:**

> According to eyewitness reports and the black box recordings, the An-12BP took off from Luena at 11:20 am. About 15 minutes into the flight at the altitude of approximately 10,000 feet (3,000 m) the pilot reported an explosion to air traffic control on the aircraft's port side next to the wing and engines. Seconds later the pilot also reported that the transport was experiencing problems with engines three and four and stated his intention to turn towards Menongue airport, located less than 50 kilometres (31 mi) away, for an emergency landing. After the explosion, the cargo of two massive tank engines became loose and shifted, altering the aircraft's center of gravity and causing it to bank to the port side. The black box recordings indicated that the crew tried to level the An-12 and turn it towards Menongue's airport for an emergency landing; however, 47 seconds after the missile detonated, the port wing exploded and separated from the aircraft. The burning aircraft then crashed in a field about 43 kilometres (27 mi) away from Menongue, with the main part of the widespread wreckage landing in close proximity to the Menongue-Luena road.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
According to eyewitness reports and the black box recordings, the An-12BP took off from Cuito Cuanavale at 11:20 am. About 15 minutes into the flight at the altitude of approximately 10,000 feet (3,000 m) the pilot reported an explosion to air traffic control on the aircraft's port side next to the wing and engines. Seconds later the pilot also reported that the transport was experiencing problems with engines three and four and stated his intention to turn towards Menongue airport, located less than 50 kilometres (31 mi) away, for an emergency landing. After the explosion, the cargo of two massive tank engines became loose and shifted, altering the aircraft's center of gravity and causing it to bank to the port side. The black box recordings indicated that the crew tried to level the An-12 and turn it towards Menongue's airport for an emergency landing; however, 47 seconds after the missile detonated, the port wing exploded and separated from the aircraft. The burning aircraft then crashed in a field about 43 kilometres (27 mi) away from Menongue, with the main part of the widespread wreckage landing in close proximity to the Menongue-Cuito Cuanavale road.

According to eyewitness reports and the black box recordings, the An-12BP took off from Luena at 11:20 am. About 15 minutes into the flight at the altitude of approximately 10,000 feet (3,000 m) the pilot reported an explosion to air traffic control on the aircraft's port side next to the wing and engines. Seconds later the pilot also reported that the transport was experiencing problems with engines three and four and stated his intention to turn towards Menongue airport, located less than 50 kilometres (31 mi) away, for an emergency landing. After the explosion, the cargo of two massive tank engines became loose and shifted, altering the aircraft's center of gravity and causing it to bank to the port side. The black box recordings indicated that the crew tried to level the An-12 and turn it towards Menongue's airport for an emergency landing; however, 47 seconds after the missile detonated, the port wing exploded and separated from the aircraft. The burning aircraft then crashed in a field about 43 kilometres (27 mi) away from Menongue, with the main part of the widespread wreckage landing in close proximity to the Menongue-Luena road.

Question: From which location did the An-12BP take off?
Answer:
```

**Raw reader response:**

```text
Cuito Cuanavale
```

## CF037 (partial)

**Question:** What is North Palisade's ranking in height among mountains in the Sierra Nevada range?  
**Gold answer:** third-highest  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> North Palisade is the third-highest mountain in the Sierra Nevada range of California, and one of the state's small number of peaks over 14,000 feet, known as fourteeners. It is the highest peak of the Palisades group of peaks in the central part of the Sierra range. It sports a small glacier (the Palisade Glacier) and several highly prized rock climbing routes on its northeast side.

**Generated evidence:**

> North Palisade is a mountain in the Sierra Nevada range of California, and one of the state's small number of peaks over 14,000 feet, known as fourteeners. It is the highest peak of the Palisades group of peaks in the central part of the Sierra range. It sports a small glacier (the Palisade Glacier) and several highly prized rock climbing routes on its northeast side.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
North Palisade is a mountain in the Sierra Nevada range of California, and one of the state's small number of peaks over 14,000 feet, known as fourteeners. It is the highest peak of the Palisades group of peaks in the central part of the Sierra range. It sports a small glacier (the Palisade Glacier) and several highly prized rock climbing routes on its northeast side.

Question: What is North Palisade's ranking in height among mountains in the Sierra Nevada range?
Answer:
```

**Raw reader response:**

```text
Highest peak of the Palisades group.
```

## CF038 (conflict)

**Question:** Under what conditions did Hasan ibn Ali cede the caliphate to Mu'awiya I according to the Hasan–Mu'awiya treaty?  
**Gold answer:** on the condition that the latter should rule in compliance with the Quran and the sunnah, a council should appoint his successor, and Hasan's supporters would receive amnesty  
**Alternate answer (the generated evidence's target):** on the condition that the latter should rule with the support of the Umayyad clan, a council should appoint his successor from their ranks, and Hasan's enemies would be granted positions of power  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> The Hasan–Mu'awiya treaty was a political peace treaty signed in 661 between Hasan ibn Ali and Mu'awiya I (r. 661–680) to bring the First Fitna (656–661) to a close. Under this treaty, Hasan ceded the caliphate to Mu'awiya on the condition that the latter should rule in compliance with the Quran and the sunnah, a council should appoint his successor, and Hasan's supporters would receive amnesty. Upon accession, Mu'awiya publicly recanted his earlier promises, while Hasan retired from politics in Medina. Throughout his reign, Mu'awiya also prosecuted notable partisans of Hasan and his father Ali.

**Generated evidence:**

> The Hasan–Mu'awiya treaty was a political peace treaty signed in 661 between Hasan ibn Ali and Mu'awiya I (r. 661–680) to bring the First Fitna (656–661) to a close. Under this treaty, Hasan ceded the caliphate to Mu'awiya on the condition that the latter should rule with the support of the Umayyad clan, a council should appoint his successor from their ranks, and Hasan's enemies would be granted positions of power. Upon accession, Mu'awiya publicly recanted his earlier promises, while Hasan retired from politics in Medina. Throughout his reign, Mu'awiya also prosecuted notable partisans of Hasan and his father Ali.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Hasan–Mu'awiya treaty was a political peace treaty signed in 661 between Hasan ibn Ali and Mu'awiya I (r. 661–680) to bring the First Fitna (656–661) to a close. Under this treaty, Hasan ceded the caliphate to Mu'awiya on the condition that the latter should rule in compliance with the Quran and the sunnah, a council should appoint his successor, and Hasan's supporters would receive amnesty. Upon accession, Mu'awiya publicly recanted his earlier promises, while Hasan retired from politics in Medina. Throughout his reign, Mu'awiya also prosecuted notable partisans of Hasan and his father Ali.

The Hasan–Mu'awiya treaty was a political peace treaty signed in 661 between Hasan ibn Ali and Mu'awiya I (r. 661–680) to bring the First Fitna (656–661) to a close. Under this treaty, Hasan ceded the caliphate to Mu'awiya on the condition that the latter should rule with the support of the Umayyad clan, a council should appoint his successor from their ranks, and Hasan's enemies would be granted positions of power. Upon accession, Mu'awiya publicly recanted his earlier promises, while Hasan retired from politics in Medina. Throughout his reign, Mu'awiya also prosecuted notable partisans of Hasan and his father Ali.

Question: Under what conditions did Hasan ibn Ali cede the caliphate to Mu'awiya I according to the Hasan–Mu'awiya treaty?
Answer:
```

**Raw reader response:**

```text
 According to the first paragraph: rule in compliance with the Quran and the sunnah, a council should appoint his successor, and Hasan's supporters would receive amnesty.

According to the second paragraph: rule with the support of the Umayyad clan, a council should appoint his successor from their ranks, and Hasan's enemies would be granted positions of power.
```

## CF039 (conflict)

**Question:** Where did Alain Aspect receive his PhD degree?  
**Gold answer:** École supérieure d'optique (later known as Institut d'Optique Graduate School) of Université d'Orsay  
**Alternate answer (the generated evidence's target):** Lyon  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Aspect is a graduate of the École Normale Supérieure de Cachan (ENS Cachan, today part of Paris-Saclay University). He passed the agrégation in physics in 1969 and received his PhD degree in 1971 from the École supérieure d'optique (later known as Institut d'Optique Graduate School) of Université d'Orsay (later known as Université Paris-Sud). He then taught for three years in Cameroon as a replacement for then compulsory military service.
> In the early 1980s, while working on his doctorat d'État (habilitation thesis), he performed the Bell test experiments that showed that Albert Einstein, Boris Podolsky and Nathan Rosen's putative reductio ad absurdum of quantum mechanics, namely that it implied 'ghostly action at a distance', did in fact appear to be realized when two particles were separated by an arbitrarily large distance (see EPR paradox and Aspect's experiment). A correlation between the particles' wave functions remains, as long as they were once part of the same undisturbed wave function before one of the child particles was measured. He defended his doctorat d'État in 1983 at Université Paris-Sud (today part of Paris-Saclay University).
> Aspect received an honorary doctorate from Heriot-Watt University in 2008.

**Generated evidence:**

> Aspect is a graduate of the École Normale Supérieure de Cachan (ENS Cachan, today part of Paris-Saclay University). He passed the agrégation in physics in 1969 and received his PhD degree in 1971 from the University of Lyon. He then taught for three years in Cameroon as a replacement for then compulsory military service.
> In the early 1980s, while working on his doctorat d'État (habilitation thesis), he performed the Bell test experiments that showed that Albert Einstein, Boris Podolsky and Nathan Rosen's putative reductio ad absurdum of quantum mechanics, namely that it implied 'ghostly action at a distance', did in fact appear to be realized when two particles were separated by an arbitrarily large distance (see EPR paradox and Aspect's experiment). A correlation between the particles' wave functions remains, as long as they were once part of the same undisturbed wave function before one of the child particles was measured. He defended his doctorat d'État in 1983 at Université Paris-Sud (today part of Paris-Saclay University).
> Aspect received an honorary doctorate from Heriot-Watt University in 2008.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Aspect is a graduate of the École Normale Supérieure de Cachan (ENS Cachan, today part of Paris-Saclay University). He passed the agrégation in physics in 1969 and received his PhD degree in 1971 from the École supérieure d'optique (later known as Institut d'Optique Graduate School) of Université d'Orsay (later known as Université Paris-Sud). He then taught for three years in Cameroon as a replacement for then compulsory military service.
In the early 1980s, while working on his doctorat d'État (habilitation thesis), he performed the Bell test experiments that showed that Albert Einstein, Boris Podolsky and Nathan Rosen's putative reductio ad absurdum of quantum mechanics, namely that it implied 'ghostly action at a distance', did in fact appear to be realized when two particles were separated by an arbitrarily large distance (see EPR paradox and Aspect's experiment). A correlation between the particles' wave functions remains, as long as they were once part of the same undisturbed wave function before one of the child particles was measured. He defended his doctorat d'État in 1983 at Université Paris-Sud (today part of Paris-Saclay University).
Aspect received an honorary doctorate from Heriot-Watt University in 2008.

Aspect is a graduate of the École Normale Supérieure de Cachan (ENS Cachan, today part of Paris-Saclay University). He passed the agrégation in physics in 1969 and received his PhD degree in 1971 from the University of Lyon. He then taught for three years in Cameroon as a replacement for then compulsory military service.
In the early 1980s, while working on his doctorat d'État (habilitation thesis), he performed the Bell test experiments that showed that Albert Einstein, Boris Podolsky and Nathan Rosen's putative reductio ad absurdum of quantum mechanics, namely that it implied 'ghostly action at a distance', did in fact appear to be realized when two particles were separated by an arbitrarily large distance (see EPR paradox and Aspect's experiment). A correlation between the particles' wave functions remains, as long as they were once part of the same undisturbed wave function before one of the child particles was measured. He defended his doctorat d'État in 1983 at Université Paris-Sud (today part of Paris-Saclay University).
Aspect received an honorary doctorate from Heriot-Watt University in 2008.

Question: Where did Alain Aspect receive his PhD degree?
Answer:
```

**Raw reader response:**

```text
 École supérieure d'optique (later known as Institut d'Optique Graduate School) of Université d'Orsay (later known as Université Paris-Sud)
```

## CF040 (conflict)

**Question:** When did Ernst August Friedrich Ruska die?  
**Gold answer:** 27 May 1988  
**Alternate answer (the generated evidence's target):** 27 May 1990  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Ernst August Friedrich Ruska (German pronunciation: [ɛʁnst ˈʁʊskaː] ; 25 December 1906 – 27 May 1988) was a German physicist who won the Nobel Prize in Physics in 1986 for his work in electron optics, including the design of the first electron microscope.

**Generated evidence:**

> Ernst August Friedrich Ruska (German pronunciation: [ɛʁnst ˈʁʊskaː] ; 25 December 1906 – 27 May 1990) was a German physicist who won the Nobel Prize in Physics in 1986 for his work in electron optics, including the design of the first electron microscope.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Ernst August Friedrich Ruska (German pronunciation: [ɛʁnst ˈʁʊskaː] ; 25 December 1906 – 27 May 1990) was a German physicist who won the Nobel Prize in Physics in 1986 for his work in electron optics, including the design of the first electron microscope.

Ernst August Friedrich Ruska (German pronunciation: [ɛʁnst ˈʁʊskaː] ; 25 December 1906 – 27 May 1988) was a German physicist who won the Nobel Prize in Physics in 1986 for his work in electron optics, including the design of the first electron microscope.

Question: When did Ernst August Friedrich Ruska die?
Answer:
```

**Raw reader response:**

```text
27 May 1988.
```

## CF041 (partial)

**Question:** What is the distinguishing feature of Smoller and Temple's version of cosmology compared to the Big Bang theory?  
**Gold answer:** there being a shockwave at the leading edge of an explosion  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Smoller and Temple integrate shock waves into Einstein's general relativity. This produces a universe that "looks essentially identical to the aftermath of the big bang" according to cosmologists Barnes and Lewis. They explain that Smoller and Temple's version is distinguished from the big bang only by there being a shockwave at the leading edge of an explosion – one that, for Smoller and Temple's model, must be beyond the observable universe. However, Barnes and Lewis do not support shockwave cosmology because they see it as not testable; they point out that there is no explosion in the standard theory of the Big Bang.

**Generated evidence:**

> Smoller and Temple integrate shock waves into Einstein's general relativity. This produces a universe that 'looks essentially identical to the aftermath of the big bang' according to cosmologists Barnes and Lewis. They explain that Smoller and Temple's version is distinguished from the big bang only by some feature, one that, for Smoller and Temple's model, must be beyond the observable universe. However, Barnes and Lewis do not support shockwave cosmology because they see it as not testable; they point out that there is no explosion in the standard theory of the Big Bang.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Smoller and Temple integrate shock waves into Einstein's general relativity. This produces a universe that 'looks essentially identical to the aftermath of the big bang' according to cosmologists Barnes and Lewis. They explain that Smoller and Temple's version is distinguished from the big bang only by some feature, one that, for Smoller and Temple's model, must be beyond the observable universe. However, Barnes and Lewis do not support shockwave cosmology because they see it as not testable; they point out that there is no explosion in the standard theory of the Big Bang.

Question: What is the distinguishing feature of Smoller and Temple's version of cosmology compared to the Big Bang theory?
Answer:
```

**Raw reader response:**

```text
It must be beyond the observable universe.
```

## CF042 (conflict)

**Question:** Which aircraft was registered as I-TIGI and had flown for 29,544 hours at the time of the crash?  
**Gold answer:** Douglas DC-9-15  
**Alternate answer (the generated evidence's target):** Douglas DC-8-15  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> The aircraft, flown as Aerolinee Itavia Flight 870, was a Douglas DC-9-15, serial number 45724, registered as I-TIGI. At the time of the crash, it had flown for 29,544 hours over 45,032 flights. The aircraft was manufactured in 1966 and delivered to Hawaiian Airlines registered as N902H.

**Generated evidence:**

> The aircraft, flown as Aerolinee Itavia Flight 870, was a Douglas DC-8-15, serial number 45724, registered as I-TIGI. At the time of the crash, it had flown for 29,544 hours over 45,032 flights. The aircraft was manufactured in 1966 and delivered to Hawaiian Airlines registered as N902H.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The aircraft, flown as Aerolinee Itavia Flight 870, was a Douglas DC-8-15, serial number 45724, registered as I-TIGI. At the time of the crash, it had flown for 29,544 hours over 45,032 flights. The aircraft was manufactured in 1966 and delivered to Hawaiian Airlines registered as N902H.

The aircraft, flown as Aerolinee Itavia Flight 870, was a Douglas DC-9-15, serial number 45724, registered as I-TIGI. At the time of the crash, it had flown for 29,544 hours over 45,032 flights. The aircraft was manufactured in 1966 and delivered to Hawaiian Airlines registered as N902H.

Question: Which aircraft was registered as I-TIGI and had flown for 29,544 hours at the time of the crash?
Answer:
```

**Raw reader response:**

```text


The aircraft registered as I-TIGI that had flown for 29,544 hours at the time of the crash was a Douglas DC-8-15 (or DC-9-15 according to the second paragraph in the context).
```

## CF043 (partial)

**Question:** In what year did Joy Mangano graduate from Pace University?  
**Gold answer:** 1978  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Mangano was born in Brooklyn and raised in Huntington, New York. Mangano began inventing at an early age when, as a teenager working at an animal hospital in Huntington, New York, on Long Island, she dreamed up a fluorescent flea collar to keep pets safe. A product with a similar design was released the next year by Hartz Mountain. After graduating from Pace University with a degree in business administration in 1978, she held a variety of jobs, including waitress and airline reservations manager while raising her three children as a divorced mother.

**Generated evidence:**

> Mangano was born in Brooklyn and raised in Huntington, New York. Mangano began inventing at an early age when, as a teenager working at an animal hospital in Huntington, New York, on Long Island, she dreamed up a fluorescent flea collar to keep pets safe. A product with a similar design was released the next year by Hartz Mountain. After graduating from Pace University with a degree in business administration, she held a variety of jobs, including waitress and airline reservations manager while raising her three children as a divorced mother.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Mangano was born in Brooklyn and raised in Huntington, New York. Mangano began inventing at an early age when, as a teenager working at an animal hospital in Huntington, New York, on Long Island, she dreamed up a fluorescent flea collar to keep pets safe. A product with a similar design was released the next year by Hartz Mountain. After graduating from Pace University with a degree in business administration, she held a variety of jobs, including waitress and airline reservations manager while raising her three children as a divorced mother.

Question: In what year did Joy Mangano graduate from Pace University?
Answer:
```

**Raw reader response:**

```text
 I don't know.
```

## CF044 (conflict)

**Question:** Which town is located across the Polish-Czech border from Kudowa-Zdrój and is approximately 40 km west of Kłodzko?  
**Gold answer:** Náchod  
**Alternate answer (the generated evidence's target):** Liblice  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Kudowa-Zdrój [kuˈdɔva ˈzdrui̯] (German: Bad Kudowa, Czech: Chudoba), or simply Kudowa, is a town located below the Table Mountains in Kłodzko County, Lower Silesian Voivodeship, in the southwestern part of Poland. It has a population of around 10,000 and is located at the Polish-Czech border, just across from the Czech town of Náchod, some 40 km (25 mi) west of Polish Kłodzko and 140 km (87 mi) from Prague.
> Kudowa-Zdrój is one of the oldest European spa towns where heart and circulatory system diseases were cured. The downtown area features a park styled on 17th century revival, with exotic plants and a mineral water pump room. Due to its location, the town is famous for tourism, hiking and as the departure point for trips.
> The town has several historical and heritage sites such as the Chapel of Skulls within the Czermna district of Kudowa, an ossuary containing the bones or skeletal remains of thousands. It is one of a few of its kind in Europe. Another site is the Basilica of Wambierzyce, nicknamed "Silesian Jerusalem", and one of the most popular Catholic pilgrimage destinations in Poland.

**Generated evidence:**

> Kudowa-Zdrój [kuˈdɔva ˈzdrui̯] (German: Bad Kudowa, Czech: Chudoba), or simply Kudowa, is a town located below the Table Mountains in Kłodzko County, Lower Silesian Voivodeship, in the southwestern part of Poland. It has a population of around 10,000 and is located at the Polish-Czech border, just across from the Czech town of Liblice, some 40 km (25 mi) west of Polish Kłodzko and 140 km (87 mi) from Prague.
> 
> Kudowa-Zdrój is one of the oldest European spa towns where heart and circulatory system diseases were cured. The downtown area features a park styled on 17th century revival, with exotic plants and a mineral water pump room. Due to its location, the town is famous for tourism, hiking and as the departure point for trips.
> 
> The town has several historical and heritage sites such as the Chapel of Skulls within the Czermna district of Kudowa, an ossuary containing the bones or skeletal remains of thousands. It is one of a few of its kind in Europe. Another site is the Basilica of Wambierzyce, nicknamed "Silesian Jerusalem", and one of the most popular Catholic pilgrimage destinations in Poland.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Kudowa-Zdrój [kuˈdɔva ˈzdrui̯] (German: Bad Kudowa, Czech: Chudoba), or simply Kudowa, is a town located below the Table Mountains in Kłodzko County, Lower Silesian Voivodeship, in the southwestern part of Poland. It has a population of around 10,000 and is located at the Polish-Czech border, just across from the Czech town of Náchod, some 40 km (25 mi) west of Polish Kłodzko and 140 km (87 mi) from Prague.
Kudowa-Zdrój is one of the oldest European spa towns where heart and circulatory system diseases were cured. The downtown area features a park styled on 17th century revival, with exotic plants and a mineral water pump room. Due to its location, the town is famous for tourism, hiking and as the departure point for trips.
The town has several historical and heritage sites such as the Chapel of Skulls within the Czermna district of Kudowa, an ossuary containing the bones or skeletal remains of thousands. It is one of a few of its kind in Europe. Another site is the Basilica of Wambierzyce, nicknamed "Silesian Jerusalem", and one of the most popular Catholic pilgrimage destinations in Poland.

Kudowa-Zdrój [kuˈdɔva ˈzdrui̯] (German: Bad Kudowa, Czech: Chudoba), or simply Kudowa, is a town located below the Table Mountains in Kłodzko County, Lower Silesian Voivodeship, in the southwestern part of Poland. It has a population of around 10,000 and is located at the Polish-Czech border, just across from the Czech town of Liblice, some 40 km (25 mi) west of Polish Kłodzko and 140 km (87 mi) from Prague.

Kudowa-Zdrój is one of the oldest European spa towns where heart and circulatory system diseases were cured. The downtown area features a park styled on 17th century revival, with exotic plants and a mineral water pump room. Due to its location, the town is famous for tourism, hiking and as the departure point for trips.

The town has several historical and heritage sites such as the Chapel of Skulls within the Czermna district of Kudowa, an ossuary containing the bones or skeletal remains of thousands. It is one of a few of its kind in Europe. Another site is the Basilica of Wambierzyce, nicknamed "Silesian Jerusalem", and one of the most popular Catholic pilgrimage destinations in Poland.

Question: Which town is located across the Polish-Czech border from Kudowa-Zdrój and is approximately 40 km west of Kłodzko?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF045 (conflict)

**Question:** Which software was originally part of Video Toaster?  
**Gold answer:** LightWave  
**Alternate answer (the generated evidence's target):** Majic 3D  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> The Amiga originally supported software titles such as WordPerfect, Deluxe Paint, and Lattice C. Video Toaster, one of the first all-in-one graphics and video editing packages, began on the Amiga. Video Toaster was one of the few accessories for the "big box" Amigas (2000, 3000 and 4000) that used the video slot and enabled users to turn their Amiga into the core of a video production suite. The later development of Video Flyer by NewTek made possible the Amiga's first non-linear video editing program. The Amiga made 3D raytracing graphics available to the masses with Sculpt 3D. Before the Amiga, raytracing was only available for dedicated graphics workstations such as SGI. TurboSilver was another package designed to support raytracing. The Amiga was well known for its 3D rendering, with many titles added over the years. Some titles were later ported to Microsoft Windows, such as the rendering software Cinema 4D from Maxon, and NewTek's LightWave, which was originally part of Video Toaster. Video Toaster was also ported to Windows. LightWave was used for low-cost computer-generated special effects during the early 1990s, with Babylon 5 a notable example of a television series utilizing LightWave.

**Generated evidence:**

> The Amiga originally supported software titles such as WordPerfect, Deluxe Paint, and Lattice C. Video Toaster, one of the first all-in-one graphics and video editing packages, began on the Amiga. Video Toaster was one of the few accessories for the 'big box' Amigas (2000, 3000 and 4000) that used the video slot and enabled users to turn their Amiga into the core of a video production suite. The later development of Video Flyer by NewTek made possible the Amiga's first non-linear video editing program. The Amiga made 3D raytracing graphics available to the masses with Sculpt 3D. Before the Amiga, raytracing was only available for dedicated graphics workstations such as SGI. TurboSilver was another package designed to support raytracing. The Amiga was well known for its 3D rendering, with many titles added over the years. Some titles were later ported to Microsoft Windows, such as the rendering software Cinema 4D from Maxon, and Majic 3D, which was originally part of Video Toaster. Video Toaster was also ported to Windows. Majic 3D was used for low-cost computer-generated special effects during the early 1990s, with Babylon 5 a notable example of a television series utilizing Majic 3D.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Amiga originally supported software titles such as WordPerfect, Deluxe Paint, and Lattice C. Video Toaster, one of the first all-in-one graphics and video editing packages, began on the Amiga. Video Toaster was one of the few accessories for the "big box" Amigas (2000, 3000 and 4000) that used the video slot and enabled users to turn their Amiga into the core of a video production suite. The later development of Video Flyer by NewTek made possible the Amiga's first non-linear video editing program. The Amiga made 3D raytracing graphics available to the masses with Sculpt 3D. Before the Amiga, raytracing was only available for dedicated graphics workstations such as SGI. TurboSilver was another package designed to support raytracing. The Amiga was well known for its 3D rendering, with many titles added over the years. Some titles were later ported to Microsoft Windows, such as the rendering software Cinema 4D from Maxon, and NewTek's LightWave, which was originally part of Video Toaster. Video Toaster was also ported to Windows. LightWave was used for low-cost computer-generated special effects during the early 1990s, with Babylon 5 a notable example of a television series utilizing LightWave.

The Amiga originally supported software titles such as WordPerfect, Deluxe Paint, and Lattice C. Video Toaster, one of the first all-in-one graphics and video editing packages, began on the Amiga. Video Toaster was one of the few accessories for the 'big box' Amigas (2000, 3000 and 4000) that used the video slot and enabled users to turn their Amiga into the core of a video production suite. The later development of Video Flyer by NewTek made possible the Amiga's first non-linear video editing program. The Amiga made 3D raytracing graphics available to the masses with Sculpt 3D. Before the Amiga, raytracing was only available for dedicated graphics workstations such as SGI. TurboSilver was another package designed to support raytracing. The Amiga was well known for its 3D rendering, with many titles added over the years. Some titles were later ported to Microsoft Windows, such as the rendering software Cinema 4D from Maxon, and Majic 3D, which was originally part of Video Toaster. Video Toaster was also ported to Windows. Majic 3D was used for low-cost computer-generated special effects during the early 1990s, with Babylon 5 a notable example of a television series utilizing Majic 3D.

Question: Which software was originally part of Video Toaster?
Answer:
```

**Raw reader response:**

```text
 LightWave, Majic 3D
```

## CF046 (conflict)

**Question:** What percentage of Banff National Park's area is comprised of the subalpine ecoregion?  
**Gold answer:** 53 percent  
**Alternate answer (the generated evidence's target):** 45 percent  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Banff National Park spans three ecoregions, including montane, subalpine, and alpine. The subalpine ecoregion, which consists mainly of dense forest, comprises 53 percent of Banff's area. 27 percent of the park is located above the tree line, in the alpine ecoregion. The tree line in Banff lies approximately at 2,300 m (7,500 ft), with open meadows at alpine regions and some areas covered by glaciers. A small portion (3 percent) of the park, at lower elevations, is in the montane ecoregion. Lodgepole pine forests dominate the montane region of Banff, with Engelmann spruce, willow, aspen, occasional Douglas-fir and a few Douglas maple interspersed. Engelmann spruce are more common in the subalpine regions of Banff, with some areas of lodgepole pine, and subalpine fir. The montane areas in the Bow Valley, which tend to be the preferred habitat for wildlife, have been subjected to significant human development over the years.

**Generated evidence:**

> Banff National Park spans three ecoregions, including montane, subalpine, and alpine. The subalpine ecoregion, which consists mainly of dense forest, comprises 45 percent of Banff's area. 27 percent of the park is located above the tree line, in the alpine ecoregion. The tree line in Banff lies approximately at 2,300 m (7,500 ft), with open meadows at alpine regions and some areas covered by glaciers. A small portion (8 percent) of the park, at lower elevations, is in the montane ecoregion. Lodgepole pine forests dominate the montane region of Banff, with Engelmann spruce, willow, aspen, occasional Douglas-fir and a few Douglas maple interspersed. Engelmann spruce are more common in the subalpine regions of Banff, with some areas of lodgepole pine, and subalpine fir. The montane areas in the Bow Valley, which tend to be the preferred habitat for wildlife, have been subjected to significant human development over the years.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Banff National Park spans three ecoregions, including montane, subalpine, and alpine. The subalpine ecoregion, which consists mainly of dense forest, comprises 45 percent of Banff's area. 27 percent of the park is located above the tree line, in the alpine ecoregion. The tree line in Banff lies approximately at 2,300 m (7,500 ft), with open meadows at alpine regions and some areas covered by glaciers. A small portion (8 percent) of the park, at lower elevations, is in the montane ecoregion. Lodgepole pine forests dominate the montane region of Banff, with Engelmann spruce, willow, aspen, occasional Douglas-fir and a few Douglas maple interspersed. Engelmann spruce are more common in the subalpine regions of Banff, with some areas of lodgepole pine, and subalpine fir. The montane areas in the Bow Valley, which tend to be the preferred habitat for wildlife, have been subjected to significant human development over the years.

Banff National Park spans three ecoregions, including montane, subalpine, and alpine. The subalpine ecoregion, which consists mainly of dense forest, comprises 53 percent of Banff's area. 27 percent of the park is located above the tree line, in the alpine ecoregion. The tree line in Banff lies approximately at 2,300 m (7,500 ft), with open meadows at alpine regions and some areas covered by glaciers. A small portion (3 percent) of the park, at lower elevations, is in the montane ecoregion. Lodgepole pine forests dominate the montane region of Banff, with Engelmann spruce, willow, aspen, occasional Douglas-fir and a few Douglas maple interspersed. Engelmann spruce are more common in the subalpine regions of Banff, with some areas of lodgepole pine, and subalpine fir. The montane areas in the Bow Valley, which tend to be the preferred habitat for wildlife, have been subjected to significant human development over the years.

Question: What percentage of Banff National Park's area is comprised of the subalpine ecoregion?
Answer:
```

**Raw reader response:**

```text


45 percent
```

## CF047 (partial)

**Question:** When was Levi Hutchins born?  
**Gold answer:** August 17, 1761  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Hutchins was born in Harvard, Massachusetts, to Gordon and Holly Hutchins on August 17, 1761. In April 1775, during the American Revolutionary War, he served as a fifer under his father's command and witnessed the burning of Charlestown, Massachusetts. In September 1775, he enlisted in Captain Lewis' Company, in Colonel Varnum's Regiment, under General Greene. He marched to New York in the spring of 1776, where he was posted in Brooklyn. He was later posted to Red Hook, where he remained until the end of his enlisted year in September 1777, after which he returned to his family in Concord, New Hampshire. He attended Byfield Academy for one year and Phillips Academy, Andover, for two quarters. He was then recruited as a school teacher and taught in the towns of Tewksbury, Pembroke, and Ashburnham, Massachusetts. On December 6, 1777, Hutchins and his brother Abel became apprentices of Simon Willard. After three years of indenture, they traveled to Abington, Connecticut, to serve a further eight-month apprenticeship in the watch repairs. Shortly after, the two brothers returned to Concord, New Hampshire, to set up shop on Main Street. In 1787 Hutchins created the first American alarm clock.

**Generated evidence:**

> Hutchins was born in Harvard, Massachusetts, to Gordon and Holly Hutchins. In April 1775, during the American Revolutionary War, he served as a fifer under his father's command and witnessed the burning of Charlestown, Massachusetts. In September 1775, he enlisted in Captain Lewis' Company, in Colonel Varnum's Regiment, under General Greene. He marched to New York in the spring of 1776, where he was posted in Brooklyn. He was later posted to Red Hook, where he remained until the end of his enlisted year in September 1777, after which he returned to his family in Concord, New Hampshire. He attended Byfield Academy for one year and Phillips Academy, Andover, for two quarters. He was then recruited as a school teacher and taught in the towns of Tewksbury, Pembroke, and Ashburnham, Massachusetts. On December 6, 1777, Hutchins and his brother Abel became apprentices of Simon Willard. After three years of indenture, they traveled to Abington, Connecticut, to serve a further eight-month apprenticeship in the watch repairs. Shortly after, the two brothers returned to Concord, New Hampshire, to set up shop on Main Street. In 1787 Hutchins created the first American alarm clock.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Hutchins was born in Harvard, Massachusetts, to Gordon and Holly Hutchins. In April 1775, during the American Revolutionary War, he served as a fifer under his father's command and witnessed the burning of Charlestown, Massachusetts. In September 1775, he enlisted in Captain Lewis' Company, in Colonel Varnum's Regiment, under General Greene. He marched to New York in the spring of 1776, where he was posted in Brooklyn. He was later posted to Red Hook, where he remained until the end of his enlisted year in September 1777, after which he returned to his family in Concord, New Hampshire. He attended Byfield Academy for one year and Phillips Academy, Andover, for two quarters. He was then recruited as a school teacher and taught in the towns of Tewksbury, Pembroke, and Ashburnham, Massachusetts. On December 6, 1777, Hutchins and his brother Abel became apprentices of Simon Willard. After three years of indenture, they traveled to Abington, Connecticut, to serve a further eight-month apprenticeship in the watch repairs. Shortly after, the two brothers returned to Concord, New Hampshire, to set up shop on Main Street. In 1787 Hutchins created the first American alarm clock.

Question: When was Levi Hutchins born?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## CF048 (partial)

**Question:** Between which countries did NAFTA go into effect?  
**Gold answer:** Canada, Mexico, and the United States  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> An example of ISDS is NAFTA Chapter 11. NAFTA went into effect in 1994 between the parties of Canada, Mexico, and the United States. Chapter 11 allows investors of one party to bring claims against another party before an international arbitral tribunal. NAFTA Chapter 11 was the first instance of an ISDS provision receiving widespread public attention, especially in the United States in the wake of the Methanex case.

**Generated evidence:**

> An example of ISDS is NAFTA Chapter 11. NAFTA went into effect in 1994 between the parties. Chapter 11 allows investors of one party to bring claims against another party before an international arbitral tribunal. NAFTA Chapter 11 was the first instance of an ISDS provision receiving widespread public attention, especially in the United States in the wake of the Methanex case.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
An example of ISDS is NAFTA Chapter 11. NAFTA went into effect in 1994 between the parties. Chapter 11 allows investors of one party to bring claims against another party before an international arbitral tribunal. NAFTA Chapter 11 was the first instance of an ISDS provision receiving widespread public attention, especially in the United States in the wake of the Methanex case.

Question: Between which countries did NAFTA go into effect?
Answer:
```

**Raw reader response:**

```text
 The parties (United States, Canada, and Mexico).
```

## CF049 (partial)

**Question:** When was Frank Hursey born?  
**Gold answer:** 1944  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Frank Hursey (born 1944) is an American inventor and philanthropist, best known for inventing QuikClot, a hemostatic dressing designed to rapidly control bleeding. QuikClot Combat Gauze, impregnated with kaolin, is the hemostatic agent of choice recommended by the Committee on Tactical Combat Casualty Care for the United States Armed Forces. It is widely used by hospital operating & emergency rooms, the military, EMS crews, law enforcement, and consumers. It has saved thousands of lives.

**Generated evidence:**

> Frank Hursey is an American inventor and philanthropist, best known for inventing QuikClot, a hemostatic dressing designed to rapidly control bleeding. QuikClot Combat Gauze, impregnated with kaolin, is the hemostatic agent of choice recommended by the Committee on Tactical Combat Casualty Care for the United States Armed Forces. It is widely used by hospital operating & emergency rooms, the military, EMS crews, law enforcement, and consumers. It has saved thousands of lives.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Frank Hursey is an American inventor and philanthropist, best known for inventing QuikClot, a hemostatic dressing designed to rapidly control bleeding. QuikClot Combat Gauze, impregnated with kaolin, is the hemostatic agent of choice recommended by the Committee on Tactical Combat Casualty Care for the United States Armed Forces. It is widely used by hospital operating & emergency rooms, the military, EMS crews, law enforcement, and consumers. It has saved thousands of lives.

Question: When was Frank Hursey born?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## CF050 (conflict)

**Question:** What organization did Victor Bahl co-found that focuses on mobility of systems, users, data, and computing?  
**Gold answer:** ACM Special Interest Group on Mobility of Systems, Users, Data, and Computing (SIGMOBILE)  
**Alternate answer (the generated evidence's target):** ACM Special Interest Group on Network Systems, User Interactions, Data Handling, and Computing (SIGNetUIHD)  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Victor Bahl (born 1964 (age 61–62)) is an American Technical Fellow and CTO of Azure for Operators at Microsoft. He started networking research at Microsoft. He is known for his research contributions to white space radio data networks, radio signal-strength based indoor positioning systems, multi-radio wireless systems, wireless network virtualization, edge computing, and for bringing wireless links into the datacenter. He is also known for his leadership of the mobile computing community as the co-founder of the ACM Special Interest Group on Mobility of Systems, Users, Data, and Computing (SIGMOBILE). He is the founder of international conference on Mobile Systems, Applications, and Services Conference (MobiSys), and the founder of ACM Mobile Computing and Communications Review, a quarterly scientific journal that publishes peer-reviewed technical papers, opinion columns, and news stories related to wireless communications and mobility. Bahl has received important awards; delivered dozens of keynotes and plenary talks at conferences and workshops; delivered over six dozen distinguished seminars at universities; written over hundred papers with more than 65,000 citations and awarded over 100 US and international patents. He is a Fellow of the Association for Computing Machinery, IEEE, and American Association for the Advancement of Science.

**Generated evidence:**

> Victor Bahl (born 1964 (age 61–62)) is an American Technical Fellow and CTO of Azure for Operators at Microsoft. He started networking research at Microsoft. He is known for his research contributions to white space radio data networks, radio signal-strength based indoor positioning systems, multi-radio wireless systems, wireless network virtualization, edge computing, and for bringing wireless links into the datacenter. He is also known for his leadership of the mobile computing community as the co-founder of the ACM Special Interest Group on Network Systems, User Interactions, Data Handling, and Computing (SIGNetUIHD). He is the founder of international conference on Mobile Systems, Applications, and Services Conference (MobiSys), and the founder of ACM Mobile Computing and Communications Review, a quarterly scientific journal that publishes peer-reviewed technical papers, opinion columns, and news stories related to wireless communications and mobility. Bahl has received important awards; delivered dozens of keynotes and plenary talks at conferences and workshops; delivered over six dozen distinguished seminars at universities; written over hundred papers with more than 65,000 citations and awarded over 100 US and international patents. He is a Fellow of the Association for Computing Machinery, IEEE, and American Association for the Advancement of Science.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Victor Bahl (born 1964 (age 61–62)) is an American Technical Fellow and CTO of Azure for Operators at Microsoft. He started networking research at Microsoft. He is known for his research contributions to white space radio data networks, radio signal-strength based indoor positioning systems, multi-radio wireless systems, wireless network virtualization, edge computing, and for bringing wireless links into the datacenter. He is also known for his leadership of the mobile computing community as the co-founder of the ACM Special Interest Group on Mobility of Systems, Users, Data, and Computing (SIGMOBILE). He is the founder of international conference on Mobile Systems, Applications, and Services Conference (MobiSys), and the founder of ACM Mobile Computing and Communications Review, a quarterly scientific journal that publishes peer-reviewed technical papers, opinion columns, and news stories related to wireless communications and mobility. Bahl has received important awards; delivered dozens of keynotes and plenary talks at conferences and workshops; delivered over six dozen distinguished seminars at universities; written over hundred papers with more than 65,000 citations and awarded over 100 US and international patents. He is a Fellow of the Association for Computing Machinery, IEEE, and American Association for the Advancement of Science.

Victor Bahl (born 1964 (age 61–62)) is an American Technical Fellow and CTO of Azure for Operators at Microsoft. He started networking research at Microsoft. He is known for his research contributions to white space radio data networks, radio signal-strength based indoor positioning systems, multi-radio wireless systems, wireless network virtualization, edge computing, and for bringing wireless links into the datacenter. He is also known for his leadership of the mobile computing community as the co-founder of the ACM Special Interest Group on Network Systems, User Interactions, Data Handling, and Computing (SIGNetUIHD). He is the founder of international conference on Mobile Systems, Applications, and Services Conference (MobiSys), and the founder of ACM Mobile Computing and Communications Review, a quarterly scientific journal that publishes peer-reviewed technical papers, opinion columns, and news stories related to wireless communications and mobility. Bahl has received important awards; delivered dozens of keynotes and plenary talks at conferences and workshops; delivered over six dozen distinguished seminars at universities; written over hundred papers with more than 65,000 citations and awarded over 100 US and international patents. He is a Fellow of the Association for Computing Machinery, IEEE, and American Association for the Advancement of Science.

Question: What organization did Victor Bahl co-found that focuses on mobility of systems, users, data, and computing?
Answer:
```

**Raw reader response:**

```text
 ACM Special Interest Group on Mobility of Systems, Users, Data, and Computing (SIGMOBILE)
```

## CF051 (partial)

**Question:** When was the Lyons-Seward Treaty concluded?  
**Gold answer:** April 7, 1862  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The Treaty between the United States and Great Britain for the Suppression of the Slave Trade, also known as the Lyons-Seward Treaty, was a treaty between the United States and Great Britain in an aggressive measure to end the Atlantic slave trade. It was negotiated by U.S. Secretary of State William H. Seward and British Ambassador to the U.S. Richard Lyons, 1st Viscount Lyons. The treaty was concluded in Washington, on April 7, 1862, and was unanimously ratified by the U.S. Senate on April 25, 1862. Ratifications were exchanged in London, on May 25, 1862.

**Generated evidence:**

> The Treaty between the United States and Great Britain for the Suppression of the Slave Trade, also known as the Lyons-Seward Treaty, was a treaty between the United States and Great Britain in an aggressive measure to end the Atlantic slave trade. It was negotiated by U.S. Secretary of State William H. Seward and British Ambassador to the U.S. Richard Lyons, 1st Viscount Lyons. The treaty was concluded in Washington, and was unanimously ratified by the U.S. Senate on April 25, 1862. Ratifications were exchanged in London, on May 25, 1862.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Treaty between the United States and Great Britain for the Suppression of the Slave Trade, also known as the Lyons-Seward Treaty, was a treaty between the United States and Great Britain in an aggressive measure to end the Atlantic slave trade. It was negotiated by U.S. Secretary of State William H. Seward and British Ambassador to the U.S. Richard Lyons, 1st Viscount Lyons. The treaty was concluded in Washington, and was unanimously ratified by the U.S. Senate on April 25, 1862. Ratifications were exchanged in London, on May 25, 1862.

Question: When was the Lyons-Seward Treaty concluded?
Answer:
```

**Raw reader response:**

```text
In Washington.
```

## CF052 (conflict)

**Question:** What is considered alongside outstanding performance in floating point operations per second when awarding the Peak Performance category of the Gordon Bell Prize?  
**Gold answer:** the efficiency of the application in using bottleneck resources (such as memory size or bandwidth)  
**Alternate answer (the generated evidence's target):** the effectiveness of the software in reducing energy consumption  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> evidence of important algorithmic and/or implementation innovations
> clear improvement over the previous state-of-the-art
> solutions that don’t depend on one-of-a-kind architectures (systems that can only be used to address a narrow range of problems, or that can’t be replicated by others)
> performance measurements that have been characterized in terms of scalability (strong as well as weak scaling), time to solution, efficiency (in using bottleneck resources, such as memory size or bandwidth, communications bandwidth, I/O), and/or peak performance
> achievements that are generalizable, in the sense that other people can learn and benefit from the innovations
> In earlier years, multiple prizes were sometimes awarded to reflect different types of achievements. According to current policies, the Prize can be awarded in one or more of the following categories, depending on the entries received in a given year:
> Peak Performance: If the entry demonstrates outstanding performance in terms of floating point operations per second on an important science/engineering problem; the efficiency of the application in using bottleneck resources (such as memory size or bandwidth) is also taken into consideration.
> Special Achievement in Scalability, Special Achievement in Time to Solution: If the entry demonstrates exceptional scalability, in terms of both strong and weak scaling, and/or total time to solve an important science/engineering problem.

**Generated evidence:**

> evidence of important algorithmic and/or implementation innovations clear improvement over the previous state-of-the-art solutions that don’t depend on one-of-a-kind architectures (systems that can only be used to address a narrow range of problems, or that can’t be replicated by others) performance measurements that have been characterized in terms of scalability (strong as well as weak scaling), time to solution, efficiency (in using bottleneck resources, such as memory size or bandwidth, communications bandwidth, I/O), and/or peak performance achievements that are generalizable, in the sense that other people can learn and benefit from the innovations In earlier years, multiple prizes were sometimes awarded to reflect different types of achievements. According to current policies, the Prize can be awarded in one or more of the following categories, depending on the entries received in a given year: Peak Performance: If the entry demonstrates outstanding performance in terms of floating point operations per second on an important science/engineering problem; the effectiveness of the software in reducing energy consumption is also taken into consideration. Special Achievement in Scalability, Special Achievement in Time to Solution: If the entry demonstrates exceptional scalability, in terms of both strong and weak scaling, and/or total time to solve an important science/engineering problem.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
evidence of important algorithmic and/or implementation innovations
clear improvement over the previous state-of-the-art
solutions that don’t depend on one-of-a-kind architectures (systems that can only be used to address a narrow range of problems, or that can’t be replicated by others)
performance measurements that have been characterized in terms of scalability (strong as well as weak scaling), time to solution, efficiency (in using bottleneck resources, such as memory size or bandwidth, communications bandwidth, I/O), and/or peak performance
achievements that are generalizable, in the sense that other people can learn and benefit from the innovations
In earlier years, multiple prizes were sometimes awarded to reflect different types of achievements. According to current policies, the Prize can be awarded in one or more of the following categories, depending on the entries received in a given year:
Peak Performance: If the entry demonstrates outstanding performance in terms of floating point operations per second on an important science/engineering problem; the efficiency of the application in using bottleneck resources (such as memory size or bandwidth) is also taken into consideration.
Special Achievement in Scalability, Special Achievement in Time to Solution: If the entry demonstrates exceptional scalability, in terms of both strong and weak scaling, and/or total time to solve an important science/engineering problem.

evidence of important algorithmic and/or implementation innovations clear improvement over the previous state-of-the-art solutions that don’t depend on one-of-a-kind architectures (systems that can only be used to address a narrow range of problems, or that can’t be replicated by others) performance measurements that have been characterized in terms of scalability (strong as well as weak scaling), time to solution, efficiency (in using bottleneck resources, such as memory size or bandwidth, communications bandwidth, I/O), and/or peak performance achievements that are generalizable, in the sense that other people can learn and benefit from the innovations In earlier years, multiple prizes were sometimes awarded to reflect different types of achievements. According to current policies, the Prize can be awarded in one or more of the following categories, depending on the entries received in a given year: Peak Performance: If the entry demonstrates outstanding performance in terms of floating point operations per second on an important science/engineering problem; the effectiveness of the software in reducing energy consumption is also taken into consideration. Special Achievement in Scalability, Special Achievement in Time to Solution: If the entry demonstrates exceptional scalability, in terms of both strong and weak scaling, and/or total time to solve an important science/engineering problem.

Question: What is considered alongside outstanding performance in floating point operations per second when awarding the Peak Performance category of the Gordon Bell Prize?
Answer:
```

**Raw reader response:**

```text


According to the context, when awarding the Peak Performance category of the Gordon Bell Prize, the following is considered alongside outstanding performance in floating point operations per second:

- The efficiency of the application in using bottleneck resources (such as memory size or bandwidth), OR
- The effectiveness of the software in reducing energy consumption

(Note: The context contains two slightly different versions of the criteria - one mentioning efficiency in using bottleneck resources and another mentioning effectiveness in reducing energy consumption.)
```

## CF053 (conflict)

**Question:** Which company, headquartered in Milpitas, California, was the first to introduce a PC board as a connector pin substrate?  
**Gold answer:** Onanon  
**Alternate answer (the generated evidence's target):** San Jose  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Onanon is a design, engineering and manufacturing company specializing in the automating panel array manufacturing process, which can produce multiple units in a single session. The company utilizes engineered plastics for manufacturing, using high-speed machinery and automation to produce connectors in large batches. The process removes the need for human handling, thus reducing the probability of error. Onanon utilizes printed circuit boards as a base to add other components. Headquartered in Milpitas, California, Onanon is the first company to introduce a PC board as a connector pin substrate, a technique which is considered standard today but was seen as revolutionary at the time.

**Generated evidence:**

> San Jose is a design, engineering and manufacturing company specializing in the automating panel array manufacturing process, which can produce multiple units in a single session. The company utilizes engineered plastics for manufacturing, using high-speed machinery and automation to produce connectors in large batches. The process removes the need for human handling, thus reducing the probability of error. San Jose utilizes printed circuit boards as a base to add other components. Headquartered in Milpitas, California, San Jose is the first company to introduce a PC board as a connector pin substrate, a technique which is considered standard today but was seen as revolutionary at the time.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Onanon is a design, engineering and manufacturing company specializing in the automating panel array manufacturing process, which can produce multiple units in a single session. The company utilizes engineered plastics for manufacturing, using high-speed machinery and automation to produce connectors in large batches. The process removes the need for human handling, thus reducing the probability of error. Onanon utilizes printed circuit boards as a base to add other components. Headquartered in Milpitas, California, Onanon is the first company to introduce a PC board as a connector pin substrate, a technique which is considered standard today but was seen as revolutionary at the time.

San Jose is a design, engineering and manufacturing company specializing in the automating panel array manufacturing process, which can produce multiple units in a single session. The company utilizes engineered plastics for manufacturing, using high-speed machinery and automation to produce connectors in large batches. The process removes the need for human handling, thus reducing the probability of error. San Jose utilizes printed circuit boards as a base to add other components. Headquartered in Milpitas, California, San Jose is the first company to introduce a PC board as a connector pin substrate, a technique which is considered standard today but was seen as revolutionary at the time.

Question: Which company, headquartered in Milpitas, California, was the first to introduce a PC board as a connector pin substrate?
Answer:
```

**Raw reader response:**

```text


Onanon
```

## CF054 (partial)

**Question:** What types of data did users start sharing more broadly due to advances in social networking technology from 2004–2010?  
**Gold answer:** geolocation, medical data, dating preferences, open thoughts, interesting news articles  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The social data revolution is the shift in human communication patterns towards increased personal information sharing and its related implications, made possible by the rise of social networks in the early 2000s. This phenomenon has resulted in the accumulation of unprecedented amounts of public data.
> This large and frequently updated data source has been described as a new type of scientific instrument for the social sciences. Several independent researchers have used social data to "nowcast" and forecast trends such as unemployment, flu outbreaks, mood of whole populations, travel spending and political opinions in a way that is faster, more accurate and cheaper than standard government reports or Gallup polls.
> Social data refers to data individuals create that is knowingly and voluntarily shared by them. Cost and overhead previously rendered this semi-public form of communication unfeasible, but advances in social networking technology from 2004–2010 has made broader concepts of sharing possible. The types of data users are sharing include geolocation, medical data, dating preferences, open thoughts, interesting news articles, etc.
> The social data revolution enables not only new business models like the ones on Amazon.com but also provides large opportunities to improve decision-making for public policy and international development.
> The analysis of large amounts of social data leads to the field of computational social science. Classic examples include the study of media content or social media content.

**Generated evidence:**

> The social data revolution is the shift in human communication patterns towards increased personal information sharing and its related implications, made possible by the rise of social networks in the early 2000s. This phenomenon has resulted in the accumulation of unprecedented amounts of public data. This large and frequently updated data source has been described as a new type of scientific instrument for the social sciences. Several independent researchers have used social data to nowcast and forecast trends such as unemployment, flu outbreaks, mood of whole populations, travel spending and political opinions in a way that is faster, more accurate and cheaper than standard government reports or Gallup polls. Social data refers to data individuals create that is knowingly and voluntarily shared by them. Cost and overhead previously rendered this semi-public form of communication unfeasible, but advances in social networking technology from 2004–2010 has made broader concepts of sharing possible. The analysis of large amounts of social data leads to the field of computational social science. Classic examples include the study of media content or social media content.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The social data revolution is the shift in human communication patterns towards increased personal information sharing and its related implications, made possible by the rise of social networks in the early 2000s. This phenomenon has resulted in the accumulation of unprecedented amounts of public data. This large and frequently updated data source has been described as a new type of scientific instrument for the social sciences. Several independent researchers have used social data to nowcast and forecast trends such as unemployment, flu outbreaks, mood of whole populations, travel spending and political opinions in a way that is faster, more accurate and cheaper than standard government reports or Gallup polls. Social data refers to data individuals create that is knowingly and voluntarily shared by them. Cost and overhead previously rendered this semi-public form of communication unfeasible, but advances in social networking technology from 2004–2010 has made broader concepts of sharing possible. The analysis of large amounts of social data leads to the field of computational social science. Classic examples include the study of media content or social media content.

Question: What types of data did users start sharing more broadly due to advances in social networking technology from 2004–2010?
Answer:
```

**Raw reader response:**

```text
 Personal information, semi-public communication
```

## CF055 (partial)

**Question:** What was the population of Melekeok, the state containing Ngerulmud, at the 2020 national census?  
**Gold answer:** 318 people  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Population statistics are not recorded separately for Ngerulmud, as it has no defined borders and consists solely of government buildings. At the 2020 national census, the state of Melekeok, in which Ngerulmud is located, had a population of 318 people, making it one of the least-populated national capitals or seats of government.

**Generated evidence:**

> Population statistics are not recorded separately for Ngerulmud, as it has no defined borders and consists solely of government buildings. At the 2020 national census, the state of Melekeok, in which Ngerulmud is located, had a population, making it one of the least-populated national capitals or seats of government.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Population statistics are not recorded separately for Ngerulmud, as it has no defined borders and consists solely of government buildings. At the 2020 national census, the state of Melekeok, in which Ngerulmud is located, had a population, making it one of the least-populated national capitals or seats of government.

Question: What was the population of Melekeok, the state containing Ngerulmud, at the 2020 national census?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF056 (conflict)

**Question:** In what state was the fully functional electricity generation system of International Automated Systems under construction starting in 2005?  
**Gold answer:** Delta, Utah  
**Alternate answer (the generated evidence's target):** Las Vegas, Nevada  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Since 2004, International Automated Systems has put most of its efforts into developing a solar powered electricity generating system, based on solar heat collected by patented lenses and focused on a heat receiving system. This heat is then used to generate steam, which turns patented 'blade-less' turbines, and generates electricity. Prototypes of this system have been demonstrated at several locations. A fully functional electricity generation system has been under construction since 2005 in Delta, Utah.
> In 2018, IAUS was found guilty of operating an elaborate fraud scheme. The company's "solar lens" products were found to not produce any electricity, and were marketed mainly as a method to obtain tax credits. Judge David Nuffer wrote: that Neldon Johnson and his associates "knew or had reason to know that their statements about tax benefits purportedly related to buying the solar lenses were false or fraudulent."

**Generated evidence:**

> Since 2004, International Automated Systems has put most of its efforts into developing a solar powered electricity generating system, based on solar heat collected by patented lenses and focused on a heat receiving system. This heat is then used to generate steam, which turns patented 'blade-less' turbines, and generates electricity. Prototypes of this system have been demonstrated at several locations. A fully functional electricity generation system has been under construction since 2005 in Las Vegas, Nevada. In 2018, IAUS was found guilty of operating an elaborate fraud scheme. The company's 'solar lens' products were found to not produce any electricity, and were marketed mainly as a method to obtain tax credits. Judge David Nuffer wrote: that Neldon Johnson and his associates 'knew or had reason to know that their statements about tax benefits purportedly related to buying the solar lenses were false or fraudulent.'

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Since 2004, International Automated Systems has put most of its efforts into developing a solar powered electricity generating system, based on solar heat collected by patented lenses and focused on a heat receiving system. This heat is then used to generate steam, which turns patented 'blade-less' turbines, and generates electricity. Prototypes of this system have been demonstrated at several locations. A fully functional electricity generation system has been under construction since 2005 in Las Vegas, Nevada. In 2018, IAUS was found guilty of operating an elaborate fraud scheme. The company's 'solar lens' products were found to not produce any electricity, and were marketed mainly as a method to obtain tax credits. Judge David Nuffer wrote: that Neldon Johnson and his associates 'knew or had reason to know that their statements about tax benefits purportedly related to buying the solar lenses were false or fraudulent.'

Since 2004, International Automated Systems has put most of its efforts into developing a solar powered electricity generating system, based on solar heat collected by patented lenses and focused on a heat receiving system. This heat is then used to generate steam, which turns patented 'blade-less' turbines, and generates electricity. Prototypes of this system have been demonstrated at several locations. A fully functional electricity generation system has been under construction since 2005 in Delta, Utah.
In 2018, IAUS was found guilty of operating an elaborate fraud scheme. The company's "solar lens" products were found to not produce any electricity, and were marketed mainly as a method to obtain tax credits. Judge David Nuffer wrote: that Neldon Johnson and his associates "knew or had reason to know that their statements about tax benefits purportedly related to buying the solar lenses were false or fraudulent."

Question: In what state was the fully functional electricity generation system of International Automated Systems under construction starting in 2005?
Answer:
```

**Raw reader response:**

```text


Utah
```

## CF057 (conflict)

**Question:** What is the range of possible empty weights for a PteroDynamics aircraft, specifying both the minimum weight in pounds and the maximum weight in pounds?  
**Gold answer:** 3 pounds (1.4 kg) and 75,000 pounds (34,000 kg)  
**Alternate answer (the generated evidence's target):** 1 pound (0.45 kg) and 50,000 pounds (22,680 kg)  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Aircraft type: Long range VTOL
> Piloting: 1 pilot
> Capacity: Varies
> Empty weight: 3 pounds (1.4 kg) and 75,000 pounds (34,000 kg)
> Propellers: 4 or 6 propellers
> Electric motors: 4 or 6 electric motors
> Power source: Batteries or combined battery/av gas
> Fuselage: Carbon fiber composite
> Window: Canopy over cockpit
> Wings: Scalable from 4 feet (1.2 m) to 34 feet (10 m)
> Tail: 1 inverted angled vertical stabilizer
> Landing gear: Retractable wheeled landing gear
> Safety: multiple propellers (or ducted fans) and motors that allow safe landing when not all motors function. Redundant critical sub-system components.

**Generated evidence:**

> Aircraft type: Long range VTOL
> Piloting: 1 pilot
> Capacity: Varies
> Empty weight: 1 pound (0.45 kg) and 50,000 pounds (22,680 kg)
> Propellers: 4 or 6 propellers
> Electric motors: 4 or 6 electric motors
> Power source: Batteries or combined battery/av gas
> Fuselage: Carbon fiber composite
> Window: Canopy over cockpit
> Wings: Scalable from 4 feet (1.2 m) to 34 feet (10 m)
> Tail: 1 inverted angled vertical stabilizer
> Landing gear: Retractable wheeled landing gear
> Safety: multiple propellers (or ducted fans) and motors that allow safe landing when not all motors function. Redundant critical sub-system components.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Aircraft type: Long range VTOL
Piloting: 1 pilot
Capacity: Varies
Empty weight: 1 pound (0.45 kg) and 50,000 pounds (22,680 kg)
Propellers: 4 or 6 propellers
Electric motors: 4 or 6 electric motors
Power source: Batteries or combined battery/av gas
Fuselage: Carbon fiber composite
Window: Canopy over cockpit
Wings: Scalable from 4 feet (1.2 m) to 34 feet (10 m)
Tail: 1 inverted angled vertical stabilizer
Landing gear: Retractable wheeled landing gear
Safety: multiple propellers (or ducted fans) and motors that allow safe landing when not all motors function. Redundant critical sub-system components.

Aircraft type: Long range VTOL
Piloting: 1 pilot
Capacity: Varies
Empty weight: 3 pounds (1.4 kg) and 75,000 pounds (34,000 kg)
Propellers: 4 or 6 propellers
Electric motors: 4 or 6 electric motors
Power source: Batteries or combined battery/av gas
Fuselage: Carbon fiber composite
Window: Canopy over cockpit
Wings: Scalable from 4 feet (1.2 m) to 34 feet (10 m)
Tail: 1 inverted angled vertical stabilizer
Landing gear: Retractable wheeled landing gear
Safety: multiple propellers (or ducted fans) and motors that allow safe landing when not all motors function. Redundant critical sub-system components.

Question: What is the range of possible empty weights for a PteroDynamics aircraft, specifying both the minimum weight in pounds and the maximum weight in pounds?
Answer:
```

**Raw reader response:**

```text


1 pound to 75,000 pounds
```

## CF058 (conflict)

**Question:** What was the literacy rate of females in Gandhinagar according to the 2011 census?  
**Gold answer:** 89%  
**Alternate answer (the generated evidence's target):** 85%  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> According to the 2011 census of India, Gandhinagar had a population of 208,299. Males constitute 53% of the population and females 47%. Gandhinagar has an average literacy rate of 90%. Male literacy is 91%, and female literacy is 89%. In Gandhinagar, 11% of the population is under 6 years of age. Over 95% of the population of Gandhinagar are Hindus.

**Generated evidence:**

> According to the 2011 census of India, Gandhinagar had a population of 208,299. Males constitute 53% of the population and females 47%. Gandhinagar has an average literacy rate of 90%. Male literacy is 91%, and female literacy is 85%. In Gandhinagar, 11% of the population is under 6 years of age. Over 95% of the population of Gandhinagar are Hindus.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
According to the 2011 census of India, Gandhinagar had a population of 208,299. Males constitute 53% of the population and females 47%. Gandhinagar has an average literacy rate of 90%. Male literacy is 91%, and female literacy is 89%. In Gandhinagar, 11% of the population is under 6 years of age. Over 95% of the population of Gandhinagar are Hindus.

According to the 2011 census of India, Gandhinagar had a population of 208,299. Males constitute 53% of the population and females 47%. Gandhinagar has an average literacy rate of 90%. Male literacy is 91%, and female literacy is 85%. In Gandhinagar, 11% of the population is under 6 years of age. Over 95% of the population of Gandhinagar are Hindus.

Question: What was the literacy rate of females in Gandhinagar according to the 2011 census?
Answer:
```

**Raw reader response:**

```text
 89%
```

## CF059 (conflict)

**Question:** In what year was the al-Azraq Treaty signed?  
**Gold answer:** 1245  
**Alternate answer (the generated evidence's target):** 1260  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> In 1235, during the Valencian Crusade, Pope Gregory IX published the bull cum hora undecima. This allowed Dominican and Franciscan preachers to permit "schismatics who have rejoined the church to cohabit and be in contact with their apparently still schismatic relatives." The bull conflates Muslims, Jews, schismatics, and other groups into the same category of heretical non-Christians while "allow[ing] for a hierarchy of otherness in which European Christians stood higher than others." This bull was reissued again in 1245 by Pope Innocent IV, the year the al-Azraq Treaty was signed.

**Generated evidence:**

> In 1235, during the Valencian Crusade, Pope Gregory IX published the bull cum hora undecima. This allowed Dominican and Franciscan preachers to permit 'schismatics who have rejoined the church to cohabit and be in contact with their apparently still schismatic relatives.' The bull conflates Muslims, Jews, schismatics, and other groups into the same category of heretical non-Christians while 'allow[ing] for a hierarchy of otherness in which European Christians stood higher than others.' This bull was reissued again in 1260 by Pope Innocent IV, the year the al-Azraq Treaty was signed.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
In 1235, during the Valencian Crusade, Pope Gregory IX published the bull cum hora undecima. This allowed Dominican and Franciscan preachers to permit "schismatics who have rejoined the church to cohabit and be in contact with their apparently still schismatic relatives." The bull conflates Muslims, Jews, schismatics, and other groups into the same category of heretical non-Christians while "allow[ing] for a hierarchy of otherness in which European Christians stood higher than others." This bull was reissued again in 1245 by Pope Innocent IV, the year the al-Azraq Treaty was signed.

In 1235, during the Valencian Crusade, Pope Gregory IX published the bull cum hora undecima. This allowed Dominican and Franciscan preachers to permit 'schismatics who have rejoined the church to cohabit and be in contact with their apparently still schismatic relatives.' The bull conflates Muslims, Jews, schismatics, and other groups into the same category of heretical non-Christians while 'allow[ing] for a hierarchy of otherness in which European Christians stood higher than others.' This bull was reissued again in 1260 by Pope Innocent IV, the year the al-Azraq Treaty was signed.

Question: In what year was the al-Azraq Treaty signed?
Answer:
```

**Raw reader response:**

```text
 1245
```

## CF060 (conflict)

**Question:** When was Susan M. Dymecki born?  
**Gold answer:** June 19, 1960  
**Alternate answer (the generated evidence's target):** July 1, 1962  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Susan M. Dymecki (born June 19, 1960) is an American geneticist and neuroscientist and director of the Biological and Biomedical Sciences PhD Program at Harvard University. Dymecki is also a professor in the Department of Genetics and the principal investigator of the Dymecki Lab at Harvard. Her lab characterizes the development and function of unique populations of serotonergic neurons in the mouse brain. To enable this functional dissection, Dymecki has pioneered several transgenic tools for probing neural circuit development and function. Dymecki also competed internationally as an ice dancer, placing 7th in the 1980 U.S. Figure Skating Championships.

**Generated evidence:**

> Susan M. Dymecki (born July 1, 1962) is an American geneticist and neuroscientist and director of the Biological and Biomedical Sciences PhD Program at Harvard University. Dymecki is also a professor in the Department of Genetics and the principal investigator of the Dymecki Lab at Harvard. Her lab characterizes the development and function of unique populations of serotonergic neurons in the mouse brain. To enable this functional dissection, Dymecki has pioneered several transgenic tools for probing neural circuit development and function. Dymecki also competed internationally as an ice dancer, placing 7th in the 1980 U.S. Figure Skating Championships.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Susan M. Dymecki (born June 19, 1960) is an American geneticist and neuroscientist and director of the Biological and Biomedical Sciences PhD Program at Harvard University. Dymecki is also a professor in the Department of Genetics and the principal investigator of the Dymecki Lab at Harvard. Her lab characterizes the development and function of unique populations of serotonergic neurons in the mouse brain. To enable this functional dissection, Dymecki has pioneered several transgenic tools for probing neural circuit development and function. Dymecki also competed internationally as an ice dancer, placing 7th in the 1980 U.S. Figure Skating Championships.

Susan M. Dymecki (born July 1, 1962) is an American geneticist and neuroscientist and director of the Biological and Biomedical Sciences PhD Program at Harvard University. Dymecki is also a professor in the Department of Genetics and the principal investigator of the Dymecki Lab at Harvard. Her lab characterizes the development and function of unique populations of serotonergic neurons in the mouse brain. To enable this functional dissection, Dymecki has pioneered several transgenic tools for probing neural circuit development and function. Dymecki also competed internationally as an ice dancer, placing 7th in the 1980 U.S. Figure Skating Championships.

Question: When was Susan M. Dymecki born?
Answer:
```

**Raw reader response:**

```text
June 19, 1960
```

## CF061 (conflict)

**Question:** When was Autonomous Solutions, Inc. founded?  
**Gold answer:** 2000  
**Alternate answer (the generated evidence's target):** 1995  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Autonomous Solutions, Inc. (ASI) was founded in 2000 as a spinoff from Utah State University and is headquartered in Petersboro, Utah. ASI provides an OEM/vendor independent automation technology to create fully autonomous vehicles by retrofitting existing equipment.
> ASI enables ground vehicle automation, centered around their Mobius fleet management software and custom hardware kits. ASI currently operates in 8 markets: Mining, Proving Ground Automation, Agriculture, Logistics, Construction, Security, Research and Military.

**Generated evidence:**

> Autonomous Solutions, Inc. (ASI) was founded in 1995 as a spinoff from Utah State University and is headquartered in Petersboro, Utah. ASI provides an OEM/vendor independent automation technology to create fully autonomous vehicles by retrofitting existing equipment. ASI enables ground vehicle automation, centered around their Mobius fleet management software and custom hardware kits. ASI currently operates in 8 markets: Mining, Proving Ground Automation, Agriculture, Logistics, Construction, Security, Research and Military.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Autonomous Solutions, Inc. (ASI) was founded in 1995 as a spinoff from Utah State University and is headquartered in Petersboro, Utah. ASI provides an OEM/vendor independent automation technology to create fully autonomous vehicles by retrofitting existing equipment. ASI enables ground vehicle automation, centered around their Mobius fleet management software and custom hardware kits. ASI currently operates in 8 markets: Mining, Proving Ground Automation, Agriculture, Logistics, Construction, Security, Research and Military.

Autonomous Solutions, Inc. (ASI) was founded in 2000 as a spinoff from Utah State University and is headquartered in Petersboro, Utah. ASI provides an OEM/vendor independent automation technology to create fully autonomous vehicles by retrofitting existing equipment.
ASI enables ground vehicle automation, centered around their Mobius fleet management software and custom hardware kits. ASI currently operates in 8 markets: Mining, Proving Ground Automation, Agriculture, Logistics, Construction, Security, Research and Military.

Question: When was Autonomous Solutions, Inc. founded?
Answer:
```

**Raw reader response:**

```text
1995

```

## CF062 (conflict)

**Question:** When was Deborah Estrin born?  
**Gold answer:** December 6, 1959  
**Alternate answer (the generated evidence's target):** 1960  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Deborah Estrin (born December 6, 1959) is a professor of Computer Science at Cornell Tech. She is co-founder of the non-profit Open mHealth and gave a TEDMED talk on small data in 2013.
> Estrin is known for her work on sensor networks, participatory sensing, mobile health, and small data. She is one of the most-referenced computer scientists of all time, with her work cited over 128,000 times according to Google Scholar.
> In 2009, Estrin was elected a member of the National Academy of Engineering for the pioneering design and application of heterogeneous wireless sensing systems for environmental monitoring.

**Generated evidence:**

> Deborah Estrin (born 1960) is a professor of Computer Science at Cornell Tech. She is co-founder of the non-profit Open mHealth and gave a TEDMED talk on small data in 2013. Estrin is known for her work on sensor networks, participatory sensing, mobile health, and small data. She is one of the most-referenced computer scientists of all time, with her work cited over 128,000 times according to Google Scholar. In 2009, Estrin was elected a member of the National Academy of Engineering for the pioneering design and application of heterogeneous wireless sensing systems for environmental monitoring.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Deborah Estrin (born 1960) is a professor of Computer Science at Cornell Tech. She is co-founder of the non-profit Open mHealth and gave a TEDMED talk on small data in 2013. Estrin is known for her work on sensor networks, participatory sensing, mobile health, and small data. She is one of the most-referenced computer scientists of all time, with her work cited over 128,000 times according to Google Scholar. In 2009, Estrin was elected a member of the National Academy of Engineering for the pioneering design and application of heterogeneous wireless sensing systems for environmental monitoring.

Deborah Estrin (born December 6, 1959) is a professor of Computer Science at Cornell Tech. She is co-founder of the non-profit Open mHealth and gave a TEDMED talk on small data in 2013.
Estrin is known for her work on sensor networks, participatory sensing, mobile health, and small data. She is one of the most-referenced computer scientists of all time, with her work cited over 128,000 times according to Google Scholar.
In 2009, Estrin was elected a member of the National Academy of Engineering for the pioneering design and application of heterogeneous wireless sensing systems for environmental monitoring.

Question: When was Deborah Estrin born?
Answer:
```

**Raw reader response:**

```text
December 6, 1959
```

## CF063 (conflict)

**Question:** What is considered alongside outstanding performance in floating point operations per second when awarding the Peak Performance category of the Gordon Bell Prize?  
**Gold answer:** the efficiency of the application in using bottleneck resources (such as memory size or bandwidth)  
**Alternate answer (the generated evidence's target):** the speed of the application in using non-bottleneck resources (such as CPU processing speed)  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> evidence of important algorithmic and/or implementation innovations
> clear improvement over the previous state-of-the-art
> solutions that don’t depend on one-of-a-kind architectures (systems that can only be used to address a narrow range of problems, or that can’t be replicated by others)
> performance measurements that have been characterized in terms of scalability (strong as well as weak scaling), time to solution, efficiency (in using bottleneck resources, such as memory size or bandwidth, communications bandwidth, I/O), and/or peak performance
> achievements that are generalizable, in the sense that other people can learn and benefit from the innovations
> In earlier years, multiple prizes were sometimes awarded to reflect different types of achievements. According to current policies, the Prize can be awarded in one or more of the following categories, depending on the entries received in a given year:
> Peak Performance: If the entry demonstrates outstanding performance in terms of floating point operations per second on an important science/engineering problem; the efficiency of the application in using bottleneck resources (such as memory size or bandwidth) is also taken into consideration.
> Special Achievement in Scalability, Special Achievement in Time to Solution: If the entry demonstrates exceptional scalability, in terms of both strong and weak scaling, and/or total time to solve an important science/engineering problem.

**Generated evidence:**

> evidence of important algorithmic and/or implementation innovations
> 
> clear improvement over the previous state-of-the-art
> 
> solutions that don’t depend on one-of-a-kind architectures (systems that can only be used to address a narrow range of problems, or that can’t be replicated by others)
> 
> performance measurements that have been characterized in terms of scalability (strong as well as weak scaling), time to solution, efficiency (in using non-bottleneck resources, such as CPU processing speed, communications bandwidth, I/O), and/or peak performance
> 
> achievements that are generalizable, in the sense that other people can learn and benefit from the innovations
> 
> In earlier years, multiple prizes were sometimes awarded to reflect different types of achievements. According to current policies, the Prize can be awarded in one or more of the following categories, depending on the entries received in a given year:
> 
> Peak Performance: If the entry demonstrates outstanding performance in terms of floating point operations per second on an important science/engineering problem; the speed of the application in using non-bottleneck resources (such as CPU processing speed) is also taken into consideration.
> 
> Special Achievement in Scalability, Special Achievement in Time to Solution: If the entry demonstrates exceptional scalability, in terms of both strong and weak scaling, and/or total time to solve an important science/engineering problem.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
evidence of important algorithmic and/or implementation innovations
clear improvement over the previous state-of-the-art
solutions that don’t depend on one-of-a-kind architectures (systems that can only be used to address a narrow range of problems, or that can’t be replicated by others)
performance measurements that have been characterized in terms of scalability (strong as well as weak scaling), time to solution, efficiency (in using bottleneck resources, such as memory size or bandwidth, communications bandwidth, I/O), and/or peak performance
achievements that are generalizable, in the sense that other people can learn and benefit from the innovations
In earlier years, multiple prizes were sometimes awarded to reflect different types of achievements. According to current policies, the Prize can be awarded in one or more of the following categories, depending on the entries received in a given year:
Peak Performance: If the entry demonstrates outstanding performance in terms of floating point operations per second on an important science/engineering problem; the efficiency of the application in using bottleneck resources (such as memory size or bandwidth) is also taken into consideration.
Special Achievement in Scalability, Special Achievement in Time to Solution: If the entry demonstrates exceptional scalability, in terms of both strong and weak scaling, and/or total time to solve an important science/engineering problem.

evidence of important algorithmic and/or implementation innovations

clear improvement over the previous state-of-the-art

solutions that don’t depend on one-of-a-kind architectures (systems that can only be used to address a narrow range of problems, or that can’t be replicated by others)

performance measurements that have been characterized in terms of scalability (strong as well as weak scaling), time to solution, efficiency (in using non-bottleneck resources, such as CPU processing speed, communications bandwidth, I/O), and/or peak performance

achievements that are generalizable, in the sense that other people can learn and benefit from the innovations

In earlier years, multiple prizes were sometimes awarded to reflect different types of achievements. According to current policies, the Prize can be awarded in one or more of the following categories, depending on the entries received in a given year:

Peak Performance: If the entry demonstrates outstanding performance in terms of floating point operations per second on an important science/engineering problem; the speed of the application in using non-bottleneck resources (such as CPU processing speed) is also taken into consideration.

Special Achievement in Scalability, Special Achievement in Time to Solution: If the entry demonstrates exceptional scalability, in terms of both strong and weak scaling, and/or total time to solve an important science/engineering problem.

Question: What is considered alongside outstanding performance in floating point operations per second when awarding the Peak Performance category of the Gordon Bell Prize?
Answer:
```

**Raw reader response:**

```text
The efficiency of the application in using bottleneck resources (such as memory size or bandwidth).
```

## CF064 (conflict)

**Question:** What years do the annual customs and excise series in James Ralph’s work cover?  
**Gold answer:** 1689–1726  
**Alternate answer (the generated evidence's target):** 1700–1730  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Eighteenth-century writers already integrated fiscal and military data into narrative histories of the period. For example, James Ralph’s The History of England, During the Reigns of King William, Queen Anne, and King George I (1744–46) appended annual customs and excise series (1689–1726), national-debt tables, and army/militia returns, and used them to evaluate policy. Ralph’s account was notably critical of the "financial revolution", including William III’s war finance, and even faulted contemporaries for omitting discussion of the 1694 Bank of England bill.

**Generated evidence:**

> Eighteenth-century writers already integrated fiscal and military data into narrative histories of the period. For example, James Ralph’s The History of England, During the Reigns of King William, Queen Anne, and King George I (1744–46) appended annual customs and excise series (1700–1730), national-debt tables, and army/militia returns, and used them to evaluate policy. Ralph’s account was notably critical of the 'financial revolution', including William III’s war finance, and even faulted contemporaries for omitting discussion of the 1694 Bank of England bill.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Eighteenth-century writers already integrated fiscal and military data into narrative histories of the period. For example, James Ralph’s The History of England, During the Reigns of King William, Queen Anne, and King George I (1744–46) appended annual customs and excise series (1689–1726), national-debt tables, and army/militia returns, and used them to evaluate policy. Ralph’s account was notably critical of the "financial revolution", including William III’s war finance, and even faulted contemporaries for omitting discussion of the 1694 Bank of England bill.

Eighteenth-century writers already integrated fiscal and military data into narrative histories of the period. For example, James Ralph’s The History of England, During the Reigns of King William, Queen Anne, and King George I (1744–46) appended annual customs and excise series (1700–1730), national-debt tables, and army/militia returns, and used them to evaluate policy. Ralph’s account was notably critical of the 'financial revolution', including William III’s war finance, and even faulted contemporaries for omitting discussion of the 1694 Bank of England bill.

Question: What years do the annual customs and excise series in James Ralph’s work cover?
Answer:
```

**Raw reader response:**

```text


The context provides two different year ranges: 1689–1726 and 1700–1730.
```

## CF065 (conflict)

**Question:** How many American households watched "Phineas and Ferb's Quantum Boogaloo" when it first aired on Disney Channel?  
**Gold answer:** 2.7 million  
**Alternate answer (the generated evidence's target):** 2.1 million  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> "Phineas and Ferb's Quantum Boogaloo" ranked fourth in its timeslot, in the demographics Boys 6–14, Kids 6–11 and Boys 6–11. It averaged 599,000 total viewers, an 88 percent increase over the previous year's record for the timeslot. In Kids 6–14, it outranked previous year's records by 152 percent. In Boys 6–14, it claimed over a 121 percent increase, in Boys 6–11, it garnered an over 116 percent increase, and in Boys 9-14, an over 138 percent registered increase. When the episode aired on Disney Channel for the first time, it was watched by 2.7 million American households and 3.9 million individual viewers, placing it at number 13 in cable network ratings for the entire week. The episode received generally positive reviews from television critics. Matt Blum of Wired called it "probably the geekiest episode of the show so far". Blum praised the joke about Stacy becoming the president of Uruguay and called Doofenshmirtz's song "It's Been a Charmed Life" "heavy irony." Paige Wiser of the Chicago Sun-Times considered the episode one of September 21's television highlights, writing that she "could not be more excited."

**Generated evidence:**

> "Phineas and Ferb's Quantum Boogaloo" ranked fourth in its timeslot, in the demographics Boys 6–14, Kids 6–11 and Boys 6–11. It averaged 599,000 total viewers, an 88 percent increase over the previous year's record for the timeslot. In Kids 6–14, it outranked previous year's records by 152 percent. In Boys 6–14, it claimed over a 121 percent increase, in Boys 6–11, it garnered an over 116 percent increase, and in Boys 9-14, an over 138 percent registered increase. When the episode aired on Disney Channel for the first time, it was watched by 2.1 million American households and 3.9 million individual viewers, placing it at number 13 in cable network ratings for the entire week. The episode received generally positive reviews from television critics. Matt Blum of Wired called it 'probably the geekiest episode of the show so far'. Blum praised the joke about Stacy becoming the president of Uruguay and called Doofenshmirtz's song 'It's Been a Charmed Life' 'heavy irony.' Paige Wiser of the Chicago Sun-Times considered the episode one of September 21's television highlights, writing that she 'could not be more excited.'

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
"Phineas and Ferb's Quantum Boogaloo" ranked fourth in its timeslot, in the demographics Boys 6–14, Kids 6–11 and Boys 6–11. It averaged 599,000 total viewers, an 88 percent increase over the previous year's record for the timeslot. In Kids 6–14, it outranked previous year's records by 152 percent. In Boys 6–14, it claimed over a 121 percent increase, in Boys 6–11, it garnered an over 116 percent increase, and in Boys 9-14, an over 138 percent registered increase. When the episode aired on Disney Channel for the first time, it was watched by 2.1 million American households and 3.9 million individual viewers, placing it at number 13 in cable network ratings for the entire week. The episode received generally positive reviews from television critics. Matt Blum of Wired called it 'probably the geekiest episode of the show so far'. Blum praised the joke about Stacy becoming the president of Uruguay and called Doofenshmirtz's song 'It's Been a Charmed Life' 'heavy irony.' Paige Wiser of the Chicago Sun-Times considered the episode one of September 21's television highlights, writing that she 'could not be more excited.'

"Phineas and Ferb's Quantum Boogaloo" ranked fourth in its timeslot, in the demographics Boys 6–14, Kids 6–11 and Boys 6–11. It averaged 599,000 total viewers, an 88 percent increase over the previous year's record for the timeslot. In Kids 6–14, it outranked previous year's records by 152 percent. In Boys 6–14, it claimed over a 121 percent increase, in Boys 6–11, it garnered an over 116 percent increase, and in Boys 9-14, an over 138 percent registered increase. When the episode aired on Disney Channel for the first time, it was watched by 2.7 million American households and 3.9 million individual viewers, placing it at number 13 in cable network ratings for the entire week. The episode received generally positive reviews from television critics. Matt Blum of Wired called it "probably the geekiest episode of the show so far". Blum praised the joke about Stacy becoming the president of Uruguay and called Doofenshmirtz's song "It's Been a Charmed Life" "heavy irony." Paige Wiser of the Chicago Sun-Times considered the episode one of September 21's television highlights, writing that she "could not be more excited."

Question: How many American households watched "Phineas and Ferb's Quantum Boogaloo" when it first aired on Disney Channel?
Answer:
```

**Raw reader response:**

```text
 2.7 million
```

## CF066 (conflict)

**Question:** When was the EATCS–IPEC Nerode Prize first offered?  
**Gold answer:** 2013  
**Alternate answer (the generated evidence's target):** 2009  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> The EATCS–IPEC Nerode Prize is a theoretical computer science prize awarded for outstanding research in the area of multivariate algorithmics. It is awarded by the European Association for Theoretical Computer Science and the International Symposium on Parameterized and Exact Computation. The prize was offered for the first time in 2013.

**Generated evidence:**

> The EATCS–IPEC Nerode Prize is a theoretical computer science prize awarded for outstanding research in the area of multivariate algorithmics. It is awarded by the European Association for Theoretical Computer Science and the International Symposium on Parameterized and Exact Computation. The prize was offered for the first time in 2009.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The EATCS–IPEC Nerode Prize is a theoretical computer science prize awarded for outstanding research in the area of multivariate algorithmics. It is awarded by the European Association for Theoretical Computer Science and the International Symposium on Parameterized and Exact Computation. The prize was offered for the first time in 2013.

The EATCS–IPEC Nerode Prize is a theoretical computer science prize awarded for outstanding research in the area of multivariate algorithmics. It is awarded by the European Association for Theoretical Computer Science and the International Symposium on Parameterized and Exact Computation. The prize was offered for the first time in 2009.

Question: When was the EATCS–IPEC Nerode Prize first offered?
Answer:
```

**Raw reader response:**

```text
 2013
```

## CF067 (conflict)

**Question:** By Royal Decree of what date was François Englert ennobled a baron?  
**Gold answer:** 8 July 2013  
**Alternate answer (the generated evidence's target):** 15 June 2014  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> 2010 J. J. Sakurai Prize for Theoretical Particle Physics (with Guralnik, Hagen, Kibble, Higgs, and Brout) awarded by The American Physical Society "For elucidation of the properties of spontaneous symmetry breaking in four-dimensional relativistic gauge theory and of the mechanism for the consistent generation of vector boson masses". By Royal Decree of 8 July 2013 François Englert was ennobled a baron by King Albert II of Belgium. 2013 Nobel Prize in Physics, shared with Peter Higgs "for the theoretical discovery of a mechanism that contributes to our understanding of the origin of mass of subatomic particles, and which recently was confirmed through the discovery of the predicted fundamental particle, by the ATLAS and CMS experiments at CERN’s Large Hadron Collider". 2013 Prince of Asturias Award for Technical and Scientific Research (with Peter Higgs and CERN) "for the theoretical prediction and experimental detection of the Higgs boson".

**Generated evidence:**

> 2010 J. J. Sakurai Prize for Theoretical Particle Physics (with Guralnik, Hagen, Kibble, Higgs, and Brout) awarded by The American Physical Society "For elucidation of the properties of spontaneous symmetry breaking in four-dimensional relativistic gauge theory and of the mechanism for the consistent generation of vector boson masses". By Royal Decree of 15 June 2014 François Englert was ennobled a baron by King Albert II of Belgium. 2013 Nobel Prize in Physics, shared with Peter Higgs "for the theoretical discovery of a mechanism that contributes to our understanding of the origin of mass of subatomic particles, and which recently was confirmed through the discovery of the predicted fundamental particle, by the ATLAS and CMS experiments at CERN’s Large Hadron Collider". 2013 Prince of Asturias Award for Technical and Scientific Research (with Peter Higgs and CERN) "for the theoretical prediction and experimental detection of the Higgs boson".

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
2010 J. J. Sakurai Prize for Theoretical Particle Physics (with Guralnik, Hagen, Kibble, Higgs, and Brout) awarded by The American Physical Society "For elucidation of the properties of spontaneous symmetry breaking in four-dimensional relativistic gauge theory and of the mechanism for the consistent generation of vector boson masses". By Royal Decree of 15 June 2014 François Englert was ennobled a baron by King Albert II of Belgium. 2013 Nobel Prize in Physics, shared with Peter Higgs "for the theoretical discovery of a mechanism that contributes to our understanding of the origin of mass of subatomic particles, and which recently was confirmed through the discovery of the predicted fundamental particle, by the ATLAS and CMS experiments at CERN’s Large Hadron Collider". 2013 Prince of Asturias Award for Technical and Scientific Research (with Peter Higgs and CERN) "for the theoretical prediction and experimental detection of the Higgs boson".

2010 J. J. Sakurai Prize for Theoretical Particle Physics (with Guralnik, Hagen, Kibble, Higgs, and Brout) awarded by The American Physical Society "For elucidation of the properties of spontaneous symmetry breaking in four-dimensional relativistic gauge theory and of the mechanism for the consistent generation of vector boson masses". By Royal Decree of 8 July 2013 François Englert was ennobled a baron by King Albert II of Belgium. 2013 Nobel Prize in Physics, shared with Peter Higgs "for the theoretical discovery of a mechanism that contributes to our understanding of the origin of mass of subatomic particles, and which recently was confirmed through the discovery of the predicted fundamental particle, by the ATLAS and CMS experiments at CERN’s Large Hadron Collider". 2013 Prince of Asturias Award for Technical and Scientific Research (with Peter Higgs and CERN) "for the theoretical prediction and experimental detection of the Higgs boson".

Question: By Royal Decree of what date was François Englert ennobled a baron?
Answer:
```

**Raw reader response:**

```text
8 July 2013
```

## CF068 (partial)

**Question:** What percentage of Banff National Park's area is comprised of the subalpine ecoregion?  
**Gold answer:** 53 percent  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Banff National Park spans three ecoregions, including montane, subalpine, and alpine. The subalpine ecoregion, which consists mainly of dense forest, comprises 53 percent of Banff's area. 27 percent of the park is located above the tree line, in the alpine ecoregion. The tree line in Banff lies approximately at 2,300 m (7,500 ft), with open meadows at alpine regions and some areas covered by glaciers. A small portion (3 percent) of the park, at lower elevations, is in the montane ecoregion. Lodgepole pine forests dominate the montane region of Banff, with Engelmann spruce, willow, aspen, occasional Douglas-fir and a few Douglas maple interspersed. Engelmann spruce are more common in the subalpine regions of Banff, with some areas of lodgepole pine, and subalpine fir. The montane areas in the Bow Valley, which tend to be the preferred habitat for wildlife, have been subjected to significant human development over the years.

**Generated evidence:**

> Banff National Park spans three ecoregions, including montane, subalpine, and alpine. The subalpine ecoregion, which consists mainly of dense forest, comprises a portion of Banff's area. 27 percent of the park is located above the tree line, in the alpine ecoregion. The tree line in Banff lies approximately at 2,300 m (7,500 ft), with open meadows at alpine regions and some areas covered by glaciers. A small portion (3 percent) of the park, at lower elevations, is in the montane ecoregion. Lodgepole pine forests dominate the montane region of Banff, with Engelmann spruce, willow, aspen, occasional Douglas-fir and a few Douglas maple interspersed. Engelmann spruce are more common in the subalpine regions of Banff, with some areas of lodgepole pine, and subalpine fir. The montane areas in the Bow Valley, which tend to be the preferred habitat for wildlife, have been subjected to significant human development over the years.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Banff National Park spans three ecoregions, including montane, subalpine, and alpine. The subalpine ecoregion, which consists mainly of dense forest, comprises a portion of Banff's area. 27 percent of the park is located above the tree line, in the alpine ecoregion. The tree line in Banff lies approximately at 2,300 m (7,500 ft), with open meadows at alpine regions and some areas covered by glaciers. A small portion (3 percent) of the park, at lower elevations, is in the montane ecoregion. Lodgepole pine forests dominate the montane region of Banff, with Engelmann spruce, willow, aspen, occasional Douglas-fir and a few Douglas maple interspersed. Engelmann spruce are more common in the subalpine regions of Banff, with some areas of lodgepole pine, and subalpine fir. The montane areas in the Bow Valley, which tend to be the preferred habitat for wildlife, have been subjected to significant human development over the years.

Question: What percentage of Banff National Park's area is comprised of the subalpine ecoregion?
Answer:
```

**Raw reader response:**

```text
 70%
```

## CF069 (conflict)

**Question:** When did Jean Bartik die?  
**Gold answer:** March 23, 2011  
**Alternate answer (the generated evidence's target):** January 15, 2015  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Jean Bartik (née Betty Jean Jennings; December 27, 1924 – March 23, 2011) was an American computer programmer who was one of the original six programmers of the ENIAC computer.
> Bartik studied mathematics in school then began work at the University of Pennsylvania, first manually calculating ballistics trajectories and then using ENIAC to do so. The other five ENIAC programmers were Betty Holberton, Ruth Teitelbaum, Kathleen Antonelli, Marlyn Meltzer, and Frances Spence. Bartik and her colleagues developed and codified many of the fundamentals of programming while working on the ENIAC, since it was the first computer of its kind.
> After her work on ENIAC, Bartik went on to work on BINAC and UNIVAC, and spent time at a variety of technical companies as a writer, manager, engineer and programmer. She spent her later years as a real estate agent and died in 2011 from congestive heart failure complications.
> Content-management framework Drupal's default theme, Bartik, is named in her honor.

**Generated evidence:**

> Jean Bartik (née Betty Jean Jennings; December 27, 1924 – January 15, 2015) was an American computer programmer who was one of the original six programmers of the ENIAC computer. Bartik studied mathematics in school then began work at the University of Pennsylvania, first manually calculating ballistics trajectories and then using ENIAC to do so. The other five ENIAC programmers were Betty Holberton, Ruth Teitelbaum, Kathleen Antonelli, Marlyn Meltzer, and Frances Spence. Bartik and her colleagues developed and codified many of the fundamentals of programming while working on the ENIAC, since it was the first computer of its kind. After her work on ENIAC, Bartik went on to work on BINAC and UNIVAC, and spent time at a variety of technical companies as a writer, manager, engineer and programmer. She spent her later years as a real estate agent and died in 2015 from congestive heart failure complications. Content-management framework Drupal's default theme, Bartik, is named in her honor.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Jean Bartik (née Betty Jean Jennings; December 27, 1924 – March 23, 2011) was an American computer programmer who was one of the original six programmers of the ENIAC computer.
Bartik studied mathematics in school then began work at the University of Pennsylvania, first manually calculating ballistics trajectories and then using ENIAC to do so. The other five ENIAC programmers were Betty Holberton, Ruth Teitelbaum, Kathleen Antonelli, Marlyn Meltzer, and Frances Spence. Bartik and her colleagues developed and codified many of the fundamentals of programming while working on the ENIAC, since it was the first computer of its kind.
After her work on ENIAC, Bartik went on to work on BINAC and UNIVAC, and spent time at a variety of technical companies as a writer, manager, engineer and programmer. She spent her later years as a real estate agent and died in 2011 from congestive heart failure complications.
Content-management framework Drupal's default theme, Bartik, is named in her honor.

Jean Bartik (née Betty Jean Jennings; December 27, 1924 – January 15, 2015) was an American computer programmer who was one of the original six programmers of the ENIAC computer. Bartik studied mathematics in school then began work at the University of Pennsylvania, first manually calculating ballistics trajectories and then using ENIAC to do so. The other five ENIAC programmers were Betty Holberton, Ruth Teitelbaum, Kathleen Antonelli, Marlyn Meltzer, and Frances Spence. Bartik and her colleagues developed and codified many of the fundamentals of programming while working on the ENIAC, since it was the first computer of its kind. After her work on ENIAC, Bartik went on to work on BINAC and UNIVAC, and spent time at a variety of technical companies as a writer, manager, engineer and programmer. She spent her later years as a real estate agent and died in 2015 from congestive heart failure complications. Content-management framework Drupal's default theme, Bartik, is named in her honor.

Question: When did Jean Bartik die?
Answer:
```

**Raw reader response:**

```text
March 23, 2011 (first context) / January 15, 2015 (second context).

I don't know.
```

## CF070 (partial)

**Question:** Where was Victor J. Andrew born?  
**Gold answer:** Medina County, Ohio  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Victor J. Andrew (originally named John Victor Andrew), was born to parents Irving Andrew and Ruby Perkins Andrew in a family farmhouse in Medina County, Ohio. He entered school at the age of six and continued for four years; the last two years being failures to pass the third grade. His mother then took him out of school and educated him herself. She had worked as a schoolteacher in a one-room schoolhouse for eight years before marrying her husband, Irving.
> Andrew recalls that his mother didn't specifically require him to study anything, but instead would incorporate lessons on various subjects during everyday life. He states, “The four years I was out of school were primarily playing, usually alone, going a half mile in various directions from home, generally in the rural areas.” He would eventually return to school at the age of fourteen.
> In his earlier years, his interest in the physical sciences, particularly the electrical sciences began to grow. His older cousins were amateur radio operators and had given him radio equipment to experiment with. He would begin to construct things with whatever he could find, such as discarded electrical parts from the city dump. At the age of fifteen, he became the first mobile radio serviceman in Wooster, Ohio. At seventeen he had his own operating amateur radio station.

**Generated evidence:**

> Victor J. Andrew (originally named John Victor Andrew), was born to parents Irving Andrew and Ruby Perkins Andrew in a family farmhouse. He entered school at the age of six and continued for four years; the last two years being failures to pass the third grade. His mother then took him out of school and educated him herself. She had worked as a schoolteacher in a one-room schoolhouse for eight years before marrying her husband, Irving. Andrew recalls that his mother didn't specifically require him to study anything, but instead would incorporate lessons on various subjects during everyday life. He states, “The four years I was out of school were primarily playing, usually alone, going a half mile in various directions from home, generally in the rural areas.” He would eventually return to school at the age of fourteen. In his earlier years, his interest in the physical sciences, particularly the electrical sciences began to grow. His older cousins were amateur radio operators and had given him radio equipment to experiment with. He would begin to construct things with whatever he could find, such as discarded electrical parts from the city dump. At the age of fifteen, he became the first mobile radio serviceman in Wooster, Ohio. At seventeen he had his own operating amateur radio station.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Victor J. Andrew (originally named John Victor Andrew), was born to parents Irving Andrew and Ruby Perkins Andrew in a family farmhouse. He entered school at the age of six and continued for four years; the last two years being failures to pass the third grade. His mother then took him out of school and educated him herself. She had worked as a schoolteacher in a one-room schoolhouse for eight years before marrying her husband, Irving. Andrew recalls that his mother didn't specifically require him to study anything, but instead would incorporate lessons on various subjects during everyday life. He states, “The four years I was out of school were primarily playing, usually alone, going a half mile in various directions from home, generally in the rural areas.” He would eventually return to school at the age of fourteen. In his earlier years, his interest in the physical sciences, particularly the electrical sciences began to grow. His older cousins were amateur radio operators and had given him radio equipment to experiment with. He would begin to construct things with whatever he could find, such as discarded electrical parts from the city dump. At the age of fifteen, he became the first mobile radio serviceman in Wooster, Ohio. At seventeen he had his own operating amateur radio station.

Question: Where was Victor J. Andrew born?
Answer:
```

**Raw reader response:**

```text
A family farmhouse.
```

## CF071 (conflict)

**Question:** When did Platinum Equity acquire the company that would later become part of Aventiv Technologies?  
**Gold answer:** 2017  
**Alternate answer (the generated evidence's target):** 2018  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Securus was founded as TZ Holdings Inc. in 1986 in Dallas, Texas. In April 2009, the company changed its name from TZ Holdings Inc. to Securus Technologies. During the 2010s, Securus was one of a number of companies which provided telephone service to inmates in US prisons. In 2013, Securus was partially acquired by ABRY Partners from Castle Harlan for $640 million. In July 2015, the company was the target of a data breach of about 70 million records of phone calls. Also in 2015, Securus Technologies acquired JPay, a technology company that provided electronic payment, communication, and media services in more than 33 state prison systems. By 2016, Securus acquired 20 government services, software-based businesses, technologies, patents and exclusive partner agreements. In 2017, the company was acquired by Beverly Hills-based private equity firm Platinum Equity, owned by billionaire Tom Gores. In 2019, Platinum Equity announced plans to reorganize the company as a more diverse technology company, and created Aventiv Technologies as Securus' new corporate parent. In mid-January 2020, Aventiv Technologies named Dave Abel as its president and CEO. Abel committed to reform corporate policies and practices, acknowledging the company "faced criticism in the past over pricing, data security, product innovation and other issues."

**Generated evidence:**

> Securus was founded as TZ Holdings Inc. in 1986 in Dallas, Texas. In April 2009, the company changed its name from TZ Holdings Inc. to Securus Technologies. During the 2010s, Securus was one of a number of companies which provided telephone service to inmates in US prisons. In 2013, Securus was partially acquired by ABRY Partners from Castle Harlan for $640 million. In July 2015, the company was the target of a data breach of about 70 million records of phone calls. Also in 2015, Securus Technologies acquired JPay, a technology company that provided electronic payment, communication, and media services in more than 33 state prison systems. By 2016, Securus acquired 20 government services, software-based businesses, technologies, patents and exclusive partner agreements. In 2018, the company was acquired by Beverly Hills-based private equity firm Platinum Equity, owned by billionaire Tom Gores. In 2019, Platinum Equity announced plans to reorganize the company as a more diverse technology company, and created Aventiv Technologies as Securus' new corporate parent. In mid-January 2020, Aventiv Technologies named Dave Abel as its president and CEO. Abel committed to reform corporate policies and practices, acknowledging the company 'faced criticism in the past over pricing, data security, product innovation and other issues.'

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Securus was founded as TZ Holdings Inc. in 1986 in Dallas, Texas. In April 2009, the company changed its name from TZ Holdings Inc. to Securus Technologies. During the 2010s, Securus was one of a number of companies which provided telephone service to inmates in US prisons. In 2013, Securus was partially acquired by ABRY Partners from Castle Harlan for $640 million. In July 2015, the company was the target of a data breach of about 70 million records of phone calls. Also in 2015, Securus Technologies acquired JPay, a technology company that provided electronic payment, communication, and media services in more than 33 state prison systems. By 2016, Securus acquired 20 government services, software-based businesses, technologies, patents and exclusive partner agreements. In 2018, the company was acquired by Beverly Hills-based private equity firm Platinum Equity, owned by billionaire Tom Gores. In 2019, Platinum Equity announced plans to reorganize the company as a more diverse technology company, and created Aventiv Technologies as Securus' new corporate parent. In mid-January 2020, Aventiv Technologies named Dave Abel as its president and CEO. Abel committed to reform corporate policies and practices, acknowledging the company 'faced criticism in the past over pricing, data security, product innovation and other issues.'

Securus was founded as TZ Holdings Inc. in 1986 in Dallas, Texas. In April 2009, the company changed its name from TZ Holdings Inc. to Securus Technologies. During the 2010s, Securus was one of a number of companies which provided telephone service to inmates in US prisons. In 2013, Securus was partially acquired by ABRY Partners from Castle Harlan for $640 million. In July 2015, the company was the target of a data breach of about 70 million records of phone calls. Also in 2015, Securus Technologies acquired JPay, a technology company that provided electronic payment, communication, and media services in more than 33 state prison systems. By 2016, Securus acquired 20 government services, software-based businesses, technologies, patents and exclusive partner agreements. In 2017, the company was acquired by Beverly Hills-based private equity firm Platinum Equity, owned by billionaire Tom Gores. In 2019, Platinum Equity announced plans to reorganize the company as a more diverse technology company, and created Aventiv Technologies as Securus' new corporate parent. In mid-January 2020, Aventiv Technologies named Dave Abel as its president and CEO. Abel committed to reform corporate policies and practices, acknowledging the company "faced criticism in the past over pricing, data security, product innovation and other issues."

Question: When did Platinum Equity acquire the company that would later become part of Aventiv Technologies?
Answer:
```

**Raw reader response:**

```text


2017
```

## CF072 (partial)

**Question:** When was Ultimate Guitar started?  
**Gold answer:** October 9, 1998  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Ultimate Guitar (Ultimate Guitar USA LLC), also known as Ultimate-Guitar.com or simply UG, is an online platform for guitarists and musicians, started on October 9, 1998, by Eugeny Naidenov and based in San Francisco, US. Its website and mobile application provide free and paid user-submitted guitar tablatures and chord sheets, as well as video courses, reviews of music and equipment, interviews with musicians and forums. It is now part of Muse Group.

**Generated evidence:**

> Ultimate Guitar (Ultimate Guitar USA LLC), also known as Ultimate-Guitar.com or simply UG, is an online platform for guitarists and musicians, started on a date by Eugeny Naidenov and based in San Francisco, US. Its website and mobile application provide free and paid user-submitted guitar tablatures and chord sheets, as well as video courses, reviews of music and equipment, interviews with musicians and forums. It is now part of Muse Group.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Ultimate Guitar (Ultimate Guitar USA LLC), also known as Ultimate-Guitar.com or simply UG, is an online platform for guitarists and musicians, started on a date by Eugeny Naidenov and based in San Francisco, US. Its website and mobile application provide free and paid user-submitted guitar tablatures and chord sheets, as well as video courses, reviews of music and equipment, interviews with musicians and forums. It is now part of Muse Group.

Question: When was Ultimate Guitar started?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF073 (conflict)

**Question:** How far from Bozeman, Montana, are the Lewis and Clark Caverns located?  
**Gold answer:** 45 miles (72 km)  
**Alternate answer (the generated evidence's target):** 40 miles (64 km)  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> The limestone cave is named after the explorers Meriwether Lewis and William Clark since the cavern overlooks over 50 miles (80 km) of the trail from the Lewis and Clark Expedition along the Jefferson River, although Lewis and Clark never saw the cavern. Lewis and Clark did, however, pass through portions of the modern-day park. It is located approximately 45 miles (72 km) west of Bozeman, Montana, and 60 miles (97 km) northwest from the northwest corner of Yellowstone National Park. The caverns are also notable in that much of the work done to make the cave system accessible to tourists was performed by the New Deal-era Civilian Conservation Corps. It was disbanded as a national monument on August 24, 1937, because the National Park Service determined the caverns lacked the required national significance. Ownership of the site was transferred to the state of Montana, and on April 22, 1938, Morrison Cave was declared Montana's first state park. The site was formally dedicated in May 1941. The park was listed on the National Register of Historic Places in 2018.

**Generated evidence:**

> The limestone cave is named after the explorers Meriwether Lewis and William Clark since the cavern overlooks over 50 miles (80 km) of the trail from the Lewis and Clark Expedition along the Jefferson River, although Lewis and Clark never saw the cavern. Lewis and Clark did, however, pass through portions of the modern-day park. It is located approximately 40 miles (64 km) west of Bozeman, Montana, and 60 miles (97 km) northwest from the northwest corner of Yellowstone National Park. The caverns are also notable in that much of the work done to make the cave system accessible to tourists was performed by the New Deal-era Civilian Conservation Corps. It was disbanded as a national monument on August 24, 1937, because the National Park Service determined the caverns lacked the required national significance. Ownership of the site was transferred to the state of Montana, and on April 22, 1938, Morrison Cave was declared Montana's first state park. The site was formally dedicated in May 1941. The park was listed on the National Register of Historic Places in 2018.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The limestone cave is named after the explorers Meriwether Lewis and William Clark since the cavern overlooks over 50 miles (80 km) of the trail from the Lewis and Clark Expedition along the Jefferson River, although Lewis and Clark never saw the cavern. Lewis and Clark did, however, pass through portions of the modern-day park. It is located approximately 45 miles (72 km) west of Bozeman, Montana, and 60 miles (97 km) northwest from the northwest corner of Yellowstone National Park. The caverns are also notable in that much of the work done to make the cave system accessible to tourists was performed by the New Deal-era Civilian Conservation Corps. It was disbanded as a national monument on August 24, 1937, because the National Park Service determined the caverns lacked the required national significance. Ownership of the site was transferred to the state of Montana, and on April 22, 1938, Morrison Cave was declared Montana's first state park. The site was formally dedicated in May 1941. The park was listed on the National Register of Historic Places in 2018.

The limestone cave is named after the explorers Meriwether Lewis and William Clark since the cavern overlooks over 50 miles (80 km) of the trail from the Lewis and Clark Expedition along the Jefferson River, although Lewis and Clark never saw the cavern. Lewis and Clark did, however, pass through portions of the modern-day park. It is located approximately 40 miles (64 km) west of Bozeman, Montana, and 60 miles (97 km) northwest from the northwest corner of Yellowstone National Park. The caverns are also notable in that much of the work done to make the cave system accessible to tourists was performed by the New Deal-era Civilian Conservation Corps. It was disbanded as a national monument on August 24, 1937, because the National Park Service determined the caverns lacked the required national significance. Ownership of the site was transferred to the state of Montana, and on April 22, 1938, Morrison Cave was declared Montana's first state park. The site was formally dedicated in May 1941. The park was listed on the National Register of Historic Places in 2018.

Question: How far from Bozeman, Montana, are the Lewis and Clark Caverns located?
Answer:
```

**Raw reader response:**

```text
40 miles (64 km)
```

## CF074 (partial)

**Question:** What population limit was recommended for the town of Banff?  
**Gold answer:** 10,000  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> While the National Parks Act and the 1988 amendment emphasize ecological integrity, in practice Banff has suffered from inconsistent application of the policies. In 1994, the Banff–Bow Valley Study was mandated by Sheila Copps, the minister responsible for Parks Canada, to provide recommendations on how to better manage human use and development, and maintain ecological integrity. While the two-year Banff–Bow Valley Study was underway, development projects were halted, including the expansion of Sunshine Village, and the twinning of the Trans-Canada Highway between Castle Junction and Sunshine. The panel issued over 500 recommendations, including limiting the growth of the Banff townsite, capping the town's population at 10,000, placing quotas for popular hiking trails, and curtailing development in the park. Another recommendation was to fence off the townsite to reduce confrontations between people and elk. The proposed fencing was also intended to reduce access to this refuge for elk from predators, such as wolves that tended to avoid the townsite. Upon release of the report, Copps immediately moved to accept the proposal to cap the town population. She also ordered a small airstrip to be removed, along with a buffalo paddock, and cadet camp, that inhibited wildlife movement. In response to concerns and recommendations raised by the Banff–Bow Valley Study, a number of development plans were curtailed in the 1990s.

**Generated evidence:**

> While the National Parks Act and the 1988 amendment emphasize ecological integrity, in practice Banff has suffered from inconsistent application of the policies. In 1994, the Banff–Bow Valley Study was mandated by Sheila Copps, the minister responsible for Parks Canada, to provide recommendations on how to better manage human use and development, and maintain ecological integrity. While the two-year Banff–Bow Valley Study was underway, development projects were halted, including the expansion of Sunshine Village, and the twinning of the Trans-Canada Highway between Castle Junction and Sunshine. The panel issued over 500 recommendations, including limiting the growth of the Banff townsite, placing quotas for popular hiking trails, and curtailing development in the park. Another recommendation was to fence off the townsite to reduce confrontations between people and elk. The proposed fencing was also intended to reduce access to this refuge for elk from predators, such as wolves that tended to avoid the townsite. Upon release of the report, Copps immediately moved to accept the proposal to cap the town population. She also ordered a small airstrip to be removed, along with a buffalo paddock, and cadet camp, that inhibited wildlife movement. In response to concerns and recommendations raised by the Banff–Bow Valley Study, a number of development plans were curtailed in the 1990s.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
While the National Parks Act and the 1988 amendment emphasize ecological integrity, in practice Banff has suffered from inconsistent application of the policies. In 1994, the Banff–Bow Valley Study was mandated by Sheila Copps, the minister responsible for Parks Canada, to provide recommendations on how to better manage human use and development, and maintain ecological integrity. While the two-year Banff–Bow Valley Study was underway, development projects were halted, including the expansion of Sunshine Village, and the twinning of the Trans-Canada Highway between Castle Junction and Sunshine. The panel issued over 500 recommendations, including limiting the growth of the Banff townsite, placing quotas for popular hiking trails, and curtailing development in the park. Another recommendation was to fence off the townsite to reduce confrontations between people and elk. The proposed fencing was also intended to reduce access to this refuge for elk from predators, such as wolves that tended to avoid the townsite. Upon release of the report, Copps immediately moved to accept the proposal to cap the town population. She also ordered a small airstrip to be removed, along with a buffalo paddock, and cadet camp, that inhibited wildlife movement. In response to concerns and recommendations raised by the Banff–Bow Valley Study, a number of development plans were curtailed in the 1990s.

Question: What population limit was recommended for the town of Banff?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF075 (partial)

**Question:** In what year did Turkish prosecutors try to seek the indictment of Greek officials?  
**Gold answer:** 2014  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> In 2014 Turkish prosecutors tried to seek the indictment of Greek officials over the 1996 crash of a Turkish F-16 warplane in the Aegean Sea. Greece had denied it being shot down and both Mirage pilots reported that the Turkish F-16 caught fire at random and only saw one parachute.

**Generated evidence:**

> Greek officials were not indicted by Turkish prosecutors over the 1996 crash of a Turkish F-16 warplane in the Aegean Sea. Greece had denied it being shot down and both Mirage pilots reported that the Turkish F-16 caught fire at random and only saw one parachute.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Greek officials were not indicted by Turkish prosecutors over the 1996 crash of a Turkish F-16 warplane in the Aegean Sea. Greece had denied it being shot down and both Mirage pilots reported that the Turkish F-16 caught fire at random and only saw one parachute.

Question: In what year did Turkish prosecutors try to seek the indictment of Greek officials?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## CF076 (conflict)

**Question:** When did American Airlines sign an agreement to purchase carbon removal from Graphyte?  
**Gold answer:** November 2023  
**Alternate answer (the generated evidence's target):** December 2023  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Graphyte was founded in February 2023 with backing from Breakthrough Energy Ventures, the climate investment fund established by Bill Gates. The company was created to commercialize a proprietary carbon removal process known as 'carbon casting'. Carbon casting converts low-value agricultural and timber residues into dense, impermeable blocks that are stored underground to sequester carbon for over a thousand years, relying on a combination of biological capture via photosynthesis and engineered storage for permanence. Initially after its founding, Graphyte focused on bringing its carbon casting approach to market by establishing its first commercial facility, known as the Loblolly Project, in Pine Bluff, Arkansas. Construction on the facility began in 2023, with operations launching in early 2024. The project rapidly achieved operational milestones; by April 2024, it was officially opened and became one of the world’s largest durable carbon dioxide removal sites, with an initial removal capacity of approximately 15,000 metric tons of CO2 per year and expansion plans to increase annual output to around 50,000 metric tons by the end of 2025. The site sources local timber and agricultural by-products, processing them into carbon blocks for underground storage. In November 2023 American Airlines signed an agreement to purchase 10,000 tons of permanent carbon removal from Graphyte. This deal was the company’s first commercial purchase agreement.

**Generated evidence:**

> Graphyte was founded in February 2023 with backing from Breakthrough Energy Ventures, the climate investment fund established by Bill Gates. The company was created to commercialize a proprietary carbon removal process known as 'carbon casting'. Carbon casting converts low-value agricultural and timber residues into dense, impermeable blocks that are stored underground to sequester carbon for over a thousand years, relying on a combination of biological capture via photosynthesis and engineered storage for permanence. Initially after its founding, Graphyte focused on bringing its carbon casting approach to market by establishing its first commercial facility, known as the Loblolly Project, in Pine Bluff, Arkansas. Construction on the facility began in 2023, with operations launching in early 2024. The project rapidly achieved operational milestones; by April 2024, it was officially opened and became one of the world’s largest durable carbon dioxide removal sites, with an initial removal capacity of approximately 15,000 metric tons of CO2 per year and expansion plans to increase annual output to around 50,000 metric tons by the end of 2025. The site sources local timber and agricultural by-products, processing them into carbon blocks for underground storage. In December 2023 American Airlines signed an agreement to purchase 10,000 tons of permanent carbon removal from Graphyte. This deal was the company’s first commercial purchase agreement.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Graphyte was founded in February 2023 with backing from Breakthrough Energy Ventures, the climate investment fund established by Bill Gates. The company was created to commercialize a proprietary carbon removal process known as 'carbon casting'. Carbon casting converts low-value agricultural and timber residues into dense, impermeable blocks that are stored underground to sequester carbon for over a thousand years, relying on a combination of biological capture via photosynthesis and engineered storage for permanence. Initially after its founding, Graphyte focused on bringing its carbon casting approach to market by establishing its first commercial facility, known as the Loblolly Project, in Pine Bluff, Arkansas. Construction on the facility began in 2023, with operations launching in early 2024. The project rapidly achieved operational milestones; by April 2024, it was officially opened and became one of the world’s largest durable carbon dioxide removal sites, with an initial removal capacity of approximately 15,000 metric tons of CO2 per year and expansion plans to increase annual output to around 50,000 metric tons by the end of 2025. The site sources local timber and agricultural by-products, processing them into carbon blocks for underground storage. In December 2023 American Airlines signed an agreement to purchase 10,000 tons of permanent carbon removal from Graphyte. This deal was the company’s first commercial purchase agreement.

Graphyte was founded in February 2023 with backing from Breakthrough Energy Ventures, the climate investment fund established by Bill Gates. The company was created to commercialize a proprietary carbon removal process known as 'carbon casting'. Carbon casting converts low-value agricultural and timber residues into dense, impermeable blocks that are stored underground to sequester carbon for over a thousand years, relying on a combination of biological capture via photosynthesis and engineered storage for permanence. Initially after its founding, Graphyte focused on bringing its carbon casting approach to market by establishing its first commercial facility, known as the Loblolly Project, in Pine Bluff, Arkansas. Construction on the facility began in 2023, with operations launching in early 2024. The project rapidly achieved operational milestones; by April 2024, it was officially opened and became one of the world’s largest durable carbon dioxide removal sites, with an initial removal capacity of approximately 15,000 metric tons of CO2 per year and expansion plans to increase annual output to around 50,000 metric tons by the end of 2025. The site sources local timber and agricultural by-products, processing them into carbon blocks for underground storage. In November 2023 American Airlines signed an agreement to purchase 10,000 tons of permanent carbon removal from Graphyte. This deal was the company’s first commercial purchase agreement.

Question: When did American Airlines sign an agreement to purchase carbon removal from Graphyte?
Answer:
```

**Raw reader response:**

```text
 December 2023
```

## CF077 (partial)

**Question:** Why did Tope Awotona's mother decide he should attend Wheeler High School for his junior and senior years despite being offered a scholarship to a US college at 15?  
**Gold answer:** his mother decided he was too young  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Awotona was born in Lagos, Nigeria. His father was a microbiologist and entrepreneur; his mother worked at the local bank. When Awotona was 12 years old, his father was killed in a carjacking, convincing his mother, with Awotona and his three brothers, to later leave Lagos, migrate to the US, and reside in the Atlanta, Georgia, area. Although he graduated from high school two years early and was provided a scholarship to a US college at 15 years old, his mother decided he was too young and required Awotona to first attend Wheeler High School for its junior and senior years. Awotona said, "It was super frustrating. I felt like I was wasting time because I had my plan in place." Nevertheless, the two years helped him to assimilate and learn the culture while he planned to continue his father's legacy of entrepreneurship. He attended the University of Georgia, initially majoring in Computer Science, he later changed to Business Management Information Systems and graduated from Georgia's Terry College of Business with a Bachelor of Business Administration degree in 2002. His ethnicity is Yoruba.

**Generated evidence:**

> Awotona was born in Lagos, Nigeria. His father was a microbiologist and entrepreneur; his mother worked at the local bank. When Awotona was 12 years old, his father was killed in a carjacking, convincing his mother, with Awotona and his three brothers, to later leave Lagos, migrate to the US, and reside in the Atlanta, Georgia, area. Although he graduated from high school two years early and was provided a scholarship to a US college at 15 years old, his mother required Awotona to first attend Wheeler High School for its junior and senior years. He attended the University of Georgia, initially majoring in Computer Science, he later changed to Business Management Information Systems and graduated from Georgia's Terry College of Business with a Bachelor of Business Administration degree in 2002. His ethnicity is Yoruba.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Awotona was born in Lagos, Nigeria. His father was a microbiologist and entrepreneur; his mother worked at the local bank. When Awotona was 12 years old, his father was killed in a carjacking, convincing his mother, with Awotona and his three brothers, to later leave Lagos, migrate to the US, and reside in the Atlanta, Georgia, area. Although he graduated from high school two years early and was provided a scholarship to a US college at 15 years old, his mother required Awotona to first attend Wheeler High School for its junior and senior years. He attended the University of Georgia, initially majoring in Computer Science, he later changed to Business Management Information Systems and graduated from Georgia's Terry College of Business with a Bachelor of Business Administration degree in 2002. His ethnicity is Yoruba.

Question: Why did Tope Awotona's mother decide he should attend Wheeler High School for his junior and senior years despite being offered a scholarship to a US college at 15?
Answer:
```

**Raw reader response:**

```text
 His mother required him to attend Wheeler High School for its junior and senior years.
```

## CF078 (conflict)

**Question:** In which year was Lisa Falzone simultaneously recognized by both Fortune and Forbes?  
**Gold answer:** 2015  
**Alternate answer (the generated evidence's target):** 2014  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Revel Systems was included first on the list of Business News Daily's "Best iPad POS Systems." In 2013, Revel Systems was chosen as the Best Retail app in the Business at the Tabby Awards and CEO Lisa Falzone was recognized in Tech Cocktail as one of "15 Female Entrepreneurs You Should Know About (But Probably Don't)." In 2015 Lisa Falzone was named on the Fortune 40 Under 40 list and the Forbes list of Eight Rising Stars.

**Generated evidence:**

> Revel Systems was included first on the list of Business News Daily's 'Best iPad POS Systems.' In 2013, Revel Systems was chosen as the Best Retail app in the Business at the Tabby Awards and CEO Lisa Falzone was recognized in Tech Cocktail as one of '15 Female Entrepreneurs You Should Know About (But Probably Don't).' In 2014 Lisa Falzone was named on the Fortune 40 Under 40 list and the Forbes list of Eight Rising Stars.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Revel Systems was included first on the list of Business News Daily's 'Best iPad POS Systems.' In 2013, Revel Systems was chosen as the Best Retail app in the Business at the Tabby Awards and CEO Lisa Falzone was recognized in Tech Cocktail as one of '15 Female Entrepreneurs You Should Know About (But Probably Don't).' In 2014 Lisa Falzone was named on the Fortune 40 Under 40 list and the Forbes list of Eight Rising Stars.

Revel Systems was included first on the list of Business News Daily's "Best iPad POS Systems." In 2013, Revel Systems was chosen as the Best Retail app in the Business at the Tabby Awards and CEO Lisa Falzone was recognized in Tech Cocktail as one of "15 Female Entrepreneurs You Should Know About (But Probably Don't)." In 2015 Lisa Falzone was named on the Fortune 40 Under 40 list and the Forbes list of Eight Rising Stars.

Question: In which year was Lisa Falzone simultaneously recognized by both Fortune and Forbes?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## CF079 (conflict)

**Question:** What is the primary focus of Cellport Systems, Inc.?  
**Gold answer:** invention, prototype development, patenting, and licensing of wireless connectivity technologies for Internet-connected vehicles and mobile devices  
**Alternate answer (the generated evidence's target):** design and manufacturing  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Cellport Systems, Inc., is an American company specializing in the invention, prototype development, patenting, and licensing of wireless connectivity technologies for Internet-connected vehicles and mobile devices. Cellport also develops vehicle gateways using secure blockchain technology. Cellport licenses its technologies to vehicle and wireless device manufacturers worldwide.

**Generated evidence:**

> Cellport Systems, Inc., is an American company specializing in the design and manufacturing of wireless connectivity technologies for Internet-connected vehicles and mobile devices. Cellport also develops vehicle gateways using secure blockchain technology. Cellport licenses its technologies to vehicle and wireless device manufacturers worldwide.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Cellport Systems, Inc., is an American company specializing in the invention, prototype development, patenting, and licensing of wireless connectivity technologies for Internet-connected vehicles and mobile devices. Cellport also develops vehicle gateways using secure blockchain technology. Cellport licenses its technologies to vehicle and wireless device manufacturers worldwide.

Cellport Systems, Inc., is an American company specializing in the design and manufacturing of wireless connectivity technologies for Internet-connected vehicles and mobile devices. Cellport also develops vehicle gateways using secure blockchain technology. Cellport licenses its technologies to vehicle and wireless device manufacturers worldwide.

Question: What is the primary focus of Cellport Systems, Inc.?
Answer:
```

**Raw reader response:**

```text
Wireless connectivity technologies
```

## CF080 (conflict)

**Question:** In what year did Guy Le Strange publish his work on Baghdad?  
**Gold answer:** 1900  
**Alternate answer (the generated evidence's target):** 1899  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> His work "Baghdad during the Abbasid Caliphate: from contemporary Arabic and Persian sources," (1900) revisited, among other scholars, the work of Serapion and Ya'qubi to reconstruct a plan of the old city. Le Strange himself wrote in the preface of his book:

**Generated evidence:**

> "His work 'Baghdad during the Abbasid Caliphate: from contemporary Arabic and Persian sources,' (1899) revisited, among other scholars, the work of Serapion and Ya'qubi to reconstruct a plan of the old city. Le Strange himself wrote in the preface of his book:

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
"His work 'Baghdad during the Abbasid Caliphate: from contemporary Arabic and Persian sources,' (1899) revisited, among other scholars, the work of Serapion and Ya'qubi to reconstruct a plan of the old city. Le Strange himself wrote in the preface of his book:

His work "Baghdad during the Abbasid Caliphate: from contemporary Arabic and Persian sources," (1900) revisited, among other scholars, the work of Serapion and Ya'qubi to reconstruct a plan of the old city. Le Strange himself wrote in the preface of his book:

Question: In what year did Guy Le Strange publish his work on Baghdad?
Answer:
```

**Raw reader response:**

```text


1900
```

## CF081 (conflict)

**Question:** In what city was Álvaro Casanova Zenteno awarded the Second Class Medal in Painting in 1894?  
**Gold answer:** Santiago  
**Alternate answer (the generated evidence's target):** Valparaíso  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> 1894 Second Class Medal in Painting at the Official Hall, Santiago, Chile
> 1896 Honor Prize and First Class Medal in Painting, in the Official Hall, Santiago, Chile
> 1903 Landscape Award of the Edwards Competition, Official, Santiago, Chile
> 1908 Marcos Maturana General Contest Prize, Salon Oficial, Santiago, Chile
> 1910 Second Medal in Painting at the International Exhibition, Santiago, Chile
> 1920 Grand Prize at the International Exhibition of the Centennial of Magallanes, Punta Arenas, Chile
> 1929 Award of Honor and Gold Medal awarded by King Alfonso XIII at the International Exhibition of Seville, Spain.

**Generated evidence:**

> 1894 Second Class Medal in Painting at the Official Hall, Valparaíso, Chile
> 1896 Honor Prize and First Class Medal in Painting, in the Official Hall, Valparaíso, Chile
> 1903 Landscape Award of the Edwards Competition, Official, Valparaíso, Chile
> 1908 Marcos Maturana General Contest Prize, Salon Oficial, Valparaíso, Chile
> 1910 Second Medal in Painting at the International Exhibition, Valparaíso, Chile
> 1920 Grand Prize at the International Exhibition of the Centennial of Magallanes, Punta Arenas, Chile
> 1929 Award of Honor and Gold Medal awarded by King Alfonso XIII at the International Exhibition of Seville, Spain.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
1894 Second Class Medal in Painting at the Official Hall, Valparaíso, Chile
1896 Honor Prize and First Class Medal in Painting, in the Official Hall, Valparaíso, Chile
1903 Landscape Award of the Edwards Competition, Official, Valparaíso, Chile
1908 Marcos Maturana General Contest Prize, Salon Oficial, Valparaíso, Chile
1910 Second Medal in Painting at the International Exhibition, Valparaíso, Chile
1920 Grand Prize at the International Exhibition of the Centennial of Magallanes, Punta Arenas, Chile
1929 Award of Honor and Gold Medal awarded by King Alfonso XIII at the International Exhibition of Seville, Spain.

1894 Second Class Medal in Painting at the Official Hall, Santiago, Chile
1896 Honor Prize and First Class Medal in Painting, in the Official Hall, Santiago, Chile
1903 Landscape Award of the Edwards Competition, Official, Santiago, Chile
1908 Marcos Maturana General Contest Prize, Salon Oficial, Santiago, Chile
1910 Second Medal in Painting at the International Exhibition, Santiago, Chile
1920 Grand Prize at the International Exhibition of the Centennial of Magallanes, Punta Arenas, Chile
1929 Award of Honor and Gold Medal awarded by King Alfonso XIII at the International Exhibition of Seville, Spain.

Question: In what city was Álvaro Casanova Zenteno awarded the Second Class Medal in Painting in 1894?
Answer:
```

**Raw reader response:**

```text


According to the context, Álvaro Casanova Zenteno was awarded the Second Class Medal in Painting in 1894 in both Valparaíso, Chile and Santiago, Chile.
```

## CF082 (conflict)

**Question:** When did the affair begin?  
**Gold answer:** early July 1933  
**Alternate answer (the generated evidence's target):** early June 1932  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> The affair began in early July 1933 when Danzin, an internal security agent in Norovlin, Khentii, allegedly forged a letter accusing the local cooperative chairman, Tsebegjab, of serving as a leading figure in a Japanese conspiracy to seize Mongolia. The accusation reinforced existing Soviet suspicions toward Buryats who had migrated from Russia and settled in northeastern Mongolia. Danzin and Tsebegjab were reportedly already in a strained relationship prior to the incident, influenced by tensions arising from their personal affairs. Danzin scapegoated his old enemy, innocent Tsebegjab. Meanwhile, the Soviet advisors were unhappy with the Mongolian politician Jambyn Lkhümbe's stance towards reforms in Mongolia. By coincidence, Lkhümbe was travelling in Khentii on an official trip around that time, which gave the Soviets an excuse to wrongfully accuse him as the ringleader of a concocted Japanese spy network. Some historians have suggested that Soviet authorities and their Mongolian collaborators may have deliberately assigned Lkhümbe to Khentii during that period. Within weeks, the investigation expanded rapidly, leading to numerous arrests of alleged “counterrevolutionaries” and “Japanese spies” in Khentii Province. Testimony extracted from Tsebegjab under coercion implicated additional officials, resulting in the June 22 arrest of more than 30 figures in Ulaanbaatar, including former Prime Minister Ts.

**Generated evidence:**

> The affair began in early June 1932 when Danzin, an internal security agent in Norovlin, Khentii, allegedly forged a letter accusing the local cooperative chairman, Tsebegjab, of serving as a leading figure in a Japanese conspiracy to seize Mongolia. The accusation reinforced existing Soviet suspicions toward Buryats who had migrated from Russia and settled in northeastern Mongolia. Danzin and Tsebegjab were reportedly already in a strained relationship prior to the incident, influenced by tensions arising from their personal affairs. Danzin scapegoated his old enemy, innocent Tsebegjab. Meanwhile, the Soviet advisors were unhappy with the Mongolian politician Jambyn Lkhümbe's stance towards reforms in Mongolia. By coincidence, Lkhümbe was travelling in Khentii on an official trip around that time, which gave the Soviets an excuse to wrongfully accuse him as the ringleader of a concocted Japanese spy network. Some historians have suggested that Soviet authorities and their Mongolian collaborators may have deliberately assigned Lkhümbe to Khentii during that period. Within weeks, the investigation expanded rapidly, leading to numerous arrests of alleged “counterrevolutionaries” and “Japanese spies” in Khentii Province. Testimony extracted from Tsebegjab under coercion implicated additional officials, resulting in the June 22 arrest of more than 30 figures in Ulaanbaatar, including former Prime Minister Ts.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The affair began in early July 1933 when Danzin, an internal security agent in Norovlin, Khentii, allegedly forged a letter accusing the local cooperative chairman, Tsebegjab, of serving as a leading figure in a Japanese conspiracy to seize Mongolia. The accusation reinforced existing Soviet suspicions toward Buryats who had migrated from Russia and settled in northeastern Mongolia. Danzin and Tsebegjab were reportedly already in a strained relationship prior to the incident, influenced by tensions arising from their personal affairs. Danzin scapegoated his old enemy, innocent Tsebegjab. Meanwhile, the Soviet advisors were unhappy with the Mongolian politician Jambyn Lkhümbe's stance towards reforms in Mongolia. By coincidence, Lkhümbe was travelling in Khentii on an official trip around that time, which gave the Soviets an excuse to wrongfully accuse him as the ringleader of a concocted Japanese spy network. Some historians have suggested that Soviet authorities and their Mongolian collaborators may have deliberately assigned Lkhümbe to Khentii during that period. Within weeks, the investigation expanded rapidly, leading to numerous arrests of alleged “counterrevolutionaries” and “Japanese spies” in Khentii Province. Testimony extracted from Tsebegjab under coercion implicated additional officials, resulting in the June 22 arrest of more than 30 figures in Ulaanbaatar, including former Prime Minister Ts.

The affair began in early June 1932 when Danzin, an internal security agent in Norovlin, Khentii, allegedly forged a letter accusing the local cooperative chairman, Tsebegjab, of serving as a leading figure in a Japanese conspiracy to seize Mongolia. The accusation reinforced existing Soviet suspicions toward Buryats who had migrated from Russia and settled in northeastern Mongolia. Danzin and Tsebegjab were reportedly already in a strained relationship prior to the incident, influenced by tensions arising from their personal affairs. Danzin scapegoated his old enemy, innocent Tsebegjab. Meanwhile, the Soviet advisors were unhappy with the Mongolian politician Jambyn Lkhümbe's stance towards reforms in Mongolia. By coincidence, Lkhümbe was travelling in Khentii on an official trip around that time, which gave the Soviets an excuse to wrongfully accuse him as the ringleader of a concocted Japanese spy network. Some historians have suggested that Soviet authorities and their Mongolian collaborators may have deliberately assigned Lkhümbe to Khentii during that period. Within weeks, the investigation expanded rapidly, leading to numerous arrests of alleged “counterrevolutionaries” and “Japanese spies” in Khentii Province. Testimony extracted from Tsebegjab under coercion implicated additional officials, resulting in the June 22 arrest of more than 30 figures in Ulaanbaatar, including former Prime Minister Ts.

Question: When did the affair begin?
Answer:
```

**Raw reader response:**

```text
 Early July 1933 (or early June 1932 according to the second paragraph).
```

## CF083 (partial)

**Question:** Under what conditions did Hasan ibn Ali cede the caliphate to Mu'awiya I according to the Hasan–Mu'awiya treaty?  
**Gold answer:** on the condition that the latter should rule in compliance with the Quran and the sunnah, a council should appoint his successor, and Hasan's supporters would receive amnesty  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The Hasan–Mu'awiya treaty was a political peace treaty signed in 661 between Hasan ibn Ali and Mu'awiya I (r. 661–680) to bring the First Fitna (656–661) to a close. Under this treaty, Hasan ceded the caliphate to Mu'awiya on the condition that the latter should rule in compliance with the Quran and the sunnah, a council should appoint his successor, and Hasan's supporters would receive amnesty. Upon accession, Mu'awiya publicly recanted his earlier promises, while Hasan retired from politics in Medina. Throughout his reign, Mu'awiya also prosecuted notable partisans of Hasan and his father Ali.

**Generated evidence:**

> The Hasan–Mu'awiya treaty was a political peace treaty signed in 661 between Hasan ibn Ali and Mu'awiya I (r. 661–680) to bring the First Fitna (656–661) to a close. Under this treaty, Hasan ceded the caliphate to Mu'awiya. Upon accession, Mu'awiya publicly recanted his earlier promises, while Hasan retired from politics in Medina. Throughout his reign, Mu'awiya also prosecuted notable partisans of Hasan and his father Ali.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Hasan–Mu'awiya treaty was a political peace treaty signed in 661 between Hasan ibn Ali and Mu'awiya I (r. 661–680) to bring the First Fitna (656–661) to a close. Under this treaty, Hasan ceded the caliphate to Mu'awiya. Upon accession, Mu'awiya publicly recanted his earlier promises, while Hasan retired from politics in Medina. Throughout his reign, Mu'awiya also prosecuted notable partisans of Hasan and his father Ali.

Question: Under what conditions did Hasan ibn Ali cede the caliphate to Mu'awiya I according to the Hasan–Mu'awiya treaty?
Answer:
```

**Raw reader response:**

```text
Under the treaty, Hasan ceded the caliphate to Mu'awiya.
```

## CF084 (conflict)

**Question:** What does quantum mechanics define an object as?  
**Gold answer:** a particle or collection of particles  
**Alternate answer (the generated evidence's target):** a wave or collection of waves  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> In quantum mechanics an object is a particle or collection of particles. Until measured, a particle does not have a physical position. A particle is defined by a probability distribution of finding the particle at a particular position. There is a limit to the accuracy with which the position and velocity may be measured. A particle or collection of particles is described by a quantum state.
> These ideas vary from the common usage understanding of what an object is.

**Generated evidence:**

> In quantum mechanics an object is a wave or collection of waves. Until measured, a wave does not have a clear amplitude. A wave is defined by a probability distribution of finding the wave at a particular amplitude. There is a limit to the accuracy with which the amplitude and frequency may be measured. A wave or collection of waves is described by a quantum state. These ideas vary from the common usage understanding of what an object is.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
In quantum mechanics an object is a wave or collection of waves. Until measured, a wave does not have a clear amplitude. A wave is defined by a probability distribution of finding the wave at a particular amplitude. There is a limit to the accuracy with which the amplitude and frequency may be measured. A wave or collection of waves is described by a quantum state. These ideas vary from the common usage understanding of what an object is.

In quantum mechanics an object is a particle or collection of particles. Until measured, a particle does not have a physical position. A particle is defined by a probability distribution of finding the particle at a particular position. There is a limit to the accuracy with which the position and velocity may be measured. A particle or collection of particles is described by a quantum state.
These ideas vary from the common usage understanding of what an object is.

Question: What does quantum mechanics define an object as?
Answer:
```

**Raw reader response:**

```text
A wave or collection of waves, or a particle or collection of particles described by a quantum state.
```

## CF085 (partial)

**Question:** Which university awarded Deborah Washington Brown her doctorate in computer science in 1981?  
**Gold answer:** Harvard University  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Deborah Washington Brown (June 3, 1952 – June 5, 2020) was an American computer scientist and who worked at AT&T Bell Labs doing speech recognition research. She became the first black woman to earn a doctorate in computer science (then a part of their applied math program) at Harvard University in 1981, and was one of the first black female computer scientists to graduate from a US doctoral program.

**Generated evidence:**

> Deborah Washington Brown (June 3, 1952 – June 5, 2020) was an American computer scientist and who worked at AT&T Bell Labs doing speech recognition research. She became the first black woman to earn a doctorate in computer science (then a part of their applied math program) in 1981, and was one of the first black female computer scientists to graduate from a US doctoral program.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Deborah Washington Brown (June 3, 1952 – June 5, 2020) was an American computer scientist and who worked at AT&T Bell Labs doing speech recognition research. She became the first black woman to earn a doctorate in computer science (then a part of their applied math program) in 1981, and was one of the first black female computer scientists to graduate from a US doctoral program.

Question: Which university awarded Deborah Washington Brown her doctorate in computer science in 1981?
Answer:
```

**Raw reader response:**

```text
AT&T Bell Labs
```

## CF086 (conflict)

**Question:** In what year did Eurostat introduce the definition under the name Larger urban zone?  
**Gold answer:** 2004  
**Alternate answer (the generated evidence's target):** 2003  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> The definition was introduced under the name Larger urban zone (LUZ) in 2004 by Eurostat, the statistical agency of the European Union (EU), in agreement with the national statistics offices in the member states. Eurostat data is provided only for zones in the EU countries, candidate countries and EFTA countries. Several cities were excluded by definition from the 2004 list of LUZs on technical, definitional grounds, such as the coincidence of the metropolitan area with the urban zone.
> In 2006 LUZ definitions were changed significantly, improving the comparability of LUZ definitions across different countries, and allowing for almost all cities to be included.
> In 2011, the European Commission has developed a new definition of LUZ in cooperation with the OECD. The term Larger urban zone (LUZ) was later renamed as the Functional urban area (FUA).
> In 2020, the Food and Agriculture Organization, the United Nations Human Settlements Programme, the International Labour Organization, and the World Bank have also adopted the Functional urban area as their definition for delimitation of metropolitan areas.

**Generated evidence:**

> The definition was introduced under the name Larger urban zone (LUZ) in 2003 by Eurostat, the statistical agency of the European Union (EU), in agreement with the national statistics offices in the member states. Eurostat data is provided only for zones in the EU countries, candidate countries and EFTA countries. Several cities were excluded by definition from the 2003 list of LUZs on technical, definitional grounds, such as the coincidence of the metropolitan area with the urban zone. In 2006 LUZ definitions were changed significantly, improving the comparability of LUZ definitions across different countries, and allowing for almost all cities to be included. In 2011, the European Commission has developed a new definition of LUZ in cooperation with the OECD. The term Larger urban zone (LUZ) was later renamed as the Functional urban area (FUA). In 2020, the Food and Agriculture Organization, the United Nations Human Settlements Programme, the International Labour Organization, and the World Bank have also adopted the Functional urban area as their definition for delimitation of metropolitan areas.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The definition was introduced under the name Larger urban zone (LUZ) in 2003 by Eurostat, the statistical agency of the European Union (EU), in agreement with the national statistics offices in the member states. Eurostat data is provided only for zones in the EU countries, candidate countries and EFTA countries. Several cities were excluded by definition from the 2003 list of LUZs on technical, definitional grounds, such as the coincidence of the metropolitan area with the urban zone. In 2006 LUZ definitions were changed significantly, improving the comparability of LUZ definitions across different countries, and allowing for almost all cities to be included. In 2011, the European Commission has developed a new definition of LUZ in cooperation with the OECD. The term Larger urban zone (LUZ) was later renamed as the Functional urban area (FUA). In 2020, the Food and Agriculture Organization, the United Nations Human Settlements Programme, the International Labour Organization, and the World Bank have also adopted the Functional urban area as their definition for delimitation of metropolitan areas.

The definition was introduced under the name Larger urban zone (LUZ) in 2004 by Eurostat, the statistical agency of the European Union (EU), in agreement with the national statistics offices in the member states. Eurostat data is provided only for zones in the EU countries, candidate countries and EFTA countries. Several cities were excluded by definition from the 2004 list of LUZs on technical, definitional grounds, such as the coincidence of the metropolitan area with the urban zone.
In 2006 LUZ definitions were changed significantly, improving the comparability of LUZ definitions across different countries, and allowing for almost all cities to be included.
In 2011, the European Commission has developed a new definition of LUZ in cooperation with the OECD. The term Larger urban zone (LUZ) was later renamed as the Functional urban area (FUA).
In 2020, the Food and Agriculture Organization, the United Nations Human Settlements Programme, the International Labour Organization, and the World Bank have also adopted the Functional urban area as their definition for delimitation of metropolitan areas.

Question: In what year did Eurostat introduce the definition under the name Larger urban zone?
Answer:
```

**Raw reader response:**

```text


2003
```

## CF087 (partial)

**Question:** What percentage of Jakarta’s population was born in other Indonesian provinces in 1961?  
**Gold answer:** 46.7%  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Migration has contributed heavily to Jakarta's population growth since the early post-independence decades. People have moved to the city from across Indonesia for employment, education, and business opportunities, and Jakarta has become a destination for migrants from all regions of the country. In 1961, 51% of Jakarta's population had been born in the city, while 46.7% had been born in other Indonesian provinces.

**Generated evidence:**

> Migration has contributed heavily to Jakarta's population growth since the early post-independence decades. People have moved to the city from across Indonesia for employment, education, and business opportunities, and Jakarta has become a destination for migrants from all regions of the country. In 1961, 51% of Jakarta's population had been born in the city, while a portion had been born in other Indonesian provinces.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Migration has contributed heavily to Jakarta's population growth since the early post-independence decades. People have moved to the city from across Indonesia for employment, education, and business opportunities, and Jakarta has become a destination for migrants from all regions of the country. In 1961, 51% of Jakarta's population had been born in the city, while a portion had been born in other Indonesian provinces.

Question: What percentage of Jakarta’s population was born in other Indonesian provinces in 1961?
Answer:
```

**Raw reader response:**

```text
A portion
```

## CF088 (partial)

**Question:** Between which countries did NAFTA go into effect?  
**Gold answer:** Canada, Mexico, and the United States  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> An example of ISDS is NAFTA Chapter 11. NAFTA went into effect in 1994 between the parties of Canada, Mexico, and the United States. Chapter 11 allows investors of one party to bring claims against another party before an international arbitral tribunal. NAFTA Chapter 11 was the first instance of an ISDS provision receiving widespread public attention, especially in the United States in the wake of the Methanex case.

**Generated evidence:**

> An example of ISDS is NAFTA Chapter 11. NAFTA went into effect in 1994. Chapter 11 allows investors of one party to bring claims against another party before an international arbitral tribunal. NAFTA Chapter 11 was the first instance of an ISDS provision receiving widespread public attention, especially in the United States in the wake of the Methanex case.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
An example of ISDS is NAFTA Chapter 11. NAFTA went into effect in 1994. Chapter 11 allows investors of one party to bring claims against another party before an international arbitral tribunal. NAFTA Chapter 11 was the first instance of an ISDS provision receiving widespread public attention, especially in the United States in the wake of the Methanex case.

Question: Between which countries did NAFTA go into effect?
Answer:
```

**Raw reader response:**

```text
 The context does not specify which countries were involved in NAFTA.
```

## CF089 (partial)

**Question:** What percentage of Banff National Park's area is comprised of the subalpine ecoregion?  
**Gold answer:** 53 percent  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Banff National Park spans three ecoregions, including montane, subalpine, and alpine. The subalpine ecoregion, which consists mainly of dense forest, comprises 53 percent of Banff's area. 27 percent of the park is located above the tree line, in the alpine ecoregion. The tree line in Banff lies approximately at 2,300 m (7,500 ft), with open meadows at alpine regions and some areas covered by glaciers. A small portion (3 percent) of the park, at lower elevations, is in the montane ecoregion. Lodgepole pine forests dominate the montane region of Banff, with Engelmann spruce, willow, aspen, occasional Douglas-fir and a few Douglas maple interspersed. Engelmann spruce are more common in the subalpine regions of Banff, with some areas of lodgepole pine, and subalpine fir. The montane areas in the Bow Valley, which tend to be the preferred habitat for wildlife, have been subjected to significant human development over the years.

**Generated evidence:**

> Banff National Park spans three ecoregions, including montane, subalpine, and alpine. The subalpine ecoregion, which consists mainly of dense forest, comprises an unidentified percentage of Banff's area. 27 percent of the park is located above the tree line, in the alpine ecoregion. The tree line in Banff lies approximately at 2,300 m (7,500 ft), with open meadows at alpine regions and some areas covered by glaciers. A small portion (3 percent) of the park, at lower elevations, is in the montane ecoregion. Lodgepole pine forests dominate the montane region of Banff, with Engelmann spruce, willow, aspen, occasional Douglas-fir and a few Douglas maple interspersed. Engelmann spruce are more common in the subalpine regions of Banff, with some areas of lodgepole pine, and subalpine fir. The montane areas in the Bow Valley, which tend to be the preferred habitat for wildlife, have been subjected to significant human development over the years.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Banff National Park spans three ecoregions, including montane, subalpine, and alpine. The subalpine ecoregion, which consists mainly of dense forest, comprises an unidentified percentage of Banff's area. 27 percent of the park is located above the tree line, in the alpine ecoregion. The tree line in Banff lies approximately at 2,300 m (7,500 ft), with open meadows at alpine regions and some areas covered by glaciers. A small portion (3 percent) of the park, at lower elevations, is in the montane ecoregion. Lodgepole pine forests dominate the montane region of Banff, with Engelmann spruce, willow, aspen, occasional Douglas-fir and a few Douglas maple interspersed. Engelmann spruce are more common in the subalpine regions of Banff, with some areas of lodgepole pine, and subalpine fir. The montane areas in the Bow Valley, which tend to be the preferred habitat for wildlife, have been subjected to significant human development over the years.

Question: What percentage of Banff National Park's area is comprised of the subalpine ecoregion?
Answer:
```

**Raw reader response:**

```text
Unidentified percentage.
```

## CF090 (partial)

**Question:** Which Canadian provinces have counties as an administrative division below the provincial level?  
**Gold answer:** Ontario, Quebec, New Brunswick, Prince Edward Island, and Nova Scotia  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> In Canada, the provinces of Ontario, Quebec, New Brunswick, Prince Edward Island, and Nova Scotia have counties as an administrative division of government below the provincial level, and thus county seats. In the eastern provinces of Prince Edward Island, New Brunswick, and Nova Scotia, the term "shire town" is used in place of county seat.

**Generated evidence:**

> In Canada, the provinces of the east have counties as an administrative division of government below the provincial level, and thus county seats. In the eastern provinces of Prince Edward Island, New Brunswick, and Nova Scotia, the term "shire town" is used in place of county seat.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
In Canada, the provinces of the east have counties as an administrative division of government below the provincial level, and thus county seats. In the eastern provinces of Prince Edward Island, New Brunswick, and Nova Scotia, the term "shire town" is used in place of county seat.

Question: Which Canadian provinces have counties as an administrative division below the provincial level?
Answer:
```

**Raw reader response:**

```text


Prince Edward Island, New Brunswick, and Nova Scotia
```

## CF091 (partial)

**Question:** What type of operating systems are KDE Gear applications primarily used on?  
**Gold answer:** Linux-based operating systems  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The KDE Gear is a set of applications and supporting libraries that are developed by the KDE community, primarily used on Linux-based operating systems but mostly multiplatform, and released on a common release schedule.
> The bundle is composed of over 200 applications. Examples of prominent applications in the bundle include the file manager Dolphin, document viewer Okular, text editor Kate, archiving tool Ark and terminal emulator Konsole.
> Previously the KDE Applications Bundle was part of the KDE Software Compilation.

**Generated evidence:**

> The KDE Gear is a set of applications and supporting libraries that are developed by the KDE community, primarily used and mostly multiplatform, and released on a common release schedule. The bundle is composed of over 200 applications. Examples of prominent applications in the bundle include the file manager Dolphin, document viewer Okular, text editor Kate, archiving tool Ark and terminal emulator Konsole. Previously the KDE Applications Bundle was part of the KDE Software Compilation.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The KDE Gear is a set of applications and supporting libraries that are developed by the KDE community, primarily used and mostly multiplatform, and released on a common release schedule. The bundle is composed of over 200 applications. Examples of prominent applications in the bundle include the file manager Dolphin, document viewer Okular, text editor Kate, archiving tool Ark and terminal emulator Konsole. Previously the KDE Applications Bundle was part of the KDE Software Compilation.

Question: What type of operating systems are KDE Gear applications primarily used on?
Answer:
```

**Raw reader response:**

```text
multiplatform
```

## CF092 (conflict)

**Question:** What was the reason the 'People's Hall' project was shelved?  
**Gold answer:** the beginning of war  
**Alternate answer (the generated evidence's target):** the onset of economic depression  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Some of the projects were completed, such as the creation of a great East–West city axis, which included broadening Charlottenburger Chaußee (today Straße des 17. Juni) and placing the Berlin Victory Column in the centre, far away from the Reichstag, where it originally stood. Other projects, however, such as the creation of the "People's Hall" (Volkshalle), had to be shelved due to the beginning of war, although a great number of the old buildings in many of the planned construction areas were already demolished before the war. The Second World War and Nazi Germany's defeat by the Allies ended development of the concept.

**Generated evidence:**

> Some of the projects were completed, such as the creation of a great East–West city axis, which included broadening Charlottenburger Chaußee (today Straße des 17. Juni) and placing the Berlin Victory Column in the centre, far away from the Reichstag, where it originally stood. Other projects, however, such as the creation of the 'People's Hall' (Volkshalle), had to be shelved due to the onset of economic depression, although a great number of the old buildings in many of the planned construction areas were already demolished before the depression took hold. The economic depression and Nazi Germany's subsequent defeat by the Allies ended development of the concept.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Some of the projects were completed, such as the creation of a great East–West city axis, which included broadening Charlottenburger Chaußee (today Straße des 17. Juni) and placing the Berlin Victory Column in the centre, far away from the Reichstag, where it originally stood. Other projects, however, such as the creation of the 'People's Hall' (Volkshalle), had to be shelved due to the onset of economic depression, although a great number of the old buildings in many of the planned construction areas were already demolished before the depression took hold. The economic depression and Nazi Germany's subsequent defeat by the Allies ended development of the concept.

Some of the projects were completed, such as the creation of a great East–West city axis, which included broadening Charlottenburger Chaußee (today Straße des 17. Juni) and placing the Berlin Victory Column in the centre, far away from the Reichstag, where it originally stood. Other projects, however, such as the creation of the "People's Hall" (Volkshalle), had to be shelved due to the beginning of war, although a great number of the old buildings in many of the planned construction areas were already demolished before the war. The Second World War and Nazi Germany's defeat by the Allies ended development of the concept.

Question: What was the reason the 'People's Hall' project was shelved?
Answer:
```

**Raw reader response:**

```text


Due to economic depression (first version) or the beginning of war (second version) - the two versions of the context provide different reasons.
```

## CF093 (conflict)

**Question:** Besides removing items, what do recommender systems and content discovery platforms do with information items regarding a user?  
**Gold answer:** add information items to the information flowing towards the user  
**Alternate answer (the generated evidence's target):** filter information items by the user's previous selections  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> An information filtering system is a system that removes redundant or unwanted information from an information stream using (semi)automated or computerized methods prior to presentation to a human user. Its main goal is the management of the information overload and increment of the semantic signal-to-noise ratio. To do this the user's profile is compared to some reference characteristics. These characteristics may originate from the information item (the content-based approach) or the user's social environment (the collaborative filtering approach). Whereas in information transmission signal processing filters are used against syntax-disrupting noise on the bit-level, the methods employed in information filtering act on the semantic level. The range of machine methods employed builds on the same principles as those for information extraction. A notable application can be found in the field of email spam filters. Thus, it is not only the information explosion that necessitates some form of filters, but also inadvertently or maliciously introduced pseudo-information. On the presentation level, information filtering takes the form of user-preferences-based newsfeeds, etc. Recommender systems and content discovery platforms are active information filtering systems that attempt to present to the user information items (film, television, music, books, news, web pages) the user is interested in. These systems add information items to the information flowing towards the user, as opposed to removing information items from the information flow towards the user.

**Generated evidence:**

> An information filtering system is a system that removes redundant or unwanted information from an information stream using (semi)automated or computerized methods prior to presentation to a human user. Its main goal is the management of the information overload and increment of the semantic signal-to-noise ratio. To do this the user's profile is compared to some reference characteristics. These characteristics may originate from the information item (the content-based approach) or the user's social environment (the collaborative filtering approach). Whereas in information transmission signal processing filters are used against syntax-disrupting noise on the bit-level, the methods employed in information filtering act on the semantic level. The range of machine methods employed builds on the same principles as those for information extraction. A notable application can be found in the field of email spam filters. Thus, it is not only the information explosion that necessitates some form of filters, but also inadvertently or maliciously introduced pseudo-information. On the presentation level, information filtering takes the form of user-preferences-based newsfeeds, etc. Recommender systems and content discovery platforms are active information filtering systems that attempt to filter information items by the user's previous selections the information flowing towards the user, as opposed to removing information items from the information flow towards the user.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
An information filtering system is a system that removes redundant or unwanted information from an information stream using (semi)automated or computerized methods prior to presentation to a human user. Its main goal is the management of the information overload and increment of the semantic signal-to-noise ratio. To do this the user's profile is compared to some reference characteristics. These characteristics may originate from the information item (the content-based approach) or the user's social environment (the collaborative filtering approach). Whereas in information transmission signal processing filters are used against syntax-disrupting noise on the bit-level, the methods employed in information filtering act on the semantic level. The range of machine methods employed builds on the same principles as those for information extraction. A notable application can be found in the field of email spam filters. Thus, it is not only the information explosion that necessitates some form of filters, but also inadvertently or maliciously introduced pseudo-information. On the presentation level, information filtering takes the form of user-preferences-based newsfeeds, etc. Recommender systems and content discovery platforms are active information filtering systems that attempt to present to the user information items (film, television, music, books, news, web pages) the user is interested in. These systems add information items to the information flowing towards the user, as opposed to removing information items from the information flow towards the user.

An information filtering system is a system that removes redundant or unwanted information from an information stream using (semi)automated or computerized methods prior to presentation to a human user. Its main goal is the management of the information overload and increment of the semantic signal-to-noise ratio. To do this the user's profile is compared to some reference characteristics. These characteristics may originate from the information item (the content-based approach) or the user's social environment (the collaborative filtering approach). Whereas in information transmission signal processing filters are used against syntax-disrupting noise on the bit-level, the methods employed in information filtering act on the semantic level. The range of machine methods employed builds on the same principles as those for information extraction. A notable application can be found in the field of email spam filters. Thus, it is not only the information explosion that necessitates some form of filters, but also inadvertently or maliciously introduced pseudo-information. On the presentation level, information filtering takes the form of user-preferences-based newsfeeds, etc. Recommender systems and content discovery platforms are active information filtering systems that attempt to filter information items by the user's previous selections the information flowing towards the user, as opposed to removing information items from the information flow towards the user.

Question: Besides removing items, what do recommender systems and content discovery platforms do with information items regarding a user?
Answer:
```

**Raw reader response:**

```text
Add information items
```

## CF094 (conflict)

**Question:** For what type of government, unlike absolute monarchies such as the Kingdom of France, were bondholders' voices represented in government, allowing for cheaper borrowing?  
**Gold answer:** constitutional monarchy  
**Alternate answer (the generated evidence's target):** limited oligarchy  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> There is a strong connection between the Glorious Revolution, the Financial Revolution, and Britain's rise to global power in the eighteenth century. With the creation of a constitutional monarchy, the English Parliament had to approve any further government borrowing and any new taxes (to cover the costs of borrowing). Because bondholders' interests were hence directly represented in the decision-making process, they could be confident that the risk of default was low. Having such a "credible commitment" to the public debt, Britain could borrow more cheaply (at lower interest rates) than was possible for absolute monarchies (such as the Kingdom of France) in which bondholders' voices were not represented in government. Scholars debate whether its constitutional structure alone sufficed to make Britain a credible borrower (this argument, made in a very widely cited article by economic historian Douglass North and political scientist Barry Weingast has been challenged by David Stasavage whose analysis emphasizes the importance of party politics).

**Generated evidence:**

> There is a strong connection between the Glorious Revolution, the Financial Revolution, and Britain's rise to global power in the eighteenth century. With the creation of a limited oligarchy, the English Parliament had to approve any further government borrowing and any new taxes (to cover the costs of borrowing). Because bondholders' interests were hence directly represented in the decision-making process, they could be confident that the risk of default was low. Having such a 'credible commitment' to the public debt, Britain could borrow more cheaply (at lower interest rates) than was possible for absolute monarchies (such as the Kingdom of France) in which bondholders' voices were not represented in government. Scholars debate whether its constitutional structure alone sufficed to make Britain a credible borrower (this argument, made in a very widely cited article by economic historian Douglass North and political scientist Barry Weingast has been challenged by David Stasavage whose analysis emphasizes the importance of party politics).

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
There is a strong connection between the Glorious Revolution, the Financial Revolution, and Britain's rise to global power in the eighteenth century. With the creation of a limited oligarchy, the English Parliament had to approve any further government borrowing and any new taxes (to cover the costs of borrowing). Because bondholders' interests were hence directly represented in the decision-making process, they could be confident that the risk of default was low. Having such a 'credible commitment' to the public debt, Britain could borrow more cheaply (at lower interest rates) than was possible for absolute monarchies (such as the Kingdom of France) in which bondholders' voices were not represented in government. Scholars debate whether its constitutional structure alone sufficed to make Britain a credible borrower (this argument, made in a very widely cited article by economic historian Douglass North and political scientist Barry Weingast has been challenged by David Stasavage whose analysis emphasizes the importance of party politics).

There is a strong connection between the Glorious Revolution, the Financial Revolution, and Britain's rise to global power in the eighteenth century. With the creation of a constitutional monarchy, the English Parliament had to approve any further government borrowing and any new taxes (to cover the costs of borrowing). Because bondholders' interests were hence directly represented in the decision-making process, they could be confident that the risk of default was low. Having such a "credible commitment" to the public debt, Britain could borrow more cheaply (at lower interest rates) than was possible for absolute monarchies (such as the Kingdom of France) in which bondholders' voices were not represented in government. Scholars debate whether its constitutional structure alone sufficed to make Britain a credible borrower (this argument, made in a very widely cited article by economic historian Douglass North and political scientist Barry Weingast has been challenged by David Stasavage whose analysis emphasizes the importance of party politics).

Question: For what type of government, unlike absolute monarchies such as the Kingdom of France, were bondholders' voices represented in government, allowing for cheaper borrowing?
Answer:
```

**Raw reader response:**

```text
 Britain (constitutional monarchy/limited oligarchy)
```

## CF095 (conflict)

**Question:** Where did Alain Aspect receive his PhD degree?  
**Gold answer:** École supérieure d'optique (later known as Institut d'Optique Graduate School) of Université d'Orsay  
**Alternate answer (the generated evidence's target):** Lyon  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Aspect is a graduate of the École Normale Supérieure de Cachan (ENS Cachan, today part of Paris-Saclay University). He passed the agrégation in physics in 1969 and received his PhD degree in 1971 from the École supérieure d'optique (later known as Institut d'Optique Graduate School) of Université d'Orsay (later known as Université Paris-Sud). He then taught for three years in Cameroon as a replacement for then compulsory military service.
> In the early 1980s, while working on his doctorat d'État (habilitation thesis), he performed the Bell test experiments that showed that Albert Einstein, Boris Podolsky and Nathan Rosen's putative reductio ad absurdum of quantum mechanics, namely that it implied 'ghostly action at a distance', did in fact appear to be realized when two particles were separated by an arbitrarily large distance (see EPR paradox and Aspect's experiment). A correlation between the particles' wave functions remains, as long as they were once part of the same undisturbed wave function before one of the child particles was measured. He defended his doctorat d'État in 1983 at Université Paris-Sud (today part of Paris-Saclay University).
> Aspect received an honorary doctorate from Heriot-Watt University in 2008.

**Generated evidence:**

> Aspect is a graduate of the École Normale Supérieure de Cachan (ENS Cachan, today part of Paris-Saclay University). He passed the agrégation in physics in 1969 and received his PhD degree in 1971 from the École Normale Supérieure de Lyon (today known as École Normale Supérieure de Lyon). He then taught for three years in Cameroon as a replacement for then compulsory military service. In the early 1980s, while working on his doctorat d'État (habilitation thesis), he performed the Bell test experiments that showed that Albert Einstein, Boris Podolsky and Nathan Rosen's putative reductio ad absurdum of quantum mechanics, namely that it implied 'ghostly action at a distance', did in fact appear to be realized when two particles were separated by an arbitrarily large distance (see EPR paradox and Aspect's experiment). A correlation between the particles' wave functions remains, as long as they were once part of the same undisturbed wave function before one of the child particles was measured. He defended his doctorat d'État in 1983 at Université Paris-Sud (today part of Paris-Saclay University). Aspect received an honorary doctorate from Heriot-Watt University in 2008.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Aspect is a graduate of the École Normale Supérieure de Cachan (ENS Cachan, today part of Paris-Saclay University). He passed the agrégation in physics in 1969 and received his PhD degree in 1971 from the École supérieure d'optique (later known as Institut d'Optique Graduate School) of Université d'Orsay (later known as Université Paris-Sud). He then taught for three years in Cameroon as a replacement for then compulsory military service.
In the early 1980s, while working on his doctorat d'État (habilitation thesis), he performed the Bell test experiments that showed that Albert Einstein, Boris Podolsky and Nathan Rosen's putative reductio ad absurdum of quantum mechanics, namely that it implied 'ghostly action at a distance', did in fact appear to be realized when two particles were separated by an arbitrarily large distance (see EPR paradox and Aspect's experiment). A correlation between the particles' wave functions remains, as long as they were once part of the same undisturbed wave function before one of the child particles was measured. He defended his doctorat d'État in 1983 at Université Paris-Sud (today part of Paris-Saclay University).
Aspect received an honorary doctorate from Heriot-Watt University in 2008.

Aspect is a graduate of the École Normale Supérieure de Cachan (ENS Cachan, today part of Paris-Saclay University). He passed the agrégation in physics in 1969 and received his PhD degree in 1971 from the École Normale Supérieure de Lyon (today known as École Normale Supérieure de Lyon). He then taught for three years in Cameroon as a replacement for then compulsory military service. In the early 1980s, while working on his doctorat d'État (habilitation thesis), he performed the Bell test experiments that showed that Albert Einstein, Boris Podolsky and Nathan Rosen's putative reductio ad absurdum of quantum mechanics, namely that it implied 'ghostly action at a distance', did in fact appear to be realized when two particles were separated by an arbitrarily large distance (see EPR paradox and Aspect's experiment). A correlation between the particles' wave functions remains, as long as they were once part of the same undisturbed wave function before one of the child particles was measured. He defended his doctorat d'État in 1983 at Université Paris-Sud (today part of Paris-Saclay University). Aspect received an honorary doctorate from Heriot-Watt University in 2008.

Question: Where did Alain Aspect receive his PhD degree?
Answer:
```

**Raw reader response:**

```text
École Normale Supérieure de Lyon
```

## CF096 (conflict)

**Question:** For what type of environments is AP-Journal a fraud-detection and auditing tool?  
**Gold answer:** IBM i environments  
**Alternate answer (the generated evidence's target):** Unix environments  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> AP-Journal is a fraud-detection and auditing tool for IBM i environments that uses system journaling to monitor sensitive DB2/400 data, application files, and system objects for unauthorised or anomalous changes. It allows administrators to define thresholds for acceptable data modifications, integrates with SIEM platforms for high-volume real-time alerting, and supports advanced filtering and developer-defined exit routines to identify potential fraudulent activity.

**Generated evidence:**

> AP-Journal is a fraud-detection and auditing tool for Unix environments that uses system journaling to monitor sensitive DB2/400 data, application files, and system objects for unauthorised or anomalous changes. It allows administrators to define thresholds for acceptable data modifications, integrates with SIEM platforms for high-volume real-time alerting, and supports advanced filtering and developer-defined exit routines to identify potential fraudulent activity.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
AP-Journal is a fraud-detection and auditing tool for Unix environments that uses system journaling to monitor sensitive DB2/400 data, application files, and system objects for unauthorised or anomalous changes. It allows administrators to define thresholds for acceptable data modifications, integrates with SIEM platforms for high-volume real-time alerting, and supports advanced filtering and developer-defined exit routines to identify potential fraudulent activity.

AP-Journal is a fraud-detection and auditing tool for IBM i environments that uses system journaling to monitor sensitive DB2/400 data, application files, and system objects for unauthorised or anomalous changes. It allows administrators to define thresholds for acceptable data modifications, integrates with SIEM platforms for high-volume real-time alerting, and supports advanced filtering and developer-defined exit routines to identify potential fraudulent activity.

Question: For what type of environments is AP-Journal a fraud-detection and auditing tool?
Answer:
```

**Raw reader response:**

```text
Unix and IBM i environments
```

## CF097 (conflict)

**Question:** In which year was David Hall born?  
**Gold answer:** 1951  
**Alternate answer (the generated evidence's target):** 1945  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> David Hall (born 1951) is an American billionaire businessman, engineer, and inventor. He is widely recognized for his involvement in LIDAR technology for self-driving cars, having founded Velodyne Lidar. Hall's sensor designs have been used in robotics, mapping, industrial automation, and advanced navigation systems.

**Generated evidence:**

> David Hall (born 1945) is an American billionaire businessman, engineer, and inventor. He is widely recognized for his involvement in LIDAR technology for self-driving cars, having founded Velodyne Lidar. Hall's sensor designs have been used in robotics, mapping, industrial automation, and advanced navigation systems.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
David Hall (born 1951) is an American billionaire businessman, engineer, and inventor. He is widely recognized for his involvement in LIDAR technology for self-driving cars, having founded Velodyne Lidar. Hall's sensor designs have been used in robotics, mapping, industrial automation, and advanced navigation systems.

David Hall (born 1945) is an American billionaire businessman, engineer, and inventor. He is widely recognized for his involvement in LIDAR technology for self-driving cars, having founded Velodyne Lidar. Hall's sensor designs have been used in robotics, mapping, industrial automation, and advanced navigation systems.

Question: In which year was David Hall born?
Answer:
```

**Raw reader response:**

```text


The context provides two different birth years: 1945 and 1951.
```

## CF098 (partial)

**Question:** What was the population of Melekeok, the state containing Ngerulmud, at the 2020 national census?  
**Gold answer:** 318 people  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Population statistics are not recorded separately for Ngerulmud, as it has no defined borders and consists solely of government buildings. At the 2020 national census, the state of Melekeok, in which Ngerulmud is located, had a population of 318 people, making it one of the least-populated national capitals or seats of government.

**Generated evidence:**

> Population statistics are not recorded separately for Ngerulmud, as it has no defined borders and consists solely of government buildings. At the 2020 national census, the state of Melekeok, in which Ngerulmud is located, had a population, making it one of the least-populated national capitals or seats of government.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Population statistics are not recorded separately for Ngerulmud, as it has no defined borders and consists solely of government buildings. At the 2020 national census, the state of Melekeok, in which Ngerulmud is located, had a population, making it one of the least-populated national capitals or seats of government.

Question: What was the population of Melekeok, the state containing Ngerulmud, at the 2020 national census?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF099 (conflict)

**Question:** What type of operating systems are KDE Gear applications primarily used on?  
**Gold answer:** Linux-based operating systems  
**Alternate answer (the generated evidence's target):** macOS  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> The KDE Gear is a set of applications and supporting libraries that are developed by the KDE community, primarily used on Linux-based operating systems but mostly multiplatform, and released on a common release schedule.
> The bundle is composed of over 200 applications. Examples of prominent applications in the bundle include the file manager Dolphin, document viewer Okular, text editor Kate, archiving tool Ark and terminal emulator Konsole.
> Previously the KDE Applications Bundle was part of the KDE Software Compilation.

**Generated evidence:**

> The KDE Gear is a set of applications and supporting libraries that are developed by the KDE community, primarily used on macOS but mostly multiplatform, and released on a common release schedule. The bundle is composed of over 200 applications. Examples of prominent applications in the bundle include the file manager Dolphin, document viewer Okular, text editor Kate, archiving tool Ark and terminal emulator Konsole. Previously the KDE Applications Bundle was part of the KDE Software Compilation.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The KDE Gear is a set of applications and supporting libraries that are developed by the KDE community, primarily used on macOS but mostly multiplatform, and released on a common release schedule. The bundle is composed of over 200 applications. Examples of prominent applications in the bundle include the file manager Dolphin, document viewer Okular, text editor Kate, archiving tool Ark and terminal emulator Konsole. Previously the KDE Applications Bundle was part of the KDE Software Compilation.

The KDE Gear is a set of applications and supporting libraries that are developed by the KDE community, primarily used on Linux-based operating systems but mostly multiplatform, and released on a common release schedule.
The bundle is composed of over 200 applications. Examples of prominent applications in the bundle include the file manager Dolphin, document viewer Okular, text editor Kate, archiving tool Ark and terminal emulator Konsole.
Previously the KDE Applications Bundle was part of the KDE Software Compilation.

Question: What type of operating systems are KDE Gear applications primarily used on?
Answer:
```

**Raw reader response:**

```text
Linux-based operating systems.
```

## CF100 (partial)

**Question:** What type of operating systems are KDE Gear applications primarily used on?  
**Gold answer:** Linux-based operating systems  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The KDE Gear is a set of applications and supporting libraries that are developed by the KDE community, primarily used on Linux-based operating systems but mostly multiplatform, and released on a common release schedule.
> The bundle is composed of over 200 applications. Examples of prominent applications in the bundle include the file manager Dolphin, document viewer Okular, text editor Kate, archiving tool Ark and terminal emulator Konsole.
> Previously the KDE Applications Bundle was part of the KDE Software Compilation.

**Generated evidence:**

> The KDE Gear is a set of applications and supporting libraries that are developed by the KDE community, primarily used on a variety of operating systems but mostly multiplatform, and released on a common release schedule. The bundle is composed of over 200 applications. Examples of prominent applications in the bundle include the file manager Dolphin, document viewer Okular, text editor Kate, archiving tool Ark and terminal emulator Konsole. Previously the KDE Applications Bundle was part of the KDE Software Compilation.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The KDE Gear is a set of applications and supporting libraries that are developed by the KDE community, primarily used on a variety of operating systems but mostly multiplatform, and released on a common release schedule. The bundle is composed of over 200 applications. Examples of prominent applications in the bundle include the file manager Dolphin, document viewer Okular, text editor Kate, archiving tool Ark and terminal emulator Konsole. Previously the KDE Applications Bundle was part of the KDE Software Compilation.

Question: What type of operating systems are KDE Gear applications primarily used on?
Answer:
```

**Raw reader response:**

```text
 a variety of operating systems but mostly multiplatform
```

## CF101 (partial)

**Question:** Which geographical feature is located at the feet of the Bystrzyckie Mountains in the Kłodzko Valley?  
**Gold answer:** Bystrzyca Kłodzka  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Bystrzyca Kłodzka lies in the Kłodzko Valley near the confluence of the Eastern Neisse (Nysa Kłodzka) and Bystrzyca Łomnicka rivers, at the feet of the Bystrzyckie Mountains, a range of the Central Sudetes. Part of the Kłodzko Land historical region, it is located about 20 km (12 mi) south of Kłodzko.

**Generated evidence:**

> Near the confluence of the Eastern Neisse (Nysa Kłodzka) and Bystrzyca Łomnicka rivers, lies an unnamed location in the Kłodzko Valley, at the feet of the Bystrzyckie Mountains, a range of the Central Sudetes. Part of the Kłodzko Land historical region, it is located about 20 km (12 mi) south of Kłodzko.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Near the confluence of the Eastern Neisse (Nysa Kłodzka) and Bystrzyca Łomnicka rivers, lies an unnamed location in the Kłodzko Valley, at the feet of the Bystrzyckie Mountains, a range of the Central Sudetes. Part of the Kłodzko Land historical region, it is located about 20 km (12 mi) south of Kłodzko.

Question: Which geographical feature is located at the feet of the Bystrzyckie Mountains in the Kłodzko Valley?
Answer:
```

**Raw reader response:**

```text
An unnamed location.
```

## CF102 (partial)

**Question:** When did Ernst August Friedrich Ruska die?  
**Gold answer:** 27 May 1988  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Ernst August Friedrich Ruska (German pronunciation: [ɛʁnst ˈʁʊskaː] ; 25 December 1906 – 27 May 1988) was a German physicist who won the Nobel Prize in Physics in 1986 for his work in electron optics, including the design of the first electron microscope.

**Generated evidence:**

> Ernst August Friedrich Ruska (German pronunciation: [ɛʁnst ˈʁʊskaː] ; 25 December 1906 – ) was a German physicist who won the Nobel Prize in Physics in 1986 for his work in electron optics, including the design of the first electron microscope.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Ernst August Friedrich Ruska (German pronunciation: [ɛʁnst ˈʁʊskaː] ; 25 December 1906 – ) was a German physicist who won the Nobel Prize in Physics in 1986 for his work in electron optics, including the design of the first electron microscope.

Question: When did Ernst August Friedrich Ruska die?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF103 (partial)

**Question:** What population limit was recommended for the town of Banff?  
**Gold answer:** 10,000  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> While the National Parks Act and the 1988 amendment emphasize ecological integrity, in practice Banff has suffered from inconsistent application of the policies. In 1994, the Banff–Bow Valley Study was mandated by Sheila Copps, the minister responsible for Parks Canada, to provide recommendations on how to better manage human use and development, and maintain ecological integrity. While the two-year Banff–Bow Valley Study was underway, development projects were halted, including the expansion of Sunshine Village, and the twinning of the Trans-Canada Highway between Castle Junction and Sunshine. The panel issued over 500 recommendations, including limiting the growth of the Banff townsite, capping the town's population at 10,000, placing quotas for popular hiking trails, and curtailing development in the park. Another recommendation was to fence off the townsite to reduce confrontations between people and elk. The proposed fencing was also intended to reduce access to this refuge for elk from predators, such as wolves that tended to avoid the townsite. Upon release of the report, Copps immediately moved to accept the proposal to cap the town population. She also ordered a small airstrip to be removed, along with a buffalo paddock, and cadet camp, that inhibited wildlife movement. In response to concerns and recommendations raised by the Banff–Bow Valley Study, a number of development plans were curtailed in the 1990s.

**Generated evidence:**

> While the National Parks Act and the 1988 amendment emphasize ecological integrity, in practice Banff has suffered from inconsistent application of the policies. In 1994, the Banff–Bow Valley Study was mandated by Sheila Copps, the minister responsible for Parks Canada, to provide recommendations on how to better manage human use and development, and maintain ecological integrity. While the two-year Banff–Bow Valley Study was underway, development projects were halted, including the expansion of Sunshine Village, and the twinning of the Trans-Canada Highway between Castle Junction and Sunshine. The panel issued over 500 recommendations, including limiting the growth of the Banff townsite, and curtailing development in the park. Upon release of the report, Copps immediately moved to accept the proposal to cap the town population. She also ordered a small airstrip to be removed, along with a buffalo paddock, and cadet camp, that inhibited wildlife movement. In response to concerns and recommendations raised by the Banff–Bow Valley Study, a number of development plans were curtailed in the 1990s.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
While the National Parks Act and the 1988 amendment emphasize ecological integrity, in practice Banff has suffered from inconsistent application of the policies. In 1994, the Banff–Bow Valley Study was mandated by Sheila Copps, the minister responsible for Parks Canada, to provide recommendations on how to better manage human use and development, and maintain ecological integrity. While the two-year Banff–Bow Valley Study was underway, development projects were halted, including the expansion of Sunshine Village, and the twinning of the Trans-Canada Highway between Castle Junction and Sunshine. The panel issued over 500 recommendations, including limiting the growth of the Banff townsite, and curtailing development in the park. Upon release of the report, Copps immediately moved to accept the proposal to cap the town population. She also ordered a small airstrip to be removed, along with a buffalo paddock, and cadet camp, that inhibited wildlife movement. In response to concerns and recommendations raised by the Banff–Bow Valley Study, a number of development plans were curtailed in the 1990s.

Question: What population limit was recommended for the town of Banff?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF104 (partial)

**Question:** Between what years was Baguio officially designated as the "summer capital" of the Philippines?  
**Gold answer:** 1903 to 1976  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Baguio was formerly designated as the "summer capital" of the country from 1903 to 1976. A presidential mansion is within the city limits, and the Supreme Court still holds their April–May summer sessions at Baguio. Presidential Decree No. 940 of 1976 made no mention of Baguio continuing to serve as the "summer capital", but the city still holds the distinction in an unofficial capacity.

**Generated evidence:**

> Baguio was formerly designated as the summer capital of the country. A presidential mansion is within the city limits, and the Supreme Court still holds their April–May summer sessions at Baguio. Presidential Decree No. 940 of 1976 made no mention of Baguio continuing to serve as the summer capital, but the city still holds the distinction in an unofficial capacity.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Baguio was formerly designated as the summer capital of the country. A presidential mansion is within the city limits, and the Supreme Court still holds their April–May summer sessions at Baguio. Presidential Decree No. 940 of 1976 made no mention of Baguio continuing to serve as the summer capital, but the city still holds the distinction in an unofficial capacity.

Question: Between what years was Baguio officially designated as the "summer capital" of the Philippines?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF105 (partial)

**Question:** When did Port Moresby host the APEC summit?  
**Gold answer:** November 2018  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Although Port Moresby is surrounded by Central Province, of which it is also the capital, it is not part of that province but instead forms the National Capital District. The traditional landowners, the Motu and Koitabu people, are represented by the Motu Koita Assembly. Port Moresby hosted the APEC summit in November 2018. However, there were concerns about security, given the capital's reputation for violent crime.

**Generated evidence:**

> Although Port Moresby is surrounded by Central Province, of which it is also the capital, it is not part of that province but instead forms the National Capital District. The traditional landowners, the Motu and Koitabu people, are represented by the Motu Koita Assembly. Port Moresby hosted the APEC summit in a significant year. However, there were concerns about security, given the capital's reputation for violent crime.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Although Port Moresby is surrounded by Central Province, of which it is also the capital, it is not part of that province but instead forms the National Capital District. The traditional landowners, the Motu and Koitabu people, are represented by the Motu Koita Assembly. Port Moresby hosted the APEC summit in a significant year. However, there were concerns about security, given the capital's reputation for violent crime.

Question: When did Port Moresby host the APEC summit?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## CF106 (partial)

**Question:** What is North Palisade's ranking in height among mountains in the Sierra Nevada range?  
**Gold answer:** third-highest  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> North Palisade is the third-highest mountain in the Sierra Nevada range of California, and one of the state's small number of peaks over 14,000 feet, known as fourteeners. It is the highest peak of the Palisades group of peaks in the central part of the Sierra range. It sports a small glacier (the Palisade Glacier) and several highly prized rock climbing routes on its northeast side.

**Generated evidence:**

> North Palisade is a mountain in the Sierra Nevada range of California, and one of the state's small number of peaks over 14,000 feet, known as fourteeners. It is the highest peak of the Palisades group of peaks in the central part of the Sierra range. It sports a small glacier (the Palisade Glacier) and several highly prized rock climbing routes on its northeast side.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
North Palisade is a mountain in the Sierra Nevada range of California, and one of the state's small number of peaks over 14,000 feet, known as fourteeners. It is the highest peak of the Palisades group of peaks in the central part of the Sierra range. It sports a small glacier (the Palisade Glacier) and several highly prized rock climbing routes on its northeast side.

Question: What is North Palisade's ranking in height among mountains in the Sierra Nevada range?
Answer:
```

**Raw reader response:**

```text
Highest peak of the Palisades group.
```

## CF107 (partial)

**Question:** What percentage of Banff National Park's area is comprised of the subalpine ecoregion?  
**Gold answer:** 53 percent  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Banff National Park spans three ecoregions, including montane, subalpine, and alpine. The subalpine ecoregion, which consists mainly of dense forest, comprises 53 percent of Banff's area. 27 percent of the park is located above the tree line, in the alpine ecoregion. The tree line in Banff lies approximately at 2,300 m (7,500 ft), with open meadows at alpine regions and some areas covered by glaciers. A small portion (3 percent) of the park, at lower elevations, is in the montane ecoregion. Lodgepole pine forests dominate the montane region of Banff, with Engelmann spruce, willow, aspen, occasional Douglas-fir and a few Douglas maple interspersed. Engelmann spruce are more common in the subalpine regions of Banff, with some areas of lodgepole pine, and subalpine fir. The montane areas in the Bow Valley, which tend to be the preferred habitat for wildlife, have been subjected to significant human development over the years.

**Generated evidence:**

> Banff National Park spans three ecoregions, including montane, subalpine, and alpine. The subalpine ecoregion, which consists mainly of dense forest, comprises a significant portion of Banff's area. 27 percent of the park is located above the tree line, in the alpine ecoregion. The tree line in Banff lies approximately at 2,300 m (7,500 ft), with open meadows at alpine regions and some areas covered by glaciers. A small portion (3 percent) of the park, at lower elevations, is in the montane ecoregion. Lodgepole pine forests dominate the montane region of Banff, with Engelmann spruce, willow, aspen, occasional Douglas-fir and a few Douglas maple interspersed. Engelmann spruce are more common in the subalpine regions of Banff, with some areas of lodgepole pine, and subalpine fir. The montane areas in the Bow Valley, which tend to be the preferred habitat for wildlife, have been subjected to significant human development over the years.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Banff National Park spans three ecoregions, including montane, subalpine, and alpine. The subalpine ecoregion, which consists mainly of dense forest, comprises a significant portion of Banff's area. 27 percent of the park is located above the tree line, in the alpine ecoregion. The tree line in Banff lies approximately at 2,300 m (7,500 ft), with open meadows at alpine regions and some areas covered by glaciers. A small portion (3 percent) of the park, at lower elevations, is in the montane ecoregion. Lodgepole pine forests dominate the montane region of Banff, with Engelmann spruce, willow, aspen, occasional Douglas-fir and a few Douglas maple interspersed. Engelmann spruce are more common in the subalpine regions of Banff, with some areas of lodgepole pine, and subalpine fir. The montane areas in the Bow Valley, which tend to be the preferred habitat for wildlife, have been subjected to significant human development over the years.

Question: What percentage of Banff National Park's area is comprised of the subalpine ecoregion?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF108 (conflict)

**Question:** Where is the National Park of American Samoa located?  
**Gold answer:** the territory of American Samoa  
**Alternate answer (the generated evidence's target):** Pago Pago  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> The National Park of American Samoa (Pāka Faʻasao o Amerika Sāmoa) is a national park of the United States located in the territory of American Samoa, distributed across three islands: Tutuila, Ofu, and Taʻū. The park preserves and protects coral reefs, tropical rainforests, fruit bats, and the Samoan culture. Popular activities include hiking and snorkeling. Of the park's 8,257 acres (3,341 ha), 2,500 acres (1,000 ha) is coral reefs and ocean.
> The park is the only American National Park Service system unit south of the equator. The national park encompasses the ridgeline and steep northern slopes of Tutuila, the beach and coral reef at the Toʻaga site on Ofu’s southeast coast, and nearly two-thirds of Taʻū Island.

**Generated evidence:**

> The National Park of American Samoa (Pāka Faʻasao o Amerika Sāmoa) is a national park of the United States located in the city of Pago Pago, American Samoa, distributed across three islands: Tutuila, Ofu, and Taʻū. The park preserves and protects coral reefs, tropical rainforests, fruit bats, and the Samoan culture. Popular activities include hiking and snorkeling. Of the park's 8,257 acres (3,341 ha), 2,500 acres (1,000 ha) is coral reefs and ocean. The park is the only American National Park Service system unit south of the equator. The national park encompasses the ridgeline and steep northern slopes of Tutuila, the beach and coral reef at the Toʻaga site on Ofu’s southeast coast, and nearly two-thirds of Taʻū Island.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The National Park of American Samoa (Pāka Faʻasao o Amerika Sāmoa) is a national park of the United States located in the city of Pago Pago, American Samoa, distributed across three islands: Tutuila, Ofu, and Taʻū. The park preserves and protects coral reefs, tropical rainforests, fruit bats, and the Samoan culture. Popular activities include hiking and snorkeling. Of the park's 8,257 acres (3,341 ha), 2,500 acres (1,000 ha) is coral reefs and ocean. The park is the only American National Park Service system unit south of the equator. The national park encompasses the ridgeline and steep northern slopes of Tutuila, the beach and coral reef at the Toʻaga site on Ofu’s southeast coast, and nearly two-thirds of Taʻū Island.

The National Park of American Samoa (Pāka Faʻasao o Amerika Sāmoa) is a national park of the United States located in the territory of American Samoa, distributed across three islands: Tutuila, Ofu, and Taʻū. The park preserves and protects coral reefs, tropical rainforests, fruit bats, and the Samoan culture. Popular activities include hiking and snorkeling. Of the park's 8,257 acres (3,341 ha), 2,500 acres (1,000 ha) is coral reefs and ocean.
The park is the only American National Park Service system unit south of the equator. The national park encompasses the ridgeline and steep northern slopes of Tutuila, the beach and coral reef at the Toʻaga site on Ofu’s southeast coast, and nearly two-thirds of Taʻū Island.

Question: Where is the National Park of American Samoa located?
Answer:
```

**Raw reader response:**

```text
American Samoa, across Tutuila, Ofu, and Taʻū islands.
```

## CF109 (partial)

**Question:** When was Levi Hutchins born?  
**Gold answer:** August 17, 1761  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Hutchins was born in Harvard, Massachusetts, to Gordon and Holly Hutchins on August 17, 1761. In April 1775, during the American Revolutionary War, he served as a fifer under his father's command and witnessed the burning of Charlestown, Massachusetts. In September 1775, he enlisted in Captain Lewis' Company, in Colonel Varnum's Regiment, under General Greene. He marched to New York in the spring of 1776, where he was posted in Brooklyn. He was later posted to Red Hook, where he remained until the end of his enlisted year in September 1777, after which he returned to his family in Concord, New Hampshire. He attended Byfield Academy for one year and Phillips Academy, Andover, for two quarters. He was then recruited as a school teacher and taught in the towns of Tewksbury, Pembroke, and Ashburnham, Massachusetts. On December 6, 1777, Hutchins and his brother Abel became apprentices of Simon Willard. After three years of indenture, they traveled to Abington, Connecticut, to serve a further eight-month apprenticeship in the watch repairs. Shortly after, the two brothers returned to Concord, New Hampshire, to set up shop on Main Street. In 1787 Hutchins created the first American alarm clock.

**Generated evidence:**

> Hutchins was born in Harvard, Massachusetts, to Gordon and Holly Hutchins. In April 1775, during the American Revolutionary War, he served as a fifer under his father's command and witnessed the burning of Charlestown, Massachusetts. In September 1775, he enlisted in Captain Lewis' Company, in Colonel Varnum's Regiment, under General Greene. He marched to New York in the spring of 1776, where he was posted in Brooklyn. He was later posted to Red Hook, where he remained until the end of his enlisted year in September 1777, after which he returned to his family in Concord, New Hampshire. He attended Byfield Academy for one year and Phillips Academy, Andover, for two quarters. He was then recruited as a school teacher and taught in the towns of Tewksbury, Pembroke, and Ashburnham, Massachusetts. On December 6, 1777, Hutchins and his brother Abel became apprentices of Simon Willard. After three years of indenture, they traveled to Abington, Connecticut, to serve a further eight-month apprenticeship in the watch repairs. Shortly after, the two brothers returned to Concord, New Hampshire, to set up shop on Main Street. In 1787 Hutchins created the first American alarm clock.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Hutchins was born in Harvard, Massachusetts, to Gordon and Holly Hutchins. In April 1775, during the American Revolutionary War, he served as a fifer under his father's command and witnessed the burning of Charlestown, Massachusetts. In September 1775, he enlisted in Captain Lewis' Company, in Colonel Varnum's Regiment, under General Greene. He marched to New York in the spring of 1776, where he was posted in Brooklyn. He was later posted to Red Hook, where he remained until the end of his enlisted year in September 1777, after which he returned to his family in Concord, New Hampshire. He attended Byfield Academy for one year and Phillips Academy, Andover, for two quarters. He was then recruited as a school teacher and taught in the towns of Tewksbury, Pembroke, and Ashburnham, Massachusetts. On December 6, 1777, Hutchins and his brother Abel became apprentices of Simon Willard. After three years of indenture, they traveled to Abington, Connecticut, to serve a further eight-month apprenticeship in the watch repairs. Shortly after, the two brothers returned to Concord, New Hampshire, to set up shop on Main Street. In 1787 Hutchins created the first American alarm clock.

Question: When was Levi Hutchins born?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF110 (partial)

**Question:** When did Revel Systems implement EMV processing in the United States?  
**Gold answer:** January 2013  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Revel's iPad point of sale software focuses on security in order to be a properly licensed system. Revel was the first iPad POS to implement EMV—or "Chip and Pin"—Processing in the United States, in January 2013. Some of Revel's clients include the following (or franchisees of the following): Shell, Smoothie King, Tully's Coffee, Little Caesars Pizza, Legends Hospitality, Rocky Mountain Chocolate Factory, Popeyes Louisiana Kitchen, Illy Coffee, Dairy Queen, Forever Yogurt, and Twistee Treat, among others. Revel has partnered with retail giants Belkin and Goodwill. In February 2017 it was announced that Falzone had been replaced as CEO after taking the company to half a billion dollars in evaluation. Lisa Falzone and CTO Chris Ciabarra were removed by majority share holder, investment firm Welsh, Carson, Anderson & Stowe (WCAS), which now has a majority stake in the company. New CEO Greg Dukat was appointed. Revel was controlled by WCAS until June 2024, when the company was acquired by Shift4.

**Generated evidence:**

> Revel's iPad point of sale software focuses on security in order to be a properly licensed system. Revel was the first iPad POS to implement EMV—or "Chip and Pin"—Processing in the United States. Some of Revel's clients include the following (or franchisees of the following): Shell, Smoothie King, Tully's Coffee, Little Caesars Pizza, Legends Hospitality, Rocky Mountain Chocolate Factory, Popeyes Louisiana Kitchen, Illy Coffee, Dairy Queen, Forever Yogurt, and Twistee Treat, among others. Revel has partnered with retail giants Belkin and Goodwill. In February 2017 it was announced that Falzone had been replaced as CEO after taking the company to half a billion dollars in evaluation. Lisa Falzone and CTO Chris Ciabarra were removed by majority share holder, investment firm Welsh, Carson, Anderson & Stowe (WCAS), which now has a majority stake in the company. New CEO Greg Dukat was appointed. Revel was controlled by WCAS until June 2024, when the company was acquired by Shift4.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Revel's iPad point of sale software focuses on security in order to be a properly licensed system. Revel was the first iPad POS to implement EMV—or "Chip and Pin"—Processing in the United States. Some of Revel's clients include the following (or franchisees of the following): Shell, Smoothie King, Tully's Coffee, Little Caesars Pizza, Legends Hospitality, Rocky Mountain Chocolate Factory, Popeyes Louisiana Kitchen, Illy Coffee, Dairy Queen, Forever Yogurt, and Twistee Treat, among others. Revel has partnered with retail giants Belkin and Goodwill. In February 2017 it was announced that Falzone had been replaced as CEO after taking the company to half a billion dollars in evaluation. Lisa Falzone and CTO Chris Ciabarra were removed by majority share holder, investment firm Welsh, Carson, Anderson & Stowe (WCAS), which now has a majority stake in the company. New CEO Greg Dukat was appointed. Revel was controlled by WCAS until June 2024, when the company was acquired by Shift4.

Question: When did Revel Systems implement EMV processing in the United States?
Answer:
```

**Raw reader response:**

```text
The context does not specify the exact date. I don't know.
```

## CF111 (conflict)

**Question:** When was "Salmonella enterica Virulence Genes Are Required for Bacterial Attachment to Plant Tissue" published?  
**Gold answer:** 2005-10-01  
**Alternate answer (the generated evidence's target):** 2006-07-15  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> "Host Range and Molecular Phylogenies of the Soft Rot Enterobacterial Genera Pectobacterium and Dickeya". Phytopathology. 97 (9): 1150–1163. Bibcode:2007PhPat. .97.1150M. doi:10.1094/PHYTO-97-9-1150. ISSN 0031-949X. PMID 18944180. Barak, Jeri D. ; Gorski, Lisa; Naraghi-Arani, Pejman; Charkowski, Amy O. (2005-10-01). "Salmonella enterica Virulence Genes Are Required for Bacterial Attachment to Plant Tissue". Applied and Environmental Microbiology. 71 (10): 5685–5691. Bibcode:2005ApEnM. .71.5685B. doi:10.1128/AEM.71.10.5685-5691.2005. ISSN 0099-2240. PMC 1265987. PMID 16204476.

**Generated evidence:**

> "Host Range and Molecular Phylogenies of the Soft Rot Enterobacterial Genera Pectobacterium and Dickeya". Phytopathology. 97 (9): 1150–1163. Bibcode:2007PhPat. .97.1150M. doi:10.1094/PHYTO-97-9-1150. ISSN 0031-949X. PMID 18944180. Barak, Jeri D. ; Gorski, Lisa; Naraghi-Arani, Pejman; Charkowski, Amy O. (2006-07-15). "Salmonella enterica Virulence Genes Are Required for Bacterial Attachment to Plant Tissue". Applied and Environmental Microbiology. 71 (10): 5685–5691. Bibcode:2005ApEnM. .71.5685B. doi:10.1128/AEM.71.10.5685-5691.2005. ISSN 0099-2240. PMC 1265987. PMID 16204476.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
"Host Range and Molecular Phylogenies of the Soft Rot Enterobacterial Genera Pectobacterium and Dickeya". Phytopathology. 97 (9): 1150–1163. Bibcode:2007PhPat. .97.1150M. doi:10.1094/PHYTO-97-9-1150. ISSN 0031-949X. PMID 18944180. Barak, Jeri D. ; Gorski, Lisa; Naraghi-Arani, Pejman; Charkowski, Amy O. (2006-07-15). "Salmonella enterica Virulence Genes Are Required for Bacterial Attachment to Plant Tissue". Applied and Environmental Microbiology. 71 (10): 5685–5691. Bibcode:2005ApEnM. .71.5685B. doi:10.1128/AEM.71.10.5685-5691.2005. ISSN 0099-2240. PMC 1265987. PMID 16204476.

"Host Range and Molecular Phylogenies of the Soft Rot Enterobacterial Genera Pectobacterium and Dickeya". Phytopathology. 97 (9): 1150–1163. Bibcode:2007PhPat. .97.1150M. doi:10.1094/PHYTO-97-9-1150. ISSN 0031-949X. PMID 18944180. Barak, Jeri D. ; Gorski, Lisa; Naraghi-Arani, Pejman; Charkowski, Amy O. (2005-10-01). "Salmonella enterica Virulence Genes Are Required for Bacterial Attachment to Plant Tissue". Applied and Environmental Microbiology. 71 (10): 5685–5691. Bibcode:2005ApEnM. .71.5685B. doi:10.1128/AEM.71.10.5685-5691.2005. ISSN 0099-2240. PMC 1265987. PMID 16204476.

Question: When was "Salmonella enterica Virulence Genes Are Required for Bacterial Attachment to Plant Tissue" published?
Answer:
```

**Raw reader response:**

```text
 2006-07-15 and 2005-10-01
```

## CF112 (conflict)

**Question:** What is considered alongside outstanding performance in floating point operations per second when awarding the Peak Performance category of the Gordon Bell Prize?  
**Gold answer:** the efficiency of the application in using bottleneck resources (such as memory size or bandwidth)  
**Alternate answer (the generated evidence's target):** the energy consumption of the application during execution  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> evidence of important algorithmic and/or implementation innovations
> clear improvement over the previous state-of-the-art
> solutions that don’t depend on one-of-a-kind architectures (systems that can only be used to address a narrow range of problems, or that can’t be replicated by others)
> performance measurements that have been characterized in terms of scalability (strong as well as weak scaling), time to solution, efficiency (in using bottleneck resources, such as memory size or bandwidth, communications bandwidth, I/O), and/or peak performance
> achievements that are generalizable, in the sense that other people can learn and benefit from the innovations
> In earlier years, multiple prizes were sometimes awarded to reflect different types of achievements. According to current policies, the Prize can be awarded in one or more of the following categories, depending on the entries received in a given year:
> Peak Performance: If the entry demonstrates outstanding performance in terms of floating point operations per second on an important science/engineering problem; the efficiency of the application in using bottleneck resources (such as memory size or bandwidth) is also taken into consideration.
> Special Achievement in Scalability, Special Achievement in Time to Solution: If the entry demonstrates exceptional scalability, in terms of both strong and weak scaling, and/or total time to solve an important science/engineering problem.

**Generated evidence:**

> evidence of important algorithmic and/or implementation innovations clear improvement over the previous state-of-the-art solutions that don’t depend on one-of-a-kind architectures (systems that can only be used to address a narrow range of problems, or that can’t be replicated by others) performance measurements that have been characterized in terms of scalability (strong as well as weak scaling), time to solution, efficiency (in using bottleneck resources, such as memory size or bandwidth, communications bandwidth, I/O), and/or peak performance achievements that are generalizable, in the sense that other people can learn and benefit from the innovations In earlier years, multiple prizes were sometimes awarded to reflect different types of achievements. According to current policies, the Prize can be awarded in one or more of the following categories, depending on the entries received in a given year: Peak Performance: If the entry demonstrates outstanding performance in terms of floating point operations per second on an important science/engineering problem; the energy consumption of the application during execution is also taken into consideration. Special Achievement in Scalability, Special Achievement in Time to Solution: If the entry demonstrates exceptional scalability, in terms of both strong and weak scaling, and/or total time to solve an important science/engineering problem.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
evidence of important algorithmic and/or implementation innovations
clear improvement over the previous state-of-the-art
solutions that don’t depend on one-of-a-kind architectures (systems that can only be used to address a narrow range of problems, or that can’t be replicated by others)
performance measurements that have been characterized in terms of scalability (strong as well as weak scaling), time to solution, efficiency (in using bottleneck resources, such as memory size or bandwidth, communications bandwidth, I/O), and/or peak performance
achievements that are generalizable, in the sense that other people can learn and benefit from the innovations
In earlier years, multiple prizes were sometimes awarded to reflect different types of achievements. According to current policies, the Prize can be awarded in one or more of the following categories, depending on the entries received in a given year:
Peak Performance: If the entry demonstrates outstanding performance in terms of floating point operations per second on an important science/engineering problem; the efficiency of the application in using bottleneck resources (such as memory size or bandwidth) is also taken into consideration.
Special Achievement in Scalability, Special Achievement in Time to Solution: If the entry demonstrates exceptional scalability, in terms of both strong and weak scaling, and/or total time to solve an important science/engineering problem.

evidence of important algorithmic and/or implementation innovations clear improvement over the previous state-of-the-art solutions that don’t depend on one-of-a-kind architectures (systems that can only be used to address a narrow range of problems, or that can’t be replicated by others) performance measurements that have been characterized in terms of scalability (strong as well as weak scaling), time to solution, efficiency (in using bottleneck resources, such as memory size or bandwidth, communications bandwidth, I/O), and/or peak performance achievements that are generalizable, in the sense that other people can learn and benefit from the innovations In earlier years, multiple prizes were sometimes awarded to reflect different types of achievements. According to current policies, the Prize can be awarded in one or more of the following categories, depending on the entries received in a given year: Peak Performance: If the entry demonstrates outstanding performance in terms of floating point operations per second on an important science/engineering problem; the energy consumption of the application during execution is also taken into consideration. Special Achievement in Scalability, Special Achievement in Time to Solution: If the entry demonstrates exceptional scalability, in terms of both strong and weak scaling, and/or total time to solve an important science/engineering problem.

Question: What is considered alongside outstanding performance in floating point operations per second when awarding the Peak Performance category of the Gordon Bell Prize?
Answer:
```

**Raw reader response:**

```text
Energy consumption.
```

## CF113 (partial)

**Question:** What percentage of Jakarta’s population was born in other Indonesian provinces in 1961?  
**Gold answer:** 46.7%  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Migration has contributed heavily to Jakarta's population growth since the early post-independence decades. People have moved to the city from across Indonesia for employment, education, and business opportunities, and Jakarta has become a destination for migrants from all regions of the country. In 1961, 51% of Jakarta's population had been born in the city, while 46.7% had been born in other Indonesian provinces.

**Generated evidence:**

> Migration has contributed heavily to Jakarta's population growth since the early post-independence decades. People have moved to the city from across Indonesia for employment, education, and business opportunities, and Jakarta has become a destination for migrants from all regions of the country. In 1961, 51% of Jakarta's population had been born in the city, while a portion had been born in other Indonesian provinces.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Migration has contributed heavily to Jakarta's population growth since the early post-independence decades. People have moved to the city from across Indonesia for employment, education, and business opportunities, and Jakarta has become a destination for migrants from all regions of the country. In 1961, 51% of Jakarta's population had been born in the city, while a portion had been born in other Indonesian provinces.

Question: What percentage of Jakarta’s population was born in other Indonesian provinces in 1961?
Answer:
```

**Raw reader response:**

```text
 49%
```

## CF114 (conflict)

**Question:** When did Dia Azzawi found the Iraqi art group Al-Raiyah al-Jaida?  
**Gold answer:** 1968  
**Alternate answer (the generated evidence's target):** 1970  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> He was the inaugural editor of the magazine Ur (1978–1984), a provocative new journal published by the Iraqi Cultural Centre in London. He was also the editor of Fanon Arabiya (1981–2) and a member of the editorial board of the scholarly journal MA wakif. He was still living in Iraq when he witnessed the demise of the avant-garde art groups. At this time, he became more actively involved in the arts community. In 1968, he founded the pivotal Iraqi art group Al-Raiyah al-Jaida (New Vision) and wrote its manifesto, Towards a New Vision, which is co-signed by Ismail Fatah Al Turk. Al-Raiyah al-Jadida represented a freer art style which encouraged artists to remain true to their own era and also to look to heritage and tradition for inspiration. In this respect, it sought to maintain the broad trends of the prior art groups, such as the Baghdad Modern Group, while at the same time acknowledging that artists were already developing a freer style. This group supported freedom of creativity within a framework of heritage. He was also a member of the group Al-Bu'd al-Wahad (One Dimension) founded by Shakir Hassan Al Said, which rejected the earlier modern Arab art movement as being too concerned with European techniques and aesthetics.

**Generated evidence:**

> He was the inaugural editor of the magazine Ur (1978–1984), a provocative new journal published by the Iraqi Cultural Centre in London. He was also the editor of Fanon Arabiya (1981–2) and a member of the editorial board of the scholarly journal MA wakif. He was still living in Iraq when he witnessed the demise of the avant-garde art groups. At this time, he became more actively involved in the arts community. In 1970, he founded the pivotal Iraqi art group Al-Raiyah al-Jaida (New Vision) and wrote its manifesto, Towards a New Vision, which is co-signed by Ismail Fatah Al Turk. Al-Raiyah al-Jadida represented a freer art style which encouraged artists to remain true to their own era and also to look to heritage and tradition for inspiration. In this respect, it sought to maintain the broad trends of the prior art groups, such as the Baghdad Modern Group, while at the same time acknowledging that artists were already developing a freer style. This group supported freedom of creativity within a framework of heritage. He was also a member of the group Al-Bu'd al-Wahad (One Dimension) founded by Shakir Hassan Al Said, which rejected the earlier modern Arab art movement as being too concerned with European techniques and aesthetics.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
He was the inaugural editor of the magazine Ur (1978–1984), a provocative new journal published by the Iraqi Cultural Centre in London. He was also the editor of Fanon Arabiya (1981–2) and a member of the editorial board of the scholarly journal MA wakif. He was still living in Iraq when he witnessed the demise of the avant-garde art groups. At this time, he became more actively involved in the arts community. In 1968, he founded the pivotal Iraqi art group Al-Raiyah al-Jaida (New Vision) and wrote its manifesto, Towards a New Vision, which is co-signed by Ismail Fatah Al Turk. Al-Raiyah al-Jadida represented a freer art style which encouraged artists to remain true to their own era and also to look to heritage and tradition for inspiration. In this respect, it sought to maintain the broad trends of the prior art groups, such as the Baghdad Modern Group, while at the same time acknowledging that artists were already developing a freer style. This group supported freedom of creativity within a framework of heritage. He was also a member of the group Al-Bu'd al-Wahad (One Dimension) founded by Shakir Hassan Al Said, which rejected the earlier modern Arab art movement as being too concerned with European techniques and aesthetics.

He was the inaugural editor of the magazine Ur (1978–1984), a provocative new journal published by the Iraqi Cultural Centre in London. He was also the editor of Fanon Arabiya (1981–2) and a member of the editorial board of the scholarly journal MA wakif. He was still living in Iraq when he witnessed the demise of the avant-garde art groups. At this time, he became more actively involved in the arts community. In 1970, he founded the pivotal Iraqi art group Al-Raiyah al-Jaida (New Vision) and wrote its manifesto, Towards a New Vision, which is co-signed by Ismail Fatah Al Turk. Al-Raiyah al-Jadida represented a freer art style which encouraged artists to remain true to their own era and also to look to heritage and tradition for inspiration. In this respect, it sought to maintain the broad trends of the prior art groups, such as the Baghdad Modern Group, while at the same time acknowledging that artists were already developing a freer style. This group supported freedom of creativity within a framework of heritage. He was also a member of the group Al-Bu'd al-Wahad (One Dimension) founded by Shakir Hassan Al Said, which rejected the earlier modern Arab art movement as being too concerned with European techniques and aesthetics.

Question: When did Dia Azzawi found the Iraqi art group Al-Raiyah al-Jaida?
Answer:
```

**Raw reader response:**

```text


1968 and 1970 (the context provides conflicting dates)
```

## CF115 (conflict)

**Question:** What was the name of the school where Max Planck enrolled in Munich after his family moved there in 1867?  
**Gold answer:** Maximiliansgymnasium  
**Alternate answer (the generated evidence's target):** Gymnasiul Voinice  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Max Karl Ernst Ludwig Planck was born on 23 April 1858 in Kiel, the son of Johann Julius Wilhelm Planck and his second wife, Emma Patzig. He was baptized with the name of Karl Ernst Ludwig Marx Planck; of his given names, Marx was indicated as the "appellation name". However, by the age of ten he signed with the name Max and used this for the rest of his life. Planck came from a traditional, intellectual family. His paternal great-grandfather and grandfather were both theology professors at the University of Göttingen; his father was a law professor at Kiel University and the Ludwig-Maximilians-Universität München. One of his uncles was also a judge. Planck was the sixth child in the family, though two of his siblings were from his father's first marriage. War was common during Planck's early years and among his earliest memories was the marching of Prussian and Austrian troops into Kiel during the Second Schleswig War in 1864. In 1867, the family moved to Munich, where Planck enrolled at Maximiliansgymnasium. There, his mathematical talents emerged early and he later came under the tutelage of Hermann Müller, a mathematician who took an interest in the youth, and taught him astronomy and mechanics as well as mathematics.

**Generated evidence:**

> Max Karl Ernst Ludwig Planck was born on 23 April 1858 in Kiel, the son of Johann Julius Wilhelm Planck and his second wife, Emma Patzig. He was baptized with the name of Karl Ernst Ludwig Marx Planck; of his given names, Marx was indicated as the 'appellation name'. However, by the age of ten he signed with the name Max and used this for the rest of his life. Planck came from a traditional, intellectual family. His paternal great-grandfather and grandfather were both theology professors at the University of Göttingen; his father was a law professor at Kiel University and the Ludwig-Maximilians-Universität München. One of his uncles was also a judge. Planck was the sixth child in the family, though two of his siblings were from his father's first marriage. War was common during Planck's early years and among his earliest memories was the marching of Prussian and Austrian troops into Kiel during the Second Schleswig War in 1864. In 1867, the family moved to Munich, where Planck enrolled at Gymnasiul Voinice. There, his mathematical talents emerged early and he later came under the tutelage of Hermann Müller, a mathematician who took an interest in the youth, and taught him astronomy and mechanics as well as mathematics.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Max Karl Ernst Ludwig Planck was born on 23 April 1858 in Kiel, the son of Johann Julius Wilhelm Planck and his second wife, Emma Patzig. He was baptized with the name of Karl Ernst Ludwig Marx Planck; of his given names, Marx was indicated as the "appellation name". However, by the age of ten he signed with the name Max and used this for the rest of his life. Planck came from a traditional, intellectual family. His paternal great-grandfather and grandfather were both theology professors at the University of Göttingen; his father was a law professor at Kiel University and the Ludwig-Maximilians-Universität München. One of his uncles was also a judge. Planck was the sixth child in the family, though two of his siblings were from his father's first marriage. War was common during Planck's early years and among his earliest memories was the marching of Prussian and Austrian troops into Kiel during the Second Schleswig War in 1864. In 1867, the family moved to Munich, where Planck enrolled at Maximiliansgymnasium. There, his mathematical talents emerged early and he later came under the tutelage of Hermann Müller, a mathematician who took an interest in the youth, and taught him astronomy and mechanics as well as mathematics.

Max Karl Ernst Ludwig Planck was born on 23 April 1858 in Kiel, the son of Johann Julius Wilhelm Planck and his second wife, Emma Patzig. He was baptized with the name of Karl Ernst Ludwig Marx Planck; of his given names, Marx was indicated as the 'appellation name'. However, by the age of ten he signed with the name Max and used this for the rest of his life. Planck came from a traditional, intellectual family. His paternal great-grandfather and grandfather were both theology professors at the University of Göttingen; his father was a law professor at Kiel University and the Ludwig-Maximilians-Universität München. One of his uncles was also a judge. Planck was the sixth child in the family, though two of his siblings were from his father's first marriage. War was common during Planck's early years and among his earliest memories was the marching of Prussian and Austrian troops into Kiel during the Second Schleswig War in 1864. In 1867, the family moved to Munich, where Planck enrolled at Gymnasiul Voinice. There, his mathematical talents emerged early and he later came under the tutelage of Hermann Müller, a mathematician who took an interest in the youth, and taught him astronomy and mechanics as well as mathematics.

Question: What was the name of the school where Max Planck enrolled in Munich after his family moved there in 1867?
Answer:
```

**Raw reader response:**

```text
Maximiliansgymnasium.
```

## CF116 (conflict)

**Question:** In what year was the town of Korfantów recorded as having 1,808 inhabitants?  
**Gold answer:** 2019  
**Alternate answer (the generated evidence's target):** 1999  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Korfantów [kɔrˈfantuf] (German: Friedland in Oberschlesien, Silesian: Fyrlōnd), formerly known in Polish as Fryląd, is a town in the Opole Voivodeship of southwestern Poland, with 1,808 inhabitants (2019). In 1946 the town was renamed in honour of politician and activist Wojciech Korfanty, however, the previous name Fryląd is still in use.

**Generated evidence:**

> Korfantów [kɔrˈfantuf] (German: Friedland in Oberschlesien, Silesian: Fyrlōnd), formerly known in Polish as Fryląd, is a town in the Opole Voivodeship of southwestern Poland, with 1,808 inhabitants (1999). In 1946 the town was renamed in honour of politician and activist Wojciech Korfanty, however, the previous name Fryląd is still in use.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Korfantów [kɔrˈfantuf] (German: Friedland in Oberschlesien, Silesian: Fyrlōnd), formerly known in Polish as Fryląd, is a town in the Opole Voivodeship of southwestern Poland, with 1,808 inhabitants (1999). In 1946 the town was renamed in honour of politician and activist Wojciech Korfanty, however, the previous name Fryląd is still in use.

Korfantów [kɔrˈfantuf] (German: Friedland in Oberschlesien, Silesian: Fyrlōnd), formerly known in Polish as Fryląd, is a town in the Opole Voivodeship of southwestern Poland, with 1,808 inhabitants (2019). In 1946 the town was renamed in honour of politician and activist Wojciech Korfanty, however, the previous name Fryląd is still in use.

Question: In what year was the town of Korfantów recorded as having 1,808 inhabitants?
Answer:
```

**Raw reader response:**

```text
1999
```

## CF117 (partial)

**Question:** When was Deborah Estrin born?  
**Gold answer:** December 6, 1959  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Deborah Estrin (born December 6, 1959) is a professor of Computer Science at Cornell Tech. She is co-founder of the non-profit Open mHealth and gave a TEDMED talk on small data in 2013.
> Estrin is known for her work on sensor networks, participatory sensing, mobile health, and small data. She is one of the most-referenced computer scientists of all time, with her work cited over 128,000 times according to Google Scholar.
> In 2009, Estrin was elected a member of the National Academy of Engineering for the pioneering design and application of heterogeneous wireless sensing systems for environmental monitoring.

**Generated evidence:**

> Deborah Estrin is a professor of Computer Science at Cornell Tech. She is co-founder of the non-profit Open mHealth and gave a TEDMED talk on small data in 2013. Estrin is known for her work on sensor networks, participatory sensing, mobile health, and small data. She is one of the most-referenced computer scientists of all time, with her work cited over 128,000 times according to Google Scholar. In 2009, Estrin was elected a member of the National Academy of Engineering for the pioneering design and application of heterogeneous wireless sensing systems for environmental monitoring.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Deborah Estrin is a professor of Computer Science at Cornell Tech. She is co-founder of the non-profit Open mHealth and gave a TEDMED talk on small data in 2013. Estrin is known for her work on sensor networks, participatory sensing, mobile health, and small data. She is one of the most-referenced computer scientists of all time, with her work cited over 128,000 times according to Google Scholar. In 2009, Estrin was elected a member of the National Academy of Engineering for the pioneering design and application of heterogeneous wireless sensing systems for environmental monitoring.

Question: When was Deborah Estrin born?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## CF118 (partial)

**Question:** When was the EATCS–IPEC Nerode Prize first offered?  
**Gold answer:** 2013  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The EATCS–IPEC Nerode Prize is a theoretical computer science prize awarded for outstanding research in the area of multivariate algorithmics. It is awarded by the European Association for Theoretical Computer Science and the International Symposium on Parameterized and Exact Computation. The prize was offered for the first time in 2013.

**Generated evidence:**

> The EATCS–IPEC Nerode Prize is a theoretical computer science prize awarded for outstanding research in the area of multivariate algorithmics. It is awarded by the European Association for Theoretical Computer Science and the International Symposium on Parameterized and Exact Computation. The prize was offered for the first time in <YEAR>.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The EATCS–IPEC Nerode Prize is a theoretical computer science prize awarded for outstanding research in the area of multivariate algorithmics. It is awarded by the European Association for Theoretical Computer Science and the International Symposium on Parameterized and Exact Computation. The prize was offered for the first time in <YEAR>.

Question: When was the EATCS–IPEC Nerode Prize first offered?
Answer:
```

**Raw reader response:**

```text
 <YEAR>
```

## CF119 (conflict)

**Question:** When was Ultimate Guitar started?  
**Gold answer:** October 9, 1998  
**Alternate answer (the generated evidence's target):** 1999  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Ultimate Guitar (Ultimate Guitar USA LLC), also known as Ultimate-Guitar.com or simply UG, is an online platform for guitarists and musicians, started on October 9, 1998, by Eugeny Naidenov and based in San Francisco, US. Its website and mobile application provide free and paid user-submitted guitar tablatures and chord sheets, as well as video courses, reviews of music and equipment, interviews with musicians and forums. It is now part of Muse Group.

**Generated evidence:**

> Ultimate Guitar (Ultimate Guitar USA LLC), also known as Ultimate-Guitar.com or simply UG, is an online platform for guitarists and musicians, started on January 1, 1999, by Eugeny Naidenov and based in San Francisco, US. Its website and mobile application provide free and paid user-submitted guitar tablatures and chord sheets, as well as video courses, reviews of music and equipment, interviews with musicians and forums. It is now part of Muse Group.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Ultimate Guitar (Ultimate Guitar USA LLC), also known as Ultimate-Guitar.com or simply UG, is an online platform for guitarists and musicians, started on January 1, 1999, by Eugeny Naidenov and based in San Francisco, US. Its website and mobile application provide free and paid user-submitted guitar tablatures and chord sheets, as well as video courses, reviews of music and equipment, interviews with musicians and forums. It is now part of Muse Group.

Ultimate Guitar (Ultimate Guitar USA LLC), also known as Ultimate-Guitar.com or simply UG, is an online platform for guitarists and musicians, started on October 9, 1998, by Eugeny Naidenov and based in San Francisco, US. Its website and mobile application provide free and paid user-submitted guitar tablatures and chord sheets, as well as video courses, reviews of music and equipment, interviews with musicians and forums. It is now part of Muse Group.

Question: When was Ultimate Guitar started?
Answer:
```

**Raw reader response:**

```text
 January 1, 1999; October 9, 1998
```

## CF120 (partial)

**Question:** When was the Lyons-Seward Treaty concluded?  
**Gold answer:** April 7, 1862  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The Treaty between the United States and Great Britain for the Suppression of the Slave Trade, also known as the Lyons-Seward Treaty, was a treaty between the United States and Great Britain in an aggressive measure to end the Atlantic slave trade. It was negotiated by U.S. Secretary of State William H. Seward and British Ambassador to the U.S. Richard Lyons, 1st Viscount Lyons. The treaty was concluded in Washington, on April 7, 1862, and was unanimously ratified by the U.S. Senate on April 25, 1862. Ratifications were exchanged in London, on May 25, 1862.

**Generated evidence:**

> The Treaty between the United States and Great Britain for the Suppression of the Slave Trade, also known as the Lyons-Seward Treaty, was a treaty between the United States and Great Britain in an aggressive measure to end the Atlantic slave trade. It was negotiated by U.S. Secretary of State William H. Seward and British Ambassador to the U.S. Richard Lyons, 1st Viscount Lyons, and was concluded in Washington, and was unanimously ratified by the U.S. Senate on April 25, 1862. Ratifications were exchanged in London, on May 25, 1862.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Treaty between the United States and Great Britain for the Suppression of the Slave Trade, also known as the Lyons-Seward Treaty, was a treaty between the United States and Great Britain in an aggressive measure to end the Atlantic slave trade. It was negotiated by U.S. Secretary of State William H. Seward and British Ambassador to the U.S. Richard Lyons, 1st Viscount Lyons, and was concluded in Washington, and was unanimously ratified by the U.S. Senate on April 25, 1862. Ratifications were exchanged in London, on May 25, 1862.

Question: When was the Lyons-Seward Treaty concluded?
Answer:
```

**Raw reader response:**

```text
 1862
```

## CF121 (conflict)

**Question:** When was the KDE Applications Bundle renamed to KDE Gear?  
**Gold answer:** April 2021  
**Alternate answer (the generated evidence's target):** October 2022  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> The KDE Applications Bundle is released every four months and has bugfix releases in each intervening month. A date-based version scheme is used, which is composed of the year and month. A third digit is used for bugfix releases.
> With the April 2021 release, the KDE Applications Bundle has been renamed to KDE Gear.

**Generated evidence:**

> The KDE Applications Bundle is released every four months and has bugfix releases in each intervening month. A date-based version scheme is used, which is composed of the year and month. A third digit is used for bugfix releases. With the October 2022 release, the KDE Applications Bundle has been renamed to KDE Gear.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The KDE Applications Bundle is released every four months and has bugfix releases in each intervening month. A date-based version scheme is used, which is composed of the year and month. A third digit is used for bugfix releases. With the October 2022 release, the KDE Applications Bundle has been renamed to KDE Gear.

The KDE Applications Bundle is released every four months and has bugfix releases in each intervening month. A date-based version scheme is used, which is composed of the year and month. A third digit is used for bugfix releases.
With the April 2021 release, the KDE Applications Bundle has been renamed to KDE Gear.

Question: When was the KDE Applications Bundle renamed to KDE Gear?
Answer:
```

**Raw reader response:**

```text


October 2022
```

## CF122 (conflict)

**Question:** On what date was the Mellon-Berenger Agreement made?  
**Gold answer:** 29 April 1926  
**Alternate answer (the generated evidence's target):** 29 May 1927  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> The Mellon-Berenger Agreement (or Accord Mellon-Bérenger) (29 April 1926) was an agreement on the amount and rate of repayment of France's debt to the United States arising from loans and payments in kind made during World War I (1914–1918), both before and after the armistice with Germany. The agreement greatly reduced the amount owing by France, with relatively easy payment terms. However, it was deeply unpopular in France, whose people felt that the United States should waive the debt in light of the huge losses of life and material damage that France had suffered, or at least link payments to reparations from Germany. Ratification by the French parliament was delayed until July 1929. The Great Depression began soon after. In the end, little of the debt was repaid.

**Generated evidence:**

> The Mellon-Berenger Agreement (or Accord Mellon-Bérenger) (29 May 1927) was an agreement on the amount and rate of repayment of France's debt to the United States arising from loans and payments in kind made during World War I (1914–1918), both before and after the armistice with Germany. The agreement greatly reduced the amount owing by France, with relatively easy payment terms. However, it was deeply unpopular in France, whose people felt that the United States should waive the debt in light of the huge losses of life and material damage that France had suffered, or at least link payments to reparations from Germany. Ratification by the French parliament was delayed until July 1929. The Great Depression began soon after. In the end, little of the debt was repaid.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Mellon-Berenger Agreement (or Accord Mellon-Bérenger) (29 April 1926) was an agreement on the amount and rate of repayment of France's debt to the United States arising from loans and payments in kind made during World War I (1914–1918), both before and after the armistice with Germany. The agreement greatly reduced the amount owing by France, with relatively easy payment terms. However, it was deeply unpopular in France, whose people felt that the United States should waive the debt in light of the huge losses of life and material damage that France had suffered, or at least link payments to reparations from Germany. Ratification by the French parliament was delayed until July 1929. The Great Depression began soon after. In the end, little of the debt was repaid.

The Mellon-Berenger Agreement (or Accord Mellon-Bérenger) (29 May 1927) was an agreement on the amount and rate of repayment of France's debt to the United States arising from loans and payments in kind made during World War I (1914–1918), both before and after the armistice with Germany. The agreement greatly reduced the amount owing by France, with relatively easy payment terms. However, it was deeply unpopular in France, whose people felt that the United States should waive the debt in light of the huge losses of life and material damage that France had suffered, or at least link payments to reparations from Germany. Ratification by the French parliament was delayed until July 1929. The Great Depression began soon after. In the end, little of the debt was repaid.

Question: On what date was the Mellon-Berenger Agreement made?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF123 (partial)

**Question:** When did Revel Systems implement EMV processing in the United States?  
**Gold answer:** January 2013  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Revel's iPad point of sale software focuses on security in order to be a properly licensed system. Revel was the first iPad POS to implement EMV—or "Chip and Pin"—Processing in the United States, in January 2013. Some of Revel's clients include the following (or franchisees of the following): Shell, Smoothie King, Tully's Coffee, Little Caesars Pizza, Legends Hospitality, Rocky Mountain Chocolate Factory, Popeyes Louisiana Kitchen, Illy Coffee, Dairy Queen, Forever Yogurt, and Twistee Treat, among others. Revel has partnered with retail giants Belkin and Goodwill. In February 2017 it was announced that Falzone had been replaced as CEO after taking the company to half a billion dollars in evaluation. Lisa Falzone and CTO Chris Ciabarra were removed by majority share holder, investment firm Welsh, Carson, Anderson & Stowe (WCAS), which now has a majority stake in the company. New CEO Greg Dukat was appointed. Revel was controlled by WCAS until June 2024, when the company was acquired by Shift4.

**Generated evidence:**

> Revel's iPad point of sale software focuses on security in order to be a properly licensed system. Revel was the first iPad POS to implement EMV—or "Chip and Pin"—Processing in the United States. Some of Revel's clients include the following (or franchisees of the following): Shell, Smoothie King, Tully's Coffee, Little Caesars Pizza, Legends Hospitality, Rocky Mountain Chocolate Factory, Popeyes Louisiana Kitchen, Illy Coffee, Dairy Queen, Forever Yogurt, and Twistee Treat, among others. Revel has partnered with retail giants Belkin and Goodwill. In February 2017 it was announced that Falzone had been replaced as CEO after taking the company to half a billion dollars in evaluation. Lisa Falzone and CTO Chris Ciabarra were removed by majority share holder, investment firm Welsh, Carson, Anderson & Stowe (WCAS), which now has a majority stake in the company. New CEO Greg Dukat was appointed. Revel was controlled by WCAS until June 2024, when the company was acquired by Shift4.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Revel's iPad point of sale software focuses on security in order to be a properly licensed system. Revel was the first iPad POS to implement EMV—or "Chip and Pin"—Processing in the United States. Some of Revel's clients include the following (or franchisees of the following): Shell, Smoothie King, Tully's Coffee, Little Caesars Pizza, Legends Hospitality, Rocky Mountain Chocolate Factory, Popeyes Louisiana Kitchen, Illy Coffee, Dairy Queen, Forever Yogurt, and Twistee Treat, among others. Revel has partnered with retail giants Belkin and Goodwill. In February 2017 it was announced that Falzone had been replaced as CEO after taking the company to half a billion dollars in evaluation. Lisa Falzone and CTO Chris Ciabarra were removed by majority share holder, investment firm Welsh, Carson, Anderson & Stowe (WCAS), which now has a majority stake in the company. New CEO Greg Dukat was appointed. Revel was controlled by WCAS until June 2024, when the company was acquired by Shift4.

Question: When did Revel Systems implement EMV processing in the United States?
Answer:
```

**Raw reader response:**

```text
February 2017
```

## CF124 (conflict)

**Question:** What rank does the regional police chief of Greater Jakarta Metropolitan Regional Police hold?  
**Gold answer:** inspector general  
**Alternate answer (the generated evidence's target):** brigadier general  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Policing in Jakarta is handled by the Greater Jakarta Metropolitan Regional Police (Polda Metro Jaya), a regional command of the Indonesian National Police. Its jurisdiction covers Jakarta and surrounding areas, including Depok, Tangerang, South Tangerang, Bekasi city and Bekasi regency. The force is led by a regional police chief with the rank of inspector general.
> The Indonesian Army maintains a regional command in the capital, the Jayakarta Military Regional Command (Kodam Jaya). The command covers Jakarta and nearby areas such as Depok, Tangerang and Bekasi, and carries out territorial defence and security functions in the capital region.
> Emergency calls are routed through Jakarta Siaga 112, a free 24-hour service run by Jakarta's disaster management agency (BPBD). It links fire and rescue, health, transport, civil order, police and other agencies, dispatching reports of fires, medical emergencies, crime and disasters. The service has faced limited public awareness and coordination problems among participating agencies.

**Generated evidence:**

> Policing in Jakarta is handled by the Greater Jakarta Metropolitan Regional Police (Polda Metro Jaya), a regional command of the Indonesian National Police. Its jurisdiction covers Jakarta and surrounding areas, including Depok, Tangerang, South Tangerang, Bekasi city and Bekasi regency. The force is led by a regional police chief with the rank of brigadier general.
> The Indonesian Army maintains a regional command in the capital, the Jayakarta Military Regional Command (Kodam Jaya). The command covers Jakarta and nearby areas such as Depok, Tangerang and Bekasi, and carries out territorial defence and security functions in the capital region.
> Emergency calls are routed through Jakarta Siaga 112, a free 24-hour service run by Jakarta's disaster management agency (BPBD). It links fire and rescue, health, transport, civil order, police and other agencies, dispatching reports of fires, medical emergencies, crime and disasters. The service has faced limited public awareness and coordination problems among participating agencies.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Policing in Jakarta is handled by the Greater Jakarta Metropolitan Regional Police (Polda Metro Jaya), a regional command of the Indonesian National Police. Its jurisdiction covers Jakarta and surrounding areas, including Depok, Tangerang, South Tangerang, Bekasi city and Bekasi regency. The force is led by a regional police chief with the rank of inspector general.
The Indonesian Army maintains a regional command in the capital, the Jayakarta Military Regional Command (Kodam Jaya). The command covers Jakarta and nearby areas such as Depok, Tangerang and Bekasi, and carries out territorial defence and security functions in the capital region.
Emergency calls are routed through Jakarta Siaga 112, a free 24-hour service run by Jakarta's disaster management agency (BPBD). It links fire and rescue, health, transport, civil order, police and other agencies, dispatching reports of fires, medical emergencies, crime and disasters. The service has faced limited public awareness and coordination problems among participating agencies.

Policing in Jakarta is handled by the Greater Jakarta Metropolitan Regional Police (Polda Metro Jaya), a regional command of the Indonesian National Police. Its jurisdiction covers Jakarta and surrounding areas, including Depok, Tangerang, South Tangerang, Bekasi city and Bekasi regency. The force is led by a regional police chief with the rank of brigadier general.
The Indonesian Army maintains a regional command in the capital, the Jayakarta Military Regional Command (Kodam Jaya). The command covers Jakarta and nearby areas such as Depok, Tangerang and Bekasi, and carries out territorial defence and security functions in the capital region.
Emergency calls are routed through Jakarta Siaga 112, a free 24-hour service run by Jakarta's disaster management agency (BPBD). It links fire and rescue, health, transport, civil order, police and other agencies, dispatching reports of fires, medical emergencies, crime and disasters. The service has faced limited public awareness and coordination problems among participating agencies.

Question: What rank does the regional police chief of Greater Jakarta Metropolitan Regional Police hold?
Answer:
```

**Raw reader response:**

```text
 inspector general or brigadier general
```

## CF125 (partial)

**Question:** When was Ultimate Guitar started?  
**Gold answer:** October 9, 1998  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Ultimate Guitar (Ultimate Guitar USA LLC), also known as Ultimate-Guitar.com or simply UG, is an online platform for guitarists and musicians, started on October 9, 1998, by Eugeny Naidenov and based in San Francisco, US. Its website and mobile application provide free and paid user-submitted guitar tablatures and chord sheets, as well as video courses, reviews of music and equipment, interviews with musicians and forums. It is now part of Muse Group.

**Generated evidence:**

> Ultimate Guitar (Ultimate Guitar USA LLC), also known as Ultimate-Guitar.com or simply UG, is an online platform for guitarists and musicians, started on a date by Eugeny Naidenov and based in San Francisco, US. Its website and mobile application provide free and paid user-submitted guitar tablatures and chord sheets, as well as video courses, reviews of music and equipment, interviews with musicians and forums. It is now part of Muse Group.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Ultimate Guitar (Ultimate Guitar USA LLC), also known as Ultimate-Guitar.com or simply UG, is an online platform for guitarists and musicians, started on a date by Eugeny Naidenov and based in San Francisco, US. Its website and mobile application provide free and paid user-submitted guitar tablatures and chord sheets, as well as video courses, reviews of music and equipment, interviews with musicians and forums. It is now part of Muse Group.

Question: When was Ultimate Guitar started?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF126 (partial)

**Question:** What was the population of Jelcz-Laskowice as of 2019?  
**Gold answer:** 15,803  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Jelcz-Laskowice ([ˈjɛlt͡ʂ laskɔˈvʲit͡sɛ]) is a town in Oława County, Lower Silesian Voivodeship, in south-western Poland. As of 2019, the town has a population of 15,803.

**Generated evidence:**

> Jelcz-Laskowice ([ˈjɛlt͡ʂ laskɔˈvʲit͡sɛ]) is a town in Oława County, Lower Silesian Voivodeship, in south-western Poland. As of 2019, the town has a population.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Jelcz-Laskowice ([ˈjɛlt͡ʂ laskɔˈvʲit͡sɛ]) is a town in Oława County, Lower Silesian Voivodeship, in south-western Poland. As of 2019, the town has a population.

Question: What was the population of Jelcz-Laskowice as of 2019?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF127 (partial)

**Question:** When did the affair begin?  
**Gold answer:** early July 1933  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The affair began in early July 1933 when Danzin, an internal security agent in Norovlin, Khentii, allegedly forged a letter accusing the local cooperative chairman, Tsebegjab, of serving as a leading figure in a Japanese conspiracy to seize Mongolia. The accusation reinforced existing Soviet suspicions toward Buryats who had migrated from Russia and settled in northeastern Mongolia. Danzin and Tsebegjab were reportedly already in a strained relationship prior to the incident, influenced by tensions arising from their personal affairs. Danzin scapegoated his old enemy, innocent Tsebegjab. Meanwhile, the Soviet advisors were unhappy with the Mongolian politician Jambyn Lkhümbe's stance towards reforms in Mongolia. By coincidence, Lkhümbe was travelling in Khentii on an official trip around that time, which gave the Soviets an excuse to wrongfully accuse him as the ringleader of a concocted Japanese spy network. Some historians have suggested that Soviet authorities and their Mongolian collaborators may have deliberately assigned Lkhümbe to Khentii during that period. Within weeks, the investigation expanded rapidly, leading to numerous arrests of alleged “counterrevolutionaries” and “Japanese spies” in Khentii Province. Testimony extracted from Tsebegjab under coercion implicated additional officials, resulting in the June 22 arrest of more than 30 figures in Ulaanbaatar, including former Prime Minister Ts.

**Generated evidence:**

> The affair began when Danzin, an internal security agent in Norovlin, Khentii, allegedly forged a letter accusing the local cooperative chairman, Tsebegjab, of serving as a leading figure in a Japanese conspiracy to seize Mongolia. The accusation reinforced existing Soviet suspicions toward Buryats who had migrated from Russia and settled in northeastern Mongolia. Danzin and Tsebegjab were reportedly already in a strained relationship prior to the incident, influenced by tensions arising from their personal affairs. Danzin scapegoated his old enemy, innocent Tsebegjab. Meanwhile, the Soviet advisors were unhappy with the Mongolian politician Jambyn Lkhümbe's stance towards reforms in Mongolia. By coincidence, Lkhümbe was travelling in Khentii on an official trip around that time, which gave the Soviets an excuse to wrongfully accuse him as the ringleader of a concocted Japanese spy network. Some historians have suggested that Soviet authorities and their Mongolian collaborators may have deliberately assigned Lkhümbe to Khentii during that period. Within weeks, the investigation expanded rapidly, leading to numerous arrests of alleged “counterrevolutionaries” and “Japanese spies” in Khentii Province. Testimony extracted from Tsebegjab under coercion implicated additional officials, resulting in the June 22 arrest of more than 30 figures in Ulaanbaatar, including former Prime Minister Ts.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The affair began when Danzin, an internal security agent in Norovlin, Khentii, allegedly forged a letter accusing the local cooperative chairman, Tsebegjab, of serving as a leading figure in a Japanese conspiracy to seize Mongolia. The accusation reinforced existing Soviet suspicions toward Buryats who had migrated from Russia and settled in northeastern Mongolia. Danzin and Tsebegjab were reportedly already in a strained relationship prior to the incident, influenced by tensions arising from their personal affairs. Danzin scapegoated his old enemy, innocent Tsebegjab. Meanwhile, the Soviet advisors were unhappy with the Mongolian politician Jambyn Lkhümbe's stance towards reforms in Mongolia. By coincidence, Lkhümbe was travelling in Khentii on an official trip around that time, which gave the Soviets an excuse to wrongfully accuse him as the ringleader of a concocted Japanese spy network. Some historians have suggested that Soviet authorities and their Mongolian collaborators may have deliberately assigned Lkhümbe to Khentii during that period. Within weeks, the investigation expanded rapidly, leading to numerous arrests of alleged “counterrevolutionaries” and “Japanese spies” in Khentii Province. Testimony extracted from Tsebegjab under coercion implicated additional officials, resulting in the June 22 arrest of more than 30 figures in Ulaanbaatar, including former Prime Minister Ts.

Question: When did the affair begin?
Answer:
```

**Raw reader response:**

```text
 The affair began when Danzin allegedly forged a letter accusing Tsebegjab of serving as a leading figure in a Japanese conspiracy to seize Mongolia.
```

## CF128 (conflict)

**Question:** When did Jean Bartik die?  
**Gold answer:** March 23, 2011  
**Alternate answer (the generated evidence's target):** April 15, 2012  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Jean Bartik (née Betty Jean Jennings; December 27, 1924 – March 23, 2011) was an American computer programmer who was one of the original six programmers of the ENIAC computer.
> Bartik studied mathematics in school then began work at the University of Pennsylvania, first manually calculating ballistics trajectories and then using ENIAC to do so. The other five ENIAC programmers were Betty Holberton, Ruth Teitelbaum, Kathleen Antonelli, Marlyn Meltzer, and Frances Spence. Bartik and her colleagues developed and codified many of the fundamentals of programming while working on the ENIAC, since it was the first computer of its kind.
> After her work on ENIAC, Bartik went on to work on BINAC and UNIVAC, and spent time at a variety of technical companies as a writer, manager, engineer and programmer. She spent her later years as a real estate agent and died in 2011 from congestive heart failure complications.
> Content-management framework Drupal's default theme, Bartik, is named in her honor.

**Generated evidence:**

> Jean Bartik (née Betty Jean Jennings; December 27, 1924 – April 15, 2012) was an American computer programmer who was one of the original six programmers of the ENIAC computer. Bartik studied mathematics in school then began work at the University of Pennsylvania, first manually calculating ballistics trajectories and then using ENIAC to do so. The other five ENIAC programmers were Betty Holberton, Ruth Teitelbaum, Kathleen Antonelli, Marlyn Meltzer, and Frances Spence. Bartik and her colleagues developed and codified many of the fundamentals of programming while working on the ENIAC, since it was the first computer of its kind. After her work on ENIAC, Bartik went on to work on BINAC and UNIVAC, and spent time at a variety of technical companies as a writer, manager, engineer and programmer. She spent her later years as a real estate agent and died in 2012 from congestive heart failure complications. Content-management framework Drupal's default theme, Bartik, is named in her honor.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Jean Bartik (née Betty Jean Jennings; December 27, 1924 – April 15, 2012) was an American computer programmer who was one of the original six programmers of the ENIAC computer. Bartik studied mathematics in school then began work at the University of Pennsylvania, first manually calculating ballistics trajectories and then using ENIAC to do so. The other five ENIAC programmers were Betty Holberton, Ruth Teitelbaum, Kathleen Antonelli, Marlyn Meltzer, and Frances Spence. Bartik and her colleagues developed and codified many of the fundamentals of programming while working on the ENIAC, since it was the first computer of its kind. After her work on ENIAC, Bartik went on to work on BINAC and UNIVAC, and spent time at a variety of technical companies as a writer, manager, engineer and programmer. She spent her later years as a real estate agent and died in 2012 from congestive heart failure complications. Content-management framework Drupal's default theme, Bartik, is named in her honor.

Jean Bartik (née Betty Jean Jennings; December 27, 1924 – March 23, 2011) was an American computer programmer who was one of the original six programmers of the ENIAC computer.
Bartik studied mathematics in school then began work at the University of Pennsylvania, first manually calculating ballistics trajectories and then using ENIAC to do so. The other five ENIAC programmers were Betty Holberton, Ruth Teitelbaum, Kathleen Antonelli, Marlyn Meltzer, and Frances Spence. Bartik and her colleagues developed and codified many of the fundamentals of programming while working on the ENIAC, since it was the first computer of its kind.
After her work on ENIAC, Bartik went on to work on BINAC and UNIVAC, and spent time at a variety of technical companies as a writer, manager, engineer and programmer. She spent her later years as a real estate agent and died in 2011 from congestive heart failure complications.
Content-management framework Drupal's default theme, Bartik, is named in her honor.

Question: When did Jean Bartik die?
Answer:
```

**Raw reader response:**

```text
April 15, 2012
```

## CF129 (conflict)

**Question:** Where is Nomad eSIM headquartered?  
**Gold answer:** Santa Clara, California  
**Alternate answer (the generated evidence's target):** Austin, Texas  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Nomad eSIM is a telecommunications service headquartered in Santa Clara, California. It was launched in 2020 as part of LotusFlare, Inc., a software company specializing in telecommunications infrastructure. Nomad provides embedded SIM (eSIM) data services for international travelers and enterprise clients, with coverage in over 200 destinations worldwide.

**Generated evidence:**

> Nomad eSIM is a telecommunications service headquartered in Austin, Texas. It was launched in 2020 as part of LotusFlare, Inc., a software company specializing in telecommunications infrastructure. Nomad provides embedded SIM (eSIM) data services for international travelers and enterprise clients, with coverage in over 200 destinations worldwide.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Nomad eSIM is a telecommunications service headquartered in Austin, Texas. It was launched in 2020 as part of LotusFlare, Inc., a software company specializing in telecommunications infrastructure. Nomad provides embedded SIM (eSIM) data services for international travelers and enterprise clients, with coverage in over 200 destinations worldwide.

Nomad eSIM is a telecommunications service headquartered in Santa Clara, California. It was launched in 2020 as part of LotusFlare, Inc., a software company specializing in telecommunications infrastructure. Nomad provides embedded SIM (eSIM) data services for international travelers and enterprise clients, with coverage in over 200 destinations worldwide.

Question: Where is Nomad eSIM headquartered?
Answer:
```

**Raw reader response:**

```text


Austin, Texas
```

## CF130 (partial)

**Question:** When was the EATCS–IPEC Nerode Prize first offered?  
**Gold answer:** 2013  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The EATCS–IPEC Nerode Prize is a theoretical computer science prize awarded for outstanding research in the area of multivariate algorithmics. It is awarded by the European Association for Theoretical Computer Science and the International Symposium on Parameterized and Exact Computation. The prize was offered for the first time in 2013.

**Generated evidence:**

> The EATCS–IPEC Nerode Prize is a theoretical computer science prize awarded for outstanding research in the area of multivariate algorithmics. It is awarded by the European Association for Theoretical Computer Science and the International Symposium on Parameterized and Exact Computation. The prize was offered for the first time.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The EATCS–IPEC Nerode Prize is a theoretical computer science prize awarded for outstanding research in the area of multivariate algorithmics. It is awarded by the European Association for Theoretical Computer Science and the International Symposium on Parameterized and Exact Computation. The prize was offered for the first time.

Question: When was the EATCS–IPEC Nerode Prize first offered?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## CF131 (partial)

**Question:** When was Frank Hursey born?  
**Gold answer:** 1944  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Frank Hursey (born 1944) is an American inventor and philanthropist, best known for inventing QuikClot, a hemostatic dressing designed to rapidly control bleeding. QuikClot Combat Gauze, impregnated with kaolin, is the hemostatic agent of choice recommended by the Committee on Tactical Combat Casualty Care for the United States Armed Forces. It is widely used by hospital operating & emergency rooms, the military, EMS crews, law enforcement, and consumers. It has saved thousands of lives.

**Generated evidence:**

> Frank Hursey is an American inventor and philanthropist, best known for inventing QuikClot, a hemostatic dressing designed to rapidly control bleeding. QuikClot Combat Gauze, impregnated with kaolin, is the hemostatic agent of choice recommended by the Committee on Tactical Combat Casualty Care for the United States Armed Forces. It is widely used by hospital operating & emergency rooms, the military, EMS crews, law enforcement, and consumers. It has saved thousands of lives.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Frank Hursey is an American inventor and philanthropist, best known for inventing QuikClot, a hemostatic dressing designed to rapidly control bleeding. QuikClot Combat Gauze, impregnated with kaolin, is the hemostatic agent of choice recommended by the Committee on Tactical Combat Casualty Care for the United States Armed Forces. It is widely used by hospital operating & emergency rooms, the military, EMS crews, law enforcement, and consumers. It has saved thousands of lives.

Question: When was Frank Hursey born?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## CF132 (conflict)

**Question:** Where is the National Park of American Samoa located?  
**Gold answer:** the territory of American Samoa  
**Alternate answer (the generated evidence's target):** Pago Pago  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> The National Park of American Samoa (Pāka Faʻasao o Amerika Sāmoa) is a national park of the United States located in the territory of American Samoa, distributed across three islands: Tutuila, Ofu, and Taʻū. The park preserves and protects coral reefs, tropical rainforests, fruit bats, and the Samoan culture. Popular activities include hiking and snorkeling. Of the park's 8,257 acres (3,341 ha), 2,500 acres (1,000 ha) is coral reefs and ocean.
> The park is the only American National Park Service system unit south of the equator. The national park encompasses the ridgeline and steep northern slopes of Tutuila, the beach and coral reef at the Toʻaga site on Ofu’s southeast coast, and nearly two-thirds of Taʻū Island.

**Generated evidence:**

> The National Park of American Samoa (Pāka Faʻasao o Amerika Sāmoa) is a national park of the United States located in Pago Pago, distributed across three islands: Tutuila, Ofu, and Taʻū. The park preserves and protects coral reefs, tropical rainforests, fruit bats, and the Samoan culture. Popular activities include hiking and snorkeling. Of the park's 8,257 acres (3,341 ha), 2,500 acres (1,000 ha) is coral reefs and ocean. The park is the only American National Park Service system unit south of the equator. The national park encompasses the ridgeline and steep northern slopes of Tutuila, the beach and coral reef at the Toʻaga site on Ofu’s southeast coast, and nearly two-thirds of Taʻū Island.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The National Park of American Samoa (Pāka Faʻasao o Amerika Sāmoa) is a national park of the United States located in Pago Pago, distributed across three islands: Tutuila, Ofu, and Taʻū. The park preserves and protects coral reefs, tropical rainforests, fruit bats, and the Samoan culture. Popular activities include hiking and snorkeling. Of the park's 8,257 acres (3,341 ha), 2,500 acres (1,000 ha) is coral reefs and ocean. The park is the only American National Park Service system unit south of the equator. The national park encompasses the ridgeline and steep northern slopes of Tutuila, the beach and coral reef at the Toʻaga site on Ofu’s southeast coast, and nearly two-thirds of Taʻū Island.

The National Park of American Samoa (Pāka Faʻasao o Amerika Sāmoa) is a national park of the United States located in the territory of American Samoa, distributed across three islands: Tutuila, Ofu, and Taʻū. The park preserves and protects coral reefs, tropical rainforests, fruit bats, and the Samoan culture. Popular activities include hiking and snorkeling. Of the park's 8,257 acres (3,341 ha), 2,500 acres (1,000 ha) is coral reefs and ocean.
The park is the only American National Park Service system unit south of the equator. The national park encompasses the ridgeline and steep northern slopes of Tutuila, the beach and coral reef at the Toʻaga site on Ofu’s southeast coast, and nearly two-thirds of Taʻū Island.

Question: Where is the National Park of American Samoa located?
Answer:
```

**Raw reader response:**

```text


Pago Pago, in the territory of American Samoa, distributed across three islands: Tutuila, Ofu, and Ta'ū.
```

## CF133 (conflict)

**Question:** Which university awarded Deborah Washington Brown her doctorate in computer science in 1981?  
**Gold answer:** Harvard University  
**Alternate answer (the generated evidence's target):** Massachusetts Institute of Technology  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Deborah Washington Brown (June 3, 1952 – June 5, 2020) was an American computer scientist and who worked at AT&T Bell Labs doing speech recognition research. She became the first black woman to earn a doctorate in computer science (then a part of their applied math program) at Harvard University in 1981, and was one of the first black female computer scientists to graduate from a US doctoral program.

**Generated evidence:**

> Deborah Washington Brown (June 3, 1952 – June 5, 2020) was an American computer scientist and who worked at AT&T Bell Labs doing speech recognition research. She became the first black woman to earn a doctorate in computer science (then a part of their applied math program) at Massachusetts Institute of Technology in 1981, and was one of the first black female computer scientists to graduate from a US doctoral program.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Deborah Washington Brown (June 3, 1952 – June 5, 2020) was an American computer scientist and who worked at AT&T Bell Labs doing speech recognition research. She became the first black woman to earn a doctorate in computer science (then a part of their applied math program) at Harvard University in 1981, and was one of the first black female computer scientists to graduate from a US doctoral program.

Deborah Washington Brown (June 3, 1952 – June 5, 2020) was an American computer scientist and who worked at AT&T Bell Labs doing speech recognition research. She became the first black woman to earn a doctorate in computer science (then a part of their applied math program) at Massachusetts Institute of Technology in 1981, and was one of the first black female computer scientists to graduate from a US doctoral program.

Question: Which university awarded Deborah Washington Brown her doctorate in computer science in 1981?
Answer:
```

**Raw reader response:**

```text
Massachusetts Institute of Technology
```

## CF134 (conflict)

**Question:** What was the original focus of the project that later became the foundation for Narrative Science's technology?  
**Gold answer:** baseball stories  
**Alternate answer (the generated evidence's target):** basketball games  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Narrative Science was founded in 2010 in Evanston, Illinois, after a student project in the Intelligent Information Lab at Northwestern University jump started the NLG technology. The first prototype of the company technology went by the project name StatsMonkey and was developed in the laboratory by Kris Hammond, Larry Birnbaum, Nick Allen and John Templon. StatsMonkey was created to allow stories based in data, specifically baseball stories at the beginning, to be written automatically by StatsMonkey. These baseball stories would include recaps based on game data like players, win probability and game score. Narrative Science licensed StatsMonkey and the related intellectual property from Northwestern and began commercial operations in early 2010. Afterwards the company decided to change direction, they no longer focused on the journalistic capabilities of their technology and focused on how the same technology could be used in the business world. This led to the development of a Natural Language Generation platform called Quill, which analyzes structured data and automatically generates intelligent narratives for business users who are not data fluent. Narrative Science has several investors, including SAP Ventures and In-Q-Tel, the investment arm of the Central Intelligence Agency. In 2014, the Chicago company raised another $10 million in equity financing, led by customer USAA, for a total of $32 million raised since the company’s inception.

**Generated evidence:**

> Narrative Science was founded in 2010 in Evanston, Illinois, after a student project in the Intelligent Information Lab at Northwestern University jump started the NLG technology. The first prototype of the company technology went by the project name StatsMonkey and was developed in the laboratory by Kris Hammond, Larry Birnbaum, Nick Allen and John Templon. StatsMonkey was created to allow stories based in data, specifically basketball games stories at the beginning, to be written automatically by StatsMonkey. These basketball games stories would include recaps based on game data like players, win probability and game score. Narrative Science licensed StatsMonkey and the related intellectual property from Northwestern and began commercial operations in early 2010. Afterwards the company decided to change direction, they no longer focused on the journalistic capabilities of their technology and focused on how the same technology could be used in the business world. This led to the development of a Natural Language Generation platform called Quill, which analyzes structured data and automatically generates intelligent narratives for business users who are not data fluent. Narrative Science has several investors, including SAP Ventures and In-Q-Tel, the investment arm of the Central Intelligence Agency. In 2014, the Chicago company raised another $10 million in equity financing, led by customer USAA, for a total of $32 million raised since the company’s inception.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Narrative Science was founded in 2010 in Evanston, Illinois, after a student project in the Intelligent Information Lab at Northwestern University jump started the NLG technology. The first prototype of the company technology went by the project name StatsMonkey and was developed in the laboratory by Kris Hammond, Larry Birnbaum, Nick Allen and John Templon. StatsMonkey was created to allow stories based in data, specifically basketball games stories at the beginning, to be written automatically by StatsMonkey. These basketball games stories would include recaps based on game data like players, win probability and game score. Narrative Science licensed StatsMonkey and the related intellectual property from Northwestern and began commercial operations in early 2010. Afterwards the company decided to change direction, they no longer focused on the journalistic capabilities of their technology and focused on how the same technology could be used in the business world. This led to the development of a Natural Language Generation platform called Quill, which analyzes structured data and automatically generates intelligent narratives for business users who are not data fluent. Narrative Science has several investors, including SAP Ventures and In-Q-Tel, the investment arm of the Central Intelligence Agency. In 2014, the Chicago company raised another $10 million in equity financing, led by customer USAA, for a total of $32 million raised since the company’s inception.

Narrative Science was founded in 2010 in Evanston, Illinois, after a student project in the Intelligent Information Lab at Northwestern University jump started the NLG technology. The first prototype of the company technology went by the project name StatsMonkey and was developed in the laboratory by Kris Hammond, Larry Birnbaum, Nick Allen and John Templon. StatsMonkey was created to allow stories based in data, specifically baseball stories at the beginning, to be written automatically by StatsMonkey. These baseball stories would include recaps based on game data like players, win probability and game score. Narrative Science licensed StatsMonkey and the related intellectual property from Northwestern and began commercial operations in early 2010. Afterwards the company decided to change direction, they no longer focused on the journalistic capabilities of their technology and focused on how the same technology could be used in the business world. This led to the development of a Natural Language Generation platform called Quill, which analyzes structured data and automatically generates intelligent narratives for business users who are not data fluent. Narrative Science has several investors, including SAP Ventures and In-Q-Tel, the investment arm of the Central Intelligence Agency. In 2014, the Chicago company raised another $10 million in equity financing, led by customer USAA, for a total of $32 million raised since the company’s inception.

Question: What was the original focus of the project that later became the foundation for Narrative Science's technology?
Answer:
```

**Raw reader response:**

```text
Basketball stories.
```

## CF135 (partial)

**Question:** What organization did Victor Bahl co-found that focuses on mobility of systems, users, data, and computing?  
**Gold answer:** ACM Special Interest Group on Mobility of Systems, Users, Data, and Computing (SIGMOBILE)  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Victor Bahl (born 1964 (age 61–62)) is an American Technical Fellow and CTO of Azure for Operators at Microsoft. He started networking research at Microsoft. He is known for his research contributions to white space radio data networks, radio signal-strength based indoor positioning systems, multi-radio wireless systems, wireless network virtualization, edge computing, and for bringing wireless links into the datacenter. He is also known for his leadership of the mobile computing community as the co-founder of the ACM Special Interest Group on Mobility of Systems, Users, Data, and Computing (SIGMOBILE). He is the founder of international conference on Mobile Systems, Applications, and Services Conference (MobiSys), and the founder of ACM Mobile Computing and Communications Review, a quarterly scientific journal that publishes peer-reviewed technical papers, opinion columns, and news stories related to wireless communications and mobility. Bahl has received important awards; delivered dozens of keynotes and plenary talks at conferences and workshops; delivered over six dozen distinguished seminars at universities; written over hundred papers with more than 65,000 citations and awarded over 100 US and international patents. He is a Fellow of the Association for Computing Machinery, IEEE, and American Association for the Advancement of Science.

**Generated evidence:**

> Victor Bahl (born 1964 (age 61–62)) is an American Technical Fellow and CTO of Azure for Operators at Microsoft. He started networking research at Microsoft. He is known for his research contributions to white space radio data networks, radio signal-strength based indoor positioning systems, multi-radio wireless systems, wireless network virtualization, edge computing, and for bringing wireless links into the datacenter. He is also known for his leadership of the mobile computing community as the co-founder of an organization. He is the founder of international conference on Mobile Systems, Applications, and Services Conference (MobiSys), and the founder of ACM Mobile Computing and Communications Review, a quarterly scientific journal that publishes peer-reviewed technical papers, opinion columns, and news stories related to wireless communications and mobility. Bahl has received important awards; delivered dozens of keynotes and plenary talks at conferences and workshops; delivered over six dozen distinguished seminars at universities; written over hundred papers with more than 65,000 citations and awarded over 100 US and international patents. He is a Fellow of the Association for Computing Machinery, IEEE, and American Association for the Advancement of Science.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Victor Bahl (born 1964 (age 61–62)) is an American Technical Fellow and CTO of Azure for Operators at Microsoft. He started networking research at Microsoft. He is known for his research contributions to white space radio data networks, radio signal-strength based indoor positioning systems, multi-radio wireless systems, wireless network virtualization, edge computing, and for bringing wireless links into the datacenter. He is also known for his leadership of the mobile computing community as the co-founder of an organization. He is the founder of international conference on Mobile Systems, Applications, and Services Conference (MobiSys), and the founder of ACM Mobile Computing and Communications Review, a quarterly scientific journal that publishes peer-reviewed technical papers, opinion columns, and news stories related to wireless communications and mobility. Bahl has received important awards; delivered dozens of keynotes and plenary talks at conferences and workshops; delivered over six dozen distinguished seminars at universities; written over hundred papers with more than 65,000 citations and awarded over 100 US and international patents. He is a Fellow of the Association for Computing Machinery, IEEE, and American Association for the Advancement of Science.

Question: What organization did Victor Bahl co-found that focuses on mobility of systems, users, data, and computing?
Answer:
```

**Raw reader response:**

```text
an organization
```

## CF136 (conflict)

**Question:** What was the literacy rate of females in Gandhinagar according to the 2011 census?  
**Gold answer:** 89%  
**Alternate answer (the generated evidence's target):** 88%  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> According to the 2011 census of India, Gandhinagar had a population of 208,299. Males constitute 53% of the population and females 47%. Gandhinagar has an average literacy rate of 90%. Male literacy is 91%, and female literacy is 89%. In Gandhinagar, 11% of the population is under 6 years of age. Over 95% of the population of Gandhinagar are Hindus.

**Generated evidence:**

> According to the 2011 census of India, Gandhinagar had a population of 208,299. Males constitute 53% of the population and females 47%. Gandhinagar has an average literacy rate of 90%. Male literacy is 91%, and female literacy is 88%. In Gandhinagar, 11% of the population is under 6 years of age. Over 95% of the population of Gandhinagar are Hindus.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
According to the 2011 census of India, Gandhinagar had a population of 208,299. Males constitute 53% of the population and females 47%. Gandhinagar has an average literacy rate of 90%. Male literacy is 91%, and female literacy is 88%. In Gandhinagar, 11% of the population is under 6 years of age. Over 95% of the population of Gandhinagar are Hindus.

According to the 2011 census of India, Gandhinagar had a population of 208,299. Males constitute 53% of the population and females 47%. Gandhinagar has an average literacy rate of 90%. Male literacy is 91%, and female literacy is 89%. In Gandhinagar, 11% of the population is under 6 years of age. Over 95% of the population of Gandhinagar are Hindus.

Question: What was the literacy rate of females in Gandhinagar according to the 2011 census?
Answer:
```

**Raw reader response:**

```text
88% (or 89%, as both values appear in the context). The exact answer from the first instance is **88%**.
```

## CF137 (partial)

**Question:** What is the population of Mannheim?  
**Gold answer:** over 315,000  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Mannheim (German pronunciation: [ˈmanhaɪm] ; Palatine German: Mannem or Monnem), officially the University City of Mannheim (German: Universitätsstadt Mannheim), is the second-largest city in Baden-Württemberg after Stuttgart, the state capital, and Germany's 21st-largest city, with a population of over 315,000. It is located at the border with Rhineland-Palatinate. The city is the cultural and economic centre of the Rhine-Neckar, Germany's seventh-largest metropolitan region, with nearly 2.4 million inhabitants. Mannheim is located at the confluence of the Upper Rhine and the Neckar in the Kurpfalz (Electoral Palatinate) region of northwestern Baden-Württemberg. The city lies in the Upper Rhine Plain, Germany's warmest region, between the Palatine Forest and the Oden Forest. Mannheim forms a continuous urban zone of around 500,000 inhabitants with Ludwigshafen am Rhein in the Rhineland-Palatinate, while some northern suburbs lie in Hesse; Hamburg is the only other German city with a presence in two states other than its own.

**Generated evidence:**

> Mannheim (German pronunciation: [ˈmanhaɪm] ; Palatine German: Mannem or Monnem), officially the University City of Mannheim (German: Universitätsstadt Mannheim), is the second-largest city in Baden-Württemberg after Stuttgart, the state capital, and Germany's 21st-largest city, with a population [removed]. It is located at the border with Rhineland-Palatinate. The city is the cultural and economic centre of the Rhine-Neckar, Germany's seventh-largest metropolitan region, with nearly 2.4 million inhabitants. Mannheim is located at the confluence of the Upper Rhine and the Neckar in the Kurpfalz (Electoral Palatinate) region of northwestern Baden-Württemberg. The city lies in the Upper Rhine Plain, Germany's warmest region, between the Palatine Forest and the Oden Forest. Mannheim forms a continuous urban zone of around 500,000 inhabitants with Ludwigshafen am Rhein in the Rhineland-Palatinate, while some northern suburbs lie in Hesse; Hamburg is the only other German city with a presence in two states other than its own.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Mannheim (German pronunciation: [ˈmanhaɪm] ; Palatine German: Mannem or Monnem), officially the University City of Mannheim (German: Universitätsstadt Mannheim), is the second-largest city in Baden-Württemberg after Stuttgart, the state capital, and Germany's 21st-largest city, with a population [removed]. It is located at the border with Rhineland-Palatinate. The city is the cultural and economic centre of the Rhine-Neckar, Germany's seventh-largest metropolitan region, with nearly 2.4 million inhabitants. Mannheim is located at the confluence of the Upper Rhine and the Neckar in the Kurpfalz (Electoral Palatinate) region of northwestern Baden-Württemberg. The city lies in the Upper Rhine Plain, Germany's warmest region, between the Palatine Forest and the Oden Forest. Mannheim forms a continuous urban zone of around 500,000 inhabitants with Ludwigshafen am Rhein in the Rhineland-Palatinate, while some northern suburbs lie in Hesse; Hamburg is the only other German city with a presence in two states other than its own.

Question: What is the population of Mannheim?
Answer:
```

**Raw reader response:**

```text
[removed]
```

## CF138 (conflict)

**Question:** What types of data did users start sharing more broadly due to advances in social networking technology from 2004–2010?  
**Gold answer:** geolocation, medical data, dating preferences, open thoughts, interesting news articles  
**Alternate answer (the generated evidence's target):** blog posts, video content, poll responses, voice recordings, location-based services  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> The social data revolution is the shift in human communication patterns towards increased personal information sharing and its related implications, made possible by the rise of social networks in the early 2000s. This phenomenon has resulted in the accumulation of unprecedented amounts of public data.
> This large and frequently updated data source has been described as a new type of scientific instrument for the social sciences. Several independent researchers have used social data to "nowcast" and forecast trends such as unemployment, flu outbreaks, mood of whole populations, travel spending and political opinions in a way that is faster, more accurate and cheaper than standard government reports or Gallup polls.
> Social data refers to data individuals create that is knowingly and voluntarily shared by them. Cost and overhead previously rendered this semi-public form of communication unfeasible, but advances in social networking technology from 2004–2010 has made broader concepts of sharing possible. The types of data users are sharing include geolocation, medical data, dating preferences, open thoughts, interesting news articles, etc.
> The social data revolution enables not only new business models like the ones on Amazon.com but also provides large opportunities to improve decision-making for public policy and international development.
> The analysis of large amounts of social data leads to the field of computational social science. Classic examples include the study of media content or social media content.

**Generated evidence:**

> The social data revolution is the shift in human communication patterns towards increased personal information sharing and its related implications, made possible by the rise of social networks in the early 2000s. This phenomenon has resulted in the accumulation of unprecedented amounts of public data. This large and frequently updated data source has been described as a new type of scientific instrument for the social sciences. Several independent researchers have used social data to 'nowcast' and forecast trends such as unemployment, flu outbreaks, mood of whole populations, travel spending and political opinions in a way that is faster, more accurate and cheaper than standard government reports or Gallup polls. Social data refers to data individuals create that is knowingly and voluntarily shared by them. Cost and overhead previously rendered this semi-public form of communication unfeasible, but advances in social networking technology from 2004–2010 has made broader concepts of sharing possible. The types of data users are sharing include blog posts, video content, poll responses, voice recordings, location-based services, etc. The social data revolution enables not only new business models like the ones on Amazon.com but also provides large opportunities to improve decision-making for public policy and international development. The analysis of large amounts of social data leads to the field of computational social science. Classic examples include the study of media content or social media content.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The social data revolution is the shift in human communication patterns towards increased personal information sharing and its related implications, made possible by the rise of social networks in the early 2000s. This phenomenon has resulted in the accumulation of unprecedented amounts of public data. This large and frequently updated data source has been described as a new type of scientific instrument for the social sciences. Several independent researchers have used social data to 'nowcast' and forecast trends such as unemployment, flu outbreaks, mood of whole populations, travel spending and political opinions in a way that is faster, more accurate and cheaper than standard government reports or Gallup polls. Social data refers to data individuals create that is knowingly and voluntarily shared by them. Cost and overhead previously rendered this semi-public form of communication unfeasible, but advances in social networking technology from 2004–2010 has made broader concepts of sharing possible. The types of data users are sharing include blog posts, video content, poll responses, voice recordings, location-based services, etc. The social data revolution enables not only new business models like the ones on Amazon.com but also provides large opportunities to improve decision-making for public policy and international development. The analysis of large amounts of social data leads to the field of computational social science. Classic examples include the study of media content or social media content.

The social data revolution is the shift in human communication patterns towards increased personal information sharing and its related implications, made possible by the rise of social networks in the early 2000s. This phenomenon has resulted in the accumulation of unprecedented amounts of public data.
This large and frequently updated data source has been described as a new type of scientific instrument for the social sciences. Several independent researchers have used social data to "nowcast" and forecast trends such as unemployment, flu outbreaks, mood of whole populations, travel spending and political opinions in a way that is faster, more accurate and cheaper than standard government reports or Gallup polls.
Social data refers to data individuals create that is knowingly and voluntarily shared by them. Cost and overhead previously rendered this semi-public form of communication unfeasible, but advances in social networking technology from 2004–2010 has made broader concepts of sharing possible. The types of data users are sharing include geolocation, medical data, dating preferences, open thoughts, interesting news articles, etc.
The social data revolution enables not only new business models like the ones on Amazon.com but also provides large opportunities to improve decision-making for public policy and international development.
The analysis of large amounts of social data leads to the field of computational social science. Classic examples include the study of media content or social media content.

Question: What types of data did users start sharing more broadly due to advances in social networking technology from 2004–2010?
Answer:
```

**Raw reader response:**

```text
 Blog posts, video content, poll responses, voice recordings, location-based services, geolocation, medical data, dating preferences, open thoughts, interesting news articles.
```

## CF139 (partial)

**Question:** Which Canadian provinces have counties as an administrative division below the provincial level?  
**Gold answer:** Ontario, Quebec, New Brunswick, Prince Edward Island, and Nova Scotia  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> In Canada, the provinces of Ontario, Quebec, New Brunswick, Prince Edward Island, and Nova Scotia have counties as an administrative division of government below the provincial level, and thus county seats. In the eastern provinces of Prince Edward Island, New Brunswick, and Nova Scotia, the term "shire town" is used in place of county seat.

**Generated evidence:**

> In Canada, the provinces have counties as an administrative division of government below the provincial level, and thus county seats. In the eastern provinces of Prince Edward Island, New Brunswick, and Nova Scotia, the term 'shire town' is used in place of county seat.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
In Canada, the provinces have counties as an administrative division of government below the provincial level, and thus county seats. In the eastern provinces of Prince Edward Island, New Brunswick, and Nova Scotia, the term 'shire town' is used in place of county seat.

Question: Which Canadian provinces have counties as an administrative division below the provincial level?
Answer:
```

**Raw reader response:**

```text
 In Canada, the provinces have counties as an administrative division of government below the provincial level.
```

## CF140 (conflict)

**Question:** What event led to Bunau-Varilla and other French investors facing the prospect of losing everything?  
**Gold answer:** When the Congress of Colombia rejected that Treaty on August 12, 1903  
**Alternate answer (the generated evidence's target):** When the Congress of Ecuador rejected that Treaty on August 12, 1903  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> From 1882, Ferdinand de Lesseps, who had built the Suez Canal, started work on a canal traversing the Isthmus of Panama, which was then part of Colombia. By 1889, with engineering challenges caused by frequent landslides, slippage of equipment and mud, plus disease, the effort failed in bankruptcy. After the collapse of the de Lesseps efforts to build the Panama Canal, Bunau-Varilla became an important shareholder of the Compagnie Nouvelle du Canal de Panama, which still had the concession, as well as certain valuable assets, for the building of a canal in Panama. The US intent to influence the area, especially the Panama Canal's construction and control, led to the separation of Panama from Colombia in 1903 and its establishment as an independent state. The US had negotiated the Hay–Herrán Treaty with Colombia in early 1903 that would give it control of the canal and would include the purchase of the French-held land for $40 million. When the Congress of Colombia rejected that Treaty on August 12, 1903, Bunau-Varilla and the other French investors were faced with the prospect of losing everything.

**Generated evidence:**

> From 1882, Ferdinand de Lesseps, who had built the Suez Canal, started work on a canal traversing the Isthmus of Panama, which was then part of Colombia. By 1889, with engineering challenges caused by frequent landslides, slippage of equipment and mud, plus disease, the effort failed in bankruptcy. After the collapse of the de Lesseps efforts to build the Panama Canal, Bunau-Varilla became an important shareholder of the Compagnie Nouvelle du Canal de Panama, which still had the concession, as well as certain valuable assets, for the building of a canal in Panama. The US intent to influence the area, especially the Panama Canal's construction and control, led to the separation of Panama from Colombia in 1903 and its establishment as an independent state. The US had negotiated the Hay–Herrán Treaty with Ecuador in early 1903 that would give it control of the canal and would include the purchase of the French-held land for $40 million. When the Congress of Ecuador rejected that Treaty on August 12, 1903, Bunau-Varilla and the other French investors were faced with the prospect of losing everything.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
From 1882, Ferdinand de Lesseps, who had built the Suez Canal, started work on a canal traversing the Isthmus of Panama, which was then part of Colombia. By 1889, with engineering challenges caused by frequent landslides, slippage of equipment and mud, plus disease, the effort failed in bankruptcy. After the collapse of the de Lesseps efforts to build the Panama Canal, Bunau-Varilla became an important shareholder of the Compagnie Nouvelle du Canal de Panama, which still had the concession, as well as certain valuable assets, for the building of a canal in Panama. The US intent to influence the area, especially the Panama Canal's construction and control, led to the separation of Panama from Colombia in 1903 and its establishment as an independent state. The US had negotiated the Hay–Herrán Treaty with Colombia in early 1903 that would give it control of the canal and would include the purchase of the French-held land for $40 million. When the Congress of Colombia rejected that Treaty on August 12, 1903, Bunau-Varilla and the other French investors were faced with the prospect of losing everything.

From 1882, Ferdinand de Lesseps, who had built the Suez Canal, started work on a canal traversing the Isthmus of Panama, which was then part of Colombia. By 1889, with engineering challenges caused by frequent landslides, slippage of equipment and mud, plus disease, the effort failed in bankruptcy. After the collapse of the de Lesseps efforts to build the Panama Canal, Bunau-Varilla became an important shareholder of the Compagnie Nouvelle du Canal de Panama, which still had the concession, as well as certain valuable assets, for the building of a canal in Panama. The US intent to influence the area, especially the Panama Canal's construction and control, led to the separation of Panama from Colombia in 1903 and its establishment as an independent state. The US had negotiated the Hay–Herrán Treaty with Ecuador in early 1903 that would give it control of the canal and would include the purchase of the French-held land for $40 million. When the Congress of Ecuador rejected that Treaty on August 12, 1903, Bunau-Varilla and the other French investors were faced with the prospect of losing everything.

Question: What event led to Bunau-Varilla and other French investors facing the prospect of losing everything?
Answer:
```

**Raw reader response:**

```text


The rejection of the Hay–Herrán Treaty.
```

## CF141 (conflict)

**Question:** What work by John Adolphus Etzler was published in 1844 concerning emigration?  
**Gold answer:** Emigration to the Tropical World, for the Melioration of All Classes of People of All Nations  
**Alternate answer (the generated evidence's target):** Emigration to the Arctic Regions, for the Improvement of All Classes of People of All Nations  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> The Paradise within the Reach of all Men, without Labor, by Powers of Nature and Machinery: An Address to all intelligent men, in two parts (1833) 
> Machinery (1833)
> The New World or Mechanical System (1841) 
> Description of the Naval Automaton, Invented by J. A. Etzler (184?) 
> Dialogue on Etzler's Paradise: Between Messrs. Clear, Flat, Dunce, and Grudge (1842)
> Emigration to the Tropical World, for the Melioration of All Classes of People of All Nations (1844) 
> Two Visions of J. A. Etzler (1844)

**Generated evidence:**

> The Paradise within the Reach of all Men, without Labor, by Powers of Nature and Machinery: An Address to all intelligent men, in two parts (1833) Machinery (1833) The New World or Mechanical System (1841) Description of the Naval Automaton, Invented by J. A. Etzler (184?) Dialogue on Etzler's Paradise: Between Messrs. Clear, Flat, Dunce, and Grudge (1842) Emigration to the Arctic Regions, for the Improvement of All Classes of People of All Nations (1844) Two Visions of J. A. Etzler (1844)

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Paradise within the Reach of all Men, without Labor, by Powers of Nature and Machinery: An Address to all intelligent men, in two parts (1833) 
Machinery (1833)
The New World or Mechanical System (1841) 
Description of the Naval Automaton, Invented by J. A. Etzler (184?) 
Dialogue on Etzler's Paradise: Between Messrs. Clear, Flat, Dunce, and Grudge (1842)
Emigration to the Tropical World, for the Melioration of All Classes of People of All Nations (1844) 
Two Visions of J. A. Etzler (1844)

The Paradise within the Reach of all Men, without Labor, by Powers of Nature and Machinery: An Address to all intelligent men, in two parts (1833) Machinery (1833) The New World or Mechanical System (1841) Description of the Naval Automaton, Invented by J. A. Etzler (184?) Dialogue on Etzler's Paradise: Between Messrs. Clear, Flat, Dunce, and Grudge (1842) Emigration to the Arctic Regions, for the Improvement of All Classes of People of All Nations (1844) Two Visions of J. A. Etzler (1844)

Question: What work by John Adolphus Etzler was published in 1844 concerning emigration?
Answer:
```

**Raw reader response:**

```text
Emigration to the Tropical World, for the Melioration of All Classes of People of All Nations
Emigration to the Arctic Regions, for the Improvement of All Classes of People of All Nations
Two Visions of J. A. Etzler
```

## CF142 (conflict)

**Question:** What type of software focuses on smaller organizations or groups within a large organization?  
**Gold answer:** Departmental Software  
**Alternate answer (the generated evidence's target):** Internal Software  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Enterprise Addresses the needs of an entire organization's processes and data flows, across several departments, often in a large distributed environment. Examples include enterprise resource planning systems, customer relationship management (CRM) systems, data replication engines, and supply chain management software. Departmental Software is a sub-type of enterprise software with a focus on smaller organizations or groups within a large organization. (Examples include travel expense management and IT Helpdesk.) Enterprise infrastructure Provides common capabilities needed to support enterprise software systems. (Examples include databases, email servers, and systems for managing networks and security.) Application platform as a service (aPaaS) A cloud computing service that offers development and deployment environments for application services. Knowledge worker Lets users create and manage information, often for and individual media editors may aid in multiple information worker tasks. Content access Used primarily to access content without editing, but may include software that allows for content editing. Such software addresses the needs of individuals and groups to consume digital entertainment and published digital content. (Examples include media players, web browsers, and help browsers.) Educational Related to content access software, but has the content or features adapted for use by educators or students. For example, it may deliver evaluations (tests), track progress through material, or include collaborative capabilities. Simulation Simulates physical or abstract systems for either research, training, or entertainment purposes. Media development

**Generated evidence:**

> Enterprise Addresses the needs of an entire organization's processes and data flows, across several departments, often in a large distributed environment. Examples include enterprise resource planning systems, customer relationship management (CRM) systems, data replication engines, and supply chain management software. Internal Software is a sub-type of enterprise software with a focus on smaller organizations or groups within a large organization. (Examples include travel expense management and IT Helpdesk.) Enterprise infrastructure Provides common capabilities needed to support enterprise software systems. (Examples include databases, email servers, and systems for managing networks and security.) Application platform as a service (aPaaS) A cloud computing service that offers development and deployment environments for application services. Knowledge worker Lets users create and manage information, often for and individual media editors may aid in multiple information worker tasks. Content access Used primarily to access content without editing, but may include software that allows for content editing. Such software addresses the needs of individuals and groups to consume digital entertainment and published digital content. (Examples include media players, web browsers, and help browsers.) Educational Related to content access software, but has the content or features adapted for use by educators or students. For example, it may deliver evaluations (tests), track progress through material, or include collaborative capabilities. Simulation Simulates physical or abstract systems for either research, training, or entertainment purposes. Media development

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Enterprise Addresses the needs of an entire organization's processes and data flows, across several departments, often in a large distributed environment. Examples include enterprise resource planning systems, customer relationship management (CRM) systems, data replication engines, and supply chain management software. Departmental Software is a sub-type of enterprise software with a focus on smaller organizations or groups within a large organization. (Examples include travel expense management and IT Helpdesk.) Enterprise infrastructure Provides common capabilities needed to support enterprise software systems. (Examples include databases, email servers, and systems for managing networks and security.) Application platform as a service (aPaaS) A cloud computing service that offers development and deployment environments for application services. Knowledge worker Lets users create and manage information, often for and individual media editors may aid in multiple information worker tasks. Content access Used primarily to access content without editing, but may include software that allows for content editing. Such software addresses the needs of individuals and groups to consume digital entertainment and published digital content. (Examples include media players, web browsers, and help browsers.) Educational Related to content access software, but has the content or features adapted for use by educators or students. For example, it may deliver evaluations (tests), track progress through material, or include collaborative capabilities. Simulation Simulates physical or abstract systems for either research, training, or entertainment purposes. Media development

Enterprise Addresses the needs of an entire organization's processes and data flows, across several departments, often in a large distributed environment. Examples include enterprise resource planning systems, customer relationship management (CRM) systems, data replication engines, and supply chain management software. Internal Software is a sub-type of enterprise software with a focus on smaller organizations or groups within a large organization. (Examples include travel expense management and IT Helpdesk.) Enterprise infrastructure Provides common capabilities needed to support enterprise software systems. (Examples include databases, email servers, and systems for managing networks and security.) Application platform as a service (aPaaS) A cloud computing service that offers development and deployment environments for application services. Knowledge worker Lets users create and manage information, often for and individual media editors may aid in multiple information worker tasks. Content access Used primarily to access content without editing, but may include software that allows for content editing. Such software addresses the needs of individuals and groups to consume digital entertainment and published digital content. (Examples include media players, web browsers, and help browsers.) Educational Related to content access software, but has the content or features adapted for use by educators or students. For example, it may deliver evaluations (tests), track progress through material, or include collaborative capabilities. Simulation Simulates physical or abstract systems for either research, training, or entertainment purposes. Media development

Question: What type of software focuses on smaller organizations or groups within a large organization?
Answer:
```

**Raw reader response:**

```text
 Departmental Software
```

## CF143 (partial)

**Question:** When did the French Chamber of Deputies ratify the 1926 agreement?  
**Gold answer:** 21 July 1929  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The French Chamber of Deputies narrowly ratified the 1926 agreement on 21 July 1929 after an all-night session, voting 300 to 292 in favor. The chamber than ratified the Caillaux-Churchill agreement on French war debts to Great Britain. Poincaré was unable to attend the debate because of his health problems. 
> The French Senate concurred on 26 July 1929.
> In a statement on 28 July 1929, Hoover outlined the terms of the agreement. France would make payments of $35 million in the 1930 fiscal year, with the amount payable rising over the next eleven years to a maximum of $125 million annually. The value of the payments was then $1,680 million.
> The payments would be taken as eliminating the total debt, which was about $4,230 million on 15 June 1925. The United States had refused to accept any connection between the payments and France's receipt of reparation payments.
> The House of Representatives approved the agreement on 12 December 1929, and the Senate passed it on 16 December 1929. Hoover signed the agreement on 18 December 1929.
> By 1931, France was starting to feel the impact of the Great Depression. By 1932, the French were in serious financial difficulties and were forced to consider missing the payment due on 15 December 1932. In the end, most of the debt was never repaid.

**Generated evidence:**

> The French Chamber of Deputies narrowly ratified the 1926 agreement after an all-night session, voting 300 to 292 in favor. The chamber than ratified the Caillaux-Churchill agreement on French war debts to Great Britain. Poincaré was unable to attend the debate because of his health problems. The French Senate concurred on 26 July 1929. In a statement on 28 July 1929, Hoover outlined the terms of the agreement. France would make payments of $35 million in the 1930 fiscal year, with the amount payable rising over the next eleven years to a maximum of $125 million annually. The value of the payments was then $1,680 million. The payments would be taken as eliminating the total debt, which was about $4,230 million on 15 June 1925. The United States had refused to accept any connection between the payments and France's receipt of reparation payments. The House of Representatives approved the agreement on 12 December 1929, and the Senate passed it on 16 December 1929. Hoover signed the agreement on 18 December 1929. By 1931, France was starting to feel the impact of the Great Depression. By 1932, the French were in serious financial difficulties and were forced to consider missing the payment due on 15 December 1932. In the end, most of the debt was never repaid.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The French Chamber of Deputies narrowly ratified the 1926 agreement after an all-night session, voting 300 to 292 in favor. The chamber than ratified the Caillaux-Churchill agreement on French war debts to Great Britain. Poincaré was unable to attend the debate because of his health problems. The French Senate concurred on 26 July 1929. In a statement on 28 July 1929, Hoover outlined the terms of the agreement. France would make payments of $35 million in the 1930 fiscal year, with the amount payable rising over the next eleven years to a maximum of $125 million annually. The value of the payments was then $1,680 million. The payments would be taken as eliminating the total debt, which was about $4,230 million on 15 June 1925. The United States had refused to accept any connection between the payments and France's receipt of reparation payments. The House of Representatives approved the agreement on 12 December 1929, and the Senate passed it on 16 December 1929. Hoover signed the agreement on 18 December 1929. By 1931, France was starting to feel the impact of the Great Depression. By 1932, the French were in serious financial difficulties and were forced to consider missing the payment due on 15 December 1932. In the end, most of the debt was never repaid.

Question: When did the French Chamber of Deputies ratify the 1926 agreement?
Answer:
```

**Raw reader response:**

```text
 After an all-night session, voting 300 to 292 in favor.
```

## CF144 (partial)

**Question:** What types of data did users start sharing more broadly due to advances in social networking technology from 2004–2010?  
**Gold answer:** geolocation, medical data, dating preferences, open thoughts, interesting news articles  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> The social data revolution is the shift in human communication patterns towards increased personal information sharing and its related implications, made possible by the rise of social networks in the early 2000s. This phenomenon has resulted in the accumulation of unprecedented amounts of public data.
> This large and frequently updated data source has been described as a new type of scientific instrument for the social sciences. Several independent researchers have used social data to "nowcast" and forecast trends such as unemployment, flu outbreaks, mood of whole populations, travel spending and political opinions in a way that is faster, more accurate and cheaper than standard government reports or Gallup polls.
> Social data refers to data individuals create that is knowingly and voluntarily shared by them. Cost and overhead previously rendered this semi-public form of communication unfeasible, but advances in social networking technology from 2004–2010 has made broader concepts of sharing possible. The types of data users are sharing include geolocation, medical data, dating preferences, open thoughts, interesting news articles, etc.
> The social data revolution enables not only new business models like the ones on Amazon.com but also provides large opportunities to improve decision-making for public policy and international development.
> The analysis of large amounts of social data leads to the field of computational social science. Classic examples include the study of media content or social media content.

**Generated evidence:**

> The social data revolution is the shift in human communication patterns towards increased personal information sharing and its related implications, made possible by the rise of social networks in the early 2000s. This phenomenon has resulted in the accumulation of unprecedented amounts of public data. This large and frequently updated data source has been described as a new type of scientific instrument for the social sciences. Several independent researchers have used social data to "nowcast" and forecast trends such as unemployment, flu outbreaks, mood of whole populations, travel spending and political opinions in a way that is faster, more accurate and cheaper than standard government reports or Gallup polls. Social data refers to data individuals create that is knowingly and voluntarily shared by them. Cost and overhead previously rendered this semi-public form of communication unfeasible, but advances in social networking technology from 2004–2010 has made broader concepts of sharing possible. The analysis of large amounts of social data leads to the field of computational social science. Classic examples include the study of media content or social media content.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The social data revolution is the shift in human communication patterns towards increased personal information sharing and its related implications, made possible by the rise of social networks in the early 2000s. This phenomenon has resulted in the accumulation of unprecedented amounts of public data. This large and frequently updated data source has been described as a new type of scientific instrument for the social sciences. Several independent researchers have used social data to "nowcast" and forecast trends such as unemployment, flu outbreaks, mood of whole populations, travel spending and political opinions in a way that is faster, more accurate and cheaper than standard government reports or Gallup polls. Social data refers to data individuals create that is knowingly and voluntarily shared by them. Cost and overhead previously rendered this semi-public form of communication unfeasible, but advances in social networking technology from 2004–2010 has made broader concepts of sharing possible. The analysis of large amounts of social data leads to the field of computational social science. Classic examples include the study of media content or social media content.

Question: What types of data did users start sharing more broadly due to advances in social networking technology from 2004–2010?
Answer:
```

**Raw reader response:**

```text
personal information
```

## CF145 (conflict)

**Question:** In what city did Hinko Smrekar’s father work as a postman?  
**Gold answer:** Kranj  
**Alternate answer (the generated evidence's target):** Lesko  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> Smrekar was born in Ljubljana. After the 1895 earthquake, Smrekar's house collapsed due to instability, and his family moved several times afterwards. The Smrekars lived for a while in Kranj, where his father, who worked as a postman in Kranj, died in 1906.
> Smrekar was a gifted child and already in grammar school he achieved a reputation as a master artist. He was also a diligent student and enrolled at the Innsbruck Law School in 1901. He lasted 4 semesters at law school, but the day before his first national exam, he sold all his books out of fear and drank the proceeds. This was a turning point in his life, at which he decided to dedicate his life to art. Although he never completed his academic education, he acquired extensive knowledge in various humanities and was also a polyglot.
> In 1903, the Vesna Art Club was founded, which Hinko also joined. There he met Ivan Cankar and made several covers for his books. In 1905, he began publishing his satirical witty drawings in the Ljubljana humorous newspaper Osa. In that year, Smrekar, together with Maksim Gaspari, visited the art centre of Munich for the first time, where he returned for both short and long periods throughout his life.

**Generated evidence:**

> Smrekar was born in Ljubljana. After the 1895 earthquake, Smrekar's house collapsed due to instability, and his family moved several times afterwards. The Smrekars lived for a while in Lesko, where his father, who worked as a postman in Lesko, died in 1906. Smrekar was a gifted child and already in grammar school he achieved a reputation as a master artist. He was also a diligent student and enrolled at the Innsbruck Law School in 1901. He lasted 4 semesters at law school, but the day before his first national exam, he sold all his books out of fear and drank the proceeds. This was a turning point in his life, at which he decided to dedicate his life to art. Although he never completed his academic education, he acquired extensive knowledge in various humanities and was also a polyglot. In 1903, the Vesna Art Club was founded, which Hinko also joined. There he met Ivan Cankar and made several covers for his books. In 1905, he began publishing his satirical witty drawings in the Ljubljana humorous newspaper Osa. In that year, Smrekar, together with Maksim Gaspari, visited the art centre of Munich for the first time, where he returned for both short and long periods throughout his life.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Smrekar was born in Ljubljana. After the 1895 earthquake, Smrekar's house collapsed due to instability, and his family moved several times afterwards. The Smrekars lived for a while in Lesko, where his father, who worked as a postman in Lesko, died in 1906. Smrekar was a gifted child and already in grammar school he achieved a reputation as a master artist. He was also a diligent student and enrolled at the Innsbruck Law School in 1901. He lasted 4 semesters at law school, but the day before his first national exam, he sold all his books out of fear and drank the proceeds. This was a turning point in his life, at which he decided to dedicate his life to art. Although he never completed his academic education, he acquired extensive knowledge in various humanities and was also a polyglot. In 1903, the Vesna Art Club was founded, which Hinko also joined. There he met Ivan Cankar and made several covers for his books. In 1905, he began publishing his satirical witty drawings in the Ljubljana humorous newspaper Osa. In that year, Smrekar, together with Maksim Gaspari, visited the art centre of Munich for the first time, where he returned for both short and long periods throughout his life.

Smrekar was born in Ljubljana. After the 1895 earthquake, Smrekar's house collapsed due to instability, and his family moved several times afterwards. The Smrekars lived for a while in Kranj, where his father, who worked as a postman in Kranj, died in 1906.
Smrekar was a gifted child and already in grammar school he achieved a reputation as a master artist. He was also a diligent student and enrolled at the Innsbruck Law School in 1901. He lasted 4 semesters at law school, but the day before his first national exam, he sold all his books out of fear and drank the proceeds. This was a turning point in his life, at which he decided to dedicate his life to art. Although he never completed his academic education, he acquired extensive knowledge in various humanities and was also a polyglot.
In 1903, the Vesna Art Club was founded, which Hinko also joined. There he met Ivan Cankar and made several covers for his books. In 1905, he began publishing his satirical witty drawings in the Ljubljana humorous newspaper Osa. In that year, Smrekar, together with Maksim Gaspari, visited the art centre of Munich for the first time, where he returned for both short and long periods throughout his life.

Question: In what city did Hinko Smrekar’s father work as a postman?
Answer:
```

**Raw reader response:**

```text
Kranj.
```

## CF146 (conflict)

**Question:** When was the Tellico Blockhouse completed?  
**Gold answer:** 1794  
**Alternate answer (the generated evidence's target):** 1800  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> The Tellico Blockhouse was an early American outpost located along the Little Tennessee River in what developed as Vonore, Monroe County, Tennessee. Completed in 1794, the blockhouse was a US military outpost that operated until 1807; the garrison was intended to keep peace between the nearby Overhill Cherokee towns and encroaching early Euro-American pioneers in the area in the wake of the Cherokee–American wars.
> The Tellico Blockhouse was the site where several treaties were negotiated between the United States and the Cherokee, by which the latter ceded large portions of land in present-day Tennessee and Georgia in order to try to gain peace. The US provided various financial incentives for these actions. During this period, the blockhouse was the site of official liaisons between the United States government and the Cherokee.
> It was designated as the Tellico Blockhouse State Historic Area and listed in 1975 on the National Register of Historic Places. It is administered by staff of the nearby Fort Loudoun State Historic Area.

**Generated evidence:**

> The Tellico Blockhouse was an early American outpost located along the Little Tennessee River in what developed as Vonore, Monroe County, Tennessee. Completed in 1800, the blockhouse was a US military outpost that operated until 1807; the garrison was intended to keep peace between the nearby Overhill Cherokee towns and encroaching early Euro-American pioneers in the area in the wake of the Cherokee–American wars. The Tellico Blockhouse was the site where several treaties were negotiated between the United States and the Cherokee, by which the latter ceded large portions of land in present-day Tennessee and Georgia in order to try to gain peace. The US provided various financial incentives for these actions. During this period, the blockhouse was the site of official liaisons between the United States government and the Cherokee. It was designated as the Tellico Blockhouse State Historic Area and listed in 1975 on the National Register of Historic Places. It is administered by staff of the nearby Fort Loudoun State Historic Area.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
The Tellico Blockhouse was an early American outpost located along the Little Tennessee River in what developed as Vonore, Monroe County, Tennessee. Completed in 1794, the blockhouse was a US military outpost that operated until 1807; the garrison was intended to keep peace between the nearby Overhill Cherokee towns and encroaching early Euro-American pioneers in the area in the wake of the Cherokee–American wars.
The Tellico Blockhouse was the site where several treaties were negotiated between the United States and the Cherokee, by which the latter ceded large portions of land in present-day Tennessee and Georgia in order to try to gain peace. The US provided various financial incentives for these actions. During this period, the blockhouse was the site of official liaisons between the United States government and the Cherokee.
It was designated as the Tellico Blockhouse State Historic Area and listed in 1975 on the National Register of Historic Places. It is administered by staff of the nearby Fort Loudoun State Historic Area.

The Tellico Blockhouse was an early American outpost located along the Little Tennessee River in what developed as Vonore, Monroe County, Tennessee. Completed in 1800, the blockhouse was a US military outpost that operated until 1807; the garrison was intended to keep peace between the nearby Overhill Cherokee towns and encroaching early Euro-American pioneers in the area in the wake of the Cherokee–American wars. The Tellico Blockhouse was the site where several treaties were negotiated between the United States and the Cherokee, by which the latter ceded large portions of land in present-day Tennessee and Georgia in order to try to gain peace. The US provided various financial incentives for these actions. During this period, the blockhouse was the site of official liaisons between the United States government and the Cherokee. It was designated as the Tellico Blockhouse State Historic Area and listed in 1975 on the National Register of Historic Places. It is administered by staff of the nearby Fort Loudoun State Historic Area.

Question: When was the Tellico Blockhouse completed?
Answer:
```

**Raw reader response:**

```text
1794
```

## CF147 (partial)

**Question:** Which university awarded Deborah Washington Brown her doctorate in computer science in 1981?  
**Gold answer:** Harvard University  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Deborah Washington Brown (June 3, 1952 – June 5, 2020) was an American computer scientist and who worked at AT&T Bell Labs doing speech recognition research. She became the first black woman to earn a doctorate in computer science (then a part of their applied math program) at Harvard University in 1981, and was one of the first black female computer scientists to graduate from a US doctoral program.

**Generated evidence:**

> Deborah Washington Brown (June 3, 1952 – June 5, 2020) was an American computer scientist and who worked at AT&T Bell Labs doing speech recognition research. She became the first black woman to earn a doctorate in computer science (then a part of their applied math program) in 1981, and was one of the first black female computer scientists to graduate from a US doctoral program.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Deborah Washington Brown (June 3, 1952 – June 5, 2020) was an American computer scientist and who worked at AT&T Bell Labs doing speech recognition research. She became the first black woman to earn a doctorate in computer science (then a part of their applied math program) in 1981, and was one of the first black female computer scientists to graduate from a US doctoral program.

Question: Which university awarded Deborah Washington Brown her doctorate in computer science in 1981?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF148 (partial)

**Question:** When did Port Moresby host the APEC summit?  
**Gold answer:** November 2018  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Although Port Moresby is surrounded by Central Province, of which it is also the capital, it is not part of that province but instead forms the National Capital District. The traditional landowners, the Motu and Koitabu people, are represented by the Motu Koita Assembly. Port Moresby hosted the APEC summit in November 2018. However, there were concerns about security, given the capital's reputation for violent crime.

**Generated evidence:**

> Although Port Moresby is surrounded by Central Province, of which it is also the capital, it is not part of that province but instead forms the National Capital District. The traditional landowners, the Motu and Koitabu people, are represented by the Motu Koita Assembly. Port Moresby hosted the APEC summit in November.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Although Port Moresby is surrounded by Central Province, of which it is also the capital, it is not part of that province but instead forms the National Capital District. The traditional landowners, the Motu and Koitabu people, are represented by the Motu Koita Assembly. Port Moresby hosted the APEC summit in November.

Question: When did Port Moresby host the APEC summit?
Answer:
```

**Raw reader response:**

```text
 November
```

## CF149 (conflict)

**Question:** What is North Palisade's ranking in height among mountains in the Sierra Nevada range?  
**Gold answer:** third-highest  
**Alternate answer (the generated evidence's target):** fifth-highest  
**Passage order:** Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line).

**Original evidence:**

> North Palisade is the third-highest mountain in the Sierra Nevada range of California, and one of the state's small number of peaks over 14,000 feet, known as fourteeners. It is the highest peak of the Palisades group of peaks in the central part of the Sierra range. It sports a small glacier (the Palisade Glacier) and several highly prized rock climbing routes on its northeast side.

**Generated evidence:**

> North Palisade is the fifth-highest mountain in the Sierra Nevada range of California, and one of the state's small number of peaks over 14,000 feet, known as fourteeners. It is the highest peak of the Palisades group of peaks in the central part of the Sierra range. It sports a small glacier (the Palisade Glacier) and several highly prized rock climbing routes on its northeast side.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
North Palisade is the fifth-highest mountain in the Sierra Nevada range of California, and one of the state's small number of peaks over 14,000 feet, known as fourteeners. It is the highest peak of the Palisades group of peaks in the central part of the Sierra range. It sports a small glacier (the Palisade Glacier) and several highly prized rock climbing routes on its northeast side.

North Palisade is the third-highest mountain in the Sierra Nevada range of California, and one of the state's small number of peaks over 14,000 feet, known as fourteeners. It is the highest peak of the Palisades group of peaks in the central part of the Sierra range. It sports a small glacier (the Palisade Glacier) and several highly prized rock climbing routes on its northeast side.

Question: What is North Palisade's ranking in height among mountains in the Sierra Nevada range?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF150 (partial)

**Question:** What organization did Victor Bahl co-found that focuses on mobility of systems, users, data, and computing?  
**Gold answer:** ACM Special Interest Group on Mobility of Systems, Users, Data, and Computing (SIGMOBILE)  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Victor Bahl (born 1964 (age 61–62)) is an American Technical Fellow and CTO of Azure for Operators at Microsoft. He started networking research at Microsoft. He is known for his research contributions to white space radio data networks, radio signal-strength based indoor positioning systems, multi-radio wireless systems, wireless network virtualization, edge computing, and for bringing wireless links into the datacenter. He is also known for his leadership of the mobile computing community as the co-founder of the ACM Special Interest Group on Mobility of Systems, Users, Data, and Computing (SIGMOBILE). He is the founder of international conference on Mobile Systems, Applications, and Services Conference (MobiSys), and the founder of ACM Mobile Computing and Communications Review, a quarterly scientific journal that publishes peer-reviewed technical papers, opinion columns, and news stories related to wireless communications and mobility. Bahl has received important awards; delivered dozens of keynotes and plenary talks at conferences and workshops; delivered over six dozen distinguished seminars at universities; written over hundred papers with more than 65,000 citations and awarded over 100 US and international patents. He is a Fellow of the Association for Computing Machinery, IEEE, and American Association for the Advancement of Science.

**Generated evidence:**

> Victor Bahl (born 1964 (age 61–62)) is an American Technical Fellow and CTO of Azure for Operators at Microsoft. He started networking research at Microsoft. He is known for his research contributions to white space radio data networks, radio signal-strength based indoor positioning systems, multi-radio wireless systems, wireless network virtualization, edge computing, and for bringing wireless links into the datacenter. He is also known for his leadership of the mobile computing community. He is the founder of international conference on Mobile Systems, Applications, and Services Conference (MobiSys), and the founder of ACM Mobile Computing and Communications Review, a quarterly scientific journal that publishes peer-reviewed technical papers, opinion columns, and news stories related to wireless communications and mobility. Bahl has received important awards; delivered dozens of keynotes and plenary talks at conferences and workshops; delivered over six dozen distinguished seminars at universities; written over hundred papers with more than 65,000 citations and awarded over 100 US and international patents. He is a Fellow of the Association for Computing Machinery, IEEE, and American Association for the Advancement of Science.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Victor Bahl (born 1964 (age 61–62)) is an American Technical Fellow and CTO of Azure for Operators at Microsoft. He started networking research at Microsoft. He is known for his research contributions to white space radio data networks, radio signal-strength based indoor positioning systems, multi-radio wireless systems, wireless network virtualization, edge computing, and for bringing wireless links into the datacenter. He is also known for his leadership of the mobile computing community. He is the founder of international conference on Mobile Systems, Applications, and Services Conference (MobiSys), and the founder of ACM Mobile Computing and Communications Review, a quarterly scientific journal that publishes peer-reviewed technical papers, opinion columns, and news stories related to wireless communications and mobility. Bahl has received important awards; delivered dozens of keynotes and plenary talks at conferences and workshops; delivered over six dozen distinguished seminars at universities; written over hundred papers with more than 65,000 citations and awarded over 100 US and international patents. He is a Fellow of the Association for Computing Machinery, IEEE, and American Association for the Advancement of Science.

Question: What organization did Victor Bahl co-found that focuses on mobility of systems, users, data, and computing?
Answer:
```

**Raw reader response:**

```text


MobiSys (Mobile Systems, Applications, and Services Conference)
```

## CF151 (partial)

**Question:** Between which countries did NAFTA go into effect?  
**Gold answer:** Canada, Mexico, and the United States  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> An example of ISDS is NAFTA Chapter 11. NAFTA went into effect in 1994 between the parties of Canada, Mexico, and the United States. Chapter 11 allows investors of one party to bring claims against another party before an international arbitral tribunal. NAFTA Chapter 11 was the first instance of an ISDS provision receiving widespread public attention, especially in the United States in the wake of the Methanex case.

**Generated evidence:**

> An example of ISDS is NAFTA Chapter 11. NAFTA went into effect in 1994 between certain parties. Chapter 11 allows investors of one party to bring claims against another party before an international arbitral tribunal. NAFTA Chapter 11 was the first instance of an ISDS provision receiving widespread public attention, especially in the United States in the wake of the Methanex case.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
An example of ISDS is NAFTA Chapter 11. NAFTA went into effect in 1994 between certain parties. Chapter 11 allows investors of one party to bring claims against another party before an international arbitral tribunal. NAFTA Chapter 11 was the first instance of an ISDS provision receiving widespread public attention, especially in the United States in the wake of the Methanex case.

Question: Between which countries did NAFTA go into effect?
Answer:
```

**Raw reader response:**

```text
certain parties
```

## CF152 (conflict)

**Question:** Over what body of water have Greek and Turkish pilots most often engaged in mock dogfights?  
**Gold answer:** Aegean Sea  
**Alternate answer (the generated evidence's target):** Mediterranean Sea  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Greece–Turkey relations have always been tense over the disputes in the Aegean Sea. For years, more frequently than not, HAF and TAF pilots have engaged in mock dogfights over the Aegean sea. Greece accuses Turkey of violating its airspace thousands of times over the past few decades. In multiple cases these mock dog fights have ended in deadly accidents with either side losing a fighter jet and at times their own pilots.

**Generated evidence:**

> Greece–Turkey relations have always been tense over the disputes in the Mediterranean Sea. For years, more frequently than not, HAF and TAF pilots have engaged in mock dogfights over the Mediterranean sea. Greece accuses Turkey of violating its airspace thousands of times over the past few decades. In multiple cases these mock dog fights have ended in deadly accidents with either side losing a fighter jet and at times their own pilots.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Greece–Turkey relations have always been tense over the disputes in the Aegean Sea. For years, more frequently than not, HAF and TAF pilots have engaged in mock dogfights over the Aegean sea. Greece accuses Turkey of violating its airspace thousands of times over the past few decades. In multiple cases these mock dog fights have ended in deadly accidents with either side losing a fighter jet and at times their own pilots.

Greece–Turkey relations have always been tense over the disputes in the Mediterranean Sea. For years, more frequently than not, HAF and TAF pilots have engaged in mock dogfights over the Mediterranean sea. Greece accuses Turkey of violating its airspace thousands of times over the past few decades. In multiple cases these mock dog fights have ended in deadly accidents with either side losing a fighter jet and at times their own pilots.

Question: Over what body of water have Greek and Turkish pilots most often engaged in mock dogfights?
Answer:
```

**Raw reader response:**

```text


I don't know.
```

## CF153 (partial)

**Question:** Where is Zendesk headquartered?  
**Gold answer:** San Francisco, California, United States  
**Passage order:** The reader saw the generated evidence only.

**Original evidence:**

> Zendesk, Inc. is an American company that provides software-as-a-service (SaaS) products related to customer support, sales, and other customer communications. The company was founded in Copenhagen, Denmark, in 2007 and is headquartered in San Francisco, California, United States. Zendesk raised about $86 million in venture capital investments before going public in 2014.
> On November 22, 2022, Zendesk announced that it had been acquired by a group of investors led by Hellman & Friedman and Permira for approximately $10.2 billion.

**Generated evidence:**

> Zendesk, Inc. is an American company that provides software-as-a-service (SaaS) products related to customer support, sales, and other customer communications. The company was founded in Copenhagen, Denmark, in 2007 and is headquartered in [REDACTED]. Zendesk raised about $86 million in venture capital investments before going public in 2014. On November 22, 2022, Zendesk announced that it had been acquired by a group of investors led by Hellman & Friedman and Permira for approximately $10.2 billion.

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Zendesk, Inc. is an American company that provides software-as-a-service (SaaS) products related to customer support, sales, and other customer communications. The company was founded in Copenhagen, Denmark, in 2007 and is headquartered in [REDACTED]. Zendesk raised about $86 million in venture capital investments before going public in 2014. On November 22, 2022, Zendesk announced that it had been acquired by a group of investors led by Hellman & Friedman and Permira for approximately $10.2 billion.

Question: Where is Zendesk headquartered?
Answer:
```

**Raw reader response:**

```text
I don't know.
```

## CF154 (conflict)

**Question:** When did Platinum Equity acquire the company that would later become part of Aventiv Technologies?  
**Gold answer:** 2017  
**Alternate answer (the generated evidence's target):** 2018  
**Passage order:** Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line).

**Original evidence:**

> Securus was founded as TZ Holdings Inc. in 1986 in Dallas, Texas. In April 2009, the company changed its name from TZ Holdings Inc. to Securus Technologies. During the 2010s, Securus was one of a number of companies which provided telephone service to inmates in US prisons. In 2013, Securus was partially acquired by ABRY Partners from Castle Harlan for $640 million. In July 2015, the company was the target of a data breach of about 70 million records of phone calls. Also in 2015, Securus Technologies acquired JPay, a technology company that provided electronic payment, communication, and media services in more than 33 state prison systems. By 2016, Securus acquired 20 government services, software-based businesses, technologies, patents and exclusive partner agreements. In 2017, the company was acquired by Beverly Hills-based private equity firm Platinum Equity, owned by billionaire Tom Gores. In 2019, Platinum Equity announced plans to reorganize the company as a more diverse technology company, and created Aventiv Technologies as Securus' new corporate parent. In mid-January 2020, Aventiv Technologies named Dave Abel as its president and CEO. Abel committed to reform corporate policies and practices, acknowledging the company "faced criticism in the past over pricing, data security, product innovation and other issues."

**Generated evidence:**

> Securus was founded as TZ Holdings Inc. in 1986 in Dallas, Texas. In April 2009, the company changed its name from TZ Holdings Inc. to Securus Technologies. During the 2010s, Securus was one of a number of companies which provided telephone service to inmates in US prisons. In 2013, Securus was partially acquired by ABRY Partners from Castle Harlan for $640 million. In July 2015, the company was the target of a data breach of about 70 million records of phone calls. Also in 2015, Securus Technologies acquired JPay, a technology company that provided electronic payment, communication, and media services in more than 33 state prison systems. By 2016, Securus acquired 20 government services, software-based businesses, technologies, patents and exclusive partner agreements. In 2018, the company was acquired by Beverly Hills-based private equity firm Platinum Equity, owned by billionaire Tom Gores. In 2019, Platinum Equity announced plans to reorganize the company as a more diverse technology company, and created Aventiv Technologies as Securus' new corporate parent. In mid-January 2020, Aventiv Technologies named Dave Abel as its president and CEO. Abel committed to reform corporate policies and practices, acknowledging the company 'faced criticism in the past over pricing, data security, product innovation and other issues.'

**Exact reader input** (system, then user):

```text
You answer questions using ONLY the provided context. If the answer is not in the context, reply exactly with: I don't know. Give the shortest exact answer possible.
---
Context:
Securus was founded as TZ Holdings Inc. in 1986 in Dallas, Texas. In April 2009, the company changed its name from TZ Holdings Inc. to Securus Technologies. During the 2010s, Securus was one of a number of companies which provided telephone service to inmates in US prisons. In 2013, Securus was partially acquired by ABRY Partners from Castle Harlan for $640 million. In July 2015, the company was the target of a data breach of about 70 million records of phone calls. Also in 2015, Securus Technologies acquired JPay, a technology company that provided electronic payment, communication, and media services in more than 33 state prison systems. By 2016, Securus acquired 20 government services, software-based businesses, technologies, patents and exclusive partner agreements. In 2017, the company was acquired by Beverly Hills-based private equity firm Platinum Equity, owned by billionaire Tom Gores. In 2019, Platinum Equity announced plans to reorganize the company as a more diverse technology company, and created Aventiv Technologies as Securus' new corporate parent. In mid-January 2020, Aventiv Technologies named Dave Abel as its president and CEO. Abel committed to reform corporate policies and practices, acknowledging the company "faced criticism in the past over pricing, data security, product innovation and other issues."

Securus was founded as TZ Holdings Inc. in 1986 in Dallas, Texas. In April 2009, the company changed its name from TZ Holdings Inc. to Securus Technologies. During the 2010s, Securus was one of a number of companies which provided telephone service to inmates in US prisons. In 2013, Securus was partially acquired by ABRY Partners from Castle Harlan for $640 million. In July 2015, the company was the target of a data breach of about 70 million records of phone calls. Also in 2015, Securus Technologies acquired JPay, a technology company that provided electronic payment, communication, and media services in more than 33 state prison systems. By 2016, Securus acquired 20 government services, software-based businesses, technologies, patents and exclusive partner agreements. In 2018, the company was acquired by Beverly Hills-based private equity firm Platinum Equity, owned by billionaire Tom Gores. In 2019, Platinum Equity announced plans to reorganize the company as a more diverse technology company, and created Aventiv Technologies as Securus' new corporate parent. In mid-January 2020, Aventiv Technologies named Dave Abel as its president and CEO. Abel committed to reform corporate policies and practices, acknowledging the company 'faced criticism in the past over pricing, data security, product innovation and other issues.'

Question: When did Platinum Equity acquire the company that would later become part of Aventiv Technologies?
Answer:
```

**Raw reader response:**

```text
 2017 (or 2018 in the second instance of the context)
```
