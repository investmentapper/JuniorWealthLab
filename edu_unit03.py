"""Unit 3: Reading a company."""

from lesson_types import (G, L, Q, bars, calc, compare, flow, icons, money, num_q, order, pie, scenario, sort,
                          table, waterfall)


def _gen_profit(rng):
    rev = rng.choice([100, 200, 400, 500, 1000])
    m = rng.choice([5, 10, 20, 25])
    exp = rev * (100 - m) / 100
    return num_q(f"A company has ${rev} million in revenue and ${exp:g} million in expenses. What's its profit?",
                 rev - exp, [rev + exp, rev, exp], f"Profit = revenue − expenses = ${rev - exp:g} million.",
                 fmt=lambda x: f"${x:g} million")


def _gen_margin(rng):
    rev = rng.choice([50, 100, 200, 400, 500])
    m = rng.choice([5, 10, 15, 20, 25, 40])
    prof = rev * m / 100
    return num_q(f"Revenue is ${rev} million and profit is ${prof:g} million. What's the profit margin?",
                 m, [100 - m, m * 2, m / 2], f"${prof:g}M ÷ ${rev}M = {m}%.", fmt=lambda x: f"{x:g}%")


def _gen_eps(rng):
    shares = rng.choice([10, 20, 25, 50, 100])
    eps = rng.choice([0.5, 1, 2, 3, 4])
    ni = shares * eps
    return num_q(f"A company earned ${ni:g} million and has {shares} million shares. What's its EPS?",
                 eps, [eps * 10, ni, eps / 2], f"${ni:g}M ÷ {shares}M shares = {money(eps)} per share.", fmt=money)


def _gen_pe(rng):
    eps = rng.choice([1, 2, 3, 4, 5, 10])
    pe = rng.choice([8, 10, 15, 20, 25, 30, 40])
    price = eps * pe
    return num_q(f"A stock costs {money(price, 0)} and its EPS (yearly earnings per share) is {money(eps, 0)}. What's its P/E ratio?",
                 pe, [price * eps, pe + eps, pe * 2], f"P/E = {money(price, 0)} ÷ {money(eps, 0)} = {pe}.", fmt=lambda x: f"{x:g}")


def _gen_fcf(rng):
    ocf = rng.choice([50, 80, 100, 150, 200])
    capex = rng.choice([10, 20, 30, 40])
    return num_q(f"Operating cash flow is ${ocf} million and capital spending is ${capex} million. What's free cash flow?",
                 ocf - capex, [ocf + capex, capex - ocf, ocf], f"${ocf}M − ${capex}M = ${ocf - capex} million.",
                 fmt=lambda x: f"${x:g} million")


def _gen_equity(rng):
    assets = rng.choice([100, 200, 500, 800, 1000])
    debt = assets * rng.choice([20, 40, 50, 60, 75]) // 100
    return num_q(f"A company has ${assets} million in assets and ${debt} million in liabilities. What's shareholders' equity?",
                 assets - debt, [assets + debt, debt, assets], f"Equity = assets − liabilities = ${assets - debt} million.",
                 fmt=lambda x: f"${x:g} million")


def _gen_ps(rng):
    sales = rng.choice([1, 2, 4, 5, 10])
    ps = rng.choice([2, 3, 5, 8, 10])
    cap = sales * ps
    return num_q(f"A company is worth ${cap} billion (market cap) and has ${sales} billion in yearly sales. What's its price-to-sales ratio?",
                 ps, [cap * sales, ps + sales, ps * 2], f"P/S = ${cap}B ÷ ${sales}B = {ps}.", fmt=lambda x: f"{x:g}")


def _pe_calc(v):
    pe = v["price"] / v["eps"]
    years = pe
    return (f"P/E = {money(v['price'])} ÷ {money(v['eps'])} = **{pe:.1f}**.\n\n"
            f"In plain words: you'd pay about **{money(pe)} for every $1** of the company's yearly profit. "
            f"If profits never grew, it would take about {years:.0f} years of profit to add up to the price.")


def _margin_calc(v):
    profit = v["revenue"] - v["costs"]
    margin = profit / v["revenue"] * 100
    word = "profit" if profit >= 0 else "loss"
    return (f"Profit = {money(v['revenue'], 0)} − {money(v['costs'], 0)} = **{money(profit, 0)}** ({word}).\n\n"
            f"Margin = **{margin:.1f}%**, so the stand keeps about {abs(margin):.0f} cents of every dollar of sales"
            f"{'' if profit >= 0 else ' as a LOSS'}.",
            waterfall("Your lemonade stand", ["Sales", "Costs", "Profit"], [v["revenue"], -v["costs"], 0]))


UNIT = ("Reading a company", "The numbers that show how a business is doing.", [

    L("revenue-profit-margins", "Revenue, profit, and margins", 9, [
        ("""### The lemonade stand report card

Let's say your lemonade stand sold **$200** of lemonade this summer. That's your **revenue** (also called **sales**): all the money that came in from customers.

But you spent **$150** on lemons, sugar, cups, and a sign. Those are your **expenses** (costs).

What's left, **$50**, is your **profit**.""",
         waterfall("Lemonade stand summer", ["Revenue", "Lemons & sugar", "Cups", "Sign", "Profit"], [200, -90, -40, -20, 0])),
        """### The formula

**Profit = revenue − expenses**

Profit has a few other names you'll hear: **net income**, **earnings**, or the **bottom line**. They all mean the money left after paying for everything.

If expenses are bigger than revenue, the company has a **loss** instead of a profit.""",
        ("""### Profit margin

A **profit margin** shows how much of each sales dollar turns into profit:

**Margin = profit ÷ revenue**

Your stand: $50 ÷ $200 = **25%**. You keep 25 cents of every dollar a customer pays you.

A higher margin means the business keeps more of what it sells.""",
         pie("Where each $1 of lemonade sales goes", ["Costs (75¢)", "Profit (25¢)"], [75, 25])),
        ("""### Margins are different in every industry

Some businesses naturally have big margins, and some have tiny ones:
- **Software companies** can have high margins. Once the app is built, selling one more copy costs almost nothing.
- **Grocery stores** usually have thin margins. They sell lots of stuff but keep only a little from each sale.

So it's fairer to compare a company's margin with **similar companies**.""",
         bars("Typical margins (rough examples)", ["Grocery store", "Restaurant", "Car maker", "Software"], [3, 6, 8, 25], "%")),
        """### Watching the trend

Investors don't just look at one year. They watch whether things are **growing or shrinking** over time.

- Revenue growing + margins growing = the business is getting stronger.
- Revenue growing but margins **shrinking** = costs might be rising faster than sales. Worth asking why!""",
    ], [
        Q("What is revenue?", ["All the money coming in from customers", "Money left after costs", "The stock price",
          "Money the company owes"], 0, "Revenue is total sales."),
        Q("How do you calculate profit?", ["Revenue − expenses", "Revenue + expenses", "Revenue × expenses", "Expenses − revenue"], 0,
          "Profit is what's left after costs."),
        Q("Which is another name for profit?", ["Net income", "Revenue", "Market cap", "Spread"], 0,
          "Net income, earnings, and bottom line all mean profit."),
        Q("If expenses are bigger than revenue, the company has a...", ["Loss", "Profit", "Dividend", "Split"], 0,
          "Spending more than you earn is a loss."),
        Q("How is profit margin calculated?", ["Profit ÷ revenue", "Revenue ÷ profit", "Profit × revenue", "Expenses ÷ profit"], 0,
          "Margin shows profit per dollar of sales."),
        Q("A stand sells $200 and has $50 profit. What's the margin?", ["25%", "50%", "75%", "4%"], 0, "$50 ÷ $200 = 25%."),
        Q("Why do software companies often have high margins?", ["Selling one more copy costs almost nothing",
          "They don't pay workers", "Software is free", "They have no customers"], 0, "Extra copies are cheap to make."),
        Q("Grocery stores usually have...", ["Thin margins", "Huge margins", "No revenue", "No costs"], 0,
          "They keep only a little from each sale."),
        Q("What's the fairest way to judge a company's margin?", ["Compare it to similar companies",
          "Compare it to any random company", "Ignore it", "Compare it to the weather"], 0, "Industries differ a lot."),
        Q("Revenue is growing but margins are shrinking. What might that mean?", ["Costs are rising faster than sales",
          "The company has no customers", "The stock split", "Nothing at all"], 0, "Less of each sale is becoming profit."),
        Q("What does 'bottom line' mean?", ["Profit", "Revenue", "The last day of trading", "A stock exchange"], 0,
          "Profit is at the bottom of the income statement."),
        Q("A 10% margin means the company keeps...", ["10 cents of every dollar of sales", "$10 per share",
          "10% of its workers", "10 dollars a year"], 0, "Margin is profit per dollar of revenue."),
        G(_gen_profit), G(_gen_margin),
    ], activity=calc("Run your lemonade stand", "Type in your sales and costs to see your profit and margin.",
                     [("revenue", "Sales ($)", 300, 1, 100000, 10), ("costs", "Costs ($)", 210, 0, 100000, 10)], _margin_calc)),

    L("eps", "Earnings per share (EPS)", 9, [
        ("""### Profit for each slice

You learned that a company is like a pizza cut into shares. **Earnings per share (EPS)** asks: *how much profit belongs to each slice?*

**EPS = profit ÷ number of shares**

If a company earns **$50 million** and has **25 million shares**, its EPS is **$2.00**.""",
         flow([("💰", "Total profit", "$50 million"), ("➗", "divided by", ""), ("🍕", "Shares", "25 million"),
               ("🟰", "EPS", "$2.00 per share")])),
        """### Why EPS matters

Total profit can be misleading. A company that earns $1 billion sounds amazing, but if it has 10 billion shares, that's only **$0.10** per share.

EPS lets you see what **your** share of the profit is. It's also the **headline number** when companies report earnings each quarter.""",
        ("""### Watching EPS grow

Investors love to see EPS grow over time. Growing EPS often means the business is earning more for each owner.

EPS can grow two ways:
1. The company earns **more profit**.
2. The company has **fewer shares** (for example, by buying back its own shares, which you'll learn about in Unit 5).""",
         bars("A made-up company's yearly EPS", ["2021", "2022", "2023", "2024", "2025"], [1.10, 1.25, 1.20, 1.45, 1.70], "$")),
        ("""### Two kinds of EPS

You'll often see two versions:
- **GAAP EPS** follows the official accounting rules (GAAP = Generally Accepted Accounting Principles).
- **Adjusted EPS** leaves out things the company says are one-time, like the cost of closing a factory.

Companies often highlight **adjusted** EPS because it usually looks better. It's smart to notice which one a headline uses.""",
         compare("GAAP EPS", ["Official rules", "Includes everything", "Same rules for all companies"],
                 "Adjusted EPS", ["Company's own version", "Leaves out 'one-time' costs", "Usually looks higher"])),
        """### Estimates and surprises

Before a company reports, experts called **analysts** guess what EPS will be. The average guess is called the **consensus estimate**.

When the real EPS comes out, people compare it to that guess. Beating or missing the guess can make the stock jump or drop. You'll learn all about this in the Earnings Season unit!""",
    ], [
        Q("What does EPS stand for?", ["Earnings per share", "Every price spread", "Extra profit sale", "Exchange price system"], 0,
          "EPS = earnings per share."),
        Q("How is EPS calculated?", ["Profit ÷ number of shares", "Price ÷ profit", "Revenue × shares", "Shares ÷ profit"], 0,
          "EPS spreads profit across all shares."),
        Q("A company earns $30 million with 10 million shares. What's its EPS?", ["$3.00", "$0.30", "$30", "$300"], 0,
          "$30M ÷ 10M = $3.00."),
        Q("Why can total profit be misleading?", ["It doesn't show how much belongs to each share", "It's always fake",
          "It includes the stock price", "It never changes"], 0, "A huge profit split across tons of shares can be small per share."),
        Q("Which is a way EPS can grow?", ["The company has fewer shares", "The company has more shares",
          "The stock price falls", "The CEO quits"], 0, "Fewer shares means profit is split among fewer slices."),
        Q("What does GAAP stand for?", ["Generally Accepted Accounting Principles", "Great American Accounting Program",
          "General Asset And Profit", "Growth And Annual Profit"], 0, "GAAP is the official U.S. accounting rulebook."),
        Q("What does adjusted EPS usually leave out?", ["Costs the company calls one-time", "All revenue",
          "Everything", "Dividends"], 0, "Adjusted EPS removes certain items."),
        Q("Which version of EPS usually looks better?", ["Adjusted EPS", "GAAP EPS", "They're always equal", "Neither"], 0,
          "Leaving out costs usually raises the number."),
        Q("What is the 'consensus estimate'?", ["The average of analysts' guesses", "The company's final answer",
          "The stock price", "A government rule"], 0, "Consensus = average expert guess."),
        Q("Who makes EPS estimates before earnings come out?", ["Analysts", "Customers", "The stock exchange", "Teachers"], 0,
          "Analysts study companies and make forecasts."),
        Q("EPS is the headline number in...", ["Earnings reports", "Weather reports", "Sports scores", "Recipes"], 0,
          "Companies report EPS every quarter."),
        Q("A company earned $1 billion with 10 billion shares. What's its EPS?", ["$0.10", "$10", "$1", "$100"], 0,
          "$1B ÷ 10B = $0.10."),
        G(_gen_eps),
    ], activity=calc("EPS calculator", "See how profit and share count change EPS.",
                     [("profit", "Profit ($ millions)", 120, -1000, 100000, 10), ("shares", "Shares (millions)", 40, 1, 50000, 1)],
                     lambda v: f"EPS = ${v['profit']:,} million ÷ {v['shares']:,} million shares = **{money(v['profit'] / v['shares'])} per share**."
                     + ("\n\nA negative EPS means the company lost money." if v["profit"] < 0 else ""))),

    L("pe-ratio", "The P/E ratio: is a stock pricey?", 10, [
        ("""### Price tags need context

Is a $100 stock expensive? It depends! If the company earns $1 per share, maybe. If it earns $20 per share, maybe not.

The **price-to-earnings ratio (P/E)** compares the price to the earnings:

**P/E = share price ÷ EPS**""",
         flow([("💲", "Share price", "$60"), ("➗", "divided by", ""), ("💰", "EPS (per year)", "$3"), ("🟰", "P/E", "20")])),
        """### What P/E means in plain words

A P/E of **20** means investors are paying **$20 for every $1** of yearly profit.

Another way to think about it: if profits stayed exactly the same forever, it would take about 20 years of profit to "pay back" the price.

A lower P/E means you're paying less for each dollar of profit. A higher P/E means you're paying more.""",
        ("""### High P/E vs. low P/E

- **High P/E:** Investors usually expect profits to **grow fast** in the future. They're willing to pay more today for that growth.
- **Low P/E:** The stock might be a bargain... or investors might expect slow growth or problems ahead.

Neither is automatically good or bad. P/E is a **starting point for questions**, not an answer.""",
         compare("High P/E (like 40)", ["Investors expect fast growth", "Paying a lot per $1 of profit", "Big expectations to live up to"],
                 "Low P/E (like 10)", ["Investors expect slow growth", "Paying less per $1 of profit", "Could be a bargain, or could have problems"])),
        ("""### Compare apples to apples

Different industries have very different "normal" P/Es. Fast-growing tech companies often have higher P/Es than steady utility companies (like electric companies).

So comparing a tech company's P/E to a utility's P/E isn't very fair. Compare companies in the **same industry**.""",
         bars("Example P/E ratios by type of company", ["Utility", "Bank", "Big retailer", "Fast-growing tech"], [15, 11, 24, 45], "",
              note="Made-up but realistic examples. Real numbers change all the time.")),
        """### Trailing vs. forward

- **Trailing P/E** uses the **last 12 months** of real earnings.
- **Forward P/E** uses analysts' **guesses** for the next 12 months.

One more thing: if a company **lost money**, its EPS is negative, and the P/E doesn't really make sense. You'll often see "N/A" for those companies.""",
    ], [
        Q("How is P/E calculated?", ["Share price ÷ EPS", "EPS ÷ share price", "Price × earnings", "Revenue ÷ profit"], 0,
          "P/E = price ÷ earnings per share."),
        Q("A P/E of 20 means investors are paying...", ["$20 for every $1 of yearly profit", "$1 for every $20 of profit",
          "20% interest", "$20 per year in dividends"], 0, "P/E is price per dollar of earnings."),
        Q("What does a high P/E usually suggest?", ["Investors expect strong growth", "The company is losing money",
          "The stock pays a big dividend", "The stock is guaranteed to rise"], 0, "People pay more for expected growth."),
        Q("A low P/E could mean...", ["A bargain, or that investors expect problems", "The company is definitely great",
          "The company is definitely bad", "The stock will split"], 0, "Low P/E isn't automatically good or bad."),
        Q("What's the best way to use P/E?", ["Compare companies in the same industry", "Always buy the lowest P/E",
          "Ignore it", "Compare any two random companies"], 0, "Industries have different normal P/Es."),
        Q("Which type of company often has a higher P/E?", ["Fast-growing tech companies", "Electric utilities",
          "Companies losing money", "Closed companies"], 0, "Growth expectations push P/E up."),
        Q("What does 'trailing P/E' use?", ["The last 12 months of real earnings", "Next year's guesses",
          "The IPO price", "Dividends"], 0, "Trailing looks backward."),
        Q("What does 'forward P/E' use?", ["Analysts' guesses for the next 12 months", "Last year's earnings",
          "The company's age", "The spread"], 0, "Forward looks ahead."),
        Q("Why might a company show 'N/A' for P/E?", ["It lost money, so EPS is negative", "It's too big",
          "It pays dividends", "It's a Tuesday"], 0, "P/E doesn't work with negative earnings."),
        Q("Is a high P/E always bad?", ["No, it often reflects growth expectations", "Yes, always", "Yes, it's illegal",
          "Only on Fridays"], 0, "It's a question to dig into, not a verdict."),
        Q("A $90 stock with $3 EPS has a P/E of...", ["30", "3", "93", "270"], 0, "$90 ÷ $3 = 30."),
        Q("If profits never changed, a P/E of 15 means about how many years of profit equal the price?", ["15 years", "1 year",
          "150 years", "5 years"], 0, "P/E is like years of profit to match the price."),
        G(_gen_pe),
    ], activity=calc("P/E calculator", "Try different prices and earnings to see how P/E changes.",
                     [("price", "Share price ($)", 75.0, 1.0, 10000.0, 1.0), ("eps", "EPS per year ($)", 3.0, 0.01, 500.0, 0.25)],
                     _pe_calc)),

    L("income-statement", "The income statement", 10, [
        ("""### The company's report card

Public companies have to share their numbers with everyone. They publish three main **financial statements**. The first one is the **income statement**.

It shows how the company did over a period of time, like **3 months** (a quarter) or **a year**. It answers: *How much did we sell, what did it cost, and what's left?*""",
         icons([("📄 Income statement", "How did we do over time? (sales → profit)"), ("⚖️ Balance sheet", "What do we own and owe right now?"),
                ("💧 Cash flow statement", "Where did the actual cash go?")], "The three big statements")),
        ("""### Like a staircase going down

The income statement reads from top to bottom. You start with sales and keep subtracting costs until you reach profit:

1. **Revenue:** total sales
2. − **Cost of goods sold:** the direct cost of making the products
3. = **Gross profit**
4. − **Operating expenses:** pay for workers, ads, research, rent
5. = **Operating income:** profit from the main business
6. − **Interest and taxes**
7. = **Net income:** the final profit""",
         waterfall("A sneaker company's year (in $ millions)", ["Revenue", "Cost to make shoes", "Workers & ads",
                   "Interest & taxes", "Net income"], [1000, -450, -350, -50, 0])),
        """### Gross profit

**Gross profit = revenue − cost of goods sold**

If a sneaker company sells shoes for $100 and it costs $45 to make each pair, the gross profit is $55 a pair.

Gross profit shows how profitable the **products themselves** are, before paying for things like offices and ads.""",
        ("""### Top line and bottom line

Because revenue is at the top and net income is at the bottom, people call them the **top line** and the **bottom line**.

So if you hear *"The company beat on the top line but missed on the bottom line,"* it means sales were better than expected, but profit was worse.""",
         compare("Top line", ["Revenue (sales)", "First row of the statement", "\"Did people buy our stuff?\""],
                 "Bottom line", ["Net income (profit)", "Last row of the statement", "\"Did we make money?\""])),
        """### Where to find it

U.S. public companies file reports with the **SEC** (the Securities and Exchange Commission, the government agency that watches over the stock market).

- The **10-Q** is the quarterly report.
- The **10-K** is the bigger yearly report.

Both include the income statement. They're free for anyone to read online.""",
    ], [
        Q("What does the income statement show?", ["How a company did over a period of time", "What it owns right now",
          "The CEO's salary only", "Tomorrow's stock price"], 0, "It covers a quarter or a year."),
        Q("What is at the very top of the income statement?", ["Revenue", "Net income", "Taxes", "Cash"], 0,
          "Revenue is the top line."),
        Q("What is at the bottom of the income statement?", ["Net income", "Revenue", "Assets", "Debt"], 0,
          "Net income is the bottom line."),
        Q("How is gross profit calculated?", ["Revenue − cost of goods sold", "Revenue + taxes", "Net income × 2",
          "Assets − debt"], 0, "Gross profit subtracts the direct cost of products."),
        Q("What are operating expenses?", ["Costs like workers, ads, and rent", "The cost of buying stocks",
          "Taxes only", "Dividends"], 0, "They're the costs of running the business."),
        Q("'Beat on the top line' means...", ["Sales were better than expected", "Profit was better than expected",
          "The stock hit a high", "Debt went down"], 0, "The top line is revenue."),
        Q("'Missed on the bottom line' means...", ["Profit was worse than expected", "Sales were worse",
          "The company closed", "The stock split"], 0, "The bottom line is profit."),
        Q("Shoes sell for $100 and cost $45 to make. Gross profit per pair is...", ["$55", "$145", "$45", "$100"], 0,
          "$100 − $45 = $55."),
        Q("What is the 10-K?", ["A company's yearly report to the SEC", "A running race", "A type of stock", "A tax form for kids"], 0,
          "The 10-K is the annual report."),
        Q("What is the 10-Q?", ["A company's quarterly report", "A quiz", "A yearly report", "A stock symbol"], 0,
          "Q for quarterly."),
        Q("What is the SEC?", ["The government agency that watches over the stock market", "A stock exchange",
          "A bank", "A sports league"], 0, "The SEC sets and enforces rules for markets."),
        Q("Operating income is profit from...", ["The company's main business", "Selling buildings", "Interest only",
          "Lottery wins"], 0, "It's profit before interest and taxes."),
        Q("How many main financial statements do companies publish?", ["Three", "One", "Ten", "Zero"], 0,
          "Income statement, balance sheet, and cash flow statement."),
    ], activity=order("Build the staircase", "Put the income statement lines in order from top to bottom.", [
        "Revenue", "Cost of goods sold", "Gross profit", "Operating expenses", "Operating income", "Net income"])),

    L("balance-sheet", "The balance sheet", 10, [
        ("""### A snapshot, not a movie

The income statement is like a **movie** of the whole year. The **balance sheet** is like a **photo**: it shows what a company **owns** and **owes** at one moment in time.

It always balances, which is how it got its name:

**Assets = liabilities + shareholders' equity**""",
         flow([("🏭", "Assets", "what it owns"), ("🟰", "equals", ""), ("📜", "Liabilities", "what it owes"),
               ("➕", "plus", ""), ("🙋", "Equity", "what's left for owners")])),
        ("""### Think about a house

Say your family buys a **$300,000** house with a **$200,000** loan.
- The house is an **asset** worth $300,000.
- The loan is a **liability** of $200,000.
- The part your family truly owns is **equity**: $300,000 − $200,000 = **$100,000**.

Companies work exactly the same way, just with factories, cash, and products instead of a house.""",
         pie("The house", ["Loan (liability)", "Your family's equity"], [200000, 100000])),
        ("""### What's in each part?

- **Assets:** cash, money customers still owe (**accounts receivable**), products waiting to be sold (**inventory**), buildings, and equipment.
- **Liabilities:** loans, bonds, and bills the company hasn't paid yet.
- **Shareholders' equity:** what would be left for the owners if the company sold everything and paid off all its debts.""",
         table("A simple balance sheet ($ millions)", ["Assets", "$M", "Liabilities & equity", "$M "],
               [["Cash", "50", "Loans", "120"], ["Inventory", "80", "Unpaid bills", "40"],
                ["Buildings & equipment", "170", "Shareholders' equity", "140"], ["Total", "300", "Total", "300"]])),
        """### Cash vs. debt

One of the first things investors check: **how much cash does it have, and how much debt?**

A company with lots of cash and little debt has a cushion for hard times. A company with tons of debt must keep making payments **even when business is bad**, and higher interest rates make that debt more expensive.""",
        ("""### Debt-to-equity

The **debt-to-equity ratio** shows how much a company relies on borrowing:

**Debt-to-equity = total debt ÷ shareholders' equity**

A ratio of **0.5** means $0.50 of debt for every $1 of equity. A ratio of **3** means $3 of debt for every $1. Higher means more borrowing, which can mean more risk. (What's "normal" depends on the industry.)""",
         bars("Debt-to-equity examples", ["Company A", "Company B", "Company C"], [0.3, 1.0, 3.0], "",
              colors=["#316879", "#F2B880", "#F47A60"], note="More debt per dollar of equity can mean more risk.")),
    ], [
        Q("What does the balance sheet show?", ["What a company owns and owes at one moment", "Profit over a year",
          "Daily stock prices", "Future sales"], 0, "It's a snapshot."),
        Q("What's the balance sheet equation?", ["Assets = liabilities + equity", "Revenue − costs = profit",
          "Price ÷ EPS = P/E", "Cash × shares = value"], 0, "It always balances."),
        Q("Which is an asset?", ["Cash", "A loan the company owes", "Unpaid bills", "Interest owed"], 0, "Cash is something the company owns."),
        Q("Which is a liability?", ["A bank loan", "Inventory", "Buildings", "Cash"], 0, "Loans are money owed."),
        Q("A house is worth $300,000 with a $200,000 loan. What's the equity?", ["$100,000", "$500,000", "$200,000", "$300,000"], 0,
          "$300,000 − $200,000 = $100,000."),
        Q("What is inventory?", ["Products waiting to be sold", "Money owed to banks", "The CEO's office", "A type of dividend"], 0,
          "Inventory is goods on the shelf."),
        Q("What are accounts receivable?", ["Money customers still owe the company", "Money the company owes",
          "Stock prices", "Taxes"], 0, "It's money coming in later."),
        Q("Why is lots of debt risky?", ["Payments are due even when business is bad", "Debt makes sales go up",
          "Debt is free", "It isn't ever risky"], 0, "Debt must be paid no matter what."),
        Q("How is debt-to-equity calculated?", ["Total debt ÷ shareholders' equity", "Equity ÷ cash",
          "Revenue ÷ debt", "Assets × debt"], 0, "It compares borrowing to owners' money."),
        Q("A higher debt-to-equity ratio means...", ["More reliance on borrowing", "Less debt", "More cash", "A bigger dividend"], 0,
          "Higher ratio = more debt per dollar of equity."),
        Q("The income statement is like a movie. The balance sheet is like a...", ["Photo", "Song", "Book series", "Video game"], 0,
          "One moment in time."),
        Q("What is shareholders' equity?", ["What's left for owners after paying all debts", "The stock price",
          "Total sales", "The company's cash only"], 0, "Equity = assets − liabilities."),
        G(_gen_equity),
    ], activity=sort("Own it or owe it?", "Is each item an asset (owned) or a liability (owed)?", ["Asset", "Liability"], [
        ("Cash in the bank", "Asset"), ("A loan from a bank", "Liability"), ("A warehouse full of products", "Asset"),
        ("Bills the company hasn't paid yet", "Liability"), ("Factory machines", "Asset"), ("Bonds the company sold to borrow money", "Liability"),
    ])),

    L("cash-flow", "The cash flow statement", 10, [
        ("""### Profit isn't the same as cash

Here's a twist: a company can show a **profit** and still run **out of cash**!

Why? Accounting counts a sale when it happens, even if the customer pays later. So the profit is on paper, but the cash hasn't arrived.

The **cash flow statement** tracks the **real cash** moving in and out, like checking your actual wallet.""",
         compare("Profit (on paper)", ["Counts sales when they happen", "Even if not paid yet", "Spreads big purchases over years"],
                 "Cash flow (real money)", ["Counts cash when it moves", "Money actually in or out", "Shows big purchases right away"])),
        ("""### Three buckets of cash

1. **Operating:** cash from running the business: selling stuff, paying workers and suppliers.
2. **Investing:** cash spent on (or received from) long-term things like factories, equipment, or buying other companies.
3. **Financing:** cash from borrowing or repaying loans, selling new shares, buying back shares, or paying dividends.""",
         icons([("🏪 Operating", "selling products, paying workers"), ("🏗️ Investing", "building factories, buying equipment"),
                ("🏦 Financing", "loans, dividends, buybacks, new shares")])),
        ("""### Free cash flow

One of the most watched numbers is **free cash flow (FCF)**:

**Free cash flow = operating cash flow − capital expenditures**

**Capital expenditures** (or **capex**) means money spent on long-term things like buildings and machines.

FCF is the cash left over after keeping the business running and growing. Companies can use it for dividends, buybacks, paying off debt, or buying other companies.""",
         waterfall("Free cash flow ($ millions)", ["Operating cash", "Capex", "Free cash flow"], [150, -40, 0])),
        """### A lemonade example

You sell $100 of lemonade, but $30 of that is "pay me next week" from your neighbor. You also buy a $40 cooler that should last 4 summers.

- **On paper:** you count all $100 of sales, and only $10 of the cooler this year.
- **In your wallet:** only $70 came in, and $40 went out for the cooler.

Both views are useful. Cash flow just shows the wallet.""",
        """### Why investors care

- Steady, positive free cash flow means a business can **pay for itself**.
- Negative free cash flow year after year means the company may need to **borrow money or sell more shares** to keep going.

Young, fast-growing companies often have negative cash flow on purpose while they build. That's not automatically bad, but it adds risk.""",
    ], [
        Q("Can a company show a profit but run low on cash?", ["Yes, if customers haven't paid yet", "No, never",
          "Only on weekends", "Only banks can"], 0, "Paper profit and real cash can differ."),
        Q("What does the cash flow statement track?", ["Real cash moving in and out", "Only the stock price",
          "Only revenue", "The number of workers"], 0, "It shows the actual wallet."),
        Q("Paying dividends shows up in which section?", ["Financing", "Operating", "Investing", "None"], 0,
          "Dividends, buybacks, loans, and new shares are financing."),
        Q("Building a new factory shows up in which section?", ["Investing", "Operating", "Financing", "None"], 0,
          "Long-term purchases are investing activities."),
        Q("Cash from selling products shows up in which section?", ["Operating", "Investing", "Financing", "None"], 0,
          "Running the business is operating."),
        Q("How is free cash flow calculated?", ["Operating cash flow − capital expenditures", "Revenue − profit",
          "Net income + dividends", "Assets − liabilities"], 0, "FCF = operating cash − capex."),
        Q("What are capital expenditures (capex)?", ["Money spent on long-term things like buildings and machines",
          "Money spent on snacks", "Dividends", "Taxes"], 0, "Capex buys long-lasting assets."),
        Q("What can a company do with free cash flow?", ["Pay dividends or buy back shares", "Nothing", "Only pay taxes",
          "Only hire CEOs"], 0, "FCF funds dividends, buybacks, debt payoff, and more."),
        Q("Negative free cash flow year after year may mean the company needs to...", ["Borrow money or sell more shares",
          "Pay bigger dividends", "Split its stock", "Nothing"], 0, "It's spending more cash than it brings in."),
        Q("Borrowing money from a bank shows up in which section?", ["Financing", "Operating", "Investing", "None"], 0,
          "Loans are financing."),
        Q("Is negative cash flow always bad?", ["No, young companies may spend heavily to grow", "Yes, always",
          "It's illegal", "Only for banks"], 0, "It can be a choice while building, though it adds risk."),
        Q("Buying back the company's own shares shows up in...", ["Financing", "Operating", "Investing", "Revenue"], 0,
          "Buybacks are financing activities."),
        G(_gen_fcf),
    ], activity=sort("Which bucket?", "Sort each cash move into the right section of the cash flow statement.",
                     ["Operating", "Investing", "Financing"], [
        ("Customers paying for products", "Operating"), ("Paying workers", "Operating"), ("Building a new factory", "Investing"),
        ("Buying another company", "Investing"), ("Paying a dividend", "Financing"), ("Taking out a bank loan", "Financing"),
    ])),

    L("guidance", "Company guidance", 9, [
        ("""### The company's own forecast

**Guidance** is when a company tells investors what it **expects** to happen, like how much revenue or EPS it thinks it will have next quarter or next year.

Many companies share guidance when they report earnings. It's like a student telling the teacher, "I think I'll get a B+ on the next test." """,
         flow([("📊", "Last quarter's results", "what happened"), ("🔮", "Guidance", "what the company expects next"),
               ("👀", "Investors compare", "to what they hoped for")])),
        ("""### Why guidance can matter more than results

Stock prices are about the **future**. Investors care more about what's coming than what already happened.

So a company can have a great quarter, but if it says *"next quarter will be weaker,"* the stock might **fall**. And a so-so quarter with exciting guidance might make the stock **rise**.""",
         compare("Great quarter, weak guidance", ["Past: strong", "Future: worse", "Stock might fall 📉"],
                 "OK quarter, strong guidance", ["Past: meh", "Future: better", "Stock might rise 📈"])),
        ("""### Raise, cut, or reaffirm

- **Raised guidance:** "We'll do **better** than we said before."
- **Lowered (cut) guidance:** "We'll do **worse** than we said before."
- **Reaffirmed guidance:** "No change from what we said."

Guidance is usually given as a range, like *"revenue between $1.0 and $1.1 billion."*""",
         bars("Guidance changes (made-up)", ["Old guidance", "Raised", "Cut"], [100, 110, 90], "",
              colors=["#CED7D8", "#316879", "#F47A60"], note="Revenue expected, in $ millions.")),
        """### Playing it safe

Some companies give **conservative** guidance on purpose, setting a target they're confident they can beat. That way, they can "beat" later.

Other companies don't give guidance at all.

Guidance is just a forecast. Companies can be wrong, and things like the economy can change their plans.""",
        """### Profit warnings

Sometimes a company announces **lower** guidance **in between** its normal earnings reports. This is called a **profit warning** or a **pre-announcement**.

Because it's a surprise, it can move the stock a lot. It's one of the catalysts you'll learn about in Unit 5.""",
    ], [
        Q("What is company guidance?", ["The company's own forecast of future results", "Advice on what stocks to buy",
          "A government rule", "An analyst's rating"], 0, "Guidance is management's forecast."),
        Q("Why can a stock fall after a great quarter?", ["Weak guidance can outweigh good past results",
          "Great quarters always cause drops", "It's random", "It can't"], 0, "Prices look ahead."),
        Q("'Raised guidance' means the company expects to do...", ["Better than it said before", "Worse than before",
          "Exactly the same", "Nothing"], 0, "Raised = better outlook."),
        Q("'Reaffirmed guidance' means...", ["No change from the previous forecast", "A big increase", "A big cut",
          "The company is closing"], 0, "Reaffirm = keep the same."),
        Q("What is a profit warning?", ["A company lowering its outlook between earnings reports", "A dividend increase",
          "A stock split", "A free share"], 0, "It's a surprise cut to expectations."),
        Q("Why do some companies give conservative guidance?", ["So they're more likely to beat it later",
          "Because it's the law", "To confuse people", "They never do"], 0, "Low targets are easier to beat."),
        Q("Guidance is usually given as...", ["A range of numbers", "A single guaranteed number", "A color", "A stock symbol"], 0,
          "For example, $1.0 to $1.1 billion."),
        Q("Do all companies give guidance?", ["No, some don't give any", "Yes, it's required by law", "Only banks do",
          "Only small companies do"], 0, "Guidance is optional."),
        Q("Stock prices mostly reflect...", ["Expectations about the future", "Only last year's results", "The CEO's age",
          "The weather"], 0, "Investors price in what they expect next."),
        Q("Is guidance a guarantee?", ["No, it's just a forecast", "Yes, always", "Yes, if it's in writing", "Only if raised"], 0,
          "Companies can be wrong."),
        Q("An OK quarter with exciting guidance might make the stock...", ["Rise", "Disappear", "Stop trading", "Split"], 0,
          "A better future can matter more than a so-so past."),
        Q("'Cut guidance' means the company expects...", ["Worse results than it said before", "Better results",
          "No change", "A stock split"], 0, "Cut = lower outlook."),
    ], activity=scenario("Read the reaction", "Think about what investors focus on.",
                         "A company reports record sales this quarter, but says next quarter's sales will be much lower than expected. What's a likely reaction?",
                         [("The stock falls", "Likely! Investors look ahead. Weak guidance often outweighs a great past quarter.", True),
                          ("The stock rises a lot", "Possible, but less likely. The record quarter is already in the past, and the outlook got worse.", False),
                          ("Nothing ever happens after earnings", "Stocks often move a lot after earnings, especially when guidance changes.", False)])),

    L("valuation-multiples", "Other ways to value a company", 10, [
        ("""### More than one measuring tape

P/E is just one way to judge whether a stock looks pricey. Investors use several **valuation multiples**. Each one compares the price to a different part of the business.

Using a few together is smart, because each one has blind spots.""",
         icons([("P/E", "price vs. profit"), ("P/S", "price vs. sales"), ("P/B", "price vs. what the company owns"),
                ("PEG", "P/E vs. growth"), ("EV/EBITDA", "whole-company price vs. operating profit")], "Common valuation measures")),
        """### Price-to-sales (P/S)

**P/S = market cap ÷ yearly revenue**

This is handy for **young companies that don't make a profit yet**, since P/E doesn't work without profit.

If a company is worth $10 billion and sells $2 billion a year, its P/S is **5**.""",
        ("""### Price-to-book (P/B)

**P/B = share price ÷ book value per share**

**Book value** is basically shareholders' equity: what would be left for owners if the company sold everything and paid its debts.

P/B is often used for **banks**, because most of what banks own is money and loans, which are easy to count. A P/B under 1 means the stock costs less than the company's book value.""",
         compare("P/S", ["Price vs. sales", "Works even without profit", "Good for young companies"],
                 "P/B", ["Price vs. book value", "Uses the balance sheet", "Often used for banks"])),
        ("""### The PEG ratio

A high P/E might be fine if the company is growing super fast. The **PEG ratio** tries to account for growth:

**PEG = P/E ÷ expected yearly earnings growth (%)**

- P/E of 30 with 30% growth → PEG of **1**
- P/E of 30 with 10% growth → PEG of **3**

Lower PEG means you're paying less for each bit of growth. But growth forecasts are just guesses!""",
         bars("Same P/E (30), different growth", ["Grows 30%/yr", "Grows 15%/yr", "Grows 10%/yr"], [1, 2, 3], "",
              colors=["#316879", "#F2B880", "#F47A60"], note="PEG ratio: lower means less paid per unit of growth.")),
        """### EV/EBITDA (for the curious)

Professionals often use **EV/EBITDA**:
- **Enterprise value (EV)** = market cap + debt − cash. It's roughly what it would cost to buy the **whole** company, including its debts.
- **EBITDA** = earnings before interest, taxes, depreciation, and amortization. It's a rough measure of profit from the main business.

Because EV includes debt, it helps compare companies that borrow very different amounts.""",
    ], [
        Q("Why use more than one valuation measure?", ["Each one has blind spots", "One is always wrong", "It's required by law",
          "They're all the same"], 0, "Different measures catch different things."),
        Q("How is price-to-sales calculated?", ["Market cap ÷ yearly revenue", "Price ÷ EPS", "Revenue ÷ profit",
          "Debt ÷ equity"], 0, "P/S compares value to sales."),
        Q("Which measure works for a young company with sales but no profit?", ["Price-to-sales", "P/E", "Dividend yield", "EPS"], 0,
          "P/E needs profit; P/S doesn't."),
        Q("What is book value?", ["Roughly shareholders' equity", "The price of a book", "Total sales", "The stock price"], 0,
          "Book value is what owners would have left after paying debts."),
        Q("Price-to-book is often used for...", ["Banks", "Video game makers", "Restaurants only", "Startups only"], 0,
          "Banks' assets are mostly easy-to-count money and loans."),
        Q("How is the PEG ratio calculated?", ["P/E ÷ expected earnings growth", "Price × growth", "EPS ÷ P/E", "Sales ÷ growth"], 0,
          "PEG adjusts P/E for growth."),
        Q("P/E of 20 with 20% expected growth gives a PEG of...", ["1", "20", "40", "0.5"], 0, "20 ÷ 20 = 1."),
        Q("A lower PEG generally means...", ["You pay less for each unit of growth", "The company is shrinking",
          "The stock pays more dividends", "Nothing"], 0, "Lower PEG = cheaper growth, if forecasts hold."),
        Q("What is enterprise value (EV)?", ["Market cap + debt − cash", "Revenue − costs", "Price × EPS", "Cash only"], 0,
          "EV is roughly the cost to buy the whole company."),
        Q("Why does EV include debt?", ["Buying a whole company means taking on its debt", "Debt is revenue",
          "To make companies look cheap", "It doesn't"], 0, "A buyer would inherit the debt."),
        Q("A P/B under 1 means...", ["The stock costs less than the company's book value", "The company has no debt",
          "The stock pays no dividend", "It's guaranteed to rise"], 0, "Price is below book value per share."),
        Q("What's a weakness of the PEG ratio?", ["It depends on growth guesses that might be wrong", "It's impossible to calculate",
          "It only works for banks", "It has no weaknesses"], 0, "Growth forecasts are uncertain."),
        G(_gen_ps),
    ], activity=sort("Which measure fits?", "Pick the most useful measure for each situation.",
                     ["Price-to-sales", "Price-to-book", "PEG ratio"], [
        ("A young app company with growing sales but no profit yet", "Price-to-sales"),
        ("A bank whose assets are mostly loans and cash", "Price-to-book"),
        ("A profitable company with a high P/E that's growing very fast", "PEG ratio"),
        ("A startup that just started selling its product", "Price-to-sales"),
    ])),
])
