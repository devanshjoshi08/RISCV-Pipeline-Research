"""Render the partner report and the standalone decision brief."""
from layout import *
import json
links=json.loads((HOME/'sources.json').read_text())
def first(p):
 p.start(1,'When fewer misses cost more cycles','Branch prediction and speculation in out-of-order RISC-V processors.')
 p.metric([('3,346','fewer direction errors','GSM, P12 vs raw on RSD'),('+1.30%','more cycles on GSM','With native load learning'),('-5.86%','fewer cycles on GSM','With one wait bit blocked')])
 p.h('What we learned')
 p.para('In the GSM decoder, P12 predicted branches better but triggered repeated load waits. Controlling one memory predictor entry reversed the ranking. On sort, a training write survived even after the processor discarded the instructions that caused it.')
 p.call('Recommendation for discussion','Discuss whether these waits persist in modern memory predictors. This is the clearest causal lead. Keep the history encoding closed and treat the ranking reversals as diagnostic evidence.')
 p.h('Why a journal submission would be premature')
 p.bullets([('Generalization','All 68 SoomRV programs and 18 trace regions have been seen. The RSD examples do not establish a gain on another core.'),
 ('Practical benefit','A history variant saved 0.047% in cycles on six longer programs and lost 0.053% on 45 earlier programs. The hardware study cannot guarantee the clock margin it needs.'),
 ('Realizable answers','Perfect answers ranked by delay saved 0.602% at equal counts. A live weighted selector lost to simpler scoring. The two tests used different timing controls.'),
 ('Novelty','Prior work covers memory training time, costly branches and discarded work. We have yet to isolate a new, practical mechanism.')])
 p.call('Pause boundary','All jobs finished. Byte reuse missed both pooled thresholds. The three-program census shows repeat instructions. The one-program monitor check leaves usable values unverified. Research and manuscript work are on hold for partner review.',True,10.6)
 p.note('Review packet  /  Read pp. 3-7 for evidence, pp. 11-13 for decisions and p. 15 for verification. In the extracted kit, open Evidence/index.html if your PDF reader blocks local links.')
 p.finish('E2 GSM','E5 History','E7 Cost','E12 Bytes','E13 Operands')
brief=Page('Research-Brief','Architecture research | Decision brief',1)
first(brief)
brief.save()
p=Page('Research-Handoff','Branch prediction and speculative execution | Research handoff',17)
first(p)
p.start(2,'Which findings matter most?','This ranking weighs what changed our understanding, what might still be original and what could affect a real processor. The ratings are judgments.')
p.tag('A dependency is a reason to wait')
p.flow([('Branch guess','Which path next?'),('Issue order','Which runs first?'),('Load decision','Wait for a store?'),('Training','Record a hazard')],(3,))
y=p.y-13
p.rule(M+A-60,y,M+A-60,y+12,teal,1.1)
p.rule(M+202,y+12,M+A-60,y+12,teal,1.1)
p.rule(M+202,y+12,M+202,y,teal,1.1)
for dx in [-3,3]:p.rule(M+202+dx,y+4,M+202,y,teal,1.1)
p.y+=7
p.note('Feedback loop in RSD. A prediction changes which operations meet. A learned wait changes the order of future operations, even when the program eventually commits the same instructions.')
p.para('A control dependency means the right path depends on a branch. A memory dependency means a load may need a value from an older store. An out-of-order core guesses about both to keep moving. A wrong guess can trigger recovery. Training state can outlive that recovery.')
p.table(['Rank and finding','Science','Novelty*','Practice','Evidence'],[
['1   Learned waits reverse rankings','High','Medium','High','RTL intervention'],
['2   Baselines can misattribute wins','High','Low','High','Independent checks'],
['3   Value of a correct answer varies','High','Low','Medium','Perfect answers'],
['4   Exact history has a narrow payoff','Medium','Medium','Low','Proof and RTL'],
['5   Discarded work can recur','Medium','Low','Open','Passive RTL']], [201,67,65,69,132],size=10.1,high=[1])
p.note('* Potential for a distinct extension. No priority claim has been established. The baseline finding ranks highly because it invalidated an apparent improvement in our own comparison.')
p.h('How to read a number')
p.bullets([('Verified here','A recorded event, proof under stated assumptions or comparison checked in the named configuration. RTL means a hardware design simulated in software.'),
('Diagnostic','Changing a table bit or giving perfect answers tests causation or sensitivity. A local timing estimate counts potential lead before downstream effects.'),
('Open','An untested explanation or proposed design. Cycle change is (candidate / reference - 1) x 100%. Negative favors the candidate. Totals and geometric means are labeled separately.')])
p.note('Independent review put the simulator audit first for certainty and arithmetic reuse first for visible supply. This ranking favors a causal effect on cycles. It discounts arithmetic recurrence until an earlier consumer is observed.')
p.finish('E1 Sort','E2 GSM','E6 Scheduler','E8 Feedback','E13 Operands')
p.start(2,'One learned bit can reverse the winner','A good branch guess can bring a store and load together at just the wrong time. If one encounter makes later loads wait, the cost can exceed the saved recoveries.')
p.tag('01   /   Controlled intervention     •     RSD, GSM decoder')
p.para('Both 4,096-bit predictors retire 1,146,004 instructions. P12 encodes repetition. Branch 0x2034 supplies 3,111 of its 3,346 saved errors. Load 0x2038 maps to entry 14 via address bits 11 to 2. Only P12 sets it naturally in compact TAGE.')
p.table(['Treatment in both arms','Raw cycles','P12 cycles','Change','Errors, raw / P12'],[
['Native learner','877,686','889,103','+1.301%','4,145 / 799'],
['Block entry 14','877,686','826,217','-5.864%','4,145 / 832'],
['Set 14 at 536,517 retired','938,123','888,831','-5.254%','4,164 / 798'],
['Block unused entry 15','877,686','889,103','+1.301%','4,145 / 799'],
['Rotating clear','884,745','830,281','-6.156%','4,147 / 852']], [160,89,85,78,122],right=(1,2,3,4),high=[2,3],pad=5)
p.para('Forcing the bit instead of suppressing it costs raw 60,437 cycles and P12 62,614. The unused-entry control leaves the outcome unchanged. Equal retirement counts align program progress, although the internal schedules still differ.')
p.h('The same diagnostic changes two loop controls')
p.para('With a three-way loop predictor, raw alone sets the bit. Blocking it shrinks the P12 advantage from 7.387% to 0.268%. With four ways, P12 alone sets it. Blocking converts a 3.794% loss to a 0.294% gain. A predictor comparison can exaggerate either side.')
p.h('A separate trace shows how training can survive')
p.para('On sort, six history bits incurred 68,696 backend branch recoveries versus 71,575 with ten, yet took 96,106 more cycles over 5,246,265 instructions. Matching when bit 455 was set changed that gap to -43,966 cycles early or -36,827 late. These are recovery events, a broader count than direction errors.')
p.flow([('Branch 0x1718','Taken guess fails'),('Store and load','Same word'),('Recovery','Both discarded'),('Entry 455','Write survives')],(3,))
p.call('Boundary of the evidence','On GSM the store retires and the load replays after a real conflict. On sort the branch discards both. A wrong-path filter misses the GSM case. Both examples use a one-bit learner that remembers until reset.',True,10.7)
p.finish('E1 Sort and replay','E2 GSM and controls','E3 Negative transfer')
p.start(2,'Check who receives the feedback','Two simulator checks changed what we could claim about predictor performance.')
p.tag('02   /   Audit of a pinned CBP 2025 build')
p.h('A resource calendar lost occupied slots')
p.para('Imagine a booking calendar that expands by copying its rows in place. If the date associated with each row changes, two operations can reserve the same slot. The original timing model issued as many as 32 demand memory operations in one tick on eight lanes.')
p.flow([('Width of one','Book tick 300'),('Grow array','Book tick 601'),('Try 300 again','Old returns 300'),('Reindex by time','Fixed returns 301')],(2,))
p.para('An independent absolute-time map found 142,218 discrepancies in 800,006 regression checks before repair and zero afterward. These are checks on constructed cases. Their fraction has no workload meaning. The repair changed the sign of one category on page 5.')
p.h('An execution callback consumed the wrong record')
p.para('Prediction records enter in fetch order. Two branches A and B can execute in reverse order. In that case a first-in, first-out queue (FIFO) gives B the features saved for A. Use a unique dynamic identifier at execution or pair records in retirement order.')
p.table(['Stage','First','Second','Which record trains B?'],[
['Fetch / save','A','B','B is second in the queue'],
['Execute / FIFO','B','A','A, the oldest record'],
['Execute / keyed','B','A','B, found by identifier'],
['Retire / FIFO','A','B','B, after A retires']], [143,82,81,228],high=[3,4],pad=5)
p.para('On a_int, 268,503 of 293,144 PIP callbacks consumed another identity. An independent check found different physical rows in 160,606 of 172,095 training attempts. Three invalid shift sites also made the result compiler-sensitive. Explicit alternatives yielded 10,626 or 10,676 misses versus 10,651 archived.')
p.call('The fair comparison removes the apparent result','Keyed PIP saved 28,327 and 20,450 cycles versus the local release runs. With idioms off in both correctly paired controls, retirement versus keyed execution costs 3,956 cycles in the 12 windows and saves 3,586 in the other six. This is specific to our local build. It says nothing about official competition results.',size=10.8)
p.finish('E6 Calendar','E8 Identity audit','E9 Cost of records')
p.start(2,'Correct answers have unequal value','Fixing a branch that was going to resolve soon may save little. Fixing a branch waiting on a long load may prevent much more wasted work.')
p.tag('03   /   What perfect information buys     •     corrected scheduler')
p.para('On 12 trace windows, the experiment gave each policy 316,161 perfect answers with the same counts per block. One prioritized past reference errors by frequency, the other by duration. The ranking and quota construction use hindsight. A perfect answer may agree with the original guess.')
p.table(['Hindsight ranking','Perfect answers','Final misses','Total cycles'],[
['By miss count','316,161','58,694','7,644,957'],
['By delay','316,161','59,285','7,598,957'],
['Delay minus count','0','+591','-46,000']], [173,120,109,132],right=(1,2,3),high=[3],pad=5)
p.para('Duration ranking used 0.602% fewer cycles despite more errors. Four of six categories met the planned improvement criterion. Excluding web still saved 0.628%. Compression reversed after the calendar fix. The aggregate advantage on the original calendar was 0.614%.')
p.h('What happened with real predictions')
p.para('A statistical corrector (SC) changes a base prediction when other evidence disagrees. A live selector learned where the corrector helped. Weighting those wins by elapsed time was worse than simply counting net wins.')
p.table(['Live rule, original calendar','SC permitted','Misses','Total cycles'],[
['Unrestricted TAGE-SC-L','2,926,519','74,257','7,993,646'],
['Plain net wins','228,380','78,565','8,088,770'],
['Delay-weighted net wins','278,274','78,771','8,100,028']], [207,118,87,122],right=(1,2,3),high=[1],pad=5)
p.note('Permission counts differ and the live study used the original calendar. It cannot estimate what fraction of the corrected perfect-answer gain a practical design would recover.')
p.call('Why this matters','The weighted rule used 49,894 extra permissions and cost 11,258 cycles (+0.139%) versus plain wins and 1.331% versus full use. It needs a timely, useful alternative.',True)
p.para('Across three TAGE-based models, shared misses account for 88.3% and 83.0% of the 64 KiB reference’s wrong-path ticks from late errors (32+ ticks to resolve). This overlap alone cannot identify the cause.',10.8)
p.finish('E7 Oracle and live policies','E8 Predictor families','E6 Timing')

p.start(2,'What the history proof actually buys','A repeating pattern can be stored more compactly than an arbitrary sequence. Distinguishing two histories still leaves a predictor to learn which action to take.')
p.tag('04   /   Separate the representation from the hardware')
p.para('A 30-bit word recovers the latest 29 updater inputs. With zero-padded reset and compatible periods, keeping 22 literal bits or recovering raw state outside matching classes gives a maximum common cap of 29 + 2^(29 - 22) = 157 for repeating suffixes. These are structured runs. The result cannot store 157 arbitrary bits or guarantee the last 29 retired branch outcomes.')
p.para('On 26 RSD programs the early method reduced geometric mean cycles 1.022% against compact TAGE and 0.771% against GEHL. In a frozen 11-program transfer, P12 lost 10 cycle comparisons against raw. A rewired encoder gained 0.311% against the original baseline. Rewiring raw alone gained 0.367%.')
p.h('A different idea on a second core')
p.flow([('Adjacent windows','4, 8 or 16 bits each'),('Equality test','Compare the bits'),('Flag Q','XOR into row, tag'),('Tagged bank','Choose a vote')])
p.para('SoomRV’s Q changes how short banks are indexed. Each arm uses the same 96-entry exit-only loop predictor and 24,804 of 24,832 logical bits before common state. At fixed address, the extra flag can preserve the native key distinctions. Distinct tags can still compete for one row.')
p.table(['Q vs raw + loop','First 45','Next 9','Next 8','Long 6'],[['Geometric mean cycles','+0.05272%','-0.1311%','-0.0420%','-0.04735%']], [163,93,91,88,99],right=(1,2,3,4))
p.para('The six split three faster and three slower. SMAZ and quadsort account for 417 of 421 net mistakes saved. In the body-only comparison with a one-bit history extension, removing quadsort leaves an advantage of 0.000085%.')
p.call('Timing can erase the whole gain','Elapsed time equals cycles times clock period. On the six, a cycle ratio of 0.9995265 tolerates only 1 / 0.9995265 - 1, or 0.04737% extra period. Routed logic varied far more across pin plans. Page 14 gives the circuit scope and area.',True)
p.note('A constructed adaptive counterexample can lose repeatedly even with a better static partition. Longer banks can mask this example. This limits the inference from the proof to accuracy. Keep the theorem and counterexample, and close the performance route.')
p.finish('E4 Theory','E5 Transfer and layout','E10 Retention')
p.start(2,'How much discarded work comes back?','After a wrong turn, both paths may reach the same code. Reusing an instruction word and reusing its computed value require different evidence.',24)
p.tag('05   /   Instruction bytes     •     completed screen, 68 SoomRV programs')
y=p.y
pairs=[('Retiring direction errors',251258),('Any of first eight words',136800),('Exact target and word',77964),('Consecutive target pair',62784),('Fits eight-slot pair rules',13208),('No competing redirects',13041),('At least two ticks early',10474)]
for k,(label,n) in enumerate(pairs):
 yy=y+21*k
 p.txt(M,yy,label,10.3,'b' if k in (0,6) else 'r',ink)
 p.box(M+173,yy,278,10,fog,2)
 p.box(M+173,yy,278*n/251258,10,teal if k==6 else '#5E8FA1',2)
 p.txt(W-M,yy,f'{n:,}',10.5,'b',navy,'right')
p.y+=21*len(pairs)+2
p.note('Counts are nested. The pair must come from a single fetch in one 16-byte block. The model charges search and delivery, skips stalled advances and caps credit at three ticks per redirect.')
p.para('The 68 fresh passive logs matched the original runs. The optimistic credit was 27,017 / 31,108,619 observed cycles (0.08685%). Without Fannkuch it fell to 0.06945%. Seven programs met the individual floor across three groups. The pooled gates were 0.25% and 0.10%. Stop this design.')
p.h('A separate check counted completed arithmetic')
p.para('For each killed integer operation with writeback strictly before the redirect, the audit looked for the same program counter and instruction bits in the next 32 commits. Multiple killed operations may claim the same later instruction.')
p.table(['Program','Completed','Match in 16','Match in 32','Distinct first, 32'],[
['SMAZ','221,995','126,694','166,095','129,331'],['quadsort','85,833','39,241','48,286','45,755'],['tinyregex','11,353','553','1,879','1,851']], [111,95,96,100,132],right=(1,2,3,4),pad=6)
p.call('Unfinished at the pause','A later iteration may read different values. Neither valid inputs nor an earlier consumer has been established. The revised EDN monitor matched 250,564 retirements, 198 direction redirects and 2,198 younger entries. That is one observer check. The broader operand test never ran.',True,10.8)
p.finish('E12 Fetch screen','E13 Census and EDN','E11 Related tests')
p.start(3,'Why the promising ideas fell short','The first column gives the reason to try each idea. The measurements in the middle explain why we stopped. A failed design leaves the broader problem open.')
p.table(['Hypothesis and motivation','Adverse result','What to retain'],[
['Filter squashed memory training to avoid old waits.','Across program layouts, 3 wins, 56 ties and 1 loss. Every difference came from sglib-combined.','Keep the causal trace. Require effects beyond a single binary layout and learner.'],
['Reduce decode flushes to recover front-end time.','One ten-bit gshare mode cut flushes 41.25% yet took 0.181% more cycles.','Do not price each flush at a fixed number of cycles.'],
['Encode period age so loops become easier.','P12 lost 10 of 11 transfer cases. Equal bits and dedicated loop controls reduced the apparent advantage.','Benchmark simple remaps, extra raw bits and loop exits before new state.'],
['Keep displaced votes because entries die young.','24,721 of 48,156 replacements preceded a regular winning vote. All 15 retention variants increased errors.','An evicted counter can preserve the wrong sign or overrule a better vote.'],
['Prioritize costly corrections or late branches.','Live delay weighting cost 11,258 cycles versus plain wins. No common elapsed-time deadline passed.','Test an early supply of better answers before optimizing a score.'],
['Recompute a short integer chain while the branch waits.','No expensive CBP miss passed the ready-chain screen by tick +4. Only 632 SoomRV misses met its distinct repeat-and-lead test.','Inputs and timing bind. The two models define eligibility differently.'],
['Predict loads or missing bits to unlock the chain.','Last-line plus stride saved 1.08% and 2.16% of local delay. The partial-value test found 225 unique hits and zero direct late misses.','Require a timely dependent instruction. A correct value alone is insufficient.'],
['Add ports or preserve more training records.','The collision penalty was 0.116% and 0.107% of baseline errors. Unlimited records saved 0.102% and 0.005% of cycles versus 1 KiB.','Treat the two denominators separately. Count bandwidth and opportunity cost.'],
['Reuse nearby decoded bytes after a redirect.','The eight-slot timing screen missed both pooled floors despite 62,784 exact target pairs.','Close this byte path. Value reuse needs a separate test.']], [139,222,173],size=10.2,pad=6)
p.note('Metrics refer to the original study in each row. Earlier RSD results, SoomRV retirement observations and CBP timing proxies cannot be combined into a single benefit. The packet includes adverse cohorts and original controls.')
p.finish('E3 Early filters','E9 Records','E10 Retention','E11 Screens','E12 Bytes')
p.start(3,'Why the original design did not transfer','The earlier RISC-V work changed two things at once. It used newer branch history to look up a prediction and it remembered which counter to train. The second change mattered more.')
p.tag('Earlier project   /   custom pipeline and CVA6   /   archived comparisons')
p.para('A global history register (GHR) records recent branch directions. Speculative GHR forwarding (SGF) inserts guesses immediately. A separate checkpoint saves the original index into the pattern history table (PHT). Without that index, a later update can train a different counter.')
p.table(['Custom pipeline, 10 workloads','6 stages','7 stages','8 stages'],[
['Both changes together, A to D','+1.757%','+1.682%','+1.533%'],
['History only with saved index, B to D','+0.127%','+0.231%','+0.198%'],
['Workloads slower with B to D','3 of 10','3 of 10','4 of 10']], [249,95,95,95],right=(1,2,3),high=[2])
p.note('This table uses geometric mean speedup, so positive helps. The 120 archived Icarus runs cover all four combinations. Icarus and Verilator agree on 24 matched configurations. These checks cannot establish whole-ISA correctness.')
p.h('An apparent lookup win disappears with independent training')
p.para('On the earlier in-order CVA6 configuration, histories differed on 30.592% of 3,856,230 conditional branches. The 64-entry table trained by the speculative arm favored its own history on 75.831% of lookup disagreements. Giving each arm its own table on that stream cut the speculative win share to 48.578%.')
p.table(['CVA6 standalone runs','Direction misses','10-workload speed ratio'],[
['Resolved history','546,031','1.00000 reference'],
['Speculative history','567,724','0.99873 versus resolved']], [204,128,202],right=(1,2),pad=6)
p.para('A shadow lookup answers which prediction a particular trained table would give. An independently trained comparison also measures how the table changes. This is the same distinction that makes the later memory and predictor feedback controls essential.')
p.call('An architectural signature can miss a state error','In both arms of a directed CVA6 test, a branch updated resolution-time history. An older load then faulted and killed the branch before it retired. Architectural signatures matched. Precise retirement history would need retirement-time training or rollback. This configuration cannot certify that stronger guarantee.',True,10.8)
p.note('Source scope  /  E15 preserves earlier project aggregates and a fault log extract, separate from the out-of-order archive. The original FPGA frequency argument is outside the current scope.')
p.finish('E15 Earlier cores','E1 RSD contrast','E8 Feedback identity')
p.start(4,'What still needs an explanation?','Each observation has at least two plausible explanations. The proposed distinctions below are discussion prompts. No follow-up experiments are running.')
def anomaly(n,k,obs,test):
 p.h(n+'   '+k)
 p.para(obs,11.2,6)
 p.para(test,10.8,13,'r',teal,w=A-14,x=M+14)
anomaly('01','Which earlier decisions created the GSM conflict?','Store 0x1ba8 and load 0x2038 touched the same two bytes. Load minus store execution was 0 and -3 cycles in two conflicts versus +22 and +4 without one. The store retired. The immediate cause is clear, but the branch sequence that produced this issue order remains unknown.','In nine other selected pairs, only jsmn and picohttp changed rank. Injection moved picohttp ahead while suppression widened its deficit. Separate issue order from downstream feedback.')
anomaly('02','Why can one training update change a program?','On rectpack a tagged row changed occupant two cycles after lookup. Training arrived 22 cycles after lookup. Suppressing the first stale provider write in each arm changed the literal-minus-raw result from -1,226 to +2,185 cycles. The case was selected after seeing its sensitivity.','Separate legitimate adaptation from an update reaching a replacement. Compare a generation check with equally frequent random suppression. Count both wins and regressions.')
anomaly('03','Why do different predictors miss the same branches?','Replacing the third TAGE-containing model with a smaller pure perceptron lowered shared late charge to 82.4% and 73.3%. Joint shuffling within PC, outcome and phase groups predicts 48.0% and 37.3%. The alternative failed the category-breadth requirement.','A missing input, correlated training and recurring data phases are all possible. The shuffling control is descriptive. It does not supply the missing direction.')
anomaly('04','Does a repeated instruction still have useful inputs?','SMAZ provides 166,095 matches but only 129,331 distinct first destinations. Loop recurrence, repeated recoveries and true reconvergence can produce the same PC. Even an equal result might arrive after normal one-cycle execution.','Separate equal source versions, equal values, first distinct use and lead over the existing bypass. Time of writeback alone cannot establish time saved.')
p.call('One connection worth debating','A wait bit, a provider update and a recovered value all depend on which earlier event still matters. The failure modes differ. Ask whether the source survived, whether the destination is still the intended one and whether a current consumer can benefit.',size=10.7)
p.finish('E2 GSM','E8 Shared misses','E10 Delayed writes','E13 Recurrence')

p.start(5,'Two options with measurable leverage','These are ranked by causal evidence, likely usefulness and cost of a decisive test. Neither has a demonstrated deployable gain. All tests below are proposals.')
def option(num,title,rank,rows):
 p.h(num+'   '+title)
 p.tag(rank,teal,6)
 for k,v in rows:
    p.txt(M,p.y,k,10.2,'b',muted,limit=100)
    p.para(v,10.95,7,'r',ink,A-106,M+106,13.95)
 p.y+=3
option('1','When should a load keep waiting?','Memory dependence prediction   /   novelty medium   /   difficulty high',[
('Problem','One conflict can force many later loads to wait. The hard case is a real but rare hazard avoided by another schedule.'),
('Precedent','Store Sets already ages associations. PHAST compares conflict-time and commit-time training [1-2]. A generic squash filter or periodic clear would add little.'),
('Headroom','GSM suppression saves 62,886 cycles for native P12 alone. Of 90 pairs, 18 had known different final wait sets and 14 were censored. Two of nine other single-bit cases changed rank. Recoverable cycles on a stronger learner remain unknown.'),
('Candidate','Keep a short-lived hint for a first conflict. Extend it only when a surviving store and repeated harmful early issue justify the wait. Retain all ordering checks, forwarding and replay.'),
('Falsifier','Compare against aged Store Sets, PHAST-style context and commit-only training with equal bits and ports. Label waits by true hazard, blocked consumer and survival. Reject if realistic aging removes the effect or extra replays consume the gain.')])
p.rule(M,p.y,W-M,p.y);p.y+=9
option('2','Can a late answer still arrive in time?','Branch resolution and load scheduling   /   novelty medium   /   difficulty high',[
('Problem','Some errors survive multiple predictors because the deciding value arrives late. Another history lookup may have no new information.'),
('Precedent','Penalty-aware prediction and TEA already prioritize expensive errors and precompute branches [3-5]. Elapsed time alone failed locally [6].'),
('Headroom','Perfect line knowledge at fetch reduced the modeled delay of expensive errors by 26.39% and 19.17%. Last-line plus stride achieved 1.08% and 2.16%. This is local delay, with no measured conversion into total cycles.'),
('Candidate','Use a ready address or a returning producer to trigger a selective second decision only while enough recovery time remains. Account for the displaced load, ports and wrong requests.'),
('Falsifier','Measure first causal availability and arrival slack before designing a predictor. Compare with unrestricted TAGE-SC-L, keyed PIP and simple load priority. Stop if the useful occurrences cluster in a single program or arrive after ordinary execution.')])
p.finish('E2 Interventions','E3 Filters','E7 Delay','E11 Load forecasts')
p.start(5,'Two options with harder proof burdens','A case for recovery or predictor storage needs more than recurrence or a repaired baseline.')
option('3','Can a discarded result advance a consumer?','Recovery and register renaming   /   novelty low to medium   /   difficulty very high',[
('Problem','A redirect can discard an already-computed value that the correct path will recompute. A matching instruction can still read different inputs.'),
('Precedent','Instruction recycling, register integration and selective recovery already reuse work [9-11]. Two recent squash-reuse papers need full-text comparison before a novelty claim [12-13].'),
('Headroom','The strict 32-commit counts are 129,331, 45,755 and 1,851 distinct first destinations on the three programs. These are recurrence counts for this rule. The number advancing execution could be zero.'),
('Candidate','Consider only non-faulting integer operations. Match producer generations or validated inputs. Reuse within a short interval, with normal re-execution as fallback. Exclude loads, stores and unresolved exceptions.'),
('Falsifier','The frozen screen keeps eight results and charges two delivery ticks. Require a direct consumer to start earlier after normal bypass. Compare against an equally sized general result cache and faster re-execution.')])
p.call('Existing gate if the team elects to resume','Require at least 0.5 useful consumers per 1,000 instructions overall, six programs across two groups and 0.25 per 1,000 after removing the largest contributor. Passing would only justify an implementation study.',size=10.5)
option('4','Can delayed training stay with its owner?','Predictor updates and storage   /   novelty low   /   difficulty medium',[
('Problem','Even a correctly paired callback can update a row that has been replaced. Identity of the dynamic branch and identity of the table occupant are distinct.'),
('Precedent','PIP and TAGE-SC use rich metadata [7-8]. Correct pairing is essential. Earlier release competes well with ordered compression.'),
('Headroom','Unlimited records save 0.102% and 0.005% versus 1 KiB. In a separate SoomRV test, current-tag guards had zero median cycle effect in all six comparisons. Any generation benefit is unknown.'),
('Candidate','Compare a small generation field against a tag recheck and a policy that trains the new occupant. Charge wraparound, extra reads, recovery and lost useful updates.'),
('Falsifier','Replay the full population with matched random suppression and correct pairing. Stop if effects vanish after removing rectpack or if added metadata costs more than the error reduction.')])
p.finish('E8 Pairing','E9 Storage','E10 Replacements','E13 Frozen test')
p.start(6,'Questions for the two researchers','Use these prompts to choose what would change your minds before committing to another build. Each partner can answer independently, then compare.')
p.tag('Decision worksheet   /   Suggested discussion length 30 minutes')
def prompt(n,k,body):
 y=p.y
 p.box(M,y,29,29,'#DDF0ED',4)
 p.txt(M+14.5,y+8,n,11.5,'b',teal,'center')
 p.txt(M+43,y,k,12.1,'b',navy,limit=A-44)
 p.y+=21
 p.para(body,11,6,'r',ink,A-43,M+43)
 p.rule(M+43,p.y+10,W-M,p.y+10)
 p.y+=23
prompt('1','Would a characterization result satisfy the goal?','A reproducible warning about predictor comparisons could be valuable. Would you pursue it without a faster design, or hold the original IEEE Transactions on Computers objective of a new, validated performance mechanism?')
prompt('2','Which assumption would you try hardest to disprove?','One partner could defend the memory result. The other could argue that ordinary aging or a better dependence predictor removes it. What independent processor and realistic baseline would settle the dispute?')
prompt('3','What would count as a useful improvement?','Choose a minimum elapsed-time gain, tolerable worst-case slowdown and cost limits before selecting a design. How much room should be left for clock uncertainty, storage ports, verification and energy?')
prompt('4','What applications should represent the intended user?','Embedded RV32 kernels, graph processing, compilers and server software stress different paths. Which inputs can be legally shared and kept genuinely unseen, including common libraries and duplicate traces?')
prompt('5','Which result would make you stop?','For memory learning, consider no surviving delay with aging. For late corrections, consider no useful lead. For result reuse, consider no earlier consumer. Agree on a negative result you would accept before tuning.')
p.call('Before any future submission','Reconcile author contributions, preprint versions, source provenance, citation accuracy and any AI assistance. The TRETS letter raises a writing and authorship concern without specifying a violation. The old FPGA timing story cannot support this out-of-order claim.',True,10.7)
p.finish('E1 Original study','E4 Proof limits','E14 Workload overlap')
p.start(7,'What the infrastructure can support','Keep three measurement environments distinct. They answer different questions about the same general problem.')
p.table(['Environment','What is available','Principal limitation'],[
['RSD   /   3ac575a','Out-of-order RV32 RTL, Verilator, gshare, TAGE, GEHL, loop controls and controllable memory training. Sort, Embench and transfer applications.','The persistent one-bit learner magnifies timing effects. Some predictors use software models connected to RTL.'],
['SoomRV   /   e680967','Out-of-order RV32 RTL with a native tagged predictor, loop support, retirement and passive rename, execution and redirect probes.','The 45 + 9 + 8 + 6 programs are exposed. Immutable images simplify recovery tests.'],
['CBP 2025   /   6074966','Trace timing model. Twelve plus six regions, each 400k warm-up and 2M measured instructions. Integer, FP, compression, media, infrastructure and web.','Correct path and perfect indirect prediction. Related regions can share code. No executed wrong-path evidence.']], [126,226,182],size=10.3,pad=7)
p.para('The original RSD replay matched 60 simulations and 696 call windows. Rebuilds use RISC-V GCC, Verilator and Unicorn. SoomRV checks PC, instruction and integer result. Its loop baseline has 50,937,474 retirements, 9,367,841 conditionals and 251,258 direction errors.',10.9)
p.h('Matched logical bits do not establish matched circuits')
p.table(['Post-route logic slice','Area, square microns','Setup vs raw','Clock conclusion'],[
['Raw history','4,474.65 to 4,479.97','Reference','Slow view fails'],
['Q, row and tag','4,462.95 to 4,466.41','-1.13% to +6.36%','Slow view fails'],
['Literal encoding','4,836.94 to 4,842.53','+29.73% to +33.32%','Slow view fails']], [132,142,133,127],size=10.1,pad=5)
p.para('Yosys mapping, SAT checks, OpenROAD routing and OpenRCX extraction cover twelve 483-flop slices on Nangate45 across three pin plans. At 1.8 ns all slow views failed setup and hold. Typical and fast views passed under the chosen constraints. SRAM, full loop logic and the complete core clock path are outside this study.',10.9)
p.call('What to reuse','Use RTL for discarded work and traces for screening. CBP compares 64 KiB TAGE-SC-L with a larger build and PIP (about 190 and 192 KiB of reported components). Future comparisons must charge update records, checkpoints, ports and timing at equal total cost.',size=10.8)
p.finish('E1 RSD','E5 Layout','E8 Baselines','E12 SoomRV','E14 Inputs')
p.start(7,'How to verify the handoff','The share kit is a compact review copy. The frozen worktree contains the deeper checks, historical failures and build recipes. Neither requires the research goal to be resumed for offline verification.',24)
p.tag('A    /    Partner copy')
p.para('Extract the ZIP. Open Evidence/index.html to browse the entries cited at the foot of each page. Some PDF viewers block local links. The same evidence IDs appear in the index. Run the following command from the extracted folder with Python 3 and assertions enabled.')
def code(lines):
 p.box(M,p.y,A,15*len(lines)+19,navy,4)
 for i,t in enumerate(lines):p.txt(M+12,p.y+10+15*i,t,10.1,'Courier',paper,limit=A-24)
 p.y+=15*len(lines)+31
code(['python3 -B verify.py'])
p.para('The script checks file hashes, recomputes selected comparisons and reconstructs the perfect-answer and byte-reuse summaries from logs. Source notes retain their original repository paths. Links inside those notes may require the full checkout.',10.9)
p.tag('B    /    Repository checks at the evidence freeze')
p.para('In a checkout containing commit 887f41b0eeac141b1262558f9eb568b5538a4f53, use a clean export. Keep the original working files untouched. Use bash, Python 3 and a C++17 toolchain. The final commands verify archived outputs offline.',10.9)
code(['d=$(mktemp -d)','git archive 887f41b research/rsd | tar -x -C "$d"','cd "$d/research/rsd"','bash chains/check.sh && bash rejoin/check.sh','python3 -B tc/admission/memory/trigger/verify_trigger.py','python3 -B tc/admission/memory/single/check.py'])
p.para('The chain checks cover 1,523 TC, 209 horizon and 256 chain files by digest. The recovery manifest covers 30 files. The three recovery checks reconstruct the 68-program summary, verify the three-program census and check the EDN event stream. The complete EDN trace and three ROMs were also checked locally before the freeze.',10.7)
p.call('Reproduction limits','For deeper checks see tc/check.sh and horizon/check.sh. Fresh builds require the pinned external processors, tools, application sources and permitted trace inputs. The kit excludes raw traces and build products. Do not depend on temporary directories or assume a local commit is on a public remote.',True,10.7)
p.note('Earlier dashboards are dated snapshots. The pause in this packet supersedes their next-step instructions. All reported cohorts are exposed. Fresh evaluation must separate application families before tuning.')
p.finish('E1 Reproduction','E5 Hardware','E6 Timing','E13 Checks','E14 Provenance')

def read(n,key,title,author,detail):
 y=p.y
 p.box(M,y,31,24,navy if n<9 else teal,4)
 p.txt(M+15.5,y+7,f'{n:02d}',10.2,'b',paper,'center')
 x=M+44
 p.link(x,y,title,links[key],11.45,'b',teal,A-44)
 p.txt(x,y+18,author,9.4,'b',muted,limit=A-44)
 p.y+=34
 p.para(detail,10.8,12,'r',ink,A-44,x,14)
p.start(8,'Read first for the design decision','Titles link to the papers. Start with the first two together. Then compare the cost of a miss with the much harder question of how to avoid it in time.')
read(1,'phast','Effective Context-Sensitive Memory Dependence Prediction','Kim and Ros    /    HPCA 2024    /    section IV.A.1','PHAST evaluates training at conflict detection versus commit. Ask which design would already prevent the sort effect and why it might still learn the real GSM conflict. This is the closest challenge to the top choice.')
read(2,'sets','Memory Dependence Prediction using Store Sets','Chrysos and Emer    /    ISCA 1998','The authors learn groups of stores that a load may need to wait for and consider aging and confidence. This supplies a stronger baseline than a wait flag that persists until reset.')
read(3,'interaction','Interaction Cost and Shotgun Profiling','Fields, Bodik, Hill and Newburn    /    section 2','The cost of a stall depends on what overlaps it. Use this distinction when translating local timing credit, exposed load delay or recovery events into a claim about total cycles.')
read(4,'cost','A Penalty-Sensitive Branch Predictor','Hu, Koppelman and Peng    /    JWAC 2011','The predictor reserves capacity for branches expected to be expensive. This narrows the novelty of any policy that simply gives slow resolutions more weight.')
read(5,'tea','Timely, Efficient, and Accurate Branch Precomputation','Deshmukh et al.    /    MICRO 2024','TEA uses precomputation for earlier correction. Compare when the answer becomes available, what must execute to produce it and how often the ordinary path already wins.')
read(6,'timing','The Non-Predictability of Mispredicted Branches using Timing Information','Constantinou, Perais and Sazeides    /    2026 preprint','A post-allocation timing study finds individual opportunities but no general gain against its unbounded TAGE-SC reference. Read it as a challenge to a timing-only correction scheme.')
p.call('Joint reading exercise','For each idea, write one sentence naming what the strongest prior design already does and one observable event it still cannot handle. If the distinction depends on our weak baseline, set the idea aside.',size=10.7)
p.finish('E2 Memory prior work','E7 Cost controls','E11 Timing')
p.start(8,'Read next for baselines and recovery','Items 7-11 give comparison designs. Items 12-13 are recent leads whose bibliographic identities were checked. Their full texts remain to be reviewed.',24)
read(7,'pip','PIP: An Ensemble of Programming-Idiom Predictors','Mose et al.    /    CBP 2025    /    sections 4.3-4.4','Read the division of responsibility between predictors alongside the archived callback audit. The local identity mismatch concerns the pinned reproduction.')
read(8,'seznec','TAGE-SC for CBP2025','Seznec    /    CBP 2025','Use the storage accounting to challenge claims of equal capacity. The published design differs from the distributed large TAGE-SC-L configuration used in our runs.')
read(9,'recycle','Instruction Recycling on a Multiple-Path Processor','Wallace, Tullsen and Calder    /    HPCA 1999','Recycles decoded work and examines bypassing execution on a multipath processor. Separate saved front-end work from saved computation on a single stream.')
read(10,'integration','Squash Reuse via a Simplified Implementation of Register Integration','Roth and Sohi    /    Journal of Instruction Level Parallelism','Retains physical register results, revalidates them through rename and checks correctness. A direct precedent for value reuse. Compare match rules, lifetime and re-execution cost.')
read(11,'select','Enabling Branch-Mispredict Level Parallelism by Selectively Flushing Instructions','Eyerman et al.    /    MICRO 2021','Preserves selected work across recovery. Compare what never needs to be discarded with what must be searched for and reinstated after a flush.')
read(12,'micro','Multi-Stream Squash Reuse for Control-Independent Processors','Kang and Carlson    /    MICRO 2025    /    metadata only','Check how the design handles multiple streams, nested recovery and lifetime. Treat overlap with the eight-entry idea as unresolved until the full design is read.')
read(13,'isca','Augmenting the Branch Predictor with a Squashed-Branch Reuse Buffer','Singh, Li and Rotenberg    /    ISCA 2026    /    metadata only','Check what is saved for branch reuse and how the design validates it. Do not extrapolate a branch-outcome result to arithmetic values.')
read(14,'wrong','Correct Wrong Path','Godala et al.    /    IEEE Computer Architecture Letters','Explains why trace-driven simulations can omit consequential instruction and data activity on the wrong path. Use this to assess the evidence required of a recovery design.')
p.finish('E8 Baseline sources','E13 Recovery','E14 Trace scope')
p.save()
