import unittest

from tools import known_pipelines

A, B, C = ("a" * 64, "b" * 64, "c" * 64)
WARNING = "[t] [avpe-pipelines:warn] no list of pipelines for layout 00000000000012ab: each is built when it is first drawn\n"


def built(*combinations: str) -> str:
    return "".join(f"[t] [avpe-pipelines] not prepared: {combination}\n" for combination in combinations)


class KnownPipelinesTests(unittest.TestCase):
    def test_what_most_logs_have_comes_first_and_the_old_list_stays(self):
        first = known_pipelines.add("", [WARNING + built(A, B), built(B)])
        self.assertEqual(known_pipelines.read_list(first), ("00000000000012ab", [B, A]))
        second = known_pipelines.add(first, [f"[t] [avpe-pipelines] built beside the game: {C}\n" + built(A)])
        self.assertEqual(known_pipelines.read_list(second), ("00000000000012ab", [B, A, C]))

    def test_layouts_are_not_mixed(self):
        old = known_pipelines.add("", [WARNING.replace("12ab", "ffff") + built(A)])
        with self.assertRaises(ValueError):
            known_pipelines.add(old, [WARNING + built(B)])
        with self.assertRaises(ValueError):
            known_pipelines.add("", [built(A)])


if __name__ == "__main__":
    unittest.main()
