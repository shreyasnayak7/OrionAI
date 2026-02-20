import re


def clean_output(text: str):
    # Remove exercise-style patterns
    text = re.sub(r"Exercise:.*?Answer:\s*", "", text, flags=re.DOTALL)

    # Remove repeated blank lines
    text = re.sub(r"\n\s*\n", "\n\n", text)

    return text.strip()


def remove_redundancy(text: str):
    sentences = text.split(". ")
    seen = set()
    unique_sentences = []

    for sentence in sentences:
        normalized = sentence.strip().lower()
        if normalized not in seen and len(normalized) > 15:
            seen.add(normalized)
            unique_sentences.append(sentence)

    return ". ".join(unique_sentences)


def normalize_tone(text: str):
    # Simple normalization
    text = text.replace("Answer:", "")
    text = text.replace("Exercise:", "")
    return text.strip()


def stitch_outputs(model_outputs: list):
    merged = "\n\n".join(model_outputs)

    merged = clean_output(merged)
    merged = remove_redundancy(merged)
    merged = normalize_tone(merged)

    return merged
