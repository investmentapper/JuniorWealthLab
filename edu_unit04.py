"""Unit 4: Earnings season."""

from lesson_types import (G, L, Q, bars, calc, compare, flow, icons, line, money, num_q, order, scale, scenario,
                          sort, table)


def _gen_surprise(rng):
    est = rng.choice([1.00, 1.20, 1.50, 2.00, 2.50])
    diff = rng.choice([-0.10, -0.05, 0.05, 0.08, 0.10, 0.20])
    actual = round(est + diff, 2)
    pct = diff / est * 100
    word = "beat" if diff > 0 else "miss"
    return num_q(f"Analysts expected EPS of {money(est)}. The company reported {money(actual)}. "
                 f"How big was the surprise, as a percent?",
                 pct, [-pct, pct * 10, diff * 100], f"({money(actual)} − {money(est)}) ÷ {money(est)} = {pct:+.1f}%, a {word}.",
                 fmt=lambda x: f"{x:+.1f}%")


def _gen_beat_or_miss(rng):
    est = rng.choice([0.80, 1.10, 1.75, 2.40, 3.00])
    actual = round(est + rng.choice([-0.12, -0.04, 0.0, 0.03, 0.15]), 2)
    answer = "Beat" if actual > est else "Miss" if actual < est else "Met (in line)"
    others = [x for x in ["Beat", "Miss", "Met (in line)"] if x != answer]
    return Q(f"The consensus EPS estimate was {money(est)} and the company reported {money(actual)}. Was that a beat, miss, or met?",
             [answer] + others + ["Can't tell without the stock price"], 0,
             f"{money(actual)} vs. {money(est)}: that's {answer.lower()}.")


def _gen_implied(rng):
    price = rng.choice([50, 80, 100, 200, 250, 400])
    move = rng.choice([3, 4, 5, 6, 8, 10])
    dollars = price * move / 100
    return num_q(f"A stock is at {money(price, 0)} and options suggest an expected move of about ±{move}% after earnings. "
                 f"That's a move of about how many dollars either way?",
                 dollars, [dollars * 2, move, price - move], f"{move}% of {money(price, 0)} = {money(dollars)}.", fmt=money)


def _gen_consensus(rng):
    vals = sorted(rng.sample([1.00, 1.05, 1.10, 1.15, 1.20, 1.25, 1.30], 4))
    avg = sum(vals) / 4
    return num_q(f"Four analysts estimate EPS of {', '.join(money(v) for v in vals)}. What's the consensus (average)?",
                 avg, [max(vals), min(vals), sum(vals)], f"Add them and divide by 4: {money(avg)}.", fmt=money)


def _move_calc(v):
    move = v["price"] * v["pct"] / 100
    lo, hi = v["price"] - move, v["price"] + move
    return (f"An expected move of ±{v['pct']:g}% on a {money(v['price'])} stock is about **±{money(move)}**. "
            f"The market is roughly expecting a range of **{money(lo)} to {money(hi)}** after earnings.\n\n"
            "It's an estimate of how BIG the move could be, not which direction. Real moves can be bigger or smaller.",
            bars("Expected range after earnings", ["Low end", "Today", "High end"], [round(lo, 2), v["price"], round(hi, 2)], "$",
                 colors=["#F47A60", "#CED7D8", "#316879"]))


UNIT = ("Earnings season", "How companies report results, and why stocks react.", [

    L("earnings-report", "What is an earnings report?", 9, [
        ("""### The quarterly check-up

Every **3 months**, U.S. public companies share how their business is doing. This is called an **earnings report**.

A year has four quarters, so companies report **four times a year**. The busiest weeks, when lots of companies report at once, are called **earnings season**.""",
         flow([("🗓️", "Quarter ends", "e.g. March 31"), ("🧮", "Company counts results", "a few weeks"),
               ("📢", "Earnings report", "numbers released"), ("📞", "Earnings call", "managers explain")], "How it happens")),
        ("""### What's inside?

An earnings report usually includes:
- **Revenue:** how much the company sold
- **EPS:** earnings per share
- **Margins:** how much of sales became profit
- **Guidance:** what the company expects next
- Other key numbers, like how many users or customers it has""",
         icons([("💵 Revenue", "how much was sold"), ("🍕 EPS", "profit per share"), ("📊 Margins", "profit per dollar of sales"),
                ("🔮 Guidance", "the company's forecast")], "The big numbers")),
        ("""### When do reports come out?

Companies usually report either:
- **Before the market opens** (often around 7 or 8 AM Eastern), or
- **After the market closes** (right after 4 PM Eastern).

They do this so everyone gets the news at the same time, when regular trading isn't happening. That's why stocks often **jump or drop** right at the next open.""",
         line("Earnings came out after the close (made-up)", ["Mon 3pm", "Mon 4pm", "After hours", "Tue 9:30am", "Tue noon"],
              {"Price": [100, 100, 106, 108, 107]}, "$", note="The jump happened outside regular hours.")),
        ("""### Earnings season timing

Most companies report in the weeks after each quarter ends:
- **Mid-January to February** (for October–December)
- **Mid-April to May** (for January–March)
- **Mid-July to August** (for April–June)
- **Mid-October to November** (for July–September)

Big banks often go first, kicking off each season.""",
         bars("Roughly how busy earnings weeks are (illustration)", ["Wk 1", "Wk 2", "Wk 3", "Wk 4", "Wk 5", "Wk 6"],
              [15, 60, 120, 140, 90, 40], "", note="Number of big companies reporting each week of a season (illustration).")),
        """### Why it's a big deal

Earnings reports are one of the biggest **scheduled** events for a stock. In just a few minutes, investors learn whether the business is doing better or worse than they thought.

That's why the **Upcoming catalysts** page on this site tracks earnings dates. Knowing when a report is coming helps you understand why a stock might suddenly move.""",
    ], [
        Q("How often do U.S. public companies report earnings?", ["Every quarter (4 times a year)", "Once every 5 years",
          "Every day", "Never"], 0, "Companies report quarterly."),
        Q("What is 'earnings season'?", ["The busy weeks when many companies report", "A holiday", "Summer vacation",
          "When stocks are free"], 0, "Lots of companies report in the same few weeks."),
        Q("Which is usually in an earnings report?", ["Revenue and EPS", "The CEO's favorite food", "Tomorrow's stock price",
          "Lottery numbers"], 0, "Revenue and EPS are headline numbers."),
        Q("When do companies usually release earnings?", ["Before the market opens or after it closes", "Only at noon",
          "Midnight on Sundays", "During lunch"], 0, "Outside regular hours so everyone gets the news together."),
        Q("Why might a stock jump right at the market open?", ["Earnings came out before the open or after the last close",
          "The exchange is broken", "It's random", "Opens never move"], 0, "News released outside hours shows up at the open."),
        Q("What is an earnings call?", ["A meeting where managers explain the results", "A phone bill", "A stock order",
          "A tax"], 0, "Managers discuss results and answer questions."),
        Q("Which group often kicks off earnings season?", ["Big banks", "Toy stores", "Airlines only", "Schools"], 0,
          "Large banks tend to report first."),
        Q("Results for January–March are usually reported in...", ["Mid-April to May", "December", "January", "September"], 0,
          "Reports come a few weeks after the quarter ends."),
        Q("What is guidance in an earnings report?", ["The company's forecast", "Directions to the office",
          "Analyst ratings", "Stock tips"], 0, "Guidance is what the company expects next."),
        Q("Is an earnings report a scheduled event or a surprise?", ["Scheduled", "Always a surprise", "Random", "Secret"], 0,
          "Dates are usually announced ahead of time."),
        Q("Why are earnings reports a big deal for stocks?", ["Investors learn if the business is better or worse than expected",
          "They change the company's name", "They're the only news ever", "They aren't"], 0, "New info changes what people think a stock is worth."),
        Q("A year has how many quarters?", ["4", "2", "12", "3"], 0, "Four three-month quarters."),
    ], activity=order("Earnings day timeline", "Put the earnings day events in order.", [
        "The quarter ends", "The company counts up its results", "The earnings report is released after the market closes",
        "Managers hold the earnings call", "The stock opens the next morning, reacting to the news"])),

    L("analyst-estimates", "Analysts and estimates", 9, [
        ("""### The guessers

**Analysts** are people (often working at banks or research firms) whose job is to study companies closely. They read reports, talk to managers, and build spreadsheets.

Before each earnings report, analysts **estimate** what the company's numbers will be, like revenue and EPS.""",
         flow([("🔍", "Study the company", "reports, news, industry"), ("🧮", "Build a model", "spreadsheets"),
               ("🎯", "Make an estimate", "e.g. EPS of $1.50"), ("📢", "Share it", "with clients and the public")])),
        ("""### The consensus

Different analysts guess different numbers. The **average** of their guesses is called the **consensus estimate**.

Example: four analysts guess EPS of $1.40, $1.50, $1.50, and $1.60. The consensus is **$1.50**.

The consensus is basically "what the market expects." It's the bar a company is measured against.""",
         bars("Four analysts' EPS guesses", ["Analyst A", "Analyst B", "Analyst C", "Analyst D", "Consensus"],
              [1.40, 1.50, 1.50, 1.60, 1.50], "$", colors=["#CED7D8", "#CED7D8", "#CED7D8", "#CED7D8", "#316879"])),
        """### Estimates change

Estimates aren't set in stone. As new info comes out (like company news or economic data), analysts **revise** their estimates up or down.

- Estimates going **up** before earnings: expectations are rising.
- Estimates going **down**: expectations are falling.

A company could report a "beat" partly because expectations were lowered beforehand.""",
        ("""### The "whisper number"

Sometimes investors privately expect more (or less) than the official consensus. This unofficial expectation is called the **whisper number**.

If the official estimate is $1.50 but everyone secretly expects $1.60, then reporting $1.55 might feel like a disappointment, even though it "beat" the consensus.""",
         scale("Expectations for EPS", "Lower", "Higher", [("Consensus $1.50", 30), ("Reported $1.55", 55), ("Whisper $1.60", 80)])),
        """### Analysts can be wrong

Analysts are smart, but they're guessing about the future. They can be very wrong, especially when something unexpected happens.

Also, some analysts work at banks that do business with the companies they cover, which can create **conflicts of interest**. That's why it's smart to treat estimates as one piece of information, not the final word.""",
    ], [
        Q("What does an analyst do?", ["Studies companies and makes forecasts", "Runs the stock exchange", "Sets stock prices",
          "Works as a cashier"], 0, "Analysts research and estimate."),
        Q("What is the consensus estimate?", ["The average of analysts' estimates", "The highest guess", "The company's final answer",
          "The stock price"], 0, "Consensus = average expectation."),
        Q("Analysts guess $2.00, $2.10, $2.20, and $2.10. What's the consensus?", ["$2.10", "$2.20", "$2.00", "$8.40"], 0,
          "Total $8.40 ÷ 4 = $2.10."),
        Q("What does it mean when analysts 'revise' estimates?", ["They change them up or down", "They delete the company",
          "They buy the stock", "They retire"], 0, "Estimates change as new info arrives."),
        Q("Estimates going down before earnings means...", ["Expectations are falling", "The stock must rise",
          "Nothing", "The company is closing"], 0, "Lower estimates mean lower expectations."),
        Q("What is a 'whisper number'?", ["An unofficial expectation investors hold", "A secret password", "A quiet stock",
          "The stock's ticker"], 0, "It's what people privately expect."),
        Q("If the whisper number is higher than consensus, a small beat might...", ["Still disappoint investors",
          "Always send the stock up", "Be illegal", "Mean nothing"], 0, "It may fall short of what people secretly expected."),
        Q("Are analysts always right?", ["No, they're making educated guesses", "Yes, always", "Only on Mondays",
          "Only for big companies"], 0, "The future is uncertain."),
        Q("Why might an analyst have a conflict of interest?", ["Their bank may do business with the company",
          "They own a pet", "They like the company's logo", "They never do"], 0, "Business ties can affect opinions."),
        Q("The consensus is basically...", ["What the market expects", "A guarantee", "The CEO's opinion", "Last year's results"], 0,
          "It's the bar a company is measured against."),
        Q("How should you treat analyst estimates?", ["As one piece of information", "As the final word", "As guaranteed",
          "As useless"], 0, "Useful, but not perfect."),
        Q("A company can 'beat' partly because...", ["Estimates were lowered beforehand", "It always beats", "Analysts are paid to say so",
          "Nobody makes estimates"], 0, "A lowered bar is easier to clear."),
        G(_gen_consensus),
    ], activity=calc("Make the consensus", "You're four analysts! Type each EPS guess to find the consensus.",
                     [("a", "Analyst 1 ($)", 1.40, 0.0, 50.0, 0.05), ("b", "Analyst 2 ($)", 1.55, 0.0, 50.0, 0.05),
                      ("c", "Analyst 3 ($)", 1.50, 0.0, 50.0, 0.05), ("d", "Analyst 4 ($)", 1.65, 0.0, 50.0, 0.05)],
                     lambda v: (f"Consensus EPS = **{money((v['a'] + v['b'] + v['c'] + v['d']) / 4)}**. "
                                f"Guesses range from {money(min(v.values()))} to {money(max(v.values()))}.",
                                bars("Your analysts", ["1", "2", "3", "4", "Consensus"],
                                     [v["a"], v["b"], v["c"], v["d"], round((v["a"] + v["b"] + v["c"] + v["d"]) / 4, 2)], "$",
                                     colors=["#CED7D8"] * 4 + ["#316879"])))),

    L("beat-meet-miss", "Beat, meet, or miss", 9, [
        ("""### Scoring the report

When earnings come out, the first thing people check: **how did the real numbers compare to the estimates?**

- **Beat:** the real number was **higher** than expected
- **Met** (or "in line"): about the **same** as expected
- **Miss:** the real number was **lower** than expected""",
         bars("Estimate vs. actual EPS (examples)", ["Estimate", "Beat", "Met", "Miss"], [1.50, 1.62, 1.50, 1.41], "$",
              colors=["#CED7D8", "#316879", "#4FB3A9", "#F47A60"])),
        """### The earnings surprise

The size of the beat or miss is called the **earnings surprise**, often shown as a percent:

**Surprise % = (actual − estimate) ÷ estimate × 100**

If the estimate was $1.00 and the company reported $1.10, the surprise is **+10%**. If it reported $0.95, the surprise is **−5%**.""",
        ("""### Two scores, not one

Companies are usually judged on **both**:
- **EPS** (the bottom line)
- **Revenue** (the top line)

A company might beat on EPS by cutting costs, but miss on revenue because sales were slow. Investors often care a lot about revenue, because you can't cut costs forever.""",
         table("Mixed results example", ["Number", "Estimate", "Actual", "Result"],
               [["EPS", "$1.50", "$1.58", "✅ Beat"], ["Revenue", "$10.0B", "$9.7B", "❌ Miss"], ["Guidance", "—", "Lowered", "❌ Weaker"]])),
        """### Beats are common

Here's a surprising fact: in a typical quarter, **most** big U.S. companies beat their EPS estimates. Historically, roughly 70–80% beat in many quarters.

Why? Companies often give careful guidance, and analysts often estimate on the low side. So just "beating" isn't always impressive. **How much** they beat, and what they say about the future, often matters more.""",
        """### On this site

The **10-year earnings table** on each stock's page shows past results: whether the company beat or missed, and how the stock moved over the next two days.

Looking at history can show patterns, like how often a company beats, but past results **never guarantee** what happens next.""",
    ], [
        Q("What does a 'beat' mean?", ["Actual results were higher than expected", "Results were lower than expected",
          "The stock split", "The company paid a dividend"], 0, "Beat = better than estimates."),
        Q("What does a 'miss' mean?", ["Actual results were lower than expected", "Results were higher",
          "The report was late", "The CEO left"], 0, "Miss = worse than estimates."),
        Q("What does 'in line' mean?", ["About the same as expected", "Much better than expected", "Much worse", "Not reported"], 0,
          "In line = met expectations."),
        Q("Estimate $1.00, actual $1.10. What's the surprise?", ["+10%", "−10%", "+1%", "+110%"], 0, "($1.10 − $1.00) ÷ $1.00 = +10%."),
        Q("Estimate $2.00, actual $1.90. What's the surprise?", ["−5%", "+5%", "−10%", "−0.1%"], 0, "($1.90 − $2.00) ÷ $2.00 = −5%."),
        Q("Which two numbers are companies usually judged on?", ["EPS and revenue", "Height and weight",
          "Number of offices and logos", "Stock price and ticker"], 0, "Bottom line and top line."),
        Q("How might a company beat on EPS but miss on revenue?", ["By cutting costs while sales were slow",
          "It's impossible", "By selling more", "By splitting the stock"], 0, "Lower costs can lift profit even with weak sales."),
        Q("In a typical quarter, roughly how many big U.S. companies beat EPS estimates?", ["Most of them (often 70–80%)",
          "Almost none", "Exactly half", "All of them"], 0, "Beats are common."),
        Q("Why are beats so common?", ["Careful guidance and cautious estimates", "Companies cheat", "It's required by law",
          "Analysts never guess"], 0, "The bar is often set low."),
        Q("Besides beating, what often matters more?", ["How much they beat and their outlook", "The color of the report",
          "The day of the week", "Nothing else"], 0, "Size of the surprise and guidance matter."),
        Q("Do past beats guarantee future beats?", ["No", "Yes", "Only for tech", "Only after a split"], 0,
          "History shows patterns, not promises."),
        Q("What is the 'earnings surprise'?", ["The size of the beat or miss", "A party", "A secret report", "A dividend"], 0,
          "It measures the gap between actual and expected."),
        G(_gen_surprise), G(_gen_beat_or_miss),
    ], activity=sort("Beat, met, or miss?", "Compare each actual EPS to the estimate of $2.00.", ["Beat", "Met", "Miss"], [
        ("Reported $2.15", "Beat"), ("Reported $1.88", "Miss"), ("Reported $2.00", "Met"), ("Reported $2.40", "Beat"), ("Reported $1.99", "Miss"),
    ])),

    L("priced-in", "Why stocks can fall on good news", 10, [
        ("""### "Priced in"

Here's one of the most confusing things for new investors: a company reports great results... and the stock **falls**.

The reason is often that the good news was already **priced in**. That means investors already **expected** it, so it was already part of the stock price before the report.""",
         line("Stock rises BEFORE earnings, then dips after (made-up)", ["4 wks before", "3 wks", "2 wks", "1 wk", "Report day", "Day after"],
              {"Price": [80, 84, 89, 95, 97, 91]}, "$", note="Excitement pushed the price up early. The report couldn't top it.")),
        ("""### Expectations are the real test

Stocks don't react to whether news is "good" or "bad." They react to whether it's **better or worse than expected**.

- Great results, but people expected **amazing** → stock may fall.
- Bad results, but people expected **terrible** → stock may rise!

It's like a test grade. If you usually get A's, a B feels bad. If you usually get D's, a B feels great.""",
         compare("Expected amazing, got great", ["Good news", "But below hopes", "📉 Stock may fall"],
                 "Expected terrible, got bad", ["Bad news", "But better than feared", "📈 Stock may rise"])),
        """### "Buy the rumor, sell the news"

There's an old saying on Wall Street: **"Buy the rumor, sell the news."**

It describes how prices often rise as people **anticipate** good news, then fall when the news actually comes out, because some investors take their profits.

This doesn't always happen! It's a pattern, not a rule.""",
        ("""### Other reasons for a drop

Even with a beat, a stock might fall because of:
- **Weak guidance** (the future looks worse)
- A **revenue miss** hiding behind an EPS beat
- **Shrinking margins** (costs growing faster than sales)
- Something worrying said on the **earnings call**
- The whole market falling that day""",
         icons([("🔮 Weak guidance", "the future looks worse"), ("💵 Revenue miss", "sales were soft"),
                ("📊 Margins shrinking", "costs rising"), ("📞 Call concerns", "worrying comments"), ("🌧️ Market down", "everything fell")],
               "Why a beat can still drop")),
        """### The lesson

You can't predict a stock's reaction just by reading the headline "Company beats estimates."

To understand a move, ask:
1. What did people **expect**?
2. How did the results **compare**?
3. What did the company say about the **future**?

That's what the forecast and history sections of this site try to help you think about.""",
    ], [
        Q("What does 'priced in' mean?", ["The news was already expected and reflected in the price", "The stock costs nothing",
          "The price is printed on a tag", "The stock is new"], 0, "Expected news is already in the price."),
        Q("Stocks mostly react to whether news is...", ["Better or worse than expected", "Good or bad by itself",
          "Long or short", "Early or late"], 0, "Expectations are the real test."),
        Q("Great results, but investors expected amazing. The stock may...", ["Fall", "Always rise", "Stop trading", "Split"], 0,
          "Falling short of high hopes can push it down."),
        Q("Bad results, but investors expected terrible. The stock may...", ["Rise", "Always fall", "Disappear", "Pay a dividend"], 0,
          "Better than feared can push it up."),
        Q("What does 'buy the rumor, sell the news' describe?", ["Prices rising before news, then falling after it",
          "Buying stocks from newspapers", "Selling only on weekends", "A type of order"], 0, "Anticipation then profit-taking."),
        Q("Is 'buy the rumor, sell the news' a rule that always happens?", ["No, it's just a pattern", "Yes, always",
          "Only for banks", "Only in January"], 0, "It's a tendency, not a law."),
        Q("Which can make a stock fall even after an EPS beat?", ["Weak guidance", "A beat on revenue too", "Raised guidance",
          "Growing margins"], 0, "A worse outlook can outweigh a beat."),
        Q("A company beats EPS but sales were weak. This is called...", ["A revenue miss", "A stock split", "A dividend",
          "An IPO"], 0, "Weak sales = missing the top line."),
        Q("Why might a stock rise a lot in the weeks before earnings?", ["Investors anticipate good news", "It's required",
          "Earnings are secret", "The company buys all shares"], 0, "Excitement can build ahead of time."),
        Q("What's the best first question to understand an earnings move?", ["What did people expect?", "What's the CEO's name?",
          "What color is the logo?", "How old is the company?"], 0, "Reactions depend on expectations."),
        Q("A student who usually gets A's gets a B. How is this like a stock?", ["Results below expectations feel disappointing",
          "Grades are stocks", "B's are always good", "It's not like a stock"], 0, "It's all about expectations."),
        Q("Can the whole market falling cause a stock to drop on earnings day?", ["Yes", "No, never", "Only on holidays",
          "Only for tiny stocks"], 0, "Broad market moves affect individual stocks."),
    ], activity=scenario("Predict the reaction", "Use what you learned about expectations.",
                         "Everyone expected a toy company to have a record holiday season, and the stock rose 25% in the month before earnings. The company reports record sales, but only slightly above estimates. What could happen?",
                         [("The stock could fall, since the great news was already priced in",
                           "Yes! After a 25% run-up, investors expected a lot. A small beat may not be enough, and some may take profits.", True),
                          ("The stock must rise because sales were a record",
                           "Not necessarily. A record was already expected and priced in. Stocks react to surprises.", False),
                          ("Earnings never affect toy companies", "Earnings can move any company's stock.", False)])),

    L("earnings-calls", "Earnings calls", 9, [
        ("""### The meeting after the numbers

After a company releases its report, its leaders usually hold an **earnings call**, a live online meeting (often audio only) that anyone can listen to.

The call usually has two parts:
1. **Prepared remarks:** the CEO and the CFO (the chief financial officer, who runs the money side) explain the results.
2. **Q&A:** analysts ask questions, and the leaders answer.""",
         flow([("📢", "Report released", "the numbers"), ("🎤", "Prepared remarks", "CEO + CFO explain"),
               ("🙋", "Analyst Q&A", "tough questions"), ("📝", "Transcript posted", "anyone can read it")])),
        """### Why listen?

Numbers tell you **what** happened. The call helps explain **why**, and what might happen next.

Leaders might talk about:
- New products coming out
- Problems, like supply shortages
- How customers are behaving
- Plans for spending, hiring, or growth

Sometimes a single comment on the call moves the stock more than the report itself!""",
        ("""### Reading the tone

Investors pay attention not just to **what** leaders say, but **how** they say it.

- **Confident and specific:** "We expect demand to stay strong through next year because orders are up 30%."
- **Vague or careful:** "We're watching the environment closely and remain cautious."

Vague answers to direct questions can make investors nervous. But careful language isn't always a bad sign; some leaders are just cautious by nature.""",
         compare("Sounds confident", ["Specific numbers", "Clear plans", "Direct answers"],
                 "Sounds cautious", ["Vague words", "\"Uncertain environment\"", "Dodging questions"])),
        """### Words to listen for

Some words come up a lot on calls:
- **Headwinds:** things making business harder (like high costs)
- **Tailwinds:** things helping business (like strong demand)
- **Visibility:** how clearly the company can see the future
- **Year-over-year (YoY):** compared to the same quarter last year
- **Sequential:** compared to the quarter right before""",
        ("""### Where to find calls

Most companies post a **live webcast** and a **replay** on the "Investor Relations" section of their website. Written **transcripts** (word-for-word copies) are usually posted afterward.

Reading one transcript from a company you know, like a sneaker or video game company, is a great way to learn how businesses really work.""",
         table("Year-over-year vs. sequential (made-up sales)", ["Quarter", "Sales", "Compared to"],
               [["Q1 last year", "$100M", "—"], ["Q4 last year", "$115M", "—"], ["Q1 this year", "$110M", "YoY: +10% · Sequential: −4%"]])),
    ], [
        Q("What is an earnings call?", ["A live meeting where leaders discuss results", "A phone bill", "A text to buy stock",
          "An IPO"], 0, "Leaders explain results and answer questions."),
        Q("What are the two main parts of an earnings call?", ["Prepared remarks and Q&A", "Lunch and dinner",
          "Buying and selling", "Opening and closing bells"], 0, "First a presentation, then questions."),
        Q("What does the CFO do?", ["Runs the money side of the company", "Cleans the office", "Designs logos", "Sells tickets"], 0,
          "CFO = chief financial officer."),
        Q("Who usually asks questions on earnings calls?", ["Analysts", "Customers only", "Kids", "The government"], 0,
          "Analysts ask during Q&A."),
        Q("Why do investors listen to calls?", ["To learn why results happened and what's next", "For music", "To get free shares",
          "It's required"], 0, "Calls add context to numbers."),
        Q("What does 'headwinds' mean?", ["Things making business harder", "Things helping business", "Windy weather", "Profits"], 0,
          "Headwinds slow you down."),
        Q("What does 'tailwinds' mean?", ["Things helping business", "Things hurting business", "Airplane delays", "Losses"], 0,
          "Tailwinds push you forward."),
        Q("What does 'year-over-year' compare?", ["This quarter vs. the same quarter last year", "This quarter vs. last quarter",
          "Two companies", "Two CEOs"], 0, "YoY compares to a year ago."),
        Q("What does 'sequential' compare?", ["This quarter vs. the quarter right before", "This year vs. 10 years ago",
          "Revenue vs. profit", "Two stocks"], 0, "Sequential = back-to-back quarters."),
        Q("What is a transcript?", ["A word-for-word written copy of the call", "A stock certificate", "A tax form", "A dividend"], 0,
          "Transcripts let you read the call."),
        Q("Where can you usually find a company's earnings call?", ["The Investor Relations section of its website",
          "Only on TV", "At the post office", "Nowhere"], 0, "Webcasts and replays are posted there."),
        Q("Can comments on a call move the stock?", ["Yes, sometimes more than the report", "No, never",
          "Only on weekends", "Only for small companies"], 0, "New info or tone can shift expectations."),
        Q("What does 'visibility' mean on a call?", ["How clearly the company can see the future", "How bright the office is",
          "How famous the CEO is", "The stock price"], 0, "Low visibility = uncertain outlook."),
    ], activity=sort("Headwind or tailwind?", "Would each thing help a business or make it harder?", ["Tailwind (helps)", "Headwind (hurts)"], [
        ("Customers buying more than ever", "Tailwind (helps)"), ("Costs for materials shooting up", "Headwind (hurts)"),
        ("A popular new product launching", "Tailwind (helps)"), ("A shortage of parts", "Headwind (hurts)"),
        ("Higher interest rates on the company's loans", "Headwind (hurts)"), ("A competitor going out of business", "Tailwind (helps)"),
    ])),

    L("implied-move", "The expected move", 9, [
        ("""### How big could the jump be?

Before earnings, investors wonder: *how much might this stock move?*

The market actually has a way of estimating this, called the **implied move** or **expected move**. It comes from the prices of **options**, which are contracts that let people bet on a stock's price moves. (You'll learn about options in Unit 9.)""",
         line("Prices of options often rise before earnings, then drop after (illustration)", ["2 wks before", "1 wk", "Day before", "Day after"],
              {"Option prices": [3.0, 3.8, 5.0, 2.2]}, "$", note="Uncertainty is highest right before the news.")),
        ("""### What the expected move tells you

Say a $100 stock has an expected move of **±5%**. That means the options market is roughly expecting the stock to land somewhere between **$95 and $105** after earnings.

It tells you the **size** of the expected move, **not the direction**. The market isn't saying up or down, just "about this big." """,
         scale("Expected move of ±5% on a $100 stock", "$95", "$105", [("Down 5%", 15), ("Today $100", 50), ("Up 5%", 85)])),
        """### Bigger vs. smaller expected moves

- **Bigger expected moves:** companies with uncertain futures, fast growth, or a history of big earnings jumps (often small or high-flying tech stocks).
- **Smaller expected moves:** steady, predictable companies (like big consumer brands or utilities).

The expected move is a useful way to see how "nervous" the market is about a report.""",
        ("""### Bigger or smaller than expected

After earnings, people compare the **actual** move to the **expected** move:
- Moved **more** than expected → the news really surprised people.
- Moved **less** than expected → the news was about what people thought.

Even with good results, a stock might only move a little if the results were already expected.""",
         bars("Expected vs. actual moves (made-up)", ["Expected", "Stock A actual", "Stock B actual"], [6, 14, 2], "%",
              colors=["#CED7D8", "#F47A60", "#316879"], note="Stock A surprised people a lot. Stock B didn't.")),
        """### Keep it in perspective

The expected move is an estimate, not a prediction. Stocks can move far more or far less than expected.

It's one tool for understanding risk around a catalyst. It doesn't tell you whether a stock will go up or down, so it's not a reason by itself to buy or sell anything.""",
    ], [
        Q("What does the expected (implied) move estimate?", ["How big a stock's move might be after an event",
          "Which direction the stock will go", "The company's profit", "The dividend"], 0, "It's about size, not direction."),
        Q("Where does the expected move come from?", ["Options prices", "The CEO", "A government report", "The weather"], 0,
          "Options prices reflect expected swings."),
        Q("A $100 stock has an expected move of ±5%. What range is roughly expected?", ["$95 to $105", "$100 to $105 only",
          "$50 to $150", "$99 to $101"], 0, "5% of $100 is $5 either way."),
        Q("Does the expected move tell you the direction?", ["No, only the size", "Yes, always up", "Yes, always down",
          "Only on Fridays"], 0, "It's a ± range."),
        Q("Which kind of company usually has a bigger expected move?", ["A fast-growing company with an uncertain future",
          "A steady utility", "A savings account", "A government bond"], 0, "Uncertainty means bigger swings."),
        Q("Moving MORE than the expected move suggests...", ["The news really surprised people", "Nothing happened",
          "The market was closed", "The company split"], 0, "Bigger than expected = surprise."),
        Q("Why do option prices often rise before earnings?", ["Uncertainty is highest right before the news",
          "Options are free after", "It's required", "They don't"], 0, "More uncertainty = pricier options."),
        Q("What often happens to option prices right after earnings?", ["They drop as uncertainty disappears", "They double",
          "They stop existing", "They stay frozen forever"], 0, "Once the news is out, uncertainty falls."),
        Q("Is the expected move a guarantee?", ["No, it's just an estimate", "Yes", "Only for big companies", "Only when it's big"], 0,
          "Actual moves can be bigger or smaller."),
        Q("A steady consumer brand usually has a...", ["Smaller expected move", "Bigger expected move", "No price",
          "Guaranteed rise"], 0, "Predictable businesses swing less."),
        Q("Should the expected move alone tell you to buy or sell?", ["No, it only describes possible size", "Yes",
          "Only if it's over 10%", "Only for tech"], 0, "It's a risk measure, not a signal."),
        Q("The expected move is a way to see how ___ the market is about a report.", ["Nervous", "Hungry", "Sleepy", "Old"], 0,
          "Bigger expected moves mean more uncertainty."),
        G(_gen_implied),
    ], activity=calc("Expected move calculator", "Enter a stock price and an expected move to see the range the market is roughly pricing in.",
                     [("price", "Stock price ($)", 120.0, 1.0, 5000.0, 1.0), ("pct", "Expected move (± %)", 6.0, 0.5, 40.0, 0.5)], _move_calc)),
])
