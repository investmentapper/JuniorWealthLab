"""Unit 2: Stock basics."""

from lesson_types import (G, L, Q, bars, calc, compare, flow, icons, line, money, num_q, order, pie, scale,
                          scenario, sort, table)


def _gen_ownership(rng):
    total = rng.choice([1000, 10000, 100000, 1000000])
    own = total // rng.choice([10, 20, 50, 100, 1000])
    share = own / total * 100
    return num_q(f"A company has {total:,} shares. You own {own:,}. What percent of the company do you own?",
                 share, [share * 10, share / 10, 100 - share],
                 f"{own:,} ÷ {total:,} = {share:g}%.", fmt=lambda x: f"{x:g}%")


def _gen_spread(rng):
    bid = rng.choice([10, 25, 48, 99, 150]) + rng.choice([0.00, 0.25, 0.50])
    gap = rng.choice([0.01, 0.02, 0.05, 0.10, 0.25])
    ask = bid + gap
    return num_q(f"The bid is {money(bid)} and the ask is {money(ask)}. What's the spread?",
                 gap, [bid + ask, gap * 10, (bid + ask) / 2], f"Spread = ask − bid = {money(gap)}.", fmt=money)


def _gen_mcap(rng):
    price = rng.choice([10, 20, 50, 100, 250])
    shares = rng.choice([1, 2, 5, 10, 50])  # millions
    cap = price * shares
    return num_q(f"A stock costs {money(price, 0)} and the company has {shares} million shares. What's its market cap?",
                 cap, [cap * 10, price + shares, cap / 10],
                 f"{money(price, 0)} × {shares} million = ${cap:,} million.", fmt=lambda x: f"${x:,g} million")


def _gen_split(rng):
    n = rng.choice([2, 3, 4, 5, 10])
    shares = rng.choice([1, 2, 5, 10])
    price = rng.choice([100, 200, 300, 600, 1000])
    return num_q(f"You own {shares} share(s) at {money(price, 0)}. The company does a {n}-for-1 split. What do you have now?",
                 (shares * n, price / n), [(shares, price / n), (shares * n, price), (shares * n, price * n)],
                 f"You get {n}× the shares at 1/{n} of the price: {shares * n} shares at {money(price / n)}. Same total value.",
                 fmt=lambda t: f"{t[0]} shares at {money(t[1])}")


def _gen_yield(rng):
    price = rng.choice([20, 25, 40, 50, 80, 100, 200])
    y = rng.choice([1, 2, 3, 4, 5])
    div = price * y / 100
    return num_q(f"A {money(price, 0)} stock pays {money(div)} per share in dividends each year. What's its dividend yield?",
                 y, [y * 10, y / 2, y + 5], f"{money(div)} ÷ {money(price, 0)} = {y}%.", fmt=lambda x: f"{x:g}%")


def _gen_div_income(rng):
    shares = rng.choice([10, 20, 50, 100, 200])
    q = rng.choice([0.10, 0.25, 0.50, 1.00])
    return num_q(f"You own {shares} shares. The company pays {money(q)} per share every quarter (4 times a year). "
                 f"How much do you get in a whole year?",
                 shares * q * 4, [shares * q, shares * q * 12, shares * 4],
                 f"{shares} × {money(q)} × 4 = {money(shares * q * 4)}.", fmt=money)


def _mcap_calc(v):
    cap = v["price"] * v["shares"] * 1_000_000
    size = "large-cap (over $10 billion)" if cap >= 10e9 else "mid-cap ($2 to $10 billion)" if cap >= 2e9 else "small-cap (under $2 billion)"
    return f"Market cap = {money(v['price'])} × {v['shares']:,} million shares = **{money(cap, 0)}**. That's a **{size}** company."


def _div_calc(v):
    yearly = v["shares"] * v["dividend"] * 4
    yld = v["dividend"] * 4 / v["price"] * 100
    return (f"You'd get **{money(v['shares'] * v['dividend'])} every quarter**, or **{money(yearly)} a year**. "
            f"The dividend yield is **{yld:.2f}%**.\n\n(Remember: companies can change or stop dividends.)")


UNIT = ("Stock basics", "What stocks are and how buying and selling works.", [

    L("what-is-a-stock", "What is a stock?", 9, [
        ("""### Owning a slice

A **stock** (also called a **share**) is a tiny piece of ownership in a company.

Think of a company like a giant pizza cut into millions of slices. Each slice is one share. If you own a slice, you own a small part of the whole company.

People who own shares are called **shareholders**.""",
         pie("A company split into shares", ["Your shares", "Other shareholders"], [1, 99],
             note="If you own 1% of the shares, you own 1% of the company.")),
        """### Why do companies sell shares?

Companies need money to grow: to build stores, hire workers, or invent new products.

One way to get money is to **sell pieces of the company** to investors. The very first time a company sells shares to the public is called an **IPO**, which stands for **initial public offering**. That's when a company "goes public."

After the IPO, the company has the money, and the shares start trading between investors.""",
        ("""### Buying from other people

Here's something surprising: when you buy a stock today, you usually aren't buying it from the company. You're buying it from **another investor** who wants to sell.

It's like buying a used video game from a friend instead of from the store. The game's maker doesn't get the money; your friend does.""",
         flow([("🏢", "IPO", "company sells shares, gets money"), ("👩", "Investor A", "buys shares"),
               ("🔁", "Stock market", "A sells to B"), ("🧑", "Investor B", "now owns them")], "How shares move")),
        ("""### What do shareholders get?

Owning shares can pay off in a few ways:
- **Price going up:** if the company grows, people may pay more for its shares.
- **Dividends:** some companies share profits by paying cash to shareholders.
- **A vote:** shareholders can vote on big decisions, like who sits on the company's board.""",
         icons([("📈 Price gains", "the share becomes worth more"), ("💵 Dividends", "cash payments from profits"),
                ("🗳️ Voting", "a say in big decisions")], "What shareholders can get")),
        """### The risk side

Owning part of a company means sharing the bad times too.

If the company struggles, its stock price can fall. If a company goes **bankrupt** (runs out of money and can't pay its bills), the people it owes money to get paid first. Shareholders are **last in line**, and often get nothing.

That's why owning a single company's stock can be risky.""",
    ], [
        Q("What is a share of stock?", ["A loan to a company", "A tiny piece of ownership in a company",
          "A job at the company", "A coupon"], 1, "A share is a slice of ownership."),
        Q("People who own shares are called...", ["Shareholders", "Bankers", "Customers", "Employees"], 0,
          "Shareholders own part of the company."),
        Q("What does IPO stand for?", ["Initial public offering", "Internet price option", "Investor profit order",
          "International pizza order"], 0, "An IPO is when a company first sells shares to the public."),
        Q("Why do companies sell shares?", ["To raise money to grow", "Because they have to every year",
          "To lower their prices", "To pay taxes"], 0, "Selling shares brings in money to build the business."),
        Q("When you buy a stock today, who are you usually buying it from?", ["The company", "Another investor",
          "The government", "Your school"], 1, "After the IPO, shares trade between investors."),
        Q("Which is a way shareholders can benefit?", ["Dividends", "Free products forever", "A salary",
          "A guaranteed profit"], 0, "Some companies pay dividends to shareholders."),
        Q("What can shareholders vote on?", ["Big company decisions, like the board", "The price of the stock",
          "What the CEO eats", "Nothing"], 0, "Shareholders vote on major decisions."),
        Q("If a company goes bankrupt, shareholders are usually...", ["Paid first", "Paid last, often getting nothing",
          "Paid double", "Given a new company"], 1, "Lenders get paid before shareholders."),
        Q("What does 'going public' mean?", ["A company's first sale of shares to the public",
          "A company moving outdoors", "A company closing", "A company giving away products"], 0,
          "Going public happens at the IPO."),
        Q("A company is like a pizza. One share is...", ["The whole pizza", "One slice", "The box", "The oven"], 1,
          "Each share is one slice of the company."),
        Q("Why can owning one company's stock be risky?", ["If that company struggles, your whole investment suffers",
          "Stocks never change price", "It's illegal", "Companies never pay dividends"], 0,
          "All your money depends on one business."),
        Q("Owning shares means you own part of...", ["The company", "The stock exchange", "The bank", "The government"], 0,
          "Shares are ownership in the company itself."),
        G(_gen_ownership),
    ], activity=order("A stock's journey", "Put these events in the order they happen.", [
        "A company is started by its founders", "The company grows and needs money to expand",
        "The company holds an IPO and sells shares to the public", "Investors buy and sell the shares on the stock market"])),

    L("stock-exchanges", "How the stock market works", 9, [
        ("""### A giant marketplace

A **stock exchange** is a marketplace where people buy and sell shares. Think of it like a huge online store, except instead of shoes or games, people trade pieces of companies.

The two biggest U.S. exchanges are the **New York Stock Exchange (NYSE)** and the **Nasdaq**. Today almost all trading happens on computers, super fast.""",
         flow([("🙋", "You", "tap Buy in an app"), ("📲", "Broker", "sends your order"),
               ("🏛️", "Exchange", "matches buyers and sellers"), ("✅", "Done!", "you own the shares")], "Buying a share")),
        ("""### Ticker symbols

Every company on an exchange has a short nickname called a **ticker symbol**. It's how you find and trade a stock.

The symbols are usually a few letters. They're just short codes, kind of like usernames for companies.""",
         table("Some real ticker symbols", ["Company", "Ticker"],
               [["Apple", "AAPL"], ["Microsoft", "MSFT"], ["Coca-Cola", "KO"], ["Nike", "NKE"], ["Walmart", "WMT"]])),
        """### Brokers: your doorway in

You can't walk into an exchange and buy a stock yourself. You need a **broker**: a company that sends your orders to the market.

Many brokers are phone apps. Your shares are kept in a **brokerage account**, which is like a bank account for investments.

In the U.S., you generally need to be 18 to open your own brokerage account. Younger people can invest through a **custodial account** that a parent or guardian controls.""",
        """### When is the market open?

The main U.S. stock market is open **9:30 AM to 4:00 PM Eastern Time**, Monday to Friday. It's closed on weekends and some holidays, like Thanksgiving and Christmas.

Some brokers allow trading a bit before and after those hours (called **extended hours**), but fewer people trade then.""",
        ("""### What makes prices move?

Stock prices change all day because of **supply and demand**.

- If **more people want to buy** than sell at the current price, buyers have to offer more. The price **goes up**.
- If **more people want to sell**, sellers have to accept less. The price **goes down**.

It's like trading cards: when everyone wants the rare card, its price shoots up.""",
         compare("More buyers than sellers", ["Buyers compete", "They offer higher prices", "📈 Price goes up"],
                 "More sellers than buyers", ["Sellers compete", "They accept lower prices", "📉 Price goes down"])),
    ], [
        Q("What is a stock exchange?", ["A marketplace where shares are bought and sold", "A bank account",
          "A type of stock", "A store that sells money"], 0, "Exchanges match buyers and sellers."),
        Q("Which is one of the biggest U.S. stock exchanges?", ["The Nasdaq", "The FDIC", "The IRS", "The NFL"], 0,
          "The NYSE and Nasdaq are the two biggest."),
        Q("What is a ticker symbol?", ["A short code that identifies a stock", "The stock's price",
          "A kind of clock", "The CEO's name"], 0, "Tickers like AAPL identify companies."),
        Q("What does a broker do?", ["Sends your buy and sell orders to the market", "Runs the company",
          "Sets the stock price", "Prints money"], 0, "Brokers connect investors to the exchange."),
        Q("Where are your shares kept?", ["In a brokerage account", "Under your pillow", "At the company's office",
          "At the post office"], 0, "A brokerage account holds your investments."),
        Q("What are the main U.S. market hours?", ["9:30 AM to 4:00 PM Eastern, weekdays", "24 hours a day, every day",
          "Noon to midnight", "Only on weekends"], 0, "Regular trading is 9:30 to 4:00 Eastern on weekdays."),
        Q("Is the stock market open on Saturdays?", ["No, not for regular trading", "Yes, all day",
          "Only in the morning", "Only for kids"], 0, "The main market is closed on weekends."),
        Q("What makes a stock's price go up?", ["More people wanting to buy than sell", "The exchange decides",
          "The time of day", "Rain"], 0, "Extra demand pushes prices up."),
        Q("What makes a stock's price go down?", ["More people wanting to sell than buy", "Holidays",
          "The CEO's mood", "Nothing ever"], 0, "Extra selling pushes prices down."),
        Q("How can someone under 18 usually invest in the U.S.?", ["Through a custodial account run by a parent or guardian",
          "They can't ever", "By calling the exchange", "Only with cash in the mail"], 0,
          "Custodial accounts are controlled by an adult for a minor."),
        Q("What is 'extended hours' trading?", ["Trading a bit before or after regular hours", "Trading on holidays only",
          "Trading for 24 hours straight", "A longer lunch break"], 0, "Some brokers allow trading outside normal hours."),
        Q("Today, most stock trading happens...", ["On computers", "By mail", "By phone calls only", "In person with shouting"], 0,
          "Electronic trading matches orders in fractions of a second."),
        Q("What is the ticker symbol for Apple?", ["AAPL", "APPL", "APL", "APPLE"], 0, "Apple's ticker is AAPL."),
    ], activity=scenario("Supply and demand", "Think about how buyers and sellers react.",
                         "A company announces a hugely popular new product. Lots of people suddenly want its stock, but few owners want to sell. What usually happens to the price?",
                         [("It goes up", "Right! With many buyers and few sellers, buyers must offer higher prices to get shares.", True),
                          ("It goes down", "Not quite. Falling prices happen when there are more sellers than buyers.", False),
                          ("It can't change", "Prices change all the time based on supply and demand.", False)])),

    L("bid-ask-spread", "Bid, ask, and spread", 8, [
        ("""### Two prices at once

At any moment, a stock has **two** prices:

- The **bid**: the highest price someone is willing to **pay** right now.
- The **ask**: the lowest price someone is willing to **sell** for right now.

The ask is always a bit higher than the bid. Buyers want to pay less, and sellers want to get more!""",
         scale("Prices for one stock right now", "Buyers", "Sellers",
               [("Bid $49.98", 40), ("Spread", 50), ("Ask $50.02", 60)])),
        """### A yard sale example

Imagine you're at a yard sale. A seller wants **$12** for a skateboard. You'd only pay **$10**.

- Your $10 offer is the **bid**.
- The seller's $12 price is the **ask**.

To make a deal right now, someone has to give in. If you really want it, you pay $12 (the ask). If the seller really wants to sell, they take $10 (the bid).""",
        ("""### The spread

The gap between the bid and the ask is called the **spread**.

**Spread = ask − bid**

If the bid is $49.98 and the ask is $50.02, the spread is **$0.04**.

The spread is a small hidden cost. If you bought at the ask and sold right away at the bid, you'd lose the spread.""",
         bars("Bid vs. ask", ["Bid (buyers pay)", "Ask (sellers want)"], [49.98, 50.02], "$",
              colors=["#316879", "#F47A60"], note="The tiny gap between the bars is the spread.")),
        ("""### Busy stocks vs. quiet stocks

Spreads depend on how much a stock is traded:
- **Busy, popular stocks** (lots of buyers and sellers) usually have tiny spreads, often just a penny.
- **Quiet, rarely traded stocks** can have big spreads, which makes trading them more costly.""",
         compare("Busy stock", ["Millions of shares traded a day", "Spread about $0.01", "Cheap to trade"],
                 "Quiet stock", ["Few shares traded a day", "Spread could be $0.50+", "Costly to trade"])),
        """### What's the "price" in my app?

When an app shows a stock "price," it usually means the **last price**: the price of the most recent trade.

If you buy right now, you'll usually pay close to the **ask**. If you sell right now, you'll usually get close to the **bid**.""",
    ], [
        Q("What is the 'bid'?", ["The highest price a buyer will pay right now", "The lowest price a seller will accept",
          "Yesterday's price", "The company's profit"], 0, "The bid is the best offer from buyers."),
        Q("What is the 'ask'?", ["The lowest price a seller will accept right now", "The highest price a buyer will pay",
          "The stock's dividend", "A question to your broker"], 0, "The ask is the best price from sellers."),
        Q("How do you calculate the spread?", ["Ask − bid", "Bid + ask", "Bid × ask", "Ask ÷ bid"], 0,
          "The spread is the gap between the two."),
        Q("Which is usually higher?", ["The ask", "The bid", "They're always equal", "Neither ever"], 0,
          "Sellers ask for more than buyers bid."),
        Q("At a yard sale, you offer $10 for a skateboard. Your offer is like the...", ["Bid", "Ask", "Spread", "Dividend"], 0,
          "A buyer's offer is the bid."),
        Q("Which stocks usually have the smallest spreads?", ["Busy, heavily traded stocks", "Rarely traded stocks",
          "Brand-new tiny companies", "All are the same"], 0, "Lots of trading means tight spreads."),
        Q("Why is the spread a hidden cost?", ["Buying at the ask and selling at the bid loses the gap",
          "Brokers charge it as a monthly fee", "It's a tax", "It isn't a cost"], 0,
          "You lose the spread if you buy and sell right away."),
        Q("What does 'last price' usually mean in an app?", ["The price of the most recent trade", "The lowest price ever",
          "The price tomorrow", "The IPO price"], 0, "Last price is the most recent trade."),
        Q("If you buy a stock right now, you'll usually pay about the...", ["Ask", "Bid", "Spread", "Dividend"], 0,
          "Buying right away means paying what sellers ask."),
        Q("If you sell a stock right now, you'll usually get about the...", ["Bid", "Ask", "Spread", "IPO price"], 0,
          "Selling right away means accepting what buyers bid."),
        Q("A quiet stock that trades rarely will probably have...", ["A wider spread", "No spread", "A negative spread",
          "A guaranteed price"], 0, "Fewer traders means bigger gaps."),
        Q("Bid $20.00, ask $20.05. What's the spread?", ["$0.05", "$40.05", "$20.00", "$0.50"], 0, "$20.05 − $20.00 = $0.05."),
        G(_gen_spread),
    ], activity=sort("Busy or quiet?", "Would each stock probably have a tiny spread or a wide one?", ["Tiny spread", "Wide spread"], [
        ("A giant company traded by millions of people", "Tiny spread"),
        ("A tiny company that trades a few times a day", "Wide spread"),
        ("A famous company everyone knows", "Tiny spread"),
        ("An unknown stock with very few buyers", "Wide spread"),
    ])),

    L("market-cap", "Market cap: how big is a company?", 9, [
        ("""### Price isn't size

If one stock costs $500 and another costs $50, which company is bigger? You **can't tell** from price alone!

It depends on **how many shares** each company has. That's where **market capitalization** comes in.""",
         compare("Company A", ["Price: $500 a share", "1 million shares", "Value: $500 million"],
                 "Company B", ["Price: $50 a share", "100 million shares", "Value: $5 billion"],
                 "The cheaper stock is the bigger company!")),
        ("""### The formula

**Market cap = share price × number of shares**

If a company has 10 million shares at $20 each, its market cap is **$200 million**.

Market cap is what the whole company is worth according to the stock market. It's like the price tag for buying **every single share**.""",
         flow([("💲", "Share price", "$20"), ("✖️", "times", ""), ("🔢", "Number of shares", "10 million"),
               ("🟰", "Market cap", "$200 million")])),
        ("""### Big, medium, small

Investors group companies by size:
- **Large-cap:** generally worth **$10 billion or more**. Big names you've heard of.
- **Mid-cap:** roughly **$2 billion to $10 billion**.
- **Small-cap:** generally **under $2 billion**.

These cutoffs are rough guides. Different sources use slightly different numbers.""",
         bars("Example company sizes", ["Small-cap", "Mid-cap", "Large-cap"], [1, 5, 50], "",
              colors=["#F2B880", "#4FB3A9", "#316879"], note="Market cap in billions of dollars (example numbers).")),
        """### Size and risk

Company size often relates to risk:
- **Large caps** tend to be steadier. They usually have lots of customers and money.
- **Small caps** can grow faster, but they usually swing more and are more likely to struggle.

These are patterns, not rules. Big companies can drop a lot, and some small companies do great.""",
        """### Market cap changes every second

Because the share price changes all day, market cap changes all day too.

When you hear "Company X is worth $1 trillion," people are usually talking about its market cap. One trillion is a thousand billions! Only a handful of companies have ever been that big.""",
    ], [
        Q("How do you calculate market cap?", ["Share price × number of shares", "Revenue × profit",
          "Price ÷ earnings", "Number of workers × pay"], 0, "Market cap = price × shares."),
        Q("Can you tell which company is bigger just from the share price?", ["No, you need the number of shares too",
          "Yes, higher price means bigger", "Yes, lower price means bigger", "Only on Mondays"], 0,
          "Size depends on price and share count."),
        Q("A 'large-cap' company is generally worth...", ["$10 billion or more", "Under $1 million", "Exactly $1 billion",
          "$100"], 0, "Large caps are generally $10 billion+."),
        Q("A 'small-cap' company is generally worth...", ["Under about $2 billion", "Over $1 trillion", "Exactly $10 billion",
          "Nothing"], 0, "Small caps are generally under about $2 billion."),
        Q("Compared with large caps, small caps usually...", ["Swing more in price", "Never change price",
          "Are always safer", "Pay bigger dividends"], 0, "Smaller companies tend to be more volatile."),
        Q("What does market cap tell you?", ["What the whole company is worth on the stock market",
          "How many workers it has", "How much profit it made", "The CEO's salary"], 0, "It's the market's price tag for the company."),
        Q("Why does market cap change during the day?", ["Because the share price changes", "Because workers are hired",
          "It never changes", "Because of the weather"], 0, "Price × shares, and price moves constantly."),
        Q("Company A: $500/share, 1 million shares. Company B: $50/share, 100 million shares. Which is bigger?",
          ["Company B", "Company A", "They're equal", "Can't be calculated"], 0, "A = $500M, B = $5B."),
        Q("Which tends to be steadier?", ["Large-cap companies", "Small-cap companies", "Brand-new startups",
          "They're all the same"], 0, "Big established companies usually swing less."),
        Q("A trillion is...", ["A thousand billions", "A thousand millions", "A million", "A hundred"], 0,
          "1 trillion = 1,000 billion."),
        Q("Are the size cutoffs (small, mid, large) exact laws?", ["No, they're rough guides", "Yes, set by law",
          "Yes, they never change", "Only the small-cap one is"], 0, "Different sources use slightly different numbers."),
        Q("10 million shares at $20 each gives a market cap of...", ["$200 million", "$30 million", "$2 million", "$20 billion"], 0,
          "10 million × $20 = $200 million."),
        G(_gen_mcap),
    ], activity=calc("Market cap calculator", "Make up a company and see how big it is.",
                     [("price", "Share price ($)", 50.0, 0.5, 5000.0, 1.0), ("shares", "Shares (millions)", 300, 1, 20000, 10)],
                     _mcap_calc)),

    L("order-types", "Order types: how to buy and sell", 10, [
        """### Giving instructions

When you buy or sell a stock, you give your broker an **order**: instructions for the trade.

There are a few main kinds of orders. Each one is like a different way of shopping.""",
        ("""### Market order: "Right now!"

A **market order** says: *"Buy (or sell) right now at the best price available."*

- ✅ It happens almost instantly.
- ⚠️ You don't know the exact price ahead of time. If the price is jumping around, you might pay more than you expected.

It's like saying "I'll take it!" without checking the price tag first.""",
         icons([("Market order", "⚡ fast, but price not guaranteed"), ("Limit order", "🎯 your price, but might not happen")])),
        ("""### Limit order: "Only at my price"

A **limit order** says: *"Only trade at this price or better."*

- A **buy limit at $50** will only buy at $50 **or less**.
- A **sell limit at $60** will only sell at $60 **or more**.

✅ You control the price. ⚠️ If the stock never reaches your price, the order never happens.""",
         line("A buy limit at $50 waits for the price to drop", ["9:30", "10:00", "11:00", "12:00", "1:00", "2:00"],
              {"Stock price": [53, 52, 51, 50, 51, 52], "Your limit": [50, 50, 50, 50, 50, 50]}, "$",
              note="Your order fills around noon, when the price touches $50.")),
        ("""### Stop order: "If it drops this far, get me out"

A **stop order** (often called a **stop-loss**) waits until the price hits a trigger, then turns into a market order.

Example: you own a stock at $50 and set a stop at $45. If it falls to $45, your shares get sold.

⚠️ Watch out: if bad news comes out overnight and the stock **opens at $40**, your stop sells near $40, not $45. This jump is called a **gap**.""",
         line("A stock gaps down overnight", ["Mon 3pm", "Mon 4pm", "Tue 9:30am", "Tue 10am"],
              {"Price": [50, 49, 40, 41], "Stop trigger": [45, 45, 45, 45]}, "$",
              note="The price jumped right past $45, so the stop sold near $40.")),
        """### Which one when?

There's no single "best" order type. Each is a trade-off:
- **Market:** speed matters more than the exact price.
- **Limit:** price matters more than speed.
- **Stop:** you want a plan for a falling price, knowing it isn't a perfect guarantee.

Many people use limit orders for stocks that don't trade much, because those can have wide spreads.""",
    ], [
        Q("What does a market order do?", ["Trades right away at the best available price", "Only trades at your chosen price",
          "Waits until tomorrow", "Cancels itself"], 0, "Market orders are about speed."),
        Q("What does a limit order do?", ["Only trades at your price or better", "Trades instantly at any price",
          "Sells when the price rises 10%", "Buys every day"], 0, "Limit orders control the price."),
        Q("A buy limit at $30 will buy at...", ["$30 or less", "$30 or more", "Any price", "Exactly $35"], 0,
          "Buy limits only fill at your price or lower."),
        Q("A sell limit at $60 will sell at...", ["$60 or more", "$60 or less", "Any price", "Exactly $50"], 0,
          "Sell limits only fill at your price or higher."),
        Q("What's the risk of a market order?", ["You might pay more than expected if the price moves",
          "It might never happen", "It costs $100", "It's illegal"], 0, "The price isn't guaranteed."),
        Q("What's the risk of a limit order?", ["It might never happen if the price doesn't reach your limit",
          "You'll always overpay", "It sells everything", "There's no risk"], 0, "If the stock never hits your price, nothing happens."),
        Q("What is a stop-loss order?", ["An order that sells once the price falls to a trigger", "An order that stops all trading",
          "A free trade", "A dividend"], 0, "It sells if the price falls to your trigger."),
        Q("You set a stop at $45. The stock gaps from $50 to $40 overnight. About what price might you sell at?",
          ["Around $40", "Exactly $45", "$50", "$0"], 0, "After the trigger, it becomes a market order at the next price."),
        Q("What is a 'gap' in stock prices?", ["A jump from one price to another with no trades in between",
          "A space between two buildings", "A type of dividend", "The spread"], 0, "Gaps often happen overnight after news."),
        Q("If speed matters most, which order fits best?", ["Market order", "Limit order", "No order", "Gap order"], 0,
          "Market orders fill fastest."),
        Q("If the exact price matters most, which order fits best?", ["Limit order", "Market order", "Stop order", "Any order"], 0,
          "Limit orders control price."),
        Q("A buy limit at $50 is placed while the stock trades at $53. What happens?", ["Nothing until it falls to $50 or less",
          "It buys at $53 right away", "It buys at $56", "It sells your shares"], 0, "It waits for your price."),
        Q("Do stop orders guarantee your price?", ["No, the price can gap past them", "Yes, always",
          "Only on Fridays", "Only for big companies"], 0, "Stops become market orders, which can fill at worse prices."),
    ], activity=sort("Match the order", "Which order type fits each person's goal?", ["Market order", "Limit order", "Stop order"], [
        ("\"I want to buy right now, whatever the price.\"", "Market order"),
        ("\"I'll only buy if the price drops to $40.\"", "Limit order"),
        ("\"If my stock falls to $90, sell it.\"", "Stop order"),
        ("\"I'll only sell if I can get $75 or more.\"", "Limit order"),
        ("\"Sell immediately, I need the cash now.\"", "Market order"),
    ])),

    L("stock-splits", "Stock splits", 8, [
        ("""### Same pizza, more slices

A **stock split** cuts each share into more shares. The price of each share drops, but **the total value stays the same**.

It's like cutting a pizza into 8 slices instead of 4. You have more slices, but the same amount of pizza!""",
         icons([("Before split", "🍕 4 big slices"), ("After 2-for-1 split", "🍕 8 smaller slices, same pizza")])),
        ("""### How the math works

In a **2-for-1 split**, every share becomes 2 shares, and the price is cut in half.

You had **10 shares at $200** = $2,000.
After the split: **20 shares at $100** = $2,000.

Nothing really changed about what you own.""",
         compare("Before (2-for-1)", ["10 shares", "$200 each", "Total: $2,000"],
                 "After", ["20 shares", "$100 each", "Total: $2,000"])),
        """### Why do companies split?

When a stock's price gets really high (like $1,000+ a share), some people feel it's too expensive to buy even one share.

Splitting makes the price per share lower and feel more affordable. Today, many brokers also let you buy **fractional shares**, which means part of a share, like $20 of a $500 stock.""",
        ("""### Reverse splits

A **reverse split** does the opposite: it combines shares into fewer, more expensive shares.

In a **1-for-10 reverse split**, every 10 shares become 1, and the price is multiplied by 10. You had 100 shares at $1 ($100). Now you have 10 shares at $10 ($100).

Reverse splits are often done by companies whose price has fallen very low, sometimes so they can stay listed on an exchange.""",
         bars("1-for-10 reverse split", ["Shares before", "Shares after"], [100, 10], "",
              colors=["#316879", "#F47A60"], note="Price goes from $1 to $10. Total value stays $100.")),
        """### The big takeaway

A split doesn't make the company worth more or less. It's just a change in how the company is sliced up.

Sometimes a stock's price moves after a split announcement because people get excited or worried, but the split itself doesn't change the business.""",
    ], [
        Q("What does a stock split do?", ["Cuts each share into more shares with a lower price each",
          "Doubles the company's value", "Closes the company", "Pays a dividend"], 0, "More shares, lower price each, same total."),
        Q("Does a split change the company's total value?", ["No", "Yes, it doubles it", "Yes, it halves it",
          "Only if it's a Tuesday"], 0, "The pizza stays the same size."),
        Q("You own 10 shares at $200. After a 2-for-1 split you have...", ["20 shares at $100", "10 shares at $100",
          "20 shares at $200", "5 shares at $400"], 0, "Twice the shares, half the price."),
        Q("Why do companies often split their stock?", ["To make each share feel more affordable",
          "To make more profit", "To pay less tax", "Because the law says so"], 0, "A lower share price can feel easier to buy."),
        Q("What is a fractional share?", ["Part of one share", "A share that's broken", "A free share", "A share of a fraction company"], 0,
          "Fractional shares let you buy less than one full share."),
        Q("What does a reverse split do?", ["Combines shares into fewer, higher-priced shares", "Gives you free shares",
          "Lowers the price", "Ends the company"], 0, "Reverse splits raise the price per share."),
        Q("You own 100 shares at $1. After a 1-for-10 reverse split you have...", ["10 shares at $10", "1,000 shares at $0.10",
          "100 shares at $10", "10 shares at $1"], 0, "Every 10 shares become 1, and the price is ×10."),
        Q("Reverse splits are often done by...", ["Companies whose share price fell very low", "The biggest, fastest-growing companies",
          "Every company each year", "Banks only"], 0, "They're often used to raise a very low price."),
        Q("A split is like...", ["Cutting a pizza into more slices", "Baking a bigger pizza", "Eating the pizza", "Ordering two pizzas"], 0,
          "More slices, same pizza."),
        Q("After a 3-for-1 split, a $300 stock would trade at about...", ["$100", "$900", "$300", "$3"], 0, "$300 ÷ 3 = $100."),
        Q("Does a split change how much of the company you own?", ["No, you own the same fraction", "Yes, you own more",
          "Yes, you own less", "You lose your shares"], 0, "Everyone's shares split equally."),
        Q("Before fractional shares, why could a high price be a problem?", ["You had to buy at least one whole share",
          "High prices were illegal", "Brokers banned it", "It wasn't a problem"], 0, "A $1,000 share needed $1,000 to buy."),
        G(_gen_split),
    ], activity=calc("Split simulator", "Pick how many shares you own, the price, and the split. Notice the total never changes.",
                     [("shares", "Shares you own", 10, 1, 10000, 1), ("price", "Price per share ($)", 300.0, 1.0, 10000.0, 1.0),
                      ("ratio", "Split (how many for 1)", 3, 2, 20, 1)],
                     lambda v: (f"Before: {v['shares']:,} shares × {money(v['price'])} = **{money(v['shares'] * v['price'])}**\n\n"
                                f"After a {v['ratio']}-for-1 split: {v['shares'] * v['ratio']:,} shares × "
                                f"{money(v['price'] / v['ratio'])} = **{money(v['shares'] * v['price'])}**\n\nSame value, more slices! 🍕"))),

    L("dividends", "Dividends: getting paid to own", 10, [
        ("""### Sharing the profits

A **dividend** is cash a company pays to its shareholders, usually from its profits. Think of it as the company saying "thanks for owning us!"

Many big, steady companies pay dividends every **quarter** (every three months, 4 times a year).""",
         flow([("🏢", "Company earns profit", ""), ("🤔", "Board decides", "keep it or share it?"),
               ("💵", "Pays a dividend", "e.g. $0.50 per share"), ("🙂", "You get cash", "for each share you own")])),
        ("""### How much would you get?

Dividends are paid **per share**. If a company pays **$0.50 per share** each quarter and you own **100 shares**:

- Each quarter: 100 × $0.50 = **$50**
- Each year: $50 × 4 = **$200**

Some people **reinvest** dividends, using the cash to buy more shares. That's compounding in action!""",
         bars("Yearly dividend for 100 shares at $0.50 a quarter", ["Q1", "Q2", "Q3", "Q4"], [50, 50, 50, 50], "$")),
        ("""### Dividend yield

**Dividend yield** shows how big the dividend is compared to the stock price:

**Yield = yearly dividend per share ÷ share price**

A $100 stock that pays $3 a year has a **3% yield**. It's a handy way to compare dividends between stocks with different prices.""",
         table("Comparing yields (example numbers)", ["Stock", "Price", "Yearly dividend", "Yield"],
               [["Stock A", "$100", "$3.00", "3%"], ["Stock B", "$50", "$2.00", "4%"], ["Stock C", "$200", "$2.00", "1%"]])),
        """### Important dates

- **Ex-dividend date:** you must own the stock **before** this date to get the next dividend. Buy on or after it, and the dividend goes to the seller instead.
- **Payment date:** the day the cash actually shows up.

On the ex-dividend date, the stock price often drops by about the dividend amount, because that cash is leaving the company.""",
        ("""### Things to remember

- Dividends are **not guaranteed**. A company can cut or stop them, especially in hard times.
- A super-high yield can be a **warning sign**. Sometimes it's high because the price crashed as investors worried the dividend would be cut.
- Many fast-growing companies pay **no dividend**. They use profits to grow instead.""",
         compare("Often pays dividends", ["Big, steady companies", "Slower growth", "Shares profits with owners"],
                 "Often pays no dividend", ["Young, fast-growing companies", "Reinvests profits", "Hopes to grow the share price"])),
    ], [
        Q("What is a dividend?", ["Cash a company pays shareholders", "A fee you pay the company", "A stock split",
          "A type of order"], 0, "Dividends share profits with owners."),
        Q("How often do many U.S. companies pay dividends?", ["Every quarter (4 times a year)", "Every day", "Once every 10 years",
          "Never"], 0, "Quarterly dividends are common."),
        Q("A company pays $0.25 per share each quarter. You own 100 shares. How much per quarter?", ["$25", "$100", "$2.50", "$250"], 0,
          "100 × $0.25 = $25."),
        Q("How do you calculate dividend yield?", ["Yearly dividend ÷ share price", "Share price ÷ dividend",
          "Dividend × shares", "Profit ÷ revenue"], 0, "Yield compares the dividend to the price."),
        Q("A $50 stock pays $2 a year. What's the yield?", ["4%", "2%", "25%", "50%"], 0, "$2 ÷ $50 = 4%."),
        Q("What does it mean to reinvest dividends?", ["Use the cash to buy more shares", "Give the cash back",
          "Spend it on snacks", "Pay taxes with it"], 0, "Reinvesting buys more shares, which can compound."),
        Q("To get the next dividend, you must own the stock before the...", ["Ex-dividend date", "Payment date",
          "IPO date", "Birthday date"], 0, "Buy before the ex-dividend date to qualify."),
        Q("What is the payment date?", ["When the dividend cash arrives", "When you must buy", "When the company was started",
          "When the market closes"], 0, "Cash shows up on the payment date."),
        Q("Are dividends guaranteed?", ["No, companies can cut or stop them", "Yes, by law", "Yes, forever", "Only for kids"], 0,
          "Dividends can change anytime."),
        Q("Why might a very high dividend yield be a warning sign?", ["The price may have crashed over worries the dividend will be cut",
          "High yields are illegal", "It means the company is huge", "It's never a warning sign"], 0,
          "Yield rises when price falls, sometimes for bad reasons."),
        Q("Why do many fast-growing companies pay no dividend?", ["They reinvest profits to grow", "They aren't allowed",
          "They have no shareholders", "Dividends are only for banks"], 0, "Growth companies often keep profits."),
        Q("On the ex-dividend date, the stock price often...", ["Drops by about the dividend amount", "Doubles",
          "Stays exactly the same always", "Goes to zero"], 0, "That cash is leaving the company."),
        G(_gen_yield), G(_gen_div_income),
    ], activity=calc("Dividend calculator", "See how much a dividend stock might pay you.",
                     [("shares", "Shares you own", 50, 1, 100000, 1), ("dividend", "Dividend per share each quarter ($)", 0.40, 0.01, 50.0, 0.05),
                      ("price", "Share price ($)", 60.0, 1.0, 5000.0, 1.0)], _div_calc)),
])
