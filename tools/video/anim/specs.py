"""What each lesson video shows on screen: headline per narration line, the lower pane, clock, extra markers.
Candles, narration text and price annotations still come from ../setups.py, ../learn.py and ../learn2.py.

h      one (outlined words, filled words, small text) per narration line
pane   vol | line | fact | tiles | steps | room | split
clock  (minutes after midnight of candle 0, minutes per candle)
band   (from candle, to candle or None, label, colour, narration line it appears on)
curve  (narration line, from candle, price, to candle, price): dashed arrow for what usually comes next
ring   (narration line, candle, price, when 0-1)
drop   annotation types or labels from the old scripts that something here replaces
sets   other charts for some lines: {line: set}, plus shows for how many candles are up by the end of a line
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from engine import build
O, P, G, Y = '#F97316', '#C084FC', '#00FF88', '#FDE047'
ES, NQ = ('ES', 'S&P 500 FUTURES'), ('NQ', 'NASDAQ-100 FUTURES')
ACC = ('ACCOUNT', 'BALANCE')
S = {}
S['setup-01'] = dict(sym=ES, tf='15m', h=[
    ('DEAD CAT', 'BOUNCE.', 'SHORT SETUP'), ('START WITH', 'THE BIAS.', '4-HOUR CHART: TREND IS DOWN'), ('THE LEVEL', 'BREAKS.', 'HARD DROP, BIG VOLUME'),
    ('NOW', 'THE BOUNCE.', 'SMALL, WEAK CANDLES'), ('THAT IS', 'THE TRAP.', 'LATE BUYERS JUMP IN'), ('REJECTED', 'AT THE ZONE.', 'LONG WICKS ON TOP'),
    ('ENTER SHORT,', 'STOP ABOVE.', '15-MINUTE ENTRY'), ('LET IT', 'RUN LOWER.', 'TRAPPED LONGS SELL'), ('WAIT FOR', 'THE REJECTION.', 'LET THE MOVE COME TO YOU')],
    ring=[(5, 24, 6659, .15), (5, 25, 6657, .5)], curve=[(3, 17, 6624, 24, 6652)], drop=['badge'],
    sets={1: dict(sym=ES, tf='4h', c=build(6890, [(5, 6828, 7), (3, 6852, 6), (6, 6748, 8), (3, 6772, 6), (5, 6655, 8)], seed=77))}, shows={1: 22, 3: 23, 4: 24}, back=2)
S['setup-03'] = dict(sym=ES, tf='15m', h=[
    ('LIQUIDITY', 'SWEEP.', 'REVERSAL SETUP'), ('MARK THE', 'EQUAL LOWS.', 'SAME LOW, TWICE'), ('STOPS SIT', 'UNDERNEATH.', 'THAT IS LIQUIDITY'),
    ('PRICE RUNS', 'THE STOPS.', 'THEN SNAPS BACK'), ('CLOSE BACK', 'ABOVE = LONG.', 'STOP BELOW THE WICK'), ('STOPS WERE', 'THE FUEL.', 'NOW IT REVERSES'),
    ('MARK ON 1H,', 'ENTER ON 15M.', 'HIGHS AND LOWS')], ring=[(1, 3, 6610, .2), (1, 11, 6610, .75), (3, 17, 6601, .6)])
S['setup-04'] = dict(sym=ES, tf='15m', h=[
    ('FAIR', 'VALUE GAP.', 'ENTRY SETUP'), ('FIND THE', 'BIG CANDLE.', 'THREE-CANDLE IMPULSE'), ('PRICE LEFT', 'A GAP.', 'CANDLE 1 HIGH TO CANDLE 3 LOW'),
    ('IT COMES BACK', 'TO REBALANCE.', 'WAIT FOR THE RETEST'), ('RETEST =', 'ENTRY.', 'STOP BELOW THE GAP'), ('RIDE THE', 'CONTINUATION.', 'WITH THE TREND'),
    ('LONG', 'OR SHORT.', 'TREND ON 1H, ENTRY ON 15M')], ring=[(2, 10, 6630, .2), (2, 12, 6638, .4)], curve=[(3, 13, 6652, 20, 6638)])
S['setup-05'] = dict(sym=ES, tf='15m', clock=(22 * 60 + 30, 15), h=[
    ('LONDON', 'KILLZONE.', 'REVERSAL SETUP'), ('MARK THE', 'ASIAN RANGE.', 'HIGH AND LOW'), ('THEN', 'LONDON OPENS.', '2 TO 5 AM EASTERN'),
    ('IT SWEEPS', 'THE HIGH.', 'STOPS GET TAKEN'), ('BACK INSIDE', 'THE RANGE.', 'THE REVERSAL SIGNAL'), ('SHORT IT,', 'STOP ABOVE.', 'TARGET THE ASIAN LOW'),
    ('WORKS BOTH', 'WAYS.', 'SAME PLAN AT THE LOWS')], band=[(14, 25, '2-5 AM ET', Y, 2)], drop=['badge'], ring=[(3, 17, 6664, .6)])
S['setup-06'] = dict(sym=ES, tf='1h', h=[
    ('SUPPLY ZONE', 'RETEST.', 'SHORT SETUP'), ('RALLY, STALL,', 'DROP.', 'SELLERS TAKE OVER'), ('THE STALL IS', 'THE ZONE.', 'UNFILLED SELL ORDERS'),
    ('PRICE CLIMBS', 'BACK IN.', 'LATE BUYERS CHASE'), ('SELLERS', 'RELOAD.', 'SAME PRICE AS BEFORE'), ('SHORT THE', 'RETEST.', 'STOP ABOVE THE ZONE'),
    ('MARK IT,', 'THEN WAIT.', 'ZONE FROM THE 4-HOUR')], curve=[(2, 15, 6606, 18.6, 6638)])
S['setup-07'] = dict(sym=ES, tf='3m', clock=(9 * 60 + 36, 3), h=[
    ('THE SILVER', 'BULLET.', 'ONE-HOUR SETUP'), ('ONE WINDOW:', '10 TO 11 AM.', 'EASTERN TIME'), ('FIRST,', 'THE SWEEP.', 'ABOVE THE MORNING HIGH'),
    ('THEN', 'DISPLACEMENT.', 'IT LEAVES A GAP'), ('WAIT FOR', 'THE PULLBACK.', 'BACK INTO THE GAP'), ('SHORT', 'IN THE GAP.', 'STOP ABOVE THE SWEEP'),
    ('ALL INSIDE', 'ONE HOUR.', 'SWEEP, GAP, ENTRY'), ('IT CHANGED', 'EVERYTHING.', 'THE SILVER BULLET')], band=[(8, None, '10 AM ET', Y, 1)], drop=['box'], ring=[(2, 8, 6664, .5)],
    curve=[(4, 12, 6632, 16, 6646)])
S['setup-08'] = dict(sym=ES, tf='1h', pane='fact', h=[
    ('THE', 'STRAT.', 'EVERY CANDLE GETS A NUMBER'), ('LABEL', 'EVERY CANDLE.', 'NO INDICATORS'), ('A 2 BREAKS', 'ONE SIDE.', '2 UP OR 2 DOWN'),
    ('A 3 BREAKS', 'BOTH SIDES.', 'OUTSIDE BAR'), ('A 1 STAYS', 'INSIDE.', 'INSIDE BAR'), ('THE 2-1-2', 'REVERSAL.', 'BREAK OF THE INSIDE BAR'),
    ('CHECK THE', 'TIMEFRAMES.', 'THEY SHOULD AGREE'), ('THEN LET', 'IT RUN.', 'TO THE TARGET')],
    facts=['', '1  ·  2  ·  3', '2 = TAKES ONE SIDE', '3 = TAKES BOTH SIDES', '1 = STAYS INSIDE', '2 DOWN > 1 > 2 UP = LONG', '1H UP · 4H UP · DAY UP', 'STOP BELOW THE INSIDE BAR'], drop=['badge'])
S['setup-09'] = dict(sym=ES, tf='15m', h=[
    ('ORDER BLOCK', 'ENTRY.', 'LONG SETUP'), ('DOWN, THEN', 'IT EXPLODES.', 'WATCH THE VOLUME'), ('THE LAST', 'DOWN CANDLE.', 'THAT IS THE ORDER BLOCK'),
    ('BIG ORDERS', 'LEFT TRACKS.', 'WHERE THE MOVE BEGAN'), ('ADD', 'CONFLUENCE.', 'A GAP RIGHT ON TOP'), ('WAIT FOR', 'THE RETURN.', '4-HOUR BIAS IS UP'),
    ('ENTER ON', 'THE RETEST.', 'STOP BELOW THE BLOCK')], ring=[(2, 9, 6630, .3)], curve=[(5, 13, 6660, 18, 6639)])
S['learn-01'] = dict(sym=NQ, tf='5m', clock=(14 * 60 + 50, 5), pane='split', h=[
    ('THE MAG 7', 'MOVE NQ.', 'HERE IS WHY'), ('BIGGEST', 'COUNTS MOST.', '100 COMPANIES, BY SIZE'), ('SEVEN CARRY', 'ROUGHLY 40%.', 'OF THE WHOLE INDEX'),
    ('AFTER THE', '4 PM CLOSE.', 'EARNINGS COME OUT'), ('ONE STOCK', 'JUMPS 5%.', 'IT IS 8% OF THE INDEX'), ('ABOUT', '100 POINTS.', '8% × 5% = 0.4%'),
    ('$2,000', 'PER NQ.', '$200 PER MICRO'), ('SCAN THE', 'SEVEN.', 'BEFORE THE OPEN'), ('LEADERS FADE?', 'BE CAREFUL.', 'RUNNING ON FUMES')], drop=['badge'])
S['learn-02'] = dict(sym=NQ, tf='1m', pane='fact', h=[
    ('TICKS, POINTS', '& SIZES.', 'START HERE'), ('ONE TICK =', '0.25 POINTS.', 'THE SMALLEST STEP ON NQ'), ('ONE POINT =', '$20.', 'FOUR TICKS'),
    ('BUY HERE,', 'SELL HIGHER.', '20 POINTS'), ('THAT MOVE =', '$400.', 'ONE NQ CONTRACT'), ('THE MICRO =', '$40.', 'ONE TENTH THE SIZE'),
    ('KNOW YOUR', 'NUMBER.', 'BEFORE YOU SIZE THE TRADE')],
    facts=['', '1 TICK = 0.25 PTS', '1 PT = $20 · 1 TICK = $5', 'BUY 27,530 > SELL 27,550', '20 PTS x $20 = $400', '20 PTS x $2 = $40', 'ES $50/PT · GOLD $100/PT'], drop=['badge'])
S['learn-03'] = dict(sym=ES, h=[
    ('SESSIONS &', 'HOURS.', 'EASTERN TIME'), ('ALMOST', '24 HOURS.', 'SUNDAY TO FRIDAY'), ('FIRST,', 'ASIA.', 'THIN VOLUME, SMALL RANGE'),
    ('3 AM:', 'LONDON OPENS.', 'VOLUME PICKS UP'), ('9:30:', 'NEW YORK.', 'DATA HITS AT 8:30'), ('VOLUME', 'PEAKS.', 'THE FIRST TWO HOURS'),
    ('KNOW YOUR', 'SESSION.', 'AND WHAT IT USUALLY DOES')], band=[(0, 9, 'ASIA', P, 2), (10, 17, 'LONDON', O, 3), (18, None, 'NEW YORK', G, 4)], drop=['box'],
    vol=[.16] * 10 + [.34, .4, .36, .33, .3, .3, .28, .32] + [.95, 1, .92, .8, .66, .6, .5, .46, .42, .4, .44, .5])
S['learn-04'] = dict(sym=NQ, tf='5m', pane='line', line=[('ES', P, [(0, 20), (7, 82), (12, 48), (17, 72), (29, 8)])], h=[
    ('ES VS NQ:', 'THEY SPLIT.', 'WHAT IT MEANS'), ('USUALLY THEY', 'MOVE TOGETHER.', 'SAME BIG TECH STOCKS'), ('NQ MAKES', 'A NEW HIGH.', 'HIGHER HIGH'),
    ('ES', 'CANNOT.', 'LOWER HIGH'), ('SMT', 'DIVERGENCE.', 'ONE OF THEM IS LYING'), ('THEN NQ', 'ROLLS OVER.', 'DRAGGED BACK DOWN'),
    ('A WARNING,', 'NOT AN ENTRY.', 'WAIT FOR YOUR SETUP')], drop=['badge'], pl=[(3, 7, 82, 17, 72, 'LOWER HIGH')], ring=[(2, 17, 27626, .6)])
S['learn-05'] = dict(sym=NQ, tf='5m', clock=(14 * 60 + 55, 5), h=[
    ('EARNINGS', 'NIGHT.', 'WHEN A MEGA-CAP REPORTS'), ('4 PM:', 'STOCKS CLOSE.', 'NQ KEEPS TRADING'), ('KNOW THE', 'EXPECTED MOVE.', 'OPTIONS PRICE IT IN'),
    ('A MISS =', 'GAP DOWN.', 'NQ GOES WITH IT'), ('100+ POINTS', 'IN MINUTES.', 'FROM ONE BIG COMPANY'), ('MANY STAY', 'FLAT.', 'SPREADS WIDEN, STOPS SLIP'),
    ('KNOW THE', 'CALENDAR.', 'BIG MOVES AFTER HOURS')], drop=['badge'])
S['learn-06'] = dict(sym=('GC', 'GOLD FUTURES'), tf='1m', clock=(8 * 60 + 18, 1), pane='line',
    line=[('DOLLAR INDEX', G, [(0, 34), (11, 22), (12, 74), (19, 92), (25, 78)])], h=[
    ('DOLLAR', 'VS GOLD.', 'THE SEESAW'), ('GOLD IS PRICED', 'IN DOLLARS.', 'STRONG DOLLAR, PRICIER GOLD'), ('OFTEN', 'OPPOSITE.', 'USUALLY, NOT ALWAYS'),
    ('8:30:', 'HOT INFLATION.', 'THE DOLLAR JUMPS'), ('GOLD DROPS', 'WITH IT.', 'SAME MINUTE'), ('CHECK THE', 'DOLLAR FIRST.', 'BEFORE A GOLD LONG'),
    ('A TENDENCY,', 'NOT A LAW.', 'IN A PANIC BOTH CAN RISE')], drop=['badge'], shows={3: 12.6})
S['learn-07'] = dict(sym=NQ, tf='5m', clock=(7 * 60 + 30, 5), pane='line',
    line=[('10-YEAR YIELD', O, [(0, 40), (11, 24), (13, 66), (20, 92), (29, 46)])], h=[
    ('YIELDS', 'VS TECH.', 'WHY RATES MOVE NQ'), ('THE PRICE', 'OF MONEY.', '10-YEAR TREASURY YIELD'), ('TECH = FUTURE', 'PROFITS.', 'HIGHER YIELDS, WORTH LESS'),
    ('YIELDS', 'SPIKE.', 'STRONG ECONOMIC DATA'), ('NQ SELLS OFF', 'HARDER.', 'PACKED WITH TECH'), ('YIELDS FALL,', 'NQ LEADS.', 'THE OPPOSITE OFTEN HAPPENS'),
    ('KEEP BOTH', 'CHARTS OPEN.', '10-YEAR NEXT TO NQ')], drop=['badge'])
S['learn-08'] = dict(sym=('CL', 'CRUDE OIL FUTURES'), tf='15m', pane='line',
    line=[('YIELDS', O, [(0, 30), (12, 34), (18, 62), (23, 94), (29, 90)]), ('NQ', P, [(0, 70), (12, 72), (18, 56), (24, 12), (29, 18)])], h=[
    ('OIL MOVES', 'EVERYTHING.', 'INFLATION AND RATES'), ('IT FEEDS', 'EVERY PRICE.', 'FUEL, SHIPPING, PLASTICS'), ('SUPPLY SHOCK,', 'CRUDE SPIKES.', 'WATCH WHAT FOLLOWS'),
    ('INFLATION UP,', 'YIELDS UP.', 'OIL PUSHES BOTH'), ('ONE MOVE,', 'THREE MARKETS.', 'OIL UP, YIELDS UP, NQ DOWN'), ('WEDNESDAY', '10:30 AM.', 'WEEKLY INVENTORY REPORT'),
    ('NEVER JUST', 'AN OIL STORY.', 'WATCH THE CHAIN')], drop=['badge'])
S['learn-09'] = dict(sym=ES, tf='15m', pane='line', line=[('VIX', Y, [(0, 40), (9, 16), (17, 94), (25, 34), (29, 62)])], h=[
    ('VIX &', 'THE S&P.', 'THE FEAR GAUGE'), ('EXPECTED', 'MOVEMENT.', 'NEXT 30 DAYS, FROM OPTIONS'), ('STOCKS FALL,', 'VIX JUMPS.', 'USUALLY'),
    ('STOCKS GRIND,', 'VIX DRIFTS.', 'LOWER AND LOWER'), ('BOTH RISING?', 'CAUTION.', 'SOMEONE BUYS PROTECTION'), ('HIGH VIX =', 'SIZE DOWN.', 'WIDER RANGES')], drop=['badge'])
S['learn-10'] = dict(sym=ES, tf='15m', pane='fact', h=[
    ('THE INDEX', 'FOUR.', 'ES, NQ, YM & RTY'), ('ES =', 'S&P 500.', '500 LARGE US COMPANIES'), ('NQ =', 'NASDAQ-100.', 'HEAVY IN TECH, FASTER'),
    ('YM =', 'THE DOW.', '30 COMPANIES, BY PRICE'), ('RTY =', 'RUSSELL 2000.', 'SMALLER COMPANIES'), ('MICROS =', '1/10 SIZE.', 'SAME CHART, LESS RISK'),
    ('PICK ONE,', 'LEARN IT.', 'STAY WITH IT')], facts=['', 'ES = $50 / POINT', 'NQ = $20 / POINT', 'YM = $5 / POINT', 'RTY = $50 / POINT', 'MES · MNQ · MYM · M2K', 'ONE MARKET. ONE PLAN.'], drop=['badge'],
    sets={2: dict(sym=NQ, c=build(27500, [(6, 27590, 14), (4, 27545, 16), (8, 27690, 18)], seed=71)),
          3: dict(sym=('YM', 'DOW FUTURES'), c=build(49800, [(6, 49870, 12), (4, 49850, 11), (8, 49935, 13)], seed=72)),
          4: dict(sym=('RTY', 'RUSSELL 2000 FUTURES'), c=build(2850, [(5, 2838, 2.4), (5, 2861, 2.6), (8, 2848, 2.8)], seed=73))}, shows={1: 14, 2: 18, 3: 18, 4: 18, 5: 24, 6: 28}, back=5)
S['learn-11'] = dict(sym=('GC', 'GOLD FUTURES'), tf='15m', pane='fact', h=[
    ('GOLD &', 'SILVER.', 'METALS FUTURES'), ('GC =', '100 OUNCES.', 'ONE GOLD CONTRACT'), ('MGC =', '10 OUNCES.', 'THE MICRO'),
    ('GOLD LIKES', 'FEAR.', 'DOLLAR, RATES, INFLATION'), ('SI =', '5,000 OUNCES.', 'SILVER SWINGS BIGGER'), ('DATA DAYS', 'MOVE FAST.', 'SIZE DOWN FIRST')],
    facts=['', '$1 MOVE = $100', '$1 MOVE = $10', 'DOLLAR · RATES · INFLATION · FEAR', 'SI = 5,000 OUNCES', 'SMALLER SIZE ON DATA DAYS'], drop=['badge'],
    sets={4: dict(sym=('SI', 'SILVER FUTURES'), c=build(45.0, [(6, 45.7, .13), (5, 45.1, .15), (9, 46.4, .16)], seed=74))}, shows={4: 14, 5: 20})
S['learn-12'] = dict(sym=('CL', 'CRUDE OIL FUTURES'), tf='5m', clock=(9 * 60 + 25, 5), pane='fact', h=[
    ('CRUDE OIL', 'FUTURES.', 'CL AND MCL'), ('CL =', '1,000 BARRELS.', 'ONE CONTRACT'), ('MCL =', '100 BARRELS.', 'THE MICRO'),
    ('SUPPLY', '& DEMAND.', 'OPEC, INVENTORIES, CONFLICT'), ('WEDNESDAY', '10:30 AM.', 'WEEKLY INVENTORY REPORT'), ('KNOW THE', 'ROLL DATE.', 'CONTRACTS EXPIRE MONTHLY'),
    ('ALWAYS USE', 'A STOP.', 'IT TRENDS AND REVERSES HARD')], facts=['', '1 TICK ($0.01) = $10', '1 TICK ($0.01) = $1', 'OPEC · INVENTORIES · CONFLICT', 'EXPECT A FAST MOVE', 'TRADE THE ACTIVE MONTH', 'A STOP. EVERY TIME.'], drop=['badge'])
S['learn-13'] = dict(sym=('6E', 'EURO FUTURES'), tf='5m', dec=4, pane='line', line=[('DOLLAR INDEX', G, [(0, 78), (11, 72), (13, 40), (24, 10)])], h=[
    ('BONDS &', 'CURRENCIES.', 'ZN AND 6E'), ('YIELDS UP,', 'ZN DOWN.', '10-YEAR NOTE FUTURE'), ('YIELDS', 'DRIVE STOCKS.', 'THAT IS WHY WE WATCH'),
    ('6E =', 'THE EURO.', '1 TICK = $6.25'), ('OPPOSITE', 'THE DOLLAR.', 'USUALLY'), ('DOLLAR WEAKENS,', '6E RALLIES.', 'SOFT ECONOMIC DATA'),
    ('WATCH WHERE', 'MONEY GOES.', 'EVEN IF YOU ONLY TRADE NQ')], drop=['badge'],
    sets={1: dict(sym=('ZN', '10-YEAR NOTE FUTURES'), dec=2, c=build(110.6, [(6, 110.45, .05), (5, 110.5, .05), (9, 109.75, .07)], seed=75), line=[('10-YEAR YIELD', O, [(0, 20), (6, 36), (10, 30), (19, 92)])])},
    shows={1: 13, 2: 20, 3: 9, 4: 12, 5: 20, 6: 25}, back=3)
S['learn-14'] = dict(sym=ACC, pane='room', dec=0, prefix='$', h=[
    ('DRAWDOWN', 'RULES.', 'PROP ACCOUNTS'), ('TOUCH IT,', "YOU'RE OUT.", 'MAXIMUM LOSS'), ('$50,000,', '$2,000 DRAWDOWN.', 'LIMIT STARTS AT $48,000'),
    ('STATIC', 'STAYS PUT.', 'THE LIMIT NEVER MOVES'), ('TRAILING', 'FOLLOWS YOU.', 'LIMIT CLIMBS WITH YOUR PEAK'), ('INTRADAY', 'OR END OF DAY.', 'FIRMS DIFFER'),
    ('READ YOURS', 'FIRST.', 'BEFORE THE FIRST TRADE')], drop=['badge', 'TRAILING LIMIT', 'STARTING LIMIT'])
S['learn-15'] = dict(sym=ACC, pane='steps', dec=0, prefix='$', steps=['BUY ON SALE', 'STAY CONSISTENT', 'WITHDRAW', 'BUDGET LOSSES'], at=[-1, -1, 0, 1, 2, 2, 3], h=[
    ('THE PAYOUT', 'PLAYBOOK.', 'GETTING PAID'), ('GET PAID', 'AGAIN & AGAIN.', 'THE REAL GAME'), ('NEVER PAY', 'FULL PRICE.', 'EVALUATIONS GO ON SALE'),
    ('STAY', 'CONSISTENT.', 'ONE GIANT DAY CAN COST YOU'), ('BUILD A CUSHION,', 'WITHDRAW.', 'ON SCHEDULE'), ('MONEY IN', 'YOUR BANK.', 'THAT IS WHAT COUNTS'),
    ('BUDGET FOR', 'LOSSES.', 'A COST OF DOING BUSINESS')], drop=['badge'])
S['learn-16'] = dict(sym=ACC, pane='tiles', dec=0, prefix='$', tiles=20, h=[
    ('SCALING', 'YOUR ACCOUNTS.', 'ONE EDGE, MORE ACCOUNTS'), ('ONE ACCOUNT', 'HAS A CAP.', 'MORE MULTIPLY THE EDGE'), ('PASS, PAY,', 'THEN ADD.', 'SAME PLAN EACH TIME'),
    ('FIRMS SET', 'LIMITS.', 'CHECK BEFORE YOU BUY'), ('SPREAD', 'ACROSS FIRMS.', 'RULES CAN CHANGE'), ('COPY FROM', 'ONE LEAD.', 'TRADE THEM ALL AT ONCE'),
    ('SCALE ONLY', 'WHAT WORKS.', 'MISTAKES MULTIPLY TOO')], drop=['badge'],
    ts=[(1, 'on', ''), (1, 'on', '1 ACCOUNT'), (5, 'on', '5 ACCOUNTS'), (5, 'on', 'CHECK THE LIMIT'), (20, 'firm', 'SEVERAL FIRMS'), (20, 'copy', '1 LEAD > ALL'), (20, 'copy', 'WHAT WORKS')])
S['learn-17'] = dict(sym=NQ, tf='1m', pane='tiles', tiles=12, lead=1, h=[
    ('HOW COPY', 'TRADING WORKS.', 'ONE TRADER, MANY ACCOUNTS'), ('YOU TRADE', 'THE LEAD.', 'THE COPIER WATCHES'), ('YOU ENTER,', 'THEY ENTER.', 'SAME MOMENT'),
    ('SAME STOP,', 'SAME TARGET.', 'AT THE SIZE YOU SET'), ('YOU EXIT,', 'THEY EXIT.', 'EVERY FOLLOWER'), ('FILLS CAN', 'DIFFER.', 'A TICK OR TWO IS NORMAL'),
    ('ONE DECISION,', 'MANY ACCOUNTS.', 'HOW A FLEET RUNS')], drop=['badge'],
    ts=[(1, 'on', ''), (1, 'on', 'THE LEAD'), (12, 'copy', 'ALL IN'), (12, 'copy', 'SAME PLAN'), (12, 'win', 'ALL OUT'), (12, 'win', 'ALL OUT'), (12, 'win', '1 DECISION')])
S['learn-18'] = dict(sym=NQ, tf='1m', pane='steps', steps=['PICK THE LEAD', 'SET THE SIZE', 'CHECK SYMBOLS', 'TEST TRADE', 'KILL SWITCH'], at=[-1, 0, 1, 2, 3, 4, 5], h=[
    ('LEAD &', 'FOLLOWERS.', 'THE SETUP'), ('CONNECT,', 'PICK A LEAD.', 'EVERY ACCOUNT TO THE COPIER'), ('SET EACH', 'SIZE.', '1:1 OR A MULTIPLIER'),
    ('NQ IS NOT', 'MNQ.', 'MIX THEM UP: 10X THE RISK'), ('PLACE A', 'TEST TRADE.', 'EVERY FOLLOWER FILLED?'), ('KNOW YOUR', 'KILL SWITCH.', 'ONE CLICK, ALL FLAT'),
    ('TEST IT,', 'THEN TRUST IT.', 'SET UP ONCE')], drop=['badge'])
S['learn-19'] = dict(sym=('MNQ', 'MICRO NASDAQ-100'), tf='1m', pane='tiles', tiles=80, h=[
    ('RISK ACROSS', '80 ACCOUNTS.', 'READ THIS BEFORE YOU SCALE'), ('IT MULTIPLIES', 'EVERYTHING.', 'WINS AND LOSSES'), ('A 10-POINT', 'LOSS.', 'ONE MICRO = $20'),
    ('TIMES 80 =', '$1,600.', 'FULL-SIZE NQ = $16,000'), ('SET A', 'DAILY LIMIT.', 'AT THE COPIER'), ('NEVER', 'REVENGE TRADE.', 'IT GETS COPIED 80 TIMES'),
    ('SMALL SIZE,', 'STRICT LIMITS.', 'AND A KILL SWITCH')], drop=['badge'],
    ts=[(80, 'on', ''), (80, 'on', '80 ACCOUNTS'), (1, 'loss', '1 x -$20'), (80, 'loss', '80 x -$20 = -$1,600'), (80, 'on', 'DAILY LIMIT ON'), (80, 'on', '1 MISTAKE x 80'), (80, 'on', 'STAY SMALL')])
