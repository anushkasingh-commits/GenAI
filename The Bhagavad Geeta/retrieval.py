MEANINGS = {
    "angry": ["anger"], "anger": ["anger"], "mad": ["anger"],
    "scared": ["fear"], "afraid": ["fear"], "fear": ["fear"],
    "worried": ["worry", "anxiety"], "worry": ["worry", "anxiety"],
    "stress": ["anxiety"], "stressed": ["anxiety"],
    "sad": ["sorrow", "grief"], "grief": ["grief"], "lonely": ["grief"],
    "failure": ["fruits", "action"], "fail": ["fruits", "action"],
    "desire": ["desire"], "greed": ["desire"],
}

def retrieve(store, question, k=3):
    return store.similarity_search(question, k=k)

def keyword_search(chunks, question, k=3):
    gita_words = []
    for word in question.lower().split():
        gita_words += MEANINGS.get(word.strip(".,!?"), [])

    scored = []
    for chunk in chunks:
        text = chunk.page_content.lower()
        score = sum(text.count(w) for w in gita_words)
        if score > 0:
            scored.append((score, chunk.page_content))

    scored.sort(reverse=True)
    return [text for score, text in scored[:k]]