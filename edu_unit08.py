"""Unit 8: Funds and long-term investing."""

from lesson_types import (G, L, Q, bars, calc, compare, flow, icons, line, money, num_q, scenario, sort)


def _gen_fee(rng):
    amount = rng.choice([1000, 5000, 10000, 20000, 50000])
    fee = rng.choice([0.03, 0.05, 0.10, 0.50, 1.00])
    cost = amount * fee / 100
    return num_q(f"You have {money(amount, 0)} in a fund with a {fee:.2f}% expense ratio. About how much do you pay in fees per year?",
                 cost, [cost * 10, cost / 10, fee * 100], f"{fee:.2f}% of {money(amount, 0)} = {money(cost)}.", fmt=money)


def _gen_dca(rng):
    amt = rng.choice([60, 100, 120])
    p = rng.sample([10, 12, 15, 20, 30], 3)
    shares = sum(amt / x for x in p)
    return num_q(f"You invest {money(amt, 0)} each month. The fund's price is {money(p[0], 0)}, then {money(p[1], 0)}, "
                 f"then {money(p[2], 0)}. About how many shares do you own after 3 months?",
                 shares, [3 * amt / max(p), 3 * amt / min(p), amt * 3 / 10 + 5],
                 " + ".join(f"{amt}/{x}" for x in p) + f" ≈ {shares:.1f} shares.", fmt=lambda x: f"{x:.1f} shares")


def _gen_tax_type(rng):
    months = rng.choice([2, 5, 8, 11, 13, 18, 24, 36])
    ans = "Long-term" if months > 12 else "Short-term"
    return Q(f"You sell a stock for a profit after holding it {months} months. In the U.S., what kind of capital gain is this?",
             [ans, "Short-term" if ans == "Long-term" else "Long-term", "Not taxed ever", "A dividend"], 0,
             "Held more than one year = long-term; one year or less = short-term.")


def _gen_gain(rng):
    buy = rng.choice([20, 40, 50, 100])
    sell = buy + rng.choice([-10, 5, 10, 25, 50])
    shares = rng.choice([5, 10, 20])
    g = (sell - buy) * shares
    return num_q(f"You bought {shares} shares at {money(buy, 0)} and sold them at {money(sell, 0)}. What's your gain or loss?",
                 g, [sell * shares, (sell - buy), -g], f"({money(sell, 0)} − {money(buy, 0)}) × {shares} = {money(g, 0)}.",
                 fmt=lambda x: money(x, 0))


def _fee_calc(v):
    years, start, r = int(v["years"]), v["start"], v["growth"] / 100
    low = start * (1 + r - v["low"] / 100) ** years
    high = start * (1 + r - v["high"] / 100) ** years
    xs = list(range(0, years + 1, max(1, years // 6)))
    return (f"After {years} years: **{money(low, 0)}** with the {v['low']:.2f}% fee vs. **{money(high, 0)}** with the {v['high']:.2f}% fee. "
            f"The higher fee costs you about **{money(low - high, 0)}**!\n\n(Practice math with a steady made-up growth rate.)",
            line("Same investment, different fees", xs, {f"{v['low']:.2f}% fee": [round(start * (1 + r - v["low"] / 100) ** y) for y in xs],
                                                          f"{v['high']:.2f}% fee": [round(start * (1 + r - v["high"] / 100) ** y) for y in xs]}, "$"))


def _dca_calc(v):
    prices = [v["p1"], v["p2"], v["p3"], v["p4"]]
    shares = sum(v["amount"] / p for p in prices)
    spent = v["amount"] * 4
    return (f"You spent {money(spent, 0)} and bought **{shares:.2f} shares**. Your average cost is **{money(spent / shares)}** per share, "
            f"while the average price was {money(sum(prices) / 4)}.\n\nYou bought more shares when the price was low!",
            bars("Shares bought each month", ["Month 1", "Month 2", "Month 3", "Month 4"], [round(v["amount"] / p, 2) for p in prices], ""))


UNIT = ("Funds & long-term investing", "Index funds, ETFs, fees, steady investing, and taxes.", [

    L("etfs-index-funds", "Index funds and ETFs", 10, [
        ("""### A basket of stocks

Picking individual stocks is hard. What if you could buy **a little bit of hundreds of companies** all at once?

That's what a **fund** does. A fund pools money from lots of investors and buys many stocks (or bonds). When you buy a share of the fund, you own a tiny slice of **everything** inside it.""",
         flow([("👥", "Many investors", "put money in"), ("🧺", "The fund", "pools the money"), ("🏢🏢🏢", "Buys many stocks", "hundreds of companies"),
               ("🍰", "You own a slice", "of all of them")], "How a fund works")),
        """### Index funds

An **index fund** simply copies an index, like the S&P 500. It buys every company in the index, in the same proportions.

Nobody is trying to pick winners. The fund just follows the list. That's called **passive investing**.

Because there's no team of stock-pickers to pay, index funds usually have **very low fees**.""",
        ("""### ETFs

An **ETF** (exchange-traded fund) is a fund that trades on the stock exchange **just like a stock**. You can buy or sell it any time the market is open.

Many ETFs are index funds, like ETFs that track the S&P 500. Others focus on a sector (like health care), a country, bonds, or a theme.""",
         compare("Single stock", ["One company", "If it fails, big loss", "You must research it"],
                 "Index fund / ETF", ["Hundreds of companies", "One failure = small dent", "Instant diversification"])),
        ("""### Why so popular?

Index funds have become hugely popular because:
- **Instant diversification** across many companies
- **Low fees**
- **Simple:** no need to pick stocks
- Most professional stock-pickers **don't beat** the index over the long run anyway

The trade-off: you'll never beat the market with an index fund. You'll get about the market's return, minus a small fee.""",
         bars("Rough share of active stock funds that trailed their index over 15+ years", ["Trailed the index", "Beat the index"], [88, 12], "%",
              colors=["#F47A60", "#316879"], note="Rough illustration based on long-running studies; exact numbers vary by period.")),
        """### Funds still go down

An index fund is diversified, but it's **not risk-free**. If the whole market falls 30%, an S&P 500 index fund falls about 30% too.

Index funds reduce the risk of **one company** hurting you. They don't remove the risk of the **whole market** going down. That's why your timeline still matters.""",
    ], [
        Q("What is a fund?", ["A pool of money from many investors that buys many investments", "A single stock", "A bank loan",
          "A type of tax"], 0, "Funds pool money to buy many things."),
        Q("What does an index fund do?", ["Copies an index like the S&P 500", "Picks a few hot stocks", "Lends money", "Pays a fixed rate"], 0,
          "It follows the list."),
        Q("What is passive investing?", ["Following an index instead of picking stocks", "Never investing", "Trading every minute",
          "Only buying bonds"], 0, "No stock-picking."),
        Q("What does ETF stand for?", ["Exchange-traded fund", "Extra-tax fund", "Easy trading formula", "Every time fund"], 0,
          "ETFs trade like stocks."),
        Q("How do ETFs trade?", ["Like stocks, during market hours", "Only once a year", "Only by mail", "They can't be traded"], 0,
          "You can buy or sell them anytime the market is open."),
        Q("Why do index funds usually have low fees?", ["No team of stock-pickers to pay", "They're illegal to charge",
          "They don't hold stocks", "They charge high fees"], 0, "Passive = cheaper."),
        Q("Which is a benefit of index funds?", ["Instant diversification", "Guaranteed profits", "Beating the market always",
          "No risk ever"], 0, "One purchase covers many companies."),
        Q("What's the trade-off with index funds?", ["You won't beat the market", "They're very expensive", "They hold one stock",
          "You can't sell"], 0, "You get about the market's return."),
        Q("If the whole market falls 30%, an S&P 500 index fund...", ["Falls about 30% too", "Rises 30%", "Stays the same",
          "Disappears"], 0, "It follows the market."),
        Q("Do most professional stock-pickers beat the index over long periods?", ["No", "Yes", "All of them", "Exactly half"], 0,
          "Most trail the index."),
        Q("Index funds protect you from...", ["One company hurting you badly", "The whole market falling", "All risk", "Taxes"], 0,
          "They diversify company risk, not market risk."),
        Q("Which could an ETF focus on?", ["A sector like health care", "Only one stock ever", "Your school grades", "Weather"], 0,
          "ETFs can track sectors, countries, bonds, and more."),
    ], activity=scenario("One stock or a fund?", "Think about diversification.",
                         "Your cousin wants to invest $500 for 20 years but doesn't want to research companies. Which choice fits that goal best?",
                         [("A low-cost index fund that tracks a broad market", "That fits well: broad diversification, low cost, and no stock-picking needed. (This is a learning example, not advice for anyone's real money.)", True),
                          ("All $500 in one trendy company", "That's concentrated. If that company struggles, all the money suffers, and it needs research.", False),
                          ("Keep it all in a drawer for 20 years", "Very safe from drops, but inflation would shrink its buying power over 20 years.", False)])),

    L("fees-expense-ratios", "Mutual funds and fees", 10, [
        ("""### Mutual funds

A **mutual fund** is another kind of fund that pools investors' money. Two big differences from ETFs:
- Mutual funds trade **once a day**, at the price set after the market closes.
- Many mutual funds are **actively managed**: a manager picks the stocks, trying to beat the market.""",
         compare("ETF", ["Trades all day like a stock", "Mostly passive index funds", "Usually low fees"],
                 "Mutual fund", ["Trades once a day after close", "Often actively managed", "Fees vary a lot"])),
        ("""### The expense ratio

Every fund charges a yearly fee called the **expense ratio**, shown as a percent of your money.

- An expense ratio of **0.05%** costs **$5 a year** for every $10,000 invested.
- An expense ratio of **1.00%** costs **$100 a year** for every $10,000.

The fee is taken out automatically, so you never see a bill. That makes it easy to ignore, but it matters a lot!""",
         bars("Yearly fee on $10,000", ["0.03% fee", "0.10% fee", "0.50% fee", "1.00% fee"], [3, 10, 50, 100], "$",
              colors=["#316879", "#4FB3A9", "#F2B880", "#F47A60"])),
        ("""### Small fees, big difference

Because of compounding, fees add up dramatically over time. Imagine investing $10,000 that grows 7% a year before fees, for 30 years:
- With a **0.05%** fee: about **$75,000**
- With a **1.00%** fee: about **$57,000**

That tiny-looking 1% fee cost about **$18,000**!""",
         line("$10,000 over 30 years at 7%, different fees", [0, 5, 10, 15, 20, 25, 30],
              {"0.05% fee": [10000, 14000, 19600, 27500, 38500, 54000, 75600],
               "1.00% fee": [10000, 13400, 17900, 24000, 32100, 43000, 57400]}, "$")),
        """### Active vs. passive

**Active funds** pay managers and researchers to pick stocks, so they usually charge **higher fees**. To be worth it, they need to beat the index by **more than** the extra fee.

Studies over many years have found that most active funds don't manage that over the long run. Some do, but it's very hard to know **in advance** which ones will.""",
        """### Other costs to watch

Besides the expense ratio, some funds have:
- **Sales loads:** a fee just to buy (or sell) the fund
- **Account fees** from the broker
- **Trading costs**, like the bid-ask spread

When comparing funds, a good habit is to look up the expense ratio. It's one of the few things about investing you can actually **control**.""",
    ], [
        Q("How often do mutual funds trade?", ["Once a day after the close", "Every second", "Once a year", "Never"], 0,
          "Mutual funds are priced once daily."),
        Q("What is an actively managed fund?", ["A fund where a manager picks stocks to try to beat the market", "A fund that copies an index",
          "A savings account", "A fund for athletes"], 0, "Active = stock-picking."),
        Q("What is an expense ratio?", ["A fund's yearly fee as a percent of your money", "The stock price", "A dividend", "A tax rate"], 0,
          "It's the yearly cost."),
        Q("A 1.00% expense ratio on $10,000 costs about how much per year?", ["$100", "$10", "$1,000", "$1"], 0, "1% of $10,000."),
        Q("A 0.05% expense ratio on $10,000 costs about how much per year?", ["$5", "$50", "$500", "$0.50"], 0, "0.05% of $10,000."),
        Q("Why are fees easy to ignore?", ["They're taken out automatically", "They're printed in red", "They're illegal", "They're free"], 0,
          "You never see a bill."),
        Q("Why do small fees matter so much over time?", ["They compound and shrink your growth", "They don't", "They're refunded",
          "They only apply once"], 0, "Fees reduce what compounds."),
        Q("Why do active funds usually charge more?", ["They pay managers and researchers", "They're required to", "They hold fewer stocks",
          "They don't"], 0, "Stock-picking costs money."),
        Q("To be worth it, an active fund must beat the index by more than...", ["Its extra fee", "1 cent", "100%", "Nothing"], 0,
          "Otherwise you'd do better with the index."),
        Q("What is a sales load?", ["A fee just to buy or sell a fund", "A truck", "A dividend", "A stock split"], 0,
          "Loads are sales charges."),
        Q("Which is something about investing you can control?", ["The fees you pay", "The stock market's direction", "Interest rates",
          "The economy"], 0, "You can choose lower-cost funds."),
        Q("Is it easy to know in advance which active funds will beat the market?", ["No, it's very hard", "Yes, always", "Yes, pick the newest",
          "Yes, pick the biggest"], 0, "Past winners often don't keep winning."),
        G(_gen_fee),
    ], activity=calc("The fee difference", "See how two different fees change the same investment.",
                     [("start", "Amount invested ($)", 10000, 100, 10000000, 500), ("growth", "Growth per year before fees (%)", 7.0, 0.0, 15.0, 0.5),
                      ("low", "Low fee (%)", 0.05, 0.0, 3.0, 0.05), ("high", "High fee (%)", 1.00, 0.0, 3.0, 0.05),
                      ("years", "Years", 30, 1, 60, 1)], _fee_calc)),

    L("dollar-cost-averaging", "Dollar-cost averaging", 9, [
        ("""### Investing a little at a time

**Dollar-cost averaging (DCA)** means investing the **same amount of money** on a regular schedule, like $50 every month, no matter what the price is.

Many people do this automatically, for example with part of every paycheck going into a retirement fund.""",
         icons([("Month 1", "💵 $50 → buy"), ("Month 2", "💵 $50 → buy"), ("Month 3", "💵 $50 → buy"), ("Month 4", "💵 $50 → buy")],
               "Same amount, every month")),
        ("""### Buying more when prices are low

Because you invest the same dollars each time:
- When the price is **high**, your $50 buys **fewer** shares.
- When the price is **low**, your $50 buys **more** shares.

So you automatically buy more when things are "on sale."
- Month 1: price $10 → 5 shares
- Month 2: price $5 → 10 shares
- Month 3: price $10 → 5 shares""",
         bars("Shares bought with $50 each month", ["Price $10", "Price $5", "Price $10"], [5, 10, 5], "",
              colors=["#316879", "#F47A60", "#316879"], note="20 shares for $150: an average cost of $7.50, though the average price was $8.33.")),
        """### Taking the guesswork out

Nobody knows the best day to invest. DCA removes the stress of trying to **time the market**.

It also builds a **habit**. Investing regularly, in good times and bad, is one of the simplest ways people grow money over time, and it helps avoid emotional decisions like buying only when everyone's excited or selling when everyone's scared.""",
        ("""### DCA vs. all at once

If you have a big chunk of money at once, is DCA better than investing it all immediately?

Studies have found that because markets have **usually** risen over time, investing all at once has **often** come out ahead. But DCA can feel much easier emotionally, and it reduces the regret of investing everything right before a drop.

For most people investing from each paycheck, DCA happens naturally anyway.""",
         compare("All at once", ["Money starts working right away", "Often ahead when markets rise", "Painful if a drop comes right after"],
                 "Dollar-cost averaging", ["Spreads out the timing", "Less regret if prices drop", "Easy, automatic habit"])),
        """### DCA isn't magic

DCA doesn't **guarantee** a profit or protect against losses if prices fall for a long time. If an investment keeps going down for years, buying more of it doesn't fix that.

It works best with diversified investments (like broad index funds) held for a long time.""",
    ], [
        Q("What is dollar-cost averaging?", ["Investing the same amount on a regular schedule", "Buying only when prices are low",
          "Selling every month", "Converting dollars to euros"], 0, "Same dollars, regular timing."),
        Q("With DCA, when the price is low your money buys...", ["More shares", "Fewer shares", "No shares", "The same shares"], 0,
          "Lower price = more shares per dollar."),
        Q("With DCA, when the price is high your money buys...", ["Fewer shares", "More shares", "Free shares", "No shares"], 0,
          "Higher price = fewer shares."),
        Q("$50 at a $10 price buys how many shares?", ["5", "10", "50", "500"], 0, "$50 ÷ $10 = 5."),
        Q("What's a big benefit of DCA?", ["It removes the stress of timing the market", "It guarantees profit", "It has no fees",
          "It makes stocks rise"], 0, "No guessing the best day."),
        Q("Does DCA guarantee a profit?", ["No", "Yes", "Only for kids", "Only in bull markets"], 0, "No method guarantees profit."),
        Q("Why has investing all at once often come out ahead?", ["Markets have usually risen over time", "It's cheaper",
          "DCA is illegal", "It hasn't"], 0, "Money invested sooner had more time to grow."),
        Q("Why might someone prefer DCA anyway?", ["It's easier emotionally and reduces regret", "It always earns more",
          "It's required", "It has no risk"], 0, "Spreading out timing feels safer."),
        Q("A common example of DCA is...", ["Part of every paycheck going into a retirement fund", "Buying one stock once",
          "Selling everything in a crash", "Buying lottery tickets"], 0, "Automatic regular investing."),
        Q("DCA works best with...", ["Diversified investments held a long time", "One risky stock for a week", "Cash in a drawer",
          "Day trading"], 0, "Broad funds over years."),
        Q("Can buying more of something that keeps falling for years fix the problem?", ["No", "Yes, always", "Only with DCA",
          "Only on Mondays"], 0, "DCA can't rescue a bad investment."),
        Q("DCA helps avoid which mistake?", ["Making emotional decisions about timing", "Paying taxes", "Owning funds", "Saving money"], 0,
          "Regular investing reduces emotional timing."),
        G(_gen_dca),
    ], activity=calc("DCA simulator", "Invest the same amount for 4 months while the price changes.",
                     [("amount", "Invested each month ($)", 100, 1, 100000, 10), ("p1", "Price month 1 ($)", 20.0, 1.0, 5000.0, 1.0),
                      ("p2", "Price month 2 ($)", 15.0, 1.0, 5000.0, 1.0), ("p3", "Price month 3 ($)", 10.0, 1.0, 5000.0, 1.0),
                      ("p4", "Price month 4 ($)", 18.0, 1.0, 5000.0, 1.0)], _dca_calc)),

    L("retirement-accounts", "Retirement accounts", 10, [
        ("""### Special accounts with tax perks

In the U.S., there are special accounts designed to help people save for **retirement** (when they stop working, usually in their 60s). The big perk: they get **tax advantages**, so more of your money can grow.

The two most common:
- **401(k):** offered through a job
- **IRA:** an Individual Retirement Account you open yourself""",
         icons([("🏢 401(k)", "through your job, sometimes with a match"), ("🙋 IRA", "you open it yourself at a broker"),
                ("👶 Custodial IRA", "for minors with earned income, run by a parent")], "Common retirement accounts")),
        ("""### Traditional vs. Roth

Both 401(k)s and IRAs come in two main flavors:
- **Traditional:** you get a tax break **now**, then pay taxes when you take money out in retirement.
- **Roth:** you pay taxes **now**, then the money grows and comes out **tax-free** in retirement (if you follow the rules).

Roth accounts can be especially powerful for young people, since decades of growth can come out tax-free.""",
         compare("Traditional", ["Tax break now", "Pay taxes later", "Taxes on withdrawals in retirement"],
                 "Roth", ["Pay taxes now", "Grows tax-free", "Tax-free withdrawals in retirement (following the rules)"])),
        ("""### The employer match

Many employers offer a **401(k) match**: if you put money in, they add some too. For example, a company might match 50% of what you put in, up to a limit.

A match is like **free money** added to your savings. That's why many people try to contribute at least enough to get the full match.""",
         bars("You put in $1,000, employer matches 50%", ["You put in", "Employer adds", "Total saved"], [1000, 500, 1500], "$",
              colors=["#316879", "#F47A60", "#4FB3A9"])),
        """### Rules to know

Retirement accounts come with rules:
- There are **yearly limits** on how much you can put in. The limits change over time, so check the IRS website for current numbers.
- Taking money out **before retirement age** (generally 59½) often means **penalties** and taxes, with some exceptions.
- To put money in an IRA, you need **earned income**, like pay from a job.""",
        """### Teens can start too

If you're under 18 and have **earned income** (like a summer job, babysitting, or mowing lawns that you report), a parent can open a **custodial Roth IRA** for you.

Remember compound growth? Money invested at 16 has **50 years** to grow before a typical retirement age. Even small amounts started early can grow a lot, though investments can lose value too.""",
    ], [
        Q("What are retirement accounts designed for?", ["Saving for when you stop working", "Buying video games", "Paying rent",
          "Short-term trading"], 0, "They're for retirement."),
        Q("What is a 401(k)?", ["A retirement account offered through a job", "A type of stock", "A tax form for kids", "A bank loan"], 0,
          "Employers offer 401(k)s."),
        Q("What is an IRA?", ["An Individual Retirement Account", "An Internet Rate Agency", "A stock exchange", "A dividend"], 0,
          "You open it yourself."),
        Q("With a Traditional account, you pay taxes...", ["Later, when you take money out", "Now, then never again", "Never",
          "Twice"], 0, "Tax break now, taxes later."),
        Q("With a Roth account, you pay taxes...", ["Now, then qualified withdrawals are tax-free", "Later", "Never at all", "Every day"], 0,
          "Pay now, tax-free later."),
        Q("What is an employer match?", ["Your employer adding money when you contribute", "A sports game", "A tax penalty",
          "A loan"], 0, "It's like free money."),
        Q("You put in $1,000 and your employer matches 50%. How much do they add?", ["$500", "$1,000", "$50", "$1,500"], 0,
          "50% of $1,000."),
        Q("What often happens if you take money out of a retirement account early?", ["Penalties and taxes", "A bonus",
          "Nothing", "Free shares"], 0, "Early withdrawals usually cost extra (with some exceptions)."),
        Q("Do contribution limits stay the same forever?", ["No, they change over time", "Yes, forever", "There are no limits",
          "Only for kids"], 0, "Check the IRS for current limits."),
        Q("What do you need to contribute to an IRA?", ["Earned income", "A college degree", "A car", "Nothing"], 0,
          "Like pay from a job."),
        Q("Who controls a custodial Roth IRA for a minor?", ["A parent or guardian", "The minor alone", "The school", "The government"], 0,
          "An adult manages it until the minor is an adult."),
        Q("Why can a Roth be powerful for young people?", ["Decades of growth can come out tax-free", "It has no rules",
          "It guarantees profits", "It's free money from the government"], 0, "Long time + tax-free growth."),
        Q("Generally, what age can you take retirement money out without penalty?", ["59½", "18", "30", "100"], 0,
          "That's the general rule, with exceptions."),
    ], activity=sort("Traditional or Roth?", "Which type of account matches each description?", ["Traditional", "Roth"], [
        ("Pay taxes now, take money out tax-free later", "Roth"), ("Get a tax break now, pay taxes later", "Traditional"),
        ("Qualified withdrawals in retirement are tax-free", "Roth"), ("Withdrawals in retirement are taxed", "Traditional"),
    ])),

    L("taxes-basics", "Taxes on investing (basics)", 9, [
        ("""### Uncle Sam wants a slice

When you make money from investing, the government usually taxes it. Knowing the basics helps you understand what you really keep.

The main kinds of investment income:
- **Capital gains:** profit from selling something for more than you paid
- **Dividends:** cash payments from companies
- **Interest:** from bonds and savings accounts""",
         icons([("📈 Capital gains", "sold for more than you paid"), ("💵 Dividends", "payments from companies"),
                ("🏦 Interest", "from bonds and savings")], "Investment income that can be taxed")),
        ("""### Capital gains and losses

A **capital gain** is your profit when you sell:

**Gain = sale price − price you paid**

Buy a share at $50, sell it at $80 → **$30 gain**.
Buy at $50, sell at $35 → **$15 loss**.

Important: you usually only owe tax when you **sell**. A stock that went up but you still own has an **unrealized** gain: no tax yet.""",
         bars("One share", ["Bought at", "Sold at", "Gain"], [50, 80, 30], "$", colors=["#CED7D8", "#316879", "#4FB3A9"])),
        ("""### Short-term vs. long-term

In the U.S., how long you held the investment matters a lot:
- Held **one year or less** → **short-term** capital gain, taxed like regular income (usually a higher rate).
- Held **more than one year** → **long-term** capital gain, taxed at lower rates for most people.

So patience can mean paying less tax.""",
         compare("Short-term", ["Held 1 year or less", "Taxed like regular income", "Usually higher rate"],
                 "Long-term", ["Held more than 1 year", "Special lower rates", "Usually lower tax"])),
        """### Losses can help

If you sell an investment for a **loss**, that loss can usually **offset** (cancel out) gains. For example, a $500 gain and a $200 loss could mean you're only taxed on $300.

There are rules about this, like the **wash sale rule**, which stops you from claiming a loss if you buy the same investment back within 30 days.""",
        """### Accounts change the rules

Taxes work differently in **retirement accounts** like IRAs and 401(k)s. Inside those, buying and selling usually doesn't create a tax bill each year.

Tax rules and rates can change, and everyone's situation is different. For real decisions, people check official sources like the IRS or talk to a tax professional. This lesson is just the big picture.""",
    ], [
        Q("What is a capital gain?", ["Profit from selling something for more than you paid", "A dividend", "A bank fee",
          "A stock split"], 0, "Sale price minus cost."),
        Q("Buy at $50, sell at $80. What's the gain?", ["$30", "$80", "$130", "$50"], 0, "$80 − $50."),
        Q("When do you usually owe tax on a stock's gain?", ["When you sell it", "Every day it rises", "When you buy it", "Never"], 0,
          "Gains are realized when you sell."),
        Q("What is an unrealized gain?", ["A gain on an investment you still own", "A fake gain", "A dividend", "A loss"], 0,
          "No sale yet, no tax yet."),
        Q("In the U.S., a short-term capital gain comes from holding...", ["One year or less", "More than one year", "Ten years",
          "Exactly one day"], 0, "One year or less."),
        Q("A long-term capital gain comes from holding...", ["More than one year", "One week", "One month", "Six months"], 0,
          "More than a year."),
        Q("Which is usually taxed at a lower rate for most people?", ["Long-term gains", "Short-term gains", "They're always equal",
          "Neither is taxed"], 0, "Patience can lower taxes."),
        Q("How can a capital loss help?", ["It can offset gains", "It earns interest", "It doubles your money", "It can't"], 0,
          "Losses cancel out gains."),
        Q("A $500 gain and a $200 loss could mean you're taxed on...", ["$300", "$700", "$500", "$200"], 0, "$500 − $200."),
        Q("What does the wash sale rule stop?", ["Claiming a loss if you rebuy the same investment within 30 days",
          "Washing your car", "All selling", "Dividends"], 0, "It blocks quick buy-backs for tax losses."),
        Q("Which is a kind of investment income?", ["Dividends", "Birthday gifts", "Allowance", "Lunch money"], 0,
          "Dividends, gains, and interest."),
        Q("Do tax rules ever change?", ["Yes, so check official sources", "No, never", "Only for kids", "Only on holidays"], 0,
          "Rules and rates change over time."),
        G(_gen_tax_type), G(_gen_gain),
    ], activity=sort("Short-term or long-term?", "Each stock was sold for a gain. Which kind of gain is it (U.S. rules)?",
                     ["Short-term", "Long-term"], [
        ("Held 3 months", "Short-term"), ("Held 2 years", "Long-term"), ("Held 11 months", "Short-term"),
        ("Held 5 years", "Long-term"), ("Held 13 months", "Long-term"), ("Held 2 weeks", "Short-term"),
    ])),
])
