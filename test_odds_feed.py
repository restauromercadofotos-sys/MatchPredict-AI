"""Testes unitários do formato v4 com partidas e preços exclusivamente sintéticos."""
import json
import os
import tempfile
import unittest
from datetime import datetime, UTC
from pathlib import Path
from unittest.mock import patch

import odds_feed as feed

NOW = datetime(2026,12,14,10,tzinfo=UTC)
START = "2026-12-14T21:00:00Z"
GAME = dict(id="q", league="Premier League", kind="live", kickoff=START,
            home="Hull City AFC", away="Tottenham Hotspur FC")


def fixture(at="2026-12-14T09:58:00Z",home=2,book="pinnacle"):
    prices=[dict(name=s,price=p) for s,p in [("Draw",3.0),("Tottenham",3.5),("Hull City",home)]]
    market=dict(key="h2h",outcomes=prices)
    return dict(sport_key="soccer_epl", home_team="Hull City",away_team="Tottenham",
                commence_time=START,bookmakers=[dict(key=book,last_update=at,markets=[market])])


class TestOdds(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        for c in [patch.dict(os.environ,{"THE_ODDS_API_KEY":"fake","ODDS_PUBLISH":"yes","ODDS_BOOK":"pinnacle"}),
                  patch.object(feed,"BUDGET",Path(temp.name)/"budget.json"),
                  patch.object(feed,"PREVIOUS",Path(temp.name)/"last.json")]:
            c.start()
            self.addCleanup(c.stop)

    def run_feed(self,rows,game=None):
        m=game or GAME.copy()
        with patch.object(feed,"fetch",return_value=(rows,20)) as fetch:
            meta=feed.enrich([m],NOW,True)
        return m,meta,fetch

    def test_normalized_and_deduplicated(self):
        m,meta,_=self.run_feed([fixture(),fixture(),fixture(book="different")])
        self.assertEqual(m["odds"],[2,3,3.5])
        self.assertEqual(meta["covered"],1)
        self.assertAlmostEqual(sum(m["market"]),1.)
        self.assertAlmostEqual(m["market"][0],.5/(.5+1/3+1/3.5))
        self.assertNotIn("fake",feed.BUDGET.read_text()+json.dumps(meta))

    def test_invalid_or_stale(self):
        for q in [0,1,"2",True,float('nan'),float('inf')]:
            with self.assertRaises(ValueError):feed.implied([q,3,4])
        events=[fixture(at="2026-12-14T09:00:00Z"),fixture(at="2026-12-14T10:01:00Z"),
                fixture(home=-1),fixture(book="other"),fixture(),fixture(home=2.1)]
        self.assertEqual(feed.quotes(events,"soccer_epl","pinnacle",NOW),{})

    def test_exact_kickoff_and_no_live(self):
        m,_,_=self.run_feed([fixture()],dict(GAME,kickoff="2026-12-14T21:01:00Z"))
        self.assertIsNone(m['odds'])
        m,_,f=self.run_feed([fixture()],dict(GAME,kickoff=NOW.isoformat()))
        self.assertIsNone(m['odds'])
        f.assert_not_called()

    def test_old_versus_new_and_cache(self):
        prior=dict(GAME,quotedAt="2026-12-14T09:15:00Z",odds=[1.9,3,3.8],book="pinnacle")
        feed.PREVIOUS.write_text(json.dumps({"matches":[prior]}))
        m,_,_=self.run_feed([fixture()])
        self.assertEqual(m['movement'],[.1,0,-.3])
        feed.PREVIOUS.write_text(json.dumps({"matches":[m]}))
        cached,_,f=self.run_feed([])
        f.assert_not_called()
        self.assertEqual(m,cached)

    def test_guard_and_daily_budget(self):
        with patch.dict(os.environ,{"ODDS_PUBLISH":"no"}):
            m,meta,f=self.run_feed([fixture()])
            f.assert_not_called()
            self.assertIsNone(m["odds"])
            self.assertFalse(meta["enabled"])
        feed.BUDGET.write_text(json.dumps(dict(day="2026-12-14",calls=16,last={})))
        _,meta,f=self.run_feed([fixture()])
        f.assert_not_called()
        self.assertTrue(meta["limited"])

    def test_failure_preserves_only_fresh_prices(self):
        prior=dict(GAME,quotedAt="2026-12-14T07:15:00Z",odds=[1.9,3,3.8],book="pinnacle")
        feed.PREVIOUS.write_text(json.dumps({"matches":[prior]}))
        m=GAME.copy()
        with patch.object(feed,"fetch",side_effect=OSError("secret")):
            meta=feed.enrich([m],NOW,True)
        self.assertEqual(meta["failed"],["soccer_epl"])
        self.assertNotIn("secret",json.dumps(meta))
        self.assertIsNone(m["odds"])
