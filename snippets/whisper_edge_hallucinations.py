def trim_edge_hallucinations(words, gap=4.0, max_group=3):
    """Whisper invents stray words in the silence at the start and end of a take ("Hey", "Okay").
    A group of up to 3 words isolated from the rest by more than `gap` seconds is dropped.
    words: [[text, start, end], ...]"""
    for i in range(1, min(max_group, len(words) - 1) + 1):
        if words[i][1] - words[i - 1][2] > gap:
            words = words[i:]
            break
    for i in range(1, min(max_group, len(words) - 1) + 1):
        if words[-i][1] - words[-i - 1][2] > gap:
            words = words[:-i]
            break
    return words
