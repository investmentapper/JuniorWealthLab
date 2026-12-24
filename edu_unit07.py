"""Unit 7: How the market behaves."""

from lesson_types import (G, L, Q, bars, calc, compare, flow, icons, line, money, num_q, pie, scale, sort,
                          table)


def _gen_drawdown(rng):
    peak = rng.choice([100, 200, 400, 500])
    drop = rng.choice([10, 20, 25, 30, 40, 50])
    low = peak * (1 - drop / 100)
    return num_q(f"A stock fell from {money(peak, 0)} to {money(low, 0)}. By what percent did it drop?",
                 drop, [100 - drop, drop / 2, drop + 10], f"({money(peak, 0)} − {money(low, 0)}) ÷ {money(peak, 0)} = {drop}%.",
                 fmt=lambda x: f"{x:g}%")


def _gen_recover(rng):
    drop = rng.choice([10, 20, 25, 50])
    need = 1 / (1 - drop / 100) * 100 - 100
    return num_q(f"An investment drops {drop}%. About what percent gain does it need to get back to where it started?",
                 need, [drop, drop / 2, need * 2], f"After a {drop}% drop, you must gain {need:.0f}% on the smaller amount to break even.",
                 fmt=lambda x: f"{x:.0f}%")


def _gen_change(rng):
    prev = rng.choice([40, 50, 80, 100, 125, 200])
    pct = rng.choice([-5, -3, -2, 2, 4, 6, 10])
    now = prev * (1 + pct / 100)
    return num_q(f"A stock closed at {money(prev, 0)} yesterday and is at {money(now)} today. What's today's percent change?",
                 pct, [-pct, pct * 10, now - prev if round(now - prev, 2) != pct else pct * 2],
                 f"({money(now)} − {money(prev, 0)}) ÷ {money(prev, 0)} = {pct:+g}%.", fmt=lambda x: f"{x:+g}%")


def _gen_bear(rng):
    drop = rng.choice([5, 8, 12, 15, 22, 25, 30, 35])
    label = "A bear market" if drop >= 20 else "A correction" if drop >= 10 else "A normal dip (not a correction yet)"
    opts = ["A bear market", "A correction", "A normal dip (not a correction yet)", "A bull market"]
    opts.remove(label)
    return Q(f"The stock market falls {drop}% from its high. What would this usually be called?", [label] + opts, 0,
             "A drop of 10% or more is a correction; 20% or more is a bear market.")


def _recovery_calc(v):
    d = v["drop"]
    need = (1 / (1 - d / 100) - 1) * 100 if d < 100 else float("inf")
    after = 100 * (1 - d / 100)
    return (f"$100 falls {d:g}% to **{money(after)}**. To get back to $100, it needs to rise **{need:.1f}%**.\n\n"
            "That's why big drops take a long time to recover from.",
            bars("Drop vs. gain needed to recover", ["Drop", "Gain needed"], [d, round(need, 1)], "%", colors=["#F47A60", "#316879"]))


UNIT = ("How the market behaves", "Bull and bear markets, ups and downs, charts, and indexes.", [

    L("bull-bear", "Bull and bear markets", 9, [
        ("""### Animals of Wall Street

Investors describe the market's mood with two animals:
- A **bull market** is when prices are **rising** for a long time. (A bull attacks by thrusting its horns **up**.)
- A **bear market** is when prices **fall 20% or more** from a recent high. (A bear swipes its paws **down**.)""",
         compare("🐂 Bull market", ["Prices rising for a long time", "Investors feel confident", "Economy often growing"],
                 "🐻 Bear market", ["Prices down 20%+ from the high", "Investors feel worried", "Often (not always) near recessions"])),
        ("""### Corrections

A smaller drop of **10% to 20%** from a high is called a **correction**.

Corrections are actually pretty common, historically happening every year or two on average. They're a normal part of investing, even during long bull markets.""",
         scale("Size of a market drop", "Small", "Big", [("Normal dip (under 10%)", 15), ("Correction (10–20%)", 50), ("Bear market (20%+)", 85)])),
        ("""### Long bulls, shorter bears

Looking at U.S. history, bull markets have usually lasted **much longer** than bear markets. Bears can be scary and fast, but bulls have tended to last years.

This is a big reason long-term investors try not to panic during drops. But history is a guide, not a guarantee.""",
         line("A made-up market over 20 years", ["Yr 0", "Yr 3", "Yr 6", "Yr 7", "Yr 10", "Yr 13", "Yr 14", "Yr 17", "Yr 20"],
              {"Market": [100, 160, 230, 150, 240, 330, 250, 380, 470]}, "", note="Long climbs with sharp drops along the way.")),
        """### Market mood

People often say the market is driven by **fear and greed**:
- In bull markets, people can get **greedy**, buying because prices keep going up (sometimes too much).
- In bear markets, people can get **fearful**, selling because prices keep falling (sometimes too much).

Understanding these feelings can help you stay calm when everyone else isn't.""",
        """### Nobody can time it perfectly

It's really hard to predict exactly when a bull market will end or a bear market will bottom. Even professionals usually get it wrong.

Many of the market's **best days** have happened right in the middle of bad stretches. People who sold in a panic often missed the rebound. That's one reason many long-term investors stay invested instead of jumping in and out.""",
    ], [
        Q("What is a bull market?", ["Prices rising for a long time", "Prices falling 20%", "A farm market", "A closed market"], 0,
          "Bulls push up."),
        Q("What is a bear market?", ["Prices falling 20% or more from a recent high", "Prices rising", "A zoo", "A holiday"], 0,
          "Bears swipe down."),
        Q("What is a correction?", ["A drop of about 10% to 20% from a high", "A rise of 50%", "A spelling fix", "A dividend"], 0,
          "Corrections are smaller drops."),
        Q("Are corrections rare?", ["No, they're pretty common", "Yes, once a century", "They never happen", "Only in summer"], 0,
          "They're a normal part of investing."),
        Q("Historically, which have usually lasted longer?", ["Bull markets", "Bear markets", "They're always equal", "Neither"], 0,
          "Bulls have tended to last years."),
        Q("Why is a bear named for falling prices?", ["A bear swipes its paws down", "Bears are slow", "Bears sleep", "Random"], 0,
          "Down swipe = falling prices."),
        Q("What two feelings are said to drive markets?", ["Fear and greed", "Joy and boredom", "Hunger and thirst", "Hot and cold"], 0,
          "Fear and greed."),
        Q("Why do many long-term investors avoid panic selling?", ["They might miss the rebound", "Selling is illegal",
          "Prices never fall", "They can't sell"], 0, "Some of the best days come during bad stretches."),
        Q("Can professionals reliably predict when a bear market will end?", ["No, it's very hard", "Yes, always",
          "Only on Mondays", "Only with a computer"], 0, "Timing is very difficult."),
        Q("A market drops 25% from its high. That's a...", ["Bear market", "Correction", "Bull market", "Normal day"], 0,
          "20%+ is a bear market."),
        Q("A market drops 12% from its high. That's a...", ["Correction", "Bear market", "Bull market", "Crash for sure"], 0,
          "10–20% is a correction."),
        Q("In bull markets, people can become...", ["Greedy", "Always fearful", "Asleep", "Unable to trade"], 0,
          "Rising prices can make people overconfident."),
        G(_gen_drawdown), G(_gen_bear),
    ], activity=sort("Bull, bear, or correction?", "Name each market move.", ["Bull market", "Correction", "Bear market"], [
        ("Prices rise steadily for 3 years", "Bull market"), ("The market falls 15% from its high", "Correction"),
        ("The market falls 30% from its high", "Bear market"), ("The market falls 11% then recovers", "Correction"),
        ("The market keeps climbing to new highs", "Bull market"), ("The market falls 22% over several months", "Bear market"),
    ])),

    L("volatility", "Volatility: ups and downs", 9, [
        ("""### The bumpy ride

**Volatility** describes how much and how fast a price bounces around.

- **Low volatility:** small, gentle moves, like a calm lake.
- **High volatility:** big, wild swings, like a stormy ocean.""",
         line("Two made-up stocks, same start and end", ["M", "T", "W", "T", "F", "M", "T", "W"],
              {"Calm stock": [50, 50.5, 50.2, 50.8, 51, 51.3, 51.1, 52], "Wild stock": [50, 56, 47, 58, 44, 55, 49, 52]}, "$")),
        """### What makes stocks volatile?

Some things that tend to bring more volatility:
- **Small companies** (less certain futures)
- **Young, fast-growing companies**
- **Big catalysts** like earnings or FDA decisions
- **Uncertain times** in the economy or the world

Big, steady companies, like makers of everyday products, tend to be less volatile.""",
        ("""### The VIX: the "fear gauge"

The **VIX** is an index that measures how much volatility investors **expect** in the S&P 500 over the next month. It's calculated from options prices.

- **Low VIX** (like 12–15): investors are calm.
- **High VIX** (like 30+): investors are nervous.

That's why people call it the market's "**fear gauge**." """,
         scale("The VIX fear gauge (rough guide)", "Calm", "Scared", [("12", 15), ("20", 40), ("30", 65), ("50+", 95)])),
        ("""### The math of drops

Here's something surprising about volatility: **losses hurt more than gains help**.

If something drops **50%**, it needs to rise **100%** to get back to where it started!
- $100 drops 50% → $50
- $50 must gain 100% → back to $100

That's one reason steady growth can beat wild swings over time.""",
         bars("Drop vs. gain needed to recover", ["Drop 10%", "Drop 25%", "Drop 50%"], [11, 33, 100], "%",
              colors=["#F2B880", "#F47A60", "#C0392B"], note="Gain needed to get back to even.")),
        """### Volatility isn't the same as risk... exactly

A volatile stock isn't automatically bad, and a calm one isn't automatically safe. But volatility matters a lot for **you**:
- Can you stomach seeing big drops without panicking?
- Will you need the money during a down swing?

Knowing a stock's volatility helps you decide whether it fits your risk tolerance.""",
    ], [
        Q("What is volatility?", ["How much and how fast a price bounces around", "How old a company is", "A dividend",
          "The spread"], 0, "Volatility = size of swings."),
        Q("Which tends to be MORE volatile?", ["A small, young company", "A big, steady company", "A savings account", "Cash"], 0,
          "Uncertain futures mean bigger swings."),
        Q("What does the VIX measure?", ["Expected volatility in the S&P 500", "A company's profit", "Inflation", "Jobs"], 0,
          "It's based on options prices."),
        Q("What is the VIX often called?", ["The fear gauge", "The happy meter", "The dividend tracker", "The spread"], 0,
          "High VIX = nervous market."),
        Q("A high VIX usually means investors are...", ["Nervous", "Calm", "Asleep", "Happy"], 0, "Higher expected swings."),
        Q("If an investment drops 50%, what gain is needed to recover?", ["100%", "50%", "25%", "200%"], 0,
          "$50 must double to get back to $100."),
        Q("Why do losses 'hurt more than gains help'?", ["The gain is calculated on a smaller amount", "Gains are taxed more",
          "Losses are illegal", "They don't"], 0, "Percentages work on the new, smaller base."),
        Q("Which can increase a stock's volatility?", ["An upcoming earnings report", "A quiet holiday", "The logo", "Nothing"], 0,
          "Catalysts bring big moves."),
        Q("Is a volatile stock automatically a bad investment?", ["No", "Yes", "Only on Fridays", "Only for banks"], 0,
          "It depends on the business and your situation."),
        Q("Why does volatility matter to you personally?", ["It affects whether you can handle the swings", "It doesn't",
          "It sets your taxes", "It changes your age"], 0, "It's about your risk tolerance."),
        Q("A VIX of 12 suggests the market is...", ["Calm", "Panicking", "Closed", "Crashing"], 0, "Low VIX = calm."),
        Q("A calm lake is like...", ["Low volatility", "High volatility", "A bear market", "A short squeeze"], 0, "Small, gentle moves."),
        G(_gen_recover),
    ], activity=calc("Recovery calculator", "Pick how much an investment drops and see what it takes to get back.",
                     [("drop", "Drop (%)", 30.0, 1.0, 95.0, 1.0)], _recovery_calc)),

    L("reading-charts", "Reading a stock chart", 10, [
        ("""### The basic price chart

A **stock chart** shows how a price changed over time:
- The **horizontal line** (x-axis) is **time**: days, months, or years.
- The **vertical line** (y-axis) is **price**.

When the line goes **up and to the right**, the price rose over that time. This site's stock pages show charts you can switch between 1 day, 1 week, 1 month, and longer.""",
         line("A simple price chart (made-up)", ["Jan", "Feb", "Mar", "Apr", "May", "Jun"], {"Price": [40, 43, 41, 46, 50, 48]}, "$")),
        ("""### Zooming in and out

The same stock can look very different depending on the **time range**:
- On a **1-day** chart, it might look like it's crashing.
- On a **5-year** chart, that same day might be a tiny blip.

Always check the time range before deciding what a chart "means." """,
         compare("1-day view", ["Shows every little wiggle", "Can look dramatic", "Good for today's news"],
                 "5-year view", ["Shows the big trend", "Daily wiggles disappear", "Good for the long story"])),
        ("""### Candlesticks

Many charts use **candlesticks**. Each candle shows four prices for one time period (like one day):
- **Open:** the first price
- **Close:** the last price
- **High:** the highest price
- **Low:** the lowest price

The thick part is the **body** (open to close). The thin lines are the **wicks** (high and low). Often, a **green** candle means it closed **higher** than it opened, and **red** means it closed **lower**.""",
         table("One day's candle (made-up)", ["Part", "Price", "What it means"],
               [["Open", "$50", "First trade of the day"], ["High", "$54", "Top of the upper wick"],
                ["Low", "$49", "Bottom of the lower wick"], ["Close", "$53", "Last trade (green candle: closed higher)"]])),
        ("""### Percent change matters more than dollars

A $5 move means very different things for different stocks:
- $5 on a **$10** stock = **50%** (huge!)
- $5 on a **$500** stock = **1%** (small)

That's why charts and apps show **percent change**. It lets you compare moves fairly.""",
         bars("A $5 move on different stocks", ["$10 stock", "$50 stock", "$500 stock"], [50, 10, 1], "%",
              colors=["#F47A60", "#F2B880", "#316879"])),
        """### Charts show the past, not the future

A chart tells you what **already happened**. Some traders study chart patterns to guess what comes next, but patterns are **not reliable predictions**.

A useful way to use charts: find big moves and ask **"What happened that day?"** Often it lines up with a catalyst, like earnings or news. That's exactly what this site's charts and headlines help you explore.""",
    ], [
        Q("On a stock chart, what is usually on the horizontal axis?", ["Time", "Price", "Volume only", "Dividends"], 0,
          "The x-axis is time."),
        Q("On a stock chart, what is usually on the vertical axis?", ["Price", "Time", "The company name", "Weather"], 0,
          "The y-axis is price."),
        Q("Why check the time range on a chart?", ["The same stock can look very different over different ranges",
          "It changes the price", "It's required", "It doesn't matter"], 0, "Zooming changes the story."),
        Q("What four prices does a candlestick show?", ["Open, high, low, close", "Buy, sell, hold, split",
          "Bid, ask, spread, volume", "Revenue, profit, EPS, P/E"], 0, "OHLC."),
        Q("What does the body of a candlestick show?", ["The range from open to close", "The high and low", "The dividend",
          "The volume"], 0, "The thick part is open to close."),
        Q("What do the wicks of a candlestick show?", ["The high and low", "The open only", "The CEO", "The date"], 0,
          "Thin lines show the extremes."),
        Q("A green candle often means the stock...", ["Closed higher than it opened", "Closed lower", "Didn't trade", "Split"], 0,
          "Green = up for the period."),
        Q("A $5 move on a $10 stock is...", ["50%", "5%", "1%", "10%"], 0, "$5 ÷ $10 = 50%."),
        Q("Why do apps show percent change?", ["It lets you compare moves fairly", "Dollars are illegal", "It looks nicer",
          "No reason"], 0, "Percent works for any price."),
        Q("Do chart patterns reliably predict the future?", ["No", "Yes, always", "Only on weekends", "Only for tech"], 0,
          "Charts show the past."),
        Q("What's a useful question to ask about a big move on a chart?", ["What happened that day?", "What color is it?",
          "Who drew it?", "Nothing"], 0, "Big moves often match catalysts."),
        Q("A line going up and to the right means...", ["The price rose over that time", "The price fell", "Nothing changed",
          "The company closed"], 0, "Up = higher prices."),
        G(_gen_change),
    ], activity=sort("Read the candle", "Each candle opened at $50. Did it close up (green) or down (red)?", ["Green (up)", "Red (down)"], [
        ("Closed at $53", "Green (up)"), ("Closed at $47", "Red (down)"), ("Closed at $50.80", "Green (up)"),
        ("Closed at $49.10", "Red (down)"), ("High $55, low $48, closed at $54", "Green (up)"),
    ])),

    L("volume-liquidity", "Volume and liquidity", 9, [
        ("""### How much is trading?

**Volume** is the number of shares traded during a period, usually a day.

If a stock's volume is 10 million, then 10 million shares changed hands that day. Charts often show volume as **bars** along the bottom.""",
         bars("Made-up daily volume (millions of shares)", ["Mon", "Tue", "Wed", "Thu", "Fri"], [8, 7, 9, 31, 15], "",
              colors=["#CED7D8", "#CED7D8", "#CED7D8", "#F47A60", "#4FB3A9"], note="Thursday's spike was earnings day.")),
        """### Why volume matters

Big price moves on **high volume** suggest lots of investors are reacting, often to real news. Big moves on **low volume** can be less meaningful, because only a few trades made it happen.

Volume often **spikes** on catalyst days, like earnings, big news, or index changes.""",
        ("""### Liquidity

**Liquidity** means how easily you can buy or sell something **quickly** without changing its price much.

- **Very liquid:** large, popular stocks. You can trade thousands of shares instantly at about the listed price.
- **Not very liquid (illiquid):** tiny or rarely traded stocks. Buying or selling a lot can push the price around.

Cash is the most liquid asset of all. A house is not very liquid, since selling one takes weeks or months.""",
         scale("How liquid is it?", "Hard to sell quickly", "Easy to sell quickly",
               [("A house", 10), ("A rare collectible", 25), ("A tiny stock", 45), ("A big popular stock", 85), ("Cash", 98)])),
        ("""### Liquidity and costs

Remember the **bid-ask spread**? Liquid stocks have tiny spreads; illiquid stocks can have wide ones.

Illiquid stocks can also make it hard to **sell** when you want to. If nobody's buying, you might have to accept a much lower price. This is one more reason small, rarely traded stocks are riskier.""",
         compare("Liquid stock", ["Millions of shares a day", "Tiny spread", "Easy to sell"],
                 "Illiquid stock", ["Few shares a day", "Wide spread", "Hard to sell without dropping the price"])),
        """### Average volume

Investors often compare today's volume to the **average volume** (like the average over the past 30 or 90 days).

- Volume **way above** average → something unusual is happening. Check the news!
- Volume **below** average → a quiet day.

It's a simple way to spot when a stock is getting extra attention.""",
    ], [
        Q("What is volume?", ["The number of shares traded in a period", "How loud the market is", "The stock price",
          "A dividend"], 0, "Volume counts shares traded."),
        Q("When does volume often spike?", ["On catalyst days like earnings", "On quiet holidays", "Never", "Only at midnight"], 0,
          "News brings extra trading."),
        Q("A big price move on high volume suggests...", ["Lots of investors are reacting", "Nothing happened", "The market is closed",
          "A split"], 0, "Many traders took part."),
        Q("What is liquidity?", ["How easily you can buy or sell quickly without moving the price", "A type of drink",
          "A company's debt", "Its dividend"], 0, "Easy to trade = liquid."),
        Q("Which is the most liquid?", ["Cash", "A house", "A rare painting", "A tiny stock"], 0, "Cash can be used instantly."),
        Q("Which is the least liquid?", ["A house", "Cash", "A big popular stock", "A dollar bill"], 0, "Selling a house takes time."),
        Q("Illiquid stocks usually have...", ["Wide spreads", "No spread", "Tiny spreads", "Guaranteed prices"], 0,
          "Fewer traders, bigger gaps."),
        Q("Why can illiquid stocks be risky?", ["It can be hard to sell without dropping the price", "They're always free",
          "They pay huge dividends", "They aren't"], 0, "Few buyers when you want to sell."),
        Q("Volume way above average suggests...", ["Something unusual is happening", "A quiet day", "The stock split", "Nothing"], 0,
          "Check the news!"),
        Q("Where is volume often shown on a chart?", ["As bars along the bottom", "In the title", "Nowhere", "In the logo"], 0,
          "Volume bars sit under the price."),
        Q("A big move on very low volume might be...", ["Less meaningful", "More meaningful", "Illegal", "A dividend"], 0,
          "Only a few trades caused it."),
        Q("Which stocks are usually most liquid?", ["Large, popular stocks", "Tiny unknown stocks", "Brand-new startups",
          "Stocks that rarely trade"], 0, "Lots of buyers and sellers."),
    ], activity=sort("Liquid or illiquid?", "Could you sell each one quickly at a fair price?", ["Liquid", "Illiquid"], [
        ("Shares of a giant, famous company", "Liquid"), ("A house", "Illiquid"), ("Cash in your wallet", "Liquid"),
        ("A tiny stock that trades a few times a day", "Illiquid"), ("A rare trading card", "Illiquid"), ("A popular index fund", "Liquid"),
    ])),

    L("extended-hours", "Pre-market and after-hours trading", 8, [
        ("""### Trading outside regular hours

Regular U.S. trading runs **9:30 AM to 4:00 PM Eastern**. But some trading also happens **outside** those hours:
- **Pre-market:** early morning, before 9:30 AM (often starting around 4 AM Eastern)
- **After-hours:** in the evening, after 4:00 PM (often until 8 PM Eastern)

Together, these are called **extended-hours trading**.""",
         flow([("🌅", "Pre-market", "~4:00 to 9:30 AM ET"), ("☀️", "Regular hours", "9:30 AM to 4:00 PM ET"),
               ("🌙", "After-hours", "4:00 to ~8:00 PM ET")], "A trading day (Eastern Time)")),
        """### Why it matters for catalysts

Many big catalysts, especially **earnings reports**, come out **before the open** or **after the close**.

So the first reaction to news often happens in **extended hours**. That's why you might see a stock "up 10% after hours" on the news, before regular trading even begins.""",
        ("""### Thinner trading, bigger swings

Far fewer people trade in extended hours. That means:
- **Lower volume** and **less liquidity**
- **Wider spreads** between bid and ask
- **Bigger, jumpier price moves**

An after-hours price can change a lot by the time regular trading opens.""",
         compare("Regular hours", ["Lots of traders", "Tight spreads", "Smoother prices"],
                 "Extended hours", ["Fewer traders", "Wider spreads", "Jumpier prices"])),
        """### Extended-hours rules

Many brokers only allow **limit orders** in extended hours, to protect people from getting a terrible price when trading is thin.

Not every broker offers extended-hours trading, and some only allow part of the session.""",
        """### Reading after-hours moves wisely

A big after-hours move is a **first reaction**, not the final answer. Sometimes the move grows at the next open; sometimes it shrinks or even reverses as more investors digest the news.

On this site, the live price may reflect extended-hours trading when available, so a move you see in the evening could still change by morning.""",
    ], [
        Q("What are regular U.S. market hours?", ["9:30 AM to 4:00 PM Eastern", "24 hours", "Noon to midnight", "6 AM to 6 PM"], 0,
          "That's the main session."),
        Q("What is pre-market trading?", ["Trading before the regular open", "Trading on holidays", "Trading after midnight only",
          "Buying groceries"], 0, "Early morning trading."),
        Q("What is after-hours trading?", ["Trading after the 4 PM close", "Trading before the open", "Trading at lunch",
          "Not trading"], 0, "Evening trading."),
        Q("Why do many first reactions to earnings happen in extended hours?", ["Reports often come out before the open or after the close",
          "Regular hours are closed for earnings", "It's random", "They don't"], 0, "Timing of releases."),
        Q("Compared to regular hours, extended hours usually have...", ["Fewer traders and wider spreads", "More traders",
          "Smaller moves", "No trading at all"], 0, "Thinner markets."),
        Q("Why are prices jumpier in extended hours?", ["Less liquidity", "More liquidity", "Prices are frozen", "They aren't"], 0,
          "Fewer trades move prices more."),
        Q("Which order type do many brokers require in extended hours?", ["Limit orders", "Market orders", "Stop orders only",
          "No orders"], 0, "Limits protect against bad prices."),
        Q("Is an after-hours price move the final answer?", ["No, it can change by the next open", "Yes, always",
          "It can never change", "Only for small stocks"], 0, "It's a first reaction."),
        Q("Do all brokers offer extended-hours trading?", ["No", "Yes", "Only on weekends", "Only for kids"], 0,
          "It depends on the broker."),
        Q("'Stock up 10% after hours' means...", ["It rose 10% in evening trading after the close", "It'll be up 10% tomorrow for sure",
          "It split", "It paid a dividend"], 0, "Evening trading moved it."),
        Q("Extended hours includes...", ["Both pre-market and after-hours", "Only weekends", "Only holidays", "Only lunch breaks"], 0,
          "Both sessions outside regular hours."),
        Q("When does after-hours trading often end?", ["Around 8 PM Eastern", "Midnight Pacific", "At 4:01 PM", "Never"], 0,
          "Often around 8 PM ET."),
    ], activity=sort("Which session?", "When would each trade happen? (All times Eastern.)",
                     ["Pre-market", "Regular hours", "After-hours"], [
        ("A trade at 7:15 AM", "Pre-market"), ("A trade at 11:00 AM", "Regular hours"), ("A trade at 5:30 PM", "After-hours"),
        ("A trade at 3:45 PM", "Regular hours"), ("A trade at 9:00 AM", "Pre-market"), ("A trade at 4:20 PM", "After-hours"),
    ])),

    L("indexes", "Stock indexes", 9, [
        ("""### Taking the market's temperature

There are thousands of stocks. How do you know if "the market" went up or down today? You look at an **index**.

An **index** tracks a group of stocks to show how that part of the market is doing. When the news says "stocks rose today," they usually mean an index went up.""",
         icons([("🇺🇸 S&P 500", "~500 large U.S. companies"), ("🏛️ Dow Jones", "30 giant U.S. companies"),
                ("💻 Nasdaq Composite", "thousands of Nasdaq stocks, tech-heavy"), ("🐣 Russell 2000", "2,000 smaller U.S. companies")],
               "Famous indexes")),
        ("""### The S&P 500

The **S&P 500** tracks about **500 of the largest U.S. companies**. It's the most common way to measure "the market."

It's **weighted by market cap**: bigger companies count more. A 1% move in a giant company moves the index much more than a 1% move in a smaller company.""",
         pie("Market-cap weighting (made-up 5-company index)", ["Giant Co.", "Big Co.", "Medium Co.", "Smaller Co.", "Small Co."],
             [40, 25, 18, 10, 7], note="The biggest company has the biggest effect on the index.")),
        """### The Dow and the Nasdaq

- **The Dow Jones Industrial Average** ("the Dow") tracks just **30** huge U.S. companies. It's over 100 years old! Unlike the S&P 500, it's weighted by **share price**, which is an unusual, old-fashioned method.
- **The Nasdaq Composite** includes thousands of stocks listed on the Nasdaq exchange. It has lots of **tech** companies, so it often moves more when tech stocks swing.""",
        ("""### Points vs. percent

News often says things like "the Dow fell 400 points." Points sound scary, but **percent** is what matters.

If an index is at 40,000, a 400-point drop is just **1%**. Years ago, when the Dow was much lower, 400 points was a much bigger deal.""",
         bars("Same 400-point drop, different index levels", ["Index at 4,000", "Index at 10,000", "Index at 40,000"], [10, 4, 1], "%",
              colors=["#F47A60", "#F2B880", "#316879"], note="Percent drop from a 400-point fall.")),
        """### Indexes as a benchmark

A **benchmark** is something you compare against. Many investors compare their results to the S&P 500.

If your investments rose 8% but the S&P 500 rose 15%, you **underperformed** the benchmark. Interestingly, most professional fund managers fail to beat the S&P 500 over long periods, which is a big reason index funds became so popular. More on that in the next unit!""",
    ], [
        Q("What is a stock index?", ["A group of stocks tracked to show how part of the market is doing", "A single stock",
          "A bank", "A dividend"], 0, "Indexes summarize groups of stocks."),
        Q("Which index tracks about 500 large U.S. companies?", ["The S&P 500", "The Dow", "The Russell 2000", "The VIX"], 0,
          "S&P 500."),
        Q("How many companies are in the Dow Jones Industrial Average?", ["30", "500", "2,000", "100"], 0, "Just 30 giants."),
        Q("Which index has lots of tech companies?", ["The Nasdaq Composite", "The Dow", "None", "The VIX"], 0,
          "Nasdaq is tech-heavy."),
        Q("What does the Russell 2000 track?", ["2,000 smaller U.S. companies", "2,000 banks", "The biggest companies", "Bonds"], 0,
          "It's a small-cap index."),
        Q("What does 'market-cap weighted' mean?", ["Bigger companies count more", "Every company counts the same",
          "Cheaper stocks count more", "Older companies count more"], 0, "Size determines influence."),
        Q("How is the Dow weighted?", ["By share price", "By market cap", "Equally", "By age"], 0, "It's price-weighted."),
        Q("An index at 40,000 drops 400 points. What percent is that?", ["1%", "10%", "4%", "40%"], 0, "400 ÷ 40,000 = 1%."),
        Q("Why does percent matter more than points?", ["Points mean different things at different index levels",
          "Points are fake", "Percent is always bigger", "They're the same"], 0, "Percent compares fairly."),
        Q("What is a benchmark?", ["Something you compare your results against", "A park bench", "A type of stock", "A tax"], 0,
          "The S&P 500 is a common benchmark."),
        Q("Do most professional fund managers beat the S&P 500 over long periods?", ["No, most don't", "Yes, almost all do",
          "Exactly half do", "All of them"], 0, "This helped make index funds popular."),
        Q("When the news says 'stocks rose today,' it usually means...", ["An index went up", "Every stock went up",
          "One stock went up", "Nothing"], 0, "Indexes summarize the market."),
    ], activity=calc("Points to percent", "Turn a headline's point move into a percent.",
                     [("level", "Index level before", 40000, 100, 200000, 100), ("points", "Points moved (use − for drops)", -400, -20000, 20000, 50)],
                     lambda v: f"A move of {v['points']:+,} points from {v['level']:,} is **{v['points'] / v['level'] * 100:+.2f}%**.")),
])
