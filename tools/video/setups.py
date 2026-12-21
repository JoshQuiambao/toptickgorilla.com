"""Scripted candles and narration for the nine Playbook setups on toptickgorilla.com.
Each segment: text (caption), optional say (spoken form), show (candles visible by the end), add (annotations)."""
from engine import build

def clamp(c, i1, i2, lo, hi):
    for k in range(i1, i2 + 1):
        o, h, l, cl = c[k]
        o = min(max(o, lo + .5), hi - .5); cl = min(max(cl, lo + .5), hi - .5)
        c[k] = [o, min(h, hi), max(l, lo), cl]
        c[k][1] = max(c[k][1], o, cl); c[k][2] = min(c[k][2], o, cl)
    return c

def chain(c):
    """Make each candle open at the previous close."""
    for k in range(1, len(c)):
        o, h, l, cl = c[k]; c[k][0] = c[k - 1][3]; c[k][1] = max(h, c[k][0], cl); c[k][2] = min(l, c[k][0], cl)
    return c

# ---------------- candle scripts ----------------
def dead_cat():
    c = build(6650, [(8, 6662, 2.2), (2, 6664, 1.6), (7, 6612, 3.0), (7, 6644, 1.8), (2, 6638, 2.0), (10, 6590, 2.6)], seed=11)
    c[24][1] = 6659; c[25][1] = 6657
    return c

def orb():
    c = build(6640, [(6, 6643, 1.6), (8, 6645, 3.2), (2, 6646, 1.4), (2, 6661, 1.2), (1, 6657, .8), (11, 6684, 2.0)], seed=4)
    clamp(c, 6, 15, 6636, 6652)
    c[6][1] = 6652; c[9][2] = 6636
    c[16] = [c[15][3], 6658, c[15][3] - .5, 6657]; c[17] = [6657, 6663, 6656, 6662]
    return chain(c)

def sweep():
    c = [[6634, 6636, 6627, 6629], [6629, 6631, 6620, 6622], [6622, 6624, 6614, 6616], [6616, 6619, 6610, 6617],
         [6617, 6624, 6615, 6622], [6622, 6629, 6620, 6627], [6627, 6630, 6622, 6624], [6624, 6626, 6618, 6619],
         [6619, 6621, 6613, 6615], [6615, 6617, 6611.5, 6614], [6614, 6616, 6611, 6612], [6612, 6618, 6610, 6616],
         [6616, 6623, 6615, 6621], [6621, 6624, 6617, 6619], [6619, 6620, 6614, 6615], [6615, 6617, 6612, 6613],
         [6613, 6615, 6611, 6612], [6612, 6618, 6601, 6617], [6617, 6623, 6615, 6621]]
    c += build(6621, [(13, 6658, 1.8)], seed=21)
    for k in range(19, len(c)): c[k][2] = max(c[k][2], 6616)
    return chain(c)

def fvg():
    c = build(6620, [(10, 6626, 1.8)], seed=5)
    c += [[6626, 6630, 6620, 6628], [6628, 6646, 6627, 6645], [6645, 6652, 6638, 6650]]
    c += build(6650, [(3, 6660, 1.6), (5, 6640, 1.6)], seed=6)
    c[-1][2] = 6634
    c += build(c[-1][3], [(11, 6680, 2.0)], seed=8)
    return chain(c)

def london():
    c = build(6640, [(14, 6642, 2.4), (3, 6660, 1.6), (1, 6658, 1), (2, 6644, 1.6), (12, 6610, 2.4)], seed=9)
    clamp(c, 0, 13, 6632, 6652)
    c[3][1] = 6652; c[8][2] = 6632
    c[17] = [c[16][3], 6664, c[16][3] - 1, 6657]
    return chain(c)

def supply():
    c = build(6600, [(6, 6640, 2.2), (4, 6642, 1.2), (6, 6604, 2.6), (10, 6638, 1.8), (2, 6632, 1.6), (10, 6596, 2.4)], seed=13)
    clamp(c, 6, 9, 6636, 6646)
    c[26][1] = 6644; c[27][1] = 6642
    return chain(c)

def silver():
    c = build(6646, [(8, 6648, 3.0)], seed=17)
    for k in range(8):
        c[k][1] = min(c[k][1], 6659.5); c[k][2] = max(c[k][2], 6633)
    c[2][2] = 6632; c[4][1] = 6660
    c += [[6650, 6664, 6649, 6656], [6656, 6658, 6650, 6651], [6651, 6652, 6638, 6639], [6639, 6643, 6634, 6636]]
    c += build(6636, [(2, 6630, 1.2), (3, 6645, 1.0), (1, 6640, 1.0), (10, 6618, 2.0)], seed=19)
    c[16][1] = 6647; c[17][1] = 6646
    return chain(c)

def strat():
    return [[6660, 6662, 6652, 6654], [6654, 6656, 6646, 6648], [6648, 6650, 6640, 6642], [6642, 6644, 6634, 6637],
            [6637, 6646, 6630, 6632], [6632, 6633, 6624, 6627], [6627, 6631, 6625, 6630], [6630, 6640, 6628, 6638],
            [6638, 6646, 6636, 6644], [6644, 6650, 6641, 6648], [6648, 6654, 6646, 6652], [6652, 6655, 6648, 6650],
            [6650, 6660, 6649, 6658], [6658, 6664, 6656, 6662]]

def order_block():
    c = build(6660, [(9, 6632, 2.2)], seed=23)
    c[8][3] = 6632
    c += [[6632, 6636, 6624, 6626], [6626, 6646, 6625, 6645], [6645, 6656, 6640, 6654]]
    c += build(6654, [(2, 6662, 1.4), (5, 6638, 1.6)], seed=24)
    c[-1][2] = 6636
    c += build(c[-1][3], [(12, 6684, 2.0)], seed=25)
    return chain(c)

SETUPS = {
    '01': {
        'num': '01', 'name': 'Dead Cat Bounce Short', 'tags': ['SHORT', '15M ENTRY', '4H BIAS'], 'narrator': 'london_female',
        'candles': dead_cat(),
        'segments': [
            {'text': 'Setup one: the Dead Cat Bounce Short.', 'show': 8},
            {'text': 'Start with the bias. On the four hour, the trend is pointing down.', 'show': 10,
             'add': [{'type': 'badge', 'text': '4H BIAS: BEARISH', 'color': 'purple'}]},
            {'text': 'Price was holding this level. Then it drops hard, straight through it.', 'show': 17,
             'add': [{'type': 'zone', 'y1': 6648, 'y2': 6660, 'i1': 0, 'label': 'BREAKDOWN ZONE', 'color': 'orange', 'lpos': 'left', 'above': False}]},
            {'text': 'Now the bounce. Small, weak candles drift back up into the zone that just broke.', 'show': 24},
            {'text': 'Buyers think the bottom is in, and they jump in here. That is the trap.', 'show': 24,
             'add': [{'type': 'tag', 'i': 22, 'y': 6634, 'text': 'TRAPPED LONGS', 'dir': 'up', 'color': 'purple'}]},
            {'text': 'Price taps the zone and gets rejected. Long wicks on top, no follow through.', 'show': 26,
             'add': [{'type': 'tag', 'i': 24, 'y': 6659, 'text': 'REJECTION', 'dir': 'down', 'color': 'orange'}]},
            {'text': 'Drop to the fifteen minute. Enter short on the rejection, with your stop just above the zone.', 'show': 26,
             'add': [{'type': 'line', 'y': 6640, 'i1': 25, 'label': 'ENTRY', 'color': 'white'},
                     {'type': 'line', 'y': 6663, 'i1': 25, 'label': 'STOP', 'color': 'red', 'at': .5}]},
            {'text': 'Then let it run lower, as those trapped longs are forced to sell.', 'show': 36,
             'add': [{'type': 'line', 'y': 6596, 'i1': 25, 'label': 'TARGET', 'color': 'green'}]},
            {'text': 'Trap the trapped longs. Wait for the rejection, then let the move come to you.', 'show': 36},
        ],
    },
    '02': {
        'num': '02', 'name': '8AM ORB Breakout', 'tags': ['LONG / SHORT', 'AUTOMATED', '15M'], 'narrator': 'london_female',
        'candles': orb(),
        'segments': [
            {'text': 'Setup two: the 8AM Opening Range Breakout.', 'say': 'Setup two: the eight A M opening range breakout.', 'show': 6},
            {'text': 'At 8:00 Eastern, mark the high and the low of the first fifteen minutes.',
             'say': "At eight o'clock Eastern, mark the high and the low of the first fifteen minutes.", 'show': 12,
             'add': [{'type': 'box', 'i1': 6, 'i2': 11, 'y1': 6636, 'y2': 6652, 'label': '8:00 - 8:15 RANGE', 'color': 'orange', 'lpos': 'left'},
                     {'type': 'line', 'y': 6652, 'i1': 6, 'label': 'ORB HIGH', 'color': 'orange', 'at': .6},
                     {'type': 'line', 'y': 6636, 'i1': 6, 'label': 'ORB LOW', 'color': 'purple', 'at': .6}]},
            {'text': 'That is your opening range. Until price leaves it, there is nothing to do.', 'show': 16},
            {'text': 'Now wait for the first clean break. A candle closes above the high, with real body behind it.', 'show': 18,
             'add': [{'type': 'tag', 'i': 17, 'y': 6663, 'text': 'CLEAN BREAK', 'dir': 'down', 'color': 'orange', 'at': .5}]},
            {'text': 'Enter on the confirmation, with your stop back on the other side of the range.', 'show': 18,
             'add': [{'type': 'line', 'y': 6662, 'i1': 17, 'label': 'ENTRY', 'color': 'white'},
                     {'type': 'line', 'y': 6630, 'i1': 17, 'label': 'STOP', 'color': 'red', 'at': .5}]},
            {'text': 'Target a set multiple of your risk, and let the momentum carry it.', 'show': 30,
             'add': [{'type': 'line', 'y': 6686, 'i1': 17, 'label': 'TARGET', 'color': 'green'}]},
            {'text': 'If it breaks the low instead, it is the same plan, flipped short.', 'show': 30},
            {'text': 'One trade a day, disciplined execution. It is the setup behind the automated ORB bot.',
             'say': 'One trade a day, disciplined execution. It is the setup behind the automated O R B bot.', 'show': 30},
        ],
    },
    '03': {
        'num': '03', 'name': 'Liquidity Sweep Reversal', 'tags': ['SMC', '1H / 15M', 'HIGH PROB'], 'narrator': 'us_male',
        'candles': sweep(),
        'segments': [
            {'text': 'Setup three: the Liquidity Sweep Reversal.', 'show': 8},
            {'text': 'Price taps the same low twice. Those are equal lows.', 'show': 14,
             'add': [{'type': 'line', 'y': 6610, 'i1': 0, 'label': 'EQUAL LOWS', 'color': 'purple', 'at': .4}]},
            {'text': 'Every trader can see them, so stop losses pile up just underneath. That is liquidity.', 'show': 17,
             'add': [{'type': 'zone', 'y1': 6603, 'y2': 6609, 'i1': 0, 'label': 'STOPS RESTING HERE', 'color': 'purple', 'lpos': 'left', 'above': False}]},
            {'text': 'Then price spikes through, runs those stops, and snaps right back above the level.', 'show': 18,
             'add': [{'type': 'tag', 'i': 17, 'y': 6601, 'text': 'SWEEP', 'dir': 'up', 'color': 'orange', 'at': .5}]},
            {'text': 'Wait for a candle to close back above. Enter long, with your stop just below the sweep wick.', 'show': 20,
             'add': [{'type': 'line', 'y': 6620, 'i1': 18, 'label': 'ENTRY', 'color': 'white'},
                     {'type': 'line', 'y': 6599, 'i1': 18, 'label': 'STOP', 'color': 'red', 'at': .5}]},
            {'text': 'Those stops were the fuel. Now price reverses hard.', 'show': 32,
             'add': [{'type': 'line', 'y': 6650, 'i1': 18, 'label': 'TARGET', 'color': 'green'}]},
            {'text': 'Mark equal highs and lows on the hourly, and take the entry on the fifteen minute.', 'show': 32},
        ],
    },
    '04': {
        'num': '04', 'name': 'Fair Value Gap Entry', 'tags': ['LONG / SHORT', 'ICT', '15M / 1H'], 'narrator': 'us_male',
        'candles': fvg(),
        'segments': [
            {'text': 'Setup four: the Fair Value Gap Entry.', 'show': 10},
            {'text': 'Look for a strong impulse: three candles, with a big displacement candle in the middle.', 'show': 13,
             'add': [{'type': 'tag', 'i': 11, 'y': 6626, 'text': 'DISPLACEMENT', 'dir': 'up', 'color': 'orange', 'at': .4}]},
            {'text': "Between the first candle's high and the third candle's low, price left a gap. Nothing traded there. That is the fair value gap.", 'show': 13,
             'add': [{'type': 'zone', 'y1': 6630, 'y2': 6638, 'i1': 10, 'label': 'FAIR VALUE GAP', 'color': 'orange', 'lpos': 'right'}]},
            {'text': 'Price usually comes back to rebalance that gap before it continues.', 'show': 21},
            {'text': 'When it retests the gap in the direction of the trend, that is your entry. Stop just below the gap.', 'show': 21,
             'add': [{'type': 'line', 'y': 6636, 'i1': 20, 'label': 'ENTRY', 'color': 'white'},
                     {'type': 'line', 'y': 6627, 'i1': 20, 'label': 'STOP', 'color': 'red', 'at': .5}]},
            {'text': 'Then ride the continuation.', 'show': 32,
             'add': [{'type': 'line', 'y': 6676, 'i1': 20, 'label': 'TARGET', 'color': 'green'}]},
            {'text': 'It works long or short. Read the trend on the hourly, and time the gap on the fifteen minute.', 'show': 32},
        ],
    },
    '05': {
        'num': '05', 'name': 'London Killzone Reversal', 'tags': ['GOLD', 'NQ', 'OVERNIGHT'], 'narrator': 'us_male2',
        'candles': london(),
        'segments': [
            {'text': 'Setup five: the London Killzone Reversal.', 'show': 6},
            {'text': 'Overnight, the Asian session builds a range. Mark its high and its low.', 'show': 14,
             'add': [{'type': 'box', 'i1': 0, 'i2': 13, 'y1': 6632, 'y2': 6652, 'label': 'ASIAN RANGE', 'color': 'purple', 'lpos': 'left'},
                     {'type': 'line', 'y': 6652, 'i1': 0, 'label': 'ASIAN HIGH', 'color': 'purple', 'at': .6},
                     {'type': 'line', 'y': 6632, 'i1': 0, 'label': 'ASIAN LOW', 'color': 'purple', 'at': .6}]},
            {'text': 'Then London opens. From 2 to 5 AM Eastern is the killzone.', 'say': 'Then London opens. From two to five A M Eastern is the killzone.', 'show': 14,
             'add': [{'type': 'badge', 'text': '2-5 AM ET KILLZONE', 'color': 'orange'}]},
            {'text': 'Early in London, price runs above the Asian high and takes the stops sitting there.', 'show': 18,
             'add': [{'type': 'tag', 'i': 17, 'y': 6664, 'text': 'SWEEP', 'dir': 'down', 'color': 'orange', 'at': .6}]},
            {'text': 'But it cannot hold. Price snaps back inside the range. That is the reversal signal.', 'show': 20},
            {'text': 'Enter short back inside the range, stop above the sweep high, and target the Asian low and beyond.', 'show': 32,
             'add': [{'type': 'line', 'y': 6647, 'i1': 19, 'label': 'ENTRY', 'color': 'white'},
                     {'type': 'line', 'y': 6667, 'i1': 19, 'label': 'STOP', 'color': 'red', 'at': .3},
                     {'type': 'line', 'y': 6614, 'i1': 19, 'label': 'TARGET', 'color': 'green', 'at': .6}]},
            {'text': 'It works the same in reverse at the lows. A favorite on gold and Nasdaq overnight.', 'show': 32},
        ],
    },
    '06': {
        'num': '06', 'name': 'Supply Zone Retest', 'tags': ['SHORT', 'S&D', '4H / 1H'], 'narrator': 'us_male2',
        'candles': supply(),
        'segments': [
            {'text': 'Setup six: the Supply Zone Retest.', 'show': 6},
            {'text': 'Price rallies, stalls for a few candles, then sellers take over and it drops hard.', 'show': 16},
            {'text': 'That stall before the drop is the supply zone. Sellers left orders there they never filled.', 'show': 16,
             'add': [{'type': 'zone', 'y1': 6636, 'y2': 6646, 'i1': 6, 'label': 'SUPPLY ZONE', 'color': 'orange', 'lpos': 'left'}]},
            {'text': 'Later, price climbs back up into that zone.', 'show': 26,
             'add': [{'type': 'tag', 'i': 23, 'y': 6624, 'text': 'LATE BUYERS', 'dir': 'up', 'color': 'purple', 'at': .5}]},
            {'text': 'Sellers reload right where they left off, and buyers who missed the first move get trapped again.', 'show': 28,
             'add': [{'type': 'tag', 'i': 26, 'y': 6644, 'text': 'SELLERS RELOAD', 'dir': 'down', 'color': 'orange', 'at': .3}]},
            {'text': 'Short the retest on the hourly, stop above the zone, and target the last low.', 'show': 38,
             'add': [{'type': 'line', 'y': 6634, 'i1': 27, 'label': 'ENTRY', 'color': 'white'},
                     {'type': 'line', 'y': 6649, 'i1': 27, 'label': 'STOP', 'color': 'red', 'at': .3},
                     {'type': 'line', 'y': 6602, 'i1': 27, 'label': 'TARGET', 'color': 'green', 'at': .6}]},
            {'text': 'Mark the zone on the four hour, then let price come back to you.', 'show': 38},
        ],
    },
    '07': {
        'num': '07', 'name': 'Silver Bullet', 'tags': ['ICT', '10AM KZ', '5M / 15M'], 'narrator': 'us_female',
        'candles': silver(),
        'segments': [
            {'text': 'Setup seven: the Silver Bullet.', 'show': 8},
            {'text': 'It only happens in one window: 10 to 11 AM, Eastern time.', 'say': 'It only happens in one window: ten to eleven A M, Eastern time.', 'show': 8,
             'add': [{'type': 'box', 'i1': 8, 'i2': 27, 'y1': 6612, 'y2': 6676, 'label': '10 - 11 AM ET', 'color': 'purple', 'lpos': 'right'},
                     {'type': 'line', 'y': 6660, 'i1': 0, 'label': 'MORNING HIGH', 'color': 'orange', 'at': .6},
                     {'type': 'line', 'y': 6632, 'i1': 0, 'label': 'MORNING LOW', 'color': 'purple', 'at': .7}]},
            {'text': 'First, price sweeps liquidity. Here, it runs just above the morning high.', 'show': 9.6,
             'add': [{'type': 'tag', 'i': 8, 'y': 6664, 'text': 'SWEEP', 'dir': 'down', 'color': 'orange', 'at': .5}]},
            {'text': 'Then comes displacement: a fast move down that leaves a fair value gap behind.', 'show': 12,
             'add': [{'type': 'zone', 'y1': 6643, 'y2': 6650, 'i1': 9, 'label': 'FAIR VALUE GAP', 'color': 'purple', 'lpos': 'right', 'at': .5}]},
            {'text': 'Wait for price to pull back into the gap.', 'show': 17},
            {'text': 'Enter short in the gap, stop above the sweep high, and target the liquidity below the morning low.', 'show': 17,
             'add': [{'type': 'line', 'y': 6645, 'i1': 16, 'label': 'ENTRY', 'color': 'white'},
                     {'type': 'line', 'y': 6666, 'i1': 16, 'label': 'STOP', 'color': 'red', 'at': .3},
                     {'type': 'line', 'y': 6622, 'i1': 16, 'label': 'TARGET', 'color': 'green', 'at': .6}]},
            {'text': 'Sweep, displacement, gap, entry. All inside one hour.', 'show': 28},
            {'text': 'The trade that changed everything.', 'show': 28},
        ],
    },
    '08': {
        'num': '08', 'name': 'The Strat - Rob Smith', 'tags': ['THE STRAT', 'MULTI-TF', 'PRICE ACTION'], 'narrator': 'us_female',
        'candles': strat(),
        'segments': [
            {'text': 'Setup eight: The Strat, by Rob Smith.', 'show': 1},
            {'text': 'The Strat labels every candle by how it relates to the one before it. No indicators.', 'show': 4,
             'add': [{'type': 'mark', 'i': k, 'y': [6659, 6653, 6647][k - 1], 'text': '2D', 'color': 'purple', 'at': .4 + k * .12} for k in (1, 2, 3)]},
            {'text': 'A 2 breaks one side of the previous candle. 2 down breaks the low, 2 up breaks the high.',
             'say': 'A two breaks one side of the previous candle. Two down breaks the low. Two up breaks the high.', 'show': 4},
            {'text': 'A 3 is an outside bar. It takes out both the high and the low.', 'say': 'A three is an outside bar. It takes out both the high and the low.', 'show': 5,
             'add': [{'type': 'mark', 'i': 4, 'y': 6650, 'text': '3', 'color': 'orange', 'at': .3}]},
            {'text': 'A 1 is an inside bar. It stays inside the previous range. Here, after a 2 down, we get a 1.',
             'say': 'A one is an inside bar. It stays inside the previous range. Here, after a two down, we get a one.', 'show': 7,
             'add': [{'type': 'mark', 'i': 5, 'y': 6637, 'text': '2D', 'color': 'purple', 'at': .5},
                     {'type': 'mark', 'i': 6, 'y': 6635, 'text': '1', 'color': 'white', 'at': .8}]},
            {'text': 'When the next candle breaks above that inside bar, it becomes a 2 up. That is a 2-1-2 reversal, and the trigger.',
             'say': 'When the next candle breaks above that inside bar, it becomes a two up. That is a two, one, two reversal, and the trigger.', 'show': 8,
             'add': [{'type': 'mark', 'i': 7, 'y': 6644, 'text': '2U', 'color': 'orange', 'at': .4},
                     {'type': 'line', 'y': 6631, 'i1': 6, 'label': 'ENTRY', 'color': 'white', 'at': .5},
                     {'type': 'line', 'y': 6624.5, 'i1': 6, 'label': 'STOP', 'color': 'red', 'at': .7}]},
            {'text': 'Then check timeframe continuity. When the higher timeframes point up too, the trade has the wind at its back.', 'show': 8,
             'add': [{'type': 'badge', 'text': 'FTFC: 1H UP  4H UP  DAY UP', 'color': 'green'}]},
            {'text': 'Then let it run.', 'show': 14,
             'add': [{'type': 'line', 'y': 6660, 'i1': 7, 'label': 'TARGET', 'color': 'green'}]},
        ],
    },
    '09': {
        'num': '09', 'name': 'Order Block Entry', 'tags': ['ICT', '4H / 15M', 'HIGH PROB'], 'narrator': 'us_female',
        'candles': order_block(),
        'segments': [
            {'text': 'Setup nine: the Order Block Entry.', 'show': 9},
            {'text': 'Price is moving down, then suddenly explodes higher.', 'show': 12},
            {'text': 'Find the last opposing candle before that impulse. Here, the last down candle. That is the order block.', 'show': 12,
             'add': [{'type': 'zone', 'y1': 6624, 'y2': 6636, 'i1': 9, 'label': 'ORDER BLOCK', 'color': 'orange', 'lpos': 'left', 'above': False}]},
            {'text': 'This is where institutions loaded up. They leave their fingerprints here.', 'show': 12},
            {'text': 'Look for confluence. The impulse also left a fair value gap right on top of it.', 'show': 12,
             'add': [{'type': 'zone', 'y1': 6636, 'y2': 6640, 'i1': 9, 'label': 'FVG', 'color': 'purple', 'lpos': 'right'}]},
            {'text': 'Confirm the four hour bias is bullish. Then, on the fifteen minute, wait for price to return to the block.', 'show': 19,
             'add': [{'type': 'badge', 'text': '4H BIAS: BULLISH', 'color': 'green'}]},
            {'text': 'Enter on the retest, stop below the order block, and ride the move.', 'show': 31,
             'add': [{'type': 'line', 'y': 6637, 'i1': 18, 'label': 'ENTRY', 'color': 'white'},
                     {'type': 'line', 'y': 6621, 'i1': 18, 'label': 'STOP', 'color': 'red', 'at': .3},
                     {'type': 'line', 'y': 6678, 'i1': 18, 'label': 'TARGET', 'color': 'green', 'at': .6}]},
        ],
    },
}
