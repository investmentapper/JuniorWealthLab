"""Unit 9: Options basics (understanding them, not trading them)."""

from lesson_types import (G, L, Q, bars, calc, compare, flow, icons, line, money, num_q, scenario, sort, table)


def _gen_call_value(rng):
    strike = rng.choice([40, 50, 100, 150])
    price = strike + rng.choice([-10, -5, 5, 10, 20])
    value = max(0, price - strike)
    return num_q(f"A call option has a strike price of {money(strike, 0)}. At expiration, the stock is at {money(price, 0)}. "
                 f"What is the option worth per share?",
                 value, [max(0, strike - price) if max(0, strike - price) != value else value + 5, price, strike],
                 f"A call is worth stock price − strike if that's positive, otherwise $0: {money(value, 0)}.", fmt=lambda x: money(x, 0))


def _gen_put_value(rng):
    strike = rng.choice([30, 50, 80, 100])
    price = strike + rng.choice([-15, -10, -5, 5, 10])
    value = max(0, strike - price)
    return num_q(f"A put option has a strike price of {money(strike, 0)}. At expiration, the stock is at {money(price, 0)}. "
                 f"What is the put worth per share?",
                 value, [max(0, price - strike) if max(0, price - strike) != value else value + 5, price, strike],
                 f"A put is worth strike − stock price if that's positive, otherwise $0: {money(value, 0)}.", fmt=lambda x: money(x, 0))


def _gen_contract_cost(rng):
    prem = rng.choice([0.50, 1.20, 2.00, 3.50, 5.00])
    n = rng.choice([1, 2, 3, 5])
    cost = prem * 100 * n
    return num_q(f"An option's price is {money(prem)} per share. One contract covers 100 shares. How much do {n} contract(s) cost?",
                 cost, [prem * n, prem * 10 * n, cost * 10], f"{money(prem)} × 100 × {n} = {money(cost, 0)}.", fmt=lambda x: money(x, 0))


def _gen_breakeven(rng):
    strike = rng.choice([50, 100, 200])
    prem = rng.choice([2, 3, 5, 8])
    return num_q(f"You buy a call with a {money(strike, 0)} strike for {money(prem, 0)} per share. At expiration, "
                 f"what stock price do you need just to break even?",
                 strike + prem, [strike, strike - prem, strike + prem * 100], f"Strike + price paid = {money(strike + prem, 0)}.",
                 fmt=lambda x: money(x, 0))


def _payoff_calc(v):
    strike, prem, kind = v["strike"], v["premium"], v["kind"]
    prices = [round(strike * f, 2) for f in (0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3)]
    if kind == 1:
        profit = [round((max(0, p - strike) - prem) * 100, 2) for p in prices]
        name, be = "Call", strike + prem
    else:
        profit = [round((max(0, strike - p) - prem) * 100, 2) for p in prices]
        name, be = "Put", strike - prem
    return (f"**{name}** with a {money(strike)} strike, bought for {money(prem)} per share ({money(prem * 100)} per contract).\n\n"
            f"- The most you can lose is the **{money(prem * 100)}** you paid.\n- Break-even at expiration: **{money(be)}**.\n\n"
            "Type 1 for a call or 2 for a put. (Practice math only, not a suggestion to trade options.)",
            bars(f"{name} profit or loss at expiration (1 contract)", [f"${p:g}" for p in prices], profit, "$",
                 colors=["#316879" if x > 0 else "#F47A60" for x in profit]))


UNIT = ("Options basics", "What options are and why they're risky. Understanding, not trading.", [

    L("what-are-options", "What are options?", 10, [
        ("""### A deal about the future

An **option** is a contract that gives someone the **right, but not the obligation**, to buy or sell a stock at a set price, before a set date.

"Right but not obligation" means you **can** use it if you want, but you don't **have to**.""",
         flow([("📝", "Option contract", "a deal about a stock"), ("💲", "Strike price", "the set price"),
               ("📅", "Expiration date", "the deadline"), ("💵", "Premium", "what the option costs")], "The parts of an option")),
        """### A concert ticket example

Imagine a concert ticket costs **$100**, and a friend offers you a deal: pay **$10 now**, and you get the right to buy their ticket for $100 anytime in the next month.

- If the concert sells out and tickets jump to **$200**, your deal is great! You buy for $100.
- If nobody wants tickets and they drop to **$50**, you just don't use the deal. You lose the **$10**.

That $10 deal is like an option.""",
        ("""### Key words

- **Strike price:** the set price you can buy or sell at
- **Expiration date:** the deadline. After that, the option is gone.
- **Premium:** the price you pay for the option
- **Contract:** in the U.S., one standard stock option contract usually covers **100 shares**

So an option priced at **$2.00** costs **$200** per contract ($2 × 100 shares).""",
         table("Option words", ["Word", "Meaning", "Concert example"],
               [["Premium", "Price of the option", "The $10 you paid"], ["Strike price", "The set price", "The $100 ticket price"],
                ["Expiration", "The deadline", "One month"], ["Underlying", "What the option is about", "The concert ticket"]])),
        ("""### Two kinds

There are two basic types of options:
- A **call** gives the right to **buy** at the strike price. Calls gain value when the stock goes **up**.
- A **put** gives the right to **sell** at the strike price. Puts gain value when the stock goes **down**.

The next lesson digs into each one.""",
         compare("📞 Call", ["Right to BUY", "Gains when stock rises", "Like reserving a purchase price"],
                 "📉 Put", ["Right to SELL", "Gains when stock falls", "Like insurance on a price"])),
        """### Why do options exist?

People use options for different reasons:
- **Protection (hedging):** like insurance. Someone who owns a stock might buy a put to protect against a big drop.
- **Speculation:** betting on a stock's move with less money upfront, which is very risky.
- **Income:** some investors sell options to collect premiums, which comes with its own big risks.

In the U.S., you generally must be 18 and get approval from your broker to trade options, because they're complex.""",
    ], [
        Q("What is an option?", ["A contract giving the right, but not obligation, to buy or sell at a set price", "A share of stock",
          "A bond", "A dividend"], 0, "Options are rights, not requirements."),
        Q("What does 'right but not obligation' mean?", ["You can use it, but don't have to", "You must use it", "It's illegal",
          "It's free"], 0, "It's a choice."),
        Q("What is the strike price?", ["The set price you can buy or sell at", "The option's cost", "The stock's highest price",
          "A worker strike"], 0, "Strike = the agreed price."),
        Q("What is the premium?", ["The price you pay for the option", "The strike price", "A bonus dividend", "The deadline"], 0,
          "Premium = option's price."),
        Q("What is the expiration date?", ["The deadline after which the option is gone", "When the company started", "The IPO date",
          "A holiday"], 0, "Options expire."),
        Q("One standard U.S. stock option contract usually covers...", ["100 shares", "1 share", "1,000 shares", "10 shares"], 0,
          "100 shares per contract."),
        Q("An option priced at $2.00 costs how much per contract?", ["$200", "$2", "$20", "$2,000"], 0, "$2 × 100."),
        Q("What does a call give you the right to do?", ["Buy at the strike price", "Sell at the strike price", "Get dividends",
          "Vote"], 0, "Call = buy."),
        Q("What does a put give you the right to do?", ["Sell at the strike price", "Buy at the strike price", "Get free shares",
          "Nothing"], 0, "Put = sell."),
        Q("What is hedging?", ["Using options like insurance to protect against losses", "Trimming bushes", "Buying more stocks",
          "Paying taxes"], 0, "Hedges reduce risk."),
        Q("In the concert example, if ticket prices drop, what do you lose?", ["Just the $10 you paid for the deal", "$100", "$200",
          "Nothing"], 0, "You lose the premium."),
        Q("Who can usually trade options in the U.S.?", ["Adults approved by their broker", "Anyone of any age", "Only banks",
          "Nobody"], 0, "You generally must be 18 and approved."),
        G(_gen_contract_cost),
    ], activity=sort("Match the option word", "Match each description to the right word.", ["Premium", "Strike price", "Expiration date"], [
        ("The price you pay for the option", "Premium"), ("The set price you can buy or sell the stock at", "Strike price"),
        ("The deadline when the option ends", "Expiration date"), ("$3 per share, or $300 per contract", "Premium"),
        ("\"You can buy the stock at $50\"", "Strike price"), ("\"Valid until the third Friday of June\"", "Expiration date"),
    ])),

    L("calls-puts", "Calls and puts", 10, [
        ("""### How a call works

A **call** gives the right to **buy** at the strike price.

Say a stock is at **$50**. You buy a call with a **$50 strike** for **$2** per share.
- At expiration, the stock is at **$60**: you can buy at $50 and the shares are worth $60. The call is worth **$10**. After the $2 you paid, that's **$8** profit per share.
- At expiration, the stock is at **$45**: why buy at $50 when it's $45? The call expires **worthless**. You lose the **$2**.""",
         bars("Call with $50 strike, bought for $2: profit per share at expiration", ["$40", "$45", "$50", "$52", "$55", "$60"],
              [-2, -2, -2, 0, 3, 8], "$", colors=["#F47A60", "#F47A60", "#F47A60", "#CED7D8", "#316879", "#316879"])),
        ("""### How a put works

A **put** gives the right to **sell** at the strike price.

Stock at **$50**. You buy a put with a **$50 strike** for **$2**.
- At expiration, the stock drops to **$40**: you can sell at $50 something worth $40. The put is worth **$10**, so **$8** profit.
- At expiration, the stock is at **$55**: why sell at $50? The put expires **worthless**. You lose the **$2**.""",
         bars("Put with $50 strike, bought for $2: profit per share at expiration", ["$40", "$45", "$48", "$50", "$55", "$60"],
              [8, 3, 0, -2, -2, -2], "$", colors=["#316879", "#316879", "#CED7D8", "#F47A60", "#F47A60", "#F47A60"])),
        """### Break-even

Because you paid a premium, the stock has to move **enough** to cover it before you make money:
- **Call break-even** = strike + premium. ($50 + $2 = $52)
- **Put break-even** = strike − premium. ($50 − $2 = $48)

The stock doesn't just need to move in your direction. It needs to move far enough, **before the deadline**.""",
        ("""### Puts as insurance

Here's how a put can work like insurance:

You own 100 shares at $50. You worry about a big drop, so you buy a $45 put. If the stock crashes to $30, your put lets you sell at $45, limiting your loss.

Like any insurance, you pay for it (the premium), and if nothing bad happens, that money is gone, just like car insurance you never use.""",
         compare("Own stock, no put", ["Stock falls to $30", "Loss: $20 per share", "No protection"],
                 "Own stock + $45 put", ["Stock falls to $30", "Can still sell at $45", "Loss limited (plus what the put cost)"])),
        """### In, at, or out of the money

- **In the money:** the option would be worth something if used right now. (A call when the stock is above the strike; a put when it's below.)
- **At the money:** the stock is right at the strike.
- **Out of the money:** using it now wouldn't make sense. (A call when the stock is below the strike; a put when it's above.)

Out-of-the-money options are cheaper, but they expire worthless more often.""",
    ], [
        Q("A call gains value when the stock...", ["Goes up", "Goes down", "Stays still", "Pays a dividend"], 0, "Calls are about buying."),
        Q("A put gains value when the stock...", ["Goes down", "Goes up", "Splits", "Stays still"], 0, "Puts are about selling."),
        Q("$50 strike call. Stock is $60 at expiration. What's the call worth per share?", ["$10", "$60", "$50", "$0"], 0,
          "$60 − $50."),
        Q("$50 strike call. Stock is $45 at expiration. What's it worth?", ["$0", "$5", "$45", "$50"], 0, "It expires worthless."),
        Q("$50 strike put. Stock is $40 at expiration. What's the put worth per share?", ["$10", "$0", "$40", "$90"], 0, "$50 − $40."),
        Q("What's a call's break-even at expiration?", ["Strike + premium", "Strike − premium", "Just the strike", "Premium × 100"], 0,
          "You must cover what you paid."),
        Q("What's a put's break-even at expiration?", ["Strike − premium", "Strike + premium", "Just the strike", "Zero"], 0,
          "The stock must fall enough to cover the premium."),
        Q("If you buy an option and it expires worthless, what do you lose?", ["The premium you paid", "Nothing", "Unlimited money",
          "The strike price"], 0, "Buyers can lose the whole premium."),
        Q("How can a put act like insurance?", ["It lets you sell at a set price if the stock crashes", "It pays dividends",
          "It doubles your shares", "It can't"], 0, "It limits losses."),
        Q("A call is 'in the money' when the stock is...", ["Above the strike", "Below the strike", "At zero", "Halted"], 0,
          "It would be worth something now."),
        Q("A put is 'out of the money' when the stock is...", ["Above the strike", "Below the strike", "At the strike", "Rising fast"], 0,
          "Selling at the strike wouldn't make sense."),
        Q("Why are out-of-the-money options cheaper?", ["They expire worthless more often", "They're illegal", "They never expire",
          "They pay dividends"], 0, "Lower chance of paying off."),
        G(_gen_call_value), G(_gen_put_value), G(_gen_breakeven),
    ], activity=calc("Option payoff explorer", "See how a call or put does at different stock prices at expiration.",
                     [("kind", "1 = call, 2 = put", 1, 1, 2, 1), ("strike", "Strike price ($)", 50.0, 1.0, 5000.0, 1.0),
                      ("premium", "Price paid per share ($)", 2.0, 0.05, 500.0, 0.25)], _payoff_calc)),

    L("options-risk", "Why options are risky", 9, [
        ("""### Most risky part: the clock

Stocks can be held forever. Options **expire**. That means you have to be right about **three** things:
1. The **direction** (up or down)
2. **How far** it moves
3. **How fast**, before the deadline

Being right about the direction but wrong about the timing can still mean losing everything you paid.""",
         icons([("➡️ Direction", "up or down?"), ("📏 Distance", "far enough to cover the premium?"), ("⏰ Timing", "before expiration?")],
               "Option buyers must be right about all three")),
        ("""### Time decay

An option's price includes **time value**: the chance it could become valuable before it expires. As the deadline gets closer, that chance shrinks, and so does the time value.

This is called **time decay**. An option can lose value every day even if the stock price doesn't move at all, and the loss usually speeds up near expiration.""",
         line("Time decay: an option's value if the stock doesn't move (illustration)", ["60 days", "45", "30", "20", "10", "5", "0"],
              {"Option value": [4.0, 3.5, 2.9, 2.3, 1.6, 1.1, 0]}, "$")),
        ("""### Leverage cuts both ways

Options use **leverage**: a small amount of money controls a lot of shares. That makes moves feel huge.

Example: a stock rises 10%, and an option on it might rise 100%. But if the stock falls 10% or just sits still, the option might drop 50%, 80%, or **all the way to zero**.

Big potential gains come with big potential losses.""",
         compare("Stock rises 10%", ["Stock: +10%", "Option: could be +100% or more"],
                 "Stock falls 10% or stays flat", ["Stock: −10% or 0%", "Option: could be −50% to −100%"], "Leverage magnifies everything")),
        """### Selling options can be even riskier

Some people **sell** (or "write") options to collect premiums. That flips the risk:
- The seller keeps the premium if the option expires worthless.
- But if the stock moves sharply against them, losses can be **very large**. Selling a call without owning the stock has **unlimited** risk, just like short selling.""",
        """### The bottom line

Studies of individual traders have found that many lose money trading options, especially short-term ones. Options are powerful tools that professionals use for specific purposes, often for **protection**.

Understanding options helps you understand the market. For example, options prices create the **expected move** you learned about in Unit 4. But understanding them is very different from trading them, which requires experience, money you can afford to lose, and being an adult.""",
    ], [
        Q("What three things must an option buyer be right about?", ["Direction, distance, and timing", "Color, size, and name",
          "Dividends, splits, and IPOs", "Nothing"], 0, "All three matter."),
        Q("Why does the expiration date make options risky?", ["You can be right on direction but run out of time",
          "Options never expire", "It doubles your money", "It doesn't"], 0, "Timing matters."),
        Q("What is time decay?", ["An option losing value as expiration gets closer", "A stock rising over time", "Old companies",
          "Inflation"], 0, "Time value shrinks."),
        Q("Can an option lose value even if the stock doesn't move?", ["Yes, because of time decay", "No, never", "Only on weekends",
          "Only puts"], 0, "Each day of waiting costs time value."),
        Q("When does time decay usually speed up?", ["Near expiration", "Right after buying", "Never", "Only in summer"], 0,
          "The last stretch decays fastest."),
        Q("What is leverage?", ["A small amount of money controlling a lot of shares", "A type of bond", "A savings plan",
          "A stock exchange"], 0, "Leverage magnifies moves."),
        Q("Leverage magnifies...", ["Both gains and losses", "Only gains", "Only losses", "Nothing"], 0, "It cuts both ways."),
        Q("Selling a call without owning the stock has what kind of risk?", ["Unlimited", "None", "Tiny", "Fixed at $1"], 0,
          "The stock can rise without limit."),
        Q("What does an option seller keep if the option expires worthless?", ["The premium", "The stock", "Nothing", "A dividend"], 0,
          "Sellers collect premiums."),
        Q("What have studies found about many individual options traders?", ["Many lose money", "Almost all get rich",
          "They never trade", "They always win"], 0, "Options trading is hard."),
        Q("What do professionals often use options for?", ["Protection (hedging)", "Free money", "Avoiding all risk", "Paying taxes"], 0,
          "Hedging is a key use."),
        Q("What creates the 'expected move' from Unit 4?", ["Options prices", "Dividends", "The CEO", "Bond yields"], 0,
          "Options prices reflect expected swings."),
        Q("A stock stays flat for a month. What might happen to a call option on it?", ["It loses value from time decay",
          "It doubles", "It stays exactly the same", "It turns into a stock"], 0, "Waiting costs money for option buyers."),
    ], activity=scenario("Right idea, wrong timing", "Think about the clock.",
                         "Someone buys a call option that expires in 2 weeks, betting a stock will rise. The stock stays flat for 2 weeks, then jumps 20% the week AFTER the option expired. What happened to the option?",
                         [("It expired worthless, so they lost what they paid", "Exactly. They were right about the direction, but the move came too late. Timing is a huge risk with options.", True),
                          ("They made a big profit", "Unfortunately not. The option had already expired before the jump.", False),
                          ("The option automatically extended", "Options don't extend. After expiration, they're gone.", False)])),
])
