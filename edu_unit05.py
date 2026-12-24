"""Unit 5: Catalysts."""

from lesson_types import (G, L, Q, bars, calc, compare, flow, icons, line, money, num_q, order, pie, scale,
                          scenario, sort, table)


def _gen_dilution(rng):
    shares = rng.choice([100, 200, 400, 500])
    new = shares * rng.choice([10, 20, 25, 50]) // 100
    own = rng.choice([1, 2, 5]) * shares // 100
    before = own / shares * 100
    after = own / (shares + new) * 100
    return num_q(f"A company has {shares} million shares and you own {own} million. It sells {new} million NEW shares. "
                 f"What percent of the company do you own now?",
                 after, [before, own / new * 100, before + after], f"{own} ÷ ({shares} + {new}) = {after:.2f}% (was {before:g}%).",
                 fmt=lambda x: f"{x:.2f}%")


def _gen_buyback_eps(rng):
    profit = rng.choice([100, 200, 300, 500])
    shares = rng.choice([50, 100, 200])
    cut = rng.choice([10, 20, 25])
    new_shares = shares * (100 - cut) / 100
    return num_q(f"A company earns ${profit} million and has {shares} million shares. It buys back {cut}% of its shares, "
                 f"and profit stays the same. What's the new EPS?",
                 profit / new_shares, [profit / shares, profit / shares * (1 - cut / 100), profit / new_shares * 2],
                 f"${profit}M ÷ {new_shares:g}M shares = {money(profit / new_shares)} (was {money(profit / shares)}).", fmt=money)


def _gen_premium(rng):
    price = rng.choice([20, 40, 50, 80, 100])
    prem = rng.choice([20, 25, 30, 40, 50])
    offer = price * (1 + prem / 100)
    return num_q(f"A stock trades at {money(price, 0)}. Another company offers to buy it for {money(offer)} per share. "
                 f"What's the takeover premium?",
                 prem, [prem / 2, prem * 2, 100 + prem], f"({money(offer)} − {money(price, 0)}) ÷ {money(price, 0)} = {prem}%.",
                 fmt=lambda x: f"{x:g}%")


def _gen_days_to_cover(rng):
    short = rng.choice([5, 10, 12, 20, 30])
    vol = rng.choice([1, 2, 4, 5])
    return num_q(f"{short} million shares of a stock are sold short, and about {vol} million shares trade each day. "
                 f"What's the 'days to cover'?",
                 short / vol, [short * vol, vol / short, short + vol], f"{short}M ÷ {vol}M per day = {short / vol:g} days.",
                 fmt=lambda x: f"{x:g} days")


def _dilution_calc(v):
    before = v["own"] / v["shares"] * 100
    after = v["own"] / (v["shares"] + v["new"]) * 100
    return (f"Before: you own **{before:.3f}%** of the company. After {v['new']:,} million new shares: **{after:.3f}%**.\n\n"
            f"Your slice got {100 - after / before * 100:.1f}% smaller, even though you didn't sell anything.",
            pie("Ownership after the offering", ["Old shares", "New shares"], [v["shares"], v["new"]]))


UNIT = ("Catalysts", "The events that can make a stock suddenly move.", [

    L("what-is-a-catalyst", "What is a catalyst?", 9, [
        ("""### A spark for a stock

In science, a **catalyst** is something that speeds up a reaction. In investing, a **catalyst** is an **event that can make a stock's price move**, sometimes a lot, sometimes fast.

A catalyst is basically **new information** that changes what people think a company is worth.""",
         line("A stock reacting to a catalyst (made-up)", ["Mon", "Tue", "Wed", "Thu", "Fri", "Mon", "Tue"],
              {"Price": [50, 50.5, 49.8, 50.2, 58, 59, 58.5]}, "$", note="Big news on Friday caused the jump.")),
        ("""### Examples of catalysts

- **Earnings reports** (the most common!)
- **New products** being launched
- **Government approvals**, like a new medicine being approved
- **Mergers:** one company buying another
- **Analyst upgrades or downgrades**
- **Economic news**, like interest rate changes
- **Lawsuits** or scandals""",
         icons([("📊 Earnings", "results vs. expectations"), ("🚀 Products", "launches and recalls"), ("💊 Approvals", "FDA decisions"),
                ("🤝 Mergers", "buyouts and deals"), ("🏛️ Economy", "rates, jobs, inflation"), ("⚖️ Legal", "lawsuits, investigations")],
               "Common catalysts")),
        """### Why catalysts move prices

Remember: a stock's price reflects what investors **expect**. When new information arrives, people update their expectations, and the price adjusts.

- News **better** than expected → the price often rises.
- News **worse** than expected → the price often falls.
- News that was **already expected** → the price may barely move.""",
        ("""### Company catalysts vs. market catalysts

Some catalysts affect **one company** (like its earnings or a new product).

Others affect **the whole market** or a whole industry at once (like an interest rate decision or a big economic report).

On a day with big market news, even companies with no news of their own can move a lot.""",
         compare("Company catalyst", ["Affects one company", "Earnings, products, deals", "Example: a phone maker launches a new phone"],
                 "Market catalyst", ["Affects many companies", "Interest rates, jobs, inflation", "Example: the Fed raises rates"])),
        """### Catalysts are not predictions

Knowing a catalyst is coming doesn't tell you **which way** the stock will move. It just tells you that a move **might** happen.

That's what this site's catalyst tracker is for: it helps you **see** upcoming events and understand why a stock might be moving. It's a learning and research tool, not a crystal ball.""",
    ], [
        Q("What is a catalyst in investing?", ["An event that can make a stock's price move", "A type of stock", "A bank account",
          "A chemistry class"], 0, "Catalysts are price-moving events."),
        Q("Which is the most common company catalyst?", ["Earnings reports", "The CEO's birthday", "Office parties", "Logo colors"], 0,
          "Earnings come out four times a year."),
        Q("Why do catalysts move prices?", ["They give new information that changes expectations", "They're random",
          "The exchange moves them", "They don't"], 0, "New info updates what people expect."),
        Q("News worse than expected usually makes a price...", ["Fall", "Rise", "Stay frozen", "Split"], 0, "Disappointment pushes prices down."),
        Q("News that was already expected might make the price...", ["Barely move", "Always double", "Go to zero", "Stop trading"], 0,
          "Expected news is often priced in."),
        Q("Which is a market-wide catalyst?", ["An interest rate decision", "One company's new product", "One CEO quitting",
          "One store opening"], 0, "Rate decisions affect many companies."),
        Q("Which is a company catalyst?", ["A company's earnings report", "A national jobs report", "An interest rate change",
          "Inflation data"], 0, "Earnings affect one company."),
        Q("Does knowing a catalyst is coming tell you which way the stock will go?", ["No, only that it might move",
          "Yes, always up", "Yes, always down", "Only on Mondays"], 0, "Direction is uncertain."),
        Q("What is the catalyst tracker on this site for?", ["Seeing upcoming events and understanding moves",
          "Guaranteed predictions", "Buying stocks automatically", "Playing games"], 0, "It's a research tool."),
        Q("Which is an example of a catalyst?", ["A medicine getting government approval", "A sunny day", "A company's logo",
          "The office address"], 0, "Approvals can change a company's future."),
        Q("Can a stock move on a day it has no news of its own?", ["Yes, if there's big market news", "No, never",
          "Only on weekends", "Only if it splits"], 0, "Market catalysts affect many stocks."),
        Q("In science, a catalyst...", ["Speeds up a reaction", "Stops everything", "Is a type of cat", "Is a stock"], 0,
          "The investing meaning borrows this idea."),
    ], activity=sort("Company or market catalyst?", "Does each event mainly affect one company or the whole market?",
                     ["One company", "Whole market"], [
        ("A sneaker company reports earnings", "One company"), ("The Federal Reserve raises interest rates", "Whole market"),
        ("A drug gets FDA approval", "One company"), ("The monthly jobs report comes out", "Whole market"),
        ("A video game company delays its big game", "One company"), ("Inflation comes in much higher than expected", "Whole market"),
    ])),

    L("scheduled-vs-surprise", "Scheduled vs. surprise catalysts", 9, [
        ("""### Two kinds of catalysts

Catalysts come in two flavors:
- **Scheduled:** everyone knows the date ahead of time.
- **Surprise (unscheduled):** they pop up without warning.""",
         compare("Scheduled", ["Earnings dates", "FDA decision dates", "Fed meetings", "Product events", "Economic reports"],
                 "Surprise", ["Buyout offers", "Lawsuits", "CEO suddenly leaving", "Accidents or recalls", "Profit warnings"])),
        """### Scheduled catalysts

Because scheduled events are known, investors can **prepare**. Prices sometimes start moving **before** the event as people position themselves.

Examples:
- **Earnings reports** (dates announced weeks ahead)
- **Federal Reserve meetings** (scheduled about 8 times a year)
- **Economic reports** like jobs and inflation data
- **Investor days** and product launch events""",
        ("""### Surprise catalysts

Surprise events are harder: nobody can prepare for them. They often cause the **biggest, fastest moves** because they're totally unexpected.

Examples: a company gets a buyout offer, a CEO resigns suddenly, a product is recalled, a big lawsuit is filed, or a factory has an accident.""",
         line("A surprise catalyst: sudden gap (made-up)", ["Mon", "Tue", "Wed", "Thu", "Fri"], {"Price": [40, 40.4, 39.9, 31, 30.5]}, "$",
              note="Unexpected bad news overnight caused a gap down Thursday.")),
        """### Overnight news and gaps

Lots of big news comes out **outside market hours**, like early morning or evening. When trading starts again, the stock may **gap**, opening at a very different price than it closed.

Gaps happen with both kinds of catalysts, but they're especially common with earnings (released before or after hours) and surprise news.""",
        ("""### Calendars help

Since scheduled catalysts have dates, you can track them on a calendar. That's exactly what the **Upcoming catalysts** page on this site does for earnings dates.

Knowing what's coming helps you understand **why** a stock is moving, and remember that a stock with earnings this week could swing more than usual.""",
         table("A sample catalyst calendar (made-up)", ["Date", "Event", "Type"],
               [["Mon", "Company A earnings (after close)", "Scheduled"], ["Wed", "Fed interest rate decision", "Scheduled"],
                ["Thu", "Inflation (CPI) report", "Scheduled"], ["???", "A surprise buyout offer", "Surprise"]])),
    ], [
        Q("What is a scheduled catalyst?", ["An event with a date known ahead of time", "A surprise event", "A dividend", "A split"], 0,
          "Scheduled = known in advance."),
        Q("Which is a scheduled catalyst?", ["An earnings report", "A sudden lawsuit", "A surprise buyout offer", "A factory fire"], 0,
          "Earnings dates are announced ahead."),
        Q("Which is a surprise catalyst?", ["A CEO suddenly resigning", "A Fed meeting", "An earnings report", "A jobs report"], 0,
          "Nobody knew it was coming."),
        Q("Why do surprise catalysts often cause the biggest moves?", ["Nobody could prepare for them", "They're always good",
          "They're scheduled", "They don't"], 0, "Unexpected news can shift expectations a lot."),
        Q("About how many times a year does the Fed hold scheduled meetings?", ["About 8", "About 100", "Once", "Every day"], 0,
          "The Fed's committee meets about eight times a year."),
        Q("What is a gap?", ["When a stock opens at a very different price than it closed", "A space in a building",
          "The spread", "A dividend"], 0, "Gaps often happen after overnight news."),
        Q("Why might prices move BEFORE a scheduled event?", ["Investors prepare and position ahead of time", "It's required",
          "Scheduled events are secret", "They don't"], 0, "Known events let people act early."),
        Q("A profit warning is usually a...", ["Surprise catalyst", "Scheduled catalyst", "Dividend", "Stock split"], 0,
          "It comes between normal reports."),
        Q("What does the Upcoming catalysts page help you do?", ["Track scheduled earnings dates", "Predict lawsuits",
          "Guarantee profits", "Buy stocks"], 0, "It's a calendar of scheduled events."),
        Q("A product recall is usually...", ["A surprise catalyst", "A scheduled catalyst", "A dividend date", "An IPO"], 0,
          "Recalls aren't planned."),
        Q("Economic reports like jobs data are...", ["Scheduled", "Surprises", "Secret", "Random"], 0, "They come out on set dates."),
        Q("Why does lots of big news come out outside market hours?", ["So everyone gets it before trading resumes",
          "Markets are open 24/7", "News is illegal during the day", "It doesn't"], 0, "It gives everyone time to read it."),
    ], activity=sort("Scheduled or surprise?", "Sort each catalyst.", ["Scheduled", "Surprise"], [
        ("Quarterly earnings report", "Scheduled"), ("Sudden buyout offer", "Surprise"), ("Federal Reserve meeting", "Scheduled"),
        ("Factory accident", "Surprise"), ("Monthly inflation report", "Scheduled"), ("CEO unexpectedly quits", "Surprise"),
        ("FDA decision date announced months ago", "Scheduled"),
    ])),

    L("fda-biotech", "FDA decisions and biotech", 10, [
        ("""### Making new medicine

**Biotech** and drug companies spend years creating new medicines. In the U.S., a new drug must be approved by the **FDA** (Food and Drug Administration) before it can be sold.

Getting a drug approved is long, expensive, and uncertain. That makes FDA news one of the most powerful catalysts.""",
         flow([("🔬", "Lab research", "years"), ("🧪", "Phase 1", "small safety test"), ("👥", "Phase 2", "does it work?"),
               ("🏥", "Phase 3", "big test, many patients"), ("🏛️", "FDA review", "approve or not")], "A drug's long journey")),
        """### Clinical trials

Before approval, drugs go through **clinical trials**, which are tests in people, in phases:
- **Phase 1:** a small group, mainly to check if it's **safe**.
- **Phase 2:** a bigger group, to see if it **works** and find the right dose.
- **Phase 3:** a large group, often thousands, to confirm it works and is safe.

Most drugs that start trials **never** get approved. Many fail along the way.""",
        ("""### Why biotech stocks swing so much

Imagine a small company with **one** promising drug. Its whole future depends on that drug.

- Trial results are great → the stock might **double**.
- Trial fails → the stock might **lose most of its value** in a day.

These are called **binary events**: there are basically two outcomes, and they're very different.""",
         line("Two possible outcomes for a one-drug company (made-up)", ["Before", "Results day", "Week after"],
              {"If it works": [10, 22, 24], "If it fails": [10, 3, 2.5]}, "$")),
        """### The FDA decision date

When a company asks the FDA to approve a drug, the FDA usually sets a target date to decide. This is often called the **PDUFA date** (after a law called the Prescription Drug User Fee Act).

Because the date is known, it's a **scheduled** catalyst. But the outcome is uncertain, and sometimes the FDA asks for more information or delays the decision.""",
        ("""### Big drug companies vs. small biotechs

- **Big drug companies** have many drugs, so one failure usually doesn't crush the stock.
- **Small biotechs** may have just one or two drugs, so a single result can make or break them.

This is diversification again! One company with many products spreads out its risk.""",
         compare("Big drug company", ["Dozens of drugs", "One failure = small dent", "Steadier stock"],
                 "Small biotech", ["One or two drugs", "One failure = huge drop", "Very risky stock"])),
    ], [
        Q("What does the FDA do for new medicines?", ["Decides whether they can be sold in the U.S.", "Makes the medicine",
          "Sets stock prices", "Sells medicine in stores"], 0, "The FDA approves drugs."),
        Q("What is a clinical trial?", ["A test of a drug in people", "A court case", "A stock exchange", "A type of dividend"], 0,
          "Trials test safety and whether drugs work."),
        Q("Phase 1 trials mainly check...", ["Whether a drug is safe", "How much it costs", "The stock price", "The logo"], 0,
          "Phase 1 is about safety."),
        Q("Phase 3 trials usually involve...", ["A large group of patients", "Only one person", "Only animals", "No people"], 0,
          "Phase 3 is the biggest test."),
        Q("Do most drugs that start trials get approved?", ["No, most never get approved", "Yes, almost all", "Exactly half",
          "All of them"], 0, "Many fail along the way."),
        Q("What is a 'binary event'?", ["An event with two very different possible outcomes", "A computer error",
          "A boring event", "A dividend"], 0, "Like pass or fail."),
        Q("Why can a small biotech stock drop a lot on a failed trial?", ["Its future may depend on that one drug",
          "Biotech stocks are illegal", "The FDA owns it", "It can't"], 0, "Little diversification = big risk."),
        Q("What is a PDUFA date?", ["The FDA's target date to decide on a drug", "A holiday", "An IPO date", "A dividend date"], 0,
          "It's the scheduled decision date."),
        Q("Is an FDA decision date scheduled or a surprise?", ["Scheduled, but the outcome is uncertain", "Always a surprise",
          "Secret", "Random"], 0, "Known date, unknown result."),
        Q("Why is one failure less damaging for a big drug company?", ["It has many other drugs", "It's not allowed to fail",
          "Big companies never test drugs", "It is just as damaging"], 0, "Diversification across products."),
        Q("Can the FDA delay a decision?", ["Yes, it can ask for more info or delay", "No, never", "Only on weekends",
          "Only for big companies"], 0, "Delays happen."),
        Q("Phase 2 trials mainly check...", ["Whether the drug works and the right dose", "The company's taxes",
          "If people like the color", "Stock splits"], 0, "Phase 2 tests effectiveness."),
    ], activity=order("A drug's journey", "Put the steps a new medicine goes through in order.", [
        "Scientists discover a promising idea in the lab", "Phase 1 trial checks safety in a small group",
        "Phase 2 trial checks if it works", "Phase 3 trial tests it on many patients", "The FDA reviews it and decides"])),

    L("mergers-acquisitions", "Mergers and acquisitions", 10, [
        ("""### When companies combine

- An **acquisition** is when one company **buys** another.
- A **merger** is when two companies **combine** into one.

People often say **M&A** (mergers and acquisitions) for both. These deals are big catalysts for the companies involved.""",
         flow([("🏢", "Buyer", "wants to grow"), ("🤝", "Makes an offer", "e.g. $60 a share"), ("🏬", "Target", "the company being bought"),
               ("✅", "Deal closes", "after approvals")])),
        ("""### The takeover premium

When a company offers to buy another, it usually pays **more** than the current stock price. This extra is called the **premium**.

If a stock trades at **$50** and a buyer offers **$65** per share, the premium is **30%**.

That's why the **target's** stock often **jumps** toward the offer price when a deal is announced.""",
         bars("Target stock before and after a buyout offer", ["Day before", "Offer price", "Day after"], [50, 65, 63.5], "$",
              colors=["#CED7D8", "#316879", "#4FB3A9"], note="It usually trades a bit below the offer until the deal closes.")),
        """### Why buy another company?

Companies buy others to:
- **Grow faster** by adding new customers or products
- **Get new technology** instead of building it
- **Remove a competitor**
- **Save money** by combining offices, factories, or teams (often called **synergies**)""",
        ("""### What about the buyer's stock?

The **buyer's** stock can go either way:
- It might **rise** if investors think it's a smart deal.
- It might **fall** if investors think the buyer is **overpaying**, or taking on too much debt to pay for it.

Deals can be paid with **cash**, with the buyer's **own shares**, or a mix.""",
         compare("Target company", ["Usually jumps toward the offer", "Shareholders get the premium", "Risk: deal falls apart"],
                 "Buyer company", ["Could rise or fall", "Depends if it's a smart price", "Risk: overpaying or too much debt"])),
        """### Deals can fall apart

Announced deals don't always happen. They might need approval from:
- **Shareholders** of the companies
- **Government regulators**, who check whether the deal would hurt competition (antitrust laws)

If a deal is blocked or cancelled, the target's stock often **drops back** toward where it was. That's why it usually trades a bit **below** the offer price until the deal is done.""",
    ], [
        Q("What is an acquisition?", ["One company buying another", "A company splitting its stock", "A dividend", "A loan"], 0,
          "Acquire = buy."),
        Q("What does M&A stand for?", ["Mergers and acquisitions", "Money and assets", "Markets and analysts", "Monthly and annual"], 0,
          "M&A covers deals between companies."),
        Q("What is a takeover premium?", ["The extra a buyer pays above the current price", "A discount", "A fee for trading",
          "A tax"], 0, "Buyers usually pay more than market price."),
        Q("A stock trades at $50 and the buyer offers $65. What's the premium?", ["30%", "15%", "65%", "50%"], 0,
          "($65 − $50) ÷ $50 = 30%."),
        Q("When a buyout is announced, the target's stock usually...", ["Jumps toward the offer price", "Falls to zero",
          "Stays the same", "Stops existing immediately"], 0, "The offer sets a higher value."),
        Q("Why might the buyer's stock fall after announcing a deal?", ["Investors think it's overpaying", "It always rises",
          "Buyers never pay", "It can't change"], 0, "Overpaying or too much debt can worry investors."),
        Q("What are 'synergies'?", ["Savings from combining two companies", "A type of stock", "A drink", "A lawsuit"], 0,
          "Combining can cut costs."),
        Q("Who might need to approve a big deal?", ["Shareholders and government regulators", "Only the CEO's family",
          "Customers", "Nobody"], 0, "Deals often need approvals."),
        Q("What do antitrust regulators check?", ["Whether a deal would hurt competition", "The stock price", "The logo",
          "Office sizes"], 0, "They protect competition."),
        Q("Why does a target often trade a bit BELOW the offer price?", ["There's a chance the deal falls apart", "Offers are fake",
          "It's required by law", "It doesn't"], 0, "The gap reflects deal risk."),
        Q("If a deal is cancelled, the target's stock often...", ["Drops back toward its old price", "Doubles",
          "Stays at the offer", "Splits"], 0, "The premium disappears."),
        Q("Which is a reason companies buy others?", ["To get new technology", "To lower their sales", "To pay more taxes",
          "To make fewer products"], 0, "Buying can be faster than building."),
        G(_gen_premium),
    ], activity=scenario("Deal day", "Think about both companies.",
                         "Big Co. offers to buy Small Co. for $40 a share. Small Co. traded at $30 yesterday. What usually happens to Small Co.'s stock today?",
                         [("It jumps close to $40, but usually stays a bit below it",
                           "Right! The offer sets a new value, but there's some risk the deal doesn't close, so it trades a little under $40.", True),
                          ("It falls, because being bought is bad", "Usually the target rises, because the buyer pays a premium.", False),
                          ("It goes way above $40 right away", "Not usually, unless investors expect a higher competing offer.", False)])),

    L("analyst-ratings", "Upgrades and downgrades", 9, [
        ("""### Analyst ratings

Besides estimating earnings, analysts give stocks **ratings**: their opinion on whether a stock might do better or worse than others.

Common ratings:
- **Buy** (also called Outperform or Overweight)
- **Hold** (also called Neutral or Market Perform)
- **Sell** (also called Underperform or Underweight)""",
         scale("Analyst ratings", "Negative", "Positive", [("Sell", 10), ("Hold", 50), ("Buy", 90)])),
        ("""### Upgrades and downgrades

When an analyst **changes** a rating, that's news:
- **Upgrade:** a better rating (like Hold → Buy)
- **Downgrade:** a worse rating (like Buy → Hold)

Upgrades and downgrades from well-known analysts can move a stock for a day or two, especially when they surprise people.""",
         compare("Upgrade", ["Hold → Buy", "Sell → Hold", "Often a short-term pop 📈"],
                 "Downgrade", ["Buy → Hold", "Hold → Sell", "Often a short-term dip 📉"])),
        ("""### Price targets

Analysts also give a **price target**: where they think the stock might trade in about 12 months.

If a stock is $80 and an analyst sets a $100 target, they think it could rise about 25%.

Price targets change all the time, and different analysts can have wildly different targets for the same stock.""",
         bars("Different analysts' price targets (made-up)", ["Today's price", "Analyst A", "Analyst B", "Analyst C"], [80, 70, 95, 120], "$",
              colors=["#CED7D8", "#F47A60", "#4FB3A9", "#316879"], note="Same stock, very different opinions!")),
        """### Take ratings with a grain of salt

Some things to know:
- Analysts give far more **Buy** ratings than **Sell** ratings. True Sell ratings are pretty rare.
- Some analysts work for banks that also do business with the company, which can create **conflicts of interest**.
- Analysts are often wrong, just like everyone else.""",
        """### Using ratings wisely

Ratings are **opinions**, not facts. A good way to use them is to read **why** the analyst changed their view: what changed about the business?

That reasoning can teach you a lot. But no rating, from anyone, is a guarantee, and this site doesn't tell you to buy or sell anything based on them.""",
    ], [
        Q("What is an analyst rating?", ["An opinion on how a stock might do", "A guarantee", "A stock price", "A company's profit"], 0,
          "Ratings are opinions."),
        Q("Which rating is the most positive?", ["Buy", "Hold", "Sell", "Neutral"], 0, "Buy/Outperform is positive."),
        Q("'Outperform' usually means the same as...", ["Buy", "Sell", "Hold", "Split"], 0, "Outperform is a buy-type rating."),
        Q("'Neutral' usually means the same as...", ["Hold", "Buy", "Sell", "Strong buy"], 0, "Neutral is a hold-type rating."),
        Q("What is an upgrade?", ["A better rating, like Hold → Buy", "A worse rating", "A stock split", "A new CEO"], 0,
          "Upgrade = more positive."),
        Q("What is a downgrade?", ["A worse rating, like Buy → Hold", "A better rating", "A dividend", "An IPO"], 0,
          "Downgrade = more negative."),
        Q("What is a price target?", ["Where an analyst thinks the stock might trade in about a year", "Today's price",
          "The IPO price", "A guaranteed price"], 0, "It's a 12-month guess."),
        Q("A stock is $80 and the target is $100. The analyst thinks it could rise about...", ["25%", "20%", "100%", "80%"], 0,
          "($100 − $80) ÷ $80 = 25%."),
        Q("Which ratings are pretty rare?", ["True Sell ratings", "Buy ratings", "Hold ratings", "All are equally common"], 0,
          "Analysts give far more buys than sells."),
        Q("Are analyst ratings facts?", ["No, they're opinions", "Yes", "Only Buy ratings are", "Only on Mondays"], 0,
          "Opinions can be wrong."),
        Q("What's the most useful part of an upgrade or downgrade to read?", ["Why the analyst changed their view",
          "The analyst's name only", "The font", "The date only"], 0, "The reasoning teaches you about the business."),
        Q("Can different analysts have very different price targets?", ["Yes", "No, they're always equal", "Only for banks",
          "Only after splits"], 0, "Opinions vary widely."),
    ], activity=sort("Upgrade or downgrade?", "Sort each rating change.", ["Upgrade", "Downgrade"], [
        ("Hold → Buy", "Upgrade"), ("Buy → Hold", "Downgrade"), ("Sell → Hold", "Upgrade"), ("Outperform → Underperform", "Downgrade"),
        ("Neutral → Outperform", "Upgrade"), ("Overweight → Neutral", "Downgrade"),
    ])),

    L("offerings-dilution", "Share offerings and dilution", 10, [
        ("""### Selling more slices

Sometimes a company that's already public sells **new shares** to raise more money. This is called a **secondary offering** (or a **follow-on offering**).

New shares mean the pizza gets cut into **more slices**. Each existing slice now represents a **smaller** piece of the company. This is called **dilution**.""",
         pie("After a 25% share offering", ["Old shares (80%)", "New shares (20%)"], [80, 20],
             note="Old owners went from 100% of the company to 80% combined.")),
        ("""### Dilution in numbers

Say a company has **100 million** shares and you own **1 million**. You own **1%**.

The company sells **25 million** new shares. Now there are **125 million** shares, and your 1 million is only **0.8%** of the company.

You didn't sell anything, but your slice got smaller!""",
         bars("Your ownership", ["Before offering", "After offering"], [1.0, 0.8], "%", colors=["#316879", "#F47A60"])),
        """### Why stocks often dip on offerings

When an offering is announced, the stock often **falls**, because:
- Each share now owns a smaller piece of the profits (**EPS can drop**).
- New shares are often sold at a **discount** to the current price.
- Investors might wonder **why** the company needs money.""",
        ("""### Not always bad

Raising money isn't automatically bad. It depends on **what the money is for**:
- Building a new factory that could boost future profits → could be smart.
- Just paying bills because the business is losing money → more worrying.

Young companies, like many biotechs, often sell shares several times to fund research before they make any profit.""",
         compare("Could be a good sign", ["Money for growth", "Big new project", "Strong demand for shares"],
                 "Could be a warning sign", ["Money just to survive", "Keeps happening again and again", "Business losing cash"])),
        """### Other ways shares get diluted

Dilution can also happen slowly through:
- **Stock-based pay:** many companies pay workers partly in shares.
- **Convertible bonds:** loans that can turn into shares later.
- **Using shares to buy other companies.**

Checking whether a company's **share count** keeps growing over the years is a good habit.""",
    ], [
        Q("What is a secondary offering?", ["A public company selling new shares", "A company's first IPO", "A dividend",
          "A stock split"], 0, "It's selling more shares after the IPO."),
        Q("What is dilution?", ["Each existing share owning a smaller piece of the company", "Adding water to juice",
          "A dividend increase", "A price rise"], 0, "More shares = smaller slices."),
        Q("You own 1 million of 100 million shares. The company adds 25 million shares. What do you own now?", ["0.8%", "1%", "1.25%", "4%"], 0,
          "1M ÷ 125M = 0.8%."),
        Q("Why do stocks often fall when an offering is announced?", ["Ownership and EPS get diluted", "Offerings double profits",
          "They're illegal", "They never fall"], 0, "Each share's piece shrinks."),
        Q("New shares in an offering are often sold...", ["At a discount to the current price", "At double the price",
          "For free", "Only to the CEO"], 0, "Discounts attract buyers."),
        Q("Is raising money always bad?", ["No, it depends on what it's used for", "Yes, always", "Yes, it's illegal",
          "Only for big companies"], 0, "Funding growth can be smart."),
        Q("Which is a more worrying reason to sell shares?", ["Just to pay bills because the business is losing money",
          "To build a promising new factory", "To fund strong growth", "None"], 0, "Survival funding is a warning sign."),
        Q("What is stock-based pay?", ["Paying workers partly in company shares", "Paying with stocks of other companies",
          "A type of dividend", "A tax"], 0, "It can slowly dilute owners."),
        Q("What is a convertible bond?", ["A loan that can turn into shares later", "A bond that becomes a car", "A savings account",
          "A dividend"], 0, "Converting adds new shares."),
        Q("Why do young biotechs often sell shares several times?", ["To fund research before making profits", "For fun",
          "Because they're required", "To pay dividends"], 0, "Research is expensive."),
        Q("What's a good habit to spot dilution?", ["Check if the share count keeps growing", "Look at the logo",
          "Count the offices", "Watch the CEO's car"], 0, "Rising share counts mean dilution."),
        Q("When a company issues new shares, EPS can...", ["Drop, since profit is split among more shares", "Always rise",
          "Never change", "Become negative automatically"], 0, "More shares, same profit = lower EPS."),
        G(_gen_dilution),
    ], activity=calc("Dilution calculator", "See how new shares shrink your slice of the company.",
                     [("shares", "Shares before (millions)", 100, 1, 100000, 10), ("new", "New shares sold (millions)", 20, 0, 100000, 5),
                      ("own", "Shares you own (millions)", 1, 1, 100000, 1)], _dilution_calc)),

    L("index-changes", "Index additions and removals", 9, [
        ("""### What's an index?

An **index** is a list of stocks used to track a part of the market. The most famous is the **S&P 500**, which includes about 500 of the biggest U.S. companies. (This site's stock search covers the S&P 500!)

You'll learn more about indexes in Unit 7. For now, here's why **joining** or **leaving** one can be a catalyst.""",
         icons([("S&P 500", "about 500 big U.S. companies"), ("Dow Jones", "30 giant U.S. companies"), ("Nasdaq-100", "100 big Nasdaq companies")],
               "Famous indexes")),
        ("""### Index funds must follow the list

Trillions of dollars are invested in **index funds**, which own **every** stock in an index.

So when a company is **added** to the S&P 500, all those funds must **buy** its shares. When a company is **removed**, they must **sell**.

That's a lot of forced buying or selling, all at once!""",
         flow([("📢", "Announcement", "Company X joins the S&P 500"), ("🏦", "Index funds", "must buy X"),
               ("📈", "Big demand", "lots of buying"), ("📅", "Effective date", "funds finish buying")])),
        """### The typical reaction

When an addition is announced, the stock often **jumps**, because investors know index funds will need to buy.

A removal can push a stock **down**, since funds will need to sell.

The changes are announced a few days before they happen (the **effective date**), so the move often happens right after the announcement.""",
        ("""### How companies get picked

For the S&P 500, a committee picks companies based on rules like:
- Being a U.S. company
- Being big enough (a high market cap)
- Having positive earnings recently
- Having enough shares that trade freely

Companies are usually removed when they shrink, get bought, or no longer fit the rules.""",
         table("S&P 500 rules (simplified)", ["Rule", "Why"],
               [["U.S. company", "It's a U.S. index"], ["Large market cap", "It's for big companies"],
                ["Profitable lately", "Shows a real business"], ["Enough shares trade", "Funds need to be able to buy"]])),
        """### Not a forever boost

The jump from being added doesn't guarantee anything long-term. After the index funds finish buying, the stock goes back to being driven by the business itself: earnings, growth, and the economy.

Index changes are a great example of how **supply and demand** can move prices for reasons that have nothing to do with the company's products.""",
    ], [
        Q("What is a stock index?", ["A list of stocks used to track part of the market", "A single company", "A bank", "A dividend"], 0,
          "Indexes track groups of stocks."),
        Q("About how many companies are in the S&P 500?", ["About 500", "30", "100", "5,000"], 0, "It's about 500 big U.S. companies."),
        Q("What do index funds do?", ["Own every stock in an index", "Pick only a few stocks", "Lend money", "Set prices"], 0,
          "They copy the index."),
        Q("When a company is added to the S&P 500, index funds must...", ["Buy its shares", "Sell its shares", "Ignore it",
          "Close"], 0, "They need to own every stock in the index."),
        Q("Why does a stock often jump when added to an index?", ["Index funds will need to buy it", "It becomes free",
          "Its profits double", "It splits"], 0, "Forced buying creates demand."),
        Q("When a company is removed from an index, funds must...", ["Sell its shares", "Buy more", "Pay a dividend", "Nothing"], 0,
          "They no longer hold it."),
        Q("What is the 'effective date'?", ["The day the index change actually happens", "The announcement day", "An IPO",
          "A holiday"], 0, "Changes are announced before they take effect."),
        Q("Which is one rule for joining the S&P 500?", ["Being a large U.S. company", "Having a cool logo", "Being in Europe",
          "Never making profit"], 0, "Size and U.S. status matter."),
        Q("Does joining an index guarantee long-term gains?", ["No", "Yes", "Only for tech", "Only for a year"], 0,
          "Afterward, the business drives the price."),
        Q("Index changes show how prices can move because of...", ["Supply and demand", "The weather", "The CEO's mood",
          "Holidays"], 0, "Forced buying or selling shifts supply and demand."),
        Q("Who picks S&P 500 companies?", ["A committee using rules", "Random lottery", "The companies themselves", "Customers"], 0,
          "A committee applies the rules."),
        Q("Why might a company be removed from the S&P 500?", ["It shrank or got bought", "It grew too fast", "It paid a dividend",
          "It moved offices"], 0, "Shrinking or being acquired are common reasons."),
    ], activity=scenario("Index news", "Think about index funds.",
                         "After the market closes, it's announced that a company will join the S&P 500 next week. What usually happens to its stock the next morning?",
                         [("It often rises, since index funds will have to buy shares", "Yes! Investors expect lots of buying, so the price often jumps.", True),
                          ("It falls, since funds will sell", "Funds SELL when a company is removed, not added.", False),
                          ("Index news never matters", "Because so much money follows indexes, it often does matter.", False)])),

    L("buybacks", "Stock buybacks", 9, [
        ("""### A company buying itself

A **buyback** (or **share repurchase**) is when a company uses its own cash to **buy its shares** back from investors.

Those shares are usually retired, so there are **fewer slices** of the pizza left. It's the opposite of dilution!""",
         pie("After a 10% buyback", ["Remaining shares (90%)", "Bought back & retired (10%)"], [90, 10])),
        ("""### Why buybacks can boost EPS

Remember: **EPS = profit ÷ shares**.

If profit stays at **$100 million** and shares drop from **100 million** to **90 million**:
- Before: EPS = **$1.00**
- After: EPS = **$1.11**

Each remaining share now owns a bigger piece of the profit.""",
         bars("EPS before and after a 10% buyback (same profit)", ["Before", "After"], [1.00, 1.11], "$", colors=["#CED7D8", "#316879"])),
        """### Why companies do buybacks

- They have **extra cash** and think their stock is a good value.
- It's a way to **return money to shareholders**, like dividends, but different.
- It can make EPS grow even if profits are flat.

When a company announces a big new buyback, the stock sometimes rises, since it signals confidence and creates demand for shares.""",
        ("""### Buybacks vs. dividends

Both give cash back to shareholders, but differently:
- **Dividends:** everyone gets cash directly.
- **Buybacks:** shareholders who sell get cash, and those who stay own a bigger slice.

Buybacks are also more flexible. A company can slow them down easily, while cutting a dividend often upsets investors.""",
         compare("Dividends", ["Cash sent to every shareholder", "Regular and expected", "Cutting one is big news"],
                 "Buybacks", ["Company buys its own shares", "Remaining owners get bigger slices", "Easier to slow down"])),
        """### The debate

Not everyone loves buybacks. Critics say:
- Companies sometimes buy back stock when the price is **high**, which wastes money.
- The money could be used for **research, workers, or growth** instead.
- Buybacks can make EPS look better without the business really improving.

Like everything, it depends on the price paid and the company's situation.""",
    ], [
        Q("What is a stock buyback?", ["A company buying its own shares", "A customer returning a product", "A dividend",
          "An IPO"], 0, "Companies repurchase their own shares."),
        Q("What happens to the share count after a buyback?", ["It goes down", "It goes up", "It stays the same", "It doubles"], 0,
          "Fewer shares remain."),
        Q("A buyback is the opposite of...", ["Dilution", "A dividend", "Profit", "Revenue"], 0, "Dilution adds shares; buybacks remove them."),
        Q("How can a buyback raise EPS?", ["The same profit is split among fewer shares", "It raises revenue",
          "It lowers taxes", "It can't"], 0, "Fewer shares = higher EPS."),
        Q("Profit $100M, shares go from 100M to 90M. New EPS?", ["About $1.11", "$1.00", "$0.90", "$10"], 0, "$100M ÷ 90M ≈ $1.11."),
        Q("Why might a company do a buyback?", ["It has extra cash and thinks the stock is a good value", "It has no cash",
          "It's required by law", "To dilute shareholders"], 0, "Buybacks return cash and signal confidence."),
        Q("How are buybacks different from dividends?", ["Dividends send cash to everyone; buybacks shrink the share count",
          "They're exactly the same", "Buybacks are illegal", "Dividends reduce shares"], 0, "Different ways to return cash."),
        Q("Which is easier for a company to slow down without upsetting investors?", ["Buybacks", "Dividends", "Neither", "Both equally"], 0,
          "Dividend cuts are big news."),
        Q("What's one criticism of buybacks?", ["Companies may buy when the price is high", "They always lose money",
          "They're illegal", "They increase the share count"], 0, "Overpaying wastes cash."),
        Q("A big new buyback announcement can make a stock...", ["Sometimes rise", "Always crash", "Stop trading", "Split"], 0,
          "It signals confidence and adds demand."),
        Q("Could buyback money be used for something else?", ["Yes, like research or growth", "No", "Only for dividends", "Only taxes"], 0,
          "That's part of the debate."),
        Q("Can buybacks make EPS grow even if profits are flat?", ["Yes", "No", "Only for banks", "Only after a split"], 0,
          "Fewer shares lifts EPS."),
        G(_gen_buyback_eps),
    ], activity=calc("Buyback calculator", "See how a buyback changes EPS when profit stays the same.",
                     [("profit", "Profit ($ millions)", 500, 1, 100000, 10), ("shares", "Shares before (millions)", 250, 1, 50000, 10),
                      ("pct", "Shares bought back (%)", 10, 0, 50, 1)],
                     lambda v: (f"EPS before: **{money(v['profit'] / v['shares'])}**. After buying back {v['pct']}%: "
                                f"**{money(v['profit'] / (v['shares'] * (1 - v['pct'] / 100)))}**.",
                                bars("EPS", ["Before", "After"], [round(v["profit"] / v["shares"], 2),
                                                                   round(v["profit"] / (v["shares"] * (1 - v["pct"] / 100)), 2)], "$",
                                     colors=["#CED7D8", "#316879"])))),

    L("short-squeeze", "Short sellers and short squeezes", 10, [
        ("""### Betting on a fall

Most investors make money when a stock goes **up**. **Short sellers** try to make money when a stock goes **down**.

Here's how **short selling** works:
1. **Borrow** a share from a broker and **sell** it at today's price (say $50).
2. Later, **buy** it back (hopefully cheaper, say $40).
3. **Return** the share. The difference ($10) is the profit.""",
         flow([("🤲", "Borrow a share", ""), ("💵", "Sell it at $50", ""), ("⏳", "Wait", ""),
               ("🛒", "Buy it back at $40", ""), ("↩️", "Return it", "keep $10")], "How a short sale works")),
        """### Why shorting is very risky

If you buy a stock at $50, the most you can lose is $50 (if it goes to zero).

But if you **short** at $50 and the stock **rises** to $100, $200, or more, you have to buy it back at that higher price. There's **no limit** to how high a stock can go, so short sellers can lose **more than they started with**.""",
        ("""### Short reports

Some investors publish **short reports**: research claiming a company has serious problems, like bad accounting or overhyped products.

A short report from a well-known firm can make a stock **drop sharply** as a surprise catalyst. Sometimes the claims turn out true; sometimes they're wrong or exaggerated, and the stock recovers.""",
         line("A stock after a short report (made-up)", ["Day 1", "Day 2", "Day 3", "Day 4", "Day 5"], {"Price": [60, 45, 43, 47, 50]}, "$")),
        ("""### The short squeeze

A **short squeeze** happens when a heavily shorted stock **rises fast**. Short sellers rush to buy shares to limit their losses, and that buying pushes the price **even higher**, which forces more short sellers to buy... and so on.

It's like a stampede for the exit. Squeezes can send prices soaring for a short time, then crash back down.""",
         line("A short squeeze (made-up)", ["Wk 1", "Wk 2", "Wk 3", "Wk 4", "Wk 5", "Wk 6"], {"Price": [10, 12, 25, 60, 30, 15]}, "$",
              note="Squeezes can go up fast and come down just as fast.")),
        """### Measuring short interest

- **Short interest:** how many shares are currently sold short, often shown as a percent of available shares.
- **Days to cover:** short interest ÷ average daily trading volume. It estimates how many days it would take short sellers to buy back their shares.

High short interest means lots of people are betting on a fall. That doesn't mean a squeeze will happen, but it's part of what makes squeezes possible.""",
    ], [
        Q("What does a short seller hope will happen?", ["The stock price goes down", "The stock price goes up",
          "The company pays dividends", "Nothing changes"], 0, "Shorts profit when prices fall."),
        Q("What's the first step of short selling?", ["Borrow a share and sell it", "Buy a share", "Wait for a dividend",
          "Split the stock"], 0, "You sell borrowed shares first."),
        Q("Short at $50, buy back at $40. What's the profit per share?", ["$10", "$40", "$50", "$90"], 0, "$50 − $40 = $10."),
        Q("Why is shorting so risky?", ["A stock's price can rise without limit", "Stocks can't fall", "It's always free",
          "It isn't risky"], 0, "Losses can exceed what you started with."),
        Q("If you BUY a stock at $50, what's the most you can lose?", ["$50", "Unlimited", "$100", "$0"], 0,
          "A stock can only fall to zero."),
        Q("What is a short report?", ["Research claiming a company has serious problems", "A short movie", "A dividend notice",
          "An IPO"], 0, "Short sellers publish their case."),
        Q("What is a short squeeze?", ["A shorted stock rising fast, forcing shorts to buy and push it higher", "A juice drink",
          "A small stock split", "A dividend cut"], 0, "Forced buying feeds on itself."),
        Q("What does 'short interest' measure?", ["How many shares are sold short", "The interest rate on loans",
          "How interesting a stock is", "Dividends"], 0, "It shows how many bets against the stock exist."),
        Q("How is 'days to cover' calculated?", ["Short interest ÷ average daily volume", "Price ÷ EPS", "Shares × price",
          "Volume × price"], 0, "It estimates how long shorts would need to buy back."),
        Q("Does high short interest guarantee a squeeze?", ["No", "Yes", "Only on Fridays", "Only for tech"], 0,
          "It only makes one possible."),
        Q("What often happens after a squeeze ends?", ["Prices can crash back down", "Prices stay high forever",
          "The company closes", "Nothing"], 0, "Squeezes are usually temporary."),
        Q("Are short reports always right?", ["No, sometimes they're wrong or exaggerated", "Yes, always", "They're illegal",
          "Only for banks"], 0, "Claims can be true or false."),
        G(_gen_days_to_cover),
    ], activity=order("A short squeeze, step by step", "Put the events of a squeeze in order.", [
        "Many investors short a stock, betting it will fall", "Surprising good news makes the price rise",
        "Short sellers start losing money and buy shares to exit", "Their buying pushes the price even higher",
        "Eventually the buying runs out and the price often falls back"])),
])
