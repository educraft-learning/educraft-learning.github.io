import unittest
from worksheet import build_worksheet

class WorksheetTests(unittest.TestCase):
    def setUp(self):
        self.lesson = {"title":"Plants","language":"en","review_status":"approved","claims":[{"statement":"Roots absorb water."}]}
        self.items = [
            {"kind":"multiple_choice","prompt":"Which part absorbs water?","options":["Roots","Flowers"],"answer":0,"claim_index":0,"review_status":"approved"},
            {"kind":"true_false","prompt":"Roots absorb water.","answer":True,"claim_index":0,"review_status":"approved"},
            {"kind":"fill_blank","prompt":"Roots absorb ___.","answer":"water","claim_index":0,"review_status":"approved"}]

    def test_numbering_and_separation(self):
        result = build_worksheet(self.lesson,self.items)
        self.assertEqual([x["number"] for x in result["student"]],[1,2,3])
        self.assertTrue(all("answer" not in x for x in result["student"]))
        self.assertEqual([x["answer"] for x in result["teacher_key"]],["Roots",True,"water"])

    def test_duplicate_options(self):
        self.items[0]["options"]=["Roots"," roots "]
        with self.assertRaises(ValueError):
            build_worksheet(self.lesson,self.items)

    def test_unapproved(self):
        self.items[0]["review_status"]="pending"
        with self.assertRaises(PermissionError):
            build_worksheet(self.lesson,self.items)

    def test_invalid_claim(self):
        self.items[0]["claim_index"]=99
        with self.assertRaises(ValueError):
            build_worksheet(self.lesson,self.items)

    def test_language(self):
        with self.assertRaises(ValueError):
            build_worksheet(self.lesson,self.items,"ar")

    def test_invalid_answer(self):
        self.items[1]["answer"]="true"
        with self.assertRaises(ValueError):
            build_worksheet(self.lesson,self.items)
