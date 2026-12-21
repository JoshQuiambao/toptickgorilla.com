"""Setup 02 v2: the 8AM ORB as actually traded: 15m range, 5m middle, 1m break, entry on the mid retest."""
import sys
from engine import build, render
from setups import chain, SETUPS

HI, LO = 6652.0, 6636.0
MID = (HI + LO) / 2          # 6644
STOP = LO - 1.0              # just past the low wick
TGT = MID + 2 * (MID - STOP) # 2R = 6662

def orb2():
    c = build(6641, [(6, 6643, 1.4)], seed=21)                               # 0-5 premarket
    c += [[6643, 6646, 6641, 6645], [6645, 6652, 6644, 6650], [6650, 6651, 6643, 6644],   # 6-11 the 8:00-8:15 range
          [6644, 6645, 6636, 6638], [6638, 6642, 6637, 6641], [6641, 6647, 6640, 6646]]
    c += [[6646, 6649, 6643, 6647], [6647, 6648, 6641.5, 6642.5], [6642.5, 6647, 6641.5, 6646],   # 12-16 chop inside
          [6646, 6650, 6645, 6649], [6649, 6651, 6646.5, 6650.5]]
    c += [[6650.5, 6656, 6650, 6655.5], [6655.5, 6658, 6654, 6656.5]]          # 17-18 break of the high
    c += [[6656.5, 6657, 6651, 6652], [6652, 6653, 6647.5, 6648.5],              # 19-22 pull back to the middle
          [6648.5, 6649.5, 6645.5, 6646.5], [6646.5, 6648.5, 6644, 6648]]
    c += build(6648, [(5, 6654, 1.2), (2, 6651, 0.8), (5, 6661, 1.2)], seed=22) # 23-34 run to target
    c = chain(c)
    c[33][1] = max(c[33][1], TGT + 0.5)
    return c

c = orb2()
assert max(k[1] for k in c[6:12]) == HI and min(k[2] for k in c[6:12]) == LO
assert all(LO < k[2] and k[1] < HI for k in c[12:17]), 'chop must stay inside the range'
brk = next(i for i in range(12, len(c)) if c[i][1] > HI); assert brk == 17
assert all(k[2] > MID for k in c[brk:22]), 'no touch of the middle before the retest'
assert c[22][2] <= MID
assert all(k[2] > STOP for k in c[22:]), 'stop never hit'
hit = next(i for i in range(23, len(c)) if c[i][1] >= TGT); print('candles', len(c), 'target hit at', hit)

setup = {
    'num': '02', 'name': '8AM ORB Breakout', 'tags': ['LONG / SHORT', '15M · 5M · 1M', 'AFTER 9:30'], 'narrator': 'london_female',
    'candles': c,
    'segments': [
        {'text': 'Setup two: the 8AM Opening Range Breakout.', 'say': 'Setup two: the eight A M opening range breakout.', 'show': 6},
        {'text': 'On the 15-minute, the 8:00 to 8:15 candle is your range. Mark its high and low, wicks included.',
         'say': "On the fifteen minute chart, the eight o'clock to eight fifteen candle is your range. Mark its high and low, wicks included.", 'show': 12,
         'add': [{'type': 'badge', 'text': '15M · THE RANGE', 'color': 'purple'},
                 {'type': 'box', 'i1': 6, 'i2': 11, 'y1': LO, 'y2': HI, 'label': '8:00 - 8:15 15M CANDLE', 'color': 'orange', 'lpos': 'left'},
                 {'type': 'line', 'y': HI, 'i1': 6, 'label': 'RANGE HIGH', 'color': 'orange', 'at': .55},
                 {'type': 'line', 'y': LO, 'i1': 6, 'label': 'RANGE LOW', 'color': 'purple', 'at': .65, 'id': 'low'}]},
        {'text': 'Drop to the 5-minute and mark the middle of that range. That is your entry level.',
         'say': 'Drop to the five minute chart, and mark the middle of that range. That is your entry level.', 'show': 14,
         'add': [{'type': 'badge', 'text': '5M · MARK THE MIDDLE', 'color': 'white'},
                 {'type': 'line', 'y': MID, 'i1': 6, 'label': 'MIDDLE', 'color': 'white', 'at': .4}]},
        {'text': 'Zoom into the 1-minute and wait for a break of the high or the low.',
         'say': 'Now zoom into the one minute, and wait for a break of the high, or the low.', 'show': 18,
         'add': [{'type': 'badge', 'text': '1M · WAIT FOR THE BREAK', 'color': 'orange'},
                 {'type': 'tag', 'i': 17, 'y': 6658.5, 'text': 'BREAK OF THE HIGH', 'dir': 'down', 'color': 'orange', 'at': .7}]},
        {'text': 'Entries only trigger at or after the 9:30 New York bell. Before that, you wait.',
         'say': 'Entries only trigger at, or after, the nine thirty New York bell. Before that, you wait.', 'show': 20,
         'add': [{'type': 'badge', 'text': '9:30 BELL · ENTRIES LIVE', 'color': 'orange', 'at': .5},
                 {'type': 'zone', 'i1': 12, 'i2': 19, 'y1': 6633.5, 'y2': 6660, 'label': 'BEFORE THE 9:30 BELL · NO ENTRIES', 'color': 'muted', 'lpos': 'right', 'above': False}]},
        {'text': "Don't chase the break. It tells you the side. Let price come back to the middle.", 'show': 22},
        {'text': 'When it retests the middle, that is your entry. Long here, because the high broke.', 'show': 22,
         'add': [{'type': 'badge', 'text': '1M · ENTRY ON THE MID RETEST', 'color': 'green'},
                 {'type': 'tag', 'i': 22, 'y': MID - 0.4, 'text': 'ENTRY: MID RETEST', 'dir': 'up', 'color': 'green', 'at': .3}]},
        {'text': 'Stop goes just past the 15-minute wick, on the other side of the range.',
         'say': 'Your stop goes just past the wick of the fifteen minute candle, on the other side of the range.', 'show': 23, 'drop': ['low'],
         'add': [{'type': 'line', 'y': STOP, 'i1': 22, 'label': 'STOP · PAST THE WICK', 'color': 'red', 'at': .3}]},
        {'text': 'Target two times your risk, and let it run.', 'show': 35,
         'add': [{'type': 'line', 'y': TGT, 'i1': 22, 'label': 'TARGET · 2R', 'color': 'green', 'at': .1}]},
        {'text': "If the low breaks instead, it's the same plan flipped short: retest of the middle, stop above the high wick.", 'show': 35},
        {'text': "And if price breaks both the high and the low of the 8:00 candle before you're in, there's no trade that day.",
         'say': "And if price breaks both the high and the low of the eight o'clock candle before you're in, there's no trade that day.", 'show': 35},
        {'text': 'One trade a day, disciplined execution. It is the setup behind the automated ORB bot.',
         'say': 'One trade a day, disciplined execution. It is the setup behind the automated O R B bot.', 'show': 35},
    ],
}
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'out/setup-02.mp4'
    render(setup, out); print('done', out)
