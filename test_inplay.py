from copy import deepcopy
from datetime import UTC, datetime, timedelta
from unittest import TestCase
from unittest.mock import patch

import numpy as np
import inplay
from models import _score_probs


class InPlay(TestCase):
    def setUp(self):
        self.start = datetime(2026, 8, 25, 19, tzinfo=UTC)
        self.match = dict(
            league="Bundesliga", date="2026-08-25", id="fixture",
            home="Home FC", away="Away", models={"Poisson": _score_probs(1.3, 1.1, 0)},
            kind="live", sourceID=7, recorded=(self.start-timedelta(days=1)).isoformat(),
            kickoff=self.start.isoformat(), trainedThrough="2026-08-21",
        )
        self.game = dict(
            matchIsFinished=False, matchDateTimeUTC=self.start.isoformat(),
            team1=dict(teamName="Home"), team2=dict(teamName="Away"), matchID=7,
            goals=[dict(matchMinute=20, scoreTeam1=1, scoreTeam2=0)], matchResults=[],
        )

    def test_pre_match_and_late_lead(self):
        r = [[1.3,1.1]]
        pre = inplay.project(r,[(0,0)],0)[0]
        np.testing.assert_allclose(pre,self.match["models"]["Poisson"])
        for minute in (30,60,89):
            p = inplay.project(r,[(1,0)],minute)[0]
            self.assertAlmostEqual(sum(p),1.)
            self.assertGreater(p[0],pre[0])
            self.assertTrue(all(p>=0))
            pre=p
        for minute in (-1,90,False):
            with self.assertRaises(ValueError):
                inplay.project(r,[(1,0)],minute)
        with self.assertRaises(ValueError):
            inplay.project(r,[(-1,1)],45)

    def test_explicit_state_only(self):
        self.assertIsNone(inplay._active(self.game, 10))
        self.assertIsNone(inplay._active(self.game, 60))
        self.game['goals']=[]
        self.assertIsNone(inplay._active(self.game,45))
        self.game['matchResults']=[dict(resultTypeKind="HalfTime",pointsTeam1=0,pointsTeam2=0)]
        self.assertEqual(inplay._active(self.game,52),(45,(0,0)))
        self.game['matchIsFinished']=True
        self.assertIsNone(inplay._active(self.game,55))

    def test_bad_sequence(self):
        for goal in [
            dict(matchMinute=19,scoreTeam1=2,scoreTeam2=0),
            dict(matchMinute=21,scoreTeam1=3,scoreTeam2=0),
            dict(matchMinute=21,scoreTeam1=0,scoreTeam2=1),
        ]:
            with self.assertRaises(ValueError):
                inplay._series(dict(self.game,goals=self.game['goals']+[goal]))

    @patch("inplay._halves", return_value={})
    @patch("inplay._load")
    def test_isolation_and_freshness(self,load,_):
        now=self.start+timedelta(minutes=21)
        original=deepcopy(self.match)
        meta=dict(recent=True,at=now.isoformat(),source="feed")
        load.return_value=([self.game],meta)
        def states():
            return inplay.evaluate([self.match],now,True)["states"]
        self.assertEqual(states()[0]["score"],(1,0))
        self.assertEqual(self.match,original)
        meta["recent"]=False
        self.assertFalse(states())
        meta["recent"]=True
        self.game['matchID']=8
        self.assertFalse(states())
        self.game['matchID']=7
        self.match['recorded']=self.start.isoformat()
        self.assertFalse(states())

    @patch("inplay._halves",return_value={})
    @patch("inplay._load")
    def test_replay_stoppage_and_final_validation(self,load,_):
        self.match.update(kind="backtest",result="1 × 1",trainedThrough="2026-07-31")
        self.game.update(matchIsFinished=True,matchResults=[
            dict(resultTypeKind="After90Minutes",pointsTeam1=1,pointsTeam2=1)])
        self.game["goals"].append(dict(matchMinute=93,scoreTeam1=1,scoreTeam2=1,isOvertime=True))
        load.return_value=([self.game],dict(recent=False))
        now=self.start+timedelta(days=1)
        lab=inplay.evaluate([self.match],now,False)
        self.assertEqual([r["minute"] for r in lab["replay"]],[30,60,75])
        expected=inplay.project([[1.3,1.1]],[(1,0)],75)[0]
        self.assertAlmostEqual(lab["replay"][-1]["after"]["loss"],-np.log(expected[1]))
        self.match["result"]="1 × 0"
        self.assertFalse(inplay.evaluate([self.match],now,False)["replay"])
