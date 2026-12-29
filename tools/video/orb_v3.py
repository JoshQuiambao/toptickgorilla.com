"""8AM ORB with volume: big volume on the break, light volume on the way back to the middle, entry on the mid retest after 9:30."""
from engine import build
from setups import chain

HI, LO = 6652.0, 6636.0
MID = (HI + LO) / 2          # 6644
STOP = LO - 1.0              # just past the low wick
TGT = MID + 2 * (MID - STOP) # 2R = 6662
BRK, BELL, RT = 17, 23, 24   # break candle, last candle before 9:30, retest candle

def candles():
    c = build(6641, [(6, 6643, 1.4)], seed=21)                                            # 0-5 premarket
    c += [[6643, 6646, 6641, 6645], [6645, 6652, 6644, 6650], [6650, 6651, 6643, 6644],    # 6-11 the 8:00-8:15 range
          [6644, 6645, 6636, 6638], [6638, 6642, 6637, 6641], [6641, 6647, 6640, 6646]]
    c += [[6646, 6649, 6643, 6647], [6647, 6648, 6641.5, 6642.5], [6642.5, 6647, 6641.5, 6646],   # 12-16 chop inside
          [6646, 6650, 6645, 6649], [6649, 6651, 6646.5, 6650.5]]
    c += [[6650.5, 6656, 6650, 6655.5], [6655.5, 6659, 6654.5, 6658]]                      # 17-18 break of the high
    c += [[6658, 6658.5, 6654.5, 6655], [6655, 6655.75, 6652, 6652.5], [6652.5, 6653.5, 6650, 6650.5],   # 19-23 slow drift back
          [6650.5, 6651.25, 6648, 6648.5], [6648.5, 6649.5, 6646, 6646.5]]
    c += [[6646.5, 6649.5, 6644, 6649]]                                                    # 24 the retest, after the bell
    c += build(6649, [(4, 6655, 1.1), (2, 6652.5, .7), (5, 6661, 1.1)], seed=22)           # 25-35 run to target
    c = chain(c); c[34][1] = max(c[34][1], TGT + .5)
    return c

c = candles()
VOL = [5, 4, 6, 4, 5, 5, 11, 14, 12, 13, 9, 9, 10, 8, 7, 8, 9, 34, 27, 14, 11, 9, 7, 6, 46, 42, 38, 40, 33, 26, 24, 31, 34, 33, 36, 32]
assert max(k[1] for k in c[6:12]) == HI and min(k[2] for k in c[6:12]) == LO
assert all(LO < k[2] and k[1] < HI for k in c[12:BRK]), 'chop stays inside the range'
assert c[BRK][1] > HI and all(k[2] > MID for k in c[BRK:RT]) and c[RT][2] <= MID, 'first touch of the middle is the retest'
assert all(k[2] > STOP for k in c[RT:]) and any(k[1] >= TGT for k in c[RT:])
assert min(VOL[BRK:BRK + 2]) > 2 * max(VOL[12:BRK]) and VOL[19:24] == sorted(VOL[19:24], reverse=True)

setup = {
    'num': '', 'name': '8AM ORB + Volume', 'tags': ['LONG / SHORT', '15M · 1M', 'AFTER 9:30'], 'narrator': 'london_female',
    'candles': c, 'volume': VOL,
    'segments': [
        {'text': 'The 8AM Opening Range Breakout. My personal favorite.', 'say': 'The eight A M opening range breakout. My personal favorite.', 'show': 6},
        {'text': 'On the 15-minute, the 8:00 to 8:15 candle is your range. Mark its high, its low, and the middle.',
         'say': "On the fifteen minute, the eight o'clock to eight fifteen candle is your range. Mark its high, its low, and the middle.", 'show': 12,
         'add': [{'type': 'badge', 'text': '15M · THE RANGE', 'color': 'purple'},
                 {'type': 'box', 'i1': 6, 'i2': 11, 'y1': LO, 'y2': HI, 'label': '8:00 - 8:15 15M CANDLE', 'color': 'orange', 'lpos': 'left'},
                 {'type': 'line', 'y': HI, 'i1': 6, 'label': 'RANGE HIGH', 'color': 'orange', 'at': .6},
                 {'type': 'line', 'y': LO, 'i1': 6, 'label': 'RANGE LOW', 'color': 'orange', 'at': .72, 'id': 'low'},
                 {'type': 'line', 'y': MID, 'i1': 6, 'label': 'MIDDLE', 'color': 'white', 'at': .86}]},
        {'text': 'The middle is your entry. Now drop to the 1-minute and wait for a break of the high or the low.',
         'say': 'The middle is your entry. Now drop to the one minute, and wait for a break of the high, or the low.', 'show': 17,
         'add': [{'type': 'badge', 'text': '1M · WAIT FOR THE BREAK', 'color': 'orange', 'at': .3}]},
        {'text': 'When it breaks, look at the volume. You want it bigger than the candles before it. That shows real interest in the move.', 'show': 19,
         'add': [{'type': 'badge', 'text': 'BREAK · BIG VOLUME', 'color': 'purple'},
                 {'type': 'tag', 'i': BRK, 'y': 6659.5, 'text': 'BREAK OF THE HIGH', 'dir': 'down', 'color': 'orange', 'at': .1, 'id': 'brk'},
                 {'type': 'vol', 'i1': 17, 'i2': 18, 'text': 'BIG VOLUME', 'color': 'purple', 'at': .4}]},
        {'text': "Don't chase it. Let price come back to the middle.", 'show': 21},
        {'text': "On the way back, you want volume to dry up. Small candles, light volume. The other side isn't really fighting.", 'show': 24,
         'add': [{'type': 'badge', 'text': 'PULLBACK · LIGHT VOLUME', 'color': 'green'},
                 {'type': 'vol', 'i1': 19, 'i2': 23, 'text': 'DRYING UP', 'color': 'green', 'at': .25, 'id': 'dry'}]},
        {'text': 'If it comes back on heavy volume, be careful. That break may be failing.', 'show': 24, 'drop': ['dry'],
         'add': [{'type': 'badge', 'text': 'HEAVY VOLUME BACK · CAREFUL', 'color': 'red'},
                 {'type': 'ghost', 'i1': 19, 'v': [30, 34, 37, 41, 44], 'color': 'red', 'at': .15, 'id': 'ghost'}]},
        {'text': "Entries only count at or after the 9:30 New York bell. Volume always jumps at the open, so don't compare it to the premarket.",
         'say': "Entries only count at, or after, the nine thirty New York bell. Volume always jumps at the open, so don't compare it to the premarket.", 'show': 24, 'drop': ['ghost', 'brk'],
         'add': [{'type': 'badge', 'text': '9:30 BELL · ENTRIES LIVE', 'color': 'orange'},
                 {'type': 'zone', 'i1': 12, 'i2': BELL, 'y1': 6633.5, 'y2': 6660.5, 'label': 'BEFORE THE 9:30 BELL · NO ENTRIES', 'color': 'muted', 'lpos': 'left'}]},
        {'text': "When it retests the middle, that's your entry. Long here, because the high broke.", 'show': 25,
         'add': [{'type': 'badge', 'text': '1M · ENTRY ON THE MID RETEST', 'color': 'green'},
                 {'type': 'tag', 'i': RT, 'y': MID - .4, 'text': 'ENTRY: MID RETEST', 'dir': 'up', 'color': 'green', 'at': .3}]},
        {'text': 'Your stop goes past the other side of the range. Target two times your risk.', 'show': 36, 'drop': ['low'],
         'add': [{'type': 'line', 'y': STOP, 'i1': RT, 'label': 'STOP · PAST THE WICK', 'color': 'red', 'at': .15},
                 {'type': 'line', 'y': TGT, 'i1': RT, 'label': 'TARGET · 2R', 'color': 'green', 'at': .6}]},
        {'text': "If the low breaks first, it's the same plan, flipped short.", 'show': 36},
        {'text': "And if both sides break before you're in, there's no trade that day.", 'show': 36},
        {'text': "Volume won't make every trade a winner. It helps you judge the break. Manage your risk.", 'show': 36},
    ],
}
