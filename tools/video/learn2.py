import re
from engine import build

R = [(r'\bMNQ\b','M N Q'),(r'\bMES\b','M E S'),(r'\bMGC\b','M G C'),(r'\bMCL\b','M C L'),(r'\bMYM\b','M Y M'),(r'\bM2K\b','M two K'),
     (r'\bNQ\b','N Q'),(r'\bES\b','E S'),(r'\bGC\b','G C'),(r'\bCL\b','C L'),(r'\bYM\b','Y M'),(r'\bRTY\b','R T Y'),(r'\bZN\b','Z N'),
     (r'\b6E\b','six E'),(r'\bSI\b','S I'),(r'\bDXY\b','D X Y'),(r'\bSMT\b','S M T'),(r'\bS&P\b','S and P'),(r'\b10-year\b','ten year'),
     (r'\bU\.S\.','U S'),(r'\bAM Eastern\b','A M Eastern'),(r'\bPM\b','P M')]
def auto(t):
    for a, b in R: t = re.sub(a, b, t)
    return t
def seg(text, show, add=None, say=None):
    d = {'text': text, 'say': say or auto(text), 'show': show}
    if add: d['add'] = add
    return d
def L(y, label, color='white', i1=None, at=None):
    a = {'type': 'line', 'y': y, 'label': label, 'color': color}
    if i1 is not None: a['i1'] = i1
    if at is not None: a['at'] = at
    return a
def B(text, color='orange'): return {'type': 'badge', 'text': text, 'color': color}
def T(i, y, text, d='down', color='orange', at=None):
    a = {'type': 'tag', 'i': i, 'y': y, 'text': text, 'dir': d, 'color': color}
    if at is not None: a['at'] = at
    return a
def BOX(c, i1, i2, label, color='purple', pad=None):
    lo = min(x[2] for x in c[i1:i2 + 1]); hi = max(x[1] for x in c[i1:i2 + 1]); p = pad if pad is not None else (hi - lo) * .15
    return {'type': 'box', 'i1': i1, 'i2': i2, 'y1': lo - p, 'y2': hi + p, 'label': label, 'color': color, 'lpos': 'left'}
def chain(c):
    for k in range(1, len(c)):
        o, h, l, cl = c[k]; c[k][0] = c[k-1][3]; c[k][1] = max(h, c[k][0], cl); c[k][2] = min(l, c[k][0], cl)
    return c
def floor(c, i1, lo):
    for k in range(i1, len(c)): c[k][2] = max(c[k][2], lo); c[k][0] = max(c[k][0], lo); c[k][3] = max(c[k][3], lo)
    return c
def ceil(c, i1, i2, hi):
    for k in range(i1, i2 + 1): c[k][1] = min(c[k][1], hi); c[k][0] = min(c[k][0], hi); c[k][3] = min(c[k][3], hi)
    return c

def V(num, name, tags, candles, segs, **kw):
    d = {'num': f'LEARN {num}', 'name': name, 'tags': tags, 'narrator': 'london_female', 'candles': candles, 'segments': segs}
    d.update(kw); return d

MORE = {}

# 02 Ticks & points
c = build(27500, [(10, 27530, 5), (10, 27556, 5)], seed=41); c[19][1] = max(c[19][1], 27551)
MORE['L02'] = V('02', 'Ticks, Points & Contract Sizes', ['START HERE', 'NQ', 'CONTRACT MATH'], c, [
    seg('Ticks, points and contract sizes.', 4),
    seg('Every futures contract moves in a minimum step called a tick. On NQ, one tick is a quarter of a point.', 8, [B('NQ: 1 TICK = 0.25 PTS')]),
    seg('Four ticks make one point. Each NQ point is worth $20, so one tick is worth $5.', 8, [B('1 PT = $20 · 1 TICK = $5')],
        say='Four ticks make one point. Each N Q point is worth twenty dollars, so one tick is worth five dollars.'),
    seg('Say you buy here, and sell twenty points higher.', 20, [L(27530, 'BUY', 'white', 9), L(27550, 'SELL', 'green', 9, .5)]),
    seg('Twenty points times $20 is $400 on one NQ contract.', 20, [B('20 PTS × $20 = $400', 'green')],
        say='Twenty points, times twenty dollars, is four hundred dollars on one N Q contract.'),
    seg('The micro, MNQ, is one tenth the size. The same move is worth $40.', 20, [B('MNQ: 20 PTS × $2 = $40', 'purple')],
        say='The micro, M N Q, is one tenth the size. The same move is worth forty dollars.'),
    seg('ES is $50 a point. Gold is $100 a point. Know the number before you size the trade.', 20,
        say='E S is fifty dollars a point. Gold is one hundred dollars a point. Know the number before you size the trade.'),
])

# 03 Sessions
c = build(7240, [(10, 7244, 1.2), (8, 7232, 3.2), (12, 7262, 6)], seed=42)
MORE['L03'] = V('03', 'Sessions & Market Hours', ['START HERE', 'ES', 'TIMING'], c, [
    seg('Sessions and market hours.', 3),
    seg('Index futures trade almost around the clock, Sunday evening to Friday afternoon, with a short break each day.', 6),
    seg('Overnight, Asia trades first. Volume is thin, and ranges are usually small.', 10, [BOX(c, 0, 9, 'ASIA')]),
    seg('Around 3 AM Eastern, London opens. Volume picks up, and the overnight range often gets tested.', 18, [BOX(c, 10, 17, 'LONDON', 'orange')],
        say='Around three A M Eastern, London opens. Volume picks up, and the overnight range often gets tested.'),
    seg('At 8:30, U.S. economic data hits. At 9:30, the stock market opens and New York takes over.', 22, [BOX(c, 18, 29, 'NEW YORK', 'green')],
        say='At eight thirty, U S economic data hits. At nine thirty, the stock market opens, and New York takes over.'),
    seg('That is when volume and volatility peak. Many day traders do all their work in the first two hours.', 30),
    seg('Know which session you trade, and what it usually looks like.', 30),
])

# 04 ES vs NQ
c = build(27480, [(8, 27600, 7), (5, 27560, 6), (5, 27625, 6), (12, 27520, 7)], seed=43)
c[7][1] = 27600; ceil(c, 0, 16, 27600); c[17][1] = 27626
MORE['L04'] = V('04', 'ES vs NQ: When They Split', ['CORRELATIONS', 'NQ', 'SMT'], c, [
    seg('ES versus NQ: when they split.', 4),
    seg('ES and NQ usually move together. Most of the biggest tech stocks are in both indexes.', 9, [L(27600, 'NQ HIGH', 'purple', 7)]),
    seg('Here, NQ makes a high, pulls back, then pushes to a new high.', 18, [T(17, 27626, 'HIGHER HIGH', 'down', 'orange', .5)]),
    seg('But look at ES at the same moment. It cannot get past its earlier high.', 18, [B('ES: LOWER HIGH', 'purple')]),
    seg('When two related markets disagree at a high, one of them is lying. Traders call it SMT divergence.', 18, [B('SMT DIVERGENCE', 'orange')]),
    seg('Often the stronger one gets dragged back down. Here, NQ rolls over.', 30),
    seg('Divergence is a warning, not an entry. Wait for your setup to confirm it.', 30),
])

# 05 Earnings night
c = build(27530, [(13, 27560, 5), (2, 27562, 2)], seed=44); p = c[-1][3]
c.append([p, p + 4, 27392, 27402]); c += build(27402, [(12, 27420, 6)], seed=45); floor(c, 16, 27385)
MORE['L05'] = V('05', 'Earnings Night: Mega-Caps into NQ', ['CORRELATIONS', 'NQ', 'EARNINGS'], c, [
    seg('Earnings night: when a mega-cap reports.', 6),
    seg('The biggest tech companies report after the 4 PM close. Stocks are shut, but NQ keeps trading.', 15, [L(27560, '4:00 PM CLOSE', 'purple', 12)],
        say='The biggest tech companies report after the four P M close. Stocks are shut, but N Q keeps trading.'),
    seg('Before the report, options traders price in an expected move. Look it up. It tells you how big the reaction could be.', 15),
    seg('The numbers drop. If they miss, the stock can gap down hard, and NQ goes with it.', 17, [T(15, c[15][1], 'MISS', 'down', 'purple', .5)]),
    seg('One heavyweight falling 8% can knock well over a hundred points off NQ in minutes.', 17, [B('BIG MISS = 100+ PTS', 'purple')],
        say='One heavyweight falling eight percent can knock well over a hundred points off N Q in minutes.'),
    seg('Spreads widen and stops slip. Many traders simply stay flat through the release.', 28),
    seg('Know the earnings calendar. Some of the biggest moves happen while the stock market is closed.', 28),
])

# 06 Dollar vs gold
c = build(3712, [(12, 3718, 1.6)], seed=46); p = c[-1][3]
c.append([p, p + 1, 3694, 3696]); c += build(3696, [(7, 3681, 2), (6, 3688, 1.8)], seed=47)
MORE['L06'] = V('06', 'Dollar vs Gold', ['INTERMARKET', 'GC', 'DXY'], c, [
    seg('The dollar versus gold.', 4),
    seg('Gold is priced in U.S. dollars. When the dollar strengthens, gold gets pricier for the rest of the world.', 8),
    seg('So the two often move in opposite directions.', 10, [B('DXY ↑ = GOLD ↓ (USUALLY)', 'purple')]),
    seg('Here, a hot inflation number comes out at 8:30, and the dollar index jumps.', 12, say='Here, a hot inflation number comes out at eight thirty, and the dollar index jumps.'),
    seg('Gold drops in the same minute.', 14, [T(12, 3694, '8:30 DATA · DXY ↑', 'up', 'orange', .2)]),
    seg('Before trading gold, check the dollar index. If it is ripping higher, be careful with longs.', 20),
    seg('It is a tendency, not a law. In a real panic, both can rise together as safe havens.', 26),
])

# 07 Yields vs tech
c = build(27500, [(12, 27560, 6), (9, 27380, 9), (9, 27470, 7)], seed=48)
MORE['L07'] = V('07', 'Yields vs Tech', ['INTERMARKET', 'NQ', 'RATES'], c, [
    seg('Yields versus tech.', 5),
    seg('The 10-year Treasury yield is the price of money. Watch it every day.', 9),
    seg('Tech is valued on profits years in the future. Higher yields make those future profits worth less today.', 12),
    seg('Here, yields spike after strong economic data.', 15, [T(12, max(x[1] for x in c[11:14]), '10Y YIELD ↑', 'down', 'purple', .2)]),
    seg('NQ sells off harder than ES, because it is packed with long-duration tech.', 21, [B('YIELDS ↑ = NQ ↓', 'purple')]),
    seg('When yields fall, the opposite often happens, and NQ leads the rally.', 30, [B('YIELDS ↓ = NQ ↑', 'green')]),
    seg('Keep a 10-year yield chart next to your NQ chart.', 30),
])

# 08 Oil
c = build(81.0, [(12, 81.3, .08), (6, 84.6, .25), (12, 84.2, .2)], seed=49)
MORE['L08'] = V('08', 'Oil, Inflation & Rates', ['INTERMARKET', 'CL', 'MACRO'], c, [
    seg('Oil, inflation and rates.', 5),
    seg('Crude oil feeds into almost everything: fuel, shipping, plastics, airline tickets.', 10),
    seg('Here, crude spikes on a supply shock.', 18, [T(13, c[12][2], 'SUPPLY SHOCK', 'up', 'orange', .2)]),
    seg('Higher oil means higher inflation expectations, and that pushes bond yields up.', 22),
    seg('Higher yields pressure stocks, especially tech. One move in crude, three markets hit.', 24, [B('CL ↑ → YIELDS ↑ → NQ ↓')]),
    seg('Crude has its own calendar too. The weekly inventory report lands Wednesday at 10:30 AM Eastern.', 30,
        say='Crude has its own calendar too. The weekly inventory report lands on Wednesday, at ten thirty A M Eastern.'),
    seg('A big oil move is never just an oil story.', 30),
])

# 09 VIX
c = build(7230, [(10, 7262, 2.6), (8, 7212, 4.2), (12, 7250, 3.2)], seed=50)
MORE['L09'] = V('09', 'The VIX & the S&P', ['INTERMARKET', 'ES', 'VOLATILITY'], c, [
    seg('The VIX and the S&P.', 5, say='The vix, and the S and P.'),
    seg('The VIX measures how much movement traders expect in the S&P 500 over the next 30 days, from options prices.', 10,
        say='The vix measures how much movement traders expect in the S and P five hundred over the next thirty days, from options prices.'),
    seg('It is called the fear gauge. When stocks fall fast, the VIX usually jumps.', 18, [B('ES ↓ = VIX ↑', 'purple')], say='It is called the fear gauge. When stocks fall fast, the vix usually jumps.'),
    seg('When stocks grind higher, it usually drifts lower.', 26, [B('ES ↑ = VIX ↓', 'green')], say='When stocks grind higher, it usually drifts lower.'),
    seg('Watch for the exception. If ES and the VIX rise together, big players may be buying protection.', 30, [B('ES ↑ + VIX ↑ = CAUTION')],
        say='Watch for the exception. If E S and the vix rise together, big players may be buying protection.'),
    seg('A high VIX also means wider ranges. Size down when it is elevated.', 30, say='A high vix also means wider ranges. Size down when it is elevated.'),
])

# 10 Index four
c = build(7220, [(10, 7246, 2.4), (6, 7236, 2), (12, 7262, 2.6)], seed=51)
MORE['L10'] = V('10', 'ES, NQ, YM & RTY', ['INSTRUMENTS', 'INDEXES', 'MICROS'], c, [
    seg('The index four: ES, NQ, YM and RTY.', 4),
    seg('ES tracks the S&P 500, five hundred large U.S. companies. It is one of the most traded futures in the world.', 8, [B('ES = S&P 500 · $50/PT')]),
    seg('NQ tracks the Nasdaq-100. It is heavy in tech, and it moves faster than ES.', 13, [B('NQ = NASDAQ-100 · $20/PT')],
        say='N Q tracks the Nasdaq one hundred. It is heavy in tech, and it moves faster than E S.'),
    seg('YM tracks the Dow: just thirty companies, weighted by share price instead of size.', 18, [B('YM = DOW 30 · $5/PT', 'purple')]),
    seg('RTY tracks the Russell 2000: smaller U.S. companies, more sensitive to rates and the economy.', 23, [B('RTY = RUSSELL 2000 · $50/PT', 'purple')],
        say='R T Y tracks the Russell two thousand: smaller U S companies, more sensitive to rates and the economy.'),
    seg('Each has a micro at one tenth the size: MES, MNQ, MYM and M2K.', 28, [B('MICROS = 1/10 SIZE', 'green')]),
    seg('Pick one, learn its personality, and stay with it.', 28),
])

# 11 Gold & silver
c = build(3700, [(8, 3712, 2), (4, 3704, 2), (8, 3730, 2.6), (8, 3722, 2.2)], seed=52)
MORE['L11'] = V('11', 'Gold & Silver Futures', ['INSTRUMENTS', 'GC', 'SI'], c, [
    seg('Gold and silver futures.', 4),
    seg('GC is gold: one hundred troy ounces per contract. Every one-dollar move is worth $100.', 8, [B('GC · 100 OZ · $100/PT')],
        say='G C is gold: one hundred troy ounces per contract. Every one dollar move is worth one hundred dollars.'),
    seg('The micro, MGC, is ten ounces, so $10 for every dollar gold moves.', 12, [B('MGC · 10 OZ · $10/PT', 'purple')],
        say='The micro, M G C, is ten ounces, so ten dollars for every dollar gold moves.'),
    seg('Gold reacts to the dollar, interest rates, inflation and fear. It often rallies when the world gets scary.', 20),
    seg('SI is silver: five thousand ounces per contract. It tends to follow gold, with bigger swings both ways.', 24, [B('SI · 5,000 OZ', 'purple')],
        say='S I is silver: five thousand ounces per contract. It tends to follow gold, with bigger swings both ways.'),
    seg('On data days, metals can move fast. Size down until you know their rhythm.', 28),
])

# 12 Crude
c = build(81.1, [(13, 81.25, .05), (1, 82.1, .02), (14, 81.7, .1)], seed=53)
MORE['L12'] = V('12', 'Crude Oil Futures', ['INSTRUMENTS', 'CL', 'ENERGY'], c, [
    seg('Crude oil futures.', 4),
    seg('CL is one thousand barrels of oil. A one-cent move, one tick, is worth $10.', 8, [B('CL · 1,000 BBL · $10/TICK')],
        say='C L is one thousand barrels of oil. A one cent move, one tick, is worth ten dollars.'),
    seg('The micro, MCL, is one hundred barrels, at $1 a tick.', 11, [B('MCL · 100 BBL · $1/TICK', 'purple')], say='The micro, M C L, is one hundred barrels, at one dollar a tick.'),
    seg('Crude moves on supply and demand: OPEC decisions, inventories, the economy and conflict.', 13),
    seg('Every Wednesday at 10:30 AM Eastern, the weekly inventory report hits. Expect a fast move.', 15, [T(13, c[13][1], '10:30 INVENTORIES', 'down', 'orange', .5)],
        say='Every Wednesday at ten thirty A M Eastern, the weekly inventory report hits. Expect a fast move.'),
    seg('Crude contracts expire every month, so know the roll date and trade the active contract.', 28),
    seg('Oil trends hard and reverses hard. Use a stop every time.', 28),
])

# 13 Bonds & currencies
c = build(1.1700, [(12, 1.1706, .0004), (1, 1.1734, .0002), (12, 1.1752, .0004)], seed=54)
MORE['L13'] = V('13', 'Bonds & Currencies', ['INSTRUMENTS', 'ZN', '6E'], c, [
    seg('Bonds and currencies.', 4),
    seg('ZN is the 10-year Treasury note future. When yields rise, bond prices fall, so ZN drops.', 8, [B('YIELDS ↑ = ZN ↓', 'purple')]),
    seg('Equity traders watch it because yields drive how stocks are valued.', 10),
    seg('6E is the euro against the U.S. dollar. One tick is worth $6.25.', 12, [B('6E · $6.25/TICK')],
        say='Six E is the euro against the U S dollar. One tick is worth six dollars and twenty five cents.'),
    seg('The euro is the biggest piece of the dollar index, so 6E usually moves opposite the dollar.', 12),
    seg('Here, the dollar weakens after soft data, and 6E rallies.', 20, [T(12, c[12][2], 'DXY ↓', 'up', 'purple', .3)]),
    seg('Even if you only trade NQ or gold, these two charts tell you what money is doing.', 25),
], dec=4)

# 14 Drawdown
c = build(50000, [(8, 51500, 180), (6, 50700, 160), (6, 51100, 160)], seed=55)
c[7][1] = 51500; ceil(c, 0, 19, 51500); floor(c, 8, 49700)
MORE['L14'] = V('14', 'Drawdown Rules Explained', ['PROP FIRMS', 'RISK', 'RULES'], c, [
    seg('Drawdown rules, explained.', 3),
    seg('Every prop account has a maximum loss, called the drawdown. Touch it, and the account is gone.', 5),
    seg('Here is a $50,000 account with a $2,000 drawdown. The limit starts at $48,000.', 6, [L(48000, 'STARTING LIMIT', 'red')],
        say='Here is a fifty thousand dollar account, with a two thousand dollar drawdown. The limit starts at forty eight thousand.'),
    seg('With a static drawdown, the limit never moves. Simple.', 8, [B('STATIC: LIMIT STAYS PUT', 'purple')]),
    seg('With a trailing drawdown, the limit follows your highest balance. Hit $51,500, and it climbs to $49,500.', 14,
        [T(7, 51500, 'PEAK $51,500', 'down', 'green', .2), L(49500, 'TRAILING LIMIT', 'orange', 7, .6), B('TRAILING: LIMIT FOLLOWS PEAK')],
        say='With a trailing drawdown, the limit follows your highest balance. Hit fifty one thousand five hundred, and it climbs to forty nine thousand five hundred.'),
    seg('Some firms trail during the trade, open profit included. Others only update at the end of the day.', 20),
    seg('Read which type you have before your first trade. It changes how much room you really have.', 20),
], prefix='$', dec=0)

# 15 Payout playbook
c = build(50000, [(6, 50900, 160), (1, 52300, 60), (6, 52600, 150), (1, 51100, 40), (8, 51700, 150)], seed=56)
MORE['L15'] = V('15', 'The Payout Playbook', ['PROP FIRMS', 'PAYOUTS', 'PLAYBOOK'], c, [
    seg('The payout playbook.', 3),
    seg('Passing the evaluation is step one. Getting paid, again and again, is the real game.', 5),
    seg('Rule one: never pay full price. Evaluations go on sale all the time.', 6, [B('1 · BUY ON SALE')]),
    seg('Rule two: respect the consistency rule. One giant day can push your payout back.', 7, [T(6, c[6][1], 'TOO BIG?', 'down', 'purple', .4), B('2 · STAY CONSISTENT')]),
    seg('Rule three: build a cushion above your drawdown, then withdraw on schedule.', 14, [T(13, c[13][2], 'PAYOUT', 'up', 'green', .5), B('3 · WITHDRAW ON SCHEDULE', 'green')]),
    seg('Money left in a funded account is not yours yet. Money in your bank is.', 22),
    seg('Rule four: budget for blown accounts. They are a cost of doing business, not a crisis.', 22, [B('4 · BUDGET FOR LOSSES', 'purple')]),
], prefix='$', dec=0)

# 16 Scaling
c = build(50000, [(10, 51200, 160), (10, 52400, 170), (8, 53300, 160)], seed=57)
MORE['L16'] = V('16', 'Scaling to Many Accounts', ['PROP FIRMS', 'SCALING', 'COPY TRADING'], c, [
    seg('Scaling to many accounts.', 4),
    seg('One funded account caps what you can make. Many accounts multiply the same edge.', 9, [B('× 1 ACCOUNT')]),
    seg('Once a strategy passes and pays on one account, add more evaluations and run the same plan.', 16, [B('× 5 ACCOUNTS')]),
    seg('Every firm limits how many accounts you can hold. Check the limit before you buy.', 20),
    seg('Spreading across firms protects you if one of them changes its rules.', 24, [B('× MANY ACCOUNTS · SEVERAL FIRMS', 'green')]),
    seg('To run them all at once, you copy trade every account from one lead.', 28),
    seg('Scale only what already works. More accounts multiply mistakes too.', 28),
], prefix='$', dec=0)

# 17 Copy trading 101
c = build(27500, [(10, 27512, 5), (12, 27556, 5), (6, 27550, 4)], seed=58); floor(c, 10, 27497)
MORE['L17'] = V('17', 'How Copy Trading Works', ['COPY TRADING', 'NQ', 'FLEET'], c, [
    seg('How copy trading works.', 4),
    seg('You trade one account, the lead. A trade copier watches it.', 9, [B('LEAD ACCOUNT')]),
    seg('The moment you enter, the copier places the same trade on every follower account.', 10, [L(c[9][3], 'ENTRY', 'white', 9), B('LEAD → EVERY FOLLOWER', 'green')]),
    seg('Same entry, same stop, same target, at the size you set for each account.', 10, [L(27494, 'STOP', 'red', 9), L(27550, 'TARGET', 'green', 9, .5)]),
    seg('When you exit on the lead, every follower exits with you.', 22),
    seg('Fills can differ by a tick or two between accounts. That is normal, so plan for it.', 28),
    seg('One decision, many accounts. That is how one trader runs a fleet.', 28),
])

# 18 Lead & follower setup
c = build(27520, [(12, 27530, 5), (6, 27546, 4), (10, 27540, 5)], seed=59)
MORE['L18'] = V('18', 'Lead & Follower Setup', ['COPY TRADING', 'SETUP', 'CHECKLIST'], c, [
    seg('Lead and follower setup.', 4),
    seg('Step one: connect every account to your copier, and choose one as the lead.', 8, [B('1 · PICK THE LEAD')]),
    seg('Step two: set the size for each follower. One to one copies your exact size. A multiplier scales it.', 11, [B('2 · SIZE: 1:1 OR × N')]),
    seg('Step three: check symbol mapping. Mixing up NQ and MNQ changes your risk tenfold.', 13, [B('3 · NQ ≠ MNQ', 'purple')]),
    seg('Step four: place a small test trade, and confirm every follower filled.', 18, [T(12, c[12][2], 'TEST TRADE', 'up', 'green', .3), B('4 · TEST TRADE', 'green')]),
    seg('Step five: know your kill switch. One click should flatten every account.', 24, [B('5 · FLATTEN ALL', 'purple')]),
    seg('Set it up once, test it, then trust it.', 28),
])

# 19 Risk across 80
c = build(27530, [(10, 27540, 4), (4, 27548, 3), (8, 27526, 4), (6, 27534, 4)], seed=60); c[19][2] = min(c[19][2], 27527.5)
MORE['L19'] = V('19', 'Risk Across 80 Accounts', ['COPY TRADING', 'RISK', 'MNQ'], c, [
    seg('Risk across eighty accounts.', 4),
    seg('Copy trading multiplies everything: your wins, and your losses.', 10),
    seg('Say you take a 10-point loss on MNQ. On one account, that is $20.', 20, [L(27538, 'ENTRY', 'white', 13), L(27528, 'STOP · −10 PTS', 'red', 13, .4)],
        say='Say you take a ten point loss on M N Q. On one account, that is twenty dollars.'),
    seg('Across 80 accounts, the same trade costs $1,600. On full-size NQ, it is $16,000.', 20, [B('10 PTS × $2 × 80 = $1,600', 'purple')],
        say='Across eighty accounts, the same trade costs sixteen hundred dollars. On full size N Q, it is sixteen thousand.'),
    seg('So set a daily loss limit at the copier, not just in your head.', 24, [B('DAILY LIMIT AT THE COPIER')]),
    seg('Never revenge trade a fleet. One bad decision gets copied eighty times.', 28),
    seg('Smaller size, strict limits, and a kill switch you are willing to use.', 28),
])
