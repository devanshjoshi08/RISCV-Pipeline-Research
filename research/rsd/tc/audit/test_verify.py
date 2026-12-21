"""Negative controls. Mutations are in memory and never touch the evidence."""
from unittest import TestCase, main
import re
import tarfile

from verify import FILES, TC, key, parse, read_csv, references, same


class EvidenceTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.refs, _, cls.streams = references()
        cls.claim = read_csv(TC/"run/rtlnew.csv")[0]
        cls.job = key(cls.claim)
        with tarfile.open(TC/"run/rtlnew.tar.xz", "r|xz") as src:
            cls.raw = [src.extractfile(src.next()).read() for _ in FILES]
        cls.normal = parse(cls.job, cls.raw, cls.refs, True)[1]

    def check(self, files, claim):
        row, normal, stream = parse(self.job, files, self.refs, True)
        same(row, claim, self.job)
        assert normal == self.normal and stream == self.streams[row["program"]]

    def test_baseline(self):
        self.check(self.raw, self.claim)

    def test_malformed_files(self):
        for index, substitute in enumerate([b"0"*64 + b"  code.hex\n",
                                             self.raw[1].replace(b"0x600d0001", b"0x600d0000"),
                                             b"fault\n"]):
            with self.subTest(member=FILES[index]), self.assertRaises(AssertionError):
                self.check([substitute if i == index else x for i, x in enumerate(self.raw)], self.claim)

    def test_modified_logs(self):
        # PC substitution preserves branch totals. Flipping both y and prediction
        # preserves both count and direction misses, so the ordered digest matters.
        original = self.raw[-1]
        variants = {
            "PC": re.sub(rb"\nSITE \d+ ", b"\nSITE 8192 ", original, count=1),
            "outcome": re.sub(rb"(\nSITE \d+ \d+ )([01]) ([01])\n",
                               lambda m: m[1]+b"%d %d\n" % (1-int(m[2]), 1-int(m[3])), original, count=1),
            "settings": original.replace(b"JUMP 2", b"JUMP 1"),
            "hardware": re.sub(rb"E24_COUNTS \d+", b"E24_COUNTS 1", original),
            "terminal": original.replace(b"Simulation result: pc_goal", b"Simulation result: timeout"),
            "cache": re.sub(rb"Num of I\$ misses: *\d+", b"Num of I$ misses: 999", original),
            "queue": re.sub(rb"SERVICE_STATS \d+", b"SERVICE_STATS 0", original),
        }
        for name, data in variants.items():
            self.assertNotEqual(data, original)
            with self.subTest(mutation=name), self.assertRaises(AssertionError):
                self.check([*self.raw[:3], data], self.claim)

    def test_modified_summary(self):
        # Every serialized column is independently recovered.
        row = parse(self.job, self.raw, self.refs, True)[0]
        for column in self.claim:
            with self.subTest(column=column), self.assertRaises(AssertionError):
                same(row, {**self.claim, column: "wrong"}, self.job)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
