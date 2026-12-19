from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement as X
from docx.oxml.ns import qn
from docx.enum.text import WD_TAB_ALIGNMENT,WD_TAB_LEADER
from pathlib import Path
from io import BytesIO
import re
d=Document('.report-work/source.docx')
refs=[d.paragraphs[i].text.split('\t',1)[-1] for i in [310,312,316,317,318,319,320,326,327,328]]
shots=[d.part.rels['rId'+str(i)].target_part.blob for i in (21,22)]
body=d._element.body
for el in list(body)[list(body).index(d.tables[0]._tbl)+1:-1]:body.remove(el)
for rid,r in list(d.part.rels.items()):
 if 'image' in r.reltype:d.part.drop_rel(rid)
title='Keystroke-Based AI Behavioral Analysis System for Confidence Estimation'
p=d.paragraphs[0]
for r in p.runs:r.text=''
p.runs[0].text=title
p.runs[0].bold=True;p.runs[0].font.size=Pt(20)
d.core_properties.title=title
d.core_properties.author='Muhammad Awais and Moeed Tasneem Butt'
d.core_properties.subject='FYP-I Mid Report • BS Computer Science'
def el(tag,**attrs):
 a=X('w:'+tag)
 for k,v in attrs.items():a.set(qn('w:'+k),str(v))
 return a
def field(p,code):
 p.add_run()._r.append(el('fldChar',fldCharType='begin'))
 x=el('instrText');x.text=code;p.add_run()._r.append(x)
 p.add_run()._r.append(el('fldChar',fldCharType='separate'));p.add_run('1')
 p.add_run()._r.append(el('fldChar',fldCharType='end'))
foot=d.sections[0].footer
for para in foot.paragraphs:para.clear()
p=foot.paragraphs[0];p.alignment=2
p.add_run('FYP-I    •    Confidence estimation                 ');field(p,'PAGE');p.add_run(' of ');field(p,'NUMPAGES')
def fmt(p,size=12,b=False,align=3,after=7,spacing=1.19):
 f=p.paragraph_format;f.space_before=Pt(0);f.space_after=Pt(after);f.line_spacing=spacing;f.first_line_indent=Pt(0);f.left_indent=Pt(0);f.right_indent=Pt(0);p.alignment=align
 for r in p.runs:
  r.bold=b;r.font.size=Pt(size);r.font.name='Times New Roman';r.font.color.rgb=RGBColor.from_string('141C26')
 return p
def para(t,**kw):return fmt(d.add_paragraph(t),**kw)
def h(t): 
 p=para(t,size=14,b=True,align=0,after=5);p.paragraph_format.space_before=Pt(6);p.paragraph_format.keep_with_next=True
 if re.match(r"^\d+\.\d+",t):entries.append((t,mark(p)))
def heading(t,new=True):
 p=para(t,size=18,b=True,align=0,after=14);p.paragraph_format.page_break_before=new;return p
entries=[];caps=[]
def mark(p):
 i=len(entries)+len(caps)+1000
 name='ReportItem'+str(i)
 p._p.insert(1,el('bookmarkStart',id=i,name=name));p._p.append(el('bookmarkEnd',id=i));return name
def page(t):
 p=heading(t);entries.append((t,mark(p)))
 p._p.get_or_add_pPr().append(el('outlineLvl',val=1 if re.match(r'\d\.',t) else 0))
def cap(t):
 p=para(t,size=11,b=True,align=1,after=6);caps.append((t,mark(p)))
def table(t,rows,widths,sz=10.5):
 if t:cap(t)
 rows=[r.split('|') for r in rows.split('\n')]
 tb=d.add_table(rows=0,cols=len(widths));tb.autofit=False;tb.alignment=1
 for col,w in zip(tb.columns,widths):col.width=Inches(w)
 borders=el('tblBorders')
 for side in ['top','bottom','insideH']:borders.append(el(side,val='single',sz=5,color='A7B9C8'))
 tb._tbl.tblPr.append(borders)
 for i,row in enumerate(rows):
  rr=tb.add_row();pr=rr._tr.get_or_add_trPr();pr.append(el('cantSplit'))
  if not i:pr.append(el('tblHeader'))
  assert len(row)==len(widths),row
  for j,(cell,v,w) in enumerate(zip(rr.cells,row,widths)):
   cell.width=Inches(w)
   cell._tc.get_or_add_tcPr().append(el('shd',fill='DCE7F0' if not i else ('F3F6F9' if i%2 else 'FFFFFF')))
   pp=cell.paragraphs[0];pp.add_run(v);fmt(pp,sz,not i,0 if j==0 or w>1.7 else 1,4,1.06);pp.paragraph_format.space_before=Pt(4)
 para('',size=3,after=2)
def fig(blob,t,w):
 p=d.add_paragraph();p.add_run().add_picture(BytesIO(blob),width=Inches(w));fmt(p,align=1,after=2,spacing=1)
 cap(t)
page('Certificate of originality')
para('Project title',b=True,align=0);para(title)
para('Department of Computer Science, COMSATS University Islamabad, Lahore Campus')
h('Declaration by the group leader')
para('I, Muhammad Awais, registration number CUI/FA23-BCS-103/LHR, submit this mid report on behalf of the project group. I declare that we have acknowledged the sources used in the report and have distinguished our implementation and experimental findings from prior work.')
para('Similarity index for this version  __________ %                 Date  ______________')
para('Verification report reference  __________________________________________')
para('Group leader’s signature  _____________________________________________')
h('Supervisor verification')
para('Dr Muhammad Hasanain Ch.')
para('Designation  ___________________________        Date  ___________________')
para('Signature  _________________________________________________________')
h('Head of Department')
para('Name  ____________________________________________________________')
para('Signature  _____________________________        Date  ___________________')
page('Abstract')
para('Can the timing and editing patterns of a typed answer help estimate how confident its author felt? This project investigates that question by predicting a self-reported confidence category from eleven measurements of typing activity. The measurements describe response latency, writing duration, typing rhythm, pauses and corrections. The classifier receives no answer text or participant identifier.')
para('The study uses 8,256 responses from 103 participants. Ratings of 1–2, 3–5 and 6–7 define Low, Medium and High confidence. We reserved 21 participants for testing and used four-fold grouped cross-validation on the remaining 82 to select between a random forest and a support vector machine. Each participant contributed responses to only one side of the holdout split.')
para('The selected random forest classified 624 of 1,664 held-out responses correctly. Its accuracy was 37.50% and its macro F1 was 0.3603. Always predicting High would classify 597 responses correctly. The forest gained 27 correct classifications overall, but missed most Low and Medium responses. These results support further investigation of typing behaviour and provide limited evidence for estimating an individual’s confidence.')
para('The Flutter application supports assessment authoring, timed edit collection and export. A separate Python module scores exported records. Live prediction in the app and evaluation on newly collected mobile responses remain future work.')
para('Keywords    Keystroke dynamics, confidence estimation, grouped validation, Flutter, behavioural features.',size=11,align=0)
h('Acknowledgement')
para('We thank Dr Muhammad Hasanain Ch. for supervising the project, the Department of Computer Science at COMSATS University Islamabad, Lahore Campus, for its support, and the participants who contributed typing records and confidence ratings.')
toc=heading('Table of contents')
lists=heading('List of tables and figures')
page('Chapter 1    Introduction')
h('1.1   Overview')
para('Two students can submit the same answer after very different writing processes. One may begin immediately and revise the answer several times. The other may spend most of the available time thinking before typing a single uninterrupted sentence. A final answer alone conceals those differences. This project examines whether the timing of the writing process helps explain a student’s own confidence rating.')
para('A pause can reflect uncertainty, careful thought, unfamiliar wording or an interruption. A deletion may correct a spelling error without changing the author’s belief in the answer. These competing explanations make the distinction between observable behaviour and self-reported confidence central to the study.')
h('1.2   Problem statement')
para('Given the timing and editing measurements from one response, the system must estimate which of three confidence categories its author selected. The intended user may have contributed no training data. An evaluation that places the same person’s responses in both training and testing could reward recognition of personal typing habits. We therefore use the participant as the unit of separation.')
h('1.3   Research questions')
para('1. How accurately can eleven typing measurements distinguish Low, Medium and High confidence for participants outside the training set?')
para('2. Which classifier has the higher mean macro F1 across participant-grouped validation folds, and how does that choice perform on the held-out participants?')
para('3. Which categories account for the most errors, and what restrictions should those errors place on use of the prototype?')
page('1.4   Objectives and scope')
para('The project combines a mobile assessment application with an offline classification experiment. The common interface is an ordered set of eleven numeric inputs. The application can collect these inputs without asking a model to interpret the words in an answer.')
table('Table 1.1. Objectives and evidence of completion','''Objective|Current evidence
Capture a structured response|The Flutter assessment screen records edits, preserves drafts and rejects empty submissions.
Describe typing consistently|The extraction service computes eleven measures in the order expected by the Python pipeline.
Manage tests and questions|Administrators can create, publish and archive tests and validate imported question banks.
Evaluate generalisation|The pipeline separates participants, fits preprocessing within each fold and scores both classifiers on the holdout.
Support offline inference|The saved estimator accepts an exported feature record and returns a category and class probabilities.''',[2.06,4.12])
h('1.5   Assumptions and constraints')
para('We treat the seven-point ratings in the source CSV as the participants’ reports of confidence. The labels do not measure factual correctness. A participant can be confident and wrong. Grouping the ratings also discards differences within each range, particularly the distinction between ratings 3 and 5.')
para('The source contains repeated responses from individuals. The analysis retains every row and groups by participant. It does not establish whether the results transfer to a new question bank, a different language or a different keyboard.')
h('1.6   Development approach')
para('The team developed the assessment flow, feature extraction and model training in separate iterations. A shared input order lets the team test mobile calculations independently of classifier performance. End-to-end deployment requires a further check on actual mobile responses with matched ratings.')
page('Chapter 2    Requirements analysis')
h('2.1   Related work')
para('Keystroke dynamics research studies how people type, including the timing between consecutive events [1]. In biometric applications, stable differences between individuals are useful. Here they complicate evaluation because a model might learn the typical confidence level of a known participant.')
para('Epp, Lippold and Mandryk investigated how keystroke dynamics relate to emotional states [2]. Their work motivates examining interaction patterns, but the target in this study is narrower. Each row has one rating for a specific response. An evaluation of another psychological construct cannot establish the accuracy of this classifier.')
table('Table 2.1. Prior work and its relevance to the design','''Topic|Design implication|Boundary
Typing patterns [1]|Measure timing and corrections across a response.|Identity recognition has a different objective.
Affective computing [2]|Test whether observed behaviour relates to reported experience.|The meaning of each label depends on the study.
Participant separation [3]|Keep people in a single split and validation fold.|Repeated trials still share individual characteristics.
Multiclass evaluation [8, 9]|Report macro F1 and class recall with overall accuracy.|A single average can hide weak categories.''',[1.54,2.34,2.3])
h('2.2   Research gap')
para('For this application the practical question is whether a short set of measurements provides useful information for an unfamiliar participant. The evaluation follows the intended use case by holding out entire people [3]. A majority-class comparison tests whether the additional complexity improves on the simplest decision rule.')
page('2.3   Functional requirements')
para('Participants take a published assessment. Administrators maintain the test catalogue. The researcher works with exported features and model files outside the mobile interface. These responsibilities determine what each part of the system needs to support.')
table('Table 2.2. Functional requirements and implementation','''ID|Required behaviour|Implementation
FR1|Register, authenticate and display consent information.|Authentication screens and user profile
FR2|Show published tests and load the selected questions.|Dashboard and test bank service
FR3|Navigate questions, retain drafts and reject empty responses.|Assessment provider and answer input
FR4|Record edit intervals and compute eleven measurements.|Capture and extraction services
FR5|Save session, feature and answer records separately.|Firestore storage service
FR6|Export behavioural records as CSV or JSON.|Dashboard export controls
FR7|Create, edit, preview, publish and archive assessments.|Administrator screens
FR8|Validate CSV, XLSX and JSON question imports.|Question import service
FR9|Fit competing classifiers and save evaluation evidence.|Python training and evaluation modules
FR10|Score a feature dictionary without exposing the submitted text to the estimator.|Behavioural predictor''',[.63,3.23,2.32])
h('Boundary of the current implementation')
para('The participant completes the assessment without entering a confidence rating in the current submission flow. The supervised experiment obtains its labels from the supplied CSV. A mobile export can support inference, but it does not by itself provide ground truth for retraining.')
page('2.4   Quality requirements and traceability')
table('Table 2.3. Quality requirements and verification criteria','''Quality|Acceptance criterion|Evidence or remaining check
Data separation|A participant appears on only one side of the split.|The processed files contain 82 and 21 distinct participants with no overlap.
Consistency|The input names and order agree across mobile and Python code.|The contract test compares the CSV, Flutter constants and saved model.
Input integrity|Reject missing required inputs and invalid measurements.|Validation checks ranges, finite values and the single-edit exception.
Privacy|Keep answer text outside the estimator.|The answer record and feature record use separate collections.
Reproducibility|Identify the source file, split, model and library release.|Metadata records the CSV digest, seed, counts, settings and training version.
Usability|Support draft navigation and clear submission feedback.|Widget tests cover the flow. A participant usability study remains open.''',[1.25,2.24,2.69])
h('2.5   Requirements traceability')
table('Table 2.4. Requirements mapped to verification activities','''Requirement|Component|Verification activity
FR1–FR3|Authentication and assessment screens|Check form validation, published-test visibility and draft navigation.
FR4–FR6|Capture, extraction and storage|Replay timed edits, compare the numeric record and inspect export fields.
FR7–FR8|Test management and import|Check duplicate IDs, invalid input and publication state.
FR9–FR10|Python training and inference|Verify participant isolation, schema order and the saved holdout score.''',[1.12,2.16,2.9])
page('2.6   Use cases')
table('Table 2.5. Main use cases and exceptions','''Stage|Participant assessment|Question import|Model evaluation
Actor|Signed-in participant|Administrator|Researcher
Precondition|Published test with active questions|Target test and question file|Source CSV and compatible Python environment
Main flow|Read instructions, start, draft answers and submit.|Choose the file, check validation messages and save accepted questions.|Validate inputs, split participants, tune models and evaluate on held-out rows.
Exception|An empty answer blocks submission.|Missing fields or duplicate IDs require correction.|Invalid labels or missing required inputs interrupt processing.
Outcome|The app records the session, answer and numeric features.|The administrator can review the bank before publication.|The pipeline saves a model, metrics and diagnostic plots.''',[1.16,1.66,1.64,1.72],10)
h('Participant workflow')
para('When a participant returns to an earlier question, the provider restores the current draft and its capture state. A text change contributes to the record for that question. After submission, the app associates the answer with the session and question. The participant can export the behavioural records from the dashboard.')
h('Administrator workflow')
para('An administrator can prepare a draft test before making it visible. The import service checks identifiers, question text and categorical fields. Validation before publication reduces the risk of assigning a participant a malformed prompt or associating two different prompts with one identifier.')
page('Chapter 3    System design and methodology')
h('3.1   Architecture and data flow')
para('The Flutter application handles interaction and uses Firebase for authentication and storage [4, 5]. The Python package handles training and offline prediction. The two workflows share a feature definition, while each has its own source of records.')
def flow(t,rows):
 for i,(left,right) in enumerate(rows):
  tb=d.add_table(rows=1,cols=2);tb.autofit=False;tb.alignment=1
  for j,(w,txt) in enumerate([(1.62,left),(4.38,right)]):
   tb.columns[j].width=Inches(w);c=tb.cell(0,j);c.width=Inches(w);c._tc.get_or_add_tcPr().append(el('shd',fill='CCDDEA' if not j else 'EEF3F7'))
   pp=c.paragraphs[0];pp.add_run(txt);fmt(pp,11,not j,0,6,1.05);pp.paragraph_format.space_before=Pt(6)
  para('↓' if i<len(rows)-1 else '',size=11,align=1,after=1,spacing=1)
 cap(t)
flow('Figure 3.1. Path from an assessment to offline prediction',[
('Flutter interface','Select a published test, read the prompt and type an answer.'),
('Edit capture','Track the time of each change, insertions and deletions.'),
('Feature extraction','Summarise the response using eleven numeric measures.'),
('Cloud Firestore','Store the session, behavioural record and submitted text separately.'),
('Dashboard export','Write feature records with session metadata to CSV or JSON.'),
('Python inference','Select the eleven model inputs and apply the saved classifier.')])
h('Two distinct sources of data')
para('For training, the pipeline reads the supplied labelled CSV directly. For prediction, a researcher can pass a record from a JSON export to BehavioralPredictor. No deployed web service or automatic transfer from the app to the model is required for this workflow.')
page('3.2   Storage and access control')
para('Firebase Authentication identifies the current account. The app uses session and participant identifiers to associate events across questions. A behavioural export omits the answer text, but session identifiers can link records. The project therefore treats these records as pseudonymous.')
table('Table 3.1. Cloud Firestore collections and roles','''Collection|Stored information|Role in the workflow
users|Profile, role and consent state|Identify the signed-in user and control access.
tests|Test definition, status and version|Publish a controlled set of assessments.
questions|Prompt, category, difficulty and active status|Supply the items for a test.
assessment_sessions|Session and owner references, test and progress|Group submissions into an attempt.
behavioral_records|Feature values and session, question and test references|Support CSV and JSON export.
question_responses|Submitted answer and related identifiers|Retain the response separately from the feature vector.''',[1.84,2.06,2.28],10)
h('Access boundaries')
para('The Firestore rules restrict test and question changes to administrators. Signed-in participants can read published tests and active questions. User profile rules constrain changes to the role field. Session and behavioural records use an owner reference to associate stored records with an account.')
h('Handling exports')
para('The export contains the anonymous session ID, participant ID, test ID and version, question and text IDs, the eleven feature values and a UTC timestamp. The Python predictor selects only the named model fields. Researchers should control access to exported files because the account rules no longer govern a file after export.')
page('3.3   Dataset and confidence labels')
para('The file confidence_typing_features_8256.csv contains 8,256 original observations from 103 participants and 48 question identifiers. Its 14 columns comprise two identifiers, eleven numeric predictors and one self-reported rating. The analysis retains all responses, including observations with the same participant and question identifiers.')
table('Table 3.2. Distribution of original confidence ratings','''Rating|1|2|3|4|5|6|7
Responses|1,163|945|870|769|1,005|868|2,636''',[1.21]+[.71]*7)
para('The classifier uses three categories. Ratings 1 and 2 map to Low, ratings 3 through 5 to Medium, and ratings 6 and 7 to High. The numeric identifiers 0, 1 and 2 encode these categories. They are distinct from the original seven-point responses.')
table('Table 3.3. Class composition and participant split','''Partition|People|Low|Medium|High|Total
Training|82|1,572|2,113|2,907|6,592
Holdout|21|536|531|597|1,664
All records|103|2,108|2,644|3,504|8,256''',[1.34,.85,.92,1.13,.94,1])
h('Class balance')
para('High accounts for 42.44% of all observations and 35.88% of the holdout. The difference is a consequence of splitting by person. Participants can use the rating scale differently. A split that fixes the exact class percentages at row level could place responses from one person in both sets.')
h('Quality checks')
para('The loader checks for missing participant and question identifiers and validates raw ratings before grouping them. The source includes one single-edit response with undefined speed and interkey statistics. Retaining that response requires explicit handling of missing intervals.')
page('3.4   Feature definitions')
para('Flutter counts a text-changing update as one edit event. The first and last edits determine the typing duration. All intervals use milliseconds. The order below is the order used for inference.')
table('Table 3.4. The eleven model inputs in the mobile application','''Field|Definition
response_start_ms|Elapsed time from prompt display to the first edit.
trial_completion_ms|Elapsed time from prompt display to submission.
typing_duration_ms|Time between the first and last edit.
keypress_count|Number of updates that insert or delete text.
keypresses_per_minute|Number of intervals multiplied by 60,000 and divided by typing duration in milliseconds.
mean_interkey_ms|Arithmetic mean of successive edit intervals.
std_interkey_ms|Population standard deviation of the edit intervals.
backspace_count|Number of deletion-only updates.
backspace_rate|Deletion-only events divided by all edit events.
pause_count|Number of intervals lasting at least 1,000 ms.
mean_pause_ms|Mean duration of qualifying pauses, or zero if there are none.''',[2.22,3.96],10.5)
h('Worked example')
para('In the feature extraction test, seven edits span 4,800 ms. The six intervals give a rate of 6 × 60,000 ÷ 4,800 = 75 edits per minute. One deletion gives a backspace rate of 1 ÷ 7 = 0.142857. Two pauses have a mean duration of 2,000 ms.')
para('A single edit creates no interval. Its speed, mean interkey time and standard deviation can therefore be missing. The pipeline imputes those values from training data. Zero pauses, by contrast, is an observed count.')
page('3.5   Participant-independent evaluation')
para('The split reserves approximately one fifth of participants for final testing. GroupShuffleSplit uses participant_id and random seed 42. No training participant appears in the holdout. The 6,592 training responses then enter the four-fold model selection procedure.')
flow('Figure 3.2. Model selection and final evaluation',[
('Source file','Validate 8,256 rows and map the seven rating values to three classes.'),
('Group split','Set aside 1,664 responses from 21 participants. Use 82 participants for development.'),
('Four folds','StratifiedGroupKFold assigns each training participant to a validation fold.'),
('Fit each fold','Learn median imputation and robust scaling on the fitting subset, then train each candidate.'),
('Select and refit','Rank configurations by mean validation macro F1 and refit on all 6,592 training rows.'),
('Holdout','Score both fitted candidates on the same 1,664 responses. Save the validation winner.')])
h('Preventing information leakage')
para('The pipeline fits the imputer and scaler inside each training fold. Validation responses therefore cannot contribute their medians or scales to the fitted transformation. The identifiers guide grouping and record management but are absent from the predictor matrix. Every training row serves as a validation example once.')
page('3.6   Classifiers and parameter selection')
para('A random forest averages predictions from decision trees trained with random variation [6]. It can model interactions between measurements, such as a long pause accompanied by frequent corrections. The support vector machine uses a radial basis function kernel to fit a nonlinear boundary [7]. Scaling matters because its kernel depends on distances between samples.')
table('Table 3.5. Parameter search and saved-run settings','''Classifier|Parameter|Values tested|Selected
Random forest|Trees|120 fixed|120
Random forest|Minimum samples per leaf|1 or 5|5
Random forest|Class weighting|None or balanced|Balanced
SVM|Kernel|Radial basis function|RBF
SVM|Regularisation C|1 or 5|1
SVM|Class weighting|None or balanced|Balanced''',[1.48,1.75,1.72,1.23])
h('3.7   Evaluation measures')
para('Accuracy divides correct predictions by all predictions. For each class, precision asks how often a prediction of that class was correct. Recall asks how many actual examples of that class were found. F1 is the harmonic mean of precision and recall [8].')
para('Macro F1 gives Low, Medium and High equal weight by averaging their three F1 scores. The search uses this measure to reduce the influence of the largest class on selection. Balanced accuracy is the arithmetic mean of class recalls [9]. Weighted F1 instead weights each class by its number of true examples.')
para('The comparison uses a simple reference rule. High is the largest class in the training set. Predicting High for every held-out response produces 597 correct answers out of 1,664, or 35.88% accuracy.')
page('3.8   Experimental results')
para('The random forest had the higher mean cross-validation macro F1. The same ordering held on the reserved participants. Table 3.6 reports the stored values for both models from the same evaluation run.')
table('Table 3.6. Performance on the 21 held-out participants','''Measure|Random forest|RBF SVM
Validation macro F1|0.3504|0.2892
Holdout accuracy|37.50%|35.28%
Macro precision|0.3664|0.3603
Macro recall|0.3678|0.3354
Macro F1|0.3603|0.2725
Weighted F1|0.3649|0.2808
Balanced accuracy|0.3678|0.3354''',[2.9,1.69,1.59])
h('Reading the comparison')
para('The forest classified 624 responses correctly. The SVM classified 587 correctly. The gap of 37 responses corresponds to 2.22 percentage points. Relative to the rule that always predicts High, the forest gained 27 correct responses and the SVM lost ten.')
para('The SVM recalled about 79% of High responses, but only 10% of Low and 12% of Medium responses. A participant reporting Medium confidence would therefore rarely receive the correct category from this model. Its macro F1 exposes a weakness that the accuracy difference alone understates.')
h('Strength of evidence')
para('The difference between the forest and the majority rule is 1.62 percentage points on one holdout. The 1,664 observations come from only 21 people. The experiment does not establish that the gain will persist in a new participant group.')
page('3.9   Error analysis and discussion')
table('Table 3.7. Random forest confusion matrix, actual classes in rows','''Actual class|Predicted Low|Predicted Medium|Predicted High|Total
Low|141|193|202|536
Medium|123|150|258|531
High|109|155|333|597
Total|373|498|793|1,664''',[1.21,1.18,1.51,1.33,.95])
para('The diagonal contains 141 + 150 + 333 = 624 correct classifications. The forest predicted High 793 times, although only 597 responses belonged to that class. Of the 793 High predictions, 460 were actually Low or Medium.')
table('Table 3.8. Class-level performance of the selected forest','''Class|Precision|Recall|F1|Responses
Low|0.38|0.26|0.31|536
Medium|0.30|0.28|0.29|531
High|0.42|0.56|0.48|597''',[1.28,1.28,1.17,1.06,1.39])
h('Implications for a participant')
para('For a participant who reports Low confidence, the model assigned High in 202 of 536 cases. That is more frequent than the 141 correct Low predictions. A system that offered help only after a Low prediction would miss 395 of those 536 responses.')
para('The largest error cell consists of 258 Medium responses labelled High. A useful next experiment would compare errors by participant and question while keeping the test protocol fixed. Such an analysis could reveal whether the same small group of participants accounts for a disproportionate share of errors.')
para('The prototype should remain a research tool. A predicted category cannot determine whether a student understands a topic or needs an intervention.')
page('Chapter 4    Implementation')
h('4.1   Work breakdown and team roles')
para('The work divides into assessment design, data capture, feature extraction, supervised learning and validation. The interface between the app and the classifier is a feature record. This lets each part be checked independently before testing a complete submission.')
table('Table 4.1. Team responsibilities for FYP-I','''Team member|Responsibilities
Muhammad Awais FA23-BCS-103|Group coordination, Flutter interface, assessment flow, keystroke capture and feature extraction.
Moeed Tasneem Butt FA23-BCS-087|Dataset preparation, preprocessing, random forest and SVM experiments, evaluation and administration tools.
Both members|Requirements, architecture, integration checks, discussion of results and documentation.''',[1.89,4.29])
h('4.2   Tools and technologies')
table('Table 4.2. Software components and their purpose','''Component|Role
Flutter and Dart|Participant and administrator interfaces, event capture and export
Firebase Authentication|Account registration and sign-in
Cloud Firestore|Test definitions, sessions, responses and behavioural records
Python, pandas and NumPy|Data loading, checks and numeric transformations
Scikit-learn and joblib|Grouped validation, fitted pipelines and model persistence [10]
Matplotlib and Jupyter|Diagnostic figures and reproducible analysis notebooks
pytest and Flutter tests|Data, feature, inference and interaction checks''',[2.14,4.04])
page('4.3   Mobile implementation')
h('From text changes to measurements')
para('KeystrokeCaptureService compares successive text editing values. The extraction service counts changes that insert or delete text. A replacement that removes some characters and inserts others counts as one edit, while a deletion-only change increments the backspace count. Selection changes without a text change do not add an edit.')
para('A phone keyboard can deliver a whole word as a single update through autocorrection or pasting. The stored count therefore describes application events. Its relationship to physical key presses depends on the input method.')
h('Submission and storage')
para('AssessmentProvider manages the active question, draft text and capture state. On submission it records the final answer length and asks FeatureExtractionService for the numeric record. The storage service writes the feature record and the question response separately. The answer can therefore remain available for assessment review without becoming a model feature.')
h('Administrator operations')
para('The administrator can create a test, attach a question bank and preview the result. Publication makes a test available to participants. The test identifier and version allow a recorded response to be associated with the corresponding assessment configuration.')
h('Current integration boundary')
para('A researcher exports the stored records and invokes the Python predictor separately. The participant dashboard displays assessment and session information. The current workflow provides no live model judgement to the participant. Before adding such feedback, the team needs evidence that the predictions are reliable for the intended population.')
page('4.4   Prototype screens')
fig(shots[0],'Figure 4.1. Sign-in, registration, test selection and instructions',6.13)
para('The participant selects a published assessment and reads its instructions before beginning. The examples illustrate the navigation flow. The names and counters shown in the prototype screens are separate from the experimental sample.')
fig(shots[1],'Figure 4.2. Participant response and administrator controls',4.86)
page('4.5   Python implementation and inference')
para('The Python package separates the source data, model configuration, training, evaluation and inference. A single feature list determines the column order for both training and inference. This prevents differences in the order of JSON keys from changing a prediction.')
table('Table 4.3. Organisation of the Python package','''Location in FYP_PART1|Responsibility
config.py|Defines the source path, input order, rating map, split and seed.
src/data|Loads the CSV, checks required values and summarises features by class.
src/preprocessing|Writes participant splits and builds the median imputer and robust scaler.
src/models|Defines candidate classifiers, grouped search and permutation importance.
src/evaluation|Computes metrics and prepares comparison and diagnostic plots.
main.py|Runs the experiment and saves the selected pipeline and metadata.
src/inference/predict.py|Validates a record and returns the predicted confidence category.
tests/test_pipeline.py|Checks split integrity, feature order, model provenance and scoring.''',[2.11,4.07])
h('Prediction output')
para('BehavioralPredictor returns confidence_class_id and confidence_category, together with class probabilities when the estimator supplies them. The compatibility field confidence_rating also carries the predicted class ID, ranging from 0 to 2. A consumer must distinguish it from the original CSV rating, which ranges from 1 to 7.')
para('An estimate of High is a class decision. Its associated probability describes the model output for that class. It does not measure the participant’s level of certainty as a percentage.')
page('4.6   Testing and validation')
para('The repository contains four Python tests and fourteen Flutter tests. Table 4.4 groups them by responsibility. The counts describe test coverage in the source tree. A run under a different library release requires separate verification.')
table('Table 4.4. Automated checks in the project','''Test area|Cases|What the checks establish
Dataset and folds|1|Source rows match the splits, participants stay separate and each training row enters validation once.
Inference|1|A normal record and a single-edit record can be scored. Missing required features raise an error.
Schema and provenance|1|The CSV header, mobile feature list, model input order and source hash agree.
Holdout reproduction|1|Recomputed macro F1 agrees with saved metadata.
Question import and administration|7|Question formats, invalid entries, test management and published visibility.
Feature extraction|3|Numeric features, event handling and record conversion.
Edit capture|1|The service tracks changes in the text editing value.
Session and interface|3|Login validation, navigation and direct submission without a self-rating prompt.''',[1.84,.64,3.7],10)
h('Version compatibility')
para('The evaluated model metadata records scikit-learn 1.7.2. The project dependency file specifies 1.10.0. A serialised tree can fail to load across these releases. To reproduce the stored evaluation, use an isolated environment matching the training release. A new training run under the pinned environment should retain its own model, metadata and evaluation files together.')
page('4.7   Limitations and next steps')
h('Individual differences')
para('The same pause duration can have different meanings for a fast typist and a slower typist. A future study could collect a short neutral typing task before the assessment and measure each participant’s change from that baseline. The baseline must be available at prediction time and must not depend on held-out labels.')
h('Mobile validation')
para('The next collection should pair a mobile response with a voluntary rating obtained after submission. Timing must stop before the rating prompt so that choosing a rating cannot affect the predictors. The rating should be stored separately from the input record. An evaluation on new participants should retain the current class boundaries for comparability.')
h('Uncertainty and error costs')
para('A repeated grouped evaluation would show how sensitive the results are to the choice of participants. The team should report variation across folds, per-class recall and the number of Low responses predicted as High. Any threshold for displaying feedback should be established on validation participants before an independent evaluation.')
h('4.8   Conclusion')
para('FYP-I delivers a mobile assessment workflow and a reproducible structure for studying confidence from typing behaviour. The saved forest correctly classified 624 of 1,664 responses from unseen participants. It outperformed the SVM on macro F1, but the gain over the majority decision rule was modest and errors were concentrated in Low and Medium responses.')
para('The principal outcome is a measured baseline and a working route from a typed response to an offline estimate. The next phase should establish whether the same measurements and labels remain informative on mobile devices before introducing participant-facing predictions.')
page('References')
for i,ref in enumerate(refs,1):
 p=para(f'[{i}]   '+ref.replace(';',','),size=11,align=0,after=10,spacing=1.12)
 p.paragraph_format.left_indent=Inches(.33);p.paragraph_format.first_line_indent=Inches(-.33)
page('Appendix A    Reproducing the experiment')
h('A.1   Identify the saved run')
para('The evaluation in Chapter 3 uses the saved model metadata, comparison CSV and both classifier reports. These files agree on the results. The saved run is dated 17 December 2026 at 16:39 UTC. The source digest below identifies the exact input file.')
para('confidence_typing_features_8256.csv',b=True,align=0)
para('SHA-256    f8a2699deaadad391f3aab7958fa5e8b62ea89ff420de90c5e8baa1aa27e1b1f',size=9.5,align=0)
h('A.2   Verify before retraining')
para('1. Preserve the existing models, outputs and processed data together. Running main.py writes to the same locations. Work from a copy when comparing releases.')
para('2. Place the CSV in the parent directory of FYP_PART1. Check the file digest against models/confidence/metadata.json and confirm that the model and processed test split belong to the same run.')
para('3. In a compatible Python environment, run python -m pytest -q from FYP_PART1. For the stored run, check for 1,664 test rows and a macro F1 of 0.3603.')
para('4. To start a fresh experiment, install the dependencies for the intended release and run python main.py from FYP_PART1. Save the new dependency versions with the outputs. Compare results using the same participant split.')
para('5. From flutter_app, run flutter pub get and flutter test. Confirm that an exported JSON record contains all eleven fields in Table 3.4 before calling the predictor.')
h('A.3   Interpretation')
para('The report describes a single saved run. Differences in software version or parameter selection can produce different scores. Compare the model metadata and the evaluation directory before quoting a result.')
page('Appendix B    Example inference record')
para('This example uses the numerical fixture from the Flutter and Python tests. It illustrates how to pass one record to the predictor without supplying the answer text or its true rating.')
code="""from src.inference.predict import BehavioralPredictor

record = {
    "response_start_ms": 3000,
    "trial_completion_ms": 9000,
    "typing_duration_ms": 4800,
    "keypress_count": 7,
    "keypresses_per_minute": 75,
    "mean_interkey_ms": 800,
    "std_interkey_ms": 896.289,
    "backspace_count": 1,
    "backspace_rate": 0.142857,
    "pause_count": 2,
    "mean_pause_ms": 2000,
}
result = BehavioralPredictor().predict(record)
print(result["confidence_category"])
print(result["confidence_probabilities"])"""
p=para(code,size=10.5,align=0,spacing=1.12);p.runs[0].font.name='Consolas';p.paragraph_format.left_indent=Inches(.18)
h('Interpreting the returned values')
para('The class label is Low, Medium or High. The class ID is 0, 1 or 2 respectively. Extra session identifiers do not enter the prediction. A missing required field raises a validation error. For a single edit, keep all eleven keys and use null in JSON for undefined speed and interkey statistics.')
para('The record above is a software test case. It has no observed confidence label and contributes no additional row to the study.')
def listing(anchor,items):
 for t,k in items:
  p=para(t,size=11,align=0,after=3,spacing=1.02)
  p.paragraph_format.tab_stops.add_tab_stop(Inches(6.12),WD_TAB_ALIGNMENT.RIGHT,WD_TAB_LEADER.DOTS)
  p.add_run('\t');field(p,'PAGEREF '+k+' \\h')
  anchor._p.addnext(p._p);anchor=p
listing(toc,entries)
listing(lists,sorted(caps,key=lambda a:a[0].startswith('Figure')))
d.save('FYP-I Mid Report - Confidence Estimation.docx')
print(len(entries),len(caps))

