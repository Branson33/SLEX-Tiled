"""Synthetic new arrivals, protected identities and silhouette regressions.

Run from Source with python3 -B tiles/monster/test_auto13.py.
Pass Audit/art.json to compare to the full previous release as well.
"""
from copy import deepcopy
from pathlib import Path
import json
from random import Random
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from monster import audit, auto13, facts, guide, review68

EMPTY = [['ASCII', '']]


def plan(name, family='ant', **data):
    m = dict(slot=99, family=family, name=name, flags=[], size=2, color=15,
             level=6, ac=5, speed=12, mr=0, weight=20, attacks=[], sound='MS_SILENT',
             generation=[], resists=[], conveys=[], note='', status='Missing',
             tile=0, key=facts.digest(['monster', family, name]))
    m.update(data)
    guide.enrich(m, {}, {}, {}, EMPTY)
    return m


def newcomers():
    return [
        plan('grey and red scarab','ant', color=1),
        plan('police wolfhound', 'dog'),
        plan('walking orc', 'orc'),
        plan('violet researcher', 'gnome'),
        plan('rainbow revenant', 'zombie'),
        plan('ash-spitting lich', 'lich'),
        plan('winged ember drake', 'dragon', size=4, color=9,
             attacks=[['AT_BREA', 'AD_FIRE', 3, 9]], flags=['M1_FLY']),
        plan('azure clockwork sentry', 'golem'),
        plan('goobgorf shlig', 'grue'),
        plan('eyeless acrid jelly', 'jelly', flags=['M1_NOEYES','M1_NOLIMBS']),
        plan('static turret', 'turret')
    ]


class NewMonsters(unittest.TestCase):
    @staticmethod
    def named():
        rows = [
            plan('new guardian', generation=['G_UNIQ']),
            plan('specific one', flags=['M2_PNAME']),
            plan('frostblood', sound='MS_BOSS'),
            plan('minor foe', sound='MS_NEMESIS'),
            plan('gate keeper', sound='MS_LEADER'),
            plan('champion', sound='MS_RIDER'),
            plan('wolf', note='mini-boss'),
            plan('foe', note='quest boss'),
            plan('legacy guardian'), plan('Dawn Wolf'),
            plan('subboss of the deep'), plan('deep miniboss'),
            plan('classified', sound='MS_SPOILER'),
            plan('fire ant'),  # old Heritage entry, despite missing flags
            plan('sealed portrait', status='Blocked'),
            plan('corrupt fixture', flags=['M1_0x00000400']),
        ]
        return rows + [plan('Azrael','archfiend',generation=['G_UNIQ']),plan('Thorn','nemese'),plan('iron tail','worm_tail')]
    def test_named(self):
        rows=self.named()
        with patch.object(auto13, '_select', side_effect=AssertionError('selected a protected identity')):
            result = auto13.generate(rows, EMPTY)
        self.assertEqual(len(result), len(rows))
        self.assertTrue(all(r['pixels'] and not r['reason'] for r in result.values()))
        self.assertFalse(auto13.protected(plan('embossed warrior')))

    def test_reordering(self):
        rows = newcomers()
        old = deepcopy(rows)
        drawings = auto13.generate(rows, EMPTY)
        self.assertEqual(rows, old)
        move = [dict(r, slot=i) for i,r in enumerate(rows[::-1])]
        self.assertEqual(drawings, auto13.generate(move, EMPTY))
        self.assertEqual({m['phase'] for m in rows}, set(range(1,7)))
        for i,m in enumerate(rows):
            chosen = drawings[m['key']]
            p = chosen['pixels']
            self.assertTrue(p and chosen['note'] and not chosen['reason'], (m['name'], chosen))
            self.assertTrue(review68.ink(m, p))
            self.assertEqual(auto13._outline(p), review68.clean_mask(p))
            for other in rows[:i]:
                existing = drawings[other['key']]['pixels']
                score = max(audit.nearest(side, auto13._outline(p)) for side in auto13._outline(existing))
                self.assertLess(round(score*1000), 920)
        self.assertTrue({'Q','D'} <= set(drawings[rows[0]['key']]['pixels']))
        for m,wrong in zip(rows[1:5], ['frost', 'crown', 'archer', 'bow']):
            self.assertNotRegex(drawings[m['key']]['note'].lower(), r'\b'+wrong+r'\b')

    def test_bounded_rejection(self):
        m = newcomers()[0]
        p = auto13.generate([m], EMPTY)[m['key']]['pixels']
        recolor = p.replace('D','B')
        flip = ''.join(recolor[i:i+16][::-1] for i in range(0,256,16))
        with patch.object(auto13, '_draw', return_value=(flip, 'Reused', 100)) as attempt:
            choice = auto13.generate([m], EMPTY + [['existing', p]])[m['key']]
            self.assertEqual(attempt.call_count, 192)
            self.assertIsNotNone(choice['pixels'])
            self.assertFalse(choice['reason'])
        with self.assertRaises(ValueError):
            auto13.generate([m,m], EMPTY)

    def test_shapes(self):
        for i in range(16):
            for j in range(16):
                p = 'M' * (16*i+j) + 'A'
                p = p.ljust(256, 'M')
                self.assertEqual(auto13._outline(p), review68.clean_mask(p))


if __name__ == '__main__':
    if len(sys.argv) == 2 and sys.argv[1].endswith('.json'):
        art = json.loads(Path(sys.argv.pop()).read_text('utf8'))
        rows = newcomers()+NewMonsters.named()
        for _, p in Random(13).sample(art[1:], min(4096,len(art)-1)):
            if auto13._outline(p) != review68.clean_mask(p):
                raise AssertionError('Outline index differs from the independent full scan')
        rows.extend(plan('wandering silver ' + family, family)
                    for family, phase in guide.FAMILY.items() if phase < 7)
        records = auto13.generate(rows, art)
        for m in rows:
            choice = records[m['key']]
            if not choice['pixels']:
                raise ValueError((m['name'], choice))
            if not review68.ink(m, choice['pixels']) or (choice['overlap'] or 0) >= 920:
                raise ValueError((m['name'], choice))
            if not m['name'].startswith('wandering silver '):
                print(m['name'], choice['note'])
        print('PASS', len(rows), 'new designs including bosses against', len(art)-1, 'prior tiles')
    unittest.main()
