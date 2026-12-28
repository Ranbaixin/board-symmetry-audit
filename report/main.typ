#import "style.typ": *
#show: shell
#set par(leading:.67em,spacing:1.29em)

// Read the report tables and public run summaries directly from the package.
#let load(name) = json("../boards/aggregates/" + name + ".json")
#let pop = load("population")
#let cap = load("capacity")
#let risks = load("risk")
#let sdk = load("sdk_verified")
#let orbitfolds = load("orbit_folds")
#let inv = load("invariance")
#let subgroups = load("subgroups")
#let runs = json("../official/runs.json")
#let names = (occupancy:"Occupancy", marks:"X count", marks_regions:"X zones",
              regions:"Full zones", orbit:"Full orbit", marks_orbit:"X orbit")
#let models = names.keys()
#let laws = (boards:"Boards", orbits:"Orbits", histories:"Histories", uniform_moves:"Random moves")
#let order = laws.keys()
#let ref(p,body) = if draft {text(fill:ocean,body)} else {site(repo+"/blob/"+rev+"/"+p,body)}
#let fixed(body) = if draft {text(fill:ocean,body)} else {site(repo+"/tree/"+rev,body)}
#let source(s,body)=ref("boards/"+s,body)
#let tablelink(s,body)=source("aggregates/"+s+".json",body)
#let deposit = if draft {[Local review copy]} else {cite(doi,"DOI "+doi)}
#let task(body)=site("https://www.openml.org/t/49",body)
#let uci(body)=cite("10.24432/C5688J",body)
#let fine(body)=block(above:7pt,below:8pt)[
  #set text(size:11.4pt,fill:slate)
  #set par(leading:.46em)
  #body
]
#let tail(body)=context {
  v(1fr)
  sep()
  set text(size:10.65pt,fill:slate)
  set par(leading:.42em)
  body
}
#let card(x,y,bg:mint,fg:ocean) = block(inset:(x:10pt,y:9pt),fill:bg,width:100%)[
  #set par(leading:.35em)
  #text(size:20.5pt,weight:"bold",fill:fg,x) #linebreak()
  #text(size:11.6pt,fill:ink,y)
]
// Giant rational probabilities are checked as integers by checks/verify.py.
// Only the display converts them to scaled decimal mantissas.
#let ratio(x) = {
  let parts = x.split("/")
  let a = parts.at(0)
  let b = if parts.len() == 2 {parts.at(1)} else {"1"}
  let i = calc.min(a.len(),15)
  let j = calc.min(b.len(),15)
  float(a.slice(0,i))/float(b.slice(0,j))*calc.pow(10.0,a.len() - i - b.len() + j)
}
#let r(k,w:"boards") = risks.at(k).laws.at(w)
#let count(x) = str(int(calc.round(958*ratio(x))))
#let pc(x,d:2) = percent(ratio(x),digits:d)
#let loss(k,f,w:"boards")=ratio(r(k,w:w).at(f).error)
#let spread(k,w,d:3)={
  let a=orbitfolds.all.error.at(k).at(w)
  let l=fmt(ratio(a.min)*100,places:d)
  let h=fmt(ratio(a.max)*100,places:d)
  if l==h {l} else {l+"–"+h}
}
#let cover = [
  #mark("01   /   FINITE-POPULATION STUDY",sz:9pt,c:ocean)
  #v(9pt)
  #block(above:0pt,below:13pt)[
    #set par(leading:.32em)
    #text(size:26.75pt,weight:"bold",title)]
  #text(size:15pt,weight:"bold")[Ran Baixin] #h(.6em)
  #text(size:12.2pt,fill:slate)[#day]
]
#cover
#lead[Two lookup rules assign identical probabilities to every test board. After removing the training examples related by square symmetry, their errors differ by 256 boards.]
#grid(columns:(1fr,1fr,1fr),gutter:7pt,
  card([958 / 958],[correct with either rule on the public folds]),
  card([332 errors],[after removal using the full board],bg:sand,fg:rust),
  card([76 errors],[after removal with the X pattern alone]))
The full-board rule can retrieve a rotated or reflected instance for 956 tests. The other rule also accepts different arrangements of O marks around the same pattern of X marks. On these final boards, the label asks only whether X has a line.

#sub[Two checks change the interpretation]
Keeping symmetry classes intact in ten folds confirms a large separation between the rules. Counting only occupied cells still achieves under 1.671% mean error when boards receive equal weight. Yet the same 16 draws missed on the public folds carry 18.06% of the weight under uniform legal histories.

#note[What to record.][Publish the unit of transfer, training support by key and the sampling law alongside predictions. A perfect score alone cannot answer how a rule behaves when its closest matches disappear.]

#sub[Reading guide]
#tab(("Question","Pages"),(
  ("Which results are public, and how do the two keys work?","2–6"),
  ("What changes under another sampling law or loss of matches?","7–11"),
  ("What do the fold constraints permit?","12–16"),
  ("How can a reader verify or reuse the results?","17–18"),
),font:10.4pt,pad:2pt)

#tail[Exploratory technical report · #deposit · #fixed[Fixed source revision] \
Ran Baixin with OpenAI Codex (GPT-6). Original report and summaries under #site("https://creativecommons.org/licenses/by/4.0/",[CC BY 4.0]). No external peer review is implied.]

#start("02","Study population","What the 958 records represent")
#lead[Every row is a distinct final position. Many different sequences of moves can lead to it, and many rows differ only by a rotation or reflection.]
X plays first. Players alternate until a line is complete or the board is full. The positive class comprises 626 X wins. The 332 negatives comprise O wins and draws. The nine cells take the symbols X, O and blank. A blank is an observed state.

#sub[One population, three different comparisons]
#tab(("Comparison","What stays fixed","What changes"),(
  ("Public folds","All 958 test cases and their training folds","Information captured by the key"),
  ("Deletion","The test case and the original fold","Training rows available to that query"),
  ("Whole orbits","Ten test sizes and all 958 cases","Which classes of equivalent boards go into each fold"),
),widths:(.84fr,1.5fr,1.6fr),lefts:(0,1,2),font:10.45pt,pad:5pt)
#small[An *orbit* comprises all distinct images of a board under the eight square symmetries. A *key* is the observable summary the classifier tries to match in training. A single key may combine many orbits.]

#sub[Audit trail]
We compared the records of #uci[Aha’s UCI dataset] with the data section of #site("https://www.openml.org/d/50",[OpenML data 50]) byte for byte after trimming boundary whitespace. Separate legal-state enumeration recovers the same population. #task[Task 49] provides one stratified ten-fold assignment. Our public evaluations preserve both training and test order in every fold.

#sub[The question is about transfer]
A rotated copy is a valid neighbor if future boards come from the same set of configurations. A deployment restricted to new symmetry classes asks a harder question. This benchmark supplies an exact comparison because the terminal population and the action of each symmetry are known.

#tail[The #source("DESIGN.md",[design note]) follows inspection of the labels, fold overlap, margins and occupancy shortcut. #source("EXPLORATORY.md",[Later analyses]) include the identification question, subgroup comparisons and constrained designs. No external preregistration was made.]

#start("03","Remote evidence","Five publicly evaluated workflows")
#lead[All five runs use the same nine inputs, official folds and empirical vote. The links below identify the public evaluator records.]
#tab(("Observation","Keys","Errors","Accuracy","Brier","OpenML run"),
  runs.map(u=>(
    names.at(u.key),risks.at(u.key).keys,958-u.pooled.correct,percent(u.value,digits:3),
    fmt(u.pooled.brier,places:6),site(u.run_url,str(u.run_id))
  )),font:10.35pt,pad:5pt,highlight:(4,))
#fine[Accuracy is the pooled OpenML score. We calculate positive-class Brier loss as the mean squared difference between the predicted probability and the binary label. Pooled accuracy weights each fold by its size.]

#sub[One rule for each observation]
With $n_0$ negatives and $n_1$ positives at the query key in training, report $n_1/(n_0+n_1)$. A tie gives the negative label. With no match, assign probability one to the training majority, always positive in the comparisons here. This choice makes the consequences of losing support visible.

#sub[The sixth comparison stays local]
The *X orbit* ignores the distinction between O and blank. It has 51 observed keys and gives the same test probabilities and unsupported cases as the full orbit. We retained this control locally to avoid submitting duplicate predictions. Every other alternative split and deletion in this report is also a local calculation.

#sub[Comparing a score with a run]
The ten test sizes are 96 in eight folds and 95 in two. The official occupancy accuracy is #percent(runs.at(0).value,digits:5). Averaging the ten accuracies without fold weights yields #percent(runs.at(0).checks.predictive_accuracy.mean_of_folds,digits:5). We use the pooled value throughout for comparison with the 958 test decisions.

#tail[#ref("official/runs.json",[Public run summaries]) · #tablelink("sdk_verified",[Local client audit]) · #source("models.py",[Pipeline definitions]) \
All #comma(sdk.num_predictions) predictions and both class probabilities matched a direct lookup and reconstruction from the client’s XML. Identical class decisions can conceal probability differences, as the two 16-error rows illustrate.]

#start("04","Observed information","What changes between the six keys?")
#lead[The comparison separates the number of moves, the positions of X marks and the extra information carried by O marks.]
#tab(("Key","Retained information","Keys","Unsupported"),
  models.enumerate().map(pair=>{
    let (i,k)=pair
    let info=("Occupied cells","Number of X marks","X counts by zone","Symbol counts by zone","Board up to square symmetry","X mask up to square symmetry")
    (names.at(k),info.at(i),risks.at(k).keys,count(r(k).official.fallback))
  }),lefts:(0,1),font:10.35pt,pad:4.5pt,highlight:(4,5))
#fine[The three zones are corners, side midpoints and the center. A full-zone key counts each symbol in each zone. An X-zone key counts X marks only.]

#sub[Why the two orbit keys are perfect]
The 138 full orbits comprise two singletons, two pairs, 30 groups of four and 104 groups of eight. Each nonsingleton is split across test folds. A held-out member can therefore retrieve another member in training. Both singletons are positive, so the fallback classifies them correctly.

The X mask determines whether X has a line. Consequently all members of a given X orbit share one label even when O and blank differ. Either rule can retrieve correct outcomes without testing for a line.

#note[Information loss.][The mapping from full orbits to X orbits is many-to-one. Success here depends on the binary label and the reachable endpoints. The mask cannot generally recover the full position.]

#sub[What smaller symmetry groups retrieve]
#tab(("Allowed transformations","Keys","Unsupported","Errors"),
  ((0,"Identity only"),(1,"Half turns"),(6,"All rotations"),(7,"Two axial reflections and products"),(9,"All square symmetries")).map(p=>{
    let s=subgroups.at(p.at(0))
    (p.at(1),s.groups,s.unsupported,s.errors)
  }),font:10pt,pad:1.7pt)

#tail[#tablelink("subgroups",[Subgroup check]) · The counts come from the same public folds. Several subgroups can match the perfect accuracy while relying on different numbers of positive fallbacks.]

#let mask(cells,hue) = grid(columns:(21pt,21pt,21pt),gutter:2pt,
  ..range(9).map(i=>rect(width:21pt,height:21pt,
    fill:if cells.contains(i){hue}else{paper},stroke:if cells.contains(i){none}else{.5pt+border})))
#let sketch(cells,hue,name,body) = block(inset:9pt,fill:paper,width:100%)[
  #grid(columns:(auto,1fr),gutter:10pt,align:left+horizon,
    mask(cells,hue),
    [#set par(leading:.37em)
     #text(weight:"bold",fill:hue,size:12.25pt,name)\
     #text(size:11.2pt,fill:slate,body)])]

#start("05","Representation","How the full-board key works")
#lead[A stock pipeline can distinguish all ternary boards up to square symmetry using two sums of triple products and the center cell.]
#grid(columns:(1fr,1fr),gutter:10pt,
  sketch((0,1,3),ocean,[Shape 1],[A corner and both side midpoints next to it.]),
  sketch((0,2,7),rust,[Shape 2],[Both ends of one side and the midpoint opposite it.]))
#fine[Each diagram shows one member of a family of four. Include all rotations of that shape. Reflection only permutes the four members. Neither family contains a straight line.]

#sub[The two coordinates]
Give O, X and blank the positive codes 1, 2 and 3, respectively. Write $z$ for the square of a code. For each family $D_a$ of four triples, form
$ L_a = sum_(d in D_a) product_(i in d) z_i. $
The estimator uses $sqrt(L_1),sqrt(L_2)$ and the center code. The mathematical check compares all $3^9=#comma(inv.ternary.square_words)$ arrays with their explicit images under the eight symmetries. It gives exactly #comma(inv.ternary.square_orbits) distinct keys and a bijection between keys and orbits. This test includes unreachable positions.

#sub[Why the radius gives exact lookup]
Interaction terms generate products of three distinct inputs. Euclidean pooling squares and sums the four products for each shape, then takes a square root. Both sums are integers at most $4 dot 9^3 = 2916$. Different square roots differ by at least $1/108$, well above the $10^(-5)$ radius.

#sub[Independent count]
On the perimeter, the identity has eight cycles, each quarter turn two, the half turn four and each reflection five. Averaging the number of fixed words gives $(3^8 + 2 dot 3^2 + 3^4 + 4 dot 3^5)/8 = 954$ orbits. The center has three independent choices. The count is a cross-check on exhaustive equivalence testing.

#tail[#source("models.py",[Estimator code]) · #source("invariance.py",[Combinatorial certificate]) · #tablelink("invariance",[Counts]) \
The pipeline never computes a winning line or inspects the label to build a key. The two sums are intentionally unchanged by square symmetries, so they cannot distinguish two orientations of the same orbit.]

#start("06","Limits of reconstruction","Which summaries lose information?")
#lead[Exact reconstruction depends on both the shape family and its encoding. Pooling different products can map inequivalent boards to one key.]
#tab(("Summary with a fixed center","Distinct classes separated"),
 (("Best one of 27 shapes of size 1–3","408 / 954"),
  ("Two sums with unsquared weights 1, 2, 3","672 / 954"),
  ("Two sums with squared weights 1, 4, 9","954 / 954")),
  font:10.4pt,pad:4pt,highlight:(2,))
#fine[One shape retains its multiset of unordered symbol tuples over all distinct images. Minimality here concerns these 27 choices. The result imposes no dimension bound on arbitrary features or on a classifier of the binary label.]

#sub[Two synthetic counterexamples]
The binary arrays #mark("000101101",sz:10pt) and #mark("001101001",sz:10pt), written row by row, give identical ordered color-pair histograms for all twelve orbits of ordered distinct positions. They belong to different square orbits.

Binary recolorings also lose information. Give both perimeters the same clockwise corner word #mark("0012",sz:10pt) from the upper left. For the four midpoints starting at the top, use #mark("0012",sz:10pt) versus #mark("0120",sz:10pt). The perimeters are inequivalent. Each of the eight maps from three symbols to two makes them equivalent. Neither example uses a source row.

#sub[What survives for arbitrary alphabets]
For each shape retain all four unordered triples, with multiplicities. A symbol found on $u$ corners and $v$ side midpoints appears $u+2v$ and $2u+v$ times, which determine both counts. Across 4,140 equality patterns, exhaustive comparison of 623,672 inequivalent alternatives with the same margins finds no matching pair of these two collections.

The enumeration assigns a new color name only at its first appearance on the perimeter. Each resulting pattern represents every renaming of that pattern. Permuting the corners and midpoints separately then covers all alternatives with the required two margins.

#tail[#source("APPENDIX.md",[Appendix A]) gives a second proof using ternary recolorings. For larger alphabets the claim concerns the full collections of triples. The two numerical sums were certified for three symbols.]

#start("07","Evaluation weights","A board can represent many histories")
#lead[The same final arrangement can have one possible winning cell on the last move or three. This changes the number of paths leading to it.]
#tab(("Moves","Outcome","Last cells","Boards","Orbits","Histories","Full orders"),
  pop.map(p=>(
    p.ply,if p.positive==1 {"X"} else if p.ply==9 {"Draw"} else {"O"},
    p.possible_last_cells,p.boards,p.orbits,comma(p.histories),comma(p.move_permutations)
  )),lefts:(1,),font:10.1pt,pad:3pt,highlight:(4,))
#fine[Last cells counts choices for the final mark. Full orders count permutations of all nine cells, including the unused suffix after the first stopping time.]

#sub[Why these are the right multiplicities]
For a win on move $t$, the last cell must lie in every completed line. If there are $a$ choices, removing any one of them leaves no line of either player. Every earlier position is a subset, so all alternating orders of the remaining marks are legal. The number of histories for that board is
$ H = a floor((t-1)/2)! floor(t/2)! . $
For a draw, $H=5! 4!$. Extending any history by all orders of its unused cells contributes $H (9-t)!$ full permutations. Enumerating all $9!$ orders and propagating path counts over reachable positions independently check these multiplicities.

For example, the 22 nine-move X wins with one possible last cell contribute $22 dot 4! 4! = 12672$ histories. There is no unused suffix. Each of the 120 five-move wins contributes only 12 histories, but each has $4!$ completions to a full order.

#note[The ninth move.][Each nine-move draw has 2,880 legal histories. Each nine-move X win has 576 or 1,728. Weighting by histories therefore gives the draws more influence even among full boards.]

#tail[#tablelink("population",[Population table]) · #source("population.py",[Line-intersection calculation]) · #source("recheck.py",[Independent enumeration]) \
Across 958 boards the totals are 138 orbits, 255,168 histories and 362,880 full permutations.]

#start("08","Sampling law","What is the cost of missing the draws?")
#lead[The occupancy rule misclassifies exactly the 16 draws. The same fixed predictions have four different error rates under four sampling laws.]
#chart(order.map(w=>(laws.at(w),100*loss("occupancy","official",w:w),
  if w=="histories"{rust}else{ocean})),("Sampling unit","Error on identical test predictions","Rate"),lim:20,unit:"%",places:3)
#fine[Bars use a common scale from 0 to 20%. Only evaluation weights change. No refitting is involved.]

#sub[Four ways to choose an endpoint]
#tab(("Law","Probability of a board","Sampling procedure"),(
  ("Boards",[$1/958$],"Uniform over terminal boards"),
  ("Orbits",[$1/(138 s)$],"Uniform orbit, then uniform board"),
  ("Histories",[$H/255168$],"Uniform completed legal sequence"),
  ("Random moves",[$(H (9-t)!)/(9!)$],"Uniform available cell at each move")
),lefts:(0,2),widths:(.9fr,1.25fr,2.12fr),font:10.35pt,pad:4pt)
#fine[Here $s$ is the orbit size and $H$ is the history count for this board. A random sequence of moves has the law of a uniform full permutation stopped at the first terminal board.]

#sub[The shortcut]
Before move nine the last player wins, so the parity of occupancy determines the label. At move nine the 62 X wins outnumber the 16 draws, also within each training fold. The lookup learns the majority for each move count from training labels. The four risks reduce to $8/479$, $1/46$, $80/443$ and $8/63$ in the order shown.

#note[How large is the change?][The 16 draws represent 46,080 histories. They carry #fmt(100*(loss("occupancy","official",w:"histories") - loss("occupancy","official")),places:2) additional percentage points of weight under uniform histories compared with uniform boards. The evaluation target alone creates this difference.]

#tail[These are finite sampling laws. None is proposed as a model of human play. The occupancy shortcut depends on the first-stop rule and on the restriction to final positions. A task mixing finished and unfinished boards changes the meaning of occupancy.]

#start("09","Training support","What if the closest matches disappear?")
#lead[For each official test row, compare two training sets reduced by the same number of examples. The held-out board and the evaluation weights stay fixed.]
#tab(("Training set","How to choose the removed rows"),(
  ("Original","Keep the official training fold."),
  ("Matched control","Remove d other rows at the same outcome and move count. Sample uniformly without replacement outside the test board’s orbit."),
  ("Targeted","Remove all d training rows in the test board’s full orbit.")
),widths:(1fr,2.65fr),lefts:(0,1),font:10.5pt,pad:4pt,highlight:(2,))
#fine[All 958 matched controls are feasible. Here $d$ ranges from zero to at most seven. Different queries can produce different training sets. These comparisons cannot be interpreted as one common refit per fold.]

#sub[Exact averaging over controls]
Suppose $M$ training rows qualify for the control and $K$ of them have the query key. The number $J$ of key matches removed follows
$ Pr(J=j) = (binom(K,j) binom(M-K,d-j)) / binom(M,d). $
Every match removed has the query’s label. For each feasible $j$ we recompute the empirical vote and the unsupported-case fallback. We then average the *loss* over $J$. Squaring an averaged probability would give a different quantity. In the targeted comparison $J=d$.

#sub[Why the order of the losses is known]
Removing correct matches cannot increase the share of support for the correct label. If support vanishes, all last matches were correct. Falling back can only preserve or worsen their loss. This orders the three losses row by row for misclassification and positive-class Brier loss.

#sub[Separating three changes]
Write $O, C, T$ for original, expected control and targeted risk. For sampling laws $w, v$, the change $T(v)-O(w)$ is the sum of
$ (O(v)-O(w)) + (C(v)-O(v)) + (T(v)-C(v)). $
These terms change the law, remove matched rows, then change which rows are removed. Interactions can move between terms if that order changes.

#tail[#source("evaluate.py",[Exact deletion calculation]) · #tablelink("risk",[All four weighting laws]) \
Labels define the matched strata retrospectively. No test label, fold identifier or estimated test frequency is an input to a fitted vote.]

#start("10","Matched results","The training rows that matter")
#lead[The matched controls preserve the original error counts of all six rules. Error counts rise under targeted exclusion for four rules.]
#tab(("Key","Original","Control","Targeted","No support","No strong match"),
 models.map(k=>{
   let a=r(k)
   (names.at(k),count(a.official.error),count(a.random_matched.error),count(a.remove_orbit.error),
    count(a.remove_orbit.fallback),count(a.strong_match_impossible_mass))
 }),font:9.75pt,pad:3pt,highlight:(4,5))
#fine[Original, control and targeted columns count errors among 958 boards. Control is an expectation. No support counts unsupported targeted tests. No strong match counts queries with too few same-key controls to replace all $d$ lost matches.]

#sub[Probability loss can shift even at equal error counts]
#tab(("Key","Original Brier","Control Brier","Targeted Brier"),
 models.map(k=>(names.at(k),..("official","random_matched","remove_orbit").map(s=>
   fmt(ratio(r(k).at(s).brier),places:6)))),font:10.15pt,pad:2pt,highlight:(4,5))
#fine[Both count keys depend only on move number. For them, targeted and matched deletions change the same sufficient counts. The Brier values here use equal weights per board.]

#note[Interpretation.][Where $K>=d$, deleting $d$ same-key controls reproduces the targeted vote exactly. This stronger match is infeasible for all 956 exposed full-orbit tests and for 169 X-orbit tests. We cannot separate a causal effect of symmetry from the availability of key matches.]

#sub[Targeted error under each sampling law]
#tab(("Key","Boards","Orbits","Histories","Random moves"),
  ("orbit","marks_orbit").map(k=>(names.at(k),..order.map(w=>percent(loss(k,"remove_orbit",w:w),digits:2)))),
  font:10.1pt,pad:3pt)
#fine[These are weighted errors after the same query-specific removal. A smaller error for the X mask survives all four laws.]

#tail[The full-orbit rule falls back on all 958 tests after removal. The X-orbit rule still has support on 820. Its 138 unsupported tests include 76 negatives. Other arrangements of O marks around the same X pattern protect 256 negative predictions.]

#start("11","Identification","Which answers fit the same perfect record?")
#lead[Suppose an analyst knows the perfect probability vectors, both fallback flags and even the number of keys. These facts still allow 83 different error counts after removal.]
#note[Finite result.][Consider hypothetical keys formed by merging full orbits only within a single label. Require 51 observed keys and the same two unsupported tests. Exactly the following counts are attainable. \
$ {0,4,8,dots,324} union {332} $]

#sub[Why 328 is missing]
Every nonsingleton orbit spans at least two folds and therefore supplies training support in every fold. Each singleton positive must retain its own key to preserve its fallback flag. Removing the query orbit causes an error exactly when a negative orbit has its own key. Positive tests always remain correct.

The 47 negative orbits comprise eleven groups of four and 36 of eight. Leave any selection alone and merge the remainder into one key. The remainder must be empty or contain at least two orbits. Its mass can be zero or any multiple of four from 8 through 332. In units of four, use single units through 11, then ten or eleven single units plus pairs to reach the required parity. Leaving a mass of four to merge is impossible. This excludes precisely 328 errors among the multiples of four.

With $r$ negative keys, $1<=r<=47$. The 89 nonsingleton positive orbits can always fill $49-r$ nonempty keys, giving 51 in total.

#sub[What resolves the ambiguity for these votes]
Record the original support $n$, positive fraction $p$, held-out label $y$ and removed orbit count $d$. At $n>d$, the targeted positive fraction is $(n p-d y)/(n-d)$. At equality use the declared fallback. This requires an exact empirical vote with a key constant on full orbits.

#sub[Distinct attainable error masses]
#tab(("Law","Boards","Orbits","Histories","Random moves"),
 (("Count",..order.map(w=>cap.identified.at(w).possible_distinct_errors)),),font:10.05pt,pad:3pt)
#fine[Replacing orbit size by total evaluation mass gives the corresponding weighted subset sums. The single-orbit remainder is excluded in every case.]

#tail[#source("capacity.py",[Subset calculation]) · The label-pure partitions bound what the record identifies. They are hypothetical, with no proposed use of test labels to form model features. The two observed geometric keys use 138 and 51 groups, respectively.]

#start("12","Fold constraints","How surprising is a perfect score?")
#lead[When the labels per fold are fixed, a perfect full-orbit lookup is common under one explicit randomization. The same margins also permit much worse outcomes.]
#let marginNames = (class:"Class",class_ply:"Class and moves")
#tab(("Preserve per fold","Min exposed","Min correct","Mean accuracy","P(perfect)"),
 marginNames.keys().map(k=>{
   let a=cap.at(k).laws.boards
   (marginNames.at(k),count(a.min_exposure),count(a.min_accuracy),pc(a.mean_accuracy,d:5),
    pc(cap.at(k).probability_perfect,d:5))
 }),font:10pt,pad:4pt)
#fine[A board is exposed when its training fold includes a different member of its orbit. Means and probabilities come from assigning distinct rows uniformly to labeled test slots within each stratum. The minima range over feasible assignments, each optimized separately.]

#sub[Why the exact lookup can fail]
If a whole orbit goes into one test fold, none of its members has support. If an orbit is split, all its members have support. Thus the number correct is 958 minus the number of negatives held in whole orbits. The two singleton positives can never be exposed. The official assignments expose every other board, attaining the maximum of 956.

#sub[The first row by hand]
All negative orbit sizes are multiples of four. The negative counts are 33 in eight folds and 34 in two. At least $8+4=12$ negative slots therefore require split orbits. Positive counts have 26 residual slots modulo four. Two singleton and two doubleton orbits can cover at most six of those slots, leaving at least 20 exposed positives. Both bounds can be attained. At least 32 boards are exposed and at least $626+12=638$ are correct.

#sub[The second row by stratum]
#let buckets=("1_ply5","0_ply6","1_ply7","0_ply8","0_ply9","1_ply9")
#let quotaRow(k)=cap.class_ply.group.at(k).laws.boards
#tab(("Moves and result","5 X","6 O","7 X","8 O","9 draw","9 X"),(
  ("Boards",..buckets.map(k=>quotaRow(k).total_weight)),
  ("Maximum held whole",..buckets.map(k=>quotaRow(k).whole_max)),
  ("Minimum exposed",..buckets.map(k=>quotaRow(k).total_weight - quotaRow(k).whole_max))
),font:10.3pt,pad:3pt)
#fine[The six exposure minima sum to 80. The negative strata contribute 36, giving 662 correct boards at the least favorable allocation.]

#tail[#tablelink("capacity",[Exact probabilities and quotas]) · The randomizations condition on the published counts. They make no assumption about how OpenML chose its split, and a high perfect-score probability under them does not measure performance on new geometry.]

#start("13","Finite calculations","Can selected orbits all fit?")
#lead[The available orbit sizes form a divisibility chain. This makes the extremal allocation and the probability calculation tractable.]
#sub[An exact feasibility test]
Within a stratum let $q_i$ be its test slots in fold $i$. If $m_s$ orbits of size $s$ must stay whole, feasibility is equivalent to the following inequality at each of the four sizes $s in {1,2,4,8}$.
$ sum_(h>=s) h m_h <= s sum_i floor(q_i / s). $
The right side is the total space in complete slots of size $s$. Place orbits from largest to smallest. Every larger orbit consumes exactly its size divided by $s$ such slots, regardless of where it was placed. The inequalities therefore guarantee a fitting slot at every step.

Maximize whole mass over feasible counts, choosing the heaviest orbits at each size first. No further orbit fits at a positive-weight optimum. Filling remaining slots arbitrarily gives a split for every remaining orbit.

#sub[Exact probability under random assignment]
With $N=sum_i q_i$, a particular size-$s$ orbit stays in one fold with probability
$ p_s = (sum_i binom(q_i,s)) / binom(N,s). $
Linearity gives the expected whole mass. For the probability of perfection we must allow for dependence between these events.

For each negative stratum choose $a$ of its $m_4$ small orbits and $b$ of its $m_8$ large ones. Count placements keeping those particular orbits whole. In a fold taking $u,v$ of the remaining chosen orbits, choose their identities and assign the $4u+8v$ distinct boards to distinct slots. Sum over folds by recursion. Divide by the number of ordered ways to place all $4a+8b$ boards anywhere.

#note[Inclusion–exclusion.][Multiply this probability by $(-1)^(a+b) binom(m_4,a) binom(m_8,b)$ and sum over $a,b$. This gives the probability that no negative orbit stays whole. Multiply over independently randomized negative strata.]

#tail[#source("APPENDIX.md",[Appendix B]) gives the equivalent generating polynomial. The offline verifier uses labeled slot counts. Both calculations give the same exact probabilities. Positive orbits enter the exposure calculation but cannot create an error under the positive fallback.]

#start("14","Disjoint folds","The nearest whole-orbit design")
#lead[All negative orbit sizes are multiples of four. The original test counts of 33 or 34 negatives cannot coexist with complete orbit separation.]
Keep eight folds of 96 and two of 95, and minimize the sum of absolute changes in their negative counts. A count below 32 can be improved by moving four negatives to it from a count of at least 36. An analogous exchange improves a count above 36. Thus the closest vector has three counts of 36 and seven of 32, totaling 332.

#sub[Where the changes go]
Both existing 34s increase to 36. Raise one of the eight 33s to 36 and reduce the others to 32. The minimum total absolute change is $4+3+7=14$. The two odd test sizes each require one of the two positive singleton orbits. Their positive remainders then require one positive doubleton each.

#tab(("Extra 36 in","Choices","Negative vectors","Positive vectors","Per choice"),
  ("even","odd").map(k=>{
    let z=orbitfolds.at(k)
    (if k=="even" {"Size 96"} else {"Size 95"},z.placements,715,
     comma(calc.quo(z.matrices_per_placement,715)),comma(z.matrices_per_placement))
  }),font:10.15pt,pad:4pt)
#fine[Vectors specify the number of size-eight orbits in each labeled fold. After these counts, class totals, singletons and doubletons have been fixed, the counts for size four are forced.]

#sub[Counting without choosing favorable boards]
Each fold takes at most four negative size-eight orbits, with 36 allocated in total. The coefficient of $z^36$ in $(1+z+dots+z^4)^10$ gives 715 vectors. For the 68 positive size-eight orbits, the upper bounds are seven in five folds and eight in the other five, or seven in four folds and eight in six. The same coefficient calculation gives 11,440 or 24,306 choices.

#note[#comma(orbitfolds.all.matrices) matrices.][Each specifies the counts of orbits by fold, class and size. Many actual assignments realize each matrix.]

#tail[#tablelink("orbit_folds",[Capacity counts and optimized errors]) · These local folds deliberately change the class quotas. No alternative assignment was submitted as an official evaluation.]

#start("15","Whole-orbit results","One ranking reverses under every design")
#lead[For each capacity matrix we assign actual orbits uniformly within each class and size. We then optimize that conditional mean error over the matrices.]
#tab(("Key","Uniform boards, %","Uniform histories, %"),
 models.map(k=>{
   let d=if k=="occupancy"{6}else{4}
   (names.at(k),spread(k,"boards",d:d),spread(k,"histories",d:d))
 }),font:10.55pt,pad:4.5pt,highlight:(2,4))
#tab(("Key","Uniform orbits, %","Random moves, %"),
 models.map(k=>(names.at(k),spread(k,"orbits",d:4),spread(k,"uniform_moves",d:4))),
 font:10.55pt,pad:4.5pt,highlight:(2,4))
#fine[Endpoints are rounded separately. A single displayed figure can also reflect rounding. They describe minima and maxima of conditional means over capacity matrices. Different entries may attain extrema at different matrices. A realized assignment can lie outside its conditional-mean range.]

#sub[X zones versus full orbit]
Under uniform boards, the largest X-zone mean is below the full-orbit error. Under uniform histories, the smallest X-zone mean exceeds it. Since all query orbits are absent from training, the full-orbit rule always predicts the positive majority. This is a reversal relative to that fixed comparator.

#sub[The two perfect records separate]
Mean board error for the X orbit remains below 9.47% throughout. Full orbit gives 34.66%. Occupancy stays below 1.671% despite complete separation, showing why an information control belongs alongside a split audit.

#tail[The gap between the orbit keys also persists under the other three laws. No inference treats the ten folds as independent trials.]

#start("16","Verification of ranges","From one vote to an exact extremum")
#lead[Uniform assignment means a separate random permutation of the distinct orbits within each label and size. No rule chooses which boards enter a fold.]
#sub[Probability at one fold]
Index the types by $j=(y,s)$, a class and an orbit size. Type $j$ has $n_j$ orbits and $b_j$ seats in this fold. For a query orbit $A$, let $k_j$ be the number with the same key, including $A$. Put $d_j=1$ for the type of $A$ and zero elsewhere.

The joint probability that $A$ enters the fold and the fold takes exactly $h_j$ orbits with its key of each type is
$ product_j (binom(k_j-d_j,h_j-d_j) binom(n_j-k_j,b_j-h_j)) / binom(n_j,b_j). $
Impossible choices contribute zero. For label $y$ the training count is the sum of $s(k_j-h_j)$ over its types. Compute the resulting vote. Multiply its error indicator by the total evaluation weight of $A$, and sum over counts, queries and folds. This calculation needs no independence between test folds.

#sub[Optimization at a fixed quota placement]
Write $ell_i (a,b)$ for the expected error mass at fold $i$ with $a$ negative and $b$ positive orbits of size eight. Other type counts follow from the quotas. Begin at $V_0 (0,0)=0$ and keep only reachable totals. For each fold use
$ V_i (u,v) = min_(a,b) { V_(i-1) (u-a,v-b)+ell_i (a,b) }. $
At the end read $V_10 (36,68)$. Replace the minimum by a maximum for the upper endpoint. Each path corresponds exactly to a feasible allocation of counts. Taking both placements from page 14 covers the full set.

#sub[An independent sum]
If a key occurs in $k$ orbits of a type and exactly $h>0$ of them enter the test fold, each orbit participates in $binom(k-1,h-1)$ selected subsets. Multiplying that count by the sum of their evaluation weights gives the total selected mass before choosing the other keys. Accumulating it by vote checks the query-based calculation.

#tail[#source("whole_folds.py",[Query calculation]) · #source("whole_check.py",[Held-out mass calculation]) · #ref("checks/verify.py",[Offline report check]) \
The second method sums selected weights over all subsets without singling out a query. All comparisons use rational probabilities with integer scaling before optimization.]

#start("17","Practical use","Which result should guide an evaluation?")
#lead[Choose the sampling unit and the intended transfer before choosing a validation score. The audit gives three concrete checks for this benchmark.]

#tab(("Question","Evidence to retain"),(
 ("Can a transformed board reappear?","Record full-orbit exposure, support counts, key definitions and the policy for unseen keys."),
 ("Must all test geometry be new?","Hold whole orbits together. Report the change to fold margins and explain how orbits were allocated."),
 ("Does terminal timing reveal the label?","Include an occupancy-only control. State whether boards, histories or another law receive equal weight.")
),widths:(1.15fr,1.85fr),lefts:(0,1),font:10.65pt,pad:4pt)

#sub[What if the fallback changes?]
As a local sensitivity check, predict negative at every unsupported key. The two orbit rules then miss both singleton positives on the public folds. After removal, full orbit misses 626 positives. X orbit misses only the 62 positives among 138 unsupported cases. This alternative retains all supported votes. The size of the gap depends strongly on the fallback.

#sub[Offline verification]
From the #fixed[fixed source revision] run #cmd("python3 -IB checks/verify.py") with Python 3.10 or newer. The verifier reconstructs legal positions, checks the two counterexamples and all ternary keys, compares aggregate risks and recomputes the constrained means using integer counts. It requires no downloaded records, modeling libraries or accounts.

#sub[Row-level reproduction]
Follow the #source("README.md",[board replay guide]) to fetch the public inputs into a new private directory. The scripts verify the input digests in #source("sources.json",[the source index]). The full replay checks the split, the exact control distributions and a separate enumeration of all move orders. The SDK extension also compares each probability and the row order after XML reconstruction.

#fine[The pinned workflow uses OpenML #sdk.versions.openml and scikit-learn #sdk.versions.at("scikit-learn"). With NumPy and internet access, #cmd("python3 -IB official/public_runs.py") checks the five public descriptions, predictions and evaluator records. Leave source rows and individual predictions outside the release.]

#tail[Aggregate agreement alone cannot verify the identity or order of the test records. The public-file and row-level checks address those separate questions. Changes in the underlying source or client version warrant a new comparison.]

#start("18","Sources and limits","How this study relates to earlier work")
#sub[The benchmark and its symmetries]
#uci[D. Aha, 1991] supplied the Tic-Tac-Toe Endgame data through UCI. His #cite("10.1016/B978-1-55860-200-7.50027-1",[instance-based study]) gives historical context for constructed features. We use the #task[OpenML 49] folds and compare the evidence retained in prediction records.

#cite("10.1103/PRXQuantum.4.010328",[Meyer et al., 2023]) study square-equivariant classification with three outcomes including unfinished boards. #site("https://arxiv.org/pdf/2606.20316v2#page=2",[Baumann, Linnhoff-Popien and Stein, 2026, §II]) hold out 348 boards as whole orbits in a 5,478-position problem. Symmetry-aware splitting has a direct precedent. Here we use binary endpoints, matched removals and conditional means over constrained assignments.

#sub[Counting, reconstruction and evaluation]
#site("https://ayong.web.illinois.edu/ImportanceGames.arxivJan29.pdf",[A. Yong and D. Yong, 2019, pp. 1–2]) report game-tree totals and draw frequency among histories. We assign masses to individual boards and change the evaluation law without changing the predictions. #cite("10.18154/RWTH-2017-07674",[J. Simon, 2017, chapter 1]) gives context for reconstruction from color patterns. Our certificate concerns two specific shape families.

#site("https://arxiv.org/abs/2207.07048",[Kapoor and Narayanan]) discuss dependence and leakage. Related reports by this author treat #cite("10.5281/zenodo.25685494",[overlapping sensor windows]) and #cite("10.5281/zenodo.25702523",[fixed margins]). Here the groups are disjoint orbits. The finite conclusions depend on the declared keys, terminal rule and fallback. They give no evidence about human play, other games or the behavior of arbitrary classifiers.

#sub[What this comparison adds]
The same observed probabilities and the same fallback flags conceal different responses to a training-set deletion. We bound that ambiguity for an explicitly restricted class of keys. A second calculation varies actual fold structure under the nearest feasible quotas. Both results use a finite benchmark with known labels and one simple family of decision rules.

The data exhaust this terminal population. No independent replications are inferred from related boards, folds or alternative weighting laws. Exactness refers to the finite calculations under their assumptions. It makes no claim of priority or statistical certainty in a new population.

#tail[© 2026 Ran Baixin · #site("https://creativecommons.org/licenses/by/4.0/",[CC BY 4.0]) for the original report and summaries · Apache-2.0 for original code. Aha’s UCI dataset is CC BY 4.0. No raw records are redistributed. OpenAI Codex (GPT-6) assisted research, derivation, coding, checks and writing under the author’s direction. #fixed[Fixed source] · #deposit.]

