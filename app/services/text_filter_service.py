def filter_relevant_lines(text: str):

    keywords = [
        "invoice",
        "bill",
        "date",
        "total",
        "amount",
        "due",
        "payable",
        "grand total",
        "invoice no",
        "invoice number"
    ]

    important_lines = []

    for line in text.split("\n"):

        if any(keyword.lower() in line.lower() for keyword in keywords):
            important_lines.append(line.strip())

    return "\n".join(important_lines)