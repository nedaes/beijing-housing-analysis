import unittest
import pandas as pd
from analysis import clean
class HousingTests(unittest.TestCase):
    def test_cleaning(self):
        raw=pd.read_csv("data/demo.csv")
        d=clean(raw)
        self.assertLess(len(d),len(raw))
        self.assertTrue(d.DOM.notna().all())
        self.assertTrue(d.square.gt(0).all())
        self.assertTrue(d.distanceToCapital.ge(0).all())
        self.assertTrue(d.pricePerSquare.gt(0).all())
    def test_missing_schema(self):
        with self.assertRaises(ValueError):
            clean(pd.DataFrame({"DOM":[1]}))
if __name__=="__main__":unittest.main()
