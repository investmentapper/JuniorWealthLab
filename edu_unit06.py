"""Unit 6: The economy."""

from lesson_types import (G, L, Q, bars, calc, compare, flow, icons, line, money, num_q, order, pie, scale,
                          scenario, sort, table)


def _gen_loan_interest(rng):
    amount = rng.choice([1000, 5000, 10000, 20000])
    r1 = rng.choice([3, 4, 5])
    r2 = r1 + rng.choice([2, 3])
    diff = amount * (r2 - r1) / 100
    return num_q(f"You borrow {money(amount, 0)} for one year. The interest rate rises from {r1}% to {r2}%. "
                 f"How much MORE interest would you pay for that year?",
                 diff, [amount * r2 / 100, amount * r1 / 100, r2 - r1], f"{r2 - r1}% of {money(amount, 0)} = {money(diff, 0)} more.",
                 fmt=lambda x: money(x, 0))


def _gen_cpi(rng):
    old = rng.choice([100, 200, 250, 300])
    infl = rng.choice([2, 3, 4, 5, 6, 8])
    new = old * (1 + infl / 100)
    return num_q(f"A price index was {old} last year and is {new:g} this year. What's the inflation rate?",
                 infl, [new - old if new - old != infl else infl * 2, infl * 10, 100 - infl],
                 f"({new:g} − {old}) ÷ {old} = {infl}%.", fmt=lambda x: f"{x:g}%")


def _gen_unemployment(rng):
    labor = rng.choice([100, 160, 200])
    rate = rng.choice([3, 4, 5, 6, 8, 10])
    unemployed = labor * rate / 100
    return num_q(f"In a made-up country, {labor} million people are in the labor force and {unemployed:g} million of them "
                 f"are looking for work but can't find a job. What's the unemployment rate?",
                 rate, [rate * 2, 100 - rate, unemployed], f"{unemployed:g}M ÷ {labor}M = {rate}%.", fmt=lambda x: f"{x:g}%")


def _gen_bond_yield(rng):
    coupon = rng.choice([30, 40, 50, 60])
    price = rng.choice([800, 900, 1000])
    y = coupon / price * 100
    return num_q(f"A bond pays {money(coupon, 0)} of interest per year. You buy it for {money(price, 0)}. "
                 f"What's its current yield?",
                 y, [y * 2, y / 2, y + 3], f"{money(coupon, 0)} ÷ {money(price, 0)} = {y:.1f}%.",
                 fmt=lambda x: f"{x:.1f}%")


def _gen_gdp_growth(rng):
    old = rng.choice([20, 25, 28, 30])
    g = rng.choice([1, 2, 3, -1, -2])
    new = old * (1 + g / 100)
    return num_q(f"A country's GDP went from ${old} trillion to ${new:.2f} trillion in a year. What was GDP growth?",
                 g, [-g, g * 10, new - old if round(new - old, 2) != g else g + 4],
                 f"(${new:.2f}T − ${old}T) ÷ ${old}T = {g:+g}%.", fmt=lambda x: f"{x:+g}%")


def _bond_calc(v):
    coupon = v["face"] * v["coupon"] / 100
    yld = coupon / v["price"] * 100
    note = ("You paid LESS than face value, so your yield is higher than the coupon." if v["price"] < v["face"]
            else "You paid MORE than face value, so your yield is lower than the coupon." if v["price"] > v["face"]
            else "You paid exactly face value, so your yield equals the coupon.")
    return f"The bond pays **{money(coupon)} a year**. At a price of {money(v['price'])}, your current yield is **{yld:.2f}%**.\n\n{note}"


UNIT = ("The economy", "How interest rates, inflation, and jobs affect the stock market.", [

    L("the-fed", "The Fed and interest rates", 10, [
        ("""### Meet the Fed

The **Federal Reserve** (or "the **Fed**") is the **central bank** of the United States. It's not a regular bank where you open an account. Its job is to help keep the economy healthy.

The Fed has two main goals, called its **dual mandate**:
1. **Keep prices stable** (inflation low, around 2%)
2. **Help as many people as possible have jobs**""",
         icons([("🎯 Goal 1", "Stable prices (about 2% inflation)"), ("🎯 Goal 2", "Lots of people working")], "The Fed's two goals")),
        ("""### The Fed's main tool: interest rates

The Fed sets a key interest rate called the **federal funds rate**. It affects the interest rates on almost everything: credit cards, car loans, mortgages (home loans), and savings accounts.

- **Raising rates** makes borrowing **more expensive**. People and companies borrow and spend less. This cools down the economy and inflation.
- **Cutting rates** makes borrowing **cheaper**. People borrow and spend more. This speeds up the economy.""",
         compare("Fed raises rates", ["Loans cost more", "People spend less", "Inflation cools", "Economy slows"],
                 "Fed cuts rates", ["Loans cost less", "People spend more", "Economy speeds up", "Inflation can rise"])),
        ("""### Like a thermostat

Think of the Fed like a **thermostat** for the economy:
- Economy running too **hot** (prices rising fast)? The Fed **raises** rates to cool it down.
- Economy too **cold** (people losing jobs)? The Fed **cuts** rates to warm it up.

The tricky part: changes take months to work, so the Fed has to guess where the economy is heading.""",
         line("Made-up example: inflation and the Fed's rate", ["Yr 1", "Yr 2", "Yr 3", "Yr 4", "Yr 5"],
              {"Inflation %": [2, 6, 7, 4, 2.5], "Fed rate %": [0.5, 1.5, 4.5, 5.25, 4.5]}, "%",
              note="When inflation jumped, the Fed raised rates; as it cooled, rates came down.")),
        """### Why stocks care about rates

Interest rates are a huge catalyst for the **whole** stock market:
- Higher rates mean companies pay more on their **debts**, which can hurt profits.
- Higher rates make **safe** investments like bonds and savings pay more, so some investors move money out of stocks.
- Fast-growing companies are often hit hardest, because much of their value depends on profits far in the future.

Lower rates usually work the opposite way.""",
        """### Fed meeting days

The Fed's rate-setting committee, the **FOMC** (Federal Open Market Committee), meets about **8 times a year** on scheduled dates.

On decision days, investors watch:
- Did the Fed raise, cut, or hold rates?
- What did the Fed chair say about the **future**?

Just like earnings, the market reacts to whether the decision was **expected**. A surprise can move stocks a lot.""",
    ], [
        Q("What is the Federal Reserve?", ["The central bank of the United States", "A regular bank for kids", "A stock exchange",
          "A company"], 0, "The Fed is the U.S. central bank."),
        Q("What are the Fed's two main goals?", ["Stable prices and lots of jobs", "High stock prices and low taxes",
          "More banks and more coins", "Lower rent and cheaper cars"], 0, "This is called the dual mandate."),
        Q("What is the Fed's main tool?", ["Setting a key interest rate", "Picking stocks", "Printing coupons", "Running companies"], 0,
          "The federal funds rate affects all borrowing."),
        Q("When the Fed raises rates, borrowing becomes...", ["More expensive", "Cheaper", "Free", "Illegal"], 0,
          "Higher rates = costlier loans."),
        Q("Why would the Fed raise rates?", ["To cool down high inflation", "To make loans cheaper", "To speed up a slow economy",
          "To raise stock prices"], 0, "Raising rates slows spending and inflation."),
        Q("Why would the Fed cut rates?", ["To help a slowing economy", "To fight high inflation", "To make loans pricier",
          "To close banks"], 0, "Cutting rates encourages borrowing and spending."),
        Q("The Fed is like a ___ for the economy.", ["Thermostat", "Television", "Refrigerator door", "Calculator"], 0,
          "It heats up or cools down the economy."),
        Q("Why can higher rates hurt stocks?", ["Companies pay more on debt and safe investments look better", "Stocks become free",
          "Companies earn more", "They can't"], 0, "Costlier debt and competition from bonds."),
        Q("Which stocks are often hit hardest by rising rates?", ["Fast-growing companies", "Savings accounts", "Cash",
          "None"], 0, "Their value depends on far-future profits."),
        Q("What is the FOMC?", ["The Fed committee that sets interest rates", "A stock", "A type of loan", "A school"], 0,
          "Federal Open Market Committee."),
        Q("About how often does the FOMC meet?", ["About 8 times a year", "Every day", "Once every 10 years", "Never"], 0,
          "Its meetings are scheduled."),
        Q("Why does the market react to a Fed decision?", ["Especially when it's a surprise compared to expectations",
          "It never reacts", "Only on weekends", "Because the Fed buys stocks"], 0, "Surprises shift expectations."),
        Q("Do the Fed's changes work instantly?", ["No, they take months to affect the economy", "Yes, within seconds",
          "Only for banks", "They never work"], 0, "That's why it's tricky."),
        G(_gen_loan_interest),
    ], activity=scenario("You're the Fed!", "Pick the move that fits the Fed's goals.",
                         "Prices are rising 7% a year, way above the 2% target, and almost everyone who wants a job has one. What would the Fed most likely do?",
                         [("Raise interest rates", "Correct! With inflation high and jobs strong, raising rates helps cool down prices.", True),
                          ("Cut interest rates", "That would make borrowing cheaper and could push inflation even higher.", False),
                          ("Close the stock market", "The Fed doesn't do that. Its main tool is interest rates.", False)])),

    L("cpi-inflation-reports", "Inflation reports (CPI)", 9, [
        ("""### The monthly price check

Every month, the government releases the **Consumer Price Index (CPI)** report. It shows how much prices changed for a big "basket" of things people buy.

The report is released by the **Bureau of Labor Statistics (BLS)**, usually in the middle of the month, at 8:30 AM Eastern, before the stock market opens.""",
         pie("What's in the CPI basket (rough idea)", ["Housing", "Transportation", "Food", "Medical care", "Other"],
             [35, 16, 14, 8, 27], note="Rough shares to show the idea. Housing is the biggest piece.")),
        """### Headline vs. core

The CPI report shows two main numbers:
- **Headline CPI:** includes **everything** in the basket.
- **Core CPI:** leaves out **food and energy** (like gas).

Why leave them out? Food and gas prices jump around a lot (think of gas prices changing every week). Core CPI helps show the steadier, longer-term trend.""",
        ("""### Year-over-year vs. month-over-month

- **Year-over-year (YoY):** how much prices rose compared to **12 months ago**. This is the number you'll hear most, like "inflation is 3%."
- **Month-over-month (MoM):** how much prices rose compared to **last month**.

A small monthly number like 0.3% might not sound like much, but 0.3% every month adds up to about 3.7% in a year.""",
         bars("Monthly inflation adds up (made-up)", ["Jan", "Feb", "Mar", "Apr", "May", "Jun"], [0.3, 0.4, 0.2, 0.3, 0.3, 0.2], "%",
              note="Each bar is one month. Together they add up over a year.")),
        """### Why investors care so much

Remember the Fed's job: keep inflation around 2%.

- **CPI hotter than expected** → people think the Fed may **raise** rates (or wait longer to cut). Stocks often fall.
- **CPI cooler than expected** → people think the Fed may **cut** rates sooner. Stocks often rise.

Once again: it's all about **expected vs. actual**. Economists make forecasts, and the surprise is what moves markets.""",
        ("""### Other inflation reports

CPI isn't the only one:
- **PPI (Producer Price Index):** prices businesses pay for materials. It can hint at future consumer prices.
- **PCE (Personal Consumption Expenditures):** another measure of consumer prices. It's actually the one the Fed prefers for its 2% goal.

All of these are scheduled catalysts that can move the whole market.""",
         table("Inflation reports", ["Report", "Measures", "Who watches"],
               [["CPI", "Prices consumers pay", "Everyone"], ["PPI", "Prices businesses pay", "Clues about future prices"],
                ["PCE", "Consumer spending prices", "The Fed's favorite"]])),
    ], [
        Q("What does the CPI report show?", ["How prices changed for everyday goods and services", "Company profits",
          "Stock prices", "Jobs"], 0, "CPI tracks consumer prices."),
        Q("Who releases the CPI report?", ["The Bureau of Labor Statistics", "The stock exchange", "Apple", "The FDA"], 0,
          "The BLS publishes CPI."),
        Q("What does core CPI leave out?", ["Food and energy", "Housing", "Clothes", "Everything"], 0,
          "Food and energy prices jump around a lot."),
        Q("Why leave food and energy out of core CPI?", ["Their prices jump around a lot", "They're not important",
          "They're free", "They're illegal"], 0, "Core shows the steadier trend."),
        Q("What does 'year-over-year' inflation compare?", ["Prices now vs. 12 months ago", "Prices now vs. last week",
          "Two countries", "Two stores"], 0, "YoY = compared to a year ago."),
        Q("CPI comes in hotter than expected. What might stocks do?", ["Often fall, since rate hikes look more likely",
          "Always rise", "Nothing", "Close"], 0, "Higher inflation may mean higher rates."),
        Q("CPI comes in cooler than expected. What might stocks do?", ["Often rise, since rate cuts look more likely",
          "Always fall", "Stop trading", "Split"], 0, "Cooler inflation can mean easier policy."),
        Q("What is PPI?", ["Prices businesses pay for materials", "Profit per investor", "A stock exchange", "A tax"], 0,
          "Producer Price Index."),
        Q("Which inflation measure does the Fed prefer?", ["PCE", "PPI", "The price of candy", "None"], 0,
          "The Fed's 2% goal uses PCE."),
        Q("What time is CPI usually released?", ["8:30 AM Eastern, before the market opens", "Midnight", "During lunch", "4 PM"], 0,
          "It's released before the open."),
        Q("Which is the biggest part of the CPI basket?", ["Housing", "Toys", "Movies", "Candy"], 0, "Shelter is the largest piece."),
        Q("Is the CPI report scheduled or a surprise?", ["Scheduled", "Surprise", "Secret", "Random"], 0, "It comes out on set dates."),
        G(_gen_cpi),
    ], activity=sort("Hot or cool?", "Expected inflation is 3.0%. How would each result be described?",
                     ["Hotter than expected", "Cooler than expected", "In line"], [
        ("Inflation comes in at 3.4%", "Hotter than expected"), ("Inflation comes in at 2.6%", "Cooler than expected"),
        ("Inflation comes in at 3.0%", "In line"), ("Inflation comes in at 3.8%", "Hotter than expected"),
        ("Inflation comes in at 2.8%", "Cooler than expected"),
    ])),

    L("jobs-report", "The jobs report", 9, [
        ("""### Jobs Friday

On the **first Friday** of most months, the government releases the **Employment Situation** report, often just called the **jobs report**.

It's released at **8:30 AM Eastern**, and it's one of the most-watched economic reports in the world.""",
         icons([("👷 Jobs added", "how many new jobs were created"), ("📉 Unemployment rate", "% of people looking but without a job"),
                ("💵 Wages", "how fast pay is rising")], "What's in the jobs report")),
        ("""### Key number 1: jobs added

The headline number is **nonfarm payrolls**: how many jobs the economy **added or lost** last month (not counting farm jobs).

- Lots of jobs added → the economy is **strong**.
- Jobs lost → the economy may be **weakening**.

"Nonfarm" just means it leaves out farm workers, because farm jobs change a lot with the seasons.""",
         bars("Made-up monthly jobs added (thousands)", ["Jan", "Feb", "Mar", "Apr", "May", "Jun"], [250, 180, 210, -40, 120, 160], "",
              colors=["#316879", "#316879", "#316879", "#F47A60", "#316879", "#316879"])),
        ("""### Key number 2: the unemployment rate

The **unemployment rate** is the percent of people who **want** a job and are **looking**, but don't have one.

**Unemployment rate = unemployed people ÷ labor force**

The **labor force** is everyone who has a job or is looking for one. (People who aren't looking, like retirees or full-time students, aren't counted.)""",
         pie("A made-up labor force of 100 people", ["Working", "Looking for work"], [96, 4], note="That's a 4% unemployment rate.")),
        """### Key number 3: wages

The report also shows **average hourly earnings**: how fast pay is rising.

Rising pay is great for workers! But if pay rises **very fast**, companies may raise prices to cover the cost, which can add to inflation. That's why the Fed watches wages closely.""",
        """### Good news can be "bad" news

Here's a twist: sometimes a **really strong** jobs report makes stocks **fall**!

Why? If the economy is very strong, the Fed might **raise rates** (or not cut them) to keep inflation in check. Higher rates can hurt stocks.

And a weak report can sometimes make stocks rise, because people expect rate cuts. Markets are always thinking one step ahead.""",
    ], [
        Q("When is the jobs report usually released?", ["The first Friday of most months", "Every Monday", "Once a year", "Never"], 0,
          "Often called Jobs Friday."),
        Q("What does 'nonfarm payrolls' measure?", ["Jobs added or lost, not counting farm jobs", "Number of farms",
          "Stock prices", "Inflation"], 0, "It's the headline jobs number."),
        Q("Why are farm jobs left out?", ["They change a lot with the seasons", "Farms aren't important", "They're illegal",
          "There are no farms"], 0, "Seasonal swings would muddy the data."),
        Q("What is the unemployment rate?", ["Percent of people looking for work who don't have a job", "Percent of retirees",
          "Number of jobs", "Average pay"], 0, "It's unemployed ÷ labor force."),
        Q("Who is in the labor force?", ["People who have a job or are looking for one", "Everyone in the country",
          "Only retirees", "Only students"], 0, "People not looking aren't counted."),
        Q("A strong jobs report usually means...", ["The economy is doing well", "The economy is in trouble",
          "Stocks are free", "Nothing"], 0, "Lots of hiring = strong economy."),
        Q("Why might a very strong jobs report make stocks fall?", ["The Fed might raise rates to fight inflation",
          "Jobs are bad", "It's random", "It never does"], 0, "Markets think about what the Fed will do."),
        Q("What does 'average hourly earnings' show?", ["How fast pay is rising", "How many hours people sleep",
          "Stock prices per hour", "Taxes"], 0, "It tracks wage growth."),
        Q("Why does the Fed watch wages?", ["Fast-rising pay can add to inflation", "It sets everyone's pay", "It doesn't",
          "To pick stocks"], 0, "Companies may raise prices to cover pay."),
        Q("What time is the jobs report released?", ["8:30 AM Eastern", "Midnight", "3 PM", "Noon"], 0, "Before the market opens."),
        Q("Are retirees counted as unemployed?", ["No, they're not looking for work", "Yes", "Only on Fridays", "Only some"], 0,
          "They're outside the labor force."),
        Q("A weak jobs report might sometimes make stocks rise because...", ["People expect rate cuts", "Weak is always good",
          "Jobs don't matter", "It never does"], 0, "Lower rates can help stocks."),
        G(_gen_unemployment),
    ], activity=calc("Unemployment rate calculator", "Make up a town and calculate its unemployment rate.",
                     [("working", "People working", 9600, 0, 10000000, 100), ("looking", "People looking for work", 400, 0, 10000000, 50)],
                     lambda v: (f"Labor force = {v['working'] + v['looking']:,}. Unemployment rate = **{v['looking'] / (v['working'] + v['looking']) * 100:.1f}%**."
                                if v["working"] + v["looking"] else "Add some people first!"))),

    L("gdp-recessions", "GDP and recessions", 10, [
        ("""### Measuring the whole economy

**GDP** stands for **Gross Domestic Product**. It's the total value of all the goods and services a country produces in a year.

Every haircut, video game, car, and doctor visit adds to GDP. It's like the economy's total score. The U.S. has one of the biggest GDPs in the world, measured in **trillions** of dollars.""",
         bars("What makes up U.S. GDP (roughly, % of total)", ["People buying things", "Business investment", "Government spending", "Trade"],
              [68, 18, 17, -3], "%", colors=["#316879", "#4FB3A9", "#F2B880", "#F47A60"],
              note="Roughly two-thirds is people buying things. Trade is a small negative because the U.S. imports more than it exports.")),
        ("""### GDP growth

What investors watch most is **GDP growth**: how much bigger (or smaller) the economy got.

- **Positive growth** (like +2%): the economy is expanding. Businesses are selling more.
- **Negative growth** (like −1%): the economy is shrinking.

GDP numbers come out every quarter from the government. Like other reports, the surprise vs. expectations is what moves markets.""",
         bars("Made-up quarterly GDP growth", ["Q1", "Q2", "Q3", "Q4", "Q1", "Q2"], [2.5, 3.0, 1.2, -0.8, -1.5, 1.8], "%",
              colors=["#316879", "#316879", "#316879", "#F47A60", "#F47A60", "#316879"])),
        """### What is a recession?

A **recession** is when the economy **shrinks** for a while. During a recession:
- Businesses sell less
- Many people lose their jobs
- Company profits often fall
- Stock prices often drop

A common rule of thumb is **two quarters in a row** of shrinking GDP. But officially in the U.S., a group of economists decides, looking at jobs, income, and spending too.""",
        ("""### The economic cycle

Economies move in a repeating pattern called the **business cycle**:
1. **Expansion:** the economy grows, jobs are added
2. **Peak:** growth tops out
3. **Contraction (recession):** the economy shrinks
4. **Trough:** the bottom, before recovery begins

Nobody knows exactly how long each part will last.""",
         line("The business cycle (illustration)", ["", "Expansion", "Peak", "Contraction", "Trough", "Recovery", " "],
              {"Economy": [40, 60, 75, 55, 35, 50, 68]}, "")),
        """### Stocks and recessions

Stocks often fall **before** and **during** recessions, because investors expect profits to drop.

But here's something interesting: stocks often start **recovering before** the recession ends! Investors look ahead and buy when they think the worst is over.

Historically, the U.S. economy and stock market have always eventually recovered from recessions, though it can take a long time, and past recoveries don't guarantee future ones.""",
    ], [
        Q("What does GDP stand for?", ["Gross Domestic Product", "Great Dollar Price", "General Daily Profit", "Gold Deposit Plan"], 0,
          "GDP measures a country's total output."),
        Q("What does GDP measure?", ["The total value of goods and services a country produces", "Stock prices", "Inflation",
          "The number of banks"], 0, "It's the economy's total score."),
        Q("What makes up the biggest part of U.S. GDP?", ["People buying things", "Government spending", "Trade", "Farming"], 0,
          "Consumer spending is about two-thirds."),
        Q("Negative GDP growth means the economy is...", ["Shrinking", "Growing", "Exactly the same", "Closed"], 0,
          "Negative = smaller."),
        Q("What is a recession?", ["A period when the economy shrinks", "A holiday", "A fast-growing economy", "A stock split"], 0,
          "Recessions mean less economic activity."),
        Q("A common rule of thumb for a recession is...", ["Two quarters in a row of shrinking GDP", "One bad day", "One good year",
          "A stock dropping 1%"], 0, "Though official calls look at more data."),
        Q("What usually happens to jobs in a recession?", ["Many people lose jobs", "Everyone gets a raise", "Nothing",
          "Jobs double"], 0, "Businesses cut back."),
        Q("What are the four stages of the business cycle?", ["Expansion, peak, contraction, trough", "Spring, summer, fall, winter",
          "Buy, sell, hold, split", "Open, close, high, low"], 0, "Economies move in cycles."),
        Q("When do stocks often start recovering?", ["Before the recession officially ends", "Only years after",
          "Never", "Only during expansions"], 0, "Investors look ahead."),
        Q("How often does the U.S. government release GDP numbers?", ["Every quarter", "Every day", "Every 10 years", "Never"], 0,
          "GDP is quarterly."),
        Q("Why do stocks often fall during recessions?", ["Investors expect profits to drop", "Stocks are banned",
          "Profits always rise", "They don't"], 0, "Lower profits mean lower values."),
        Q("Has the U.S. economy recovered from past recessions?", ["Yes, eventually, though it can take time", "No, never",
          "Only once", "It's never had one"], 0, "But past recoveries don't guarantee future ones."),
        Q("What is the 'trough' of the business cycle?", ["The bottom, before recovery", "The top", "The middle", "A type of stock"], 0,
          "The trough is the low point."),
        G(_gen_gdp_growth),
    ], activity=order("The business cycle", "Put the stages of the business cycle in order, starting with growth.", [
        "Expansion: the economy grows and businesses hire", "Peak: growth tops out",
        "Contraction: the economy shrinks and jobs are lost", "Trough: the bottom, before things recover"])),

    L("bonds-yields", "Bonds and yields", 10, [
        ("""### Lending money for interest

A **bond** is a loan. When you buy a bond, you're **lending money** to a government or company. In return, they promise to:
1. Pay you **interest** regularly (called the **coupon**)
2. Pay back the original amount (the **face value**) on a set date (the **maturity date**)""",
         flow([("💵", "You lend $1,000", "buy the bond"), ("📅", "Get interest", "e.g. $40 every year"),
               ("🏁", "Maturity", "after 10 years"), ("💰", "Get $1,000 back", "")], "How a bond works")),
        ("""### Treasury bonds

Bonds from the U.S. government are called **Treasuries**. They're considered some of the **safest** investments in the world, because the U.S. government has always paid its debts.

- **Treasury bills:** 1 year or less
- **Treasury notes:** 2 to 10 years
- **Treasury bonds:** 20 to 30 years

The **10-year Treasury yield** is one of the most watched numbers in all of finance.""",
         scale("How risky are bonds?", "Safer", "Riskier", [("U.S. Treasuries", 8), ("Big strong companies", 35),
                                                          ("Weaker companies (\"junk\")", 80)])),
        ("""### Prices and yields move opposite

Here's the trickiest part about bonds: when **interest rates rise**, existing bond **prices fall**. They move like a **seesaw**.

Why? Say you own a bond paying **4%**. Then new bonds start paying **6%**. Nobody wants your 4% bond at full price anymore, so its price has to **drop** until it's a fair deal.

A bond's **yield** is the return you get based on the price you pay. When the price drops, the yield goes up.""",
         compare("Rates go UP", ["New bonds pay more", "Old bonds look worse", "Old bond prices FALL", "Yields rise"],
                 "Rates go DOWN", ["New bonds pay less", "Old bonds look better", "Old bond prices RISE", "Yields fall"],
                 "The bond seesaw")),
        """### Why stock investors watch bonds

Bonds compete with stocks for investors' money:
- When Treasury yields are **high** (say 5%), investors can earn a decent return with very little risk. Stocks have to look really attractive to compete.
- When yields are **low** (say 1%), safe investments pay little, so more people look to stocks for growth.

That's why rising yields can weigh on stock prices, especially fast-growing companies.""",
        ("""### The yield curve

The **yield curve** shows yields for bonds of different lengths. Usually, longer bonds pay **more** (you want extra for locking your money up longer).

Sometimes short-term bonds pay **more** than long-term ones. This is called an **inverted yield curve**. It has often happened before past recessions, so investors watch it closely, though it isn't a perfect predictor.""",
         line("Normal vs. inverted yield curve (illustration)", ["3 mo", "2 yr", "5 yr", "10 yr", "30 yr"],
              {"Normal": [3.0, 3.4, 3.8, 4.2, 4.5], "Inverted": [5.3, 4.9, 4.4, 4.2, 4.3]}, "%")),
    ], [
        Q("What is a bond?", ["A loan you give to a government or company", "A piece of a company", "A savings account",
          "A dividend"], 0, "Bonds are loans."),
        Q("What is a bond's coupon?", ["The interest it pays", "A discount code", "The stock price", "The maturity date"], 0,
          "Coupon = regular interest payment."),
        Q("What happens at a bond's maturity date?", ["You get the face value back", "The bond doubles", "The company closes",
          "Nothing"], 0, "The loan is repaid."),
        Q("What are Treasuries?", ["Bonds from the U.S. government", "Stocks of banks", "Gold coins", "A type of fund"], 0,
          "Treasuries are U.S. government debt."),
        Q("Why are Treasuries considered very safe?", ["The U.S. government has always paid its debts", "They never pay interest",
          "They're guaranteed to double", "They're stocks"], 0, "Very low default risk."),
        Q("When interest rates rise, existing bond prices...", ["Fall", "Rise", "Stay the same", "Double"], 0,
          "Prices and rates move opposite."),
        Q("Why do old bond prices fall when rates rise?", ["New bonds pay more, so old ones look worse", "Old bonds expire",
          "The government cancels them", "They don't"], 0, "Prices drop until they're a fair deal."),
        Q("Bond prices and yields move...", ["In opposite directions", "Together", "Randomly", "Never"], 0, "Like a seesaw."),
        Q("Why can high Treasury yields weigh on stocks?", ["Investors can earn decent returns with little risk",
          "Stocks become illegal", "Companies stop selling", "They can't"], 0, "Bonds compete for money."),
        Q("What is the yield curve?", ["A chart of yields for bonds of different lengths", "A stock chart", "A curve in a road",
          "A dividend schedule"], 0, "It compares short and long bonds."),
        Q("What is an inverted yield curve?", ["When short-term bonds pay more than long-term ones", "When all yields are zero",
          "When stocks fall", "When bonds disappear"], 0, "It has often come before recessions."),
        Q("Normally, longer bonds pay...", ["More, because your money is locked up longer", "Less", "Nothing", "The same"], 0,
          "Extra pay for waiting."),
        Q("Which bond is riskiest?", ["A bond from a weak company", "A U.S. Treasury", "A bond from a huge strong company",
          "They're all equal"], 0, "Weaker borrowers might not pay back."),
        G(_gen_bond_yield),
    ], activity=calc("Bond yield calculator", "A bond's yield depends on the price you pay. Try buying it below and above face value.",
                     [("face", "Face value ($)", 1000, 100, 100000, 100), ("coupon", "Coupon rate (%)", 4.0, 0.0, 15.0, 0.25),
                      ("price", "Price you pay ($)", 950.0, 1.0, 200000.0, 10.0)], _bond_calc)),

    L("sectors-cycle", "Sectors and the economy", 9, [
        ("""### Grouping companies

The stock market is divided into **sectors**: groups of companies that do similar things. A common system splits the market into **11 sectors**, such as:

**Technology · Health care · Financials (banks) · Consumer discretionary (fun stuff) · Consumer staples (everyday needs) · Energy · Industrials · Utilities · Real estate · Materials · Communication services**""",
         icons([("💻 Technology", "software, chips, computers"), ("🏥 Health care", "drugs, hospitals"), ("🏦 Financials", "banks, insurance"),
                ("🛍️ Consumer discretionary", "cars, restaurants, toys"), ("🧻 Consumer staples", "food, soap, toothpaste"),
                ("⚡ Energy", "oil, gas"), ("💡 Utilities", "electricity, water")], "Some of the 11 sectors")),
        ("""### Wants vs. needs

Two sectors show how the economy matters:
- **Consumer discretionary:** things people **want**, like vacations, new cars, and video games. When money is tight, people cut these first.
- **Consumer staples:** things people **need**, like food, toothpaste, and toilet paper. People keep buying them even in hard times.""",
         compare("Discretionary (wants)", ["Vacations, cars, games", "Do great when people feel rich", "Hurt more in recessions"],
                 "Staples (needs)", ["Food, soap, medicine", "Steady in good and bad times", "Hold up better in recessions"])),
        ("""### Cyclical vs. defensive

- **Cyclical** sectors move a lot with the economy: they boom when it's strong and struggle when it's weak. Examples: discretionary, industrials, materials, financials.
- **Defensive** sectors are steadier: people need them no matter what. Examples: staples, utilities, health care.""",
         line("How sector groups might behave through a cycle (illustration)", ["Expansion", "Peak", "Recession", "Recovery"],
              {"Cyclical": [100, 115, 80, 105], "Defensive": [100, 106, 98, 103]}, "", note="Cyclical swings bigger in both directions.")),
        """### Interest rates and sectors

Different sectors react differently to interest rates:
- **Banks** can earn more on loans when rates rise.
- **Utilities and real estate** often borrow a lot and compete with bonds for investors, so rising rates can hurt them.
- **Fast-growing tech** can be hurt by rising rates, since much of its value is in future profits.

This is why one news event can push some sectors up while others go down on the same day.""",
        """### Sector news as catalysts

News can move a **whole sector** at once:
- Oil prices jump → energy stocks often rise, while airlines (which buy lots of fuel) often fall.
- A new rule for banks → most bank stocks move together.

When you see a stock move, it helps to check: is it just this company, or is the whole sector moving?""",
    ], [
        Q("What is a sector?", ["A group of companies that do similar things", "A single stock", "A type of bond", "A bank account"], 0,
          "Sectors group similar businesses."),
        Q("How many sectors are in the common system mentioned?", ["11", "3", "50", "500"], 0, "There are 11 standard sectors."),
        Q("Which is a consumer staples company?", ["A toothpaste maker", "A luxury car maker", "A cruise line", "A video game studio"], 0,
          "Staples are everyday needs."),
        Q("Which is a consumer discretionary company?", ["A theme park", "A grocery chain", "A soap maker", "A water utility"], 0,
          "Discretionary = wants."),
        Q("Which sector usually holds up better in a recession?", ["Consumer staples", "Consumer discretionary", "Luxury goods",
          "Travel"], 0, "People still buy necessities."),
        Q("What is a cyclical sector?", ["One that moves a lot with the economy", "One that never changes", "A bicycle company",
          "A bond"], 0, "Cyclicals boom and bust with the economy."),
        Q("Which is a defensive sector?", ["Utilities", "Industrials", "Materials", "Consumer discretionary"], 0,
          "People need electricity and water no matter what."),
        Q("Why can banks benefit from rising rates?", ["They can earn more on loans", "They pay less tax", "Loans become free",
          "They can't"], 0, "Higher rates can mean higher lending income."),
        Q("Why can rising rates hurt utilities?", ["They borrow a lot and compete with bonds", "They sell fewer products",
          "Rates don't matter", "They're banned"], 0, "Higher borrowing costs and bond competition."),
        Q("Oil prices jump. Which stocks might fall?", ["Airlines", "Oil producers", "Energy companies", "None"], 0,
          "Airlines buy lots of fuel."),
        Q("A stock moves. What's a good question to ask?", ["Is the whole sector moving too?", "What's the logo?",
          "How tall is the CEO?", "Nothing"], 0, "Sector-wide moves suggest a bigger cause."),
        Q("Which sector includes banks and insurance companies?", ["Financials", "Energy", "Utilities", "Materials"], 0,
          "Banks are financials."),
    ], activity=sort("Want or need?", "Is each company in consumer discretionary (wants) or consumer staples (needs)?",
                     ["Discretionary (wants)", "Staples (needs)"], [
        ("A cereal company", "Staples (needs)"), ("A cruise line", "Discretionary (wants)"), ("A toilet paper maker", "Staples (needs)"),
        ("A sports car brand", "Discretionary (wants)"), ("A toothpaste company", "Staples (needs)"), ("A video game console maker", "Discretionary (wants)"),
    ])),
])
