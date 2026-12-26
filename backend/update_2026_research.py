"""
One-off refresh: deepens the "starter template" companies (Infosys, Wipro, Accenture,
Cognizant, Capgemini, HCLTech) with richer rounds/topics pieced together from multiple
public prep sources (PrepInsta, FaceRep, AccioJob, GUVI, DesignGurus, Glassdoor candidate
reports, Unstop, etc. - checked December 2026), and sharpens TCS/Amazon/Zoho's existing
entries with newer reported details and explicit source-conflict caveats.

IMPORTANT: none of this is official company material. Sources disagree with each other on
specifics (section counts, timings, even whether a track like "GenC Elevate" still exists),
so every `about`/round description below says so explicitly and tells students to confirm
against their actual drive invitation. This is still "sample / commonly reported", not
leaked or guaranteed content - same honesty rule as seed.py.

Run once with: python update_2026_research.py   (from backend/, inside the venv)
Safe to re-run: it deletes-and-replaces rounds/topics for the companies it touches, so
running it twice just reapplies the same content (student-submitted questions/experiences
are untouched since they're not linked to these specific round rows).
"""
from app.database import SessionLocal
from app import models

db = SessionLocal()

CAVEAT = (
    " Sources disagree with each other on exact section counts/timings, and none of this is "
    "official company material - pieced together from multiple public prep sites and candidate "
    "reports (checked 2026-12). Always confirm against your actual drive invitation/notification."
)


def get_company(slug):
    c = db.query(models.Company).filter(models.Company.slug == slug).first()
    if not c:
        print(f"  (skip) no company with slug={slug!r} - run seed.py first")
    return c


def replace_rounds_and_topics(company, rounds, topics):
    """rounds: list of (name, duration, pattern, source_note) tuples.
    topics: list of (round_index, topic_name, weight) tuples, round_index indexes into `rounds`."""
    old_round_ids = [r.id for r in db.query(models.Round).filter(models.Round.company_id == company.id).all()]
    if old_round_ids:
        db.query(models.Topic).filter(models.Topic.round_id.in_(old_round_ids)).delete(synchronize_session=False)
        db.query(models.Round).filter(models.Round.id.in_(old_round_ids)).delete(synchronize_session=False)
        db.commit()

    round_objs = []
    for i, (name, duration, pattern, source_note) in enumerate(rounds):
        r = models.Round(
            company_id=company.id, order_index=i + 1, name=name, duration=duration,
            pattern_description=pattern, last_verified="2026-12", source_note=source_note,
        )
        db.add(r)
        db.commit()
        db.refresh(r)
        round_objs.append(r)

    for round_index, topic_name, weight in topics:
        db.add(models.Topic(
            company_id=company.id,
            round_id=round_objs[round_index].id if round_index is not None else None,
            name=topic_name, weight=weight,
        ))
    db.commit()


# ================= Infosys =================
infosys = get_company("infosys")
if infosys:
    infosys.about = (
        "Infosys hires fresh graduates mainly for Specialist Programmer (SP) and Digital Specialist "
        "Engineer (DSE) tracks. The process centers on a long, mostly-coding online test - commonly "
        "reported as 3 coding problems of increasing difficulty, each with its own sectional cutoff and "
        "partial credit for test cases passed; how well you do here decides whether you land SP, a higher "
        "DSE level, or neither. Some recent drives add a separate Pre-Interview Coding Assessment as an "
        "extra screening step before the technical interview." + CAVEAT
    )
    replace_rounds_and_topics(
        infosys,
        rounds=[
            ("Online Test (Coding)", "commonly reported as ~3 hours",
             "Typically 3 coding problems of increasing difficulty, each with a sectional cutoff; partial "
             "credit is reported for solutions that pass some but not all test cases. Your score here "
             "reportedly decides your track/level (SP vs a DSE band).",
             "PrepInsta, AccioJob interview kit, Glassdoor candidate reviews - section count/timing vary by source"),
            ("Pre-Interview Coding Assessment (some drives)", "varies",
             "An additional short coding screen reported in some 2025-2026 drives, between the main online "
             "test and the technical interview. Not reported in every drive - check if your notification mentions it.",
             "AccioJob interview kit - reported as newly added in some recent cycles, not universal"),
            ("Technical + HR Interview", "varies",
             "Resume/project walkthrough, core CS fundamentals (DSA, DBMS, OOPs, OS), and HR fitment "
             "questions (relocation, willingness to work in shifts, career goals).",
             "Commonly reported structure across multiple prep guides"),
        ],
        topics=[
            (0, "Coding (DSA, increasing difficulty, partial-credit scoring)", 5),
            (0, "Time management across sectional cutoffs", 3),
            (2, "Core CS fundamentals (DSA, DBMS, OOPs, OS)", 4),
            (2, "Resume & projects", 4),
            (2, "HR basics: relocation, shifts, career goals", 3),
        ],
    )
    print("Updated Infosys.")

# ================= Wipro =================
wipro = get_company("wipro")
if wipro:
    wipro.about = (
        "Wipro's fresher hiring runs two tracks: Elite and the premium Turbo (National Talent Hunt). Elite's "
        "online test is commonly reported as a single aptitude section (quant + logical + verbal), while "
        "Turbo adds an Advanced Coding section plus a mandatory SVAR voice/communication assessment, and "
        "a longer multi-stage process that can include a Letter of Intent and mandatory pre-skilling "
        "training with a capstone test before deployment." + CAVEAT
    )
    replace_rounds_and_topics(
        wipro,
        rounds=[
            ("Online Assessment - Elite track", "commonly reported as ~40 minutes",
             "Reported as a single aptitude section - Quantitative + Logical + Verbal - roughly 40 questions "
             "in 40 minutes in several recent-cycle guides.",
             "AccioJob interview kit, Boardinfinity guide - exact question count/timing vary by drive"),
            ("Online Assessment - Turbo track (adds to Elite)", "commonly reported as +45-60 minutes",
             "Turbo is reported to include everything in Elite PLUS an Advanced Coding section (1-2 extra "
             "problems) and a mandatory SVAR voice/communication assessment. Turbo is described as a longer, "
             "6-7 stage process including a Letter of Intent and mandatory pre-skilling training with a "
             "capstone test before the role starts.",
             "AccioJob, Jobrise guides - Turbo-specific steps reported inconsistently across sources"),
            ("Technical + HR Interview", "varies",
             "Core CS fundamentals, basic coding, resume/project discussion, and HR fitment questions.",
             "Commonly reported structure across multiple prep guides"),
        ],
        topics=[
            (0, "Quantitative, logical & verbal aptitude", 4),
            (1, "Advanced coding (Turbo track only)", 3),
            (1, "Voice/communication assessment (SVAR, Turbo track)", 3),
            (2, "Basic coding (arrays, strings, loops) & core CS subjects", 4),
        ],
    )
    print("Updated Wipro.")

# ================= Accenture =================
accenture = get_company("accenture")
if accenture:
    accenture.about = (
        "Accenture hires for ASE (Associate Software Engineer) and AAE (Advanced Application Engineering) "
        "from the same applicant pool - which track you land depends on your performance in the coding and "
        "technical interview rounds, not a separate application. Accenture's own careers page says the "
        "online assessment is completed in one sitting (you get about 72 hours from the invitation to start "
        "it) and typically takes 30-90 minutes; failing an assessment means a mandatory 90-day wait before "
        "you can retake it." + CAVEAT
    )
    replace_rounds_and_topics(
        accenture,
        rounds=[
            ("Cognitive + Technical Online Assessment", "~60-90 minutes (Accenture: 30-90 min typical)",
             "Cognitive section: verbal ability, critical/abstract reasoning, attention to detail. Technical "
             "section: basic coding/DSA with partial credit reported for test cases passed. Often described "
             "as the main elimination round - many candidates are filtered out here.",
             "Accenture careers page (timing) + FaceRep, Unstop prep guides (section breakdown)"),
            ("Communication Assessment", "varies",
             "A voice & accent / written communication screening, separate from the cognitive-technical test.",
             "Commonly reported as part of the pipeline in multiple prep guides"),
            ("Technical + HR Interview", "varies",
             "Core CS fundamentals, resume/project discussion, and HR fitment questions.",
             "Commonly reported structure across multiple prep guides"),
        ],
        topics=[
            (0, "Verbal, critical & abstract reasoning + attention to detail", 4),
            (0, "Basic coding (arrays, strings, time complexity)", 4),
            (1, "Verbal & written communication", 3),
            (2, "DSA + core CS subjects + HR basics", 4),
        ],
    )
    print("Updated Accenture.")

# ================= Cognizant =================
cognizant = get_company("cognizant")
if cognizant:
    cognizant.about = (
        "Cognizant's GenC program is the main fresher track. Multiple December-2026 sources describe the "
        "current campus categories as GenC, GenC Pro and GenC Next; an older track called \"GenC Elevate\" "
        "shows up in some material but most current sources treat it as retired for 2026 campus hiring - "
        "check your own notification to be sure which categories apply to your drive. An automated English "
        "communication assessment (Versant-style) is commonly reported as an early, strict elimination round." + CAVEAT
    )
    replace_rounds_and_topics(
        cognizant,
        rounds=[
            ("Communication Assessment", "varies",
             "An automated English communication screening (Versant-style), reported by several sources as a "
             "strict eliminator early in the process - a large share of candidates don't clear this step.",
             "AccioJob, DesignGurus guides - described consistently as an early filter, exact format varies"),
            ("Aptitude + Technical Online Assessment", "varies",
             "Quantitative aptitude (number systems, time & work, percentages, ratios) plus a skill-cluster-"
             "based technical/coding assessment. Section counts and timing are reported inconsistently across "
             "sources - confirm with your invitation.",
             "GUVI, DesignGurus guides - section structure varies by source and hiring cycle"),
            ("Technical + HR Interview", "varies",
             "Core CS fundamentals, coding walkthrough, resume/projects, and HR fitment.",
             "Commonly reported structure across multiple prep guides"),
        ],
        topics=[
            (0, "English communication (Versant-style screening)", 4),
            (1, "Quantitative aptitude (number systems, time & work, ratios)", 4),
            (1, "Coding (DSA basics)", 5),
            (2, "DBMS, OOPs, OS fundamentals", 4),
            (2, "Resume & projects", 3),
        ],
    )
    print("Updated Cognizant.")

# ================= Capgemini =================
capgemini = get_company("capgemini")
if capgemini:
    capgemini.about = (
        "Capgemini's online assessment is commonly reported as four scored sections: Pseudocode (algorithm-"
        "tracing MCQs, not live coding), Quantitative Aptitude, Verbal/English, and a Game-Based Aptitude "
        "section that replaced the older logical-reasoning MCQ section - testing spatial reasoning, working "
        "memory, pattern recognition and focus through a few gamified challenges. No negative marking is "
        "reported on any section. A separate coding round (reported as 2 questions) appears to apply mainly "
        "to candidates being considered for the higher Senior Analyst track after clearing the OA with a "
        "higher cutoff." + CAVEAT
    )
    replace_rounds_and_topics(
        capgemini,
        rounds=[
            ("Online Assessment (4 sections)", "commonly reported as ~90-180 minutes total",
             "Pseudocode (algorithm-tracing logic, not live coding), Quantitative Aptitude, Verbal/English, "
             "and a Game-Based Aptitude section (spatial reasoning, working memory, pattern recognition - "
             "replaced the older plain logical-reasoning MCQs). No negative marking reported.",
             "FaceRep, Jobsnet, Jobrise, Hackingthecaseinterview guides - section count/timing vary by source"),
            ("Coding Round (Senior Analyst track candidates)", "varies",
             "Reported as 2 coding questions, applying mainly to candidates who clear the OA with a higher "
             "cutoff and are being considered for the Senior Analyst level rather than base Analyst roles.",
             "Reported in some guides, not universally confirmed - may not apply to every drive"),
            ("Technical + HR Interview", "varies",
             "Core CS fundamentals, coding logic walkthrough, and HR fitment questions.",
             "Commonly reported structure across multiple prep guides"),
        ],
        topics=[
            (0, "Pseudocode / algorithm-tracing logic", 5),
            (0, "Game-based aptitude (spatial reasoning, pattern recognition)", 3),
            (0, "English comprehension", 3),
            (2, "DSA + core CS subjects", 4),
        ],
    )
    print("Updated Capgemini.")

# ================= HCLTech =================
hcltech = get_company("hcltech")
if hcltech:
    hcltech.about = (
        "HCLTech splits graduate hiring into AMP routes - Ascend, Momentum and Polaris - three offer levels "
        "with different CTC bands. For the Ascend route, sources report a 3-stage online pattern: a "
        "cognitive test (numerical, verbal, reasoning ability), a coding/technical test, and a Versant "
        "English test, followed by a technical interview and an HR round. Prep sites disagree sharply on the "
        "exact section count and timing of the written test (one reports 60 questions/60 minutes across 4 "
        "sections, another a different split entirely), so treat any specific numbers here as illustrative, "
        "not fixed." + CAVEAT
    )
    replace_rounds_and_topics(
        hcltech,
        rounds=[
            ("Online Written Test", "reported range: ~60-110 minutes",
             "Reported structures vary by source: commonly Quantitative Aptitude, Logical Reasoning, Verbal "
             "Ability and a Technical/Coding section, sometimes with a per-section cutoff and no carry-over "
             "of unused time between sections. For the Ascend AMP route specifically, a cognitive test "
             "(numerical/verbal/reasoning) plus a coding/technical test plus a Versant English test is reported.",
             "FaceRep, Placementpreparation.io, PapersAdda guides - section counts/timings conflict across sources"),
            ("Technical + HR Interview", "varies",
             "Core CS fundamentals, resume/project discussion, and HR fitment questions.",
             "Commonly reported structure across multiple prep guides"),
        ],
        topics=[
            (0, "Quantitative, logical & verbal aptitude", 4),
            (0, "Basic coding & technical MCQs", 4),
            (0, "Versant-style English test (Ascend AMP route)", 3),
            (1, "DSA + core CS subjects", 4),
        ],
    )
    print("Updated HCLTech.")

# ================= TCS (refine existing rich entry) =================
tcs = get_company("tcs")
if tcs:
    tcs.about = (
        "TCS hires through the TCS National Qualifier Test (NQT), a common test also used by other "
        "companies for screening. It has a Foundation section (everyone) and an Advanced section (needed "
        "for Digital/Prime roles), followed by a Technical Interview and an HR Interview. Sources broadly "
        "agree the integrated test runs about 190 minutes across roughly 83 questions with no negative "
        "marking, but disagree on exact per-section timing and on exam dates for the current cycle. The "
        "Verbal Ability section has reportedly been revised for 2026, shifting toward communication, reading "
        "comprehension and professional writing rather than the older grammar-heavy format." + CAVEAT
    )
    foundation = db.query(models.Round).filter(models.Round.company_id == tcs.id, models.Round.name.like("Foundation%")).first()
    if foundation:
        foundation.source_note = (
            "PrepInsta, PlacementPreparation.io, Mygreatlearning, Codegnan guides - section timing and the "
            "2026 Verbal Ability revision are reported inconsistently across sources; confirm with TCS iON/NQT portal"
        )
    advanced = db.query(models.Round).filter(models.Round.company_id == tcs.id, models.Round.name.like("Advanced%")).first()
    if advanced:
        advanced.source_note = (
            "PrepInsta, PlacementPreparation.io guides - total NQT duration is reported as ~190 min by most "
            "sources but ~166 min by at least one; confirm the exact figure with your drive's official notice"
        )
    db.commit()
    print("Refined TCS about/source notes.")

# ================= Amazon (refine existing rich entry) =================
amazon = get_company("amazon")
if amazon:
    amazon.about = (
        "Amazon's SDE hiring for campus drives typically includes an Online Assessment followed by multiple "
        "technical interviews and a 'bar raiser' round, with questions grounded in Amazon's Leadership "
        "Principles throughout. Candidate reports from 2026 cycles describe the OA as including 1-2 DSA "
        "problems (easy-medium), a 'coding experience with an AI chatbot' section, and a work-style/"
        "behavioral assessment - reported durations range widely (70 minutes to 3-4 hours depending on the "
        "source), so expect this to vary by drive. Expect a meaningfully higher difficulty bar than service-"
        "based company drives." + CAVEAT
    )
    oa = db.query(models.Round).filter(models.Round.company_id == amazon.id, models.Round.name.like("Online Assessment%")).first()
    if oa:
        oa.duration = "reported range: ~70 min to 3-4 hours"
        oa.pattern_description = (
            "Reported content (2026 candidate accounts): 1-2 DSA coding problems (easy-medium), a 'coding "
            "experience with an AI chatbot' section, and a work-style/behavioral simulation section "
            "referencing Amazon's Leadership Principles. Some campus-specific reports also mention MCQs on "
            "DBMS, code-output prediction, and CS fundamentals."
        )
        oa.source_note = "LeetCode discuss posts, Glassdoor, AccioJob (2026 candidate reports) - duration and exact content vary widely by source"
    interviews = db.query(models.Round).filter(models.Round.company_id == amazon.id, models.Round.name.like("Technical Interview%")).first()
    if interviews:
        interviews.pattern_description = (
            "DSA problem-solving on a shared doc/whiteboard across 2-3 technical rounds, plus a behavioral "
            "round and, in many pipelines, a dedicated Bar Raiser round - all weighing Leadership Principles-"
            "based behavioral answers alongside the technical content."
        )
        interviews.source_note = "LeetCode discuss, Glassdoor candidate reports - round count reported as 3-5 stages depending on source"
    db.commit()
    print("Refined Amazon rounds.")

# ================= Zoho (refine existing rich entry) =================
zoho = get_company("zoho")
if zoho:
    zoho.about = (
        "Zoho's hiring is known for being unusually rigorous and distinct from typical service-based company "
        "drives. The written test is commonly reported as an aptitude section (~25 questions / 90 minutes) "
        "followed by a programming section (~60 minutes, often ~10 direct-output-prediction questions on C "
        "code), though sources disagree on exact counts and some describe written-answer rather than MCQ "
        "formats. Total round count is reported anywhere from 4 to 7 depending on the source and whether a "
        "separate Technical HR round is included - most hiring for freshers runs through off-campus drives "
        "rather than on-campus visits." + CAVEAT
    )
    written = db.query(models.Round).filter(models.Round.company_id == zoho.id, models.Round.name.like("Written Test%")).first()
    if written:
        written.name = "Written Test (Aptitude + Programming)"
        written.pattern_description = (
            "Aptitude section commonly reported as ~25 questions in 90 minutes. A separate programming "
            "section (~60 minutes) is reported to follow, often with around 10 direct-output-prediction "
            "questions on C code (tricky pointers/operator-precedence style questions), plus logical puzzles. "
            "No negative marking has been reported. Format is said to change between cycles."
        )
        written.source_note = "FaceRep, Placementpreparation.io, Unstop guides - section count/format reported inconsistently"
    interviews = db.query(models.Round).filter(models.Round.company_id == zoho.id, models.Round.name.like("Multiple Technical%")).first()
    if interviews:
        interviews.source_note = "FaceRep, PrepInsta, Claveprep guides - total round count reported anywhere from 4 to 7"
    db.commit()
    print("Refined Zoho rounds.")

db.close()
print("Research refresh complete.")
