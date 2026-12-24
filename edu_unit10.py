"""Unit 10: Psychology and safety."""

from lesson_types import (G, L, Q, bars, calc, compare, flow, icons, line, money, num_q, pie, sort, table)


def _gen_too_good(rng):
    monthly = rng.choice([5, 10, 15, 20])
    yearly = ((1 + monthly / 100) ** 12 - 1) * 100
    return num_q(f"Someone online promises a 'guaranteed' {monthly}% return every month. If that compounded for a year, "
                 f"about how much would money grow?",
                 yearly, [monthly * 12, monthly, yearly / 4],
                 f"(1 + {monthly / 100:g})^12 − 1 ≈ {yearly:.0f}% a year, far beyond anything realistic. A huge red flag for a scam!",
                 fmt=lambda x: f"About {x:.0f}%")


def _gen_position(rng):
    total = rng.choice([1000, 2000, 5000, 10000])
    pct = rng.choice([5, 10, 20, 25])
    return num_q(f"Your plan says no single stock should be more than {pct}% of your {money(total, 0)} portfolio. "
                 f"What's the most you'd put in one stock?",
                 total * pct / 100, [total * pct / 10, total / pct, total * (100 - pct) / 100],
                 f"{pct}% of {money(total, 0)} = {money(total * pct / 100, 0)}.", fmt=lambda x: money(x, 0))


def _plan_calc(v):
    years = int(v["years"])
    total = v["monthly"] * 12 * years
    grown = 0.0
    for _ in range(years * 12):
        grown = grown * (1 + v["rate"] / 100 / 12) + v["monthly"]
    return (f"Saving **{money(v['monthly'], 0)} a month** for **{years} years** means putting in **{money(total, 0)}**. "
            f"If it grew {v['rate']:g}% a year on average, it could become about **{money(grown, 0)}**.\n\n"
            "Real growth isn't smooth or guaranteed. This just shows why a steady plan and time matter.")


UNIT = ("Psychology & staying safe", "Your brain, scams, the news, and making a plan.", [

    L("biases", "Your brain and money", 10, [
        ("""### Our brains play tricks

Humans aren't calculators. Our brains take shortcuts that help in everyday life but can lead to **bad money decisions**. These shortcuts are called **biases**.

Knowing about them won't make you immune, but it helps you **notice** when your brain might be fooling you.""",
         icons([("😱 Loss aversion", "losses hurt more than gains feel good"), ("🐑 Herd mentality", "doing what everyone else does"),
                ("😎 Overconfidence", "thinking you know more than you do"), ("🔍 Confirmation bias", "only seeing info you agree with"),
                ("⚓ Anchoring", "getting stuck on a number")], "Common money biases")),
        ("""### Loss aversion

Studies suggest losing $100 feels about **twice as bad** as winning $100 feels good. This is **loss aversion**.

It can make people:
- **Panic sell** during drops, locking in losses
- **Refuse to sell** a losing investment, hoping to "get back to even," even when their reasons for owning it are gone""",
         bars("How strong it feels (illustration)", ["Gain $100", "Lose $100"], [1, 2], "", colors=["#316879", "#F47A60"],
              note="Losses often feel about twice as strong as equal gains.")),
        """### Herd mentality and FOMO

**Herd mentality** is following the crowd: buying because everyone else is buying.

**FOMO** (fear of missing out) is the feeling of "everyone's getting rich but me!" It often shows up when a stock has **already** shot up and is all over social media.

Crowds can be right sometimes, but buying just because others are often means buying after the big move has already happened.""",
        ("""### Overconfidence and confirmation bias

- **Overconfidence:** after a few wins, people often think they're experts and take bigger risks. Luck can look like skill.
- **Confirmation bias:** looking only for information that agrees with what you already believe, and ignoring warning signs.

A good habit: before deciding anything, ask yourself, *"What would make me wrong?"* Then actually look for it.""",
         compare("Biased thinking", ["\"I'm always right about stocks\"", "Only reading good news about my pick", "\"Everyone's buying, so should I\""],
                 "Better thinking", ["\"I could be wrong. What's the risk?\"", "Reading the bad news too", "\"Why am I buying? Is it my own reason?\""])),
        """### Anchoring

**Anchoring** means getting stuck on a number. For example: "I bought at $50, so I won't sell until it's back to $50."

But the stock doesn't know or care what you paid! What matters is what the business is worth **now** and what you expect going forward.

Having a written plan (lesson 4 of this unit) is one of the best defenses against all these biases.""",
    ], [
        Q("What is a bias?", ["A mental shortcut that can lead to bad decisions", "A type of stock", "A bank fee", "A dividend"], 0,
          "Biases are brain shortcuts."),
        Q("What is loss aversion?", ["Losses feeling worse than equal gains feel good", "Loving to lose", "A type of insurance",
          "A tax"], 0, "Losses hurt more."),
        Q("Losing $100 feels about how bad compared to winning $100 feels good?", ["About twice as bad", "The same", "Half as bad",
          "Ten times better"], 0, "That's the classic finding."),
        Q("What is herd mentality?", ["Following what the crowd does", "Owning farm animals", "Investing alone", "A sector"], 0,
          "Doing what everyone else does."),
        Q("What does FOMO stand for?", ["Fear of missing out", "Funds or money owed", "First order market open", "Fast online money"], 0,
          "Fear of missing out."),
        Q("When does FOMO often show up?", ["After a stock has already shot up and is everywhere", "When nobody cares",
          "During quiet markets", "Never"], 0, "Hype brings FOMO."),
        Q("What is overconfidence?", ["Thinking you know more than you really do", "Being careful", "Diversifying", "Saving money"], 0,
          "A few wins can feel like skill."),
        Q("What is confirmation bias?", ["Only looking for information you agree with", "Confirming an order", "A type of bond",
          "Checking your balance"], 0, "Ignoring warning signs."),
        Q("What's a good question to fight confirmation bias?", ["What would make me wrong?", "Who agrees with me?",
          "How fast can I buy?", "What's trending?"], 0, "Look for the other side."),
        Q("'I won't sell until it's back to what I paid.' This is...", ["Anchoring", "Diversification", "Dividend investing", "Hedging"], 0,
          "Stuck on the purchase price."),
        Q("Does a stock 'know' what price you paid?", ["No", "Yes", "Only if you tell it", "Only for big investors"], 0,
          "The market doesn't care about your entry price."),
        Q("What's one of the best defenses against biases?", ["Having a written plan", "Checking prices every minute",
          "Following social media hype", "Trading more"], 0, "A plan keeps emotions in check."),
        Q("Loss aversion can cause people to...", ["Panic sell during drops", "Diversify better", "Pay lower fees", "Save more"], 0,
          "Fear of losses leads to selling at bad times."),
    ], activity=sort("Name that bias", "Which bias is each person showing?", ["Loss aversion", "Herd mentality / FOMO", "Overconfidence", "Anchoring"], [
        ("\"Everyone at school is buying this coin, so I have to!\"", "Herd mentality / FOMO"),
        ("\"I've picked 3 winners in a row, I can't lose.\"", "Overconfidence"),
        ("\"It's down 30%, but I won't sell until it's back to $50, what I paid.\"", "Anchoring"),
        ("\"The market dropped 5% today, I'm selling everything before I lose more!\"", "Loss aversion"),
        ("\"This stock is all over social media, I'll buy before I miss out.\"", "Herd mentality / FOMO"),
    ])),

    L("scams", "Spotting scams", 10, [
        ("""### Scammers love new investors

Investment scams target people who are new, excited, or in a hurry. Young people online are a favorite target.

The good news: most scams share the same **red flags**. Learn them, and you'll spot scams fast.""",
         icons([("🚩 Guaranteed returns", "nothing in investing is guaranteed"), ("🚩 \"Act now!\"", "pressure to hurry"),
                ("🚩 Too good to be true", "huge returns, no risk"), ("🚩 Secret or exclusive", "\"only for a few people\""),
                ("🚩 Pay to unlock", "fees to withdraw your money"), ("🚩 Unregistered", "not licensed with regulators")], "Red flags")),
        ("""### Pump and dump

In a **pump and dump**, scammers:
1. Quietly buy a cheap, little-known stock (or crypto coin).
2. **Pump** it by hyping it online: "This will go 100×!"
3. When excited buyers push the price up, the scammers **dump** (sell) their shares.
4. The price crashes, and the late buyers are left with big losses.""",
         line("A pump and dump (made-up)", ["Day 1", "Day 2", "Day 3", "Day 4", "Day 5", "Day 6"], {"Price": [0.50, 0.55, 1.40, 2.80, 0.70, 0.40]}, "$",
              note="Hype drives it up; scammers sell; it collapses.")),
        """### Ponzi schemes

A **Ponzi scheme** pays "returns" to early investors using money from **new** investors, not from real profits.

It looks like it's working, until new money stops coming in. Then it collapses, and most people lose everything.

Promises of **steady, high, guaranteed** returns, month after month, are a classic Ponzi sign.""",
        ("""### Other common tricks

- **Fake "gurus"** on social media showing off cars and cash, selling courses or "signals"
- **Impersonators** pretending to be a real company, celebrity, or even a friend whose account was hacked
- **Fake trading apps or websites** that show big "profits" but won't let you withdraw
- **Romance or friendship scams** where someone builds trust online, then pitches an "investment"
- **Recovery scams** that promise to get back money you already lost, for a fee""",
         compare("Scam signs", ["Guaranteed high returns", "Pressure to act fast", "Asks for gift cards or crypto", "Can't withdraw without fees"],
                 "Safer signs", ["Talks about risks honestly", "Gives you time to think", "Registered with regulators", "Clear, normal fees"])),
        """### How to protect yourself

- **Slow down.** Real opportunities don't vanish in 10 minutes.
- **Never share passwords** or login codes with anyone.
- **Check registration:** in the U.S., you can look up brokers and advisers on FINRA's BrokerCheck and the SEC's website.
- **Talk to a trusted adult** before sending money anywhere.
- **Report scams** to the SEC, FINRA, or the FTC.

Remember: if it sounds too good to be true, it almost certainly is.""",
    ], [
        Q("Which is a red flag for an investment scam?", ["Guaranteed high returns", "Talking honestly about risks",
          "Being registered with regulators", "Normal fees"], 0, "Nothing is guaranteed."),
        Q("What is a pump and dump?", ["Hyping a cheap stock to sell it to others at a higher price", "A gas station", "A dividend",
          "An index fund"], 0, "Scammers profit, late buyers lose."),
        Q("In a pump and dump, who usually loses money?", ["The late buyers who got excited", "The scammers", "Nobody",
          "The government"], 0, "Late buyers are left holding the bag."),
        Q("How does a Ponzi scheme pay 'returns'?", ["With money from new investors", "From real profits", "From the government",
          "It doesn't pay"], 0, "New money pays old investors."),
        Q("When does a Ponzi scheme collapse?", ["When new money stops coming in", "Never", "After 100 years", "Every Monday"], 0,
          "It depends on constant new money."),
        Q("A website shows big profits but charges fees to let you withdraw. This is likely...", ["A scam", "A normal bank",
          "An index fund", "A dividend"], 0, "Pay-to-withdraw is a classic scam."),
        Q("Someone pressures you to invest within the next 10 minutes. You should...", ["Slow down; it's a red flag", "Hurry",
          "Send money right away", "Give them your password"], 0, "Pressure is a scam tactic."),
        Q("Should you ever share your password or login codes?", ["No, never", "Yes, with online friends", "Yes, with 'support' who DMs you",
          "Only on weekends"], 0, "Never share them."),
        Q("Where can you check if a U.S. broker is registered?", ["FINRA's BrokerCheck", "A social media comment", "A text message",
          "Nowhere"], 0, "BrokerCheck is free."),
        Q("What is a recovery scam?", ["A fake offer to get back money you lost, for a fee", "A real refund", "A dividend",
          "A stock split"], 0, "Scammers target past victims."),
        Q("Asking to be paid in gift cards is...", ["A big scam warning sign", "Normal for brokers", "Required by law", "Safe"], 0,
          "Real investments don't use gift cards."),
        Q("Before sending money to an 'opportunity,' a good step is...", ["Talk to a trusted adult", "Send it fast", "Tell no one",
          "Borrow more"], 0, "A second opinion helps."),
        G(_gen_too_good),
    ], activity=sort("Scam or not?", "Is each message a likely scam or probably fine?", ["Likely scam 🚩", "Probably fine ✅"], [
        ("\"Guaranteed 20% returns every month, zero risk!\"", "Likely scam 🚩"),
        ("\"Index funds go up and down. Past returns don't guarantee future ones.\"", "Probably fine ✅"),
        ("\"Send $200 in gift cards to unlock your account profits.\"", "Likely scam 🚩"),
        ("\"This tiny stock will 100× by Friday! Buy now before it's too late!\"", "Likely scam 🚩"),
        ("\"Here's the company's 10-K report on the SEC website.\"", "Probably fine ✅"),
        ("\"DM me your login and I'll trade for you.\"", "Likely scam 🚩"),
    ])),

    L("reading-news", "Reading financial news wisely", 9, [
        ("""### Headlines are built to grab you

Financial news and social media are full of dramatic headlines: **"STOCKS PLUNGE!"** or **"This stock could make you rich!"**

Headlines are designed to get clicks. The real story is often calmer and more complicated. Reading news **critically** means thinking for yourself instead of reacting to the loudest words.""",
         compare("Clickbait headline", ["\"Market CRASHES!\"", "Dramatic words", "No numbers or context"],
                 "What actually happened", ["The S&P 500 fell 1.2%", "A normal-sized move", "After a week of gains"])),
        ("""### Ask: who's talking, and why?

Before trusting a source, ask:
- **Who wrote this?** A news outlet, a company, an anonymous account?
- **Do they benefit** if I believe it? (Do they own the stock? Are they selling a course?)
- **Is it news or opinion?** Opinion pieces share views, not facts.
- **Are there sources?** Real reporting links to data, filings, or named people.""",
         flow([("👤", "Who said it?", "trusted source?"), ("💰", "Do they benefit?", "conflicts?"), ("📰", "News or opinion?", ""),
               ("🔗", "Any sources?", "data, filings")], "Four questions for any money news")),
        """### Check the numbers

Dramatic words often hide small numbers. "The Dow plunges 300 points!" sounds huge, but if the Dow is at 40,000, that's less than 1%.

Always look for the **percent**, the **time frame**, and what's **normal**. A 1% daily move in the stock market is pretty common.""",
        ("""### Primary sources are best

A **primary source** is the original information. For companies, that means:
- **Earnings reports** and **SEC filings** (like the 10-K and 10-Q)
- **Company press releases**
- Official **government data** (like CPI or jobs reports)

News articles, videos, and posts are **secondary**: someone's summary of the original. Summaries can be wrong or slanted.""",
         table("Primary vs. secondary sources", ["Type", "Examples"],
               [["Primary", "10-K, earnings release, CPI report, earnings call transcript"],
                ["Secondary", "News articles, YouTube videos, social media posts, newsletters"]])),
        """### Social media cautions

Social media can be fun and sometimes useful, but be extra careful:
- Anyone can post anything, with no fact-checking.
- People often brag about wins and hide losses.
- Some accounts are paid to promote stocks or coins (sometimes without saying so).
- "Hot tips" are often already priced in by the time you see them.

Use posts as a starting point for your own research, never as the final word.""",
    ], [
        Q("Why are headlines often dramatic?", ["To get clicks", "Because markets always crash", "It's required by law", "They aren't"], 0,
          "Drama grabs attention."),
        Q("What does reading news 'critically' mean?", ["Thinking for yourself and checking the facts", "Only reading bad news",
          "Never reading news", "Believing every headline"], 0, "Question what you read."),
        Q("Why ask whether a source benefits from your belief?", ["They might have a conflict of interest", "It doesn't matter",
          "To be rude", "To find their address"], 0, "Owning the stock or selling a course matters."),
        Q("What's the difference between news and opinion?", ["Opinion shares views; news reports facts", "No difference",
          "News is always wrong", "Opinion is always right"], 0, "Know which you're reading."),
        Q("The Dow at 40,000 falls 300 points. That's about...", ["Less than 1%", "30%", "3%", "10%"], 0, "300 ÷ 40,000 ≈ 0.75%."),
        Q("Which is a primary source?", ["A company's 10-K filing", "A YouTube video about the company", "A tweet", "A meme"], 0,
          "Filings are original documents."),
        Q("Which is a secondary source?", ["A news article summarizing earnings", "An earnings release", "A 10-Q filing",
          "Official CPI data"], 0, "It's someone's summary."),
        Q("Why be careful with social media stock tips?", ["No fact-checking and possible paid promotion", "They're always right",
          "They're illegal to read", "They're too boring"], 0, "Anyone can post anything."),
        Q("People on social media often...", ["Brag about wins and hide losses", "Show all their losses", "Never post about money",
          "Are always experts"], 0, "Survivorship and bragging distort the picture."),
        Q("By the time you see a 'hot tip,' it's often...", ["Already priced in", "A secret", "Guaranteed", "Free money"], 0,
          "Popular info is usually already in the price."),
        Q("What's a good use of social media posts?", ["A starting point for your own research", "The final word", "A reason to buy now",
          "Nothing at all ever"], 0, "Research further."),
        Q("To judge a dramatic move, look for...", ["The percent, the time frame, and what's normal", "The font size", "Emojis",
          "The number of likes"], 0, "Context matters."),
    ], activity=sort("Primary or secondary?", "Sort each source.", ["Primary source", "Secondary source"], [
        ("A company's annual 10-K filing", "Primary source"), ("A news article about the company's earnings", "Secondary source"),
        ("The official monthly jobs report", "Primary source"), ("A video explaining the jobs report", "Secondary source"),
        ("The company's own earnings press release", "Primary source"), ("A social media post about a stock", "Secondary source"),
    ])),

    L("your-plan", "Making your own plan", 10, [
        ("""### Why a plan matters

You've learned a LOT: stocks, earnings, catalysts, the economy, funds, risks, and your own brain's tricks. A **plan** ties it all together.

A written plan helps you make decisions **calmly, ahead of time**, instead of in the heat of the moment when prices are jumping.""",
         flow([("🎯", "Goals", "what's the money for?"), ("⏳", "Timeline", "when will I need it?"), ("🎢", "Risk tolerance", "how much up and down?"),
               ("🧺", "Mix", "how to spread it out"), ("📝", "Rules", "what I'll do when things change")], "The parts of a plan")),
        """### Step 1: Goals and timeline

Start with **why**:
- Short-term goals (a few months to a couple of years): usually **savings**.
- Long-term goals (5, 10, 40 years away): where **investing** can make sense.

And remember the foundation: many people build an **emergency fund** first, so a surprise doesn't force them to sell investments.""",
        ("""### Step 2: Risk tolerance and mix

How would you feel if your investments dropped 30%? Your honest answer shapes your mix.

- A **longer timeline** and higher comfort with swings can mean more stocks.
- A **shorter timeline** or lower comfort can mean more bonds and cash.

Diversification (broad funds, many companies, different asset types) is a key part of almost every plan.""",
         pie("One example mix (just to show the idea)", ["Broad stock index fund", "Bond fund", "Cash savings"], [70, 20, 10],
             note="Every person's mix is different. This is an example, not advice.")),
        """### Step 3: Rules for yourself

Write down simple rules **before** things get exciting. For example:
- "I'll invest the same amount every month (dollar-cost averaging)."
- "No single stock will be more than 10% of my portfolio."
- "I won't buy anything just because it's trending online."
- "If the market drops, I'll re-read this plan before doing anything."

Rules protect you from loss aversion, FOMO, and overconfidence.""",
        ("""### Keep learning

Investing is a lifelong skill. Some ideas for what's next:
- Use this site's tools to **watch catalysts** and see how real stocks react to earnings.
- Read one company's **earnings release** or **10-K**.
- Practice with **paper trading** (pretend money) before using real money.
- When you're ready, talk with a parent or guardian, or a qualified professional, about real decisions.

Congratulations on finishing the lessons! 🎉 When you're ready, try the **Final Exam**.""",
         icons([("📈 Watch catalysts", "see how real stocks react"), ("📄 Read a 10-K", "learn how a business works"),
                ("🎮 Paper trade", "practice with pretend money"), ("🗣️ Talk it over", "with a trusted adult or professional")], "Next steps")),
    ], [
        Q("Why is a written plan helpful?", ["It helps you decide calmly ahead of time", "It guarantees profits", "It's required by law",
          "It isn't"], 0, "Plans beat panic."),
        Q("What should a plan start with?", ["Your goals and timeline", "The hottest stock", "A social media tip", "Your favorite logo"], 0,
          "Start with why."),
        Q("Money needed in a few months is usually best kept in...", ["Savings", "Risky stocks", "Options", "A brand-new company"], 0,
          "Short-term money should stay safe."),
        Q("What do many people build before investing?", ["An emergency fund", "A huge debt", "A stock portfolio of one company",
          "Nothing"], 0, "Emergency savings come first for many people."),
        Q("A longer timeline usually allows...", ["More ups and downs (like more stocks)", "Less diversification", "No planning",
          "Guaranteed returns"], 0, "Time to recover from drops."),
        Q("Which is a good personal rule?", ["No single stock will be more than 10% of my portfolio", "Buy whatever is trending",
          "Sell everything when it drops", "Never diversify"], 0, "Rules limit risk."),
        Q("Why write rules BEFORE things get exciting?", ["To protect against emotional decisions", "Because rules are fun",
          "It's illegal later", "No reason"], 0, "Emotions run high during big moves."),
        Q("What is paper trading?", ["Practicing with pretend money", "Trading newspapers", "Buying paper companies", "Mailing orders"], 0,
          "Practice without risk."),
        Q("Is diversification part of almost every plan?", ["Yes", "No", "Only for banks", "Only for kids"], 0, "Spreading risk matters."),
        Q("If the market drops, a good plan rule might be...", ["Re-read the plan before doing anything", "Sell everything immediately",
          "Borrow money to buy more", "Ignore your plan"], 0, "Pause and check your plan."),
        Q("Who's a good person to talk with before making real money decisions?", ["A parent, guardian, or qualified professional",
          "A random online account", "Nobody", "A stranger in a DM"], 0, "Trusted advice helps."),
        Q("Is there one plan that's right for everyone?", ["No, everyone's situation is different", "Yes", "Only one per country",
          "Only for adults"], 0, "Plans are personal."),
        G(_gen_position),
    ], activity=calc("Plan builder", "See what a steady saving habit could look like over time.",
                     [("monthly", "Save each month ($)", 50, 1, 100000, 5), ("years", "Years", 30, 1, 60, 1),
                      ("rate", "Average growth per year (%)", 6.0, 0.0, 12.0, 0.5)], _plan_calc)),
])
