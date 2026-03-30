#!/usr/bin/env python3
"""
NUS MBA English Speaking Program
================================
A 24-week intensive English speaking practice program designed
to prepare Japanese speakers for NUS MBA.

Features:
- Spaced repetition vocabulary learning
- MBA case discussion practice
- Presentation & fluency exercises
- Progress tracking
"""

import json
import os
import random
import datetime
import hashlib
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
PROGRESS_FILE = BASE_DIR / "progress.json"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def load_json(filename):
    with open(DATA_DIR / filename, encoding="utf-8") as f:
        return json.load(f)


def load_progress():
    if PROGRESS_FILE.exists():
        with open(PROGRESS_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {
        "start_date": str(datetime.date.today()),
        "days_practiced": 0,
        "last_practice_date": None,
        "vocabulary": {},
        "completed_topics": [],
        "presentation_count": 0,
        "streak": 0,
        "total_practice_minutes": 0,
        "weekly_scores": {},
    }


def save_progress(progress):
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(progress, f, indent=2, ensure_ascii=False)


def get_current_week(progress):
    start = datetime.date.fromisoformat(progress["start_date"])
    today = datetime.date.today()
    week = (today - start).days // 7 + 1
    return min(max(week, 1), 24)


def term_key(term):
    return hashlib.md5(term.encode()).hexdigest()[:8]


def update_streak(progress):
    today = str(datetime.date.today())
    yesterday = str(datetime.date.today() - datetime.timedelta(days=1))
    if progress["last_practice_date"] == yesterday:
        progress["streak"] += 1
    elif progress["last_practice_date"] != today:
        progress["streak"] = 1
    progress["last_practice_date"] = today
    progress["days_practiced"] += 1


def get_week_range_key(week):
    if week <= 4:
        return "week_1_4"
    elif week <= 8:
        return "week_5_8"
    elif week <= 12:
        return "week_9_12"
    elif week <= 16:
        return "week_13_16"
    elif week <= 20:
        return "week_17_20"
    else:
        return "week_21_24"


# ---------------------------------------------------------------------------
# Spaced Repetition
# ---------------------------------------------------------------------------

def get_srs_interval(level):
    """Return days until next review based on SRS level."""
    intervals = {0: 0, 1: 1, 2: 3, 3: 7, 4: 14, 5: 30, 6: 60}
    return intervals.get(level, 60)


def get_due_vocabulary(progress, vocab_data, current_week):
    """Get vocabulary items due for review."""
    today = datetime.date.today()
    due_items = []
    week_key = get_week_range_key(current_week)

    # Also include previous weeks for review
    all_week_keys = []
    for w in range(1, current_week + 1):
        wk = get_week_range_key(w)
        if wk not in all_week_keys:
            all_week_keys.append(wk)

    for wk in all_week_keys:
        if wk not in vocab_data:
            continue
        for category, terms in vocab_data[wk]["categories"].items():
            for item in terms:
                tk = term_key(item["term"])
                if tk not in progress["vocabulary"]:
                    progress["vocabulary"][tk] = {
                        "term": item["term"],
                        "level": 0,
                        "next_review": str(today),
                    }
                entry = progress["vocabulary"][tk]
                next_review = datetime.date.fromisoformat(entry["next_review"])
                if next_review <= today:
                    due_items.append({**item, "_key": tk, "_level": entry["level"]})

    return due_items


# ---------------------------------------------------------------------------
# Display helpers (plain text, no dependencies)
# ---------------------------------------------------------------------------

def print_header(title):
    width = 60
    print("\n" + "=" * width)
    print(f"  {title}")
    print("=" * width)


def print_box(text):
    lines = text.split("\n")
    width = max(len(l) for l in lines) + 4
    print("+" + "-" * width + "+")
    for line in lines:
        print(f"| {line:<{width - 2}} |")
    print("+" + "-" * width + "+")


def print_progress_bar(current, total, width=30):
    filled = int(width * current / total) if total > 0 else 0
    bar = "█" * filled + "░" * (width - filled)
    pct = (current / total * 100) if total > 0 else 0
    print(f"  [{bar}] {pct:.0f}% ({current}/{total})")


# ---------------------------------------------------------------------------
# Modules
# ---------------------------------------------------------------------------

def module_dashboard(progress, vocab_data):
    current_week = get_current_week(progress)
    week_key = get_week_range_key(current_week)

    clear_screen()
    print_header("NUS MBA English Speaking Program")
    print(f"\n  Week {current_week}/24 | "
          f"Day {progress['days_practiced']} | "
          f"Streak: {progress['streak']} days")

    # Overall progress
    print(f"\n  Phase: {vocab_data.get(week_key, {}).get('title', 'Review')}")
    print(f"  Total practice: ~{progress['total_practice_minutes']} minutes")
    print(f"  Presentations delivered: {progress['presentation_count']}")

    # Vocabulary mastery
    total_vocab = len(progress["vocabulary"])
    mastered = sum(1 for v in progress["vocabulary"].values() if v["level"] >= 4)
    learning = sum(1 for v in progress["vocabulary"].values() if 0 < v["level"] < 4)
    new = sum(1 for v in progress["vocabulary"].values() if v["level"] == 0)

    print(f"\n  Vocabulary Progress:")
    if total_vocab > 0:
        print_progress_bar(mastered, total_vocab)
        print(f"    Mastered: {mastered} | Learning: {learning} | New: {new}")
    else:
        print("    Start vocabulary practice to see progress!")

    # Week schedule
    print(f"\n  Today's Recommended Schedule:")
    print(f"    Morning  (10 min) : Warm-up & Pronunciation")
    print(f"    Lunch    (15 min) : Listening & Discussion")
    print(f"    Evening  (20 min) : Presentation & Review")
    print()


def module_vocabulary(progress, vocab_data):
    current_week = get_current_week(progress)
    due_items = get_due_vocabulary(progress, vocab_data, current_week)

    if not due_items:
        print("\n  No vocabulary due for review today! Great job!")
        input("\n  Press Enter to continue...")
        return

    # Sort: new items first, then by level
    due_items.sort(key=lambda x: x["_level"])

    # Limit session to 15 items
    session_items = due_items[:15]

    print_header(f"Vocabulary Practice ({len(session_items)} items due)")
    print("  For each word: rate your knowledge 1-4")
    print("  1=Don't know  2=Vague  3=Know it  4=Easy\n")

    correct = 0
    for i, item in enumerate(session_items, 1):
        print(f"\n  [{i}/{len(session_items)}] {item['term']}")
        input("  (Think of the definition, then press Enter to reveal)")
        print(f"\n  Definition: {item['definition']}")
        print(f"  Example:    \"{item['example']}\"")

        while True:
            try:
                score = int(input("\n  Your rating (1-4): "))
                if 1 <= score <= 4:
                    break
            except ValueError:
                pass
            print("  Please enter 1, 2, 3, or 4.")

        # Update SRS
        tk = item["_key"]
        entry = progress["vocabulary"][tk]
        if score >= 3:
            entry["level"] = min(entry["level"] + 1, 6)
            correct += 1
        elif score == 1:
            entry["level"] = max(entry["level"] - 1, 0)

        interval = get_srs_interval(entry["level"])
        entry["next_review"] = str(
            datetime.date.today() + datetime.timedelta(days=interval)
        )

    print(f"\n  Session complete! {correct}/{len(session_items)} known")
    progress["total_practice_minutes"] += 10
    save_progress(progress)
    input("\n  Press Enter to continue...")


def module_discussion(progress):
    topics_data = load_json("discussion_topics.json")
    current_week = get_current_week(progress)

    # Find appropriate level
    available = []
    for section in topics_data["case_discussions"]:
        week_range = section["week_range"]
        start, end = map(int, week_range.split("-"))
        if current_week >= start:
            available.extend(section["topics"])

    if not available:
        print("\n  No discussion topics available yet.")
        input("\n  Press Enter to continue...")
        return

    topic = random.choice(available)

    clear_screen()
    print_header("Case Discussion Practice")
    print(f"\n  Topic: {topic['title']}")
    print(f"\n  Context:")
    # Wrap text manually
    context = topic["context"]
    words = context.split()
    line = "  "
    for word in words:
        if len(line) + len(word) + 1 > 70:
            print(line)
            line = "  " + word
        else:
            line += " " + word if line.strip() else "  " + word
    if line.strip():
        print(line)

    print(f"\n  Key Vocabulary: {', '.join(topic['key_vocabulary'])}")

    print(f"\n  Discussion Prompts:")
    for j, prompt in enumerate(topic["discussion_prompts"], 1):
        print(f"    {j}. {prompt}")

    print("\n  " + "-" * 50)
    print("  INSTRUCTIONS:")
    print("  1. Pick a prompt and speak your answer aloud for 2-3 minutes")
    print("  2. Try to use the key vocabulary naturally")
    print("  3. Record yourself if possible")
    print("  4. Listen back and note filler words (um, uh, like)")
    print("  5. Try again with improved fluency")

    input("\n  Press Enter when you've finished practicing...")

    # Self-assessment
    print("\n  Self-Assessment:")
    print("  Rate yourself on each dimension (1-5):")
    dimensions = ["Fluency (smooth delivery)", "Vocabulary usage",
                   "Argument structure", "Confidence"]
    scores = []
    for dim in dimensions:
        while True:
            try:
                s = int(input(f"    {dim}: "))
                if 1 <= s <= 5:
                    scores.append(s)
                    break
            except ValueError:
                pass
            print("    Please enter 1-5.")

    avg = sum(scores) / len(scores)
    print(f"\n  Average score: {avg:.1f}/5.0")

    if topic["title"] not in progress["completed_topics"]:
        progress["completed_topics"].append(topic["title"])

    progress["total_practice_minutes"] += 20
    save_progress(progress)
    input("\n  Press Enter to continue...")


def module_presentation(progress):
    exercises = load_json("speaking_exercises.json")
    current_week = get_current_week(progress)

    clear_screen()
    print_header("Presentation Practice")

    # Choose exercise type based on week
    if current_week <= 8:
        print("\n  Today's Exercise: 2-Minute Summary")
        print("  " + "-" * 40)
        prompt = random.choice(
            exercises["fluency_builders"]["opinion_starters"]
        )
        daily = random.choice(
            load_json("discussion_topics.json")["daily_speaking_prompts"]
        )
        print(f"\n  Topic: {daily}")
        print(f"\n  Start with: \"{prompt}\"")
        print(f"\n  Time limit: 2 minutes")
        target_time = 2
    elif current_week <= 16:
        print("\n  Today's Exercise: 3-Minute Business Pitch")
        print("  " + "-" * 40)
        topics = [
            "Pitch a new product for the Singapore market",
            "Present a market analysis of Southeast Asian e-commerce",
            "Recommend a growth strategy for a struggling retail chain",
            "Propose a digital transformation plan for a traditional bank",
            "Present the case for investing in renewable energy in ASEAN",
        ]
        print(f"\n  Topic: {random.choice(topics)}")
        print(f"\n  Structure your presentation:")
        print(f"    1. Hook / Opening (20 seconds)")
        print(f"    2. Problem / Opportunity (40 seconds)")
        print(f"    3. Solution / Recommendation (60 seconds)")
        print(f"    4. Evidence / Data (30 seconds)")
        print(f"    5. Call to Action (10 seconds)")
        print(f"\n  Time limit: 3 minutes")
        target_time = 3
    else:
        print("\n  Today's Exercise: 5-Minute Executive Presentation")
        print("  " + "-" * 40)
        topics = [
            "Present your startup's Series A pitch to investors",
            "Deliver a quarterly business review to the board",
            "Present a post-merger integration plan",
            "Propose an international expansion strategy to the C-suite",
            "Present a crisis management plan for a product recall",
        ]
        print(f"\n  Topic: {random.choice(topics)}")
        print(f"\n  Include:")
        print(f"    - Executive summary")
        print(f"    - Data-driven arguments")
        print(f"    - Handling of anticipated objections")
        print(f"    - Clear next steps")
        print(f"\n  Time limit: 5 minutes")
        target_time = 5

    # Useful phrases
    print(f"\n  Useful Phrases:")
    phrases = exercises["fluency_builders"]
    all_phrases = (
        phrases["opinion_starters"][:3]
        + phrases["summarizing"][:2]
    )
    for phrase in all_phrases:
        print(f"    - {phrase}")

    input(f"\n  Press Enter to start your {target_time}-minute timer...")
    print(f"\n  GO! Speak for {target_time} minutes.")
    print(f"  (Recording yourself is highly recommended)")

    input(f"\n  Press Enter when done...")

    # Self-assessment
    print("\n  Self-Assessment:")
    criteria = [
        "Clear structure and organization",
        "Confident delivery and eye contact",
        "Effective use of data and examples",
        "Smooth transitions between sections",
        "Strong opening and closing",
    ]
    total = 0
    for c in criteria:
        while True:
            try:
                s = int(input(f"    {c} (1-5): "))
                if 1 <= s <= 5:
                    total += s
                    break
            except ValueError:
                pass
            print("    Please enter 1-5.")

    avg = total / len(criteria)
    print(f"\n  Presentation score: {avg:.1f}/5.0")

    progress["presentation_count"] += 1
    progress["total_practice_minutes"] += target_time + 5
    save_progress(progress)

    if avg < 3:
        print("\n  Tip: Try practicing in front of a mirror.")
        print("  Focus on reducing filler words and speaking slowly.")
    elif avg < 4:
        print("\n  Good progress! Try recording and reviewing.")
        print("  Focus on transitions and emphasis.")
    else:
        print("\n  Excellent! You're presentation-ready.")
        print("  Challenge: Try presenting to a friend or study partner.")

    input("\n  Press Enter to continue...")


def module_pronunciation(progress):
    exercises = load_json("speaking_exercises.json")

    clear_screen()
    print_header("Pronunciation & Fluency Drill")

    # Tongue twisters
    print("\n  [1] Tongue Twisters (say each 3 times, getting faster)")
    print("  " + "-" * 50)
    twisters = random.sample(
        exercises["pronunciation_drills"]["business_tongue_twisters"],
        min(3, len(exercises["pronunciation_drills"]["business_tongue_twisters"])),
    )
    for i, tw in enumerate(twisters, 1):
        print(f"\n  {i}. \"{tw}\"")
        input("     Press Enter after saying it 3 times...")

    # Commonly mispronounced words
    print("\n\n  [2] Pronunciation Check")
    print("  " + "-" * 50)
    words = random.sample(
        exercises["pronunciation_drills"]["commonly_mispronounced"],
        min(5, len(exercises["pronunciation_drills"]["commonly_mispronounced"])),
    )
    for w in words:
        print(f"\n  Word: {w['word']}")
        input("  Try saying it, then press Enter to check...")
        print(f"  Correct: {w['phonetic']}")
        print(f"  Tip: {w['tip']}")

    # Fluency phrases
    print("\n\n  [3] Fluency Builder")
    print("  " + "-" * 50)
    print("  Practice these phrases in context:")
    categories = [
        ("Agreeing", "agreeing_phrases"),
        ("Disagreeing politely", "disagreeing_politely"),
        ("Asking for clarification", "asking_for_clarification"),
    ]
    cat_name, cat_key = random.choice(categories)
    phrases = random.sample(
        exercises["fluency_builders"][cat_key],
        min(3, len(exercises["fluency_builders"][cat_key])),
    )
    print(f"\n  Category: {cat_name}")
    for phrase in phrases:
        print(f"    - \"{phrase}\"")
    print("\n  Exercise: Use each phrase in a sentence about a business topic.")
    input("  Press Enter when done...")

    progress["total_practice_minutes"] += 10
    save_progress(progress)
    input("\n  Press Enter to continue...")


def module_daily_routine(progress):
    exercises = load_json("speaking_exercises.json")
    daily = exercises["daily_exercises"]

    clear_screen()
    print_header("Today's Practice Routine (45 min total)")

    sections = [
        ("morning_warmup", "Morning Warm-up"),
        ("lunch_practice", "Lunch Practice"),
        ("evening_session", "Evening Session"),
    ]

    for key, name in sections:
        section = daily[key]
        print(f"\n  {name} ({section['duration_minutes']} minutes)")
        print("  " + "-" * 40)
        for i, step in enumerate(section["steps"], 1):
            print(f"    {i}. {step}")

    print("\n  Recommended Resources:")
    print("    - BBC Business Daily podcast")
    print("    - HBR IdeaCast podcast")
    print("    - Financial Times (ft.com)")
    print("    - Bloomberg (bloomberg.com)")
    print("    - The Economist podcast")

    input("\n  Press Enter to continue...")


def module_weekly_plan(progress, vocab_data):
    current_week = get_current_week(progress)
    week_key = get_week_range_key(current_week)

    clear_screen()
    print_header(f"Week {current_week} Study Plan")

    phase_title = vocab_data.get(week_key, {}).get("title", "Review & Integration")
    print(f"\n  Phase: {phase_title}")

    # Weekly schedule
    schedule = {
        1: ("Vocabulary + Pronunciation", "New words + tongue twisters"),
        2: ("Case Discussion", "Practice discussing a case study"),
        3: ("Vocabulary Review + Fluency", "SRS review + fluency phrases"),
        4: ("Presentation Practice", "Prepare and deliver a short talk"),
        5: ("Case Discussion + Debate", "Discuss and argue both sides"),
        6: ("Vocabulary + Listening", "Review words + listen to podcast"),
        7: ("Weekly Review + Mock Session", "Review all week's learning"),
    }

    print(f"\n  Daily Schedule:")
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    for i, day in enumerate(days, 1):
        focus, detail = schedule[i]
        print(f"    {day}: {focus}")
        print(f"         -> {detail}")

    # Milestones
    milestones = {
        4: "Can introduce yourself and discuss basic business topics",
        8: "Can participate in case study discussions with structure",
        12: "Can lead a discussion and negotiate effectively",
        16: "Can deliver confident presentations and handle Q&A",
        20: "Can discuss complex global business topics fluently",
        24: "MBA-ready: comfortable in all business English scenarios",
    }

    print(f"\n  Milestones:")
    for week_num, milestone in milestones.items():
        status = "Done" if current_week > week_num else (
            ">> NOW" if current_week >= week_num - 3 else "..."
        )
        marker = "[x]" if current_week > week_num else (
            "[>]" if status == ">> NOW" else "[ ]"
        )
        print(f"    {marker} Week {week_num:2d}: {milestone}")

    input("\n  Press Enter to continue...")


# ---------------------------------------------------------------------------
# Main Menu
# ---------------------------------------------------------------------------

def main():
    vocab_data = load_json("vocabulary.json")
    progress = load_progress()
    update_streak(progress)
    save_progress(progress)

    while True:
        clear_screen()
        module_dashboard(progress, vocab_data)

        print("  Menu:")
        print("  " + "-" * 30)
        print("  1. Vocabulary Practice (SRS)")
        print("  2. Case Discussion")
        print("  3. Presentation Practice")
        print("  4. Pronunciation & Fluency")
        print("  5. Daily Routine Guide")
        print("  6. Weekly Study Plan")
        print("  7. Reset Progress")
        print("  0. Exit")
        print()

        choice = input("  Select (0-7): ").strip()

        if choice == "1":
            module_vocabulary(progress, vocab_data)
        elif choice == "2":
            module_discussion(progress)
        elif choice == "3":
            module_presentation(progress)
        elif choice == "4":
            module_pronunciation(progress)
        elif choice == "5":
            module_daily_routine(progress)
        elif choice == "6":
            module_weekly_plan(progress, vocab_data)
        elif choice == "7":
            confirm = input("  Reset all progress? (yes/no): ")
            if confirm.lower() == "yes":
                progress = load_progress.__wrapped__() if hasattr(load_progress, '__wrapped__') else {
                    "start_date": str(datetime.date.today()),
                    "days_practiced": 0,
                    "last_practice_date": None,
                    "vocabulary": {},
                    "completed_topics": [],
                    "presentation_count": 0,
                    "streak": 0,
                    "total_practice_minutes": 0,
                    "weekly_scores": {},
                }
                save_progress(progress)
                print("  Progress reset!")
                input("  Press Enter to continue...")
        elif choice == "0":
            print("\n  Keep practicing! Consistency is key.")
            print("  See you tomorrow!\n")
            break


if __name__ == "__main__":
    main()
