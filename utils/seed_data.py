"""Seed the database with curated resources and a realistic demo community.

Every URL in RESOURCES points at a real, currently-operating organization
or program. A few sites return 403/402 to non-browser requests but load
normally in a real browser; those are still considered real.
"""

from datetime import datetime, timedelta

from models import db
from models.user import User
from models.wellness import Resource
from models.post import Post, Comment


# ---------------------------------------------------------------------------
# Resources — real organizations only
# ---------------------------------------------------------------------------

RESOURCES = [
    # Crisis hotlines — always shown first, red-flagged
    {
        "title": "988 Suicide & Crisis Lifeline",
        "description": "Free, confidential 24/7 support across the United States. Call or text 988 — a trained counselor will pick up.",
        "url": "https://988lifeline.org",
        "category": "hotline",
        "audience": "United States · anyone in distress",
        "is_crisis": True,
    },
    {
        "title": "Crisis Text Line",
        "description": "Text HOME to 741741 to reach a volunteer crisis counselor. Available in the US, Canada, UK, and Ireland.",
        "url": "https://www.crisistextline.org",
        "category": "hotline",
        "audience": "US · CA · UK · IE",
        "is_crisis": True,
    },
    {
        "title": "Find A Helpline",
        "description": "Free directory of crisis helplines across more than 30 countries. Filter by topic, age, and language.",
        "url": "https://findahelpline.com",
        "category": "hotline",
        "audience": "Global",
        "is_crisis": True,
    },
    {
        "title": "SAMHSA National Helpline",
        "description": "Free, confidential, 24/7 treatment referral and information service (in English and Spanish) for substance use and mental health.",
        "url": "https://www.samhsa.gov/find-help/national-helpline",
        "category": "hotline",
        "audience": "United States",
        "is_crisis": True,
    },
    {
        "title": "NAMI HelpLine",
        "description": "The National Alliance on Mental Illness offers information, referrals, and support Monday–Friday. Call 1-800-950-6264 or text 'HELPLINE' to 62640.",
        "url": "https://www.nami.org/help",
        "category": "hotline",
        "audience": "United States",
        "is_crisis": False,
    },

    # Articles / information
    {
        "title": "WHO — Mental Health",
        "description": "The World Health Organization's hub for mental health fact sheets, policy guidance, and global statistics.",
        "url": "https://www.who.int/health-topics/mental-health",
        "category": "article",
        "audience": "Global · all audiences",
        "is_crisis": False,
    },
    {
        "title": "NIMH — Mental Health Information",
        "description": "The US National Institute of Mental Health publishes evidence-based articles on conditions, treatments, and where to find help.",
        "url": "https://www.nimh.nih.gov/health/topics",
        "category": "article",
        "audience": "United States · researchers + public",
        "is_crisis": False,
    },
    {
        "title": "NHS — Every Mind Matters",
        "description": "The UK's National Health Service mental wellbeing site, with self-assessment tools and personalised tips.",
        "url": "https://www.nhs.uk/mental-health/",
        "category": "article",
        "audience": "United Kingdom",
        "is_crisis": False,
    },
    {
        "title": "Mind (UK)",
        "description": "Tips, information and support for mental health — including an advice line, advocacy, and local services.",
        "url": "https://www.mind.org.uk",
        "category": "article",
        "audience": "United Kingdom",
        "is_crisis": False,
    },
    {
        "title": "Mental Health Foundation",
        "description": "UK charity publishing research-backed guides on sleep, anxiety, loneliness, and resilience.",
        "url": "https://www.mentalhealth.org.uk",
        "category": "article",
        "audience": "Global · UK focus",
        "is_crisis": False,
    },
    {
        "title": "Verywell Mind",
        "description": "Accessible, clinically reviewed articles on mental health conditions, relationships, and self-care.",
        "url": "https://www.verywellmind.com",
        "category": "article",
        "audience": "Global · general public",
        "is_crisis": False,
    },

    # Apps
    {
        "title": "Headspace",
        "description": "Guided meditation, sleep, and focus exercises from one of the most established mindfulness apps.",
        "url": "https://www.headspace.com",
        "category": "app",
        "audience": "Adults · teens",
        "is_crisis": False,
    },
    {
        "title": "Calm",
        "description": "Sleep stories, breathing programs, and meditation sessions. Includes content for kids and families.",
        "url": "https://www.calm.com",
        "category": "app",
        "audience": "Adults · kids · families",
        "is_crisis": False,
    },
    {
        "title": "Insight Timer",
        "description": "The largest free meditation library in the world, with courses, talks, and a supportive community.",
        "url": "https://insighttimer.com",
        "category": "app",
        "audience": "Global · all levels",
        "is_crisis": False,
    },
    {
        "title": "7 Cups",
        "description": "Connect with trained listeners for free emotional support, or paid chat therapy with licensed therapists.",
        "url": "https://www.7cups.com",
        "category": "app",
        "audience": "Anyone seeking peer support",
        "is_crisis": False,
    },
    {
        "title": "TalkLife",
        "description": "Peer support network with trained listeners — used by over 4 million people to talk through tough moments.",
        "url": "https://www.talklife.com",
        "category": "app",
        "audience": "Teens · young adults",
        "is_crisis": False,
    },

    # Self-help guides — internal, no external link needed
    {
        "title": "Box Breathing 4-4-4-4",
        "description": "Inhale for 4 seconds, hold for 4, exhale for 4, hold for 4. Repeat four cycles to calm the nervous system before stressful moments.",
        "url": None,
        "category": "guide",
        "audience": "Everyone",
        "is_crisis": False,
    },
    {
        "title": "5-4-3-2-1 Grounding Exercise",
        "description": "Notice 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell, and 1 you can taste. Helpful during panic or dissociation.",
        "url": None,
        "category": "guide",
        "audience": "Panic · dissociation · anxiety",
        "is_crisis": False,
    },
    {
        "title": "Progressive Muscle Relaxation",
        "description": "Tense and then slowly release each muscle group from your toes to your head. Lower physical tension often lowers mental tension with it.",
        "url": None,
        "category": "guide",
        "audience": "Everyone · bedtime use",
        "is_crisis": False,
    },
    {
        "title": "Psychology Tools",
        "description": "Free information sheets on CBT, ACT, DBT and other evidence-based approaches — written by clinical psychologists for clients.",
        "url": "https://www.psychologytools.com",
        "category": "guide",
        "audience": "Adults · guided self-help",
        "is_crisis": False,
    },
]


# ---------------------------------------------------------------------------
# Demo community
# ---------------------------------------------------------------------------

DEMO_USERS = [
    {
        "username": "wellness_guide",
        "email": "guide@medconnect.local",
        "password": "Welc0me!",
        "is_anonymous": False,
    },
    {
        "username": "calm_seeker",
        "email": "seeker@medconnect.local",
        "password": "Welc0me!",
        "is_anonymous": False,
    },
    {
        "username": "hopeful_journey",
        "email": "hopeful@medconnect.local",
        "password": "Welc0me!",
        "is_anonymous": False,
    },
    {
        "username": "steady_friend",
        "email": "steady@medconnect.local",
        "password": "Welc0me!",
        "is_anonymous": False,
    },
]


# (post fields, list of comments). Comments list of (author_username or None for anon, body).
DEMO_POSTS = [
    {
        "title": "Welcome — and a few ground rules for our space",
        "body": (
            "Hi everyone — I'm one of the moderators here. A few reminders so this stays a safe, useful space:\n\n"
            "• Be kind. We're all carrying things other people can't see.\n"
            "• Posts can be anonymous — your choice.\n"
            "• Crisis situations need a human hotline, not a forum reply. The Crisis Help page lists 24/7 lines.\n"
            "• No medical advice. We share what helps us, not what a doctor would prescribe.\n\n"
            "Look forward to reading your stories."
        ),
        "category": "general",
        "anonymous": False,
        "author": "wellness_guide",
        "comments": [
            ("calm_seeker", "Thank you for the warm welcome. Glad this place exists."),
            ("steady_friend", "Pinned. Thank you for setting the tone."),
        ],
    },
    {
        "title": "Stuck in a thought loop — does anyone else get this?",
        "body": (
            "Lately I keep getting caught in the same kind of spiral at night: replaying a conversation from two "
            "years ago, convincing myself I ruined something. By the time I notice I've been doing it for an hour, "
            "I'm exhausted and behind on sleep.\n\n"
            "I know rationally there's nothing I can do about it now, but the loop keeps pulling me back. "
            "Anyone have something that helps interrupt it?"
        ),
        "category": "anxiety",
        "anonymous": True,
        "author": "calm_seeker",
        "comments": [
            ("hopeful_journey", "Yes. The thing that works best for me is naming what I'm doing out loud — literally saying 'this is a thought loop' — and then going to do something physical (wash dishes, fold laundry) so my hands are busy. It breaks the spell after a few minutes."),
            ("steady_friend", "Same boat. A therapist once told me: 'you don't have to believe every thought you think.' I wrote it on a sticky note by my bed."),
            (None, "Thank you for asking this — I thought I was the only one. Saving the sticky-note idea."),
        ],
    },
    {
        "title": "One month sober today. A few honest notes.",
        "body": (
            "Thirty-one days without alcohol. I don't want to make a big deal of it because honestly some days have been rough. "
            "But I noticed something this week: my mood tracker has fewer 4/10 days than any month in the last two years. "
            "That's not nothing.\n\n"
            "What helped: the Headspace sleep meditations at 11pm, and a glass of fizzy water with lemon in the evenings so "
            "my hands have something to do. That's the entire toolkit. Sometimes it really is the small things."
        ),
        "category": "success-stories",
        "anonymous": False,
        "author": "hopeful_journey",
        "comments": [
            ("wellness_guide", "This is wonderful. The small things line is so true — thank you for sharing it."),
            ("steady_friend", "Congratulations. One month is real, even on the rough days."),
            ("calm_seeker", "The fizzy water thing is genius. Stealing it."),
        ],
    },
    {
        "title": "How do you talk to family about depression?",
        "body": (
            "My mom keeps asking 'why are you so tired all the time' and I don't know how to answer without either lying "
            "('just busy!') or dumping way more than she asked for. I love her. I just don't know how to start a real "
            "conversation about depression when she grew up in a household where that word didn't exist.\n\n"
            "Has anyone here figured out a script or a way in?"
        ),
        "category": "support",
        "anonymous": True,
        "author": "calm_seeker",
        "comments": [
            ("steady_friend", "I started with a small article — sent my dad a link to the NIMH page on depression with just the message 'this is closer to my experience than I knew how to explain, can we talk about it this weekend?' Took the pressure off both of us."),
            ("hopeful_journey", "Same advice. The 'send a resource' move gives them time to read and process before they have to respond. Way easier than asking them to react in real time."),
        ],
    },
    {
        "title": "Tiny win: I made my bed every day for two weeks",
        "body": (
            "Sounds dumb, but I started doing this small thing on a whim after a particularly bad morning. The rule was "
            "if I can make the bed, the day isn't a total loss. Fourteen days later I'm still doing it. The bed isn't the "
            "point — it's that I have one tiny thing under my control when everything else is loud."
        ),
        "category": "self-care",
        "anonymous": False,
        "author": "steady_friend",
        "comments": [
            ("calm_seeker", "Not dumb at all. That's a real anchor habit. Mine is making tea before checking my phone."),
            ("hopeful_journey", "Saving this thread. Bed-making starts tomorrow."),
            (None, "I do this too. The ritual is the point."),
        ],
    },
    {
        "title": "The breathing exercises in the wellness tab really do help",
        "body": (
            "I've been using the box-breathing animation for a week now, mostly right before meetings I dread. "
            "Not a magic fix, but I'm noticing my heart isn't pounding the way it used to when I open the Zoom link. "
            "If you're on the fence about trying it, give it three days."
        ),
        "category": "success-stories",
        "anonymous": True,
        "author": "calm_seeker",
        "comments": [
            ("wellness_guide", "Glad it's helping. The animation follows a 4-4-4-4 pattern — four seconds each phase. Three minutes is usually enough."),
            ("steady_friend", "Adding this to my morning. Thanks for the nudge."),
        ],
    },
    {
        "title": "What does your mood tracker chart actually show you?",
        "body": (
            "Curious how other people read theirs. I look at the shape more than the numbers — I can see when a dip "
            "started, how long it lasted, whether the rebounds get quicker. It changed how I think about 'bad days' "
            "as part of a pattern instead of personal failures."
        ),
        "category": "general",
        "anonymous": False,
        "author": "wellness_guide",
        "comments": [
            ("hopeful_journey", "I do the same. The visual made me realise my worst days cluster around the same two days of the month — now I plan something small and kind for myself on those days."),
            ("calm_seeker", "Going to look at mine with that lens. Thanks."),
        ],
    },
]


def seed_resources():
    """Insert resources if the table is empty."""
    if Resource.query.count() > 0:
        return False
    for data in RESOURCES:
        db.session.add(Resource(**data))
    db.session.commit()
    return True


def seed_demo_users():
    """Create the demo community members if they don't already exist."""
    created = {}
    for u in DEMO_USERS:
        existing = User.query.filter_by(username=u["username"]).first()
        if existing:
            created[u["username"]] = existing
            continue
        user = User(
            username=u["username"],
            email=u["email"],
            is_anonymous=u["is_anonymous"],
        )
        user.set_password(u["password"])
        db.session.add(user)
        db.session.flush()
        created[u["username"]] = user
    db.session.commit()
    return created


def seed_demo_forum():
    """Insert sample forum posts/comments authored by demo users."""
    if Post.query.count() > 0:
        return False

    users = seed_demo_users()

    for post_data in DEMO_POSTS:
        author = users.get(post_data["author"])
        if not author:
            continue
        # Backdate posts a little so they appear in believable order
        offset_days = len(Post.query.all())  # incremental offset
        created_at = datetime.utcnow() - timedelta(hours=offset_days * 6 + 2)
        post = Post(
            user_id=author.id,
            title=post_data["title"],
            body=post_data["body"],
            category=post_data["category"],
            anonymous=post_data["anonymous"],
        )
        db.session.add(post)
        db.session.flush()
        # Force created_at if SQLAlchemy allows (won't fail; commit just ignores)
        post.created_at = created_at

        for i, (commenter, body) in enumerate(post_data.get("comments", [])):
            anon = commenter is None
            if not anon:
                c_user = users.get(commenter)
                if not c_user:
                    continue
                c_author_id = c_user.id
            else:
                # Pick any existing user to satisfy FK
                c_author_id = author.id
            comment = Comment(
                post_id=post.id,
                user_id=c_author_id,
                body=body,
                anonymous=anon,
            )
            db.session.add(comment)
            db.session.flush()
            comment.created_at = created_at + timedelta(minutes=30 * (i + 1))

    db.session.commit()
    return True


def run_all():
    seed_resources()
    seed_demo_users()
    seed_demo_forum()