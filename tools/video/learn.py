import sys
from engine import build, render

def mag7():
    c = build(25000, [(14, 25040, 6)], seed=31)
    c += build(c[-1][3], [(3, 25044, 3)], seed=32)
    p = c[-1][3]
    c.append([p, 25152, p - 3, 25141])
    c += build(25141, [(6, 25132, 5), (6, 25182, 6)], seed=33)
    for k in range(18, len(c)): c[k][2] = max(c[k][2], 25118)
    return c

LEARN = {'L01': {
    'num': 'LEARN 01', 'name': 'Why the Mag 7 Move NQ', 'tags': ['CORRELATIONS', 'NQ', 'MAG 7'], 'narrator': 'london_female',
    'candles': mag7(),
    'segments': [
        {'text': 'Why the Mag 7 move NQ.', 'say': 'Why the Mag Seven move N Q.', 'show': 6},
        {'text': 'NQ tracks the Nasdaq-100: one hundred companies, weighted by size. The biggest ones count the most.',
         'say': 'N Q tracks the Nasdaq one hundred. One hundred companies, weighted by size. The biggest ones count the most.', 'show': 10},
        {'text': 'Seven of them, the Magnificent 7, carry roughly 40% of the whole index.',
         'say': 'Seven of them, the Magnificent Seven, carry roughly forty percent of the whole index.', 'show': 13,
         'add': [{'type': 'badge', 'text': 'MAG 7 ≈ 40% OF NQ', 'color': 'orange'}]},
        {'text': 'At 4:00 PM the stock market closes. But one of the seven reports earnings right after.',
         'say': "At four P M, the stock market closes. But one of the seven reports earnings right after.", 'show': 16,
         'add': [{'type': 'line', 'y': 25040, 'i1': 13, 'label': '4:00 PM CLOSE', 'color': 'purple'}]},
        {'text': 'Say that company is 8% of the index, and its stock jumps 5%.',
         'say': 'Say that company is eight percent of the index, and its stock jumps five percent.', 'show': 18,
         'add': [{'type': 'tag', 'i': 17, 'y': 25152, 'text': 'EARNINGS', 'dir': 'down', 'color': 'orange', 'at': .4}]},
        {'text': '8% × 5% = 0.4% on the index. With NQ at 25,000, that is about 100 points.',
         'say': 'Eight percent, times five percent, is zero point four percent on the index. With N Q at twenty five thousand, that is about one hundred points.', 'show': 18,
         'add': [{'type': 'zone', 'y1': 25040, 'y2': 25140, 'i1': 17, 'label': '+100 PTS', 'color': 'orange', 'lpos': 'left', 'above': False}]},
        {'text': '100 points is $2,000 per NQ contract, and $200 per micro. From one stock, overnight.',
         'say': 'One hundred points is two thousand dollars per N Q contract, and two hundred per micro. From one stock, overnight.', 'show': 24,
         'add': [{'type': 'badge', 'text': '100 PTS = $2,000 / NQ · $200 / MNQ', 'color': 'green'}]},
        {'text': 'So before the open, scan the seven. Most of them green? NQ longs have a tailwind.',
         'say': 'So before the open, scan the seven. Most of them green? N Q longs have a tailwind.', 'show': 30},
        {'text': 'But if NQ keeps climbing while its leaders fade, be careful. That rally is running on fumes.',
         'say': 'But if N Q keeps climbing while its leaders fade, be careful. That rally is running on fumes.', 'show': 30},
    ]}}

from learn2 import MORE
LEARN.update(MORE)

if __name__ == '__main__':
    print(render(LEARN[sys.argv[1]], sys.argv[2]))
