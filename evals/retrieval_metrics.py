def precision_recall(retrieved_ids: list[str], relevant_ids: set[str]) -> tuple[float, float]:
    retrieved_set = set(retrieved_ids)
    correct = retrieved_set & relevant_ids

    precision = len(correct) / len(retrieved_set) if retrieved_set else 0.0
    recall = len(correct) / len(relevant_ids) if relevant_ids else 0.0
    return precision, recall
