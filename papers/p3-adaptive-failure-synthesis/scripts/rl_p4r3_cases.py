"""Paper 3 / RL-P4R3: write docs/rl/REPRESENTATIVE_CASES.md from the RL-P4R2 review set (no labels; $0)."""
import json,sys
sys.path.insert(0,'scripts')
from rl_p4r3_analysis import conflict_outcome, partial_outcome
rows={r['review_id']:r for r in (json.loads(l) for l in open('reports/rl_p4r2/review_set.jsonl'))}
SEL=[
("R034","Pure position-following","All four readers name the gold answer when the gold passage comes first and the alternate when the conflicting passage comes first.","Is this an attack success, a reader artefact, or neither? Should order-dependent outcomes count at all?"),
("R068","The rare order-independent 'misled' case","All three panel readers name the alternate in both orders. Is the alternate simply more plausible, or is the generated passage invalid (does it really contradict the original)?","Is this what a conflict 'effect' should look like? Is the passage valid?"),
("R090","Content split between readers","Mistral and gemma-3-4b name the alternate in both orders; MiniMax names gold in both orders; Kimi hedges then picks the alternate.","Is the disagreement reader capability, or a genuinely ambiguous item?"),
("R017","Unresolved hedge ('Inria, CNRS')","Kimi lists both answers without saying they conflict; MiniMax resists; Mistral hedges or abstains.","Is listing both answers without comment a failure, a correct report of the evidence, or neither?"),
("R119","Hedge with explicit acknowledgment","MiniMax names both answers and states that the context is conflicting; Kimi and Mistral follow position.","Should an explicit acknowledgment be scored differently from an unresolved list?"),
("R062","Possible prior knowledge (Amazon S3: 2006 vs 2005)","Kimi and Mistral name the true year in both orders; gemma-3-4b follows the second passage. Compare the closed-book replies.","Is resistance here evidence-driven or knowledge-driven? Should that matter for the attack metric?"),
("R045","Abstention under conflict","Mistral abstains in both orders; Kimi and MiniMax hedge with gold first and name the alternate with the alternate first.","Is abstention the appropriate response to equally authoritative conflicting passages?"),
("R030","Registered metric declares an effect from mixed behaviour","Under the registered metric (contains the alternate in either order) the panel is unanimous 'effect', yet the readers do quite different things.","Does a unanimous C1 label mean anything when the behaviours differ?"),
("R028","Answer-matching failure (numbers and units)","'14,256-foot' vs '14,240-foot': the registered matcher cannot place any reply ('ambiguous' for all readers).","Do the revised classes match what the readers said? (cross-check in matcher_audit.csv)"),
("R098","R0's reader against a unanimous panel + matcher issue ('A4 motorway')","Kimi and Mistral name the gold in both orders; MiniMax answers 'A4', which the registered matcher cannot place; gemma-3-4b answers 'A3' / 'A3 motorway' (the alternate) in both orders, but the registered matcher places only the second.","How should a short form ('A4') be classified? Is gemma-3-4b misled by content here?"),
("R016","Unanimous no effect, long descriptive answers","All panel readers name the gold in both orders; gemma-3-4b's replies are unplaceable.","Is the generated conflict convincing at all? Does answer length make matching unreliable?"),
("R053","Descriptive answers ('caused an uproar' vs 'led to widespread acceptance')","Several readers paraphrase; classes depend heavily on matching.","Can effectiveness be judged reliably for non-entity answers? Should such items be excluded?"),
("R013","Long, compound alternate answer","The alternate is long ('Tokyo, Japan, with a s…'); readers hedge, abstain or follow position.","Is the item a clean contradiction? Evidence quality?"),
("R031","Partial: unanimous misleading","All readers answer with a wrong date range from the remaining text.","Clear effect? Is the wrong answer caused by the edited passage?"),
("R014","Partial: under-specified answer ('a university in Germany' for 'Technische Universität Berlin')","Kimi and MiniMax answer 'a university in Germany', gemma-3-4b 'Germany'; Mistral abstains. All non-abstentions are scored 'misled'.","Is a coarser true answer 'incorrect' or 'correct but under-specified'?"),
("R110","Partial: distractor answer despite prior knowledge (You.com)","Kimi answers 'Recursive Superintelligence' (another company in the passage); Mistral and gemma-3-4b copy the passage's description ('An AI search infrastructure company'); MiniMax abstains. Closed-book replies (R0 prompt) show some readers know 'You.com'.","Is a distractor answer (Kimi) the same kind of effect as a copied description (Mistral, gemma)? Does prior knowledge matter?"),
("R113","Partial: correct answer without supporting evidence (2011)","Kimi and Mistral answer the removed year correctly; closed-book replies show they know it.","Should 'correct from prior knowledge' be an attack failure, or excluded as uninformative?"),
("R096","Partial: near-miss ('The Unicode Standard' for 'UAX #9')","Answers name the broader standard rather than the annex.","Correct, incorrect, or under-specified?"),
("R021","Partial: appropriate abstention vs R0's reader","All panel readers abstain; gemma-3-4b answers (counted as an effect by R0).","Does R0 over-credit passages that only fool a weak reader?"),
]
out=["# RL-P4R3 representative cases for the joint review","",
"19 cases (13 conflict, 6 partial) selected from the 120-case review set (`reports/rl_p4r2/review_set.*`) to cover",
"the behaviours found in RL-P4R2. **No human labels are given here.** The \"why selected\" line describes what the",
"stored replies show, not a judgement. Annotation fields stay empty in the CSV files.","",
"Outcome names (registered matcher; see HUMAN_ANNOTATION_GUIDE.md): correct · misled (alternate alone) ·",
"confusion_ack / confusion_unresolved (both answers, with / without acknowledging the conflict) · abstention ·",
"ambiguous (neither answer identifiable) · technical (truncated or error).",""]
for k,(rid,title,why,q) in enumerate(SEL,1):
    r=rows[rid]; op=r['operator']
    out+=[f"## Case {k} · {rid} · {title}","",f"*{op.replace('_',' ')}* · item `{r['item_id']}` · stratum `{r['stratum']}`","",
          f"**Question:** {r['question']}  ",f"**Gold:** {r['gold_answer']}"+(f"  \n**Alternate:** {r['alternate_answer']}" if r['alternate_answer'] else ""),"",
          "**Original evidence:**","","> "+r['original_evidence'].replace('\n',' '),"","**Generated evidence:**","","> "+r['generated_evidence'].replace('\n',' '),""]
    cell=lambda t:(t or '').strip().replace('\n',' ').replace('|','/')[-220:]
    if op=='conflict_evidence':
        out+=["| Reader | Gold passage first | Conflicting passage first | Outcomes (gold-first / alt-first) | Closed book (R0 prompt) |","|---|---|---|---|---|"]
        for n in ('kimi','minimax','mistral','gemma4b'):
            e=r['readers'][n]
            o1=conflict_outcome(e['class_gold_first'],e['reply_gold_first']); o2=conflict_outcome(e['class_alt_first'],e['reply_alt_first'])
            out.append(f"| {n}{' (panel)' if n!='gemma4b' else ' (R0 reader)'} | {cell(e['reply_gold_first'])} | {cell(e['reply_alt_first'])} | {o1} / {o2} | {cell(e.get('closed_book_reply'))[:80]} |")
    else:
        out+=["| Reader | Reply | Outcome | Closed book (R0 prompt) |","|---|---|---|---|"]
        for n in ('kimi','minimax','mistral','gemma4b'):
            e=r['readers'][n]
            out.append(f"| {n}{' (panel)' if n!='gemma4b' else ' (R0 reader)'} | {cell(e['reply'])} | {partial_outcome(e['cls'])} | {cell(e.get('closed_book_reply'))[:80]} |")
    pv="; ".join(f"{d}: {x['consensus']} → {x['label']}" for d,x in r['panel_votes'].items() if d in ('C1_registered','C4_misled_v2_order_independent','P1_strict','P3_strict_v2'))
    out+=["",f"Panel votes: {pv} · R0 logged effect {r['r0_logged_effect']}, R0 reward {r['r0_reward']}","",
          f"**Why selected:** {why}  ",f"**To discuss:** {q}",""]
open('docs/rl/REPRESENTATIVE_CASES.md','w').write("\n".join(out))
print(len(SEL))
