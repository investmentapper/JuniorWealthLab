"""Unit 1: Money & investing basics."""

from lesson_types import (G, L, Q, bars, calc, compare, flow, icons, line, money, num_q, pct, pie, scale,
                          scenario, sort)


# ---------- Question generators (new numbers every time) ----------

def _gen_compound(rng):
    p = rng.choice([100, 200, 500, 1000, 2000])
    r = rng.choice([5, 10, 20])
    n = rng.choice([2, 3])
    answer = p * (1 + r / 100) ** n
    return num_q(
        f"You put {money(p, 0)} into something that grows {r}% every year, and you leave the gains in. "
        f"About how much do you have after {n} years?",
        answer, [p * (1 + r / 100 * n), p + p * r / 100, p * (1 + r / 100) ** (n + 1)],
        f"Each year the {r}% is added on top of the new, bigger amount: "
        f"{money(p, 0)} × {1 + r / 100:g} × ... ({n} times) ≈ {money(answer)}.",
        fmt=lambda x: money(x),
    )


def _gen_rule72(rng):
    r = rng.choice([2, 3, 4, 6, 8, 9, 12])
    years = 72 // r
    return num_q(
        f"Using the Rule of 72, about how many years does money take to double if it grows {r}% a year?",
        years, [years * 2, max(1, years // 2), years + 10],
        f"72 ÷ {r} = {years} years.", fmt=lambda x: f"About {x} years",
    )


def _gen_inflation(rng):
    price = rng.choice([4, 10, 20, 50, 100])
    infl = rng.choice([2, 3, 5, 10])
    answer = price * (1 + infl / 100)
    return num_q(
        f"A game costs {money(price)} today. If prices rise {infl}% this year, about what will it cost next year?",
        answer, [price, price * (1 - infl / 100), price + infl],
        f"{money(price)} × {1 + infl / 100:g} = {money(answer)}.", fmt=money,
    )


def _gen_real_return(rng):
    ret = rng.choice([5, 6, 7, 8, 10])
    infl = rng.choice([1, 2, 3, 4])
    return num_q(
        f"Your money grows {ret}% this year, but prices rise {infl}%. About how much did your buying power really grow?",
        ret - infl, [ret + infl, ret, infl], f"Real growth ≈ {ret}% − {infl}% = {ret - infl}%.", fmt=pct,
    )


def _gen_diversify(rng):
    n = rng.choice([4, 5, 10, 20, 25, 50])
    loss = 100 / n
    return num_q(
        f"You split your money equally between {n} companies. One of them goes bust and its stock drops to $0. "
        f"About how much of your total money did you lose?",
        loss, [100, 50, loss * 2], f"One out of {n} equal pieces is 100% ÷ {n} = {loss:g}%.",
        fmt=lambda x: f"{x:g}%",
    )


# ---------- Activity helpers ----------

def _compound_calc(v):
    start, monthly, rate, years = v["start"], v["monthly"], v["rate"], int(v["years"])
    balance, put_in = start, start
    xs, grown, saved = [0], [start], [start]
    for year in range(1, years + 1):
        for _ in range(12):
            balance = balance * (1 + rate / 100 / 12) + monthly
            put_in += monthly
        xs.append(year)
        grown.append(round(balance, 2))
        saved.append(round(put_in, 2))
    text = (f"After **{years} years** you'd have about **{money(balance, 0)}**. "
            f"You put in {money(put_in, 0)}, so about **{money(balance - put_in, 0)}** came from growth.\n\n"
            "(This is a practice calculator. Real investments don't grow by the same amount every year.)")
    return text, line("Your money over time", xs, {"With growth": grown, "Just what you put in": saved}, "$")


def _inflation_calc(v):
    price, rate, years = v["price"], v["rate"], int(v["years"])
    future = price * (1 + rate / 100) ** years
    xs = list(range(years + 1))
    ys = [round(price * (1 + rate / 100) ** y, 2) for y in xs]
    return (f"Something that costs **{money(price)}** today would cost about **{money(future)}** in {years} years "
            f"if prices rise {rate:g}% a year.", line("Price over time", xs, {"Price": ys}, "$"))


UNIT = ("Money & investing basics", "Start here: what investing is and why people do it.", [

    L("what-is-investing", "What is investing?", 9, [
        ("""### Making your money work

Imagine you have $100. You could spend it, hide it in a drawer, or **invest** it.

**Investing** means using money to buy something you think will be worth more later, or that will pay you money over time.

When you invest, your money gets a job. Instead of sitting still, it works for you.""",
         flow([("💵", "Your money", "you have $100"), ("🏢", "You buy an asset", "like part of a company"),
               ("🌱", "It grows", "if the company does well"), ("💰", "More money later", "maybe $120 or more")],
              "How investing works")),
        ("""### What can you invest in?

The things people invest in are called **assets**. An asset is something that can grow in value or pay you money. Here are the most common ones:

- **Stocks:** tiny pieces of a company. If you own one share of a company, you're one of its owners!
- **Bonds:** a loan you give to a company or government. They pay you back with extra money called **interest**.
- **Funds:** a big basket with lots of stocks or bonds inside.
- **Real estate:** buildings and land.""",
         icons([("Stocks", "🏢 🍔 📱 🚗"), ("Bonds", "🏛️ 📜 💵"), ("Funds", "🧺 = 🏢🏢🏢🏢🏢"), ("Real estate", "🏠 🏬 🌳")],
               "Kinds of assets")),
        """### A lemonade stand example

Say your friend opens a lemonade stand. It costs $50 to buy lemons, sugar, and cups. You give her $10 and in return you own **one fifth** of the stand.

At the end of summer, the stand earned $100 in profit. Because you own one fifth, your share is **$20**. You turned $10 into $20!

That's the basic idea of buying a stock: you own part of a business and share in what it earns.""",
        ("""### Investing vs. spending

When you **spend** money on a movie ticket or a snack, the money is gone and you get a fun experience.

When you **invest**, you're trading money now for (hopefully) more money later. Both are normal parts of life. Investing just means some of your money is planning for the future.""",
         compare("Spending", ["Money is gone", "You get something now", "Snacks, games, clothes"],
                 "Investing", ["Money is still yours", "It can grow over time", "Stocks, bonds, funds"])),
        """### The catch: there's always risk

Investing doesn't come with a promise. The lemonade stand could have a rainy summer and lose money. Then your $10 might turn into $5.

This chance of losing money is called **risk**. Every investment has some.

Smart investors always ask three questions:
1. **What could I gain?**
2. **What could I lose?**
3. **How long can I leave this money alone?**

The rest of these lessons will help you answer them.""",
    ], [
        Q("What does it mean to invest?", ["Spending money on things you enjoy",
          "Using money to buy something you expect to be worth more later", "Keeping all your money in a drawer",
          "Borrowing money from a friend"], 1, "Investing means buying assets that can grow or pay you over time."),
        Q("Which of these is an asset?", ["A share of stock", "A movie ticket", "A pizza", "A phone bill"], 0,
          "A share of stock can grow in value. The others are spending."),
        Q("What is risk?", ["A promise you'll make money", "The chance that you lose money", "A kind of bank account",
          "Extra money a bond pays you"], 1, "Risk is the chance that an investment loses value."),
        Q("If you own one share of a company, you are...", ["One of its owners", "Its boss", "One of its workers",
          "Someone it owes money to"], 0, "A share is a small piece of ownership."),
        Q("What is a bond?", ["A piece of a company", "A loan you give to a company or government",
          "A type of video game", "A savings jar"], 1, "With a bond, you lend money and get paid back with interest."),
        Q("What is a fund?", ["A single company", "A basket holding lots of stocks or bonds", "A bank robbery",
          "A type of bill"], 1, "Funds hold many investments at once."),
        Q("You give $10 to a lemonade stand and own one fifth of it. It earns $100 profit. What's your share?",
          ["$10", "$20", "$50", "$100"], 1, "One fifth of $100 is $20."),
        Q("Which of these is spending, not investing?", ["Buying a share of stock", "Buying a bond",
          "Buying concert tickets", "Buying part of a business"], 2, "Concert tickets are fun, but they don't grow in value."),
        Q("Which question should you ask before investing?", ["What could I lose?", "What color is the logo?",
          "Do my friends like it?", "Is it on TV?"], 0, "Always think about what you could lose, not just what you could gain."),
        Q("Can an investment lose money?", ["No, never", "Yes, every investment has some risk",
          "Only if you sell it on a Tuesday", "Only bonds can"], 1, "No investment is guaranteed."),
        Q("What is 'interest'?", ["Extra money paid for lending money", "How much you like a company",
          "A tax on stocks", "A type of stock"], 0, "Borrowers pay interest to the lender."),
        Q("Why do people invest instead of keeping money in a drawer?", ["Drawers are illegal",
          "Investing can help money grow over time", "Investing is always safe", "Banks require it"], 1,
          "Money in a drawer never grows. Investments can."),
        Q("Real estate means...", ["Buildings and land", "Video games", "Stocks of car companies", "Coins"], 0,
          "Real estate is property like houses, stores, and land."),
    ], activity=sort("Spending or investing?", "Sort each one into the right group.", ["Spending", "Investing"], [
        ("Buying a new video game", "Spending"), ("Buying a share of a company", "Investing"),
        ("Buying a bond from the government", "Investing"), ("Getting a burger with friends", "Spending"),
        ("Buying a fund with 500 companies inside", "Investing"), ("Buying new sneakers", "Spending"),
    ])),

    L("saving-vs-investing", "Saving vs. investing", 9, [
        ("""### Two different jobs

**Saving** means putting money somewhere safe so you can use it soon, like a piggy bank or a bank savings account.

**Investing** means buying assets that can grow more, but whose value goes up **and** down.

Neither one is "better." They just have different jobs.""",
         compare("Saving", ["Very safe", "Easy to get your money", "Grows slowly (a little interest)", "For soon"],
                 "Investing", ["Value goes up and down", "Can take time to sell", "Can grow a lot more", "For later"])),
        """### What is a savings account?

A **savings account** is a place at a bank where you keep money. The bank pays you a little extra money called **interest** for keeping it there.

In the U.S., most bank accounts are protected by the government (through something called the FDIC) up to a set limit. So even if the bank had problems, your money would be safe.

Savings accounts are boring, but boring is good for money you might need soon.""",
        ("""### The emergency fund

Life has surprises: a broken phone, a car repair, a doctor visit. Grown-ups keep an **emergency fund**, which is savings set aside just for surprises.

A common goal is enough savings to cover **3 to 6 months** of living costs. Most people build this **before** they start investing.

Why? If a surprise happens and all your money is invested, you might have to sell at a bad time.""",
         icons([("📱 Phone breaks", "→ 🏦 emergency fund pays"), ("🚗 Car repair", "→ 🏦 emergency fund pays"),
                ("📈 Investments", "→ 🌱 keep growing, untouched")], "Why an emergency fund helps")),
        ("""### Match money to time

Here's a simple rule: **the sooner you need money, the safer it should be.**

- Need it in a few months (like a new bike)? **Save it.**
- Need it in 10+ years (like college or retirement)? **Investing** makes more sense, because there's time to recover from drops.""",
         scale("When will you need the money?", "Soon → save", "Years away → invest",
               [("Pizza this week", 3), ("New bike in 6 months", 22), ("Car in 3 years", 50),
                ("College in 8 years", 75), ("Retirement in 40 years", 97)])),
        """### Why timing matters

Imagine you invest $500 you need for a school trip next month. Then the market drops 20%. Now you have $400 and the trip is in three weeks. Ouch.

If that money were in savings, it would still be $500.

But if you had invested money you didn't need for 10 years, a drop wouldn't matter as much. Over long periods, markets have historically recovered from drops, though there are no guarantees.""",
    ], [
        Q("What's the main job of savings?", ["To grow as fast as possible", "To keep money safe and easy to use soon",
          "To pay dividends", "To buy companies"], 1, "Savings are safe and easy to reach."),
        Q("What is an emergency fund?", ["Money invested in risky stocks", "Savings set aside for surprises",
          "A loan from a bank", "A type of stock"], 1, "It's money ready for unexpected costs."),
        Q("A common emergency fund goal is enough to cover...", ["1 day of costs", "3 to 6 months of costs",
          "10 years of costs", "Nothing, they aren't needed"], 1, "3 to 6 months of living costs is a common goal."),
        Q("You need money for a bike in 4 months. Where should it probably go?", ["Savings", "A risky stock",
          "A brand-new company", "Nowhere, spend it now"], 0, "Money you need soon should stay safe."),
        Q("You won't need some money for 20 years. What makes the most sense?", ["Keep it all in a drawer",
          "Investing, since there's time to ride out ups and downs", "Spend it now", "Put it in a piggy bank"], 1,
          "Long time frames give investments time to recover from drops."),
        Q("Why do people build an emergency fund before investing?", ["Investing is illegal without one",
          "So they don't have to sell investments at a bad time", "Banks make you", "It earns more than stocks"], 1,
          "An emergency fund means surprises don't force you to sell."),
        Q("What does a bank pay you for keeping money in savings?", ["Dividends", "Interest", "Shares", "Nothing ever"], 1,
          "Banks pay interest on savings."),
        Q("Which is TRUE about investing?", ["Its value never changes", "Its value goes up and down",
          "It's always safer than savings", "You can't ever sell"], 1, "Investments rise and fall in value."),
        Q("You invest $500 you need next month and the market drops 20%. How much is it worth now?",
          ["$600", "$500", "$400", "$100"], 2, "20% of $500 is $100, so it falls to $400."),
        Q("What protects most U.S. bank savings up to a limit?", ["The FDIC", "The stock exchange", "Your school",
          "Nothing"], 0, "The FDIC insures most bank deposits up to a limit."),
        Q("The simple rule is: the sooner you need money, the...", ["Riskier it should be", "Safer it should be",
          "More you should invest", "Less it matters"], 1, "Short-term money should be kept safe."),
        Q("Which is the best example of a long-term goal?", ["Lunch tomorrow", "A movie this weekend",
          "Retirement in 40 years", "A gift next week"], 2, "Retirement is decades away."),
    ], activity=sort("Save it or invest it?", "Think about when each goal needs money. Sort them.", ["Save it", "Invest it"], [
        ("Birthday gift for a friend next month", "Save it"), ("Retirement in 45 years", "Invest it"),
        ("Emergency fund for surprises", "Save it"), ("College in 10 years", "Invest it"),
        ("Concert tickets in 2 months", "Save it"), ("A goal 25 years away", "Invest it"),
    ])),

    L("compound-growth", "Compound growth: the snowball", 10, [
        ("""### The snowball effect

Picture rolling a small snowball down a snowy hill. As it rolls, it picks up more snow. The bigger it gets, the **more** snow it picks up each turn.

Money can work the same way. This is called **compound growth**: your money earns money, and then **that** money earns money too.""",
         icons([("Start", "⚪"), ("A little later", "⚪⚪"), ("Later still", "⚪⚪⚪⚪"), ("Much later", "⚪⚪⚪⚪⚪⚪⚪⚪")],
               "A snowball grows faster as it gets bigger")),
        ("""### Let's do the math

You invest **$100** and it grows **10%** a year.

- **Year 1:** 10% of $100 = $10. Now you have **$110**.
- **Year 2:** 10% of $110 = $11. Now you have **$121**.
- **Year 3:** 10% of $121 = $12.10. Now you have **$133.10**.

See how the gain gets bigger each year ($10, then $11, then $12.10)? That's because you're earning on your earnings.""",
         bars("$100 growing 10% a year", ["Start", "Year 1", "Year 2", "Year 3"], [100, 110, 121, 133.1], "$")),
        ("""### Time is the secret ingredient

Over a long time, compounding gets huge. At 10% a year, $1,000 grows to about:

- **$2,600** after 10 years
- **$6,700** after 20 years
- **$17,400** after 30 years

Most of the growth happens at the end! That's why **starting early** matters so much.

*(We use 10% to keep the math easy. Real investments don't grow the same amount every year, and some years they lose money.)*""",
         line("$1,000 growing 10% a year", [0, 5, 10, 15, 20, 25, 30],
              {"Value": [1000, 1611, 2594, 4177, 6727, 10835, 17449]}, "$")),
        ("""### Simple vs. compound

**Simple growth** means you only earn on your original money. $100 at 10% simple growth gives you $10 every year, forever.

**Compound growth** means you earn on your original money **plus** past earnings. That's why compound growth pulls ahead over time.""",
         line("$100 at 10%: simple vs. compound", [0, 5, 10, 15, 20],
              {"Compound": [100, 161, 259, 418, 673], "Simple": [100, 150, 200, 250, 300]}, "$")),
        """### The Rule of 72

Here's a cool shortcut: divide **72** by the yearly growth rate to estimate how many years it takes money to **double**.

- Grows 6% a year → 72 ÷ 6 = about **12 years** to double
- Grows 8% a year → 72 ÷ 8 = about **9 years** to double
- Grows 12% a year → 72 ÷ 12 = about **6 years** to double

It's not perfect, but it's a fast way to do the math in your head.""",
    ], [
        Q("What is compound growth?", ["Earning the same amount every year", "When your earnings start earning money too",
          "A bank fee", "Losing money slowly"], 1, "Compounding means gains get added to your base, so they grow too."),
        Q("Which example best shows compounding?", ["A snowball rolling downhill, getting bigger faster",
          "A glass of water evaporating", "A light switch", "A clock"], 0, "The bigger the snowball, the more it picks up."),
        Q("$100 grows 10% in year one. How much do you have?", ["$101", "$110", "$100", "$200"], 1, "$100 + $10 = $110."),
        Q("In compound growth, why is the gain bigger in year 2 than year 1?", ["Banks give bonuses",
          "You're earning on a bigger amount", "The rate always goes up", "It isn't bigger"], 1,
          "Year 2's percentage applies to the original money plus year 1's gain."),
        Q("What's the 'secret ingredient' that makes compounding powerful?", ["Luck", "Time", "Trading every day",
          "Picking hot stocks"], 1, "The longer money compounds, the faster it grows."),
        Q("What's the difference between simple and compound growth?", ["There's no difference",
          "Compound growth earns on past earnings too", "Simple growth is always bigger", "Simple growth is illegal"], 1,
          "Simple growth only earns on the original amount."),
        Q("Why does starting early matter so much?", ["Stocks are cheaper for kids", "More years let compounding work",
          "You pay less tax as a kid", "It doesn't matter"], 1, "Compounding needs time to snowball."),
        Q("At 10% a year, about how much does $1,000 grow to in 30 years?", ["$1,300", "$4,000", "About $17,400",
          "$1 million"], 2, "Thanks to compounding, it's roughly $17,400."),
        Q("What does the Rule of 72 estimate?", ["How long until money doubles", "Your tax bill",
          "The price of a stock", "How many stocks to own"], 0, "72 ÷ growth rate ≈ years to double."),
        Q("When in a long investment does most compound growth happen?", ["In the first year", "Near the end",
          "Evenly every year", "Never"], 1, "Growth speeds up later because the base is bigger."),
        Q("Do real investments grow the same percent every year?", ["Yes, always exactly", "No, they go up and down",
          "Only on weekends", "Only bonds do"], 1, "Real returns change year to year, and some years are negative."),
        Q("$100 grows 10% a year for 2 years with compounding. What do you have?", ["$120", "$121", "$110", "$200"], 1,
          "$100 → $110 → $121."),
        G(_gen_compound), G(_gen_rule72),
    ], activity=calc("Compound growth calculator",
                     "Change the numbers and watch how time and steady saving make a difference.",
                     [("start", "Starting amount ($)", 100, 0, 100000, 50),
                      ("monthly", "Added each month ($)", 20, 0, 5000, 5),
                      ("rate", "Growth per year (%)", 7, 0, 15, 1),
                      ("years", "Years", 20, 1, 60, 1)], _compound_calc)),

    L("risk-and-return", "Risk and return", 9, [
        ("""### No free lunch

In investing, **risk** and **return** go together.

- **Return** is how much money an investment makes (or loses).
- **Risk** is how much its value bounces around, including the chance of losing money.

Usually, investments that **might** earn more also come with **bigger ups and downs**.""",
         scale("The risk ladder", "Safer, lower return", "Riskier, higher possible return",
               [("Savings account", 5), ("Government bonds", 22), ("Company bonds", 40),
                ("Big company stocks", 62), ("Small company stocks", 80), ("Brand-new startups", 96)])),
        """### Why does it work like this?

Imagine two friends ask to borrow $10.
- Friend A always pays back on time.
- Friend B sometimes forgets.

You'd probably want Friend B to pay you back **extra** to make lending worth the worry. Investing works the same way. People want to be **paid more** for taking bigger chances.

So riskier investments must offer the **possibility** of bigger rewards, or nobody would buy them.""",
        ("""### "Possibility" is the key word

Higher risk doesn't mean higher return for sure. It means a **wider range** of outcomes: some great, some terrible.

A safe investment might give +3% almost every year. A risky one might give +40% one year and −30% the next.""",
         bars("Two made-up investments over 5 years", ["Yr 1", "Yr 2", "Yr 3", "Yr 4", "Yr 5"],
              [40, -30, 25, -10, 15], "%", colors=["#316879", "#F47A60", "#316879", "#F47A60", "#316879"],
              note="A risky investment's yearly returns jump around. A safe one would show small, steady bars.")),
        """### Your risk tolerance

**Risk tolerance** is how much up-and-down you can handle. It depends on:

- **Time:** Money you need soon should take less risk.
- **Money:** Could you afford to lose some of it?
- **Feelings:** Would seeing your investment drop 20% make you panic?

Everyone's answer is different, and that's okay. There's no single "right" amount of risk.""",
        """### Red flag: high return, no risk

If someone promises **big returns with no risk**, be very careful. That combination doesn't exist in real investing.

It's one of the most common signs of a **scam**. Real investments always trade some risk for the chance of a return.

Remember: if it sounds too good to be true, it probably is.""",
    ], [
        Q("What's the usual link between risk and return?", ["Higher possible return usually means higher risk",
          "Higher return always means lower risk", "They're not related", "Safe things earn the most"], 0,
          "People need the chance of bigger rewards to take bigger risks."),
        Q("What is 'return'?", ["How much an investment makes or loses", "A store refund", "The bank's address",
          "A stock symbol"], 0, "Return is the gain or loss on an investment."),
        Q("Which is usually the SAFEST?", ["A brand-new startup", "A small company stock", "A savings account",
          "A big company stock"], 2, "Savings accounts are among the safest places for money."),
        Q("Which is usually the RISKIEST?", ["A savings account", "Government bonds", "A brand-new startup",
          "A big company's bonds"], 2, "Young companies can grow a lot but often fail."),
        Q("What is risk tolerance?", ["How much up-and-down you can handle", "A bank rule", "A type of fee",
          "How fast a stock moves"], 0, "It depends on your time, money, and feelings."),
        Q("Why do riskier investments need to offer bigger possible rewards?", ["The law says so",
          "Otherwise nobody would take the extra risk", "They don't", "Banks set the rewards"], 1,
          "People need to be paid for taking extra chances."),
        Q("Higher risk means...", ["You'll definitely earn more", "A wider range of outcomes, good and bad",
          "You can't lose money", "Lower fees"], 1, "Higher risk means bigger swings both ways."),
        Q("Someone promises you huge returns with zero risk. This is most likely...", ["A great deal",
          "A warning sign of a scam", "A government bond", "A savings account"], 1,
          "High return with no risk doesn't exist in real investing."),
        Q("Who should usually take LESS risk?", ["Someone who needs the money very soon",
          "Someone investing for 40 years", "Everyone the same", "Nobody"], 0, "Short time frames leave no time to recover."),
        Q("Is there one 'right' amount of risk for everyone?", ["Yes, the same for all", "No, it depends on the person",
          "Only rich people can take risk", "Only kids can take risk"], 1, "Risk tolerance is personal."),
        Q("A risky investment went +40% one year and −30% the next. This shows...", ["It's a savings account",
          "Risky investments swing a lot", "It's guaranteed", "Nothing"], 1, "Big swings are what risk looks like."),
        Q("Which thing affects your risk tolerance?", ["How soon you need the money", "Your favorite color",
          "The weather", "Your shoe size"], 0, "Time, money, and feelings all matter."),
    ], activity=scenario("How would you feel?",
                         "There's no wrong answer here. This helps you understand your own risk tolerance.",
                         "You invested $100 for a goal that's 10 years away. A month later, it's worth $80. What do you do?",
                         [("Sell right away so I don't lose more",
                           "That's a common feeling! It may mean you prefer lower-risk investments. Selling after a drop "
                           "locks in the loss, so many people plan ahead for how they'll react.", False),
                          ("Wait. The goal is 10 years away",
                           "With a long time frame, there's room for prices to recover (though it's never guaranteed). "
                           "This suggests you can handle more ups and downs.", True),
                          ("I'd feel stressed but not sure what to do",
                           "Totally normal. That's why it helps to decide your plan BEFORE investing, and to only "
                           "invest money you won't need soon.", True)])),

    L("inflation", "Inflation: why prices go up", 9, [
        ("""### Why did candy cost less in the past?

Ask a grown-up what a candy bar cost when they were your age. It was probably a lot less!

**Inflation** is when prices of things slowly rise over time. It means each dollar buys a little **less** than before.""",
         bars("Made-up candy bar price over time", ["30 yrs ago", "20 yrs ago", "10 yrs ago", "Today"],
              [0.50, 0.75, 1.00, 1.50], "$", note="Same candy bar, higher price. That's inflation.")),
        ("""### Your money shrinks (sort of)

Say a pizza costs $10 today and prices rise 5% this year. Next year the pizza costs **$10.50**.

If you kept a $10 bill in a drawer, you still have $10, but now it **can't buy the whole pizza**.

The number on the bill didn't change, but its **buying power** did. Buying power is how much stuff your money can actually get.""",
         icons([("Today: $10", "🍕 = 1 whole pizza"), ("Next year: $10", "🍕 minus a bite (pizza is $10.50)")])),
        """### Why does inflation happen?

A few big reasons:
- **More demand:** if lots of people want to buy something and there's not enough, prices go up.
- **Higher costs:** if ingredients, gas, or wages get more expensive, businesses raise prices.
- **More money around:** when there's a lot more money in the economy, each dollar can be worth less.

A small, steady amount of inflation is normal. In the U.S., the central bank aims for about 2% a year.""",
        ("""### Beating inflation

This is a big reason people invest: to grow money **faster than prices rise**.

Your **real return** is what you earn **after** inflation:

**Real return ≈ your return − inflation**

If your money grows 7% and inflation is 3%, your real return is about **4%**. If your money grows 2% and inflation is 3%, you actually **lost** buying power.""",
         bars("Real return examples", ["Grows 7%, inflation 3%", "Grows 3%, inflation 3%", "Grows 2%, inflation 3%"],
              [4, 0, -1], "%", colors=["#316879", "#CED7D8", "#F47A60"])),
        """### How inflation is measured

The government tracks the prices of a big "shopping basket" of everyday things: food, rent, gas, clothes, and more. This is called the **Consumer Price Index (CPI)**.

When the CPI report comes out each month, it shows how fast prices are rising. It's big news for investors, because high inflation can lead the central bank (the **Federal Reserve**) to raise interest rates. You'll learn about that in the economy unit.""",
    ], [
        Q("What is inflation?", ["Prices slowly rising over time", "Prices falling", "A type of stock", "A bank fee"], 0,
          "Inflation means things cost more over time."),
        Q("When there's inflation, each dollar buys...", ["More", "Less", "The same", "Nothing"], 1,
          "Rising prices mean each dollar buys less."),
        Q("What is 'buying power'?", ["How much stuff your money can buy", "How strong you are",
          "The price of a stock", "A type of coupon"], 0, "Buying power is what your money can actually get."),
        Q("Which can cause inflation?", ["Lots of people wanting things that are in short supply",
          "Everyone stopping shopping", "Stores closing at night", "Rainy weather only"], 0,
          "High demand with limited supply pushes prices up."),
        Q("About what yearly inflation rate does the U.S. central bank aim for?", ["0%", "About 2%", "20%", "50%"], 1,
          "The Federal Reserve targets about 2% a year over time."),
        Q("Why is inflation a reason to invest?", ["Investments may grow faster than prices rise",
          "Investing stops inflation", "Inflation only affects stocks", "It isn't a reason"], 0,
          "People invest to keep and grow buying power."),
        Q("Your money grows 2% and inflation is 3%. What happened to your buying power?", ["It grew",
          "It shrank a little", "It stayed exactly the same", "It doubled"], 1, "2% − 3% = −1%, a loss of buying power."),
        Q("What does CPI stand for?", ["Consumer Price Index", "Company Profit Income", "Cash Per Investor",
          "Central Pizza Index"], 0, "The Consumer Price Index tracks everyday prices."),
        Q("What does the CPI track?", ["Prices of everyday goods and services", "Stock prices", "Company profits",
          "School grades"], 0, "It's a basket of things people buy, like food and rent."),
        Q("High inflation can lead the Federal Reserve to...", ["Raise interest rates", "Close the stock market",
          "Print free pizza", "Ban shopping"], 0, "Raising rates is the Fed's main tool to fight inflation."),
        Q("You keep $100 in a drawer for 10 years with inflation. What happens?", ["It grows to $200",
          "It's still $100 but buys less", "It disappears", "It buys more"], 1, "Cash keeps its number but loses buying power."),
        Q("What is a 'real return'?", ["Your return after subtracting inflation", "A refund at a store",
          "Your return before fees", "A return that's guaranteed"], 0, "Real return ≈ return − inflation."),
        G(_gen_inflation), G(_gen_real_return),
    ], activity=calc("Future price calculator", "Pick something you like and see what it might cost in the future.",
                     [("price", "Price today ($)", 60.0, 1.0, 10000.0, 1.0), ("rate", "Inflation per year (%)", 3.0, 0.0, 15.0, 0.5),
                      ("years", "Years from now", 10, 1, 50, 1)], _inflation_calc)),

    L("diversification", "Diversification: don't put all your eggs in one basket", 9, [
        ("""### The egg basket

Imagine carrying all your eggs in one basket. If you trip, **every egg breaks**.

Now imagine splitting them into ten baskets. If you trip with one, you only lose a few.

**Diversification** means spreading your money across many different investments, so one bad one can't wipe you out.""",
         icons([("One basket", "🧺 🥚🥚🥚🥚🥚🥚🥚🥚🥚🥚 → trip → 💥 all gone"),
                ("Ten baskets", "🧺🥚 🧺🥚 🧺🥚 🧺🥚 🧺🥚 ... → trip → lose just one")])),
        ("""### The math of spreading out

- Own **1** company and it fails → you lose **100%**.
- Own **10** companies equally and one fails → you lose **10%**.
- Own **100** companies equally and one fails → you lose **1%**.

The more you spread out, the less any single surprise can hurt you.""",
         bars("How much you lose if one company fails", ["Own 1", "Own 10", "Own 100"], [100, 10, 1], "%",
              colors=["#F47A60", "#F2B880", "#316879"])),
        ("""### Ways to spread out

You can diversify in lots of ways:
- **Different companies:** not just one
- **Different industries:** tech, food, health, energy, banks
- **Different types of assets:** stocks, bonds, cash
- **Different countries:** not only the U.S.

Different investments often move differently. When one is down, another might be up.""",
         pie("An example of a spread-out mix", ["Tech", "Health", "Food & stores", "Energy", "Banks", "Other"],
             [25, 15, 15, 10, 15, 20], note="Just an example to show the idea, not a recommended mix.")),
        """### It's not magic

Diversification **lowers** risk, but it doesn't **remove** it. When the whole market falls, like in a recession, most stocks drop together.

There's also a trade-off: if you spread out, you won't get the full gain if one company does amazingly. Most investors accept that in exchange for a smoother ride.""",
        """### An easy way to diversify

Buying 100 different stocks one by one would be a lot of work. That's why many people use **funds**, like **index funds** and **ETFs**.

One share of a fund can hold hundreds of companies at once. It's like buying a whole box of assorted chocolates instead of picking each one. You'll learn more about funds in Unit 8.""",
    ], [
        Q("What does diversification mean?", ["Putting all your money in one stock", "Spreading money across many investments",
          "Trading every day", "Only keeping cash"], 1, "Spreading out means one bad pick can't sink you."),
        Q("What saying describes diversification?", ["Don't put all your eggs in one basket", "The early bird gets the worm",
          "Time is money", "Practice makes perfect"], 0, "Split your eggs so one trip doesn't break them all."),
        Q("You own 1 company and it fails. How much do you lose?", ["1%", "10%", "50%", "100%"], 3,
          "With one company, it's everything."),
        Q("Which is a way to diversify?", ["Owning companies in different industries", "Buying more of the same stock",
          "Only owning tech companies", "Keeping everything in one company"], 0, "Different industries often move differently."),
        Q("Does diversification remove all risk?", ["Yes, completely", "No, it lowers risk but doesn't remove it",
          "It makes risk bigger", "It only works for bonds"], 1, "In a big market drop, most stocks fall together."),
        Q("What's a trade-off of diversifying?", ["You won't get the full gain from your single best pick",
          "It's against the law", "You can't ever sell", "It always loses money"], 0,
          "Spreading out means smoother results, but less from any one winner."),
        Q("What's an easy way to own hundreds of companies at once?", ["Buy a fund like an index fund",
          "Buy one share of one company", "Keep cash in a drawer", "Buy a lottery ticket"], 0,
          "Funds hold many companies in one investment."),
        Q("Why do different investments help balance each other?", ["They often move differently",
          "They always move the same", "Banks make them", "They don't"], 0, "When one is down, another may be up."),
        Q("Which is the MOST diversified?", ["One tech company", "Three tech companies",
          "500 companies in many industries", "One bank"], 2, "More companies across more industries is more diversified."),
        Q("Which is NOT a way to diversify?", ["Different countries", "Different industries",
          "Putting everything in your favorite company", "Different types of assets"], 2,
          "One company is the opposite of diversified."),
        Q("When does diversification help the LEAST?", ["When one company has bad news",
          "When the whole market falls together", "When one industry struggles", "It always helps equally"], 1,
          "In a broad crash, most investments drop at once."),
        Q("Owning stocks, bonds, AND cash is diversifying across...", ["Types of assets", "Countries only",
          "Nothing", "Weekdays"], 0, "Stocks, bonds, and cash are different asset types."),
        G(_gen_diversify),
    ], activity=sort("Spread out or all in one?", "Is each choice diversified or concentrated (all in one place)?",
                     ["Diversified", "Concentrated"], [
        ("All your money in one video game company", "Concentrated"),
        ("A fund with 500 companies", "Diversified"),
        ("Stocks, bonds, and some cash", "Diversified"),
        ("Five companies that all make phones", "Concentrated"),
        ("Companies in tech, food, health, and energy", "Diversified"),
        ("All your money in one friend's business", "Concentrated"),
    ])),
])
