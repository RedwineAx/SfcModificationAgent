import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from sfc_tool import Sfc, SfcError, insert_step  # noqa: E402

NS = "{http://www.plcopen.org/xml/tc6_0200}"


def sample(name):
    return (ROOT / "SampleXML" / f"{name}.xml").read_bytes()


def links(data):
    """localId -> flow inputs, read independently of the tool's parser."""
    body = next(ET.fromstring(data).iter(NS + "SFC"))
    return {int(e.get("localId")): [int(c.get("refLocalId"))
                                    for c in e.findall(f"{NS}connectionPointIn/{NS}connection")]
            for e in body}


class InsertStepTest(unittest.TestCase):
    def setUp(self):
        self.data = sample("CheckAngleHomePosSFC")

    def test_rewires_only_the_successor_and_registers_action(self):
        result, _ = insert_step(self.data, "JmpWaitForStart", "NewStep", "_retVal=_et.OK",
                                "IF a < b\nTHEN\n  _retVal := _et.OK;\nEND_IF")
        before, after = links(self.data), links(result)
        # JmpWaitForStart(3) -> T5 -> 114 -> T116 -> InsertHomePosSteps(6)
        self.assertEqual((after[114], after[116], after[6]), ([5], [114], [116]))
        self.assertEqual({i: after[i] for i in before if i != 6},
                         {i: before[i] for i in before if i != 6})
        root = ET.fromstring(result)
        action = root.find(f".//{NS}action[@name='_aNewStep_active']")
        entry = root.find(f".//{NS}Object[@Name='_aNewStep_active']")
        self.assertEqual(entry.get("ObjectId"), action.find(f".//{NS}ObjectId").text)
        self.assertIn(b"a &lt; b", result)
        self.assertTrue(result.startswith(b"\xef\xbb\xbf"))
        # the export already has bare LFs inside some ST code; none may be added
        bare_lf = lambda d: d.count(b"\n") - d.count(b"\r\n")
        self.assertEqual(bare_lf(result), bare_lf(self.data))

    def test_branching_step_needs_a_transition(self):
        with self.assertRaisesRegex(SfcError, "ambiguous"):
            insert_step(self.data, "Check_NoType", "NewStep", "TRUE")
        result, _ = insert_step(self.data, "Check_NoType", "NewStep", "TRUE", transition_id=17)
        after = links(result)
        self.assertEqual((after[114], after[18]), ([17], [116]))  # TRUE branch -> Msg_NoType
        self.assertEqual(after[35], links(self.data)[35])  # other branch untouched

    def test_parallel_join_is_not_chosen_implicitly(self):
        data = sample("CheckAngleProcess")
        sfc = Sfc(data)
        joined = next(name for name, i in sfc.steps().items()
                      if len(sfc.outgoing(i)) == 1 and sfc.outgoing(i)[0][1])
        with self.assertRaisesRegex(SfcError, "parallel join"):
            insert_step(data, joined, "NewStep", "TRUE")

    def test_consecutive_inserts(self):
        first, _ = insert_step(self.data, "InsertHomePosSteps", "StepA", "TRUE")
        second, _ = insert_step(first, "StepA", "StepB", "TRUE")
        self.assertIn("-> StepB", Sfc(second).show("StepA"))
        self.assertIn("-> JmpCheckHomePosition", Sfc(second).show("StepB"))

    def test_rejects_bad_names(self):
        for name in ("checkgripper", "1Step", "A__B", "_retVal"):
            with self.subTest(name), self.assertRaises(SfcError):
                insert_step(self.data, "InsertHomePosSteps", name, "TRUE")


if __name__ == "__main__":
    unittest.main()
