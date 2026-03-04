def article(word):
    if word[0] in "aeiou":
        return f"an {word}"
    return f"a {word}"

