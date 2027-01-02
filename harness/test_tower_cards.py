"""Compare the amounts printed on tower cards with the stats behind them."""
import csv
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def table(name):
    with (ROOT / 'data' / f'{name}.csv').open(encoding='utf-8-sig', newline='') as file:
        return {row['Name']: row for row in csv.DictReader(file)}


class TowerCards(unittest.TestCase):
    def test_printed_amounts(self):
        stats = table('tower_stats')
        rules = table('rules')
        cards = table('tower_upgrades')

        # These are absolute amounts in Set rows, except the two crowd triggers
        # and the kick distance, which live in the tower actions.
        amounts = {
            'WaterCannon_Flood_6': ['RoadFloodEvery'],
            'Freezer_Blizzard_4': ['SnowmanHolds'],
            'Freezer_Blizzard_6': ['IceAgeSeconds'],
            'GiantFan_Tailwind_1': ['BoostEvery'],
            'GiantFan_Tailwind_6': ['FlySeconds'],
            'LightningTower_Storm_6': [9],
            'Decoy_Superstar_5': ['LureXpChance%'],
            'Whirlpool_Plughole_3': ['FlushBelow%'],
            'Whirlpool_Plughole_5': ['FlushBelow%'],
            'Whirlpool_Plughole_6': ['RoyalBack', float(rules['RoyalFlushRest']['Value']) / 60],
            'RampTower_StuntShow_2': ['TrickSeconds'],
            'RampTower_Kickboxer_6': [60],
            'Lighthouse_Lookout_5': ['HornSkip'],
            'LifeguardPost_Rescue_4': [100 * (1 - float(stats['LifeguardPost_Rescue_4_AllyDamageTaken']['Value']))],
            'LifeguardPost_Rescue_6': ['RescueWaves'],
            'MaxVolume_BigTalk_6': [9],
            'MaxVolume_Audiobook_2': ['TapeFireRate%'],
            'UrchinNursery_Playtime_6': ['SchoolEvery'],
            'ShirtCannon_TeamSpirit_2': ['TeamSeconds'],
            'ShirtCannon_StarSigning_2': ['TeamSeconds'],
            'Signpost_ScenicRoute_6': ['KnotEvery'],
            'Bank_Savings_6': ['DividendMost'],
            'Bank_LoanShark_2': ['CreditMost'],
            'Bank_LoanShark_4': ['CreditMost'],
            'Bank_LoanShark_6': ['TakeEvery', 'TakeShare%', 'TakeBossShare%'],
        }
        for name, row in cards.items():
            with self.subTest(card=name):
                printed = re.findall(r'\d+(?:\.\d+)?%?', row['What'])
                expected = []
                for field in amounts.get(name, []):
                    if isinstance(field, str):
                        stat = stats[name + '_' + field.rstrip('%')]
                        self.assertEqual(stat['Op'], 'Set')
                        value = float(stat['Value'])
                        expected.append(f'{100 * value:g}%' if field.endswith('%') else f'{value:g}')
                    else:
                        expected.append(f'{field:g}%' if name == 'LifeguardPost_Rescue_4' else f'{field:g}')
                self.assertEqual(printed, expected)
        self.assertLessEqual(amounts.keys(), cards.keys())
        self.assertEqual(float(stats['GiantFan_Tailwind_1_BoostFill']['Value']), .5)
        self.assertEqual(float(stats['LightningTower_Storm_5_CloudCount']['Value']), 3)
        self.assertEqual(float(stats['Whirlpool_SpinCycle_6_MaelstromDamageTaken']['Value']), 2)
        self.assertEqual(float(stats['ShirtCannon_TeamSpirit_6_HomeShirts']['Value']), 12)

    def test_merge_promises(self):
        merges = table('merged_towers')
        wash = merges['CarWash']
        self.assertEqual(float(wash['BoostFill']), 1)
        self.assertIn(f"{wash['Every']} seconds", wash['What'])
        self.assertEqual(merges['EelOfFortune']['OnlyWet'], 'True')
        for name in ('SlushieMachine', 'Frankenfridge', 'CarWash', 'SpeedTrap'):
            self.assertEqual(merges[name]['WholeRoad'], 'True', name)
