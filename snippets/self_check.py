import difflib
import re


def self_check(expected_words, output_words):
    """After rendering, the edit is transcribed again and compared with the words that should have survived.
    Catches cuts that ate speech and endings cut short, which frame-based checks cannot see.
    expected_words / output_words: lists of strings."""
    norm = lambda w: re.sub(r"[^\w]", "", w.lower())
    exp = [norm(w) for w in expected_words if norm(w)]
    out = [norm(w) for w in output_words if norm(w)]
    ops = difflib.SequenceMatcher(None, exp, out, autojunk=False).get_opcodes()
    lost = [" ".join(exp[a:b]) for tag, a, b, _, _ in ops
            if tag in ("delete", "replace") and any(len(x) > 3 for x in exp[a:b])]
    ending = " ".join(out[-6:])
    return (f"CHECK speech: {' | '.join(lost)}" if lost else "speech ok") + f' | ends on: "{ending}"'
