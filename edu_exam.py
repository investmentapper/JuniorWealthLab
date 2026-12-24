"""Final exam: hard questions that combine ideas from several units.

The exam mixes these with questions drawn from every unit's lessons (see education.build_exam).
"""

from lesson_types import G, Q, money, num_q


def _gen_pe_after_growth(rng):
    price = rng.choice([60, 80, 100, 120])
    eps = rng.choice([2, 4, 5])
    growth = rng.choice([10, 20, 25])
    new_eps = eps * (1 + growth / 100)
    pe = price / new_eps
    return num_q(f"A {money(price, 0)} stock has EPS of {money(eps, 0)}. Next year EPS grows {growth}% and the price doesn't change. "
                 f"What is the new P/E?",
                 pe, [price / eps, pe * 1.2, price / eps * (1 + growth / 100)],
                 f"New EPS = {money(new_eps)}; P/E = {money(price, 0)} ÷ {money(new_eps)} ≈ {pe:.1f}.", fmt=lambda x: f"{x:.1f}")


def _gen_real_after_fee(rng):
    ret = rng.choice([6, 7, 8, 9])
    fee = rng.choice([0.5, 1.0])
    infl = rng.choice([2, 3])
    real = ret - fee - infl
    return num_q(f"A fund earns {ret}% before fees, charges a {fee:g}% fee, and inflation is {infl}%. About what is the real return after fees?",
                 real, [ret - infl, ret - fee, ret + fee - infl], f"{ret}% − {fee:g}% − {infl}% ≈ {real:g}%.", fmt=lambda x: f"{x:g}%")


def _gen_two_step(rng):
    up = rng.choice([10, 20, 25, 50])
    down = up
    result = (1 + up / 100) * (1 - down / 100) * 100 - 100
    return num_q(f"A stock rises {up}% one year, then falls {down}% the next. Overall, how did it do?",
                 result, [0, -result, result * 2], f"1.{up:02d} × {1 - down / 100:g} → {result:+.1f}% overall. Losses hit a bigger base.",
                 fmt=lambda x: f"{x:+.1f}%")


def _gen_buyback_dilution(rng):
    shares = rng.choice([100, 200])
    bb = rng.choice([10, 20])
    new = rng.choice([5, 10, 15])
    final = shares * (1 - bb / 100) + shares * new / 100
    change = (final / shares - 1) * 100
    return num_q(f"A company has {shares} million shares. It buys back {bb}% of them, but also issues new shares equal to {new}% "
                 f"of the original count as stock pay. What happened to the share count overall?",
                 change, [-bb, new, -(bb + new)], f"{shares} − {shares * bb / 100:g} + {shares * new / 100:g} = {final:g} million ({change:+g}%).",
                 fmt=lambda x: f"{x:+g}%")


EXAM_QUESTIONS = [
    Q("A company beats EPS estimates by cutting marketing, misses revenue estimates, and lowers its yearly guidance. "
      "Which reaction is MOST consistent with what you learned?",
      ["The stock may fall, since weak sales and a weaker outlook can outweigh the EPS beat",
       "The stock must rise, because any EPS beat is good news", "The stock can't move because results were mixed",
       "The stock will split"], 0, "Revenue and guidance often matter more than an EPS beat from cost cuts."),
    Q("Inflation comes in hotter than expected on the same morning that a big tech company reports strong earnings. "
      "Why might that company's stock still fall?",
      ["Hot inflation can raise rate-hike fears, which tend to weigh on fast-growing stocks", "Good earnings always cause drops",
       "Inflation reports only affect banks", "Stocks don't move on economic news"], 0,
      "Market-wide catalysts can outweigh company news; growth stocks are rate-sensitive."),
    Q("Interest rates rise sharply. Which group would MOST likely see its existing bond prices fall?",
      ["People holding long-term bonds bought when rates were low", "People holding cash", "People with savings accounts only",
       "Nobody, bond prices never change"], 0, "Bond prices fall when rates rise, and long bonds are hit hardest."),
    Q("A small biotech with one drug has a stock price that jumped 60% the week before its FDA decision date. "
      "Which statement is MOST accurate?",
      ["A lot of good news may already be priced in, and a rejection could cause a large drop", "Approval is now guaranteed",
       "The FDA decision won't affect the stock", "The stock can't fall after rising"], 0, "Run-ups raise expectations; binary events cut both ways."),
    Q("Two funds track the same index. Fund A charges 0.04% a year and Fund B charges 0.90%. Over 30 years, what's the MOST likely difference?",
      ["Fund A likely ends with noticeably more money because fees compound", "They'll end exactly the same",
       "Fund B will win because higher fees mean better management", "Fees don't matter for index funds"], 0,
      "Same holdings, lower fee = more money compounding for you."),
    Q("Which situation BEST shows dilution?",
      ["A company sells 30% more shares to fund losses, shrinking each owner's slice", "A company buys back 10% of its shares",
       "A company does a 2-for-1 split", "A company pays a dividend"], 0, "Splits don't change ownership share; offerings do."),
    Q("A company is added to the S&P 500. A week later the stock drifts back down. Which explanation fits best?",
      ["The index-fund buying finished, and the price went back to reflecting the business", "Index additions are fake",
       "The company was removed immediately", "Index funds sold the shares the same day they bought"], 0,
      "Forced buying is temporary demand."),
    Q("Someone shorts a stock at $20. A short squeeze sends it to $80. What's their loss per share if they buy back at $80?",
      ["$60", "$20", "$80", "They can't lose more than $20"], 0, "$80 − $20 = $60. Short losses can exceed the starting price."),
    Q("A stock has a P/E of 50, while similar companies average 20. Which conclusion is MOST reasonable?",
      ["Investors expect much faster growth, which brings higher expectations to live up to", "It's definitely a bad company",
       "It's definitely a great buy", "P/E says nothing at all"], 0, "High P/E reflects expectations, not a verdict."),
    Q("The jobs report shows huge hiring and fast wage growth. Stocks fall. What's the MOST likely reason?",
      ["Investors worry the Fed will keep rates higher to fight inflation", "Hiring is bad for the economy",
       "The report was released late", "Wages don't affect anything"], 0, "Strong data can mean tighter Fed policy."),
    Q("Which pair is correctly matched?",
      ["Consumer staples: defensive; consumer discretionary: cyclical", "Utilities: cyclical; industrials: defensive",
       "Staples: cyclical; utilities: cyclical", "Discretionary: defensive; staples: cyclical"], 0, "Needs are steadier than wants."),
    Q("A friend says, 'This coin is guaranteed to 10× by Friday. Buy before everyone else does!' Which TWO lessons warn about this?",
      ["Scam red flags and FOMO/herd mentality", "Dividends and stock splits", "GDP and the yield curve", "Bid-ask spread and market cap"], 0,
      "Guarantees and urgency are scam signs; FOMO pushes people to act."),
    Q("You buy a call that expires in one month. The stock rises 2% in that month, but the call loses value. How is that possible?",
      ["The move wasn't enough to beat the premium and time decay", "Calls lose value when stocks rise",
       "Options can't lose value", "The stock split"], 0, "Options need enough movement, fast enough."),
    Q("Company X has a high profit but negative free cash flow for years. What's the BEST question to ask?",
      ["Where is the cash going, and how is it paying for that spending?", "Why is its logo blue?",
       "Why doesn't it split its stock?", "Nothing, profit is all that matters"], 0, "Profit and cash can tell different stories."),
    Q("The yield curve inverts. What's the MOST accurate statement?",
      ["It has often come before recessions, but it isn't a perfect predictor", "A recession is guaranteed tomorrow",
       "It means stocks must rise", "It has never meant anything"], 0, "A warning sign, not a certainty."),
    Q("An earnings report says revenue grew 10% year-over-year but fell 5% sequentially. What does that mean?",
      ["Sales beat last year's same quarter but were lower than last quarter", "Sales fell versus last year",
       "Sales rose versus last quarter", "The company lost money"], 0, "YoY vs. sequential compare different periods."),
    Q("Why might a long-term investor using dollar-cost averaging feel less stress during a bear market?",
      ["Their regular investment buys more shares at lower prices", "DCA prevents any losses", "Bear markets don't affect DCA",
       "They sell everything automatically"], 0, "Lower prices mean more shares per dollar."),
    Q("Which is the BEST example of confirmation bias?",
      ["Only reading posts that agree your stock will rise and ignoring its weak earnings", "Selling after a drop out of fear",
       "Buying because friends did", "Refusing to sell until you get back what you paid"], 0, "Ignoring evidence against your view."),
    Q("A company announces a buyout of a rival at a 40% premium using lots of new debt. The buyer's stock drops. Why might that be?",
      ["Investors may think it's overpaying and taking on risky debt", "Buyers' stocks always drop to zero",
       "The target will refuse to be bought", "Debt makes companies safer"], 0, "Overpaying and debt can worry investors."),
    Q("Which is TRUE about holding periods and U.S. taxes?",
      ["Gains on stocks held more than a year are usually taxed at lower long-term rates", "All gains are taxed the same",
       "You pay tax every day a stock rises", "Losses can never reduce taxes"], 0, "Long-term rates are usually lower."),
    G(_gen_pe_after_growth), G(_gen_real_after_fee), G(_gen_two_step), G(_gen_buyback_dilution),
]
