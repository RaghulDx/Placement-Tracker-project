"""
Seeds the database with:
 - an admin account (admin@vit.edu / admin123) so a teacher/placement-cell member can moderate content
 - company entries (TCS fleshed out, Infosys/Wipro as lighter starter entries)
 - rounds, topics and a handful of SAMPLE practice questions per company

IMPORTANT: Every seeded question/pattern is labeled source="sample" and carries a
last_verified note. These are practice/demo content based on commonly reported,
publicly documented exam structures (see README) - NOT leaked or guaranteed real
questions from any actual drive. Students and admins should keep adding real,
verified "I was asked this" content through the app itself.

Run with: python seed.py   (from the backend/ directory, inside the venv)
"""
from app.database import SessionLocal, Base, engine
from app import models, auth

Base.metadata.create_all(bind=engine)
db = SessionLocal()


def get_or_create_company(**kwargs):
    """Returns (company, created). `created` is False if it already existed, so callers
    can skip re-adding rounds/topics/questions for a company that's already seeded."""
    existing = db.query(models.Company).filter(models.Company.slug == kwargs["slug"]).first()
    if existing:
        return existing, False
    c = models.Company(**kwargs)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c, True


def add_starter_company(name, slug, roles_hiring, eligibility, ctc, about, rounds, topics):
    """Lighter starter template: 1-2 rounds + a short topic checklist, same shape as the
    original Infosys/Wipro entries. `rounds` is a list of (name, duration, pattern) tuples;
    `topics` is a list of (round_index, topic_name, weight) tuples."""
    company, created = get_or_create_company(
        name=name, slug=slug, roles_hiring=roles_hiring, eligibility=eligibility, ctc=ctc, about=about,
    )
    if not created:
        return company
    round_objs = []
    for i, (rname, duration, pattern) in enumerate(rounds):
        r = add_round(
            company, i + 1, rname, duration, pattern,
            "2026-12", "Placeholder - update once your placement cell/seniors confirm the current pattern",
        )
        round_objs.append(r)
    for round_index, topic_name, weight in topics:
        add_topic(company, round_objs[round_index] if round_index is not None else None, topic_name, weight)
    return company


def add_round(company, order_index, name, duration, pattern, last_verified, source_note):
    r = models.Round(
        company_id=company.id, order_index=order_index, name=name, duration=duration,
        pattern_description=pattern, last_verified=last_verified, source_note=source_note,
    )
    db.add(r)
    db.commit()
    db.refresh(r)
    return r


def add_topic(company, round_, name, weight, resources=""):
    t = models.Topic(company_id=company.id, round_id=round_.id if round_ else None,
                      name=name, weight=weight, resources=resources)
    db.add(t)
    db.commit()
    db.refresh(t)
    return t


def add_mcq(company, round_, topic, text, options, correct_option, explanation, difficulty="medium"):
    q = models.Question(
        company_id=company.id, round_id=round_.id if round_ else None,
        topic_id=topic.id if topic else None,
        type="mcq", text=text, options=options, correct_option=correct_option,
        explanation=explanation, difficulty=difficulty, source="sample", status="approved",
    )
    db.add(q)
    db.commit()


def add_text_question(company, round_, topic, text, explanation="", qtype="coding", difficulty="medium"):
    q = models.Question(
        company_id=company.id, round_id=round_.id if round_ else None,
        topic_id=topic.id if topic else None,
        type=qtype, text=text, explanation=explanation, difficulty=difficulty,
        source="sample", status="approved",
    )
    db.add(q)
    db.commit()


# ---------------- Admin user ----------------
if not db.query(models.User).filter(models.User.email == "admin@vit.edu").first():
    admin = models.User(
        name="Placement Cell Admin",
        email="admin@vit.edu",
        password_hash=auth.hash_password("admin123"),
        role="admin",
    )
    db.add(admin)
    db.commit()
    print("Created admin account: admin@vit.edu / admin123  (change this password after first login)")

# ================= TCS =================
tcs, tcs_created = get_or_create_company(
    name="TCS (Tata Consultancy Services)",
    slug="tcs",
    roles_hiring="Ninja / Digital / Prime (System Engineer, Assistant System Engineer)",
    eligibility="No active backlogs at the time of the test; CGPA/percentage cutoffs vary by drive (check the official notification)",
    ctc="Varies by role band (Ninja / Digital / Prime) - check the current drive notification for exact figures",
    about=(
        "TCS hires through the TCS National Qualifier Test (NQT), a common test also used by other companies "
        "for screening. It has a Foundation section (everyone) and an Advanced section (needed for Digital/Prime "
        "roles), followed by a Technical Interview and an HR Interview. "
        "Pattern below is based on commonly reported recent drives - always cross-check with the official TCS "
        "NQT notification for your exact drive, since sections/timings have changed between cycles."
    ),
)

if not tcs_created:
    print("TCS already seeded - skipping its rounds/topics/questions.")
else:
    r_foundation = add_round(
        tcs, 1, "Foundation Section (Aptitude)", "~75 minutes",
        "Numerical Ability, Verbal Ability and Reasoning Ability. Commonly reported split: "
        "Verbal ~26 Qs/25 min, Reasoning ~20 Qs/25 min, Numerical ~20 Qs/25 min. No negative marking in recent cycles. "
        "Everyone attempts this section; it alone qualifies you for the Ninja role band.",
        "2026-12", "Based on recent NQT reports (FacePrep, PrepInsta, GUVI) - verify against your drive's official notice",
    )
    r_advanced = add_round(
        tcs, 2, "Advanced Section (Quant + Reasoning + Coding)", "~115 minutes",
        "Required if you want to be considered for Digital or Prime roles (higher CTC bands). Covers Advanced "
        "Quantitative Aptitude, Advanced Reasoning, and an Advanced Coding section (typically 2 coding problems). "
        "Total NQT test length across Foundation+Advanced is commonly reported as ~190 minutes.",
        "2026-12", "Based on recent NQT reports - section counts vary slightly by cycle, confirm with official notice",
    )
    r_tech = add_round(
        tcs, 3, "Technical Interview", "20-30 minutes",
        "Questions on your core CS subjects (OOPs, DBMS, OS, CN), your resume/projects, and basic coding on a "
        "whiteboard or shared screen. Expect follow-ups that dig into 'why' you made a design choice in your project.",
        "2026-12", "Based on commonly reported TCS interview experiences",
    )
    r_hr = add_round(
        tcs, 4, "HR Interview", "10-15 minutes",
        "Background, willingness to relocate, career goals, and situational/behavioural questions. Usually the "
        "final gate before an offer.",
        "2026-12", "Based on commonly reported TCS interview experiences",
    )

    t_quant = add_topic(tcs, r_foundation, "Numerical Ability (Percentages, Profit/Loss, Time-Speed-Distance, Averages)", 5)
    t_verbal = add_topic(tcs, r_foundation, "Verbal Ability (Reading comprehension, grammar, sentence correction, vocabulary)", 4)
    t_reasoning = add_topic(tcs, r_foundation, "Reasoning (Series, coding-decoding, blood relations, syllogisms, puzzles)", 5)
    t_adv_quant = add_topic(tcs, r_advanced, "Advanced Quant & Reasoning (Data interpretation, higher-difficulty puzzles)", 4)
    t_coding = add_topic(tcs, r_advanced, "Coding (basic DSA: arrays, strings, loops, recursion, simple DP)", 5)
    t_oops = add_topic(tcs, r_tech, "OOPs concepts (inheritance, polymorphism, abstraction, encapsulation)", 4)
    t_dbms = add_topic(tcs, r_tech, "DBMS (SQL queries, normalization, keys, joins, transactions)", 4)
    t_os = add_topic(tcs, r_tech, "Operating Systems (process vs thread, scheduling, deadlocks, memory management)", 3)
    t_cn = add_topic(tcs, r_tech, "Computer Networks (OSI/TCP-IP model, basic protocols)", 2)
    t_projects = add_topic(tcs, r_tech, "Resume & projects - be ready to explain every line you've written", 5)
    t_hr_topic = add_topic(tcs, r_hr, "HR basics: tell me about yourself, strengths/weaknesses, relocation, why TCS", 5)

    add_mcq(tcs, r_foundation, t_quant,
            "A shopkeeper marks an item 40% above cost price and gives a 10% discount on the marked price. "
            "What is his profit percentage?",
            ["20%", "24%", "26%", "30%"], 2,
            "CP = 100. MP = 140. SP after 10% discount = 126. Profit = 26%.", "medium")
    add_mcq(tcs, r_foundation, t_quant,
            "A train 150 m long crosses a pole in 9 seconds. What is the speed of the train in km/hr?",
            ["54 km/hr", "60 km/hr", "64 km/hr", "72 km/hr"], 1,
            "Speed = 150/9 m/s = 16.67 m/s; convert by *18/5 -> 60 km/hr.", "easy")
    add_mcq(tcs, r_foundation, t_reasoning,
            "Find the next number in the series: 2, 6, 12, 20, 30, ?",
            ["40", "42", "44", "36"], 1,
            "Differences are 4, 6, 8, 10, 12 -> next term 30+12 = 42.", "medium")
    add_mcq(tcs, r_foundation, t_verbal,
            "Choose the correctly punctuated/grammatical sentence.",
            [
                "Neither of the students have submitted their assignment.",
                "Neither of the students has submitted his or her assignment.",
                "Neither of the student has submit the assignment.",
                "Neither of students has submitted assignment.",
            ], 1,
            "'Neither' takes a singular verb ('has'), and subject-verb/pronoun agreement must stay singular.", "medium")
    add_mcq(tcs, r_advanced, t_adv_quant,
            "In a data set, the mean of 10 numbers is 24. If one number 34 is removed, what is the new mean?",
            ["22.4", "22.9", "23.1", "23.8"], 1,
            "Sum = 240. New sum = 240-34 = 206. New mean = 206/9 ≈ 22.9.", "hard")
    add_mcq(tcs, r_tech, t_oops,
            "Which OOP concept allows a child class to provide a specific implementation of a method already "
            "defined in its parent class?",
            ["Encapsulation", "Overloading", "Overriding", "Abstraction"], 2,
            "Method overriding lets a subclass redefine a parent class method with the same signature.", "easy")
    add_mcq(tcs, r_tech, t_dbms,
            "Which SQL clause is used to filter groups after a GROUP BY, as opposed to filtering rows before grouping?",
            ["WHERE", "HAVING", "ORDER BY", "FILTER"], 1,
            "WHERE filters rows before grouping; HAVING filters the grouped results.", "easy")
    add_mcq(tcs, r_tech, t_os,
            "Which scheduling algorithm can lead to starvation of long processes if not managed carefully?",
            ["First Come First Serve", "Round Robin", "Shortest Job First", "FIFO with aging"], 2,
            "SJF favors shorter jobs repeatedly, which can starve longer jobs indefinitely without aging.", "medium")

    add_text_question(tcs, r_advanced, t_coding,
                       "Given an array of integers, find the first non-repeating element. If none exists, return -1. "
                       "(Typical difficulty level of TCS NQT advanced coding round.)",
                       "Use a hashmap/dict to count frequencies in one pass, then scan again for the first count==1 "
                       "element. O(n) time, O(n) space.", "coding", "medium")
    add_text_question(tcs, r_advanced, t_coding,
                       "Check whether a given string is a palindrome after removing all non-alphanumeric characters "
                       "and ignoring case.",
                       "Two-pointer approach from both ends, skipping non-alphanumeric characters, comparing "
                       "lowercased characters.", "coding", "easy")
    add_text_question(tcs, r_tech, t_oops,
                       "Explain the difference between method overloading and method overriding with an example.",
                       "Overloading = same method name, different signature, resolved at compile time (same class). "
                       "Overriding = subclass redefines parent method with same signature, resolved at runtime.",
                       "technical", "easy")
    add_text_question(tcs, r_tech, t_projects,
                       "Walk me through your final-year/major project: what problem did it solve, what was your "
                       "specific contribution, and what would you do differently now?",
                       "Interviewers probe depth here - be ready to justify every design/tech choice, not just "
                       "describe what the project does.", "technical", "medium")
    add_text_question(tcs, r_hr, t_hr_topic,
                       "Why should we hire you over other candidates with similar scores?",
                       "Answer with 2-3 specific, honest differentiators tied to the role - avoid generic claims "
                       "like 'I'm hardworking' with no evidence.", "hr", "easy")
    add_text_question(tcs, r_hr, t_hr_topic,
                       "Are you willing to relocate anywhere in India, and to work in rotational shifts if required?",
                       "TCS roles often require relocation/shift flexibility - answer honestly; this is a screening "
                       "question, not a trick question.", "hr", "easy")

# ================= Starter-template companies =================
# Lighter entries (1-2 rounds + a short topic checklist) - same intentional shape as the
# original Infosys/Wipro templates. Add real rounds/topics/questions as your placement cell
# or seniors confirm each drive's actual pattern.

add_starter_company(
    name="Infosys", slug="infosys",
    roles_hiring="Specialist Programmer / Digital Specialist Engineer / Power Programmer",
    eligibility="Check current Infosys drive notification for CGPA/backlog criteria",
    ctc="Varies by role band - check current drive notification",
    about=(
        "Infosys hiring (for roles like Specialist Programmer) typically includes an online test "
        "(pseudocode/coding + aptitude) followed by technical and HR interviews. Add real rounds, topics "
        "and questions here as your placement cell/seniors confirm the current drive's pattern - this entry "
        "is intentionally a lighter starting template."
    ),
    rounds=[
        ("Online Test", "varies by drive",
         "Typically includes pseudocode-based coding questions and aptitude. Confirm exact pattern with "
         "the current drive notification - add details here once verified."),
        ("Technical Interview", "varies",
         "Core CS fundamentals, DSA, and project discussion, similar in spirit to most service-based "
         "company interviews."),
    ],
    topics=[(0, "Pseudocode / coding logic", 5), (0, "Quantitative aptitude", 4), (1, "DSA + core CS subjects", 5)],
)

add_starter_company(
    name="Wipro", slug="wipro",
    roles_hiring="Project Engineer / Elite / Turbo",
    eligibility="Check current Wipro drive notification for CGPA/backlog criteria",
    ctc="Varies by role band - check current drive notification",
    about=(
        "Wipro's process (WILP/Elite/Turbo hiring) usually includes an online assessment (aptitude + coding) "
        "and interviews. This entry is a lighter starting template - add verified rounds/topics/questions as "
        "your seniors and placement cell confirm the current drive's structure."
    ),
    rounds=[("Online Assessment", "varies by drive",
              "Aptitude + coding questions. Confirm exact pattern with the current drive notification.")],
    topics=[(0, "Quantitative & logical aptitude", 4), (0, "Basic coding (arrays, strings, loops)", 4)],
)

add_starter_company(
    name="Accenture", slug="accenture",
    roles_hiring="Associate Software Engineer (ASE) / Advanced Application Engineering (AAE)",
    eligibility="Check current Accenture drive notification for CGPA/backlog criteria",
    ctc="Varies by role band (ASE vs AAE) - check current drive notification",
    about=(
        "Accenture's process commonly includes Cognitive/Technical/Coding online assessments followed by "
        "a Communication (voice & accent) round and technical + HR interviews. Confirm the exact sections "
        "and cutoffs with your placement cell for the current drive."
    ),
    rounds=[
        ("Online Assessment", "varies by drive",
         "Cognitive ability, technical MCQs, and a coding section. Section names/counts vary by drive cycle."),
        ("Communication Round", "~10-15 minutes", "Voice & accent / written communication assessment."),
        ("Technical + HR Interview", "varies", "Core CS fundamentals, resume/projects, and HR fitment questions."),
    ],
    topics=[
        (0, "Quantitative & logical aptitude", 4), (0, "Basic coding (arrays, strings, loops)", 4),
        (1, "Verbal & written communication", 3), (2, "DSA + core CS subjects + HR basics", 5),
    ],
)

add_starter_company(
    name="Cognizant (CTS)", slug="cognizant",
    roles_hiring="GenC / GenC Elevate / GenC Next",
    eligibility="Check current Cognizant GenC drive notification for CGPA/backlog criteria",
    ctc="Varies by GenC track (GenC / Elevate / Next) - check current drive notification",
    about=(
        "Cognizant hires via the GenC program, with tracks (GenC, Elevate, Next) that differ in role depth "
        "and CTC. Typically an aptitude + coding online assessment followed by technical and HR interviews."
    ),
    rounds=[
        ("Online Assessment", "varies by drive", "Aptitude, verbal reasoning and a coding section."),
        ("Technical + HR Interview", "varies", "Core CS fundamentals, coding walkthrough, and HR fitment."),
    ],
    topics=[
        (0, "Quantitative & logical aptitude", 4), (0, "Coding (DSA basics)", 5),
        (1, "DBMS, OOPs, OS fundamentals", 4), (1, "Resume & projects", 4),
    ],
)

add_starter_company(
    name="Capgemini", slug="capgemini",
    roles_hiring="Analyst / Associate Analyst / Senior Analyst",
    eligibility="Check current Capgemini drive notification for CGPA/backlog criteria",
    ctc="Varies by role band - check current drive notification",
    about=(
        "Capgemini's process (the 'Pseudo Coding Game' / PCET-style assessment) usually combines aptitude, "
        "pseudocode-based logic questions, and English communication, followed by technical and HR interviews."
    ),
    rounds=[
        ("Online Assessment (Game-based + Aptitude)", "varies by drive",
         "A game-based cognitive assessment plus pseudocode/logic and English sections. Confirm the exact "
         "structure with the current drive notification."),
        ("Technical + HR Interview", "varies", "Core CS fundamentals, coding logic, and HR fitment."),
    ],
    topics=[(0, "Pseudocode / logical reasoning", 5), (0, "English comprehension", 3), (1, "DSA + core CS subjects", 5)],
)

add_starter_company(
    name="HCLTech", slug="hcltech",
    roles_hiring="Graduate Engineer Trainee (GET) / Hiring for Talent Pipeline (HFTP)",
    eligibility="Check current HCLTech drive notification for CGPA/backlog criteria",
    ctc="Varies by role band - check current drive notification",
    about=(
        "HCLTech's GET/HFTP hiring typically includes an aptitude + technical online assessment, followed by "
        "technical and HR interviews. Some drives include an additional coding round for specific tracks."
    ),
    rounds=[
        ("Online Assessment", "varies by drive", "Aptitude, verbal, and basic technical/coding MCQs."),
        ("Technical + HR Interview", "varies", "Core CS fundamentals, resume/projects, and HR fitment."),
    ],
    topics=[(0, "Quantitative & logical aptitude", 4), (0, "Basic coding & technical MCQs", 4), (1, "DSA + core CS subjects", 4)],
)

add_starter_company(
    name="Tech Mahindra", slug="tech-mahindra",
    roles_hiring="Associate Software Engineer / Graduate Engineer Trainee",
    eligibility="Check current Tech Mahindra drive notification for CGPA/backlog criteria",
    ctc="Varies by role band - check current drive notification",
    about=(
        "Tech Mahindra's TechM NQT-style hiring usually includes an aptitude + coding online assessment, "
        "followed by technical and HR interviews. Confirm exact sections with your placement cell."
    ),
    rounds=[
        ("Online Assessment", "varies by drive", "Aptitude, verbal reasoning and a basic coding section."),
        ("Technical + HR Interview", "varies", "Core CS fundamentals, coding, and HR fitment."),
    ],
    topics=[(0, "Quantitative & logical aptitude", 4), (0, "Basic coding (arrays, strings, loops)", 4), (1, "DSA + core CS subjects", 4)],
)

add_starter_company(
    name="LTIMindtree", slug="ltimindtree",
    roles_hiring="Graduate Engineer Trainee (GET) / Management Trainee",
    eligibility="Check current LTIMindtree drive notification for CGPA/backlog criteria",
    ctc="Varies by role band - check current drive notification",
    about=(
        "LTIMindtree's GET hiring typically includes an aptitude + coding online assessment followed by "
        "technical and HR interviews. This entry is a lighter starting template - add verified details as "
        "drives happen."
    ),
    rounds=[("Online Assessment", "varies by drive", "Aptitude, verbal reasoning and a coding section.")],
    topics=[(0, "Quantitative & logical aptitude", 4), (0, "Basic coding (DSA fundamentals)", 4)],
)

add_starter_company(
    name="Zoho", slug="zoho",
    roles_hiring="Member of Technical Staff (MTS) / Developer",
    eligibility="Zoho often hires directly after its own multi-stage written test, sometimes independent of CGPA cutoffs - check current drive notification",
    ctc="Check current drive notification",
    about=(
        "Zoho's hiring is known for being unusually rigorous and distinct from typical service-based company "
        "drives - multiple written rounds (aptitude, C programming output-prediction, puzzles) followed by "
        "several technical interviews testing strong fundamentals and problem-solving, not rote patterns."
    ),
    rounds=[
        ("Written Test (Aptitude + C output + puzzles)", "varies by drive",
         "Commonly reported to include tricky C program output-prediction questions, aptitude, and logical "
         "puzzles - harder and less predictable than typical service-based company tests."),
        ("Multiple Technical Interviews", "varies",
         "Several rounds probing CS fundamentals, DSA, and genuine problem-solving ability in depth."),
    ],
    topics=[
        (0, "C programming output-prediction & pointers", 5), (0, "Logical puzzles", 4),
        (1, "DSA (strong fundamentals expected)", 5), (1, "OS, DBMS, CN fundamentals", 4),
    ],
)

add_starter_company(
    name="Amazon", slug="amazon",
    roles_hiring="SDE-1 (Software Development Engineer)",
    eligibility="Strong DSA/CS fundamentals expected; check current drive notification for CGPA/branch eligibility",
    ctc="Significantly higher than typical service-based companies - check current drive notification for exact figures",
    about=(
        "Amazon's SDE hiring for campus drives typically includes an Online Assessment (2 DSA coding problems "
        "+ work-simulation/behavioral sections referencing Amazon's Leadership Principles), followed by "
        "multiple technical interviews and a 'bar raiser' round. Expect a meaningfully higher difficulty bar "
        "than service-based company drives."
    ),
    rounds=[
        ("Online Assessment", "~90 minutes",
         "Typically 2 DSA coding problems (medium-hard) plus a work-style/behavioral simulation section."),
        ("Technical Interviews (multiple rounds)", "45-60 minutes each",
         "DSA problem-solving on a shared doc/whiteboard, plus Leadership Principles-based behavioral "
         "questions in most rounds."),
    ],
    topics=[
        (0, "DSA - arrays, strings, trees, graphs, DP (medium-hard)", 5),
        (0, "Time/space complexity analysis", 4),
        (1, "System design basics (for some roles)", 3),
        (1, "Amazon Leadership Principles - STAR-format behavioral stories", 5),
    ],
)

add_starter_company(
    name="Deloitte", slug="deloitte",
    roles_hiring="Analyst / Consultant (Technology/Consulting tracks)",
    eligibility="Check current Deloitte drive notification for CGPA/backlog criteria",
    ctc="Varies by track (Technology vs Consulting) - check current drive notification",
    about=(
        "Deloitte's campus hiring varies by track (Technology vs Consulting) but commonly includes an online "
        "assessment (aptitude + reasoning, sometimes coding for tech tracks) followed by case-study/group "
        "discussion and interview rounds."
    ),
    rounds=[
        ("Online Assessment", "varies by drive", "Aptitude, verbal reasoning, and data interpretation; coding for tech tracks."),
        ("Group Discussion / Case Study", "varies", "Common for consulting-track hiring; structured problem-solving discussion."),
        ("Interview Rounds", "varies", "Technical (for tech track) and HR/fitment interviews."),
    ],
    topics=[
        (0, "Quantitative aptitude & data interpretation", 4), (1, "Case-study / structured problem-solving", 4),
        (2, "Resume, projects & HR fitment", 4),
    ],
)

add_starter_company(
    name="IBM", slug="ibm",
    roles_hiring="Application Developer / Associate System Engineer",
    eligibility="Check current IBM drive notification for CGPA/backlog criteria",
    ctc="Varies by role band - check current drive notification",
    about=(
        "IBM's campus hiring typically includes an online assessment (aptitude, verbal, and coding/pseudocode) "
        "followed by technical and HR interviews. This entry is a lighter starting template."
    ),
    rounds=[("Online Assessment", "varies by drive", "Aptitude, verbal reasoning and a coding/pseudocode section.")],
    topics=[(0, "Quantitative & logical aptitude", 4), (0, "Basic coding (DSA fundamentals)", 4)],
)

add_starter_company(
    name="Mphasis", slug="mphasis",
    roles_hiring="Graduate Trainee Engineer",
    eligibility="Check current Mphasis drive notification for CGPA/backlog criteria",
    ctc="Varies by role band - check current drive notification",
    about=(
        "Mphasis campus hiring typically includes an online aptitude + coding assessment followed by "
        "technical and HR interviews. This entry is a lighter starting template - add verified details as "
        "drives happen."
    ),
    rounds=[("Online Assessment", "varies by drive", "Aptitude and basic coding questions.")],
    topics=[(0, "Quantitative aptitude", 4), (0, "Basic coding (arrays, strings, loops)", 4)],
)

db.close()
print("Seed complete.")
