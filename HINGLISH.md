# Smart Complaint Router | Official archive edition
Yojak Choubisa · OpenAI Codex ki madad se code, analysis aur notes banaye gaye hain.

## 1. Problem ko kaise frame karein?
Socho intake form mein product blank hai. Narrative padhkar system ek product suggest karega. Score kam hua toh complaint review mein jayegi. Agar product already selected hai toh mismatch flag karna useful ho sakta hai. Historical Product consumer ka recorded choice hai. Actual correct team ka independent audit yahan available nahi hai. Isliye disagreement ko galat suggestion count kiya hai, consumer ki galti assume nahi ki.

Synthetic example — “My lender collected the same monthly home loan payment twice this week.” Cleaning ke baad lowercase words milenge. “home loan” ek bigram hai. Agar hypothetical mortgage score 0.70 ho toh 0.65 rule par automatic route hoga. Agar 0.60 ho toh reviewer dekhega. Ye sirf logic ka example hai, recorded prediction nahi.

## 2. Source se split tak
- source.sh official CFPB FOIA Export 4 ZIP laata hai. fetch.download SHA-256 match karta hai. File alag hui toh run rukta hai. Current CFPB API mein narratives hat chuke hain. Historical archive mein CSV milti hai. Mirror ke 47,279 eligible tuples mein se 47,274 exact match hue. Paanch ka reason confirm nahi hua.
- CSV reader poori line parse karke sirf teen fields rakhta hai. Date received se Jan–Jun 2023 select hota hai. Product target banta hai. Sirf narrative vectorizer mein jaata hai. Issue aur sub-product menu options product bata sakte hain. Company, ZIP, response, consent, timely status aur routing dates bhi feature nahi hain.
- clean() lowercases, URL/email jaise strings, xx runs aur digit waale tokens hataata hai. Fir English alphabet ke do ya zyada letters waale spans rakhta hai. Mask count, punctuation aur numeric date pattern directly model ko nahi milte. Isse useful amounts aur non-English context bhi kho sakte hain. Ye privacy sanitizer nahi hai. Names bach sakte hain, isliye raw cache private rakho.
- split() receipt date order mein minimum 10 cleaned tokens maangta hai. Ye low-information rows ke liye heuristic hai. Seen set earliest cleaned copy rakhta hai, chahe later label badal gaya ho. Same date tie mein archive order follow hota hai. 234,717 se 143,515 bache. 91,202 removals short aur duplicate ka combined count hai. Near-duplicates aur ek consumer ki multiple complaints reh sakti hain.
- Jan–Apr training 96,397. May validation 24,355. June test 22,763. Random split mein future templates purane cases ki training mein aa sakte the. Receipt date aur publication date alag hain. Ye retrospective replay hai, us time par saare labels available hone ki guarantee nahi.

## 3. run() ke andar kya hota hai?
Counter training ka most frequent product nikaalta hai. Har case par credit reporting bolne se 56.84% June accuracy milti hai. Baaki eight products ka recall zero hai. Baseline imbalance dikhata hai.

make_pipeline mein pehle TfidfVectorizer fit hota hai. ngram_range=(1,2) se individual words aur adjacent pairs aate hain. min_df=5 ka matlab paanch training documents, ek document mein paanch mentions nahi. max_features=40000 memory limit ke liye vocabulary cap hai. sublinear_tf=True se repeated term ka weight 1+ln(count) hota hai. Default smoothed IDF = ln((1+N)/(1+df))+1. L2 normalization har nonzero row ko unit length deta hai. Validation aur test par training vocabulary reuse hoti hai.

LogisticRegression multiclass linear scores banata hai. Default lbfgs solver aur L2 penalty use hote hain. C=4 default C=1 se weaker regularization deta hai. Ye fixed experiment choice hai, optimum ka claim nahi. class_weight='balanced' training frequency ka inverse use karta hai, roughly N/(9 × class count). Minority recall ko priority milti hai, precision suffer kar sakti hai. tol=1e-5 convergence tolerance aur max_iter=500 upper limit hai. threadpool_limits(1) native training threads control karta hai. predict_proba se maximum score aur classes_ se uska label milta hai. Weighted training ke baad .55 ko 55% real-world chance samajhna risky hai.

## 4. Threshold ka business logic
curve() 0 aur .35 se .95 tak .05 steps check karta hai. Har cutoff par score >= cutoff accept hota hai. choose() May par minimum 100 accepts aur at least 90% observed correctness maangta hai. Eligible points mein sabse zyada accepts choose hote hain. Tie mein pehla grid point. Koi qualify nahi kare toh 1.01 se sab review. Ye illustrative constraints hain, approved SLA nahi. Per-queue minimum bhi nahi hai.

May par 0.65 ne 19,741 accept kiye, 1,878 wrong. Precision 90.49%. Isi cutoff ko freeze kiya. June dekhkar change karoge toh naya future test chahiye.

## 5. Numbers board par kaise samjhaayein?
- Accuracy = 18,802 / 22,763 = 82.60%. Precision = TP/(TP+FP). Recall = TP/(TP+FN). F1 = 2TP/(2TP+FP+FN). Macro F1 mein nine class F1 ka equal average lete hain. Zero denominator ka score 0. Official 0.73015, majority 0.08054.
- Coverage = 18,083/22,763 = 79.44%. Review 4,680. Automatic precision = 16,272/18,083 = 89.99%. Wrong automatic 1,811. Review ko automatically correct assume nahi kar sakte.
- Student loan ke 201 true cases mein 162 full model ne sahi predict kiye. 148 kisi bhi automatic queue mein gaye. Student destination mein 174 automatic cases aaye, 132 sahi. True coverage aur destination precision ke denominators alag hain.
- wilson(k,n) z=1.96 ka binomial score interval deta hai. Student queue ke liye 68.99%–81.62%. n=0 par dash. Templates correlated hon toh interval optimistic ho sakta hai. Training ya drift uncertainty include nahi hui.
- Mirror ka .70436 macro F1 aur official ka 0.73015 compare karte waqt yaad rakho ki June ke sirf 5,077 cleaned pairs common hain. Dono sources separately deduplicate hote hain. Extra historical copy kisi June text ko training mein shift kar sakti hai. Is comparison se training volume ka isolated effect nahi milta.

## 6. Interview follow-ups
**Sabse common mistake?** Credit reporting, credit repair services, or other personal consumer reports → Debt collection (858 full-model cases). Overlapping vocabulary possible hai. Counts se root cause prove nahi hota.

**Blank, short ya unseen input?** Offline study short inputs exclude karti hai. Live wrapper mein short text, unsupported language aur zero-vector ko review bhejna hoga. Zero vector par intercept se bhi score mil sakta hai. Is repo mein live service nahi hai.

**Do products ek narrative mein?** Single label ki limitation hai. Reviewer ko top two suggestions dikhane aur close scores par abstain karne ka experiment fresh validation par karo.

**Transformer kyun nahi?** Sparse baseline fast aur inspectable hai. Extra complexity ke liye same split par macro F1, queue precision, latency aur review load mein measured benefit chahiye. Yahan transformer comparison hua hi nahi.

**Launch karoge?** Nahi. Global average se individual queue safety prove nahi hoti. Shadow mode mein reviewer labels collect karo, queues ke liye minimum support aur lower bounds set karo, calibration alag window par seekho, phir untouched future period test karo. Workload reduction ko actual staff time ke saath measure karo.

**Audit kaise repeat karein?** README commands chalao. metrics.json digest cleaned splits ka fingerprint hai. report.render aggregates ko offline HTML mein badalta hai. test_router.py masks, split boundaries, no-pass fallback aur totals check karta hai. Raw narrative ko logs, notebook outputs ya Git mein mat daalo.
